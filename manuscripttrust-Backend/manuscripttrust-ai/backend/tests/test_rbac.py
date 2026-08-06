"""Unit tests for role-based access control utilities (TICKET-003)."""

from __future__ import annotations

import pytest

from app.core.exceptions import AuthorizationError
from app.dependencies.rbac import (
    PROJECT_ROLE_HIERARCHY,
    ROLE_HIERARCHY,
    can_edit_documents,
    can_manage_project,
    can_review,
    check_project_permission,
    has_role,
    is_admin,
    is_project_owner,
)
from app.models.enums import ProjectMemberRole, UserRole


class TestHasRole:
    """System-wide role hierarchy tests."""

    def test_admin_has_all_roles(self) -> None:
        """Admins satisfy every role requirement."""
        from app.models.user import User

        user = User(role=UserRole.ADMIN)
        for role in UserRole:
            assert has_role(user, role) is True

    def test_viewer_cannot_require_editor(self) -> None:
        """A viewer cannot satisfy an editor requirement."""
        from app.models.user import User

        user = User(role=UserRole.VIEWER)
        assert has_role(user, UserRole.EDITOR) is False
        assert has_role(user, UserRole.VIEWER) is True


class TestIsAdmin:
    """Admin check tests."""

    def test_is_admin_true(self) -> None:
        """Admin users are detected as admins."""
        from app.models.user import User

        assert is_admin(User(role=UserRole.ADMIN)) is True

    def test_is_admin_false(self) -> None:
        """Non-admin users are not admins."""
        from app.models.user import User

        assert is_admin(User(role=UserRole.EDITOR)) is False


class TestProjectPermissions:
    """Project-level permission helper tests."""

    def test_check_project_permission_allows(self) -> None:
        """A sufficient role passes the check."""
        check_project_permission(ProjectMemberRole.EDITOR, ProjectMemberRole.EDITOR)

    def test_check_project_permission_denies(self) -> None:
        """An insufficient role raises AuthorizationError."""
        with pytest.raises(AuthorizationError):
            check_project_permission(ProjectMemberRole.VIEWER, ProjectMemberRole.OWNER)

    def test_check_project_permission_no_access(self) -> None:
        """A non-member has no project access."""
        with pytest.raises(AuthorizationError):
            check_project_permission(None, ProjectMemberRole.VIEWER)

    def test_can_manage_project(self) -> None:
        """Only OWNER/ADMIN can manage a project."""
        assert can_manage_project(ProjectMemberRole.OWNER) is True
        assert can_manage_project(ProjectMemberRole.ADMIN) is True
        assert can_manage_project(ProjectMemberRole.VIEWER) is False

    def test_can_edit_documents(self) -> None:
        """Editor or above can edit documents."""
        assert can_edit_documents(ProjectMemberRole.EDITOR) is True
        assert can_edit_documents(ProjectMemberRole.ADMIN) is True
        assert can_edit_documents(ProjectMemberRole.REVIEWER) is False

    def test_can_review(self) -> None:
        """Reviewer or above can review."""
        assert can_review(ProjectMemberRole.REVIEWER) is True
        assert can_review(ProjectMemberRole.VIEWER) is False

    def test_is_project_owner(self) -> None:
        """Only the owner role is detected as owner."""
        assert is_project_owner(ProjectMemberRole.OWNER) is True
        assert is_project_owner(ProjectMemberRole.ADMIN) is False


class TestHierarchies:
    """Hierarchy ordering tests."""

    def test_system_hierarchy_order(self) -> None:
        """System roles are ordered admin > editor > reviewer > viewer."""
        assert ROLE_HIERARCHY[UserRole.ADMIN] > ROLE_HIERARCHY[UserRole.EDITOR] > ROLE_HIERARCHY[UserRole.REVIEWER] > ROLE_HIERARCHY[UserRole.VIEWER]

    def test_project_hierarchy_order(self) -> None:
        """Project roles are ordered owner > admin > editor > reviewer > viewer."""
        assert PROJECT_ROLE_HIERARCHY[ProjectMemberRole.OWNER] > PROJECT_ROLE_HIERARCHY[ProjectMemberRole.ADMIN] > PROJECT_ROLE_HIERARCHY[ProjectMemberRole.EDITOR] > PROJECT_ROLE_HIERARCHY[ProjectMemberRole.REVIEWER] > PROJECT_ROLE_HIERARCHY[ProjectMemberRole.VIEWER]
