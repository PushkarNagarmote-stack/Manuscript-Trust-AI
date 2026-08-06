"""Document upload and version ordering API routes (TICKET-006/007)."""

from __future__ import annotations

import uuid
from typing import Annotated, List, Optional

from fastapi import APIRouter, Depends, File, Query, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.dependencies.auth import CurrentUser
from app.schemas.common import Message
from app.schemas.document import (
    BulkUploadResult,
    DocumentVersionRead,
    DownloadInfo,
    ReorderRequest,
    ReorderResult,
    UploadProgress,
    UploadResult,
)
from app.services.document_service import UploadService

router = APIRouter(prefix="/projects/{project_id}/documents", tags=["documents"])


@router.post(
    "/upload",
    response_model=UploadResult,
    status_code=status.HTTP_201_CREATED,
    summary="Upload a single document",
)
async def upload_document(
    project_id: uuid.UUID,
    current_user: CurrentUser,
    file: Annotated[UploadFile, File(...)],
    title: Optional[str] = Query(default=None),
    db: Annotated[AsyncSession, Depends(get_db)] = None,
) -> UploadResult:
    """Upload a single validated document synchronously (TICKET-006)."""
    service = UploadService(db)
    document = await service.upload_single(
        project_id, file, current_user, title=title
    )
    return UploadResult(
        document=DocumentVersionRead.model_validate(document),
        message="Document uploaded successfully",
    )


@router.post(
    "/upload/multiple",
    response_model=BulkUploadResult,
    status_code=status.HTTP_201_CREATED,
    summary="Upload multiple documents",
)
async def upload_multiple(
    project_id: uuid.UUID,
    current_user: CurrentUser,
    files: Annotated[List[UploadFile], File(...)],
    db: Annotated[AsyncSession, Depends(get_db)] = None,
) -> BulkUploadResult:
    """Upload multiple validated documents (TICKET-006)."""
    service = UploadService(db)
    result = await service.upload_many(project_id, files, current_user)
    return BulkUploadResult(
        uploaded=[
            UploadResult(
                document=DocumentVersionRead.model_validate(item["document"]),
                message=item.get("message", "uploaded"),
            )
            for item in result.get("uploaded", [])
        ],
        failed=result.get("failed", []),
    )


@router.post(
    "/upload/async",
    response_model=UploadProgress,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Queue an async document upload",
)
async def upload_async(
    project_id: uuid.UUID,
    current_user: CurrentUser,
    file: Annotated[UploadFile, File(...)],
    title: Optional[str] = Query(default=None),
    db: Annotated[AsyncSession, Depends(get_db)] = None,
) -> UploadProgress:
    """Queue a document upload for background processing via Celery (TICKET-006)."""
    service = UploadService(db)
    task_id = await service.queue_async_upload(
        project_id, file, current_user, title=title
    )
    return UploadProgress(
        task_id=task_id,
        status="queued",
        message="Upload queued for background processing",
    )


@router.get(
    "",
    response_model=List[DocumentVersionRead],
    summary="List documents in a project",
)
async def list_documents(
    project_id: uuid.UUID,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
) -> List[DocumentVersionRead]:
    """List documents in a project (TICKET-006)."""
    service = UploadService(db)
    documents = await service.list_documents(
        project_id, current_user, skip=skip, limit=limit
    )
    return [DocumentVersionRead.model_validate(d) for d in documents]


@router.get(
    "/{document_id}",
    response_model=DocumentVersionRead,
    summary="Get a single document",
)
async def get_document(
    project_id: uuid.UUID,
    document_id: uuid.UUID,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> DocumentVersionRead:
    """Fetch a single document (TICKET-006)."""
    service = UploadService(db)
    document = await service.get_document(project_id, document_id, current_user)
    return DocumentVersionRead.model_validate(document)


@router.get(
    "/{document_id}/download",
    response_model=DownloadInfo,
    summary="Get a signed download URL",
)
async def download_document(
    project_id: uuid.UUID,
    document_id: uuid.UUID,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> DownloadInfo:
    """Generate a signed download URL for a document (TICKET-006/023)."""
    service = UploadService(db)
    info = await service.get_download_info(project_id, document_id, current_user)
    return DownloadInfo(**info)


@router.post(
    "/reorder",
    response_model=ReorderResult,
    summary="Persist drag-drop version ordering",
)
async def reorder_documents(
    project_id: uuid.UUID,
    payload: ReorderRequest,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ReorderResult:
    """Persist a drag-drop ordering of document versions (TICKET-007)."""
    service = UploadService(db)
    ordered_ids = await service.reorder_documents(
        project_id, payload.ordered_ids, current_user
    )
    return ReorderResult(
        message="Document order updated",
        ordered_ids=ordered_ids,
    )


@router.delete(
    "/{document_id}",
    response_model=Message,
    summary="Delete a document",
)
async def delete_document(
    project_id: uuid.UUID,
    document_id: uuid.UUID,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Message:
    """Delete a document and its stored object (TICKET-006)."""
    service = UploadService(db)
    await service.delete_document(project_id, document_id, current_user)
    return Message(message="Document deleted")
