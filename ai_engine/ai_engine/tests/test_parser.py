"""
Unit tests for the Document Parsing Engine (TICKET-008).

These tests verify:
    - TXT parsing produces the correct Document structure.
    - DOCX parsing preserves headings and paragraphs.
    - PDF parsing counts pages correctly.
    - EPUB parsing flattens HTML to text.
    - Unsupported formats raise UnsupportedFormatError.
    - Missing files raise ParsingError.
    - Malformed/empty files raise a parsing error.

We create real sample files in a temp directory so the tests exercise the actual
parsers rather than mocked objects.
"""

from __future__ import annotations

import shutil
import tempfile
from pathlib import Path

import pytest

from ..parser import parse_document
from ..parsers import get_parser
from ..utils import (
    CorruptFileError,
    Document,
    ParsingError,
    UnsupportedFormatError,
    is_supported,
)


@pytest.fixture
def tmp():
    """Create a temporary directory for sample files."""
    dir_ = tempfile.mkdtemp()
    yield Path(dir_)
    shutil.rmtree(dir_, ignore_errors=True)


# --------------------------------------------------------------------------- #
# TXT
# --------------------------------------------------------------------------- #
def test_txt_parsing(tmp):
    path = tmp / "notes.txt"
    path.write_text("Line one.\n\nLine two.\n", encoding="utf-8")

    doc = parse_document(path)

    assert isinstance(doc, Document)
    assert doc.document_name == "notes.txt"
    assert len(doc.pages) == 1
    assert "Line one." in doc.pages[0].text
    assert "Line two." in doc.pages[0].text


def test_txt_empty_raises(tmp):
    path = tmp / "empty.txt"
    path.write_text("   \n  ", encoding="utf-8")

    with pytest.raises((CorruptFileError, ParsingError)):
        parse_document(path)


# --------------------------------------------------------------------------- #
# DOCX
# --------------------------------------------------------------------------- #
def test_docx_parsing_heading_and_paragraph(tmp):
    from docx import Document as DocxDoc

    path = tmp / "sample.docx"
    d = DocxDoc()
    d.add_heading("My Title", level=1)
    d.add_paragraph("First paragraph.")
    d.add_paragraph("Second paragraph.")
    d.save(str(path))

    doc = parse_document(path)

    assert doc.document_name == "sample.docx"
    full = doc.pages[0].text
    assert "My Title" in full
    assert "First paragraph." in full
    assert "Second paragraph." in full
    # Heading should be marked with '#'.
    assert "# My Title" in full


# --------------------------------------------------------------------------- #
# PDF
# --------------------------------------------------------------------------- #
def test_pdf_parsing(tmp):
    # PyMuPDF can create a PDF from scratch.
    import fitz

    path = tmp / "sample.pdf"
    pdf = fitz.open()
    page = pdf.new_page()
    page.insert_text((72, 72), "Hello PDF world")
    pdf.save(str(path))
    pdf.close()

    doc = parse_document(path)

    assert doc.document_name == "sample.pdf"
    assert len(doc.pages) == 1
    assert "Hello PDF world" in doc.pages[0].text


# --------------------------------------------------------------------------- #
# EPUB
# --------------------------------------------------------------------------- #
def test_epub_parsing(tmp):
    from ebooklib import epub

    path = tmp / "sample.epub"
    book = epub.EpubBook()
    book.set_identifier("id123")
    book.set_title("Sample Book")
    book.set_language("en")

    c1 = epub.EpubHtml(title="Chapter 1", file_name="chap_01.xhtml", lang="en")
    c1.content = "<html><body><h1>Chapter 1</h1><p>Hello <b>EPUB</b> world.</p></body></html>"
    book.add_item(c1)
    book.toc = (c1,)
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())
    book.spine = ["nav", c1]

    epub.write_epub(str(path), book)

    doc = parse_document(path)

    assert doc.document_name == "sample.epub"
    full = " ".join(p.text for p in doc.pages)
    assert "Chapter 1" in full
    assert "Hello EPUB world." in full


# --------------------------------------------------------------------------- #
# Edge cases
# --------------------------------------------------------------------------- #
def test_unsupported_format(tmp):
    path = tmp / "data.xyz"
    path.write_text("hello", encoding="utf-8")
    with pytest.raises(UnsupportedFormatError):
        parse_document(path)


def test_missing_file_raises(tmp):
    with pytest.raises(ParsingError):
        parse_document(tmp / "nope.pdf")


def test_is_supported():
    assert is_supported(Path("a.pdf"))
    assert is_supported(Path("a.docx"))
    assert is_supported(Path("a.epub"))
    assert is_supported(Path("a.indd"))
    assert is_supported(Path("a.txt"))
    assert not is_supported(Path("a.xyz"))


def test_get_parser_returns_expected_types(tmp):
    assert get_parser(Path("a.pdf")).__class__.__name__ == "PDFParser"
    assert get_parser(Path("a.docx")).__class__.__name__ == "DOCXParser"
    assert get_parser(Path("a.epub")).__class__.__name__ == "EPUBParser"
    assert get_parser(Path("a.indd")).__class__.__name__ == "INDDParser"
    assert get_parser(Path("a.txt")).__class__.__name__ == "TXTParser"


def test_document_to_dict_shape():
    doc = Document(document_name="x.pdf", pages=[])
    assert doc.to_dict() == {"document_name": "x.pdf", "pages": []}
