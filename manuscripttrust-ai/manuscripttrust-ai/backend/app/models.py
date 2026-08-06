from datetime import datetime
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    DateTime,
    Text,
    ForeignKey,
)
from sqlalchemy.orm import relationship
from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, nullable=False, default="editor")  # admin, editor, reviewer
    created_at = Column(DateTime, default=datetime.utcnow)

    projects = relationship("Project", back_populates="owner")


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    description = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship("User", back_populates="projects")
    versions = relationship(
        "ManuscriptVersion",
        back_populates="project",
        cascade="all, delete-orphan",
        order_by="ManuscriptVersion.sequence_order",
    )
    corrections = relationship("Correction", back_populates="project", cascade="all, delete-orphan")
    reports = relationship("TrustReport", back_populates="project", cascade="all, delete-orphan")


class ManuscriptVersion(Base):
    __tablename__ = "manuscript_versions"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    filename = Column(String, nullable=False)
    file_type = Column(String, nullable=False)  # DOCX, PDF, EPUB, INDD, TXT
    sequence_order = Column(Integer, nullable=False)
    content_hash = Column(String, nullable=True)
    extraction_warnings = Column(Text, default="")  # JSON text
    text_snapshot = Column(Text, default="")  # normalized extracted text
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="versions")


class Correction(Base):
    __tablename__ = "corrections"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    correction_text = Column(Text, nullable=False)  # intended fix (new target text)
    original_text = Column(Text, default="")        # what it was meant to replace
    importance = Column(String, default="medium")   # low, medium, high
    status = Column(String, default="not_found")    # see CorrectionStatus
    first_appeared_version = Column(Integer, nullable=True)  # sequence_order
    final_outcome = Column(String, default="unresolved")
    confidence = Column(Float, default=0.0)
    notes = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="corrections")
    timeline_entries = relationship(
        "CorrectionTimelineEntry",
        back_populates="correction",
        cascade="all, delete-orphan",
        order_by="CorrectionTimelineEntry.sequence_order",
    )


class CorrectionTimelineEntry(Base):
    __tablename__ = "correction_timeline_entries"

    id = Column(Integer, primary_key=True, index=True)
    correction_id = Column(Integer, ForeignKey("corrections.id"), nullable=False)
    sequence_order = Column(Integer, nullable=False)
    version_id = Column(Integer, ForeignKey("manuscript_versions.id"), nullable=True)
    state = Column(String, nullable=False)  # not_found, applied, retained, reverted, uncertain
    matched_excerpt = Column(Text, default="")
    similarity = Column(Float, default=0.0)
    confidence = Column(Float, default=0.0)
    evidence = Column(Text, default="")  # JSON string of evidence passages
    updated_at = Column(DateTime, default=datetime.utcnow)

    correction = relationship("Correction", back_populates="timeline_entries")


class TrustReport(Base):
    __tablename__ = "trust_reports"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    title = Column(String, nullable=False)
    format = Column(String, default="pdf")
    status = Column(String, default="pending")  # pending, generating, ready, error
    file_path = Column(String, nullable=True)
    summary = Column(Text, default="")  # JSON text: version summary, recommendation, etc.
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    project = relationship("Project", back_populates="reports")


class AnalysisJob(Base):
    __tablename__ = "analysis_jobs"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    job_type = Column(String, nullable=False)  # comparison, correction_tracking, recommendation, full_analysis
    status = Column(String, default="queued")  # queued, running, completed, failed
    progress = Column(Integer, default=0)        # 0-100
    stage = Column(String, default="queued")     # current stage label
    message = Column(Text, default="")
    result = Column(Text, default="")            # JSON text result payload
    error = Column(Text, default="")
    celery_task_id = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
