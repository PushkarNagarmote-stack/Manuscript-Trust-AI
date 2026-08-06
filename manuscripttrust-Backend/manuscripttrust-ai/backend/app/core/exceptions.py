"""Custom exception hierarchy for the ManuscriptTrust AI backend.

Centralized exception definitions with unique error codes and HTTP status
mappings so that the global exception handler can return consistent JSON
error responses across the entire API.
"""

from __future__ import annotations

from typing import Any, Dict, Optional


class BaseAppError(Exception):
    """Base class for all application errors."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int = 500,
        error_code: str = "INTERNAL_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Initialize the base error."""
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        self.details = details or {}


class NotFoundError(BaseAppError):
    """Raised when a requested resource does not exist."""

    def __init__(
        self,
        message: str = "Resource not found",
        *,
        error_code: str = "NOT_FOUND",
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(message, status_code=404, error_code=error_code, details=details)


class ConflictError(BaseAppError):
    """Raised when an operation conflicts with the current state."""

    def __init__(
        self,
        message: str = "Resource already exists",
        *,
        error_code: str = "CONFLICT",
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(message, status_code=409, error_code=error_code, details=details)


class ValidationError(BaseAppError):
    """Raised when input validation fails."""

    def __init__(
        self,
        message: str = "Validation failed",
        *,
        error_code: str = "VALIDATION_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(message, status_code=422, error_code=error_code, details=details)


class AuthenticationError(BaseAppError):
    """Raised when authentication fails."""

    def __init__(
        self,
        message: str = "Invalid credentials",
        *,
        error_code: str = "AUTHENTICATION_FAILED",
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(message, status_code=401, error_code=error_code, details=details)


class AuthorizationError(BaseAppError):
    """Raised when a user lacks permission to perform an action."""

    def __init__(
        self,
        message: str = "Insufficient permissions",
        *,
        error_code: str = "FORBIDDEN",
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(message, status_code=403, error_code=error_code, details=details)


class TokenExpiredError(AuthenticationError):
    """Raised when a token has expired."""

    def __init__(
        self,
        message: str = "Token has expired",
        *,
        error_code: str = "TOKEN_EXPIRED",
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(message, error_code=error_code, details=details)


class TokenInvalidError(AuthenticationError):
    """Raised when a token is invalid."""

    def __init__(
        self,
        message: str = "Invalid token",
        *,
        error_code: str = "TOKEN_INVALID",
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(message, error_code=error_code, details=details)


class FileValidationError(ValidationError):
    """Raised when an uploaded file fails validation."""

    def __init__(
        self,
        message: str = "File validation failed",
        *,
        error_code: str = "FILE_VALIDATION_FAILED",
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(message, error_code=error_code, details=details)


class FileTooLargeError(FileValidationError):
    """Raised when an uploaded file exceeds the maximum allowed size."""

    def __init__(
        self,
        message: str = "File exceeds maximum allowed size",
        *,
        error_code: str = "FILE_TOO_LARGE",
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(message, error_code=error_code, details=details)


class DuplicateFileError(ConflictError):
    """Raised when a duplicate file is detected via checksum."""

    def __init__(
        self,
        message: str = "File already exists",
        *,
        error_code: str = "DUPLICATE_FILE",
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(message, error_code=error_code, details=details)


class SuspiciousFileError(FileValidationError):
    """Raised when a file appears malicious or dangerous."""

    def __init__(
        self,
        message: str = "File rejected for security reasons",
        *,
        error_code: str = "SUSPICIOUS_FILE",
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(message, error_code=error_code, details=details)


class StorageError(BaseAppError):
    """Raised when an object storage operation fails."""

    def __init__(
        self,
        message: str = "Storage operation failed",
        *,
        error_code: str = "STORAGE_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(message, status_code=500, error_code=error_code, details=details)


class RateLimitExceededError(BaseAppError):
    """Raised when a rate limit is exceeded."""

    def __init__(
        self,
        message: str = "Rate limit exceeded",
        *,
        error_code: str = "RATE_LIMIT_EXCEEDED",
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(message, status_code=429, error_code=error_code, details=details)
