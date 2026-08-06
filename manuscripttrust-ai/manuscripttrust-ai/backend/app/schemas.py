from datetime import datetime
from typing import List, Dict, Any, Optional, Literal
from pydantic import BaseModel, EmailStr, field_validator


# --------------------------------------------------------------------------- #
# Auth Schemas
# --------------------------------------------------------------------------- #
class LoginRequest(BaseModel):
    email: EmailStr
    password: str

    @field_validator("password")
    @classmethod
    def password_length(cls, v: str) -> str:
        if len(v) < 1 or len(v) > 128:
            raise ValueError("Password must be between 1 and 128 characters")
        return v


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    email: str


class UserOut(BaseModel):
    id: int
    email: str
    role: str

    class Config:
        from_attributes = True


# --------------------------------------------------------------------------- #
# Project & Version Schemas
# --------------------------------------------------------------------------- #
class ProjectCreate(BaseModel):
    title: str
    description: str = ""

    @field_validator("title")
    @classmethod
    def title_not_empty(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 1:
            raise ValueError("title cannot be empty")
        return v


class ProjectOut(BaseModel):
    id: int
    title: str
    description: str
    created_at: datetime
    version_count: int = 0
    correction_count: int = 0

    class Config:
        from_attributes = True


class VersionOut(BaseModel):
    id: int
    project_id: int
    filename: str
    file_type: str
    sequence_order: int
    extraction_warnings: str
    created_at: datetime

    class Config:
        from_attributes = True


# --------------------------------------------------------------------------- #
# Correction & Timeline Schemas
# --------------------------------------------------------------------------- #
class CorrectionCreate(BaseModel):
    correction_text: str
    original_text: str = ""
    importance: str = "medium"

    @field_validator("correction_text")
    @classmethod
    def correction_text_not_empty(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 1:
            raise ValueError("correction_text cannot be empty")
        return v

    @field_validator("importance")
    @classmethod
    def importance_valid(cls, v: str) -> str:
        if v not in ("low", "medium", "high"):
            raise ValueError("importance must be one of: low, medium, high")
        return v


class CorrectionOut(BaseModel):
    id: int
    project_id: int
    correction_text: str
    original_text: str
    importance: str
    status: str
    first_appeared_version: Optional[int] = None
    final_outcome: str
    confidence: float
    created_at: datetime

    class Config:
        from_attributes = True


class TimelineEntryOut(BaseModel):
    id: int
    sequence_order: int
    version_id: Optional[int] = None
    state: str
    matched_excerpt: str
    similarity: float
    confidence: float
    evidence: str

    class Config:
        from_attributes = True


class CorrectionTimelineOut(BaseModel):
    correction_id: int
    correction_text: str
    original_text: str
    importance: str
    status: str
    first_appeared_version: Optional[int] = None
    final_outcome: str
    confidence: float
    entries: List[TimelineEntryOut]


class TimelineSummaryOut(BaseModel):
    project_id: int
    total_corrections: int
    resolved_corrections: int
    reverted_corrections: int
    unresolved_corrections: int
    average_confidence: float
    corrections: List[CorrectionTimelineOut]


# --------------------------------------------------------------------------- #
# Trust Report Schemas
# --------------------------------------------------------------------------- #
class ReportOut(BaseModel):
    id: int
    project_id: int
    title: str
    format: str
    status: str
    created_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ReportGenerateRequest(BaseModel):
    candidate_a_id: Optional[int] = None
    candidate_b_id: Optional[int] = None


# --------------------------------------------------------------------------- #
# Analysis Job Schemas
# --------------------------------------------------------------------------- #
class JobCreate(BaseModel):
    project_id: int
    job_type: str = "full_analysis"

    @field_validator("job_type")
    @classmethod
    def job_type_valid(cls, v: str) -> str:
        allowed = {"comparison", "correction_tracking", "recommendation", "full_analysis"}
        if v not in allowed:
            raise ValueError(f"job_type must be one of: {sorted(allowed)}")
        return v


class JobOut(BaseModel):
    id: int
    project_id: int
    job_type: str
    status: str
    progress: int
    stage: str
    message: str
    result: str
    error: str
    celery_task_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class JobProgressOut(BaseModel):
    id: int
    status: str
    progress: int
    stage: str
    message: str
    result: str
    error: str


# --------------------------------------------------------------------------- #
# Comparison / Analysis Output Schemas
# --------------------------------------------------------------------------- #
class ChangeItem(BaseModel):
    change_type: str  # added, removed, modified, relocated
    from_version: int
    to_version: int
    excerpt_before: str = ""
    excerpt_after: str = ""
    confidence: float = 0.0
    evidence: str = ""


class ComparisonResult(BaseModel):
    from_version_id: int
    to_version_id: int
    from_sequence: int
    to_sequence: int
    changes: List[ChangeItem]
    total_added: int
    total_removed: int
    total_modified: int
    total_relocated: int


class RecommendationOut(BaseModel):
    recommended_version_id: int
    recommended_sequence: int
    reasons: List[str]
    weaknesses_other: List[str]
    confidence: float
    evidence: str = ""


class AnalysisResult(BaseModel):
    project_id: int
    comparisons: List[ComparisonResult]
    corrections: List[CorrectionTimelineOut]
    recommendation: RecommendationOut
    human_review_queue: List[Dict[str, Any]]
    summary: Dict[str, Any]


# --------------------------------------------------------------------------- #
# Stub Contracts (Member B / Member A stand-ins)
# These mirror the JSON contract shapes defined in the master prompt so the
# slice is testable before Members A/B integrate. Adjust on integration.
# --------------------------------------------------------------------------- #
class CorrectionMatch(BaseModel):
    correction_id: str
    source_version_id: str
    status: Literal["applied", "partially_applied", "not_applied", "conflicting"]
    confidence: float  # 0.0-1.0
    matched_text_before: Optional[str] = None
    matched_text_after: Optional[str] = None
    version_id_first_applied: Optional[str] = None


class CorrectionMatchIn(CorrectionMatch):
    """Alias: input variant used by the matching stub (allows extra context)."""
    pass


class ChangeRecord(BaseModel):
    change_id: str
    version_from: str
    version_to: str
    change_type: Literal["addition", "deletion", "modification", "relocation"]
    location: str
    is_formatting_noise: bool


class RecommendationResult(BaseModel):
    recommended_version_id: str
    confidence: float
    evidence: List[str]
    candidates_compared: List[str]


class VersionMeta(BaseModel):
    version_id: str
    project_id: str
    filename: str
    order_index: int
    uploaded_at: datetime
