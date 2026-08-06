from sqlalchemy.orm import Session
from fastapi import Depends, HTTPException, status
from .database import get_db
from .models import Project, User
from .auth import get_current_user


def get_project_for_user(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Project:
    """Fetch a project, ensuring the current user owns it (or is an admin)."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    if current_user.role != "admin" and project.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this project",
        )
    return project
