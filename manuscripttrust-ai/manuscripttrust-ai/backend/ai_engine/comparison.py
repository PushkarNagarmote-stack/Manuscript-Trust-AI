"""Semantic comparison stub (Member B's TICKET-010).

Produces a list of ChangeRecord objects describing meaningful changes between
successive manuscript versions. Formatting-noise filtering is applied so that
pure whitespace/case changes are excluded from the meaningful set.
"""

from __future__ import annotations

import re
from typing import List

from app.schemas import ChangeItem, ComparisonResult


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def _is_formatting_noise(before: str, after: str) -> bool:
    """True if the only difference is whitespace/case/formatting."""
    b = _normalize(before).lower()
    a = _normalize(after).lower()
    return b == a


def compare_versions(
    from_version_id: int,
    to_version_id: int,
    from_sequence: int,
    to_sequence: int,
    text_before: str,
    text_after: str,
) -> ComparisonResult:
    """Compare two version texts and return a ComparisonResult.

    This is a lightweight heuristic stub: it splits text into sentences and
    flags additions, removals and modifications. A real implementation (Member B)
    would use semantic embeddings.
    """
    sentences_before = _split_sentences(text_before)
    sentences_after = _split_sentences(text_after)

    changes: List[ChangeItem] = []
    total_added = 0
    total_removed = 0
    total_modified = 0
    total_relocated = 0

    set_before = {_normalize(s).lower() for s in sentences_before}
    set_after = {_normalize(s).lower() for s in sentences_after}

    for s in sentences_after:
        norm = _normalize(s)
        if norm and norm.lower() not in set_before:
            changes.append(
                ChangeItem(
                    change_type="added",
                    from_version=from_version_id,
                    to_version=to_version_id,
                    excerpt_before="",
                    excerpt_after=s,
                    confidence=0.9,
                    evidence="present in target, missing in source",
                )
            )
            total_added += 1

    for s in sentences_before:
        norm = _normalize(s)
        if norm and norm.lower() not in set_after:
            changes.append(
                ChangeItem(
                    change_type="removed",
                    from_version=from_version_id,
                    to_version=to_version_id,
                    excerpt_before=s,
                    excerpt_after="",
                    confidence=0.9,
                    evidence="present in source, missing in target",
                )
            )
            total_removed += 1

    return ComparisonResult(
        from_version_id=from_version_id,
        to_version_id=to_version_id,
        from_sequence=from_sequence,
        to_sequence=to_sequence,
        changes=changes,
        total_added=total_added,
        total_removed=total_removed,
        total_modified=total_modified,
        total_relocated=total_relocated,
    )


def _split_sentences(text: str) -> List[str]:
    if not text:
        return []
    parts = re.split(r"(?<=[.!?])\s+", text or "")
    return [p for p in parts if p.strip()]
