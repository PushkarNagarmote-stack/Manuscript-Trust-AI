"""File metadata model for file validation results and storage info (TICKET-023)."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    ForeignKey,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.enums import FileValidationStatus

if TYPE_CHECKING:
    from app.models.document import DocumentVersion


class FileMetadata(Base):
    """Validated metadata and storage location for an uploaded file."""

    __tablename__ = "file_metadata"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    document_version_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("document_versions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    bucket: Mapped[str] = mapped_column(String(255), nullable=False)
    object_key: Mapped[str] = mapped_column(String(1024), nullable=False)
    storage_backend: Mapped[str] = mapped_column(
        String(50), default="minio", nullable=False
    )
    original_name: Mapped[str] = mapped_column(String(500), nullable=False)
    safe_filename: Mapped[str] = mapped_column(String(500), nullable=False)
    extension: Mapped[str] = mapped_column(String(20), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(255), nullable=False)
    size_bytes: Mapped[int] = mapped_column(nullable=False)
    checksum_sha256: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    validation_status: Mapped[FileValidationStatus] = mapped_column(
        Enum(FileValidationStatus, name="file_validation_status"),
        default=FileValidationStatus.PASSED,
        nullable=False,
    )
    is_duplicate: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    virus_scan_result: Mapped[Optional[str]] = mapped_column(
        String(50), nullable=True
    )
    validation_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    content_type_detected: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    document_version: Mapped["DocumentVersion"] = relationship(
        back_populates="file_metadata"
    )

    def __repr__(self) -> str:
        return (
            f"<FileMetadata id={self.id} object_key={self.object_key} "
            f"status={self.validation_status}>"
        )
