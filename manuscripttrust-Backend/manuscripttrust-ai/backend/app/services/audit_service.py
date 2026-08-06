"""Audit logging service (TICKET-024).

Provides an immutable append-only audit trail of security-sensitive and
business actions. Entries are never updated or deleted within the normal
lifecycle; only an administrative retention cleanup may purge old entries.
"""

from __future__ import annotations

import uuid
from typing import Any, Dict, Optional, Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.audit import AuditLog
from app.models.enums import AuditAction, AuditStatus
from app.repositories.audit_repository import AuditRepository
from app.utils.logging import get_logger

logger = get_logger(__name__)


class AuditService:
    """Business logic for recording and querying audit events."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize the service with the audit repository."""
        self.db = db
        self.audit_repo = AuditRepository(db)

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
        """Record an audit event.

        Args:
            action: The audited action.
            status: The outcome status.
            user_id: The acting user ID.
            resource_type: The resource type.
            resource_id: The resource ID.
            ip_address: The client IP address.
            user_agent: The client user agent.
            error_message: Optional error detail.
            metadata: Arbitrary JSON-serializable metadata.

        Returns:
            The created AuditLog.
        """
        entry = await self.audit_repo.record(
            action=action,
            status=status,
            user_id=user_id,
            resource_type=resource_type,
            resource_id=resource_id,
            ip_address=ip_address,
            user_agent=user_agent,
            error_message=error_message,
            metadata=metadata,
        )
        await self.db.commit()
        logger.debug(
            "Audit: action={} status={} user={} resource={}:{}",
            action.value,
            status.value,
            user_id,
            resource_type,
            resource_id,
        )
        return entry

    async def list_for_user(
        self,
        user_id: uuid.UUID,
        *,
        skip: int = 0,
        limit: int = 50,
        action: Optional[AuditAction] = None,
    ) -> Sequence[AuditLog]:
        """List audit entries for a specific user.

        Args:
            user_id: The user UUID.
            skip: Pagination offset.
            limit: Pagination limit.
            action: Optional action filter.

        Returns:
            A list of audit logs.
        """
        return await self.audit_repo.list_for_user(
            user_id, skip=skip, limit=limit, action=action
        )

    async def list_all(
        self,
        *,
        skip: int = 0,
        limit: int = 50,
        action: Optional[AuditAction] = None,
        status: Optional[AuditStatus] = None,
    ) -> Sequence[AuditLog]:
        """List audit entries, optionally filtered.

        Args:
            skip: Pagination offset.
            limit: Pagination limit.
            action: Optional action filter.
            status: Optional status filter.

        Returns:
            A list of audit logs.
        """
        return await self.audit_repo.list_all(
            skip=skip, limit=limit, action=action, status=status
        )

    async def cleanup_old(self) -> int:
        """Purge audit logs older than the configured retention window.

        Returns:
            The number of entries purged.
        """
        deleted = await self.audit_repo.cleanup_old(settings.AUDIT_LOG_RETENTION_DAYS)
        await self.db.commit()
        logger.info("Audit cleanup purged {} entries", deleted)
        return deleted
