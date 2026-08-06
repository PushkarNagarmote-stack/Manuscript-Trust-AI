"""Role-Based Access Control dependencies and utilities (TICKET-003).

Defines permission decorators, role middleware helpers, permission
dependency injection, and reusable authorization utilities for both
system-wide roles (UserRole) and project-level roles (ProjectMemberRole).
"""

from __future__ import annotations

import functools
from typing import Annotated, Any, Callable, Optional, Set

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthorizationError
from app.database.session import get_db
from app.dependencies.auth import CurrentUser
from app.models.enums import ProjectMemberRole, UserRole
from app.models.user import User
from app.repositories.project_repository import ProjectRepository

# ---------------------------------------------------------------------------
# System-wide role hierarchy
# ---------------------------------------------------------------------------

# Role hierarchy: admin > editor > reviewer > viewer
ROLE_HIERARCHY: dict[UserRole, int] = {
    UserRole.VIEWER: 1,
    UserRole.REVIEWER: 2,
    UserRole.EDITOR: 3,
    UserRole.ADMIN: 4,
}

# Admin has all permissions
ADMIN_ROLES: Set[UserRole] = {UserRole.ADMIN}


def has_role(user: User, required_role: UserRole) -> bool:
    """Check whether a user holds at least the required system role.

    Args:
        user: The user.
        required_role: The minimum required role.

    Returns:
        True if the user's role is at or above the required role.
    """
    return ROLE_HIERARCHY.get(user.role, 0) >= ROLE_HIERARCHY.get(required_role, 0)


def require_role(required_role: UserRole) -> Callable[[CurrentUser], None]:
    """Dependency factory enforcing a minimum system-wide role.

    Args:
        required_role: The minimum required role.

    Returns:
        A FastAPI dependency callable.
    """

    def _dependency(user: CurrentUser) -> None:
        if not has_role(user, required_role):
            raise AuthorizationError(
                f"Requires at least {required_role.value} role",
                error_code="INSUFFICIENT_ROLE",
                details={"required_role": required_role.value},
            )

    return _dependency


# Role-specific dependency factories
require_admin = require_role(UserRole.ADMIN)
require_editor = require_role(UserRole.EDITOR)
require_reviewer = require_role(UserRole.REVIEWER)
require_authenticated = require_role(UserRole.VIEWER)


# ---------------------------------------------------------------------------
# Permission decorators
# ---------------------------------------------------------------------------

def permission_required(required_role: UserRole) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Decorator enforcing a minimum system-wide role on an endpoint.

    Args:
        required_role: The minimum required role.

    Returns:
        A decorator that wraps the endpoint with the role check.
    """

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            user: Optional[User] = kwargs.get("current_user") or kwargs.get("user")
            if user is None or not has_role(user, required_role):
                raise AuthorizationError(
                    f"Requires at least {required_role.value} role",
                    error_code="INSUFFICIENT_ROLE",
                    details={"required_role": required_role.value},
                )
            return await func(*args, **kwargs)

        return wrapper

    return decorator


# ---------------------------------------------------------------------------
# Project-level authorization
# ---------------------------------------------------------------------------

PROJECT_ROLE_HIERARCHY: dict[ProjectMemberRole, int] = {
    ProjectMemberRole.VIEWER: 1,
    ProjectMemberRole.REVIEWER: 2,
    ProjectMemberRole.EDITOR: 3,
    ProjectMemberRole.ADMIN: 4,
    ProjectMemberRole.OWNER: 5,
}


async def get_user_project_role(
    db: AsyncSession, project_id: Any, user_id: Any
) -> Optional[ProjectMemberRole]:
    """Resolve a user's role within a project.

    Args:
        db: The async database session.
        project_id: The project UUID.
        user_id: The user UUID.

    Returns:
        The project role, or None if not a member.
    """
    projects = ProjectRepository(db)
    project = await projects.get(project_id)
    if project is not None and project.owner_id == user_id:
        return ProjectMemberRole.OWNER
    member = await projects.get_member(project_id, user_id)
    return member.role if member else None


def require_project_role(
    min_role: ProjectMemberRole, *, project_id_param: str = "project_id"
) -> Callable[..., Any]:
    """Dependency factory enforcing a minimum project-level role.

    Reads the project_id from path parameters, resolves the current user's
    role in the project, and denies access if the role is insufficient.

    Args:
        min_role: The minimum required project role.
        project_id_param: The route parameter name holding the project ID.

    Returns:
        A FastAPI dependency callable.
    """

    async def _dependency(
        request: Request,
        db: Annotated[AsyncSession, Depends(get_db)],
        current_user: CurrentUser,
    ) -> None:
        project_id = request.path_params.get(project_id_param)
        if project_id is None:
            raise AuthorizationError(
                "Missing project context",
                error_code="PROJECT_CONTEXT_MISSING",
            )
        user_role = await get_user_project_role(db, project_id, current_user.id)
        check_project_permission(user_role, min_role)

    return _dependency


def check_project_permission(
    user_role: Optional[ProjectMemberRole],
    min_role: ProjectMemberRole,
    *,
    action: str = "perform this action",
) -> None:
    """Reusable project-permission check utility.

    Args:
        user_role: The user's project role (or None).
        min_role: The minimum required role.
        action: Description of the attempted action.

    Raises:
        AuthorizationError: If the user lacks the required role.
    """
    if user_role is None:
        raise AuthorizationError(
            "You do not have access to this project",
            error_code="PROJECT_ACCESS_DENIED",
        )
    if PROJECT_ROLE_HIERARCHY.get(user_role, 0) < PROJECT_ROLE_HIERARCHY.get(min_role, 0):
        raise AuthorizationError(
            f"Insufficient permissions to {action}",
            error_code="INSUFFICIENT_PROJECT_ROLE",
            details={"required_role": min_role.value, "user_role": user_role.value},
        )


# ---------------------------------------------------------------------------
# Reusable authorization utilities
# ---------------------------------------------------------------------------

def is_admin(user: User) -> bool:
    """Return True if the user is an admin.

    Args:
        user: The user.

    Returns:
        True if the user role is ADMIN.
    """
    return user.role == UserRole.ADMIN


def is_project_owner(user_role: Optional[ProjectMemberRole]) -> bool:
    """Return True if the user holds the OWNER project role.

    Args:
        user_role: The user's project role.

    Returns:
        True if OWNER.
    """
    return user_role == ProjectMemberRole.OWNER


def can_manage_project(user_role: Optional[ProjectMemberRole]) -> bool:
    """Return True if the user can manage project settings/members.

    Args:
        user_role: The user's project role.

    Returns:
        True if OWNER or ADMIN.
    """
    return user_role in {ProjectMemberRole.OWNER, ProjectMemberRole.ADMIN}


def can_edit_documents(user_role: Optional[ProjectMemberRole]) -> bool:
    """Return True if the user can edit/upload documents.

    Args:
        user_role: The user's project role.

    Returns:
        True if the role is at least EDITOR.
    """
    if user_role is None:
        return False
    return PROJECT_ROLE_HIERARCHY[user_role] >= PROJECT_ROLE_HIERARCHY[ProjectMemberRole.EDITOR]


def can_review(user_role: Optional[ProjectMemberRole]) -> bool:
    """Return True if the user can review documents.

    Args:
        user_role: The user's project role.

    Returns:
        True if the role is at least REVIEWER.
    """
    if user_role is None:
        return False
    return PROJECT_ROLE_HIERARCHY[user_role] >= PROJECT_ROLE_HIERARCHY[ProjectMemberRole.REVIEWER]
