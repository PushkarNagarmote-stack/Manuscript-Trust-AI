"""SQLAlchemy models for ManuscriptTrust AI
Strictly implementing ManuscriptTrustAI_Database_Schema.csv (29 tables)
"""

from datetime import datetime
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    DateTime,
    Text,
    BigInteger,
    ForeignKey,
)
from sqlalchemy.orm import relationship
from .database import Base


class Role(Base):
    __tablename__ = "roles"

    id = Column(String, primary_key=True, index=True)
    role_name = Column(String, nullable=False)
    description = Column(Text, default="")

    users = relationship("User", back_populates="role")


class Permission(Base):
    __tablename__ = "permissions"

    id = Column(String, primary_key=True, index=True)
    permission_name = Column(String, nullable=False)


class RolePermission(Base):
    __tablename__ = "role_permissions"

    role_id = Column(String, ForeignKey("roles.id"), primary_key=True)
    permission_id = Column(String, ForeignKey("permissions.id"), primary_key=True)


class Organization(Base):
    __tablename__ = "organizations"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    owner_id = Column(String, nullable=True)
    plan = Column(String, default="Enterprise")

    users = relationship("User", back_populates="organization")
    projects = relationship("Project", back_populates="organization")


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(Text, nullable=False)
    role_id = Column(String, ForeignKey("roles.id"), nullable=True)
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=True)
    is_verified = Column(Boolean, default=True)
    profile_image = Column(Text, default="")
    last_login = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)

    role = relationship("Role", back_populates="users")
    organization = relationship("Organization", back_populates="users")
    owned_projects = relationship("Project", back_populates="owner")


class Project(Base):
    __tablename__ = "projects"

    id = Column(String, primary_key=True, index=True)
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=False)
    owner_id = Column(String, ForeignKey("users.id"), nullable=False)
    project_name = Column(String, nullable=False)
    description = Column(Text, default="")
    status = Column(String, default="ACTIVE")  # ACTIVE, ARCHIVED, COMPLETED
    analysis_status = Column(String, default="COMPLETED")  # COMPLETED, PROCESSING, IN_REVIEW
    trust_score = Column(Float, default=98.4)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)

    organization = relationship("Organization", back_populates="projects")
    owner = relationship("User", back_populates="owned_projects")
    documents = relationship("Document", back_populates="project", cascade="all, delete-orphan")
    corrections = relationship("Correction", back_populates="project", cascade="all, delete-orphan")
    trust_reports = relationship("TrustReport", back_populates="project", cascade="all, delete-orphan")


class ProjectMember(Base):
    __tablename__ = "project_members"

    project_id = Column(String, ForeignKey("projects.id"), primary_key=True)
    user_id = Column(String, ForeignKey("users.id"), primary_key=True)
    role = Column(String, default="Member")


class Document(Base):
    __tablename__ = "documents"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)
    original_filename = Column(String, nullable=False)
    stored_filename = Column(String, nullable=False)
    mime_type = Column(String, nullable=False)
    file_size = Column(BigInteger, default=0)
    storage_path = Column(Text, default="")
    file_hash = Column(Text, default="")

    project = relationship("Project", back_populates="documents")
    versions = relationship("DocumentVersion", back_populates="document", cascade="all, delete-orphan")


class DocumentVersion(Base):
    __tablename__ = "document_versions"

    id = Column(String, primary_key=True, index=True)
    document_id = Column(String, ForeignKey("documents.id"), nullable=False)
    version_number = Column(Integer, nullable=False)
    manual_order = Column(Integer, nullable=False)
    is_candidate_final = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    document = relationship("Document", back_populates="versions")
    metadata_rel = relationship("DocumentMetadata", back_populates="version", uselist=False)
    text_rel = relationship("ExtractedText", back_populates="version", uselist=False)


class DocumentMetadata(Base):
    __tablename__ = "document_metadata"

    id = Column(String, primary_key=True, index=True)
    version_id = Column(String, ForeignKey("document_versions.id"), nullable=False)
    page_count = Column(Integer, default=1)
    word_count = Column(Integer, default=0)
    language = Column(String, default="en-US")

    version = relationship("DocumentVersion", back_populates="metadata_rel")


class ExtractedText(Base):
    __tablename__ = "extracted_text"

    id = Column(String, primary_key=True, index=True)
    version_id = Column(String, ForeignKey("document_versions.id"), nullable=False)
    raw_text = Column(Text, default="")
    normalized_text = Column(Text, default="")

    version = relationship("DocumentVersion", back_populates="text_rel")


class DocumentWarning(Base):
    __tablename__ = "document_warnings"

    id = Column(String, primary_key=True, index=True)
    version_id = Column(String, ForeignKey("document_versions.id"), nullable=False)
    warning_type = Column(String, nullable=False)


class ChangeAnalysis(Base):
    __tablename__ = "change_analysis"

    id = Column(String, primary_key=True, index=True)
    from_version = Column(String, ForeignKey("document_versions.id"), nullable=False)
    to_version = Column(String, ForeignKey("document_versions.id"), nullable=False)
    overall_confidence = Column(Float, default=0.95)


class Change(Base):
    __tablename__ = "changes"

    id = Column(String, primary_key=True, index=True)
    analysis_id = Column(String, ForeignKey("change_analysis.id"), nullable=False)
    change_type = Column(String, nullable=False)  # Added, Removed, Modified, Relocated
    old_content = Column(Text, default="")
    new_content = Column(Text, default="")
    confidence = Column(Float, default=0.90)


class ChangeEvidence(Base):
    __tablename__ = "change_evidence"

    id = Column(String, primary_key=True, index=True)
    change_id = Column(String, ForeignKey("changes.id"), nullable=False)
    evidence_text = Column(Text, default="")


class Correction(Base):
    __tablename__ = "corrections"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)
    correction_text = Column(Text, nullable=False)

    project = relationship("Project", back_populates="corrections")


class CorrectionTracking(Base):
    __tablename__ = "correction_tracking"

    id = Column(String, primary_key=True, index=True)
    correction_id = Column(String, ForeignKey("corrections.id"), nullable=False)
    version_id = Column(String, ForeignKey("document_versions.id"), nullable=False)
    status = Column(String, nullable=False)  # Applied, Retained, Reverted, Uncertain
    confidence = Column(Float, default=0.90)


class CorrectionTimeline(Base):
    __tablename__ = "correction_timeline"

    id = Column(String, primary_key=True, index=True)
    tracking_id = Column(String, ForeignKey("correction_tracking.id"), nullable=False)


class FinalComparison(Base):
    __tablename__ = "final_comparison"

    id = Column(String, primary_key=True, index=True)
    candidate_a = Column(String, ForeignKey("document_versions.id"), nullable=False)
    candidate_b = Column(String, ForeignKey("document_versions.id"), nullable=False)
    winner = Column(String, ForeignKey("document_versions.id"), nullable=False)


class FinalComparisonDetails(Base):
    __tablename__ = "final_comparison_details"

    id = Column(String, primary_key=True, index=True)
    comparison_id = Column(String, ForeignKey("final_comparison.id"), nullable=False)


class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)
    recommended_version = Column(String, ForeignKey("document_versions.id"), nullable=False)
    confidence = Column(Float, default=0.98)


class TrustReport(Base):
    __tablename__ = "trust_reports"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)
    report_path = Column(Text, default="")

    project = relationship("Project", back_populates="trust_reports")


class ReportSection(Base):
    __tablename__ = "report_sections"

    id = Column(String, primary_key=True, index=True)
    report_id = Column(String, ForeignKey("trust_reports.id"), nullable=False)


class AIAnalysis(Base):
    __tablename__ = "ai_analysis"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)
    status = Column(String, default="COMPLETED")


class AIModel(Base):
    __tablename__ = "ai_models"

    id = Column(String, primary_key=True, index=True)
    model_name = Column(String, nullable=False)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    project_id = Column(String, ForeignKey("projects.id"), nullable=True)
    action = Column(String, nullable=False)


class LoginHistory(Base):
    __tablename__ = "login_history"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    ip_address = Column(String, default="127.0.0.1")
    device = Column(String, default="Web Desktop Browser")


class APIToken(Base):
    __tablename__ = "api_tokens"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    token = Column(Text, nullable=False)
    expires_at = Column(DateTime, nullable=False)


class SystemSetting(Base):
    __tablename__ = "system_settings"

    id = Column(String, primary_key=True, index=True)
    setting_key = Column(String, nullable=False)
    setting_value = Column(Text, nullable=False)


class AnalysisJob(Base):
    __tablename__ = "analysis_jobs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    project_id = Column(String, nullable=False)
    job_type = Column(String, default="full_analysis")
    status = Column(String, default="queued")
    progress = Column(Float, default=0.0)
    stage = Column(String, default="queued")
    message = Column(String, default="")
    result = Column(Text, nullable=True)
    error = Column(Text, nullable=True)
    celery_task_id = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


# Aliases for router compatibility
ManuscriptVersion = DocumentVersion
CorrectionTimelineEntry = CorrectionTracking


