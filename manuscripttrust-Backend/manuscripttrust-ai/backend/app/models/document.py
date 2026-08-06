"""Document version model for document upload and version ordering (TICKET-006/007)."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    BigInteger,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.enums import DocumentFormat, DocumentStatus

if TYPE_CHECKING:
    from app.models.change import DocumentChange
    from app.models.comparison import CandidateComparison
    from app.models.file_metadata import FileMetadata
    from app.models.job import AnalysisJob
    from app.models.project import Project
    from app.models.user import User


class DocumentVersion(Base):
    """A single uploaded version of a manuscript document."""

    __tablename__ = "document_versions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    uploaded_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    version_number: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    original_filename: Mapped[str] = mapped_column(String(500), nullable=False)
    stored_filename: Mapped[str] = mapped_column(String(500), nullable=False)
    format: Mapped[DocumentFormat] = mapped_column(
        Enum(DocumentFormat, name="document_format"), nullable=False
    )
    size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    checksum_sha256: Mapped[str] = mapped_column(
        String(64), nullable=False, index=True
    )
    mime_type: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[DocumentStatus] = mapped_column(
        Enum(DocumentStatus, name="document_status"),
        default=DocumentStatus.UPLOADED,
        nullable=False,
    )
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    latest: Mapped[bool] = mapped_column(
        default=False, nullable=False, server_default="false"
    )
    page_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    word_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    content_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    metadata_json: Mapped[Optional[dict]] = mapped_column(
        "metadata", Text, nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    project: Mapped["Project"] = relationship(back_populates="document_versions")
    uploader: Mapped[Optional["User"]] = relationship()
    file_metadata: Mapped[List["FileMetadata"]] = relationship(
        back_populates="document_version",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    analysis_jobs: Mapped[List["AnalysisJob"]] = relationship(back_populates="document")
    changes: Mapped[List["DocumentChange"]] = relationship(
        back_populates="document_version", foreign_keys="DocumentChange.document_version_id"
    )
    comparisons: Mapped[List["CandidateComparison"]] = relationship(
        back_populates="candidate_version",
        foreign_keys="CandidateComparison.candidate_version_id",
    )

    def __repr__(self) -> str:
        return (
            f"<DocumentVersion id={self.id} version={self.version_number} "
            f"format={self.format} status={self.status}>"
        )
