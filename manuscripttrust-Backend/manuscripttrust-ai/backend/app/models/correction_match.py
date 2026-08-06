"""AI correction-matching model, linking a Correction to a document version (TICKET-013/014)."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.enums import CorrectionMatchState

if TYPE_CHECKING:
    from app.models.correction import Correction
    from app.models.document import DocumentVersion


class CorrectionMatch(Base):
    """An AI-generated match between a Correction and a specific document version."""

    __tablename__ = "correction_matches"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    correction_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("corrections.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    document_version_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("document_versions.id", ondelete="SET NULL"),
        nullable=True,
    )
    sequence_order: Mapped[Optional[int]] = mapped_column(nullable=True)
    state: Mapped[CorrectionMatchState] = mapped_column(
        Enum(CorrectionMatchState, name="correction_match_state"),
        default=CorrectionMatchState.PENDING,
        nullable=False,
        index=True,
    )
    matched_excerpt: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    similarity: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    confidence: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    evidence: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    correction: Mapped["Correction"] = relationship(back_populates="matches")
    document_version: Mapped[Optional["DocumentVersion"]] = relationship()

    def __repr__(self) -> str:
        return f"<CorrectionMatch id={self.id} state={self.state}>"