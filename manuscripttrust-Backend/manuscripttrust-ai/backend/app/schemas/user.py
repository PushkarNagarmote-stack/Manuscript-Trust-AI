"""User-related Pydantic schemas (TICKET-001/002)."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import EmailStr, Field

from app.models.enums import UserRole, UserStatus
from app.schemas.common import ORMModel


class UserBase(ORMModel):
    """Base user fields."""

    email: EmailStr
    full_name: str = Field(min_length=1, max_length=255)


class UserCreate(UserBase):
    """Payload for user registration."""

    password: str = Field(min_length=8, max_length=128)


class UserUpdate(ORMModel):
    """Payload for updating user profile."""

    full_name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    password: Optional[str] = Field(default=None, min_length=8, max_length=128)
    avatar_url: Optional[str] = None


class UserRead(ORMModel):
    """User representation returned to clients."""

    id: uuid.UUID
    email: EmailStr
    full_name: str
    role: UserRole
    status: UserStatus
    is_email_verified: bool
    avatar_url: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None


class UserProfile(ORMModel):
    """Extended user profile with token counts."""

    id: uuid.UUID
    email: EmailStr
    full_name: str
    role: UserRole
    status: UserStatus
    is_email_verified: bool
    avatar_url: Optional[str] = None
    last_login_at: Optional[datetime] = None
    created_at: datetime


class UserList(ORMModel):
    """List user response."""

    id: uuid.UUID
    email: EmailStr
    full_name: str
    role: UserRole
    status: UserStatus
    created_at: datetime


class PasswordChange(ORMModel):
    """Payload for changing password."""

    current_password: str
    new_password: str = Field(min_length=8, max_length=128)
