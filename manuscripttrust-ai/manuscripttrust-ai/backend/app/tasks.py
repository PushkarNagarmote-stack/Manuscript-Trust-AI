"""Celery tasks for the AI pipeline (TICKET-021).

Defines a chain of sub-tasks that orchestrate the pipeline:
parse -> compare -> match corrections -> recommend -> generate report.

Each task is a thin wrapper that calls the pipeline logic. When Celery is
disabled (no broker), the same logic runs via the in-process JobRunner.
"""

from __future__ import annotations

from app.celery_app import celery_app


def _get_chain():
    """Build the Celery chain of sub-tasks, or None if Celery is disabled."""
    if celery_app is None:
        return None
    from celery import chain

    return chain(
        parse_task.s(),
        compare_task.s(),
        match_task.s(),
        recommend_task.s(),
        report_task.s(),
    )


def enqueue_analysis_chain(job_id: int, project_id: int) -> str:
    """Enqueue the full analysis chain and return the Celery run id."""
    chain = _get_chain()
    if chain is None:
        return "in-process"

    result = chain.apply_async(args=[job_id, project_id])
    return result.id


if celery_app is not None:

    @celery_app.task(name="app.tasks.parse_task")
    def parse_task(job_id: int, project_id: int):
        from services.job_runner import JobPipeline, load_pipeline_steps
        from services.job_progress import JobStage
        from app.database import SessionLocal
        from app.models import AnalysisJob

        db = SessionLocal()
        try:
            job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
            if not job:
                return None
            steps = [s for s in load_pipeline_steps() if s[0] is JobStage.PARSE]
            JobPipeline(steps).run(job, db)
            return {"job_id": job_id, "stage": "parse"}
        finally:
            db.close()

    @celery_app.task(name="app.tasks.compare_task")
    def compare_task(prev_result, job_id: int, project_id: int):
        from services.job_runner import JobPipeline, load_pipeline_steps
        from services.job_progress import JobStage
        from app.database import SessionLocal
        from app.models import AnalysisJob

        db = SessionLocal()
        try:
            job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
            if not job:
                return None
            steps = [s for s in load_pipeline_steps() if s[0] is JobStage.COMPARE]
            JobPipeline(steps).run(job, db)
            return {"job_id": job_id, "stage": "compare"}
        finally:
            db.close()

    @celery_app.task(name="app.tasks.match_task")
    def match_task(prev_result, job_id: int, project_id: int):
        from services.job_runner import JobPipeline, load_pipeline_steps
        from services.job_progress import JobStage
        from app.database import SessionLocal
        from app.models import AnalysisJob

        db = SessionLocal()
        try:
            job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
            if not job:
                return None
            steps = [s for s in load_pipeline_steps() if s[0] is JobStage.MATCH]
            JobPipeline(steps).run(job, db)
            return {"job_id": job_id, "stage": "match"}
        finally:
            db.close()

    @celery_app.task(name="app.tasks.recommend_task")
    def recommend_task(prev_result, job_id: int, project_id: int):
        from services.job_runner import JobPipeline, load_pipeline_steps
        from services.job_progress import JobStage
        from app.database import SessionLocal
        from app.models import AnalysisJob

        db = SessionLocal()
        try:
            job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
            if not job:
                return None
            steps = [s for s in load_pipeline_steps() if s[0] is JobStage.RECOMMEND]
            JobPipeline(steps).run(job, db)
            return {"job_id": job_id, "stage": "recommend"}
        finally:
            db.close()

    @celery_app.task(name="app.tasks.report_task")
    def report_task(prev_result, job_id: int, project_id: int):
        from services.job_runner import JobPipeline, load_pipeline_steps
        from services.job_progress import JobStage
        from app.database import SessionLocal
        from app.models import AnalysisJob

        db = SessionLocal()
        try:
            job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
            if not job:
                return None
            steps = [s for s in load_pipeline_steps() if s[0] is JobStage.REPORT]
            JobPipeline(steps).run(job, db)
            return {"job_id": job_id, "stage": "report"}
        finally:
            db.close()
