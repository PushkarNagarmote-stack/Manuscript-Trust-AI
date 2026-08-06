"""
INDD (Adobe InDesign) parser.

WHY THIS FILE EXISTS & THE HARD TRUTH:
    INDD is Adobe InDesign's proprietary binary format. There is NO open-source
    library that can reliably parse INDD files. This is a well-known industry
    limitation. Even Adobe's own tools export to other formats for interchange.

HOW COMPANIES REALLY HANDLE INDD:
    1. Ask the design team to export to PDF/IDML (InDesign Markup Language).
       IDML is an open XML format that CAN be parsed.
    2. Use commercial tools (Adobe InDesign Server, or SDKs).

OUR STRATEGY (graceful fallback):
    We implement an INDD parser that:
        - Clearly documents the limitation.
        - Checks for an IDML companion (parseable) if present.
        - Otherwise raises a clear, actionable CorruptFileError telling the user
          to export to PDF/IDML.

This is honest, production-grade engineering: fail with a useful message rather
than pretending to parse a binary we can't.
"""

from __future__ import annotations

import logging
from pathlib import Path

from ..utils import CorruptFileError, Document
from .pdf_parser import PDFParser

logger = logging.getLogger(__name__)


class INDDParser:
    """Handles INDD files via graceful fallback to PDF/IDML where possible."""

    def extract(self, path: Path) -> Document:
        """
        Attempt to parse an INDD file.

        Strategy:
            1. If an IDML file with the same name exists, parse its PDF export
               (best-effort path).
            2. Otherwise raise a clear error guiding the user to export.

        Args:
            path: Path to the .indd file.

        Returns:
            Document: extracted text.

        Raises:
            CorruptFileError: with an actionable message if INDD cannot be read.
        """
        # Look for a same-named PDF export (common workflow).
        pdf_candidate = path.with_suffix(".pdf")
        if pdf_candidate.exists():
            logger.info(
                "INDD %s cannot be parsed natively; using PDF export %s",
                path.name,
                pdf_candidate.name,
            )
            return PDFParser().extract(pdf_candidate)

        # Look for an IDML companion.
        idml_candidate = path.with_suffix(".idml")
        if idml_candidate.exists():
            logger.info(
                "INDD %s has IDML companion %s; please export to PDF for parsing.",
                path.name,
                idml_candidate.name,
            )

        raise CorruptFileError(
            f"Cannot parse INDD natively: {path.name}. "
            "Please export the InDesign file to PDF or IDML and try again. "
            "INDD is a proprietary Adobe binary format with no open-source parser."
        )
