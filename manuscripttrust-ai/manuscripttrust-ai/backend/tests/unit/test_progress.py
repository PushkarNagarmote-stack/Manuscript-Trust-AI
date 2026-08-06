"""Unit tests for progress percentage mapping (TICKET-022)."""

from __future__ import annotations

from services.job_progress import (
    JobStage,
    progress_for_stage,
    stage_for_progress,
    STEPS,
)


def test_stages_map_to_expected_percentages():
    assert progress_for_stage("parse") == 20
    assert progress_for_stage("compare") == 40
    assert progress_for_stage("match") == 60
    assert progress_for_stage("recommend") == 80
    assert progress_for_stage("report") == 100
    assert progress_for_stage("completed") == 100
    assert progress_for_stage("queued") == 0


def test_ordered_stages_are_monotonic():
    values = [progress_for_stage(s.value) for s in [
        JobStage.PARSE, JobStage.COMPARE, JobStage.MATCH,
        JobStage.RECOMMEND, JobStage.REPORT,
    ]]
    assert values == sorted(values)


def test_stage_for_progress_roundtrip():
    assert stage_for_progress(40) == "compare"
    assert stage_for_progress(100) == "completed"
    assert stage_for_progress(0) == "queued"


def test_unknown_stage_returns_zero():
    assert progress_for_stage("bogus") == 0
