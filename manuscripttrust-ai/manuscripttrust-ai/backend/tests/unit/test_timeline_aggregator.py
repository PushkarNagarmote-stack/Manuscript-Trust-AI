"""Unit tests for the timeline aggregator (TICKET-014)."""

from __future__ import annotations

from app.models import (
    Correction,
    CorrectionTimelineEntry,
    ManuscriptVersion,
    Project,
    User,
)
from app.database import SessionLocal
from services.timeline_aggregator import (
    _final_status,
    _map_state,
    aggregate_corrections_for_contract,
    aggregate_timeline,
)


def test_map_state_mapping():
    assert _map_state("not_found") == "not_applied"
    assert _map_state("applied") == "applied"
    assert _map_state("retained") == "applied"
    assert _map_state("reverted") == "conflicting"
    assert _map_state("uncertain") == "partially_applied"
    assert _map_state("unknown_thing") == "unknown_thing"


def test_final_status_empty_entries():
    assert _final_status([]) == "not_applied"


def test_final_status_uses_last_entry():
    class E:
        sequence_order = 0
        state = "applied"

    class E2:
        sequence_order = 1
        state = "reverted"

    assert _final_status([E(), E2()]) == "conflicting"


def test_aggregate_timeline_with_db(db):
    # Create a user and project.
    user = User(email="tl@example.com", password_hash="x", role="editor")
    db.add(user)
    db.commit()
    project = Project(title="TL Project", owner_id=user.id)
    db.add(project)
    db.commit()
    db.refresh(project)

    v1 = ManuscriptVersion(project_id=project.id, filename="v1.docx", file_type="DOCX",
                           sequence_order=0, text_snapshot="text")
    v2 = ManuscriptVersion(project_id=project.id, filename="v2.docx", file_type="DOCX",
                           sequence_order=1, text_snapshot="text")
    db.add_all([v1, v2])
    db.commit()

    corr = Correction(project_id=project.id, correction_text="fix this",
                      original_text="this", status="applied", final_outcome="applied",
                      first_appeared_version=1, importance="high", confidence=0.9)
    db.add(corr)
    db.commit()
    db.refresh(corr)

    e1 = CorrectionTimelineEntry(correction_id=corr.id, sequence_order=0, version_id=v1.id,
                                 state="not_found", confidence=0.0)
    e2 = CorrectionTimelineEntry(correction_id=corr.id, sequence_order=1, version_id=v2.id,
                                 state="applied", confidence=0.9)
    db.add_all([e1, e2])
    db.commit()

    summary = aggregate_timeline(db, project.id)
    assert summary.total_corrections == 1
    assert summary.resolved_corrections == 1
    assert len(summary.corrections[0].entries) == 2
    # Entry order by version order_index.
    assert summary.corrections[0].entries[0].sequence_order == 0
    assert summary.corrections[0].entries[1].sequence_order == 1


def test_contract_shape(db):
    user = User(email="contract@example.com", password_hash="x", role="editor")
    db.add(user)
    db.commit()
    project = Project(title="Contract Project", owner_id=user.id)
    db.add(project)
    db.commit()
    db.refresh(project)

    corr = Correction(project_id=project.id, correction_text="fix", status="not_found",
                      final_outcome="unresolved", importance="low", confidence=0.0)
    db.add(corr)
    db.commit()

    payload = aggregate_corrections_for_contract(db, project.id)
    assert "corrections" in payload
    assert len(payload["corrections"]) == 1
    c = payload["corrections"][0]
    assert "correction_id" in c
    assert "correction_text" in c
    assert "timeline" in c
    assert "final_status" in c
