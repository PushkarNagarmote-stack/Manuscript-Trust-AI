"""Document upload and version schemas (TICKET-006/007)."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import List, Optional

from pydantic import Field

from app.models.enums import (
    DocumentFormat,
    DocumentStatus,
    FileValidationStatus,
    UploadStatus,
)
from app.schemas.common import ORMModel


class FileMetadataRead(ORMModel):
    """File metadata representation."""

    id: uuid.UUID
    document_version_id: uuid.UUID
    bucket: str
    object_key: str
    storage_backend: str
    original_name: str
    safe_filename: str
    extension: str
    mime_type: str
    size_bytes: int
    checksum_sha256: str
    validation_status: FileValidationStatus
    is_duplicate: bool
    virus_scan_result: Optional[str] = None
    validation_message: Optional[str] = None
    created_at: datetime


class DocumentVersionRead(ORMModel):
    """Document version representation returned to clients."""

    id: uuid.UUID
    project_id: uuid.UUID
    version_number: int
    title: str
    original_filename: str
    stored_filename: str
    format: DocumentFormat
    size_bytes: int
    checksum_sha256: str
    mime_type: str
    status: DocumentStatus
    display_order: int
    latest: bool
    page_count: Optional[int] = None
    word_count: Optional[int] = None
    uploaded_by: Optional[uuid.UUID] = None
    metadata: Optional[dict] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    file_metadata: Optional[FileMetadataRead] = None


class UploadResult(ORMModel):
    """Result of a single file upload."""

    document: DocumentVersionRead
    message: str


class BulkUploadResult(ORMModel):
    """Result of a multi-file upload."""

    uploaded: List[UploadResult]
    failed: List[dict] = []


class ReorderRequest(ORMModel):
    """Payload for drag-drop version ordering (TICKET-007)."""

    ordered_ids: List[uuid.UUID] = Field(min_length=1)


class ReorderResult(ORMModel):
    """Response after reordering documents."""

    message: str
    ordered_ids: List[uuid.UUID]


class DownloadInfo(ORMModel):
    """Response with a signed download URL."""

    document_id: uuid.UUID
    filename: str
    url: str
    expires_in: int


class UploadProgress(ORMModel):
    """Upload progress acknowledgement."""

    task_id: Optional[str] = None
    status: UploadStatus
    message: str
