"""Unit tests for document parsers (TICKET-006)."""

from __future__ import annotations

import pytest

from app.models.enums import DocumentFormat
from app.parsers.docx_parser import parse_docx
from app.parsers.parser import parse_document
from app.parsers.txt_parser import parse_txt


class TestTxtParser:
    """Plain-text parser tests."""

    def test_parses_text(self) -> None:
        """Extract text from a plain-text document."""
        result = parse_txt(b"Hello world\nThis is a test.", "doc.txt")
        assert result["content_text"] == "Hello world\nThis is a test."
        assert result["word_count"] == 6
        assert result["page_count"] is None

    def test_handles_binary_errors(self) -> None:
        """Invalid UTF-8 is handled gracefully."""
        result = parse_txt(b"\xff\xfe\x00 invalid", "binary.txt")
        assert isinstance(result["content_text"], str)


class TestDocxParser:
    """DOCX parser tests."""

    def test_unsupported_bytes_raises(self) -> None:
        """Invalid DOCX bytes raise ValueError."""
        with pytest.raises(ValueError):
            parse_docx(b"not a real docx file", "broken.docx")


class TestParseDocument:
    """Dispatch registry tests."""

    def test_parse_txt_dispatch(self) -> None:
        """TXT dispatch returns parsed content."""
        result = parse_document(DocumentFormat.TXT, b"hello", "h.txt")
        assert "content_text" in result

    def test_parse_indd_dispatch(self) -> None:
        """INDD dispatch returns metadata-only result."""
        result = parse_document(DocumentFormat.INDD, b"\x00\x01", "design.indd")
        assert result["content_text"] is None
        assert result["metadata"]["format"] == "indd"

    def test_unsupported_format_raises(self) -> None:
        """An unsupported format raises ValueError."""
        with pytest.raises(ValueError):
            parse_document("unknown", b"data", "file.xyz")  # type: ignore[arg-type]
