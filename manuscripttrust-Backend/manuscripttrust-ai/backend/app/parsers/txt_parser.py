"""Plain text document parser (TICKET-006)."""

from __future__ import annotations

import re


def parse_txt(data: bytes, filename: str) -> dict:
    """Extract text from a plain-text file.

    Args:
        data: The TXT file bytes.
        filename: The original filename.

    Returns:
        A dict with content_text, word_count, page_count and metadata.
    """
    try:
        content_text = data.decode("utf-8", errors="replace")
    except Exception:  # pragma: no cover
        content_text = data.decode("latin-1", errors="replace")
    word_count = len(re.findall(r"\S+", content_text))
    return {
        "content_text": content_text,
        "word_count": word_count,
        "page_count": None,
        "metadata": {
            "format": "txt",
            "filename": filename,
            "char_count": len(content_text),
        },
    }
