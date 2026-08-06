"""Project service (TICKET-004/005).

Implements project CRUD, member management, role assignment,
ownership validation, and dashboard aggregation.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Optional, Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import (
    AuthorizationError,
    ConflictError,
    NotFoundError,
)
from app.models.enums import (
    AuditAction,
    AuditStatus,
    ProjectMemberRole,
    ProjectMemberStatus,
    ProjectStatus,
)
from app.models.member import ProjectMember
from app.models.project import Project
from app.models.user import User
from app.repositories.audit_repository import AuditRepository
from app.repositories.project_repository import ProjectRepository
from app.repositories.user_repository import UserRepository
from app.utils.logging import get_logger

logger = get_logger(__name__)


class ProjectService:
    """Business logic for project management."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize the service with repositories."""
        self.db = db
        self.projects = ProjectRepository(db)
        self.users = UserRepository(db)
        self.audit = AuditRepository(db)

    # ------------------------------------------------------------------
    # Authorization helpers
    # ------------------------------------------------------------------

    async def _get_owned_project(self, project_id: uuid.UUID, user: User) -> Project:
        """Fetch a project and verify the user owns it.

        Args:
            project_id: The project UUID.
            user: The current user.

        Returns:
            The project.

        Raises:
            NotFoundError: If the project does not exist.
            AuthorizationError: If the user is not the owner.
        """
        project = await self.projects.get_active(project_id)
        if project is None:
            raise NotFoundError("Project not found", error_code="PROJECT_NOT_FOUND")
        if project.owner_id != user.id:
            await self._record_permission_failure(user, project_id, "owner_required")
            raise AuthorizationError(
                "You must be the project owner to perform this action",
                error_code="PROJECT_OWNER_REQUIRED",
            )
        return project

    async def _get_member_role(
        self, project_id: uuid.UUID, user: User
    ) -> Optional[ProjectMemberRole]:
        """Determine the user's role within a project.

        Args:
            project_id: The project UUID.
            user: The current user.

        Returns:
            The project role, or None if not a member.
        """
        if await self.projects.get_active(project_id) is None:
            return None
        project = await self.projects.get(project_id)
        if project is not None and project.owner_id == user.id:
            return ProjectMemberRole.OWNER
        member = await self.projects.get_member(project_id, user.id)
        return member.role if member else None

    async def _require_role(
        self,
        project_id: uuid.UUID,
        user: User,
        allowed_roles: set[ProjectMemberRole],
        *,
        action: str,
    ) -> Project:
        """Require the user to hold one of the allowed project roles.

        Args:
            project_id: The project UUID.
            user: The current user.
            allowed_roles: Roles permitted to perform the action.
            action: Action description for audit.

        Returns:
            The project.

        Raises:
            AuthorizationError: If the role is insufficient.
        """
        project = await self.projects.get_active(project_id)
        if project is None:
            raise NotFoundError("Project not found", error_code="PROJECT_NOT_FOUND")

        role = await self._get_member_role(project_id, user)
        if role is None or role not in allowed_roles:
            await self._record_permission_failure(
                user, project_id, f"role_required_{action}"
            )
            raise AuthorizationError(
                "Insufficient permissions to perform this action",
                error_code="INSUFFICIENT_PROJECT_ROLE",
                details={"required_roles": [r.value for r in allowed_roles]},
            )
        return project

    async def _record_permission_failure(
        self, user: User, project_id: uuid.UUID, reason: str
    ) -> None:
        """Record a permission failure in the audit log.

        Args:
            user: The current user.
            project_id: The project UUID.
            reason: The failure reason.
        """
        await self.audit.record(
            action=AuditAction.PERMISSION_FAILURE,
            status=AuditStatus.DENIED,
            user_id=user.id,
            resource_type="project",
            resource_id=str(project_id),
            metadata={"reason": reason},
        )
        await self.db.commit()

    # ------------------------------------------------------------------
    # Project CRUD (TICKET-004)
    # ------------------------------------------------------------------

    async def create_project(
        self, name: str, description: Optional[str], owner: User
    ) -> Project:
        """Create a new project owned by the user.

        Args:
            name: Project name.
            description: Optional description.
            owner: The owning user.

        Returns:
            The created project.
        """
        project = await self.projects.create(
            {
                "owner_id": owner.id,
                "name": name.strip(),
                "description": description,
                "status": ProjectStatus.ACTIVE,
            }
        )
        # Owner is implicitly a member with OWNER role.
        await self.projects.add_member(
            {
                "project_id": project.id,
                "user_id": owner.id,
                "role": ProjectMemberRole.OWNER,
                "status": ProjectMemberStatus.ACTIVE,
                "joined_at": datetime.now(timezone.utc),
                "invited_at": datetime.now(timezone.utc),
            }
        )
        await self.db.commit()
        await self.db.refresh(project)

        await self.audit.record(
            action=AuditAction.PROJECT_CREATE,
            status=AuditStatus.SUCCESS,
            user_id=owner.id,
            resource_type="project",
            resource_id=str(project.id),
            metadata={"name": project.name},
        )
        await self.db.commit()

        logger.info("Project created: {} by {}", project.id, owner.email)
        return project

    async def get_project(self, project_id: uuid.UUID, user: User) -> Project:
        """Fetch a single project the user can access.

        Args:
            project_id: The project UUID.
            user: The current user.

        Returns:
            The project.
        """
        project = await self._require_role(
            project_id,
            user,
            {role for role in ProjectMemberRole},
            action="view",
        )
        return project

    async def list_projects(
        self,
        user: User,
        *,
        skip: int = 0,
        limit: int = 50,
        include_archived: bool = False,
    ) -> Sequence[Project]:
        """List projects accessible to the user.

        Args:
            user: The current user.
            skip: Pagination offset.
            limit: Pagination limit.
            include_archived: Whether to include archived projects.

        Returns:
            A sequence of projects.
        """
        return await self.projects.list_for_user(
            user.id,
            skip=skip,
            limit=limit,
            include_archived=include_archived,
        )

    async def update_project(
        self,
        project_id: uuid.UUID,
        user: User,
        *,
        name: Optional[str] = None,
        description: Optional[str] = None,
    ) -> Project:
        """Update a project's details.

        Args:
            project_id: The project UUID.
            user: The current user.
            name: Optional new name.
            description: Optional new description.

        Returns:
            The updated project.
        """
        project = await self._require_role(
            project_id,
            user,
            {ProjectMemberRole.OWNER, ProjectMemberRole.ADMIN},
            action="update",
        )
        updates: dict = {}
        if name is not None:
            updates["name"] = name.strip()
        if description is not None:
            updates["description"] = description

        if updates:
            await self.projects.update(project.id, updates)
            await self.db.commit()
            await self.db.refresh(project)

        await self.audit.record(
            action=AuditAction.PROJECT_UPDATE,
            status=AuditStatus.SUCCESS,
            user_id=user.id,
            resource_type="project",
            resource_id=str(project.id),
            metadata={"updated_fields": list(updates.keys())},
        )
        await self.db.commit()
        return project

    async def archive_project(self, project_id: uuid.UUID, user: User) -> Project:
        """Archive a project.

        Args:
            project_id: The project UUID.
            user: The current user.

        Returns:
            The archived project.
        """
        project = await self._get_owned_project(project_id, user)
        await self.projects.update(
            project.id,
            {
                "status": ProjectStatus.ARCHIVED,
                "archived_at": datetime.now(timezone.utc),
            },
        )
        await self.db.commit()
        await self.db.refresh(project)

        await self.audit.record(
            action=AuditAction.PROJECT_ARCHIVE,
            status=AuditStatus.SUCCESS,
            user_id=user.id,
            resource_type="project",
            resource_id=str(project.id),
        )
        await self.db.commit()
        return project

    async def restore_project(self, project_id: uuid.UUID, user: User) -> Project:
        """Restore an archived project.

        Args:
            project_id: The project UUID.
            user: The current user.

        Returns:
            The restored project.

        Raises:
            NotFoundError: If the project does not exist.
            AuthorizationError: If the user is not the owner.
        """
        # Fetch the project even if archived (not deleted).
        project = await self.projects.get_by(id=project_id)
        if project is None or project.status == ProjectStatus.DELETED:
            raise NotFoundError("Project not found", error_code="PROJECT_NOT_FOUND")
        if project.owner_id != user.id:
            await self._record_permission_failure(user, project_id, "owner_required")
            raise AuthorizationError(
                "You must be the project owner to perform this action",
                error_code="PROJECT_OWNER_REQUIRED",
            )
        if project.status != ProjectStatus.ARCHIVED:
            return project

        await self.projects.update(
            project.id,
            {"status": ProjectStatus.ACTIVE, "archived_at": None},
        )
        await self.db.commit()
        await self.db.refresh(project)

        await self.audit.record(
            action=AuditAction.PROJECT_RESTORE,
            status=AuditStatus.SUCCESS,
            user_id=user.id,
            resource_type="project",
            resource_id=str(project.id),
        )
        await self.db.commit()
        return project

    async def delete_project(self, project_id: uuid.UUID, user: User) -> None:
        """Soft-delete a project.

        Args:
            project_id: The project UUID.
            user: The current user.
        """
        project = await self._get_owned_project(project_id, user)
        await self.projects.update(
            project.id,
            {
                "status": ProjectStatus.DELETED,
                "deleted_at": datetime.now(timezone.utc),
            },
        )
        await self.db.commit()

        await self.audit.record(
            action=AuditAction.PROJECT_DELETE,
            status=AuditStatus.SUCCESS,
            user_id=user.id,
            resource_type="project",
            resource_id=str(project.id),
        )
        await self.db.commit()

    # ------------------------------------------------------------------
    # Member management (TICKET-004)
    # ------------------------------------------------------------------

    async def invite_member(
        self,
        project_id: uuid.UUID,
        email: str,
        role: ProjectMemberRole,
        user: User,
    ) -> ProjectMember:
        """Invite a member to a project by email.

        Args:
            project_id: The project UUID.
            email: The invitee's email.
            role: The role to assign.
            user: The current user.

        Returns:
            The created membership.

        Raises:
            NotFoundError: If the invitee is not a registered user.
            ConflictError: If already a member.
        """
        await self._require_role(
            project_id,
            user,
            {ProjectMemberRole.OWNER, ProjectMemberRole.ADMIN},
            action="invite",
        )
        invitee = await self.users.get_by_email(email.lower().strip())
        if invitee is None:
            raise NotFoundError(
                "No registered user found with this email",
                error_code="USER_NOT_FOUND",
            )

        existing = await self.projects.get_member(project_id, invitee.id)
        if existing is not None:
            raise ConflictError(
                "User is already a member of this project",
                error_code="MEMBER_EXISTS",
            )

        member = await self.projects.add_member(
            {
                "project_id": project_id,
                "user_id": invitee.id,
                "role": role,
                "status": ProjectMemberStatus.ACTIVE,
                "invited_by": user.id,
                "invited_at": datetime.now(timezone.utc),
                "joined_at": datetime.now(timezone.utc),
            }
        )
        await self.db.commit()
        await self.db.refresh(member)

        await self.audit.record(
            action=AuditAction.MEMBER_INVITE,
            status=AuditStatus.SUCCESS,
            user_id=user.id,
            resource_type="project",
            resource_id=str(project_id),
            metadata={"invitee": email, "role": role.value},
        )
        await self.db.commit()
        return member

    async def update_member_role(
        self,
        project_id: uuid.UUID,
        target_user_id: uuid.UUID,
        role: ProjectMemberRole,
        user: User,
    ) -> ProjectMember:
        """Assign a role to an existing member.

        Args:
            project_id: The project UUID.
            target_user_id: The member's user ID.
            role: The new role.
            user: The current user.

        Returns:
            The updated member.
        """
        project = await self._require_role(
            project_id,
            user,
            {ProjectMemberRole.OWNER, ProjectMemberRole.ADMIN},
            action="role_change",
        )
        if target_user_id == project.owner_id:
            raise AuthorizationError(
                "Cannot change the owner's role", error_code="OWNER_ROLE_IMMUTABLE"
            )

        member = await self.projects.get_member(project_id, target_user_id)
        if member is None:
            raise NotFoundError("Member not found", error_code="MEMBER_NOT_FOUND")

        old_role = member.role
        member = await self.projects.update_member_role(
            project_id, target_user_id, role
        )
        await self.db.commit()
        await self.db.refresh(member)

        await self.audit.record(
            action=AuditAction.MEMBER_ROLE_CHANGE,
            status=AuditStatus.SUCCESS,
            user_id=user.id,
            resource_type="project",
            resource_id=str(project_id),
            metadata={
                "target_user": str(target_user_id),
                "old_role": old_role.value,
                "new_role": role.value,
            },
        )
        await self.db.commit()
        return member

    async def remove_member(
        self, project_id: uuid.UUID, target_user_id: uuid.UUID, user: User
    ) -> None:
        """Remove a member from a project.

        Args:
            project_id: The project UUID.
            target_user_id: The member's user ID.
            user: The current user.
        """
        project = await self._require_role(
            project_id,
            user,
            {ProjectMemberRole.OWNER, ProjectMemberRole.ADMIN},
            action="remove_member",
        )
        if target_user_id == project.owner_id:
            raise AuthorizationError(
                "Cannot remove the project owner", error_code="OWNER_NOT_REMOVABLE"
            )
        removed = await self.projects.remove_member(project_id, target_user_id)
        if not removed:
            raise NotFoundError("Member not found", error_code="MEMBER_NOT_FOUND")
        await self.db.commit()

        await self.audit.record(
            action=AuditAction.MEMBER_REMOVE,
            status=AuditStatus.SUCCESS,
            user_id=user.id,
            resource_type="project",
            resource_id=str(project_id),
            metadata={"target_user": str(target_user_id)},
        )
        await self.db.commit()

    async def list_members(
        self, project_id: uuid.UUID, user: User
    ) -> Sequence[ProjectMember]:
        """List members of a project.

        Args:
            project_id: The project UUID.
            user: The current user.

        Returns:
            A sequence of project members.
        """
        await self._require_role(
            project_id,
            user,
            {role for role in ProjectMemberRole},
            action="view_members",
        )
        return await self.projects.get_members(project_id)

    # ------------------------------------------------------------------
    # Dashboard (TICKET-005)
    # ------------------------------------------------------------------

    async def get_dashboard(self, project_id: uuid.UUID, user: User) -> dict:
        """Generate the project dashboard aggregation.

        Args:
            project_id: The project UUID.
            user: The current user.

        Returns:
            A dict of aggregated dashboard statistics.
        """
        await self._require_role(
            project_id,
            user,
            {role for role in ProjectMemberRole},
            action="view_dashboard",
        )
        return await self.projects.get_dashboard_stats(project_id)
