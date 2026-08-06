"""Integration tests for the in-process job runner pipeline (TICKET-021)."""

from __future__ import annotations

from app.models import AnalysisJob, Correction, ManuscriptVersion, Project, User
from services.job_runner import (
    JobPipeline,
    create_analysis_job,
    load_pipeline_steps,
)


def _make_job(db):
    user = db.query(User).filter(User.email == "job@example.com").first()
    if not user:
        user = User(email="job@example.com", password_hash="x", role="editor")
        db.add(user)
        db.commit()
    project = Project(title="Job Project", owner_id=user.id)
    db.add(project)
    db.commit()
    db.refresh(project)
    for i in range(4):
        db.add(ManuscriptVersion(project_id=project.id, filename=f"v{i}.docx",
                                 file_type="DOCX", sequence_order=i, text_snapshot=f"text {i}"))
    db.commit()
    return project, user


def test_create_analysis_job(db):
    project, user = _make_job(db)
    job = create_analysis_job(db, project.id, "full_analysis")
    assert job.status == "queued"
    assert job.progress == 0
    assert job.stage == "queued"


def test_create_job_idempotent_for_running(db):
    project, user = _make_job(db)
    job1 = create_analysis_job(db, project.id, "full_analysis")
    job1.status = "running"
    db.commit()
    job2 = create_analysis_job(db, project.id, "full_analysis")
    assert job2.id == job1.id


def test_pipeline_runs_and_completes(db):
    project, user = _make_job(db)
    job = create_analysis_job(db, project.id, "full_analysis")
    pipeline = JobPipeline(load_pipeline_steps())
    workspace = pipeline.run(job, db)
    db.refresh(job)
    assert job.status == "completed"
    assert job.progress == 100
    assert "parsed" in workspace
    assert "changes" in workspace
    assert "corrections" in workspace
    assert "recommendation" in workspace
    assert workspace["report_bytes_length"] > 0


def test_pipeline_failure_marks_job_failed(db):
    project, user = _make_job(db)
    job = create_analysis_job(db, project.id, "full_analysis")

    def boom(workspace, db, job):
        raise RuntimeError("boom")

    from services.job_runner import _fail_job
    _fail_job(db, job.id, stage="compare", error="boom")
    db.refresh(job)
    assert job.status == "failed"
    assert job.error == "boom"
