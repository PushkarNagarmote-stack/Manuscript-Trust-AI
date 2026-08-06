"""Unit tests for the Trust Report generator (TICKET-017)."""

from __future__ import annotations

from services.trust_report import generate_trust_report, save_trust_report


def test_generate_pdf_bytes_non_empty():
    pdf = generate_trust_report("test-project")
    assert isinstance(pdf, bytes)
    assert len(pdf) > 0
    # PDF magic header
    assert pdf[:4] == b"%PDF"


def test_pdf_has_reasonable_page_count():
    pdf = generate_trust_report("test-project")
    # Count "/Type /Page" occurrences as a proxy for page count.
    assert pdf.count(b"/Type /Page") >= 1


def test_generate_with_missing_recommendation():
    """Should still produce a PDF even if recommendation is missing."""
    pdf = generate_trust_report("pending-project")
    assert len(pdf) > 0
    assert pdf[:4] == b"%PDF"


def test_save_report_writes_file(tmp_path, monkeypatch):
    monkeypatch.setenv("REPORT_DIR", str(tmp_path))
    path = save_trust_report("save-project", filename="trust-report-save.pdf")
    with open(path, "rb") as f:
        data = f.read()
    assert data[:4] == b"%PDF"
