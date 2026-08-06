"""User profile and management API routes (TICKET-001/002/003)."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.dependencies.auth import CurrentUser
from app.dependencies.rbac import require_admin
from app.models.user import User
from app.schemas.common import Message
from app.schemas.user import UserRead, UserUpdate
from app.services.auth_service import AuthService

router = APIRouter(prefix="/users", tags=["users"])


@router.get(
    "/me",
    response_model=UserRead,
    summary="Get the current user's profile",
)
async def get_me(current_user: CurrentUser) -> UserRead:
    """Return the authenticated user's profile."""
    return UserRead.model_validate(current_user)


@router.patch(
    "/me",
    response_model=UserRead,
    summary="Update the current user's profile",
)
async def update_me(
    payload: UserUpdate,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> UserRead:
    """Update the authenticated user's profile."""
    service = AuthService(db)
    user = await service.update_profile(
        current_user, full_name=payload.full_name
    )
    return UserRead.model_validate(user)


@router.get(
    "/{user_id}",
    response_model=UserRead,
    summary="Get a user by ID (admin only)",
    dependencies=[Depends(require_admin)],
)
async def get_user(
    user_id: str,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> UserRead:
    """Admin-only: fetch a user by UUID."""
    import uuid

    from app.models.enums import AuditAction, AuditStatus
    from app.repositories.audit_repository import AuditRepository

    service = AuthService(db)
    uid = uuid.UUID(user_id)
    user = await service.get_user_by_id(uid)
    return UserRead.model_validate(user)


@router.delete(
    "/me",
    response_model=Message,
    summary="Deactivate the current user's account",
)
async def deactivate_account(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Message:
    """Deactivate the current user's account."""
    from datetime import datetime, timezone

    from app.models.enums import UserStatus
    from app.repositories.user_repository import UserRepository

    repo = UserRepository(db)
    await repo.update(
        current_user.id,
        {
            "status": UserStatus.INACTIVE,
            "is_active": False,
        },
    )
    await db.commit()
    return Message(message="Account deactivated")
