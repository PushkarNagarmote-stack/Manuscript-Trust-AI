"""Correction timeline model for immutable audit of correction history."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import DateTime, Enum, ForeignKey, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.enums import CorrectionTimelineAction

if TYPE_CHECKING:
    from app.models.correction import Correction
    from app.models.user import User


class CorrectionTimeline(Base):
    """An immutable event in a correction's lifecycle."""

    __tablename__ = "correction_timeline"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    correction_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("corrections.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    actor_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    action: Mapped[CorrectionTimelineAction] = mapped_column(
        Enum(CorrectionTimelineAction, name="correction_timeline_action"),
        nullable=False,
    )
    old_value: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    new_value: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    comment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    correction: Mapped["Correction"] = relationship(back_populates="timeline")
    actor: Mapped[Optional["User"]] = relationship()

    def __repr__(self) -> str:
        return f"<CorrectionTimeline id={self.id} action={self.action}>"
