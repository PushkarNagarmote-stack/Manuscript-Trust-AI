"""Correction Timeline Aggregation (TICKET-014).

Aggregates correction status across the full version chain, shaped for
Member C's timeline UI. This is aggregation only — matching logic lives in
Member B's module (TICKET-013). The output shape matches the proposed contract
in the master prompt, coordinated with Member C's Zod schema.
"""

from __future__ import annotations

from typing import List

from sqlalchemy.orm import Session

from app.models import Correction, CorrectionTimelineEntry, ManuscriptVersion
from app.schemas import (
    CorrectionTimelineOut,
    TimelineEntryOut,
    TimelineSummaryOut,
)


def _map_state(state: str) -> str:
    """Map internal state labels to the UI-facing status vocabulary."""
    mapping = {
        "not_found": "not_applied",
        "applied": "applied",
        "retained": "applied",
        "reverted": "conflicting",
        "uncertain": "partially_applied",
    }
    return mapping.get(state, state or "not_applied")


def _final_status(entries: List[CorrectionTimelineEntry]) -> str:
    """Return the status at the last version in the chain."""
    if not entries:
        return "not_applied"
    last = sorted(entries, key=lambda e: (e.sequence_order or 0))[-1]
    return _map_state(last.state)


def aggregate_timeline(db: Session, project_id: int) -> TimelineSummaryOut:
    """Aggregate all corrections for a project into a timeline summary."""
    corrections = (
        db.query(Correction)
        .filter(Correction.project_id == project_id)
        .order_by(Correction.id)
        .all()
    )

    # Map version_id -> sequence_order for ordering timeline entries.
    version_order = {
        v.id: v.sequence_order
        for v in db.query(ManuscriptVersion).filter(
            ManuscriptVersion.project_id == project_id
        ).all()
    }

    out_corrections: List[CorrectionTimelineOut] = []
    for corr in corrections:
        entries = sorted(
            corr.timeline_entries,
            key=lambda e: (version_order.get(e.version_id) or e.sequence_order or 0, e.id),
        )
        timeline_entries = [
            TimelineEntryOut(
                id=e.id,
                sequence_order=version_order.get(e.version_id) or e.sequence_order or 0,
                version_id=e.version_id,
                state=_map_state(e.state),
                matched_excerpt=e.matched_excerpt or "",
                similarity=e.similarity or 0.0,
                confidence=e.confidence or 0.0,
                evidence=e.evidence or "",
            )
            for e in entries
        ]
        out_corrections.append(
            CorrectionTimelineOut(
                correction_id=corr.id,
                correction_text=corr.correction_text,
                original_text=corr.original_text or "",
                importance=corr.importance or "medium",
                status=_map_state(corr.status or "not_found"),
                first_appeared_version=corr.first_appeared_version,
                final_outcome=corr.final_outcome or _final_status(entries),
                confidence=corr.confidence or 0.0,
                entries=timeline_entries,
            )
        )

    total = len(out_corrections)
    resolved = sum(1 for c in out_corrections if c.final_outcome == "applied")
    reverted = sum(
        1 for c in out_corrections if c.final_outcome in ("conflicting", "reverted")
    )
    unresolved = total - resolved - reverted
    avg_conf = (
        sum(c.confidence for c in out_corrections) / total if total else 0.0
    )

    return TimelineSummaryOut(
        project_id=project_id,
        total_corrections=total,
        resolved_corrections=resolved,
        reverted_corrections=reverted,
        unresolved_corrections=unresolved,
        average_confidence=round(avg_conf, 4),
        corrections=out_corrections,
    )


def aggregate_corrections_for_contract(db: Session, project_id: int) -> dict:
    """Return the exact JSON contract shape for Member C's timeline UI.

    {
      "corrections": [
        {
          "correction_id": "string",
          "correction_text": "string",
          "timeline": [
            {"version_id": ..., "order_index": ..., "status": ..., "confidence": ...}
          ],
          "final_status": "applied"
        }
      ]
    }
    """
    summary = aggregate_timeline(db, project_id)
    corrections = []
    for c in summary.corrections:
        corrections.append(
            {
                "correction_id": str(c.correction_id),
                "correction_text": c.correction_text,
                "timeline": [
                    {
                        "version_id": str(e.version_id) if e.version_id else None,
                        "order_index": e.sequence_order,
                        "status": e.state,
                        "confidence": e.confidence,
                    }
                    for e in c.entries
                ],
                "final_status": c.final_outcome,
            }
        )
    return {"corrections": corrections}
