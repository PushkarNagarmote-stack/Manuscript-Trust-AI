"""Trust report model representing a generated editorial trust report."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import DateTime, Enum, ForeignKey, Float, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.enums import ReportStatus, TrustLevel

if TYPE_CHECKING:
    from app.models.job import AnalysisJob


class TrustReport(Base):
    """A generated trust/credibility report for a manuscript."""

    __tablename__ = "trust_reports"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    analysis_job_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("analysis_jobs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    trust_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    trust_level: Mapped[Optional[TrustLevel]] = mapped_column(
        Enum(TrustLevel, name="trust_level"), nullable=True
    )
    status: Mapped[ReportStatus] = mapped_column(
        Enum(ReportStatus, name="report_status"),
        default=ReportStatus.GENERATING,
        nullable=False,
    )
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    report_json: Mapped[Optional[dict]] = mapped_column("report", Text, nullable=True)
    generated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    analysis_job: Mapped["AnalysisJob"] = relationship(back_populates="trust_report")

    def __repr__(self) -> str:
        return f"<TrustReport id={self.id} trust_level={self.trust_level}>"
