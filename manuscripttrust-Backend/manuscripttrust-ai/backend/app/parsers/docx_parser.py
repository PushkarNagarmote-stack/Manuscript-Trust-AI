"""DOCX document parser (TICKET-006)."""

from __future__ import annotations

import io
import re


def parse_docx(data: bytes, filename: str) -> dict:
    """Extract text and metadata from a DOCX file.

    Args:
        data: The DOCX file bytes.
        filename: The original filename.

    Returns:
        A dict with content_text, word_count, page_count and metadata.

    Raises:
        ValueError: If the file cannot be parsed.
    """
    try:
        from docx import Document

        doc = Document(io.BytesIO(data))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        content_text = "\n".join(paragraphs)
        word_count = len(re.findall(r"\S+", content_text))
        sections = doc.sections
        return {
            "content_text": content_text,
            "word_count": word_count,
            "page_count": len(sections) if sections else None,
            "metadata": {
                "format": "docx",
                "paragraph_count": len(paragraphs),
                "filename": filename,
            },
        }
    except Exception as exc:  # pragma: no cover
        raise ValueError(f"Failed to parse DOCX: {exc}") from exc
