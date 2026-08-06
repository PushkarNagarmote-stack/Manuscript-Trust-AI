"""PDF document parser (TICKET-006)."""

from __future__ import annotations

import io
import re


def parse_pdf(data: bytes, filename: str) -> dict:
    """Extract text and metadata from a PDF file.

    Args:
        data: The PDF file bytes.
        filename: The original filename.

    Returns:
        A dict with content_text, word_count, page_count and metadata.

    Raises:
        ValueError: If the file cannot be parsed.
    """
    try:
        from pypdf import PdfReader

        reader = PdfReader(io.BytesIO(data))
        pages = []
        for page in reader.pages:
            text = page.extract_text() or ""
            pages.append(text.strip())
        content_text = "\n\n".join(page for page in pages if page)
        word_count = len(re.findall(r"\S+", content_text))
        return {
            "content_text": content_text,
            "word_count": word_count,
            "page_count": len(reader.pages),
            "metadata": {
                "format": "pdf",
                "page_count": len(reader.pages),
                "filename": filename,
            },
        }
    except Exception as exc:  # pragma: no cover
        raise ValueError(f"Failed to parse PDF: {exc}") from exc
