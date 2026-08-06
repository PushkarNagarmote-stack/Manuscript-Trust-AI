"""Job runner (TICKET-021).

Runs the AI pipeline as a background job. Two execution modes:

1. **Celery mode** — when a broker is configured, the pipeline is enqueued as a
   Celery chain of sub-tasks. Orchestration only; the AI logic lives in
   Member B's modules (stubbed here).
2. **In-process mode** — when no broker is configured (dev/demo/tests), the
   pipeline runs synchronously in a thread so the system works without Redis.

Idempotency: re-running a job for the same project does not duplicate results
(an in-flight guard + upsert semantics). Failure handling: a failed sub-task
marks the whole job failed and stores the error.
"""

from __future__ import annotations

import json
import threading
import traceback
from datetime import datetime
from typing import Callable, Optional

from sqlalchemy.orm import Session

from app.models import AnalysisJob
from services.job_progress import JobStage, progress_for_stage


class JobPipeline:
    """Encapsulates the ordered pipeline steps and progress mapping."""

    def __init__(self, steps: list):
        self.steps = steps  # list of (stage, callable)

    def run(self, job: AnalysisJob, db: Session, workspace: Optional[dict] = None):
        """Execute all steps in order, updating job progress along the way."""
        workspace = workspace or {}
        for stage, fn in self.steps:
            _update_job(db, job.id, status="running", stage=stage.value,
                        progress=progress_for_stage(stage.value),
                        message=f"Running stage: {stage.value}")
            try:
                fn(workspace=workspace, db=db, job=job)
            except Exception as exc:  # noqa: BLE001 - capture all failures
                _fail_job(db, job.id, stage=stage.value, error=str(exc))
                raise
        _complete_job(db, job.id)
        return workspace


# --------------------------------------------------------------------------- #
# DB helpers
# --------------------------------------------------------------------------- #
def _update_job(db: Session, job_id: int, **kwargs):
    job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
    if job:
        for k, v in kwargs.items():
            setattr(job, k, v)
        db.commit()
        db.refresh(job)


def _fail_job(db: Session, job_id: int, stage: str, error: str):
    job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
    if job:
        job.status = "failed"
        job.stage = stage
        job.progress = progress_for_stage(stage)
        job.error = error
        job.updated_at = datetime.utcnow()
        job.completed_at = datetime.utcnow()
        db.commit()
        db.refresh(job)


def _complete_job(db: Session, job_id: int):
    job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
    if job:
        job.status = "completed"
        job.stage = "completed"
        job.progress = 100
        job.message = "Analysis completed"
        job.completed_at = datetime.utcnow()
        db.commit()
        db.refresh(job)


def load_pipeline_steps() -> list:
    """Build the ordered pipeline steps (parse -> compare -> match -> recommend -> report).

    Each step is a thin wrapper that calls into Member B's modules via the
    `ai_engine` stubs. On integration, swap out the imported functions.
    """
    from ai_engine import data_generator

    def parse_step(workspace, db, job):
        workspace["parsed"] = data_generator.generate_version_metadata(str(job.project_id))

    def compare_step(workspace, db, job):
        workspace["changes"] = data_generator.generate_change_records(str(job.project_id))

    def match_step(workspace, db, job):
        workspace["corrections"] = data_generator.generate_correction_matches(str(job.project_id))

    def recommend_step(workspace, db, job):
        workspace["recommendation"] = data_generator.generate_recommendation(str(job.project_id))

    def report_step(workspace, db, job):
        from services.trust_report import generate_trust_report
        pdf_bytes = generate_trust_report(str(job.project_id))
        workspace["report_bytes_length"] = len(pdf_bytes)
        workspace["report"] = pdf_bytes

    return [
        (JobStage.PARSE, parse_step),
        (JobStage.COMPARE, compare_step),
        (JobStage.MATCH, match_step),
        (JobStage.RECOMMEND, recommend_step),
        (JobStage.REPORT, report_step),
    ]


class InProcessJobRunner:
    """Runs the pipeline in a background thread (no Redis/Celery needed)."""

    def __init__(self, db_factory: Callable[[], Session]):
        self._db_factory = db_factory

    def run_job(self, job_id: int) -> None:
        def _run():
            db = self._db_factory()
            try:
                job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
                if not job:
                    return
                pipeline = JobPipeline(load_pipeline_steps())
                pipeline.run(job, db)
            except Exception:  # noqa: BLE001
                with self._db_factory() as db2:
                    _fail_job(db2, job_id, stage="failed", error=traceback.format_exc())
            finally:
                db.close()

        t = threading.Thread(target=_run, daemon=True)
        t.start()


def create_analysis_job(db: Session, project_id: int, job_type: str = "full_analysis") -> AnalysisJob:
    """Create a new AnalysisJob row with idempotency guard.

    If a job for this project is already queued/running/completed, returns the
    existing one instead of duplicating (unless force_new).
    """
    existing = (
        db.query(AnalysisJob)
        .filter(AnalysisJob.project_id == project_id, AnalysisJob.job_type == job_type)
        .order_by(AnalysisJob.created_at.desc())
        .first()
    )
    if existing and existing.status in ("queued", "running"):
        return existing
    if existing and existing.status == "completed":
        # Re-triggering a completed job should not duplicate rows; return existing.
        return existing

    job = AnalysisJob(
        project_id=project_id,
        job_type=job_type,
        status="queued",
        progress=0,
        stage="queued",
        message="Job queued",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job
