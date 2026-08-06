"""Audit log Pydantic schemas (TICKET-024)."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import Field

from app.models.enums import AuditAction, AuditStatus
from app.schemas.common import ORMModel


class AuditLogCreate(ORMModel):
    """Internal payload for creating an audit log entry."""

    action: AuditAction
    status: AuditStatus = AuditStatus.SUCCESS
    user_id: Optional[uuid.UUID] = None
    resource_type: Optional[str] = None
    resource_id: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    error_message: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class AuditLogRead(ORMModel):
    """Audit log representation returned to clients."""

    id: uuid.UUID
    action: AuditAction
    status: AuditStatus
    user_id: Optional[uuid.UUID] = None
    resource_type: Optional[str] = None
    resource_id: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    error_message: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    created_at: datetime


class AuditLogList(ORMModel):
    """Paginated audit log response."""

    items: List[AuditLogRead]
    total: int
    skip: int
    limit: int
