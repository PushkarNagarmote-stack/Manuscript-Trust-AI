"""Database enums used across SQLAlchemy models."""

from __future__ import annotations

import enum


class UserRole(str, enum.Enum):
    """System-wide roles for role-based access control (TICKET-003)."""

    ADMIN = "admin"
    EDITOR = "editor"
    REVIEWER = "reviewer"
    VIEWER = "viewer"


class TokenType(str, enum.Enum):
    """Types of JWT tokens issued by the auth service."""

    ACCESS = "access"
    REFRESH = "refresh"


class UserStatus(str, enum.Enum):
    """Lifecycle status of a user account."""

    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    DELETED = "deleted"


class ProjectStatus(str, enum.Enum):
    """Lifecycle status of a project."""

    ACTIVE = "active"
    ARCHIVED = "archived"
    DELETED = "deleted"


class ProjectMemberRole(str, enum.Enum):
    """Roles a user can hold within a specific project."""

    OWNER = "owner"
    ADMIN = "admin"
    EDITOR = "editor"
    REVIEWER = "reviewer"
    VIEWER = "viewer"


class ProjectMemberStatus(str, enum.Enum):
    """Invitation / membership status."""

    INVITED = "invited"
    ACTIVE = "active"
    REMOVED = "removed"


class DocumentFormat(str, enum.Enum):
    """Supported document upload formats (TICKET-006)."""

    DOCX = "docx"
    PDF = "pdf"
    EPUB = "epub"
    INDD = "indd"
    TXT = "txt"


class DocumentStatus(str, enum.Enum):
    """Processing status of an uploaded document."""

    UPLOADING = "uploading"
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    PROCESSED = "processed"
    FAILED = "failed"


class UploadStatus(str, enum.Enum):
    """Status of an asynchronous upload task."""

    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class FileValidationStatus(str, enum.Enum):
    """Result of the file validation pipeline (TICKET-023)."""

    PASSED = "passed"
    FAILED = "failed"
    SUSPICIOUS = "suspicious"


class AnalysisStatus(str, enum.Enum):
    """Status of an analysis job."""

    PENDING = "pending"
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class AnalysisType(str, enum.Enum):
    """Types of analysis jobs."""

    COMPARISON = "comparison"
    CORRECTION_TRACKING = "correction_tracking"
    RECOMMENDATION = "recommendation"
    TRUST_REPORT = "trust_report"


class ChangeType(str, enum.Enum):
    """Types of document changes detected during comparison."""

    ADDITION = "addition"
    DELETION = "deletion"
    MODIFICATION = "modification"
    MOVEMENT = "movement"
    FORMATTING = "formatting"


class ChangeStatus(str, enum.Enum):
    """Status of a detected change."""

    DETECTED = "detected"
    REVIEWED = "reviewed"
    ACCEPTED = "accepted"
    REJECTED = "rejected"


class CorrectionStatus(str, enum.Enum):
    """Status of a tracked correction."""

    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


class CorrectionTimelineAction(str, enum.Enum):
    """Actions recorded in the correction timeline."""

    CREATED = "created"
    UPDATED = "updated"
    STATUS_CHANGED = "status_changed"
    COMMENTED = "commented"
    RESOLVED = "resolved"
    REOPENED = "reopened"


class TrustLevel(str, enum.Enum):
    """Overall trust classification from a report."""

    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class ReportStatus(str, enum.Enum):
    """Status of a generated report."""

    GENERATING = "generating"
    READY = "ready"
    FAILED = "failed"


class AuditAction(str, enum.Enum):
    """Actions recorded in the immutable audit log (TICKET-024)."""

    # Authentication
    REGISTRATION = "registration"
    LOGIN = "login"
    LOGOUT = "logout"
    LOGIN_FAILED = "login_failed"
    REGISTRATION_FAILED = "registration_failed"
    # Project
    PROJECT_CREATE = "project_create"
    PROJECT_UPDATE = "project_update"
    PROJECT_DELETE = "project_delete"
    PROJECT_ARCHIVE = "project_archive"
    PROJECT_RESTORE = "project_restore"
    MEMBER_INVITE = "member_invite"
    MEMBER_ROLE_CHANGE = "member_role_change"
    MEMBER_REMOVE = "member_remove"
    # Documents
    UPLOAD = "upload"
    DOWNLOAD = "download"
    DOCUMENT_DELETE = "document_delete"
    VERSION_REORDER = "version_reorder"
    # Security
    PERMISSION_FAILURE = "permission_failure"
    RATE_LIMIT_EXCEEDED = "rate_limit_exceeded"


class AuditStatus(str, enum.Enum):
    """Result status of an audited action."""

    SUCCESS = "success"
    FAILURE = "failure"
    DENIED = "denied"


class RecommendationType(str, enum.Enum):
    """Types of AI-generated recommendations."""

    CLARITY = "clarity"
    CONSISTENCY = "consistency"
    STYLE = "style"
    FACTUAL = "factual"
    STRUCTURAL = "structural"
    GRAMMAR = "grammar"


class RecommendationPriority(str, enum.Enum):
    """Priority levels for recommendations."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RecommendationStatus(str, enum.Enum):
    """Status of a recommendation."""

    OPEN = "open"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    IMPLEMENTED = "implemented"


class ComparisonStatus(str, enum.Enum):
    """Status of a candidate comparison job."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class ComparisonType(str, enum.Enum):
    """Type of comparison performed."""

    DOCUMENT_CHANGES = "document_changes"
    SEMANTIC_SIMILARITY = "semantic_similarity"
    FULL = "full"


class CorrectionMatchState(str, enum.Enum):
    """State of an AI-generated match between a correction and a document version (TICKET-013/014)."""

    PENDING = "pending"
    MATCHED = "matched"
    NOT_MATCHED = "not_matched"
    CONFIRMED = "confirmed"
    REJECTED = "rejected"