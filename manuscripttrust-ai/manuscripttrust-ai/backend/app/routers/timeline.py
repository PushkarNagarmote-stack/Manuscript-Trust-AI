"""Timeline router (TICKET-014).

GET /api/projects/{project_id}/correction-timeline
Returns the per-correction timeline shaped for Member C's UI.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import Project
from app.schemas import TimelineSummaryOut
from services.timeline_aggregator import (
    aggregate_corrections_for_contract,
    aggregate_timeline,
)

router = APIRouter(prefix="/api/projects", tags=["timeline"])


def _ensure_project_access(db: Session, project_id: int, user) -> None:
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if user.role != "admin" and project.owner_id != user.id:
        raise HTTPException(status_code=403, detail="You do not have access to this project")


@router.get("/{project_id}/correction-timeline", response_model=TimelineSummaryOut)
def correction_timeline(
    project_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Return the aggregated correction timeline summary (TICKET-014)."""
    _ensure_project_access(db, project_id, current_user)
    return aggregate_timeline(db, project_id)


@router.get("/{project_id}/correction-timeline/contract")
def correction_timeline_contract(
    project_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Return the exact JSON contract shape for Member C's timeline UI."""
    _ensure_project_access(db, project_id, current_user)
    return aggregate_corrections_for_contract(db, project_id)
