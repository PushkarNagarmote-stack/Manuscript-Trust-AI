"""Authentication and user management API routes (TICKET-001/002)."""

from __future__ import annotations

import uuid
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, Request, Response, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.database.session import get_db
from app.dependencies.auth import CurrentUser
from app.schemas.auth import (
    LoginResponse,
    LogoutRequest,
    RefreshRequest,
    TokenPair,
)
from app.schemas.common import Message
from app.schemas.user import PasswordChange, UserCreate, UserRead
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


def _get_client_context(request: Request) -> tuple[Optional[str], Optional[str]]:
    """Extract client IP and user agent from a request."""
    ip = request.client.host if request.client else None
    ua = request.headers.get("user-agent")
    return ip, ua


def _set_refresh_cookie(response: Response, refresh_token: str) -> None:
    """Set the refresh token as a secure HttpOnly cookie."""
    response.set_cookie(
        key=settings.REFRESH_TOKEN_COOKIE_NAME,
        value=refresh_token,
        httponly=settings.REFRESH_TOKEN_COOKIE_HTTPONLY,
        secure=settings.REFRESH_TOKEN_COOKIE_SECURE,
        samesite=settings.REFRESH_TOKEN_COOKIE_SAMESITE,
        path="/",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 3600,
    )


def _clear_refresh_cookie(response: Response) -> None:
    """Clear the refresh token cookie."""
    response.delete_cookie(key=settings.REFRESH_TOKEN_COOKIE_NAME, path="/")


@router.post(
    "/register",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
)
async def register(
    payload: UserCreate,
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    """Register a new user (TICKET-001).

    Returns the created user and whether email verification is required.
    """
    ip, ua = _get_client_context(request)
    service = AuthService(db)
    user, verification_required = await service.register(
        payload, ip_address=ip, user_agent=ua
    )
    return {
        "message": "User registered successfully",
        "user": UserRead.model_validate(user),
        "email_verification_required": verification_required,
    }


@router.post(
    "/login",
    response_model=LoginResponse,
    summary="OAuth2 password flow login",
)
async def login(
    request: Request,
    response: Response,
    db: Annotated[AsyncSession, Depends(get_db)],
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
) -> LoginResponse:
    """Authenticate a user and issue an access + refresh token pair (TICKET-002)."""
    ip, ua = _get_client_context(request)
    service = AuthService(db)
    pair = await service.authenticate(
        form_data.username,
        form_data.password,
        ip_address=ip,
        user_agent=ua,
    )

    # Optionally set the refresh token as a secure cookie.
    _set_refresh_cookie(response, pair.refresh_token)

    # Resolve the user from the access token subject.
    from app.auth.jwt import decode_token
    from app.models.enums import TokenType

    payload = decode_token(pair.access_token, TokenType.ACCESS)
    user = await service.get_user_by_id(uuid.UUID(payload["sub"]))

    return LoginResponse(
        access_token=pair.access_token,
        refresh_token=pair.refresh_token,
        expires_in=pair.expires_in,
        expires_at=pair.expires_at,
        user=UserRead.model_validate(user),
    )


@router.post(
    "/refresh",
    response_model=TokenPair,
    summary="Refresh an access token",
)
async def refresh(
    request: Request,
    response: Response,
    payload: Optional[RefreshRequest] = None,
    db: Annotated[AsyncSession, Depends(get_db)] = None,
) -> TokenPair:
    """Rotate a refresh token and issue a new access + refresh pair."""
    ip, ua = _get_client_context(request)

    # Prefer the HttpOnly cookie if present, else the request body.
    cookie_token = request.cookies.get(settings.REFRESH_TOKEN_COOKIE_NAME)
    refresh_token = cookie_token or (payload.refresh_token if payload else None)

    if not refresh_token:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Refresh token is required",
        )

    service = AuthService(db)
    new_pair = await service.refresh(refresh_token, ip_address=ip, user_agent=ua)
    _set_refresh_cookie(response, new_pair.refresh_token)
    return new_pair


@router.post(
    "/logout",
    response_model=Message,
    summary="Logout the current user",
)
async def logout(
    request: Request,
    response: Response,
    current_user: CurrentUser,
    payload: Optional[LogoutRequest] = None,
    db: Annotated[AsyncSession, Depends(get_db)] = None,
) -> Message:
    """Log out the current user and revoke the refresh token."""
    ip, ua = _get_client_context(request)
    cookie_token = request.cookies.get(settings.REFRESH_TOKEN_COOKIE_NAME)
    body_token = payload.refresh_token if payload else None
    refresh_token = cookie_token or body_token

    service = AuthService(db)
    await service.logout(
        current_user, refresh_token, ip_address=ip, user_agent=ua
    )
    _clear_refresh_cookie(response)
    return Message(message="Logged out successfully")


@router.post(
    "/logout-all",
    response_model=dict,
    summary="Logout all sessions",
)
async def logout_all(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    """Revoke all active refresh tokens for the current user."""
    service = AuthService(db)
    revoked = await service.logout_all(current_user)
    return {"message": "Logged out all sessions", "revoked": revoked}


@router.post(
    "/change-password",
    response_model=Message,
    summary="Change the current user's password",
)
async def change_password(
    payload: PasswordChange,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Message:
    """Change the authenticated user's password."""
    service = AuthService(db)
    await service.change_password(
        current_user, payload.current_password, payload.new_password
    )
    return Message(message="Password changed successfully")


@router.get(
    "/verify-email",
    response_model=Message,
    summary="Verify a user's email (placeholder)",
)
async def verify_email(
    token: str,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Message:
    """Verify a user's email using a verification token."""
    service = AuthService(db)
    await service.verify_email(token)
    return Message(message="Email verified successfully")
