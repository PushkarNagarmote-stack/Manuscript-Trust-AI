"""
High-level Document Parsing Engine facade (TICKET-008).

WHY THIS FILE EXISTS:
    The instructions specify a `parser.py` at the ai_engine/ level. This acts
    as the convenience facade that re-exports the robust lower-level API from
    the `parsers` package. External callers (e.g. the FastAPI layer) can simply
    do `from ai_engine.parser import parse_document`.

This keeps a clean public API while the real logic lives in organised submodules.
"""

from __future__ import annotations

import logging
from pathlib import Path

from .parsers import get_parser, parse_document
from .utils import Document, ParsingError, UnsupportedFormatError

logger = logging.getLogger(__name__)

__all__ = [
    "Document",
    "ParsingError",
    "UnsupportedFormatError",
    "get_parser",
    "parse_document",
]
