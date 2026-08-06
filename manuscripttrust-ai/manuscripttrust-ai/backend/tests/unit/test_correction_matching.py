"""Unit tests for the correction matching stub."""

from __future__ import annotations

from ai_engine.correction_matching import (
    first_applied_version,
    match_correction_in_version,
)


def test_applied_exact_match():
    match = match_correction_in_version(
        correction_text="The data demonstrate that",
        version_text="The data demonstrate that clearly.",
        version_id=3,
        correction_id="c1",
    )
    assert match.status == "applied"
    assert match.confidence >= 0.85
    assert match.version_id_first_applied == "3"


def test_not_applied_when_missing():
    match = match_correction_in_version(
        correction_text="completely unrelated sentence",
        version_text="The data demonstrate that clearly.",
        version_id=2,
        correction_id="c2",
    )
    assert match.status == "not_applied"
    assert match.version_id_first_applied is None


def test_empty_version_is_not_applied():
    match = match_correction_in_version(
        correction_text="anything",
        version_text="",
        version_id=1,
        correction_id="c3",
    )
    assert match.status == "not_applied"
    assert match.confidence == 0.0


def test_first_applied_version_returns_earliest():
    versions = [
        {"version_id": 1, "text": "Nothing here.", "sequence_order": 0},
        {"version_id": 2, "text": "The data demonstrate that now.", "sequence_order": 1},
        {"version_id": 3, "text": "The data demonstrate that again.", "sequence_order": 2},
    ]
    first = first_applied_version("The data demonstrate that", versions)
    assert first == 2
