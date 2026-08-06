"""
TXT parser.

WHY THIS FILE EXISTS:
    Plain text is the simplest format. There are no pages, styles, or metadata.
    We read the whole file as a single logical page.

WHY ENCODING HANDLING:
    Text files can be UTF-8, Latin-1, etc. We try UTF-8 first (most common),
    then fall back to a permissive decode so we never crash on exotic files.
"""

from __future__ import annotations

import logging
from pathlib import Path

from ..utils import CorruptFileError, Document, Page

logger = logging.getLogger(__name__)


class TXTParser:
    """Extracts text from a plain-text file."""

    def extract(self, path: Path) -> Document:
        """
        Parse a TXT file and return a Document.

        Args:
            path: Path to the .txt file.

        Returns:
            Document: document_name + single page of text.

        Raises:
            CorruptFileError: if the file is empty or unreadable.
        """
        try:
            raw = path.read_bytes()
        except OSError as exc:
            logger.exception("Failed to read TXT: %s", path)
            raise CorruptFileError(f"Cannot read file: {path}") from exc

        # Try UTF-8, then fall back to a lossy decode.
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            text = raw.decode("utf-8", errors="replace")

        if not text.strip():
            raise CorruptFileError(f"TXT file is empty: {path}")

        logger.info("Parsed TXT %s (%d chars)", path.name, len(text))
        return Document(document_name=path.name, pages=[Page(page=1, text=text)])
