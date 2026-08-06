"""Progress percentage mapping (TICKET-022).

Maps pipeline steps to cumulative progress percentages so the frontend can show
accurate live progress:

    parse = 20%, compare = 40%, match = 60%, recommend = 80%, report = 100%
"""

from __future__ import annotations

from enum import Enum

STEPS: dict = {
    "queued": 0,
    "parse": 20,
    "compare": 40,
    "match": 60,
    "recommend": 80,
    "report": 100,
    "completed": 100,
    "failed": 100,
}


class JobStage(str, Enum):
    QUEUED = "queued"
    PARSE = "parse"
    COMPARE = "compare"
    MATCH = "match"
    RECOMMEND = "recommend"
    REPORT = "report"
    COMPLETED = "completed"
    FAILED = "failed"


def progress_for_stage(stage: str) -> int:
    """Return the cumulative progress percent for a pipeline stage."""
    return STEPS.get(stage, 0)


def stage_for_progress(progress: int) -> str:
    """Return the stage label whose progress is <= given progress.

    Iterates in a defined order so that at 100% the terminal stage is
    "completed" (not the later "failed" entry).
    """
    if progress >= 100:
        return "completed"
    best = "queued"
    for stage, pct in STEPS.items():
        if progress >= pct:
            best = stage
    return best


ORDERED_STEPS = [
    JobStage.PARSE,
    JobStage.COMPARE,
    JobStage.MATCH,
    JobStage.RECOMMEND,
    JobStage.REPORT,
]
