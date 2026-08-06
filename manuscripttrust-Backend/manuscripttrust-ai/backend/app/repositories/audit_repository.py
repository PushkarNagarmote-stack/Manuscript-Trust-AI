"""Audit log repository for immutable audit trail (TICKET-024)."""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional, Sequence

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit import AuditLog
from app.models.enums import AuditAction, AuditStatus
from app.repositories.base import BaseRepository


class AuditRepository(BaseRepository[AuditLog]):
    """Repository for the AuditLog model (append-only)."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize with the AuditLog model."""
        super().__init__(db, AuditLog)

    async def record(
        self,
        *,
        action: AuditAction,
        status: AuditStatus = AuditStatus.SUCCESS,
        user_id: Optional[uuid.UUID] = None,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        error_message: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> AuditLog:
        """Append a new audit log entry.

        Args:
            action: The audited action.
            status: The outcome status.
            user_id: The acting user ID.
            resource_type: The resource type.
            resource_id: The resource ID.
            ip_address: The client IP.
            user_agent: The client user agent.
            error_message: Optional error detail.
            metadata: Arbitrary metadata.

        Returns:
            The created AuditLog.
        """
        return await self.create(
            {
                "action": action,
                "status": status,
                "user_id": user_id,
                "resource_type": resource_type,
                "resource_id": resource_id,
                "ip_address": ip_address,
                "user_agent": user_agent,
                "error_message": error_message,
                "metadata_json": metadata,
            }
        )

    async def list_for_user(
        self,
        user_id: uuid.UUID,
        *,
        skip: int = 0,
        limit: int = 50,
        action: Optional[AuditAction] = None,
    ) -> Sequence[AuditLog]:
        """List audit logs for a user, optionally filtered by action.

        Args:
            user_id: The user UUID.
            skip: Pagination offset.
            limit: Pagination limit.
            action: Optional action filter.

        Returns:
            A sequence of audit logs.
        """
        filters: Dict[str, Any] = {"user_id": user_id}
        if action:
            filters["action"] = action
        return await self.list(
            skip=skip,
            limit=limit,
            order_by=AuditLog.created_at.desc(),
            **filters,
        )

    async def list_all(
        self,
        *,
        skip: int = 0,
        limit: int = 50,
        action: Optional[AuditAction] = None,
        status: Optional[AuditStatus] = None,
    ) -> Sequence[AuditLog]:
        """List audit logs with optional filters.

        Args:
            skip: Pagination offset.
            limit: Pagination limit.
            action: Optional action filter.
            status: Optional status filter.

        Returns:
            A sequence of audit logs.
        """
        filters: Dict[str, Any] = {}
        if action:
            filters["action"] = action
        if status:
            filters["status"] = status
        return await self.list(
            skip=skip,
            limit=limit,
            order_by=AuditLog.created_at.desc(),
            **filters,
        )

    async def cleanup_old(self, retention_days: int) -> int:
        """Purge audit logs older than the retention window.

        Args:
            retention_days: Number of days to retain.

        Returns:
            The number of logs deleted.
        """
        cutoff = datetime.now(timezone.utc) - timedelta(days=retention_days)
        stmt = delete(AuditLog).where(AuditLog.created_at < cutoff)
        result = await self.db.execute(stmt)
        return result.rowcount or 0
