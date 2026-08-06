"""Authentication-related Pydantic schemas (TICKET-002)."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import EmailStr, Field

from app.models.enums import UserStatus
from app.schemas.common import ORMModel
from app.schemas.user import UserRead


class LoginRequest(ORMModel):
    """OAuth2 password-flow login payload."""

    username: str = Field(description="Email or username")
    password: str


class TokenPayload(ORMModel):
    """Content of a JWT token."""

    sub: str
    exp: int
    iat: int
    jti: str
    type: str
    role: Optional[str] = None
    email: Optional[EmailStr] = None


class AccessToken(ORMModel):
    """Access token response."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int
    jti: str


class TokenPair(ORMModel):
    """Full token pair response."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    expires_at: datetime


class RefreshRequest(ORMModel):
    """Payload for refreshing an access token."""

    refresh_token: str = Field(min_length=1)


class RefreshTokenRead(ORMModel):
    """Refresh token representation."""

    id: uuid.UUID
    user_id: uuid.UUID
    jti: str
    expires_at: datetime
    is_revoked: bool
    is_used: bool
    created_at: datetime


class LoginResponse(ORMModel):
    """Full login response with tokens and user."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    expires_at: datetime
    user: UserRead


class LogoutRequest(ORMModel):
    """Payload for logout."""

    refresh_token: Optional[str] = None


class EmailVerificationRequest(ORMModel):
    """Payload for email verification."""

    token: str


class ResendVerificationRequest(ORMModel):
    """Payload to resend verification email."""

    email: EmailStr


class RegistrationResponse(ORMModel):
    """Response after user registration."""

    message: str
    user: UserRead
    email_verification_required: bool
