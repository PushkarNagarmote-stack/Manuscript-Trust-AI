"""
AI Analysis Router — POST /api/ai/analyze
==========================================
Accepts two manuscript files (+ optional corrections), extracts their text,
calls GeminiService, and returns a structured JSON analysis result.

Supported file types for text extraction:
  • .txt / .md           — read as UTF-8
  • .docx                — python-docx
  • .pdf                 — pypdf
  • .epub / .indd / *    — decoded as UTF-8 best-effort (demo mode)
"""

from __future__ import annotations

import io
import logging
from dataclasses import asdict
from typing import Optional

from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel

from app.services.gemini_service import AnalysisResult, get_gemini_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["ai"])


# ---------------------------------------------------------------------------
# Pydantic response model (serialised to JSON for the frontend)
# ---------------------------------------------------------------------------

class DiffHunkOut(BaseModel):
    chapter: str
    original: str
    revised: str
    type: str
    significance: str
    reason: str


class CorrectionMatchOut(BaseModel):
    correction_text: str
    matched_hunk: str
    confidence: float
    status: str


class RecommendationOut(BaseModel):
    priority: str
    category: str
    text: str


class AIAnalysisResponse(BaseModel):
    trust_score: float
    structural_integrity: float
    semantic_consistency: float
    citation_accuracy: float
    summary: str
    diff_hunks: list[DiffHunkOut]
    corrections_matched: list[CorrectionMatchOut]
    recommendations: list[RecommendationOut]
    powered_by: str


# ---------------------------------------------------------------------------
# Text extraction helpers
# ---------------------------------------------------------------------------

def _extract_text_from_docx(content: bytes) -> str:
    try:
        from docx import Document
        doc = Document(io.BytesIO(content))
        return "\n".join(para.text for para in doc.paragraphs if para.text.strip())
    except Exception as exc:
        logger.warning("DOCX extraction failed: %s", exc)
        return content.decode("utf-8", errors="replace")


def _extract_text_from_pdf(content: bytes) -> str:
    try:
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(content))
        pages = []
        for page in reader.pages:
            txt = page.extract_text()
            if txt:
                pages.append(txt)
        return "\n".join(pages)
    except Exception as exc:
        logger.warning("PDF extraction failed: %s", exc)
        return content.decode("utf-8", errors="replace")


def _extract_text(filename: str, content: bytes) -> str:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext == "docx":
        return _extract_text_from_docx(content)
    if ext == "pdf":
        return _extract_text_from_pdf(content)
    # txt, md, epub, indd — best-effort UTF-8
    return content.decode("utf-8", errors="replace")


# ---------------------------------------------------------------------------
# Endpoint
# ---------------------------------------------------------------------------

@router.post("/ai/analyze", response_model=AIAnalysisResponse)
async def analyze_manuscripts(
    file_v1: UploadFile = File(..., description="Original manuscript (DOCX / PDF / TXT)"),
    file_v2: UploadFile = File(..., description="Revised manuscript (DOCX / PDF / TXT)"),
    corrections_file: Optional[UploadFile] = File(
        None, description="Errata / correction notes (optional)"
    ),
):
    """
    Compare two manuscript versions using Gemini AI.

    Returns trust metrics, semantic diff hunks, correction matches,
    and editorial recommendations.
    """
    # --- Read files ---
    try:
        content_v1 = await file_v1.read()
        content_v2 = await file_v2.read()
        corrections_content = b""
        if corrections_file:
            corrections_content = await corrections_file.read()
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Failed to read uploaded files: {exc}")

    if not content_v1 or not content_v2:
        raise HTTPException(status_code=400, detail="Both file_v1 and file_v2 must be non-empty.")

    # --- Extract text ---
    original_text    = _extract_text(file_v1.filename or "v1.txt",    content_v1)
    revised_text     = _extract_text(file_v2.filename or "v2.txt",    content_v2)
    corrections_text = _extract_text(
        corrections_file.filename if corrections_file else "corrections.txt",
        corrections_content,
    ) if corrections_content else ""

    if len(original_text.strip()) < 10 or len(revised_text.strip()) < 10:
        raise HTTPException(
            status_code=422,
            detail="Extracted text is too short. Please upload valid manuscript files.",
        )

    # --- Run AI analysis ---
    service = get_gemini_service()
    try:
        result: AnalysisResult = service.analyze_manuscripts(
            original=original_text,
            revised=revised_text,
            corrections=corrections_text,
        )
    except Exception as exc:
        logger.error("Analysis failed: %s", exc)
        raise HTTPException(status_code=500, detail=f"Analysis failed: {exc}")

    # --- Serialise to response model ---
    return AIAnalysisResponse(
        trust_score=result.trust_score,
        structural_integrity=result.structural_integrity,
        semantic_consistency=result.semantic_consistency,
        citation_accuracy=result.citation_accuracy,
        summary=result.summary,
        powered_by=result.powered_by,
        diff_hunks=[
            DiffHunkOut(
                chapter=h.chapter,
                original=h.original,
                revised=h.revised,
                type=h.type,
                significance=h.significance,
                reason=h.reason,
            )
            for h in result.diff_hunks
        ],
        corrections_matched=[
            CorrectionMatchOut(
                correction_text=c.correction_text,
                matched_hunk=c.matched_hunk,
                confidence=c.confidence,
                status=c.status,
            )
            for c in result.corrections_matched
        ],
        recommendations=[
            RecommendationOut(
                priority=r.priority,
                category=r.category,
                text=r.text,
            )
            for r in result.recommendations
        ],
    )


# ---------------------------------------------------------------------------
# AI Assistant Chat Endpoint
# ---------------------------------------------------------------------------

class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str
    history: Optional[list[ChatMessage]] = None
    context: Optional[str] = None


class ChatResponse(BaseModel):
    reply: str
    powered_by: str


@router.post("/ai/chat", response_model=ChatResponse)
async def chat_with_ai(body: ChatRequest):
    """
    Interactive editorial AI chat endpoint using Gemini 1.5 Flash.
    """
    if not body.message.strip():
        raise HTTPException(status_code=400, detail="Message content cannot be empty.")

    service = get_gemini_service()
    history_dicts = [m.model_dump() for m in body.history] if body.history else []
    reply = service.chat(
        user_message=body.message,
        history=history_dicts,
        context=body.context,
    )
    return ChatResponse(
        reply=reply,
        powered_by="gemini" if service.is_ai_powered else "smart-engine",
    )

