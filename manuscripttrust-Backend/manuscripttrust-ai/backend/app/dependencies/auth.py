"""Authentication dependencies (TICKET-002).

Provides the current-user dependency that validates the bearer access token
via the OAuth2 password flow, resolves the user from the database, and
enforces account status.
"""

from __future__ import annotations

import uuid
from typing import Annotated, Optional

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.jwt import decode_token
from app.auth.oauth2 import oauth2_scheme
from app.core.exceptions import (
    AuthenticationError,
    TokenExpiredError,
    TokenInvalidError,
)
from app.database.session import get_db
from app.models.enums import TokenType, UserStatus
from app.models.user import User
from app.repositories.user_repository import UserRepository


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    """Resolve the current user from a bearer access token.

    Args:
        token: The bearer access token.
        db: The async database session.

    Returns:
        The authenticated user.

    Raises:
        AuthenticationError: If the token is invalid or user not found.
    """
    if not token:
        raise AuthenticationError(
            message="Not authenticated",
            details={"reason": "missing_token"},
        )

    try:
        payload = decode_token(token, TokenType.ACCESS)
    except (TokenExpiredError, TokenInvalidError) as exc:
        raise exc

    subject = payload.get("sub")
    if not subject:
        raise TokenInvalidError(details={"reason": "missing_subject"})

    try:
        user_id = uuid.UUID(subject)
    except (ValueError, AttributeError) as exc:
        raise TokenInvalidError(details={"reason": "invalid_subject"}) from exc

    users = UserRepository(db)
    user = await users.get(user_id)
    if user is None:
        raise AuthenticationError(
            message="User no longer exists",
            details={"reason": "user_not_found"},
        )

    if user.status != UserStatus.ACTIVE or not user.is_active:
        raise AuthenticationError(
            message="This account is not active",
            details={"reason": "account_inactive"},
        )

    return user


# Convenience aliases for dependency injection
CurrentUser = Annotated[User, Depends(get_current_user)]
DatabaseSession = Annotated[AsyncSession, Depends(get_db)]


async def get_current_user_optional(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Optional[User]:
    """Resolve the current user if a valid token is present (optional auth).

    Args:
        request: The incoming request.
        db: The async database session.

    Returns:
        The user, or None if unauthenticated.
    """
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.lower().startswith("bearer "):
        return None
    token = auth_header.split(" ", 1)[1].strip()
    try:
        payload = decode_token(token, TokenType.ACCESS)
    except Exception:  # noqa: BLE001
        return None
    subject = payload.get("sub")
    if not subject:
        return None
    try:
        user_id = uuid.UUID(subject)
    except (ValueError, AttributeError):
        return None
    users = UserRepository(db)
    return await users.get(user_id)
