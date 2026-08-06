"""Project management and dashboard API routes (TICKET-004/005)."""

from __future__ import annotations

import uuid
from typing import Annotated, List, Optional

from fastapi import APIRouter, Depends, Query, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.dependencies.auth import CurrentUser
from app.models.enums import ProjectMemberRole
from app.schemas.common import Message
from app.schemas.project import (
    DashboardResponse,
    MemberRoleUpdate,
    ProjectCreate,
    ProjectDetailRead,
    ProjectMemberRead,
    ProjectMemberResponse,
    ProjectRead,
    ProjectUpdate,
)
from app.services.project_service import ProjectService

router = APIRouter(prefix="/projects", tags=["projects"])


@router.post(
    "",
    response_model=ProjectRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new project",
)
async def create_project(
    payload: ProjectCreate,
    request: Request,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ProjectRead:
    """Create a project owned by the current user (TICKET-004)."""
    ip = request.client.host if request.client else None
    service = ProjectService(db)
    project = await service.create_project(
        name=payload.name,
        description=payload.description,
        owner=current_user,
    )
    return ProjectRead.model_validate(
        project,
        from_attributes=True,
    )


@router.get(
    "",
    response_model=List[ProjectRead],
    summary="List projects for the current user",
)
async def list_projects(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    include_archived: bool = Query(default=False),
) -> List[ProjectRead]:
    """List projects accessible to the current user (TICKET-004)."""
    service = ProjectService(db)
    projects = await service.list_projects(
        current_user,
        skip=skip,
        limit=limit,
        include_archived=include_archived,
    )
    return [ProjectRead.model_validate(p) for p in projects]


@router.get(
    "/{project_id}",
    response_model=ProjectDetailRead,
    summary="Get a single project with members",
)
async def get_project(
    project_id: uuid.UUID,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ProjectDetailRead:
    """Fetch a project the user can access, with members and dashboard (TICKET-004/005)."""
    service = ProjectService(db)
    project = await service.get_project(project_id, current_user)
    members = await service.list_members(project_id, current_user)
    dashboard = await service.get_dashboard(project_id, current_user)

    data = ProjectRead.model_validate(project).model_dump()
    data["members"] = [ProjectMemberRead.model_validate(m).model_dump() for m in members]
    data["dashboard"] = DashboardResponse(**dashboard)
    return ProjectDetailRead(**data)


@router.patch(
    "/{project_id}",
    response_model=ProjectRead,
    summary="Update a project",
)
async def update_project(
    project_id: uuid.UUID,
    payload: ProjectUpdate,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ProjectRead:
    """Update a project's name/description (TICKET-004)."""
    service = ProjectService(db)
    project = await service.update_project(
        project_id,
        current_user,
        name=payload.name,
        description=payload.description,
    )
    return ProjectRead.model_validate(project)


@router.post(
    "/{project_id}/archive",
    response_model=ProjectRead,
    summary="Archive a project",
)
async def archive_project(
    project_id: uuid.UUID,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ProjectRead:
    """Archive a project (TICKET-004)."""
    service = ProjectService(db)
    project = await service.archive_project(project_id, current_user)
    return ProjectRead.model_validate(project)


@router.post(
    "/{project_id}/restore",
    response_model=ProjectRead,
    summary="Restore an archived project",
)
async def restore_project(
    project_id: uuid.UUID,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ProjectRead:
    """Restore an archived project (TICKET-004)."""
    service = ProjectService(db)
    project = await service.restore_project(project_id, current_user)
    return ProjectRead.model_validate(project)


@router.delete(
    "/{project_id}",
    response_model=Message,
    summary="Delete a project",
)
async def delete_project(
    project_id: uuid.UUID,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Message:
    """Soft-delete a project (TICKET-004)."""
    service = ProjectService(db)
    await service.delete_project(project_id, current_user)
    return Message(message="Project deleted")


@router.get(
    "/{project_id}/dashboard",
    response_model=DashboardResponse,
    summary="Get the project dashboard",
)
async def project_dashboard(
    project_id: uuid.UUID,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> DashboardResponse:
    """Return aggregated dashboard statistics for a project (TICKET-005)."""
    service = ProjectService(db)
    stats = await service.get_dashboard(project_id, current_user)
    # The stats dict already includes project_id; ensure it matches the path.
    stats["project_id"] = project_id
    return DashboardResponse(**stats)


# ---------------------------------------------------------------------------
# Member management
# ---------------------------------------------------------------------------

@router.post(
    "/{project_id}/members",
    response_model=ProjectMemberResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Invite a member to the project",
)
async def invite_member(
    project_id: uuid.UUID,
    payload: dict,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ProjectMemberResponse:
    """Invite a member by email with a role (TICKET-004)."""
    email = payload.get("email")
    role = payload.get("role", ProjectMemberRole.VIEWER.value)
    if not email:
        from fastapi import HTTPException

        raise HTTPException(status_code=400, detail="email is required")

    service = ProjectService(db)
    member_obj = await service.invite_member(
        project_id,
        email,
        ProjectMemberRole(role),
        current_user,
    )
    return ProjectMemberResponse(
        message="Member invited", member=member_obj
    )


@router.patch(
    "/{project_id}/members/role",
    response_model=dict,
    summary="Assign a role to a member",
)
async def assign_role(
    project_id: uuid.UUID,
    payload: MemberRoleUpdate,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    """Assign a role to an existing member (TICKET-004)."""
    service = ProjectService(db)
    member = await service.update_member_role(
        project_id, payload.user_id, payload.role, current_user
    )
    return {"message": "Role updated", "member": member}


@router.delete(
    "/{project_id}/members/{user_id}",
    response_model=Message,
    summary="Remove a member from the project",
)
async def remove_member(
    project_id: uuid.UUID,
    user_id: uuid.UUID,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Message:
    """Remove a member from a project (TICKET-004)."""
    service = ProjectService(db)
    await service.remove_member(project_id, user_id, current_user)
    return Message(message="Member removed")
