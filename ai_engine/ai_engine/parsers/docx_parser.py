"""
DOCX parser using python-docx.

WHY THIS FILE EXISTS:
    DOCX is the native Word format. It is a ZIP archive containing XML.
    python-docx handles the XML parsing for us and exposes:
        - paragraphs (with optional heading styles)
        - tables

WHY PREVEMBER HEADINGS:
    TICKET-008 requires preserving headings "if possible". python-docx exposes
    paragraph style names (e.g. 'Heading 1'), so we can mark them. We keep them
    inline in the text with a lightweight marker so the normalizer can decide
    how to treat them later.

WHY NOT TABLES:
    We flatten table cell text into normal paragraphs so the output stays a
    simple, page-ordered list of text blocks. A DOCX page layout is font/`size
    dependent, so we cannot reliably know physical page boundaries. We therefore
    treat the whole document as "page 1" (a single logical page) and note this
    limitation in the code.
"""

from __future__ import annotations

import logging
from pathlib import Path

from docx import Document as DocxDocument  # type: ignore

from ..utils import CorruptFileError, Document, Page

logger = logging.getLogger(__name__)


class DOCXParser:
    """Extracts text from a DOCX file, preserving headings and paragraphs."""

    def extract(self, path: Path) -> Document:
        """
        Parse a DOCX and return a Document.

        Args:
            path: Path to the .docx file.

        Returns:
            Document: document_name + text (single logical page).

        Raises:
            CorruptFileError: if the DOCX cannot be opened.
        """
        try:
            doc = DocxDocument(str(path))
        except Exception as exc:
            logger.exception("Failed to open DOCX: %s", path)
            raise CorruptFileError(f"Cannot open DOCX: {path}") from exc

        blocks: list[str] = []

        # Iterate the body elements in document order.
        # python-docx exposes paragraphs and tables separately; we must merge
        # them in document order to preserve structure. We walk the parent
        # element's children to keep ordering correct.
        from docx.table import Table  # type: ignore
        from docx.text.paragraph import Paragraph  # type: ignore

        for child in doc.element.body.iterchildren():
            if child.tag.endswith("p"):
                paragraph = Paragraph(child, doc)
                text, is_heading = self._format_paragraph(paragraph)
                if text:
                    blocks.append(text)
            elif child.tag.endswith("tbl"):
                table = Table(child, doc)
                for row in table.rows:
                    cells = [cell.text.strip() for cell in row.cells]
                    blocks.append(" | ".join(cells))

        if not blocks:
            raise CorruptFileError(f"DOCX contains no readable text: {path}")

        # Single logical page for DOCX (page boundaries not reliably available).
        text = "\n".join(blocks)
        logger.info("Parsed DOCX %s (%d blocks)", path.name, len(blocks))
        return Document(document_name=path.name, pages=[Page(page=1, text=text)])

    @staticmethod
    def _format_paragraph(paragraph) -> tuple[str, bool]:
        """
        Return (text, is_heading) for a paragraph.

        We prefix headings with a double-newline and a '#' marker so the
        normalizer can recognise and preserve them as headings.
        """
        style = paragraph.style.name if paragraph.style else ""
        is_heading = style.lower().startswith("heading")
        text = paragraph.text.strip()
        if not text:
            return "", False
        if is_heading:
            return f"\n# {text}", True
        return text, False
