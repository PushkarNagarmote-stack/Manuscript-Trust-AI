"""
EPUB parser using ebooklib.

WHY THIS FILE EXISTS:
    EPUB is the standard ebook format. It is essentially a ZIP of HTML/"content
    documents". The text is split across multiple HTML files (chapters/sections).

WHY ebooklib:
    - Purpose-built for reading EPUB structure.
    - Gives us access to the spine (ordered list of content documents).

WHY NORMALIZE HTML:
    EPUB text is HTML. We strip tags and decode entities to get plain text.
    We use Python's html.parser to keep it dependency-free.

PAGE HANDLING:
    EPUBs don't have physical pages. We treat each spine item (chapter) as a
    pseudo-page so ordering is preserved and the output remains structured.
"""

from __future__ import annotations

import html
import logging
import re
from html.parser import HTMLParser
from pathlib import Path

from ebooklib import ITEM_DOCUMENT, epub  # type: ignore

from ..utils import CorruptFileError, Document, Page

logger = logging.getLogger(__name__)


class _TextExtractor(HTMLParser):
    """Minimal HTML parser that collects visible text."""

    def __init__(self) -> None:
        super().__init__()
        self._parts: list[str] = []
        self._skip = False

    def handle_starttag(self, tag, attrs):
        # Skip script/style content.
        if tag in ("script", "style"):
            self._skip = True
        # Add spacing for block-level tags to keep words separated.
        if tag in ("p", "div", "br", "li", "h1", "h2", "h3", "h4", "h5", "h6"):
            self._parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self._skip = False
        if tag in ("p", "div", "li", "h1", "h2", "h3", "h4", "h5", "h6"):
            self._parts.append("\n")

    def handle_data(self, data):
        if not self._skip:
            self._parts.append(data)

    def get_text(self) -> str:
        return "".join(self._parts)


class EPUBParser:
    """Extracts text from an EPUB file, ordered by the spine."""

    def extract(self, path: Path) -> Document:
        """
        Parse an EPUB and return a Document.

        Args:
            path: Path to the .epub file.

        Returns:
            Document: document_name + spine-ordered pages.

        Raises:
            CorruptFileError: if the EPUB cannot be opened.
        """
        try:
            book = epub.read_epub(str(path))
        except Exception as exc:
            logger.exception("Failed to open EPUB: %s", path)
            raise CorruptFileError(f"Cannot open EPUB: {path}") from exc

        pages: list[Page] = []
        page_no = 1

        for item in book.get_items_of_type(ITEM_DOCUMENT):
            # ebooklib returns bytes; decode to text.
            raw = item.get_content()
            try:
                content = raw.decode("utf-8")
            except UnicodeDecodeError:
                content = raw.decode("utf-8", errors="replace")

            extractor = _TextExtractor()
            extractor.feed(content)
            text = extractor.get_text()

            # Collapse excessive blank lines but keep paragraph breaks.
            text = re.sub(r"[ \t]+", " ", text)
            text = re.sub(r"\n{3,}", "\n\n", text).strip()
            text = html.unescape(text)

            if text:
                pages.append(Page(page=page_no, text=text))
                page_no += 1

        if not pages:
            raise CorruptFileError(f"EPUB contains no readable text: {path}")

        logger.info("Parsed EPUB %s (%d chapters)", path.name, len(pages))
        return Document(document_name=path.name, pages=pages)
