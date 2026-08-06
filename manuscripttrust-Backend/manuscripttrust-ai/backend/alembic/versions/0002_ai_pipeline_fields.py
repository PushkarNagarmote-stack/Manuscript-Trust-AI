"""Add AI pipeline integration fields

Revision ID: 0002_ai_pipeline_fields
Revises: 0001_initial
Create Date: 2026-08-07

Integration note: adds only the genuine gaps between Member A's schema and
Member D's AI pipeline slice — trust_reports.file_path for on-disk PDF
caching (TICKET-025), and a new correction_matches table for AI
correction-matching (TICKET-013/014), which is distinct from the existing
corrections/correction_timeline tables (those track human-edited issues and
their audit trail, not AI match results).
"""
from __future__ import annotations

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = "0002_ai_pipeline_fields"
down_revision: Union[str, None] = "0001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema to this revision."""
    # --- trust_reports: on-disk PDF path (TICKET-017/025) ---
    op.add_column(
        "trust_reports",
        sa.Column("file_path", sa.String(length=1000), nullable=True),
    )

    # --- correction_matches: new table for AI correction-matching (TICKET-013/014) ---
    correction_match_state = postgresql.ENUM(
        "pending", "matched", "not_matched", "confirmed", "rejected",
        name="correction_match_state",
    )
    correction_match_state.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "correction_matches",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("correction_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("document_version_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("sequence_order", sa.Integer(), nullable=True),
        sa.Column(
            "state",
            correction_match_state,
            nullable=False,
            server_default="pending",
        ),
        sa.Column("matched_excerpt", sa.Text(), nullable=True),
        sa.Column("similarity", sa.Float(), nullable=True),
        sa.Column("confidence", sa.Float(), nullable=True),
        sa.Column("evidence", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["correction_id"], ["corrections.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(
            ["document_version_id"], ["document_versions.id"], ondelete="SET NULL"
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_correction_matches_correction_id"),
        "correction_matches",
        ["correction_id"],
    )
    op.create_index(
        op.f("ix_correction_matches_state"),
        "correction_matches",
        ["state"],
    )


def downgrade() -> None:
    """Downgrade schema from this revision."""
    op.drop_index(op.f("ix_correction_matches_state"), table_name="correction_matches")
    op.drop_index(
        op.f("ix_correction_matches_correction_id"), table_name="correction_matches"
    )
    op.drop_table("correction_matches")

    correction_match_state = postgresql.ENUM(
        "pending", "matched", "not_matched", "confirmed", "rejected",
        name="correction_match_state",
    )
    correction_match_state.drop(op.get_bind(), checkfirst=True)

    op.drop_column("trust_reports", "file_path")