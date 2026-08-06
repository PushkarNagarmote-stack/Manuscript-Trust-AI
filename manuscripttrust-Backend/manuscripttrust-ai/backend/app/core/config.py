"""Core configuration for the ManuscriptTrust AI backend.

This module uses Pydantic Settings to load and validate environment
configuration, providing centralized, typed access to all application
settings including security, database, Redis, Celery, and storage.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Any, List, Literal, Optional

from pydantic import AnyHttpUrl, Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment / .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- Application ---
    APP_NAME: str = "ManuscriptTrust AI"
    PROJECT_NAME: str = "ManuscriptTrust AI"
    ENVIRONMENT: Literal["development", "testing", "production"] = "development"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"
    VERSION: str = "1.0.0"
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = []

    # --- Server ---
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    WORKERS: int = 2

    # --- Security / JWT ---
    SECRET_KEY: str = Field(
        default="insecure-dev-secret-change-me",
        min_length=16,
        description="Secret key for JWT signing. MUST be changed in production.",
    )
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    REFRESH_TOKEN_COOKIE_NAME: str = "mt_refresh_token"
    REFRESH_TOKEN_COOKIE_SECURE: bool = False
    REFRESH_TOKEN_COOKIE_HTTPONLY: bool = True
    REFRESH_TOKEN_COOKIE_SAMESITE: Literal["lax", "strict", "none"] = "lax"
    AUDIT_LOG_RETENTION_DAYS: int = 365

    # --- Email Verification (placeholder) ---
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_FROM: Optional[str] = None
    EMAIL_VERIFICATION_REQUIRED: bool = False
    EMAIL_VERIFICATION_EXPIRE_HOURS: int = 24

    # --- Database ---
    DATABASE_HOST: str = "db"
    DATABASE_PORT: int = 5432
    DATABASE_USER: str = "manuscripttrust"
    DATABASE_PASSWORD: str = "manuscripttrust_password"
    DATABASE_NAME: str = "manuscripttrust"
    DATABASE_ECHO: bool = False
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20
    DATABASE_POOL_TIMEOUT: int = 30
    DATABASE_POOL_RECYCLE: int = 1800
    DATABASE_URL: Optional[str] = None

    # --- Redis ---
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None
    REDIS_URL: str = "redis://redis:6379/0"

    # --- Celery ---
    CELERY_BROKER_URL: str = "redis://redis:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://redis:6379/1"

    # --- MinIO / S3 ---
    MINIO_ENDPOINT: str = "minio:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_SECURE: bool = False
    MINIO_BUCKET: str = "manuscripttrust-files"
    MINIO_REGION: str = "us-east-1"
    MINIO_PUBLIC_BASE_URL: str = "http://localhost:9000"

    # --- Upload Limits ---
    MAX_UPLOAD_SIZE_MB: int = 100
    MAX_UPLOAD_SIZE_BYTES: int = 100 * 1024 * 1024
    ALLOWED_UPLOAD_EXTENSIONS: List[str] = ["docx", "pdf", "epub", "indd", "txt"]
    ALLOWED_UPLOAD_MIME_TYPES: List[str] = [
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/pdf",
        "application/epub+zip",
        "application/octet-stream",
        "text/plain",
        "application/zip",
        "application/x-indesign",
    ]

    # --- ClamAV ---
    CLAMAV_ENABLED: bool = False
    CLAMAV_HOST: str = "clamav"
    CLAMAV_PORT: int = 3310

    # --- Rate Limiting ---
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_DEFAULT_LIMIT: int = 100
    RATE_LIMIT_DEFAULT_WINDOW: int = 60
    RATE_LIMIT_AUTH_LIMIT: int = 10
    RATE_LIMIT_AUTH_WINDOW: int = 60

    # --- CORS ---
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: List[str] = ["*"]
    CORS_ALLOW_HEADERS: List[str] = ["*"]

    # --- Logging ---
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "{time} | {level} | {name}:{function}:{line} | {message}"
    LOG_JSON: bool = False

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def _validate_cors_origins(cls, value: Any) -> Any:
        """Parse CORS origins that may come as JSON strings."""
        if isinstance(value, str):
            import json

            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    @field_validator(
        "ALLOWED_UPLOAD_EXTENSIONS",
        "ALLOWED_UPLOAD_MIME_TYPES",
        "CORS_ALLOW_METHODS",
        "CORS_ALLOW_HEADERS",
        mode="before",
    )
    @classmethod
    def _parse_json_list(cls, value: Any) -> Any:
        """Parse list fields that may come as JSON strings."""
        if isinstance(value, str):
            import json

            try:
                parsed = json.loads(value)
                if isinstance(parsed, list):
                    return parsed
            except json.JSONDecodeError:
                pass
            # Fallback: comma-separated
            return [item.strip() for item in value.split(",") if item.strip()]
        return value

    @model_validator(mode="after")
    def _set_derived_fields(self) -> "Settings":
        """Derive dependent fields after validation."""
        if self.MAX_UPLOAD_SIZE_MB:
            self.MAX_UPLOAD_SIZE_BYTES = self.MAX_UPLOAD_SIZE_MB * 1024 * 1024
        if not self.DATABASE_URL:
            self.DATABASE_URL = (
                f"postgresql+psycopg2://{self.DATABASE_USER}:{self.DATABASE_PASSWORD}"
                f"@{self.DATABASE_HOST}:{self.DATABASE_PORT}/{self.DATABASE_NAME}"
            )
        return self

    @property
    def sync_database_url(self) -> str:
        """Return the synchronous (psycopg2) database URL."""
        if self.DATABASE_URL and "psycopg2" in self.DATABASE_URL:
            return self.DATABASE_URL
        return self.DATABASE_URL or ""

    @property
    def async_database_url(self) -> str:
        """Return an async (asyncpg) database URL derived from the sync one."""
        if self.DATABASE_URL and "postgresql+asyncpg" in self.DATABASE_URL:
            return self.DATABASE_URL
        base = self.DATABASE_URL or ""
        return base.replace("postgresql+psycopg2://", "postgresql+asyncpg://")

    @property
    def rate_limit_bucket_name(self) -> str:
        """Standardized Redis key prefix for rate limiting."""
        return f"rl:{self.APP_NAME.lower().replace(' ', '-')}"

    @property
    def token_blacklist_prefix(self) -> str:
        """Redis key prefix for blacklisted tokens."""
        return "bl:"


@lru_cache
def get_settings() -> Settings:
    """Return a cached instance of the application settings."""
    return Settings()


settings = get_settings()
