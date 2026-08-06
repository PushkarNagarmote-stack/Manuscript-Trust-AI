"""Jobs router (TICKET-021 / TICKET-022).

- POST /api/jobs                      -> trigger analysis, enqueue chain, return job_id
- GET  /api/jobs/{job_id}/status      -> REST polling fallback
- WS   /ws/jobs/{job_id}              -> real-time progress updates
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect, status
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.celery_app import celery_enabled
from app.database import SessionLocal, get_db
from app.models import AnalysisJob, Project
from app.schemas import JobCreate, JobOut, JobProgressOut
from services.job_runner import InProcessJobRunner, create_analysis_job
from ws.job_progress import build_status_message, manager

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["jobs"])


def _ensure_project_access(db: Session, project_id: int, user) -> None:
    """Ensure the current user owns the project (or is an admin)."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if user.role != "admin" and project.owner_id != user.id:
        raise HTTPException(status_code=403, detail="You do not have access to this project")


@router.post("/jobs", response_model=JobOut, status_code=202)
def trigger_analysis(
    body: JobCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Enqueue an analysis job for a project and return immediately (non-blocking)."""
    _ensure_project_access(db, body.project_id, current_user)
    # Idempotency guard handled inside create_analysis_job.
    job = create_analysis_job(db, body.project_id, body.job_type)

    if celery_enabled():
        from app.tasks import enqueue_analysis_chain
        task_id = enqueue_analysis_chain(job.id, body.project_id)
        job.celery_task_id = task_id
        db.commit()
        db.refresh(job)
    else:
        runner = InProcessJobRunner(db_factory=lambda: SessionLocal())
        runner.run_job(job.id)

    return job


@router.get("/jobs/{job_id}/status", response_model=JobProgressOut)
def job_status(job_id: int, db: Session = Depends(get_db)):
    """REST polling fallback returning the current job status."""
    job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return JobProgressOut(
        id=job.id,
        status=job.status,
        progress=job.progress,
        stage=job.stage,
        message=job.message,
        result=job.result,
        error=job.error,
    )


@router.websocket("/ws/jobs/{job_id}")
async def job_ws(websocket: WebSocket, job_id: int):
    """WebSocket endpoint streaming job progress updates.

    On connect, immediately sends the current persisted status so a reconnecting
    client doesn't miss the current state. Then streams broadcast updates.
"""
    await manager.connect(str(job_id), websocket)
    try:
        # Send current state immediately (reconnect support).
        db = SessionLocal()
        job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
        if job:
            await manager.send_to_connection(
                websocket,
                build_status_message(job.id, job.status, job.stage, job.progress,
                                     job.message, job.error),
            )
        db.close()

        while True:
            # Keep connection open; progress is pushed via broadcast().
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(str(job_id), websocket)
