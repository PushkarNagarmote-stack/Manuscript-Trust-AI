"""
Parser registry (Strategy + Factory pattern).

WHY THIS FILE EXISTS:
    We want ONE entry point to parse any supported format. This is the classic
    Factory pattern: given a file path, we inspect its extension and return the
    correct parser instance. This keeps the calling code clean and follows the
    Open/Closed Principle — adding a new format only requires registering a new
    parser here, without touching callers.
"""

from __future__ import annotations

import logging
from pathlib import Path

from ..utils import (
    Document,
    ParsingError,
    UnsupportedFormatError,
    get_extension,
    is_supported,
)
from .docx_parser import DOCXParser
from .epub_parser import EPUBParser
from .indd_parser import INDDParser
from .pdf_parser import PDFParser
from .txt_parser import TXTParser

logger = logging.getLogger(__name__)

# Registry mapping extension -> parser class.
# This is the single source of truth for "which parser handles which format".
_PARSER_REGISTRY: dict[str, type] = {
    ".pdf": PDFParser,
    ".docx": DOCXParser,
    ".epub": EPUBParser,
    ".indd": INDDParser,
    ".txt": TXTParser,
}


def get_parser(path: Path):
    """
    Return an instance of the parser appropriate for the file's extension.

    Args:
        path: Path to the document file.

    Returns:
        A parser object with an `.extract(Path) -> Document` method.

    Raises:
        UnsupportedFormatError: if the extension is not registered.
    """
    if not is_supported(path):
        raise UnsupportedFormatError(
            f"Unsupported file format '{get_extension(path)}'. "
            f"Supported formats: {', '.join(sorted(_PARSER_REGISTRY))}"
        )
    parser_cls = _PARSER_REGISTRY[get_extension(path)]
    return parser_cls()


def parse_document(path: Path) -> Document:
    """
    High-level entry point: parse any supported document into a Document.

    This is the main public API for Epic 4.

    Args:
        path: Path to the document file.

    Returns:
        Document: normalized page-ordered structure.

    Raises:
        ParsingError: wrapped from any parser failure.
    """
    path = Path(path)
    if not path.exists():
        raise ParsingError(f"File does not exist: {path}")

    try:
        parser = get_parser(path)
        logger.info("Parsing %s with %s", path.name, type(parser).__name__)
        return parser.extract(path)
    except ParsingError:
        raise
    except Exception as exc:
        logger.exception("Unexpected error parsing %s", path)
        raise ParsingError(f"Failed to parse {path.name}: {exc}") from exc
