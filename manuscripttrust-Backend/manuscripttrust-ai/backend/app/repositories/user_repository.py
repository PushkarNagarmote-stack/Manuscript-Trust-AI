"""User repository with authentication-focused queries (TICKET-001/002/003)."""

from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """Repository for the User model."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize with the User model."""
        super().__init__(db, User)

    async def get_by_email(self, email: str) -> Optional[User]:
        """Fetch a user by email (case-insensitive).

        Args:
            email: The email address.

        Returns:
            The matching user or None.
        """
        stmt = select(User).where(User.email == email.lower())
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def email_exists(self, email: str) -> bool:
        """Check whether an email is already registered.

        Args:
            email: The email address.

        Returns:
            True if the email is already in use.
        """
        return await self.exists(email=email.lower())

    async def get_by_email_verification_token(self, token: str) -> Optional[User]:
        """Fetch a user by their email verification token.

        Args:
            token: The verification token.

        Returns:
            The matching user or None.
        """
        return await self.get_by(email_verification_token=token)

    async def get_by_id(self, user_id: uuid.UUID) -> Optional[User]:
        """Fetch a user by primary key.

        Args:
            user_id: The user UUID.

        Returns:
            The user or None.
        """
        return await self.get(user_id)

    async def update_last_login(self, user_id: uuid.UUID) -> None:
        """Record the user's last login timestamp.

        Args:
            user_id: The user UUID.
        """
        from datetime import datetime, timezone

        await self.update(
            user_id, {"last_login_at": datetime.now(timezone.utc)}
        )
