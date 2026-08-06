"""File validation utilities (TICKET-023).

Implements size, extension, MIME, magic-bytes, virus-scan-hook, and
checksum validation to reject dangerous uploads.
"""

from __future__ import annotations

import os
from typing import Optional, Tuple

from app.core.config import settings
from app.core.exceptions import (
    DuplicateFileError,
    FileTooLargeError,
    FileValidationError,
    SuspiciousFileError,
)
from app.core.security import compute_sha256, generate_safe_filename
from app.models.enums import DocumentFormat, FileValidationStatus
from app.utils.logging import get_logger

logger = get_logger(__name__)

# Extension -> format mapping
EXTENSION_TO_FORMAT: dict[str, DocumentFormat] = {
    "docx": DocumentFormat.DOCX,
    "pdf": DocumentFormat.PDF,
    "epub": DocumentFormat.EPUB,
    "indd": DocumentFormat.INDD,
    "txt": DocumentFormat.TXT,
}

# Magic bytes signatures for real MIME detection
MAGIC_SIGNATURES: dict[str, bytes] = {
    "application/pdf": b"%PDF",
    "application/epub+zip": b"PK\x03\x04",
    "application/zip": b"PK\x03\x04",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": b"PK\x03\x04",
}

DANGEROUS_EXTENSIONS = {
    ".exe", ".bat", ".cmd", ".sh", ".js", ".py", ".php", ".jsp",
    ".asp", ".aspx", ".dll", ".so", ".dylib", ".msi", ".com", ".scr",
    ".ps1", ".vbs", ".wsf", ".jar", ".apk", ".msix", ".hta", ".cgi",
}


def detect_format(filename: str) -> Optional[DocumentFormat]:
    """Detect the document format from a filename extension.

    Args:
        filename: The filename.

    Returns:
        The format or None if unsupported.
    """
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return EXTENSION_TO_FORMAT.get(ext)


def validate_extension(filename: str) -> FileValidationStatus:
    """Validate the file extension against the allowed list.

    Args:
        filename: The filename.

    Returns:
        FileValidationStatus.PASSED or FAILED.

    Raises:
        FileValidationError: If the extension is dangerous or unsupported.
        SuspiciousFileError: If the extension is disallowed.
    """
    ext = os.path.splitext(filename)[1].lower()
    if ext in DANGEROUS_EXTENSIONS:
        raise SuspiciousFileError(
            "File extension is disallowed for security reasons",
            details={"extension": ext},
        )
    if not ext:
        raise FileValidationError("File has no extension", details={"filename": filename})
    if ext.lstrip(".") not in settings.ALLOWED_UPLOAD_EXTENSIONS:
        raise FileValidationError(
            f"Unsupported file extension '{ext}'. Allowed: "
            f"{', '.join(settings.ALLOWED_UPLOAD_EXTENSIONS)}",
            error_code="UNSUPPORTED_EXTENSION",
            details={"extension": ext},
        )
    return FileValidationStatus.PASSED


def validate_mime_type(mime_type: str) -> FileValidationStatus:
    """Validate the declared MIME type against allowed values.

    Args:
        mime_type: The MIME type.

    Returns:
        FileValidationStatus.PASSED or FAILED.

    Raises:
        FileValidationError: If the MIME type is not allowed.
    """
    if mime_type not in settings.ALLOWED_UPLOAD_MIME_TYPES:
        raise FileValidationError(
            f"Unsupported MIME type '{mime_type}'",
            error_code="UNSUPPORTED_MIME_TYPE",
            details={"mime_type": mime_type},
        )
    return FileValidationStatus.PASSED


def validate_file_size(size_bytes: int) -> FileValidationStatus:
    """Validate the file size against the maximum allowed.

    Args:
        size_bytes: File size in bytes.

    Returns:
        FileValidationStatus.PASSED.

    Raises:
        FileTooLargeError: If the file exceeds the max size.
    """
    max_bytes = settings.MAX_UPLOAD_SIZE_BYTES
    if size_bytes > max_bytes:
        raise FileTooLargeError(
            f"File exceeds the maximum allowed size of "
            f"{settings.MAX_UPLOAD_SIZE_MB} MB",
            details={
                "size_bytes": size_bytes,
                "max_bytes": max_bytes,
                "max_mb": settings.MAX_UPLOAD_SIZE_MB,
            },
        )
    return FileValidationStatus.PASSED


def validate_magic_bytes(data: bytes, mime_type: str) -> FileValidationStatus:
    """Validate the file's magic bytes against the declared MIME type.

    Args:
        data: The file bytes.
        mime_type: The declared MIME type.

    Returns:
        FileValidationStatus.PASSED or SUSPICIOUS.

    Raises:
        SuspiciousFileError: If the magic bytes mismatch.
    """
    expected = MAGIC_SIGNATURES.get(mime_type)
    if expected:
        if not data.startswith(expected):
            raise SuspiciousFileError(
                "File content does not match its declared type",
                details={"mime_type": mime_type},
            )
        return FileValidationStatus.PASSED
    # For text/plain and unknown, accept.
    return FileValidationStatus.PASSED


async def run_virus_scan(data: bytes) -> Tuple[bool, str]:
    """Run an optional virus scan via ClamAV (hook).

    Args:
        data: The file bytes.

    Returns:
        A tuple of (is_clean, scan_result).
    """
    if not settings.CLAMAV_ENABLED:
        return True, "clamav_disabled"
    try:
        # Imported lazily to avoid hard dependency when disabled.
        import io

        import clamd

        cd = clamd.ClamdNetworkSocket(settings.CLAMAV_HOST, settings.CLAMAV_PORT)
        result = cd.instream(io.BytesIO(data))
        status = result.get("stream", ("", ""))[0]
        clean = status != "FOUND"
        return clean, status
    except Exception as exc:  # pragma: no cover
        logger.error("Virus scan failed: {}", exc)
        # Fail closed for security.
        return False, f"scan_error: {exc}"


async def validate_file_async(
    filename: str,
    mime_type: str,
    size_bytes: int,
    data: bytes,
    *,
    existing_checksum: Optional[str] = None,
) -> dict:
    """Run the full file validation pipeline asynchronously.

    Args:
        filename: Original filename.
        mime_type: Declared MIME type.
        size_bytes: File size.
        data: File bytes.
        existing_checksum: Optional existing checksum.

    Returns:
        A dict with validation results.

    Raises:
        FileValidationError: For validation failures.
        FileTooLargeError: If too large.
        SuspiciousFileError: If dangerous.
        DuplicateFileError: If duplicate.
    """
    # 1. Extension validation
    validate_extension(filename)

    # 2. MIME validation
    validate_mime_type(mime_type)

    # 3. Size validation
    validate_file_size(size_bytes)

    # 4. Magic bytes
    validate_magic_bytes(data, mime_type)

    # 5. Virus scan hook
    clean, scan_result = await run_virus_scan(data)
    if not clean:
        raise SuspiciousFileError(
            "File failed virus scan",
            details={"scan_result": scan_result},
        )

    # 6. Checksum
    checksum = compute_sha256(data)
    if existing_checksum and existing_checksum == checksum:
        raise DuplicateFileError(
            "A file with identical content already exists",
            details={"checksum": existing_checksum},
        )

    # 7. Safe filename
    safe_filename = generate_safe_filename(filename)

    return {
        "checksum_sha256": checksum,
        "safe_filename": safe_filename,
        "format": detect_format(filename),
        "virus_scan_result": scan_result,
        "validation_status": FileValidationStatus.PASSED,
    }
