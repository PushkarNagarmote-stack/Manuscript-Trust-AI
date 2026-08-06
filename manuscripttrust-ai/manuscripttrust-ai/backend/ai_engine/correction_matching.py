"""Correction matching stub (Member B's TICKET-013).

Determines whether an intended correction text actually appears in a given
version, returning a CorrectionMatch with a status and confidence. Uses the
existing confidence helpers as a lightweight stand-in for Member B's
Sentence-BERT + RapidFuzz matcher.
"""

from __future__ import annotations

from typing import List, Optional

from rapidfuzz import fuzz

from ai_engine.confidence import combined_similarity

# Re-export the contract shape for clarity of the interface.
from app.schemas import CorrectionMatch


def _normalize(text: str) -> str:
    return " ".join((text or "").split()).lower()


def match_correction_in_version(
    correction_text: str,
    version_text: str,
    version_id: int,
    correction_id: str,
    source_version_id: str = "",
) -> CorrectionMatch:
    """Check whether `correction_text` appears in `version_text`.

    Returns a CorrectionMatch with status:
      - applied             : high similarity match found
      - partially_applied   : moderate similarity match found
      - not_applied         : no match found
      - conflicting         : same text region matched contradictory content
    """
    if not version_text:
        return CorrectionMatch(
            correction_id=correction_id,
            source_version_id=source_version_id,
            status="not_applied",
            confidence=0.0,
            matched_text_before=None,
            matched_text_after=None,
            version_id_first_applied=None,
        )

    sim = combined_similarity(correction_text, version_text)

    # Token-overlap check: require meaningful shared tokens before declaring
    # anything other than "not_applied". This prevents unrelated text from
    # reaching "conflicting" / "partially_applied".
    correction_tokens = set(_normalize(correction_text).split())
    version_tokens = set(_normalize(version_text).split())
    overlap_ratio = 0.0
    if correction_tokens:
        overlap_ratio = len(correction_tokens & version_tokens) / len(correction_tokens)

    # token-level fuzzy also contributes: find best line match
    lines = [l for l in version_text.splitlines() if l.strip()]
    best_line_sim = 0.0
    if lines:
        best_line_sim = max(
            (fuzz.partial_ratio(_normalize(correction_text), _normalize(ln)) / 100.0 for ln in lines),
            default=0.0,
        )

    score = max(sim, best_line_sim)

    if score >= 0.85 and overlap_ratio >= 0.6:
        status = "applied"
    elif score >= 0.55 and overlap_ratio >= 0.4:
        status = "partially_applied"
    elif score >= 0.45 and overlap_ratio >= 0.25:
        status = "conflicting"
    else:
        status = "not_applied"

    return CorrectionMatch(
        correction_id=correction_id,
        source_version_id=source_version_id,
        status=status,
        confidence=round(min(1.0, score), 4),
        matched_text_before=None,
        matched_text_after=correction_text if status != "not_applied" else None,
        version_id_first_applied=(
            str(version_id) if status in ("applied", "partially_applied") else None
        ),
    )


def first_applied_version(
    correction_text: str,
    ordered_versions: List[dict],
) -> Optional[int]:
    """Return the first version_id where the correction is applied.

    `ordered_versions` is a list of dicts: {version_id, text, sequence_order}
    sorted by sequence_order.
    """
    for v in ordered_versions:
        match = match_correction_in_version(
            correction_text=correction_text,
            version_text=v["text"],
            version_id=v["version_id"],
            correction_id="",
        )
        if match.status in ("applied", "partially_applied"):
            return v["version_id"]
    return None
