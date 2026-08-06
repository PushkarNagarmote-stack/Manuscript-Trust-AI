"""Initial schema for ManuscriptTrust AI.

Revision ID: 0001_initial
Revises:
Create Date: 2025-01-01 00:00:00.000000

"""
from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "0001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create the initial schema."""

    # --- Enum types (member names match the Python enums in app.models.enums) ---
    enums = {
        "user_role": ["ADMIN", "EDITOR", "REVIEWER", "VIEWER"],
        "token_type": ["ACCESS", "REFRESH"],
        "user_status": ["ACTIVE", "INACTIVE", "SUSPENDED", "DELETED"],
        "project_status": ["ACTIVE", "ARCHIVED", "DELETED"],
        "project_member_role": ["OWNER", "ADMIN", "EDITOR", "REVIEWER", "VIEWER"],
        "project_member_status": ["INVITED", "ACTIVE", "REMOVED"],
        "document_format": ["DOCX", "PDF", "EPUB", "INDD", "TXT"],
        "document_status": ["UPLOADING", "UPLOADED", "PROCESSING", "PROCESSED", "FAILED"],
        "upload_status": ["QUEUED", "PROCESSING", "COMPLETED", "FAILED"],
        "file_validation_status": ["PASSED", "FAILED", "SUSPICIOUS"],
        "analysis_status": ["PENDING", "QUEUED", "RUNNING", "COMPLETED", "FAILED", "CANCELLED"],
        "analysis_type": ["COMPARISON", "CORRECTION_TRACKING", "RECOMMENDATION", "TRUST_REPORT"],
        "change_type": ["ADDITION", "DELETION", "MODIFICATION", "MOVEMENT", "FORMATTING"],
        "change_status": ["DETECTED", "REVIEWED", "ACCEPTED", "REJECTED"],
        "correction_status": ["OPEN", "IN_PROGRESS", "RESOLVED", "CLOSED"],
        "correction_timeline_action": ["CREATED", "UPDATED", "STATUS_CHANGED", "COMMENTED", "RESOLVED", "REOPENED"],
        "trust_level": ["HIGH", "MEDIUM", "LOW"],
        "report_status": ["GENERATING", "READY", "FAILED"],
        "audit_action": [
            "REGISTRATION",
            "LOGIN",
            "LOGOUT",
            "LOGIN_FAILED",
            "REGISTRATION_FAILED",
            "PROJECT_CREATE",
            "PROJECT_UPDATE",
            "PROJECT_DELETE",
            "PROJECT_ARCHIVE",
            "PROJECT_RESTORE",
            "MEMBER_INVITE",
            "MEMBER_ROLE_CHANGE",
            "MEMBER_REMOVE",
            "UPLOAD",
            "DOWNLOAD",
            "DOCUMENT_DELETE",
            "VERSION_REORDER",
            "PERMISSION_FAILURE",
            "RATE_LIMIT_EXCEEDED",
        ],
        "audit_status": ["SUCCESS", "FAILURE", "DENIED"],
        "recommendation_type": ["CLARITY", "CONSISTENCY", "STYLE", "FACTUAL", "STRUCTURAL", "GRAMMAR"],
        "recommendation_priority": ["LOW", "MEDIUM", "HIGH", "CRITICAL"],
        "recommendation_status": ["OPEN", "ACCEPTED", "REJECTED", "IMPLEMENTED"],
        "comparison_status": ["PENDING", "RUNNING", "COMPLETED", "FAILED"],
        "comparison_type": ["DOCUMENT_CHANGES", "SEMANTIC_SIMILARITY", "FULL"],
    }

    for name, members in enums.items():
        enum_type = postgresql.ENUM(*members, name=name)
        enum_type.create(op.get_bind(), checkfirst=True)

    ################################################################
    # users
    ################################################################
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("email", sa.String(320), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("full_name", sa.String(150), nullable=False),
        sa.Column(
            "role",
            postgresql.ENUM(name="user_role"),
            nullable=False,
            server_default="VIEWER",
        ),
        sa.Column(
            "status",
            postgresql.ENUM(name="user_status"),
            nullable=False,
            server_default="ACTIVE",
        ),
        sa.Column(
            "is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")
        ),
        sa.Column(
            "is_email_verified",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("false"),
        ),
        sa.Column("email_verification_token", sa.String(255), nullable=True),
        sa.Column("email_verification_expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_login_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("avatar_url", sa.String(500), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
    )
    op.create_index("ix_users_id", "users", ["id"])
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    ################################################################
    # refresh_tokens
    ################################################################
    op.create_table(
        "refresh_tokens",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("token_hash", sa.String(255), nullable=False),
        sa.Column("jti", sa.String(64), nullable=False),
        sa.Column(
            "token_type",
            postgresql.ENUM(name="token_type"),
            nullable=False,
            server_default="REFRESH",
        ),
        sa.Column(
            "is_revoked", sa.Boolean(), nullable=False, server_default=sa.text("false")
        ),
        sa.Column(
            "is_used", sa.Boolean(), nullable=False, server_default=sa.text("false")
        ),
        sa.Column("replaced_by_token_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("user_agent", sa.String(512), nullable=True),
        sa.Column("ip_address", sa.String(64), nullable=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_refresh_tokens_id", "refresh_tokens", ["id"])
    op.create_index("ix_refresh_tokens_user_id", "refresh_tokens", ["user_id"])
    op.create_index("ix_refresh_tokens_token_hash", "refresh_tokens", ["token_hash"], unique=True)
    op.create_index("ix_refresh_tokens_jti", "refresh_tokens", ["jti"], unique=True)

    ################################################################
    # projects
    ################################################################
    op.create_table(
        "projects",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "owner_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "status",
            postgresql.ENUM(name="project_status"),
            nullable=False,
            server_default="ACTIVE",
        ),
        sa.Column("archived_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
    )
    op.create_index("ix_projects_id", "projects", ["id"])
    op.create_index("ix_projects_owner_id", "projects", ["owner_id"])
    op.create_index("ix_projects_status", "projects", ["status"])

    ################################################################
    # project_members
    ################################################################
    op.create_table(
        "project_members",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "project_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "role",
            postgresql.ENUM(name="project_member_role"),
            nullable=False,
            server_default="VIEWER",
        ),
        sa.Column(
            "status",
            postgresql.ENUM(name="project_member_status"),
            nullable=False,
            server_default="ACTIVE",
        ),
        sa.Column("invited_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("invited_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("joined_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.UniqueConstraint("project_id", "user_id", name="uq_project_member_project_user"),
    )
    op.create_index("ix_project_members_id", "project_members", ["id"])
    op.create_index("ix_project_members_project_id", "project_members", ["project_id"])
    op.create_index("ix_project_members_user_id", "project_members", ["user_id"])

    ################################################################
    # document_versions
    ################################################################
    op.create_table(
        "document_versions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "project_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "uploaded_by",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("version_number", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("title", sa.String(300), nullable=False),
        sa.Column("original_filename", sa.String(500), nullable=False),
        sa.Column("stored_filename", sa.String(500), nullable=False),
        sa.Column("format", postgresql.ENUM(name="document_format"), nullable=False),
        sa.Column("size_bytes", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("checksum_sha256", sa.String(64), nullable=False),
        sa.Column("mime_type", sa.String(255), nullable=False),
        sa.Column(
            "status",
            postgresql.ENUM(name="document_status"),
            nullable=False,
            server_default="UPLOADED",
        ),
        sa.Column("display_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column(
            "latest", sa.Boolean(), nullable=False, server_default=sa.text("false")
        ),
        sa.Column("page_count", sa.Integer(), nullable=True),
        sa.Column("word_count", sa.Integer(), nullable=True),
        sa.Column("content_text", sa.Text(), nullable=True),
        sa.Column("metadata", sa.Text(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "uploaded_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
    )
    op.create_index("ix_document_versions_id", "document_versions", ["id"])
    op.create_index("ix_document_versions_project_id", "document_versions", ["project_id"])
    op.create_index("ix_document_versions_uploaded_by", "document_versions", ["uploaded_by"])
    op.create_index(
        "ix_document_versions_checksum_sha256",
        "document_versions",
        ["checksum_sha256"],
    )

    ################################################################
    # file_metadata
    ################################################################
    op.create_table(
        "file_metadata",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "document_version_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("document_versions.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("bucket", sa.String(255), nullable=False),
        sa.Column("object_key", sa.String(1024), nullable=False),
        sa.Column(
            "storage_backend", sa.String(50), nullable=False, server_default="minio"
        ),
        sa.Column("original_name", sa.String(500), nullable=False),
        sa.Column("safe_filename", sa.String(500), nullable=False),
        sa.Column("extension", sa.String(20), nullable=False),
        sa.Column("mime_type", sa.String(255), nullable=False),
        sa.Column("size_bytes", sa.BigInteger(), nullable=False),
        sa.Column("checksum_sha256", sa.String(64), nullable=False),
        sa.Column(
            "validation_status",
            postgresql.ENUM(name="file_validation_status"),
            nullable=False,
            server_default="PASSED",
        ),
        sa.Column(
            "is_duplicate", sa.Boolean(), nullable=False, server_default=sa.text("false")
        ),
        sa.Column("virus_scan_result", sa.String(50), nullable=True),
        sa.Column("validation_message", sa.Text(), nullable=True),
        sa.Column("content_type_detected", sa.String(255), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
    )
    op.create_index("ix_file_metadata_id", "file_metadata", ["id"])
    op.create_index(
        "ix_file_metadata_document_version_id", "file_metadata", ["document_version_id"]
    )
    op.create_index("ix_file_metadata_checksum_sha256", "file_metadata", ["checksum_sha256"])

    ################################################################
    # analysis_jobs
    ################################################################
    op.create_table(
        "analysis_jobs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "project_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "document_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("document_versions.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("analysis_type", postgresql.ENUM(name="analysis_type"), nullable=False),
        sa.Column(
            "status",
            postgresql.ENUM(name="analysis_status"),
            nullable=False,
            server_default="PENDING",
        ),
        sa.Column("progress", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("celery_task_id", sa.String(255), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("params", sa.Text(), nullable=True),
        sa.Column("result", sa.Text(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
    )
    op.create_index("ix_analysis_jobs_id", "analysis_jobs", ["id"])
    op.create_index("ix_analysis_jobs_project_id", "analysis_jobs", ["project_id"])
    op.create_index("ix_analysis_jobs_document_id", "analysis_jobs", ["document_id"])
    op.create_index("ix_analysis_jobs_user_id", "analysis_jobs", ["user_id"])
    op.create_index("ix_analysis_jobs_status", "analysis_jobs", ["status"])

    ################################################################
    # audit_logs
    ################################################################
    op.create_table(
        "audit_logs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("action", postgresql.ENUM(name="audit_action"), nullable=False),
        sa.Column(
            "status",
            postgresql.ENUM(name="audit_status"),
            nullable=False,
            server_default="SUCCESS",
        ),
        sa.Column("resource_type", sa.String(100), nullable=True),
        sa.Column("resource_id", sa.String(100), nullable=True),
        sa.Column("ip_address", sa.String(64), nullable=True),
        sa.Column("user_agent", sa.String(512), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("metadata", sa.Text(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
    )
    op.create_index("ix_audit_logs_id", "audit_logs", ["id"])
    op.create_index("ix_audit_logs_user_id", "audit_logs", ["user_id"])
    op.create_index("ix_audit_logs_action", "audit_logs", ["action"])
    op.create_index("ix_audit_logs_created_at", "audit_logs", ["created_at"])

    ################################################################
    # trust_reports
    ################################################################
    op.create_table(
        "trust_reports",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "analysis_job_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("analysis_jobs.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("title", sa.String(300), nullable=False),
        sa.Column("trust_score", sa.Float(), nullable=True),
        sa.Column("trust_level", postgresql.ENUM(name="trust_level"), nullable=True),
        sa.Column(
            "status",
            postgresql.ENUM(name="report_status"),
            nullable=False,
            server_default="GENERATING",
        ),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("report", sa.Text(), nullable=True),
        sa.Column("generated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
    )
    op.create_index("ix_trust_reports_id", "trust_reports", ["id"])
    op.create_index("ix_trust_reports_analysis_job_id", "trust_reports", ["analysis_job_id"])

    ################################################################
    # corrections
    ################################################################
    op.create_table(
        "corrections",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "project_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "document_version_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("document_versions.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "created_by",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "assigned_to",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "status",
            postgresql.ENUM(name="correction_status"),
            nullable=False,
            server_default="OPEN",
        ),
        sa.Column("priority", sa.String(20), nullable=True),
        sa.Column("location", sa.Text(), nullable=True),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
    )
    op.create_index("ix_corrections_id", "corrections", ["id"])
    op.create_index("ix_corrections_project_id", "corrections", ["project_id"])
    op.create_index("ix_corrections_document_version_id", "corrections", ["document_version_id"])
    op.create_index("ix_corrections_assigned_to", "corrections", ["assigned_to"])
    op.create_index("ix_corrections_status", "corrections", ["status"])

    ################################################################
    # correction_timeline
    ################################################################
    op.create_table(
        "correction_timeline",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "correction_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("corrections.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "actor_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "action", postgresql.ENUM(name="correction_timeline_action"), nullable=False
        ),
        sa.Column("old_value", sa.Text(), nullable=True),
        sa.Column("new_value", sa.Text(), nullable=True),
        sa.Column("comment", sa.Text(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
    )
    op.create_index("ix_correction_timeline_id", "correction_timeline", ["id"])
    op.create_index(
        "ix_correction_timeline_correction_id",
        "correction_timeline",
        ["correction_id"],
    )
    op.create_index("ix_correction_timeline_actor_id", "correction_timeline", ["actor_id"])

    ################################################################
    # document_changes
    ################################################################
    op.create_table(
        "document_changes",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "analysis_job_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("analysis_jobs.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "document_version_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("document_versions.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("change_type", postgresql.ENUM(name="change_type"), nullable=False),
        sa.Column(
            "status",
            postgresql.ENUM(name="change_status"),
            nullable=False,
            server_default="DETECTED",
        ),
        sa.Column("location", sa.Text(), nullable=True),
        sa.Column("original_text", sa.Text(), nullable=True),
        sa.Column("modified_text", sa.Text(), nullable=True),
        sa.Column("similarity_score", sa.Float(), nullable=True),
        sa.Column("start_offset", sa.Integer(), nullable=True),
        sa.Column("end_offset", sa.Integer(), nullable=True),
        sa.Column("metadata", sa.Text(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
    )
    op.create_index("ix_document_changes_id", "document_changes", ["id"])
    op.create_index("ix_document_changes_analysis_job_id", "document_changes", ["analysis_job_id"])
    op.create_index(
        "ix_document_changes_document_version_id",
        "document_changes",
        ["document_version_id"],
    )

    ################################################################
    # recommendations
    ################################################################
    op.create_table(
        "recommendations",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "analysis_job_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("analysis_jobs.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "document_version_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("document_versions.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "recommendation_type", postgresql.ENUM(name="recommendation_type"), nullable=False
        ),
        sa.Column(
            "priority",
            postgresql.ENUM(name="recommendation_priority"),
            nullable=False,
            server_default="MEDIUM",
        ),
        sa.Column(
            "status",
            postgresql.ENUM(name="recommendation_status"),
            nullable=False,
            server_default="OPEN",
        ),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("suggested_text", sa.Text(), nullable=True),
        sa.Column("original_text", sa.Text(), nullable=True),
        sa.Column("location", sa.Text(), nullable=True),
        sa.Column("confidence_score", sa.Float(), nullable=True),
        sa.Column("metadata", sa.Text(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
    )
    op.create_index("ix_recommendations_id", "recommendations", ["id"])
    op.create_index("ix_recommendations_analysis_job_id", "recommendations", ["analysis_job_id"])
    op.create_index(
        "ix_recommendations_document_version_id",
        "recommendations",
        ["document_version_id"],
    )

    ################################################################
    # candidate_comparisons
    ################################################################
    op.create_table(
        "candidate_comparisons",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "analysis_job_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("analysis_jobs.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "base_version_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("document_versions.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "candidate_version_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("document_versions.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "comparison_type",
            postgresql.ENUM(name="comparison_type"),
            nullable=False,
            server_default="FULL",
        ),
        sa.Column(
            "status",
            postgresql.ENUM(name="comparison_status"),
            nullable=False,
            server_default="PENDING",
        ),
        sa.Column("similarity_score", sa.Float(), nullable=True),
        sa.Column("changes_count", sa.Integer(), nullable=True),
        sa.Column("result_summary", sa.Text(), nullable=True),
        sa.Column("result", sa.Text(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
    )
    op.create_index("ix_candidate_comparisons_id", "candidate_comparisons", ["id"])
    op.create_index(
        "ix_candidate_comparisons_analysis_job_id",
        "candidate_comparisons",
        ["analysis_job_id"],
    )
    op.create_index(
        "ix_candidate_comparisons_base_version_id",
        "candidate_comparisons",
        ["base_version_id"],
    )
    op.create_index(
        "ix_candidate_comparisons_candidate_version_id",
        "candidate_comparisons",
        ["candidate_version_id"],
    )


def downgrade() -> None:
    """Drop the initial schema in reverse dependency order."""
    op.drop_table("candidate_comparisons")
    op.drop_table("recommendations")
    op.drop_table("document_changes")
    op.drop_table("correction_timeline")
    op.drop_table("corrections")
    op.drop_table("trust_reports")
    op.drop_table("audit_logs")
    op.drop_table("analysis_jobs")
    op.drop_table("file_metadata")
    op.drop_table("document_versions")
    op.drop_table("project_members")
    op.drop_table("projects")
    op.drop_table("refresh_tokens")
    op.drop_table("users")

    for name in [
        "comparison_type",
        "comparison_status",
        "recommendation_status",
        "recommendation_priority",
        "recommendation_type",
        "audit_status",
        "audit_action",
        "report_status",
        "trust_level",
        "correction_timeline_action",
        "correction_status",
        "change_status",
        "change_type",
        "analysis_type",
        "analysis_status",
        "file_validation_status",
        "upload_status",
        "document_status",
        "document_format",
        "project_member_status",
        "project_member_role",
        "project_status",
        "token_type",
        "user_status",
        "user_role",
    ]:
        op.execute(f'DROP TYPE IF EXISTS "{name}"')
