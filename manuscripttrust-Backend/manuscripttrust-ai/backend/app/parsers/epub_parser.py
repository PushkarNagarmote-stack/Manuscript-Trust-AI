"""EPUB document parser (TICKET-006)."""

from __future__ import annotations

import io
import re


def parse_epub(data: bytes, filename: str) -> dict:
    """Extract text and metadata from an EPUB file.

    Args:
        data: The EPUB file bytes.
        filename: The original filename.

    Returns:
        A dict with content_text, word_count, page_count and metadata.

    Raises:
        ValueError: If the file cannot be parsed.
    """
    try:
        from bs4 import BeautifulSoup
        from ebooklib import ITEM_DOCUMENT, epub

        book = epub.read_epub(io.BytesIO(data))
        chunks = []
        for item in book.get_items_of_type(ITEM_DOCUMENT):
            soup = BeautifulSoup(item.get_content(), "html.parser")
            text = soup.get_text(" ", strip=True)
            if text:
                chunks.append(text)
        content_text = "\n\n".join(chunks)
        word_count = len(re.findall(r"\S+", content_text))
        return {
            "content_text": content_text,
            "word_count": word_count,
            "page_count": None,
            "metadata": {
                "format": "epub",
                "title": getattr(book, "title", None),
                "filename": filename,
            },
        }
    except Exception as exc:  # pragma: no cover
        raise ValueError(f"Failed to parse EPUB: {exc}") from exc
