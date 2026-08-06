"""Mock data generators for the stub contracts.

Produces deterministic mock data for Member B's/A's contracts so the report
generator, timeline aggregator, and job runner can be tested without the real
upstream services. Swap these generators for real DB/service calls on
integration.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import List

from app.schemas import (
    ChangeRecord,
    CorrectionMatch,
    RecommendationResult,
    VersionMeta,
    CorrectionTimelineOut,
    TimelineEntryOut,
)


def generate_version_metadata(project_id: str, count: int = 4) -> List[VersionMeta]:
    """Generate `count` VersionMeta entries ordered by order_index."""
    base = datetime(2026, 7, 1)
    return [
        VersionMeta(
            version_id=f"ver-{project_id}-{i}",
            project_id=project_id,
            filename=f"manuscript_v{i + 1}.docx",
            order_index=i,
            uploaded_at=base + timedelta(days=i),
        )
        for i in range(count)
    ]


def generate_change_records(project_id: str) -> List[ChangeRecord]:
    """Generate a fixed set of ChangeRecords, some formatting noise."""
    return [
        ChangeRecord(
            change_id=f"chg-{project_id}-1",
            version_from="ver-1",
            version_to="ver-2",
            change_type="addition",
            location="Chapter 2",
            is_formatting_noise=False,
        ),
        ChangeRecord(
            change_id=f"chg-{project_id}-2",
            version_from="ver-1",
            version_to="ver-2",
            change_type="deletion",
            location="Chapter 5",
            is_formatting_noise=False,
        ),
        ChangeRecord(
            change_id=f"chg-{project_id}-3",
            version_from="ver-2",
            version_to="ver-3",
            change_type="modification",
            location="Chapter 3",
            is_formatting_noise=True,
        ),
        ChangeRecord(
            change_id=f"chg-{project_id}-4",
            version_from="ver-3",
            version_to="ver-4",
            change_type="relocation",
            location="Chapter 7",
            is_formatting_noise=False,
        ),
    ]


def generate_correction_matches(project_id: str) -> List[CorrectionMatch]:
    """Generate a fixed set of CorrectionMatch records."""
    return [
        CorrectionMatch(
            correction_id=f"corr-{project_id}-1",
            source_version_id="ver-1",
            status="applied",
            confidence=0.95,
            matched_text_before="The data shows that",
            matched_text_after="The data demonstrate that",
            version_id_first_applied="ver-2",
        ),
        CorrectionMatch(
            correction_id=f"corr-{project_id}-2",
            source_version_id="ver-1",
            status="partially_applied",
            confidence=0.62,
            matched_text_before="over a long period",
            matched_text_after="over time",
            version_id_first_applied="ver-3",
        ),
        CorrectionMatch(
            correction_id=f"corr-{project_id}-3",
            source_version_id="ver-1",
            status="not_applied",
            confidence=0.1,
            matched_text_before=None,
            matched_text_after=None,
            version_id_first_applied=None,
        ),
        CorrectionMatch(
            correction_id=f"corr-{project_id}-4",
            source_version_id="ver-2",
            status="conflicting",
            confidence=0.4,
            matched_text_before="The results are clear",
            matched_text_after="The results are ambiguous",
            version_id_first_applied=None,
        ),
    ]


def generate_recommendation(project_id: str) -> RecommendationResult:
    """Generate a fixed RecommendationResult."""
    return RecommendationResult(
        recommended_version_id="ver-4",
        confidence=0.87,
        evidence=[
            "Version 4 incorporates 3 of 4 intended corrections.",
            "Version 4 has the highest completeness score.",
        ],
        candidates_compared=["ver-1", "ver-2", "ver-3", "ver-4"],
    )


def generate_correction_timelines(project_id: str) -> List[CorrectionTimelineOut]:
    """Generate a fixed set of CorrectionTimelineOut for the timeline endpoint."""
    return [
        CorrectionTimelineOut(
            correction_id=1,
            correction_text="Change 'shows that' to 'demonstrate that'",
            original_text="The data shows that",
            importance="high",
            status="applied",
            first_appeared_version=1,
            final_outcome="applied",
            confidence=0.95,
            entries=[
                TimelineEntryOut(id=1, sequence_order=0, version_id=1, state="not_found",
                                 matched_excerpt="", similarity=0.0, confidence=0.0, evidence=""),
                TimelineEntryOut(id=2, sequence_order=1, version_id=2, state="applied",
                                 matched_excerpt="The data demonstrate that", similarity=0.95,
                                 confidence=0.95, evidence="Exact match found"),
            ],
        ),
        CorrectionTimelineOut(
            correction_id=2,
            correction_text="Replace 'over a long period' with 'over time'",
            original_text="over a long period",
            importance="medium",
            status="partially_applied",
            first_appeared_version=1,
            final_outcome="partially_applied",
            confidence=0.62,
            entries=[
                TimelineEntryOut(id=3, sequence_order=0, version_id=1, state="not_found",
                                 matched_excerpt="", similarity=0.0, confidence=0.0, evidence=""),
                TimelineEntryOut(id=4, sequence_order=1, version_id=3, state="uncertain",
                                 matched_excerpt="over time", similarity=0.62,
                                 confidence=0.62, evidence="Partial match found"),
            ],
        ),
    ]


def analyze_project(project_id: str) -> dict:
    """Produce a complete analysis payload for a project (report data)."""
    return {
        "project_id": project_id,
        "recommendation": generate_recommendation(project_id),
        "changes": generate_change_records(project_id),
        "corrections": generate_correction_matches(project_id),
        "versions": generate_version_metadata(project_id),
    }
