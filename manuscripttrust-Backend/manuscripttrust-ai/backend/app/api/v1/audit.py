"""Audit log API routes (TICKET-024)."""

from __future__ import annotations

import uuid
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthorizationError
from app.database.session import get_db
from app.dependencies.auth import CurrentUser
from app.dependencies.rbac import require_admin
from app.models.enums import AuditAction, AuditStatus, UserRole
from app.schemas.audit import AuditLogList, AuditLogRead
from app.services.audit_service import AuditService

router = APIRouter(prefix="/audit", tags=["audit"])


@router.get(
    "",
    response_model=AuditLogList,
    summary="List audit logs (admin only)",
    dependencies=[Depends(require_admin)],
)
async def list_audit_logs(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: CurrentUser,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    action: Optional[AuditAction] = Query(default=None),
    status_filter: Optional[AuditStatus] = Query(default=None, alias="status"),
) -> AuditLogList:
    """Admin-only: list audit entries with optional filters (TICKET-024)."""
    if current_user.role != UserRole.ADMIN:
        raise AuthorizationError(
            "Admin access required", error_code="ADMIN_REQUIRED"
        )
    service = AuditService(db)
    logs = await service.list_all(
        skip=skip, limit=limit, action=action, status=status_filter
    )
    return AuditLogList(
        items=[AuditLogRead.model_validate(log) for log in logs],
        total=len(logs),
        skip=skip,
        limit=limit,
    )


@router.get(
    "/me",
    response_model=AuditLogList,
    summary="List the current user's audit logs",
)
async def list_my_audit_logs(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    action: Optional[AuditAction] = Query(default=None),
) -> AuditLogList:
    """List audit entries for the current user (TICKET-024)."""
    service = AuditService(db)
    logs = await service.list_for_user(
        current_user.id, skip=skip, limit=limit, action=action
    )
    return AuditLogList(
        items=[AuditLogRead.model_validate(log) for log in logs],
        total=len(logs),
        skip=skip,
        limit=limit,
    )
