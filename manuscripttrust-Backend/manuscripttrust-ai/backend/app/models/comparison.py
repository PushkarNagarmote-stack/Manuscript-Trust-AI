"""Candidate comparison model for AI version comparison."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import DateTime, Enum, ForeignKey, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.enums import ComparisonStatus, ComparisonType

if TYPE_CHECKING:
    from app.models.document import DocumentVersion
    from app.models.job import AnalysisJob


class CandidateComparison(Base):
    """A comparison between a base and a candidate document version."""

    __tablename__ = "candidate_comparisons"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    analysis_job_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("analysis_jobs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    base_version_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("document_versions.id", ondelete="CASCADE"),
        nullable=False,
    )
    candidate_version_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("document_versions.id", ondelete="CASCADE"),
        nullable=False,
    )
    comparison_type: Mapped[ComparisonType] = mapped_column(
        Enum(ComparisonType, name="comparison_type"),
        default=ComparisonType.FULL,
        nullable=False,
    )
    status: Mapped[ComparisonStatus] = mapped_column(
        Enum(ComparisonStatus, name="comparison_status"),
        default=ComparisonStatus.PENDING,
        nullable=False,
    )
    similarity_score: Mapped[Optional[float]] = mapped_column(nullable=True)
    changes_count: Mapped[Optional[int]] = mapped_column(nullable=True)
    result_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    result_json: Mapped[Optional[dict]] = mapped_column("result", Text, nullable=True)
    started_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    analysis_job: Mapped["AnalysisJob"] = relationship(back_populates="comparisons")
    base_version: Mapped["DocumentVersion"] = relationship(
        foreign_keys=[base_version_id]
    )
    candidate_version: Mapped["DocumentVersion"] = relationship(
        back_populates="comparisons", foreign_keys=[candidate_version_id]
    )

    def __repr__(self) -> str:
        return f"<CandidateComparison id={self.id} status={self.status}>"
