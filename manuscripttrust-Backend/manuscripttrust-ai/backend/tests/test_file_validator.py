"""Unit tests for the file validation pipeline (TICKET-023)."""

from __future__ import annotations

import pytest

from app.core.exceptions import (
    FileTooLargeError,
    FileValidationError,
    SuspiciousFileError,
)
from app.models.enums import FileValidationStatus
from app.utils.file_validator import (
    detect_format,
    validate_extension,
    validate_file_size,
    validate_magic_bytes,
    validate_mime_type,
)


class TestDetectFormat:
    """Format detection tests."""

    def test_detects_docx(self) -> None:
        """Detect DOCX from a filename."""
        fmt = detect_format("manuscript.docx")
        assert fmt is not None
        assert fmt.value == "docx"

    def test_detects_pdf(self) -> None:
        """Detect PDF from a filename."""
        fmt = detect_format("manuscript.pdf")
        assert fmt is not None
        assert fmt.value == "pdf"

    def test_unsupported_returns_none(self) -> None:
        """Unsupported extensions return None."""
        assert detect_format("file.exe") is None


class TestValidateExtension:
    """Extension validation tests."""

    def test_allows_known_extension(self) -> None:
        """Known extensions pass validation."""
        assert validate_extension("report.docx") == FileValidationStatus.PASSED

    def test_rejects_dangerous_extension(self) -> None:
        """Dangerous extensions are rejected."""
        with pytest.raises(SuspiciousFileError):
            validate_extension("script.exe")

    def test_rejects_unsupported_extension(self) -> None:
        """Unsupported extensions are rejected."""
        with pytest.raises(FileValidationError):
            validate_extension("data.csv")


class TestValidateMimeType:
    """MIME type validation tests."""

    def test_allows_known_mime(self) -> None:
        """Known MIME types pass."""
        assert (
            validate_mime_type(
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )
            == FileValidationStatus.PASSED
        )

    def test_rejects_unknown_mime(self) -> None:
        """Unknown MIME types are rejected."""
        with pytest.raises(FileValidationError):
            validate_mime_type("application/x-msdownload")


class TestValidateSize:
    """File size validation tests."""

    def test_small_file_passes(self) -> None:
        """A small file passes size validation."""
        assert validate_file_size(1024) == FileValidationStatus.PASSED


class TestValidateMagicBytes:
    """Magic-byte validation tests."""

    def test_pdf_magic_bytes(self) -> None:
        """A PDF signature passes PDF MIME validation."""
        assert (
            validate_magic_bytes(b"%PDF-1.4", "application/pdf")
            == FileValidationStatus.PASSED
        )

    def test_mismatched_magic_bytes(self) -> None:
        """Mismatched magic bytes raise SuspiciousFileError."""
        with pytest.raises(SuspiciousFileError):
            validate_magic_bytes(b"not-a-pdf", "application/pdf")
