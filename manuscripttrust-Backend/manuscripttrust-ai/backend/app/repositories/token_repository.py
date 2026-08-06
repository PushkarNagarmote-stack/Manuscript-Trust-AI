"""Refresh token repository for rotation and revocation (TICKET-002)."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.token import RefreshToken
from app.repositories.base import BaseRepository


class TokenRepository(BaseRepository[RefreshToken]):
    """Repository for managing refresh tokens."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize with the RefreshToken model."""
        super().__init__(db, RefreshToken)

    async def get_by_token_hash(self, token_hash: str) -> Optional[RefreshToken]:
        """Fetch a refresh token by its SHA-256 hash.

        Args:
            token_hash: The hashed refresh token.

        Returns:
            The matching token or None.
        """
        return await self.get_by(token_hash=token_hash)

    async def get_by_jti(self, jti: str) -> Optional[RefreshToken]:
        """Fetch a refresh token by its JTI.

        Args:
            jti: The JWT ID.

        Returns:
            The matching token or None.
        """
        return await self.get_by(jti=jti)

    async def revoke(self, token_id: uuid.UUID) -> None:
        """Revoke a refresh token.

        Args:
            token_id: The token's primary key.
        """
        await self.update(
            token_id,
            {
                "is_revoked": True,
                "revoked_at": datetime.now(timezone.utc),
            },
        )

    async def revoke_for_user(self, user_id: uuid.UUID) -> int:
        """Revoke all active tokens for a user (logout-all).

        Args:
            user_id: The user UUID.

        Returns:
            The number of revoked tokens.
        """
        return await self.update_by(
            {"is_revoked": True, "revoked_at": datetime.now(timezone.utc)},
            user_id=user_id,
            is_revoked=False,
        )

    async def rotate(
        self,
        old_token: RefreshToken,
        new_token: RefreshToken,
    ) -> None:
        """Rotate a refresh token by marking the old as used and revoked.

        Args:
            old_token: The previously issued token.
            new_token: The newly issued token.
        """
        # Ensure the new token has a persisted ID before referencing it.
        self.db.add(new_token)
        await self.db.flush()
        await self.update(
            old_token.id,
            {
                "is_used": True,
                "is_revoked": True,
                "revoked_at": datetime.now(timezone.utc),
                "replaced_by_token_id": new_token.id,
            },
        )

    async def list_active_for_user(self, user_id: uuid.UUID) -> list[RefreshToken]:
        """List non-revoked, non-expired tokens for a user.

        Args:
            user_id: The user UUID.

        Returns:
            A list of active refresh tokens.
        """
        stmt = select(RefreshToken).where(
            RefreshToken.user_id == user_id,
            RefreshToken.is_revoked.is_(False),
            RefreshToken.expires_at > datetime.now(timezone.utc),
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def cleanup_expired(self) -> int:
        """Delete expired refresh tokens.

        Returns:
            The number of tokens deleted.
        """
        stmt = delete(RefreshToken).where(
            RefreshToken.expires_at < datetime.now(timezone.utc)
        )
        result = await self.db.execute(stmt)
        return result.rowcount or 0
