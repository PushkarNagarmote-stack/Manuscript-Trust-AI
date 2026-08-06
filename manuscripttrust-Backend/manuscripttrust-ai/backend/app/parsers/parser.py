"""File parser registry for supported document formats (TICKET-006)."""

from __future__ import annotations

from typing import Optional

from app.models.enums import DocumentFormat
from app.utils.logging import get_logger

logger = get_logger(__name__)


def parse_document(
    fmt: DocumentFormat,
    data: bytes,
    filename: str,
) -> dict:
    """Parse a document and return extracted text and metadata.

    Args:
        fmt: The document format.
        data: The raw file bytes.
        filename: The original filename.

    Returns:
        A dict with content_text, word_count, page_count and metadata.

    Raises:
        ValueError: If the format is unsupported.
    """
    from app.parsers.docx_parser import parse_docx
    from app.parsers.pdf_parser import parse_pdf
    from app.parsers.txt_parser import parse_txt
    from app.parsers.epub_parser import parse_epub

    parsers = {
        DocumentFormat.DOCX: parse_docx,
        DocumentFormat.PDF: parse_pdf,
        DocumentFormat.EPUB: parse_epub,
        DocumentFormat.TXT: parse_txt,
        DocumentFormat.INDD: _parse_indd,
    }
    parser = parsers.get(fmt)
    if parser is None:
        raise ValueError(f"Unsupported format: {fmt}")
    return parser(data, filename)


def _parse_indd(data: bytes, filename: str) -> dict:
    """Parse an Adobe InDesign file (metadata only).

    Args:
        data: The file bytes.
        filename: The original filename.

    Returns:
        A dict with minimal metadata.
    """
    return {
        "content_text": None,
        "word_count": None,
        "page_count": None,
        "metadata": {
            "format": "indd",
            "note": "INDD parsed as binary; no text extraction available",
            "size_bytes": len(data),
        },
    }
