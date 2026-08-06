"""Analysis job model for background analysis tasks."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import DateTime, Enum, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.enums import AnalysisStatus, AnalysisType

if TYPE_CHECKING:
    from app.models.change import DocumentChange
    from app.models.comparison import CandidateComparison
    from app.models.document import DocumentVersion
    from app.models.project import Project
    from app.models.recommendation import Recommendation
    from app.models.trust_report import TrustReport
    from app.models.user import User


class AnalysisJob(Base):
    """A background analysis job (comparison, correction tracking, etc.)."""

    __tablename__ = "analysis_jobs"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    document_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("document_versions.id", ondelete="SET NULL"),
        nullable=True,
    )
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    analysis_type: Mapped[AnalysisType] = mapped_column(
        Enum(AnalysisType, name="analysis_type"), nullable=False
    )
    status: Mapped[AnalysisStatus] = mapped_column(
        Enum(AnalysisStatus, name="analysis_status"),
        default=AnalysisStatus.PENDING,
        nullable=False,
        index=True,
    )
    progress: Mapped[int] = mapped_column(default=0, nullable=False)
    celery_task_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    params_json: Mapped[Optional[dict]] = mapped_column("params", Text, nullable=True)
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
    project: Mapped["Project"] = relationship()
    document: Mapped[Optional["DocumentVersion"]] = relationship(
        back_populates="analysis_jobs"
    )
    user: Mapped[Optional["User"]] = relationship(back_populates="analysis_jobs")
    changes: Mapped[List["DocumentChange"]] = relationship(
        back_populates="analysis_job",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    comparisons: Mapped[List["CandidateComparison"]] = relationship(
        back_populates="analysis_job",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    recommendations: Mapped[List["Recommendation"]] = relationship(
        back_populates="analysis_job",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    trust_report: Mapped[Optional["TrustReport"]] = relationship(
        back_populates="analysis_job",
        cascade="all, delete-orphan",
        passive_deletes=True,
        uselist=False,
    )

    def __repr__(self) -> str:
        return f"<AnalysisJob id={self.id} type={self.analysis_type} status={self.status}>"
