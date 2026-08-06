"""
PDF parser using PyMuPDF (fitz).

WHY THIS FILE EXISTS:
    PDF is the most common format for contracts and legal documents. However,
    PDFs are notoriously tricky because they can contain:
        - Pure text (selectable)          -> easy to read
        - Scanned images (no text layer)  -> need OCR (out of scope for now)
        - Embedded fonts with odd encodings

WHY PyMuPDF:
    - Fast (C-based)
    - Extracts text *per page* natively, which preserves page order.
    - Lightweight compared to pdfplumber for our use case.

ALTERNATIVES:
    - pdfplumber: more detailed layout info but slower.
    - pypdf: simpler but less robust for complex layouts.
    - PyMuPDF: best speed/robustness balance for page-ordered text.
"""

from __future__ import annotations

import logging
from pathlib import Path

from ..utils import CorruptFileError, Document, Page

logger = logging.getLogger(__name__)


class PDFParser:
    """Extracts text from a PDF file, page by page."""

    def extract(self, path: Path) -> Document:
        """
        Parse a PDF and return a Document with page-ordered text.

        Args:
            path: Path to the .pdf file.

        Returns:
            Document: document_name + ordered pages.

        Raises:
            CorruptFileError: if the PDF cannot be opened or has no pages.
        """
        try:
            # PyMuPDF is imported lazily so the module can be imported even if
            # the optional dependency is not installed (graceful degradation).
            import fitz  # type: ignore
        except ImportError as exc:  # pragma: no cover
            raise CorruptFileError(
                "PyMuPDF is not installed. Run: pip install PyMuPDF"
            ) from exc

        try:
            # fitz.open() gives us a document object with a .pages iterator.
            pdf = fitz.open(path)
        except Exception as exc:
            logger.exception("Failed to open PDF: %s", path)
            raise CorruptFileError(f"Cannot open PDF: {path}") from exc

        pages: list[Page] = []
        try:
            # Iterate over pages in document order. PyMuPDF is 0-indexed,
            # but our public JSON contract is 1-indexed (page numbers humans use).
            for index, page in enumerate(pdf, start=1):
                text = page.get_text("text")
                pages.append(Page(page=index, text=text))
        finally:
            # Always close the PDF to free the file handle.
            pdf.close()

        if not pages:
            raise CorruptFileError(f"PDF has no pages: {path}")

        logger.info("Parsed %s pages from %s", len(pages), path.name)
        return Document(document_name=path.name, pages=pages)
