"""Reports router (TICKET-017 / TICKET-025).

- Generate a trust report (TICKET-017): returns report metadata; PDF bytes
  produced via services.trust_report.
- Download endpoint (TICKET-025): serves the PDF with correct headers.
  - 404 if no report has been generated yet.
  - 409/425 if analysis is still in progress.
  - 403 if the user is not a project member (RBAC via dependency).
"""

from __future__ import annotations

import os

from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import AnalysisJob, Project, TrustReport
from services.trust_report import REPORT_DIR, generate_trust_report, save_trust_report

router = APIRouter(prefix="/api/projects", tags=["reports"])


def _ensure_project_access(db: Session, project_id: int, user) -> None:
    """Ensure the current user owns the project (or is an admin)."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if user.role != "admin" and project.owner_id != user.id:
        raise HTTPException(status_code=403, detail="You do not have access to this project")


def _analysis_in_progress(db: Session, project_id: int) -> bool:
    """Return True if there is a queued/running analysis job for the project."""
    job = (
        db.query(AnalysisJob)
        .filter(AnalysisJob.project_id == project_id)
        .order_by(AnalysisJob.created_at.desc())
        .first()
    )
    return bool(job and job.status in ("queued", "running"))


@router.post("/{project_id}/report/generate", status_code=200)
def generate_report(
    project_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Generate (or regenerate) the trust report for a project (TICKET-017)."""
    _ensure_project_access(db, project_id, current_user)

    if _analysis_in_progress(db, project_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Analysis is still in progress; report cannot be generated yet",
        )

    # Generate PDF bytes and persist a TrustReport row.
    pdf_bytes = generate_trust_report(str(project_id))
    path = save_trust_report(str(project_id), filename=f"trust-report-{project_id}.pdf")

    report = (
        db.query(TrustReport)
        .filter(TrustReport.project_id == project_id)
        .order_by(TrustReport.created_at.desc())
        .first()
    )
    if report is None:
        report = TrustReport(project_id=project_id, title=f"Trust Report {project_id}")
    report.format = "pdf"
    report.status = "ready"
    report.file_path = path
    db.add(report)
    db.commit()
    db.refresh(report)

    return {"id": report.id, "status": report.status, "file_path": path, "bytes": len(pdf_bytes)}


@router.get("/{project_id}/report/download")
def download_report(
    project_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Download the generated trust report PDF (TICKET-025)."""
    _ensure_project_access(db, project_id, current_user)

    report = (
        db.query(TrustReport)
        .filter(TrustReport.project_id == project_id)
        .order_by(TrustReport.created_at.desc())
        .first()
    )

    if _analysis_in_progress(db, project_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Analysis still in progress; report not yet available",
        )

    if report is None or report.status != "ready" or not report.file_path:
        raise HTTPException(status_code=404, detail="No completed report available for this project")

    if not os.path.exists(report.file_path):
        # Regenerate on demand if the file went missing.
        pdf_bytes = generate_trust_report(str(project_id))
        save_path = save_trust_report(str(project_id), filename=f"trust-report-{project_id}.pdf")
        report.file_path = save_path
        db.commit()
    else:
        pdf_bytes = None

    filename = f"trust-report-{project_id}.pdf"
    if pdf_bytes is not None:
        from fastapi.responses import Response as FastResponse
        return FastResponse(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )

    return FileResponse(
        report.file_path,
        media_type="application/pdf",
        filename=filename,
    )
