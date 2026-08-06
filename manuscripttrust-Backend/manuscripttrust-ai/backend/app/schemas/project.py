"""Project-related Pydantic schemas (TICKET-004/005)."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import List, Optional

from pydantic import Field

from app.models.enums import ProjectMemberRole, ProjectMemberStatus, ProjectStatus
from app.schemas.common import ORMModel
from app.schemas.user import UserList


class ProjectCreate(ORMModel):
    """Payload for creating a project."""

    name: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=2000)


class ProjectUpdate(ORMModel):
    """Payload for updating a project."""

    name: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=2000)


class ProjectRead(ORMModel):
    """Project representation returned to clients."""

    id: uuid.UUID
    name: str
    description: Optional[str] = None
    status: ProjectStatus
    owner_id: uuid.UUID
    archived_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    member_count: Optional[int] = None
    document_count: Optional[int] = None


class ProjectWithMembers(ProjectRead):
    """Project representation with members."""

    members: List["ProjectMemberRead"] = []


class ProjectMemberCreate(ORMModel):
    """Payload for inviting a member to a project."""

    email: str
    role: ProjectMemberRole = ProjectMemberRole.VIEWER


class ProjectMemberRead(ORMModel):
    """Member representation within a project."""

    id: uuid.UUID
    project_id: uuid.UUID
    user_id: uuid.UUID
    role: ProjectMemberRole
    status: ProjectMemberStatus
    created_at: datetime
    user: Optional[UserList] = None


class ProjectMemberResponse(ORMModel):
    """Response after adding a member."""

    message: str
    member: ProjectMemberRead


class MemberRoleUpdate(ORMModel):
    """Payload for assigning roles to existing members."""

    user_id: uuid.UUID
    role: ProjectMemberRole


class ProjectList(ORMModel):
    """List response for projects."""

    items: List[ProjectRead]
    total: int


class DashboardResponse(ORMModel):
    """Project dashboard response (TICKET-005)."""

    project_id: uuid.UUID
    uploaded_documents_count: int
    completed_analysis: int
    pending_analysis: int
    reports_count: int
    corrections_count: int
    latest_activity: Optional[dict] = None


class ProjectDetailRead(ProjectRead):
    """Detailed project with members and dashboard stats."""

    members: List[ProjectMemberRead] = []
    dashboard: Optional[DashboardResponse] = None
