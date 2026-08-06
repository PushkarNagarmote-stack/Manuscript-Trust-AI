"""Common Pydantic schemas shared across the API."""

from __future__ import annotations

from typing import Any, Dict, Generic, List, Optional, TypeVar

from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


class ORMModel(BaseModel):
    """Base schema that enables ORM attribute access."""

    model_config = ConfigDict(from_attributes=True)


class Message(BaseModel):
    """Simple message response."""

    message: str
    detail: Optional[str] = None


class ErrorDetail(BaseModel):
    """Standard error response body."""

    error_code: str
    message: str
    status_code: int
    details: Optional[Dict[str, Any]] = None


class PaginatedResponse(BaseModel, Generic[T]):
    """Generic paginated response wrapper."""

    items: List[T]
    total: int
    skip: int
    limit: int


class PageParams(BaseModel):
    """Pagination query parameters."""

    skip: int = Field(default=0, ge=0)
    limit: int = Field(default=50, ge=1, le=200)


class HealthResponse(BaseModel):
    """Health check response."""

    status: str
    version: str
    environment: str
    database: str
    redis: str
    storage: str
