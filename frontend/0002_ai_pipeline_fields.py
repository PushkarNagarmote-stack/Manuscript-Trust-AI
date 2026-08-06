"""Add AI pipeline integration fields

Revision ID: 0002_ai_pipeline_fields
Revises: 0001_initial
Create Date: 2026-08-07

Integration note: adds the columns Member D's job/timeline/report services
need on top of Member A's original schema (see docstring comments in
app/models/job.py, trust_report.py, correction.py, correction_timeline.py).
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
    # --- analysis_jobs: pipeline stage tracking (TICKET-021/022) ---
    op.add_column(
        "analysis_jobs",
        sa.Column("stage", sa.String(length=50), nullable=True, server_default="queued"),
    )
    op.add_column(
        "analysis_jobs",
        sa.Column("message", sa.Text(), nullable=True),
    )

    # --- trust_reports: on-disk PDF path (TICKET-017/025) ---
    op.add_column(
        "trust_reports",
        sa.Column("file_path", sa.String(length=1000), nullable=True),
    )

    # --- corrections: AI correction-matching fields (TICKET-013/014) ---
    op.add_column(
        "corrections",
        sa.Column("correction_text", sa.Text(), nullable=True),
    )
    op.add_column(
        "corrections",
        sa.Column("original_text", sa.Text(), nullable=True),
    )
    op.add_column(
        "corrections",
        sa.Column("importance", sa.String(length=20), nullable=True),
    )
    op.add_column(
        "corrections",
        sa.Column("final_outcome", sa.String(length=30), nullable=True),
    )
    op.add_column(
        "corrections",
        sa.Column("confidence", sa.Float(), nullable=True),
    )

    # --- correction_timeline: per-version AI match state (TICKET-013/014) ---
    op.add_column(
        "correction_timeline",
        sa.Column(
            "version_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("document_versions.id", ondelete="SET NULL"),
            nullable=True,
        ),
    )
    op.add_column(
        "correction_timeline",
        sa.Column("sequence_order", sa.Integer(), nullable=True),
    )
    op.add_column(
        "correction_timeline",
        sa.Column("state", sa.String(length=30), nullable=True),
    )
    op.add_column(
        "correction_timeline",
        sa.Column("matched_excerpt", sa.Text(), nullable=True),
    )
    op.add_column(
        "correction_timeline",
        sa.Column("similarity", sa.Float(), nullable=True),
    )
    op.add_column(
        "correction_timeline",
        sa.Column("match_confidence", sa.Float(), nullable=True),
    )
    op.add_column(
        "correction_timeline",
        sa.Column("evidence", sa.Text(), nullable=True),
    )


def downgrade() -> None:
    """Downgrade schema from this revision."""
    op.drop_column("correction_timeline", "evidence")
    op.drop_column("correction_timeline", "match_confidence")
    op.drop_column("correction_timeline", "similarity")
    op.drop_column("correction_timeline", "matched_excerpt")
    op.drop_column("correction_timeline", "state")
    op.drop_column("correction_timeline", "sequence_order")
    op.drop_column("correction_timeline", "version_id")

    op.drop_column("corrections", "confidence")
    op.drop_column("corrections", "final_outcome")
    op.drop_column("corrections", "importance")
    op.drop_column("corrections", "original_text")
    op.drop_column("corrections", "correction_text")

    op.drop_column("trust_reports", "file_path")

    op.drop_column("analysis_jobs", "message")
    op.drop_column("analysis_jobs", "stage")