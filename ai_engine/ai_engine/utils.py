"""
Shared utilities and domain models for the AI engine.

This module acts as the "keystone" of the whole package. It defines:

    - The `Page` dataclass: one page of text.
    - The `Document` dataclass: the output JSON structure required by TICKET-008.
    - The `ParsingError` exception hierarchy for robust error handling.
    - Helper functions for file extension detection and safe imports.

Keeping these shared pieces here avoids code duplication across all the
format-specific parsers (DRY principle).
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

logger = logging.getLogger(__name__)


# --------------------------------------------------------------------------- #
# Domain Models
# --------------------------------------------------------------------------- #
@dataclass
class Page:
    """A single page of extracted text."""

    page: int
    text: str


@dataclass
class Document:
    """
    The unified, structured output of the parsing engine.

    This matches the required JSON shape from TICKET-008:
        {
            "document_name": "...",
            "pages": [
                {"page": 1, "text": "..."}
            ]
        }
    """

    document_name: str
    pages: List[Page] = field(default_factory=list)

    def to_dict(self) -> dict:
        """Convert to a plain JSON-serialisable dictionary."""
        return {
            "document_name": self.document_name,
            "pages": [{"page": p.page, "text": p.text} for p in self.pages],
        }


# --------------------------------------------------------------------------- #
# Exception Hierarchy
# --------------------------------------------------------------------------- #
class ParsingError(Exception):
    """Base class for all parsing-related errors."""


class UnsupportedFormatError(ParsingError):
    """Raised when a file extension has no registered parser."""


class CorruptFileError(ParsingError):
    """Raised when a file exists but cannot be read/parsed."""


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".epub", ".indd", ".txt"}


def get_extension(path: Path) -> str:
    """
    Return the lowercase file extension including the dot.

    Example:
        get_extension(Path("report.PDF")) -> ".pdf"
    """
    return path.suffix.lower()


def is_supported(path: Path) -> bool:
    """Return True if the file extension is one we can parse."""
    return get_extension(path) in SUPPORTED_EXTENSIONS
