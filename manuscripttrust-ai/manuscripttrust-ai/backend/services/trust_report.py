"""Trust Report Generator (TICKET-017).

Builds a 5-section PDF "trust report" using ReportLab:

  1. Cover page — project name, generated date, version chain summary
  2. Executive summary — recommended final version + confidence + evidence
  3. Correction tracking table — correction text, status, confidence, first applied
  4. Meaningful changes summary — count by type (excluding formatting noise)
  5. Appendix — full version list with timestamps

Exposes `generate_trust_report(project_id: str) -> bytes`.
Gracefully handles missing/partial data (e.g. no recommendation yet -> "pending").
"""

from __future__ import annotations

import io
import os
from datetime import datetime
from typing import Any, Dict, List, Optional

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether,
)

from ai_engine.data_generator import analyze_project

# --------------------------------------------------------------------------- #
# Logos / paths
# --------------------------------------------------------------------------- #
REPORT_DIR = os.getenv("REPORT_DIR", os.path.join(os.path.dirname(__file__), "..", "reports"))
os.makedirs(REPORT_DIR, exist_ok=True)

_styles = getSampleStyleSheet()

TITLE = ParagraphStyle(
    "TitleCustom", parent=_styles["Title"], fontSize=22, leading=26, alignment=TA_CENTER
)
H2 = ParagraphStyle("H2Custom", parent=_styles["Heading2"], fontSize=14, spaceBefore=10, spaceAfter=6)
BODY = ParagraphStyle("BodyCustom", parent=_styles["BodyText"], fontSize=10, leading=14)
SMALL = ParagraphStyle("SmallCustom", parent=_styles["BodyText"], fontSize=8, leading=11, textColor=colors.grey)


def _percent(value: Optional[float]) -> str:
    if value is None:
        return "—"
    return f"{value * 100:.0f}%"


def _status_display(status: str) -> str:
    mapping = {
        "applied": "Applied",
        "partially_applied": "Partially Applied",
        "not_applied": "Not Applied",
        "conflicting": "Conflicting",
    }
    return mapping.get(status, status.replace("_", " ").title())


def _build_cover(project_id: str, data: dict) -> List[Any]:
    versions = data.get("versions", [])
    story: List[Any] = []
    story.append(Spacer(1, 40 * mm))
    story.append(Paragraph("ManuscriptTrust AI", TITLE))
    story.append(Spacer(1, 6))
    story.append(Paragraph("Trust Report", ParagraphStyle(
        "Subtitle", parent=_styles["Title"], fontSize=16, leading=20, alignment=TA_CENTER
    )))
    story.append(Spacer(1, 24 * mm))
    story.append(Paragraph(f"Project ID: <b>{project_id}</b>", BODY))
    story.append(Paragraph(f"Generated: <b>{datetime.utcnow():%Y-%m-%d %H:%M UTC}</b>", BODY))
    story.append(Spacer(1, 8 * mm))
    story.append(Paragraph(f"Version chain summary: <b>{len(versions)} versions</b>", BODY))
    if versions:
        names = ", ".join(v.filename for v in versions)
        story.append(Paragraph(f"Files: {names}", SMALL))
    story.append(PageBreak())
    return story


def _build_executive_summary(data: dict) -> List[Any]:
    story: List[Any] = []
    story.append(Paragraph("1. Executive Summary", H2))
    rec = data.get("recommendation")
    if rec is None:
        story.append(Paragraph(
            "<b>Pending</b> — No recommendation has been generated for this project yet.",
            BODY,
        ))
        return story
    story.append(Paragraph(
        f"Recommended final version: <b>{rec.recommended_version_id}</b>",
        BODY,
    ))
    story.append(Paragraph(f"Confidence: <b>{_percent(rec.confidence)}</b>", BODY))
    story.append(Paragraph("Top evidence:", BODY))
    for idx, ev in enumerate(rec.evidence, 1):
        story.append(Paragraph(f"• {ev}", BODY))
    return story


def _build_correction_table(data: dict) -> List[Any]:
    story: List[Any] = []
    story.append(Paragraph("2. Correction Tracking", H2))
    matches = data.get("corrections", [])
    if not matches:
        story.append(Paragraph("No corrections have been tracked for this project.", BODY))
        return story

    header = ["Correction", "Status", "Confidence", "Version First Applied"]
    rows = [header]
    for m in matches:
        rows.append([
            m.correction_id,
            _status_display(m.status),
            _percent(m.confidence),
            m.version_id_first_applied or "—",
        ])

    table = Table(rows, colWidths=[70 * mm, 45 * mm, 30 * mm, 50 * mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2c3e50")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f6f8")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(table)
    return story


def _build_changes_summary(data: dict) -> List[Any]:
    story: List[Any] = []
    story.append(Paragraph("3. Meaningful Changes Summary", H2))
    changes = data.get("changes", [])
    meaningful = [c for c in changes if not c.is_formatting_noise]
    if not changes:
        story.append(Paragraph("No change data available for this project.", BODY))
        return story

    counts: Dict[str, int] = {}
    for c in meaningful:
        counts[c.change_type] = counts.get(c.change_type, 0) + 1

    total = len(meaningful)
    story.append(Paragraph(
        f"{total} meaningful change(s) detected (formatting noise excluded).", BODY))
    story.append(Spacer(1, 4))

    header = ["Change Type", "Count"]
    rows = [header] + [[k.title(), v] for k, v in sorted(counts.items())]
    table = Table(rows, colWidths=[80 * mm, 40 * mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2c3e50")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f6f8")]),
    ]))
    story.append(table)
    return story


def _build_appendix(data: dict) -> List[Any]:
    story: List[Any] = []
    story.append(Paragraph("4. Appendix — Version List", H2))
    versions = data.get("versions", [])
    if not versions:
        story.append(Paragraph("No versions available.", BODY))
        return story

    header = ["Version ID", "File", "Order", "Uploaded"]
    rows = [header]
    for v in versions:
        rows.append([
            v.version_id,
            v.filename,
            str(v.order_index),
            f"{v.uploaded_at:%Y-%m-%d %H:%M}",
        ])
    table = Table(rows, colWidths=[45 * mm, 55 * mm, 25 * mm, 50 * mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2c3e50")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f6f8")]),
    ]))
    story.append(table)
    return story


def generate_trust_report(project_id: str) -> bytes:
    """Generate the trust report PDF and return its bytes.

    Args:
        project_id: identifier of the project to report on.

    Returns:
        PDF bytes.
    """
    data = analyze_project(project_id)

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
        title=f"Trust Report {project_id}",
        author="ManuscriptTrust AI",
    )

    story: List[Any] = []
    story.append(KeepTogether(_build_cover(project_id, data)))
    story.append(KeepTogether(_build_executive_summary(data)))
    story.append(KeepTogether(_build_correction_table(data)))
    story.append(KeepTogether(_build_changes_summary(data)))
    story.append(KeepTogether(_build_appendix(data)))

    doc.build(story)
    payload = buf.getvalue()
    buf.close()
    return payload


def save_trust_report(project_id: str, filename: str = None) -> str:
    """Generate and save the trust report to disk. Returns the file path."""
    filename = filename or f"trust-report-{project_id}.pdf"
    path = os.path.join(REPORT_DIR, filename)
    data = generate_trust_report(project_id)
    with open(path, "wb") as f:
        f.write(data)
    return path
