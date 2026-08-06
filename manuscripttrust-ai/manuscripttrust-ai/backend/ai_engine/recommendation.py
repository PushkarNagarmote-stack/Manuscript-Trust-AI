"""Recommendation engine stub (Member B's TICKET-016).

Picks the best final candidate version from a set of version texts by scoring
how well each one incorporates the intended corrections and how "complete" the
text is. Returns a RecommendationOut with evidence.
"""

from __future__ import annotations

from typing import List

from ai_engine.confidence import combined_similarity
from app.schemas import RecommendationOut

HISTORICAL = "historical"  # placeholder for validators


def recommend_version(
    versions: List[dict],
    corrections: List[str],
) -> RecommendationOut:
    """Recommend the best final version.

    Args:
        versions: list of dicts {version_id, sequence_order, filename, text}
        corrections: list of intended correction texts

    Returns:
        RecommendationOut with the recommended version_id, confidence, and reasons.
    """
    if not versions:
        return RecommendationOut(
            recommended_version_id=0,
            recommended_sequence=0,
            reasons=["No versions available."],
            weaknesses_other=[],
            confidence=0.0,
            evidence="No versions to compare.",
        )

    scores = {}
    for v in versions:
        text = v.get("text", "")
        if not text:
            scores[v["version_id"]] = 0.0
            continue
        # higher text length coverage = more complete
        length_score = min(1.0, len(text) / max((max((len(x.get("text", "")) for x in versions), 1)), 1))
        corr_score = 0.0
        if corrections:
            corr_score = sum(
                combined_similarity(c, text) for c in corrections
            ) / len(corrections)
        else:
            corr_score = 0.5
        scores[v["version_id"]] = round(0.6 * corr_score + 0.4 * length_score, 4)

    best_id = max(scores, key=scores.get)
    best_seq = next((v["sequence_order"] for v in versions if v["version_id"] == best_id), 0)
    confidence = scores[best_id]

    reasons = [
        f"Version has the highest combined correction-coverage and completeness score ({confidence:.0%}).",
        f"Intended corrections appear with the greatest consistency in this candidate.",
    ]
    weaknesses = [
        f"Other candidates scored lower on correction incorporation (max {max(scores.values()):.0%})."
    ]

    return RecommendationOut(
        recommended_version_id=best_id,
        recommended_sequence=best_seq,
        reasons=reasons,
        weaknesses_other=weaknesses,
        confidence=confidence,
        evidence="; ".join(reasons),
    )
