"""
ManuscriptTrust AI — Gemini Analysis Service
============================================
Wraps Google Gemini 1.5 Flash to semantically compare manuscript versions
and produce trust metrics, diff hunks, corrections, and recommendations.

Falls back to heuristic RapidFuzz scoring if GEMINI_API_KEY is not set.
"""

from __future__ import annotations

import json
import logging
import os
import re
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Data classes (returned to callers and serialised to JSON for the frontend)
# ---------------------------------------------------------------------------

@dataclass
class DiffHunk:
    chapter: str
    original: str
    revised: str
    type: str          # "addition" | "deletion" | "modification" | "unchanged"
    significance: str  # "high" | "medium" | "low"
    reason: str        # brief AI-generated explanation


@dataclass
class CorrectionMatch:
    correction_text: str
    matched_hunk: str
    confidence: float  # 0.0 – 1.0
    status: str        # "applied" | "partial" | "missing"


@dataclass
class Recommendation:
    priority: str   # "High" | "Medium" | "Low"
    category: str   # "Structural" | "Semantic" | "Citation" | "Style"
    text: str


@dataclass
class AnalysisResult:
    trust_score: float             # 0 – 100
    structural_integrity: float    # 0 – 100
    semantic_consistency: float    # 0 – 100
    citation_accuracy: float       # 0 – 100
    summary: str
    diff_hunks: list[DiffHunk]
    corrections_matched: list[CorrectionMatch]
    recommendations: list[Recommendation]
    powered_by: str = "gemini"


# ---------------------------------------------------------------------------
# Gemini Service
# ---------------------------------------------------------------------------

_ANALYSIS_PROMPT = """You are ManuscriptTrust AI, an expert editorial analysis system.
You will receive two versions of a manuscript (ORIGINAL and REVISED) and optionally a CORRECTIONS LIST.

Your job is to produce a structured JSON analysis. Output ONLY valid JSON — no markdown fences, no prose.

The JSON schema is:
{
  "trust_score": <float 0-100>,
  "structural_integrity": <float 0-100>,
  "semantic_consistency": <float 0-100>,
  "citation_accuracy": <float 0-100>,
  "summary": "<2-3 sentence editorial summary of changes>",
  "diff_hunks": [
    {
      "chapter": "<chapter or section label>",
      "original": "<original text snippet, max 200 chars>",
      "revised": "<revised text snippet, max 200 chars>",
      "type": "<addition|deletion|modification|unchanged>",
      "significance": "<high|medium|low>",
      "reason": "<one-sentence explanation>"
    }
  ],
  "corrections_matched": [
    {
      "correction_text": "<errata item>",
      "matched_hunk": "<which hunk this maps to, or 'none'>",
      "confidence": <0.0-1.0>,
      "status": "<applied|partial|missing>"
    }
  ],
  "recommendations": [
    {
      "priority": "<High|Medium|Low>",
      "category": "<Structural|Semantic|Citation|Style>",
      "text": "<actionable recommendation>"
    }
  ]
}

Rules:
- trust_score = weighted average: structural_integrity*0.35 + semantic_consistency*0.45 + citation_accuracy*0.20
- Produce 3-8 diff_hunks covering the most notable changes
- Produce 2-5 recommendations
- If CORRECTIONS LIST is empty, skip corrections_matched (empty array)
- Scores start at 100 and are penalised by severity and frequency of changes

ORIGINAL MANUSCRIPT:
{original}

REVISED MANUSCRIPT:
{revised}

CORRECTIONS LIST:
{corrections}

Respond with only the JSON object.
"""


def _heuristic_fallback(original: str, revised: str) -> AnalysisResult:
    """Pure-Python heuristic analysis when no API key is available."""
    try:
        from rapidfuzz import fuzz
        similarity = fuzz.ratio(original[:5000], revised[:5000]) / 100.0
    except ImportError:
        similarity = 0.80  # safe default

    # Simple sentence-level diff
    orig_lines = [l.strip() for l in original.split("\n") if l.strip()]
    rev_lines  = [l.strip() for l in revised.split("\n")  if l.strip()]

    hunks: list[DiffHunk] = []
    for i, (o, r) in enumerate(zip(orig_lines[:6], rev_lines[:6])):
        if o != r:
            try:
                from rapidfuzz import fuzz as f2
                line_sim = f2.ratio(o, r) / 100.0
            except ImportError:
                line_sim = 0.7
            hunks.append(DiffHunk(
                chapter=f"Section {i + 1}",
                original=o[:200],
                revised=r[:200],
                type="modification",
                significance="medium" if line_sim > 0.6 else "high",
                reason="Text was revised in this section.",
            ))

    if not hunks:
        hunks.append(DiffHunk(
            chapter="Document",
            original=original[:150],
            revised=revised[:150],
            type="modification" if original != revised else "unchanged",
            significance="low",
            reason="Minor edits detected across the document.",
        ))

    trust = round(similarity * 95 + 2, 1)
    structural = round(min(trust + 1.5, 100), 1)
    semantic   = round(trust - 1.0, 1)
    citation   = round(min(trust + 0.5, 100), 1)

    return AnalysisResult(
        trust_score=trust,
        structural_integrity=structural,
        semantic_consistency=semantic,
        citation_accuracy=citation,
        summary=(
            f"Heuristic analysis detected a {round(similarity * 100, 1)}% text similarity "
            "between the two manuscript versions. No Gemini API key was configured, "
            "so results are based on token-level comparison."
        ),
        diff_hunks=hunks,
        corrections_matched=[],
        recommendations=[
            Recommendation(priority="High", category="Semantic",
                           text="Configure GEMINI_API_KEY for AI-powered semantic analysis."),
            Recommendation(priority="Medium", category="Structural",
                           text="Review changed sections for consistency with editorial style guide."),
        ],
        powered_by="heuristic",
    )


def _parse_gemini_response(raw: str) -> AnalysisResult:
    """Parse the JSON string returned by Gemini into an AnalysisResult."""
    # Strip any accidental markdown fences
    raw = re.sub(r"^```[a-z]*\n?", "", raw.strip())
    raw = re.sub(r"\n?```$", "", raw.strip())

    data = json.loads(raw)

    hunks = [
        DiffHunk(
            chapter=h.get("chapter", "Unknown"),
            original=h.get("original", ""),
            revised=h.get("revised", ""),
            type=h.get("type", "modification"),
            significance=h.get("significance", "medium"),
            reason=h.get("reason", ""),
        )
        for h in data.get("diff_hunks", [])
    ]

    corrections = [
        CorrectionMatch(
            correction_text=c.get("correction_text", ""),
            matched_hunk=c.get("matched_hunk", "none"),
            confidence=float(c.get("confidence", 0.8)),
            status=c.get("status", "applied"),
        )
        for c in data.get("corrections_matched", [])
    ]

    recs = [
        Recommendation(
            priority=r.get("priority", "Medium"),
            category=r.get("category", "Structural"),
            text=r.get("text", ""),
        )
        for r in data.get("recommendations", [])
    ]

    return AnalysisResult(
        trust_score=float(data.get("trust_score", 85.0)),
        structural_integrity=float(data.get("structural_integrity", 85.0)),
        semantic_consistency=float(data.get("semantic_consistency", 85.0)),
        citation_accuracy=float(data.get("citation_accuracy", 85.0)),
        summary=data.get("summary", "Analysis complete."),
        diff_hunks=hunks,
        corrections_matched=corrections,
        recommendations=recs,
        powered_by="gemini",
    )


class GeminiService:
    """Calls Gemini 1.5 Flash to analyse manuscript changes."""

    def __init__(self):
        self._api_key = os.getenv("GEMINI_API_KEY", "").strip()
        self._model = None
        if self._api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self._api_key)
                self._model = genai.GenerativeModel("gemini-1.5-flash")
                logger.info("GeminiService: Gemini 1.5 Flash configured successfully.")
            except Exception as exc:
                logger.warning("GeminiService: Failed to initialise Gemini — %s", exc)
                self._model = None
        else:
            logger.info("GeminiService: No GEMINI_API_KEY — heuristic fallback active.")

    @property
    def is_ai_powered(self) -> bool:
        return self._model is not None

    def analyze_manuscripts(
        self,
        original: str,
        revised: str,
        corrections: str = "",
    ) -> AnalysisResult:
        """
        Compare two manuscript texts and return a structured AnalysisResult.

        Parameters
        ----------
        original    : Full text of the original (earlier) version
        revised     : Full text of the revised (later) version
        corrections : Errata / correction notes (optional)
        """
        if not self._model:
            return _heuristic_fallback(original, revised)

        # Trim to avoid exceeding token limits (Gemini Flash: ~1M tokens, be conservative)
        max_chars = 30_000
        original    = original[:max_chars]
        revised     = revised[:max_chars]
        corrections = corrections[:5_000]

        prompt = _ANALYSIS_PROMPT.format(
            original=original,
            revised=revised,
            corrections=corrections or "(none provided)",
        )

        try:
            response = self._model.generate_content(prompt)
            raw = response.text
            return _parse_gemini_response(raw)
        except Exception as exc:
            logger.error("GeminiService: Gemini call failed — %s. Falling back.", exc)
            return _heuristic_fallback(original, revised)

    def chat(self, user_message: str, history: list[dict] | None = None, context: str | None = None) -> str:
        """
        Interactive editorial chat powered by Gemini 1.5 Flash.
        """
        if not self._model:
            return (
                "I am currently running in offline demo mode. "
                "To unlock real-time Gemini AI assistance for manuscript comparison, errata resolution, and editorial feedback, "
                "please configure GEMINI_API_KEY in your backend/.env file."
            )

        system_instruction = (
            "You are ManuscriptTrust AI Assistant, a world-class publishing editor, peer reviewer, and manuscript analyst. "
            "You assist editors and researchers with manuscript version control, trust report analysis, errata tracking, "
            "citation auditing, and stylistic improvements. Keep responses concise, insightful, professional, and formatted in markdown."
        )

        prompt_parts = [system_instruction]
        if context:
            prompt_parts.append(f"Current Context / Report Data:\n{context}")

        if history:
            for msg in history[-6:]:
                role = "User" if msg.get("role") == "user" else "Assistant"
                prompt_parts.append(f"{role}: {msg.get('content', '')}")

        prompt_parts.append(f"User: {user_message}\nAssistant:")
        full_prompt = "\n\n".join(prompt_parts)

        try:
            response = self._model.generate_content(full_prompt)
            return response.text.strip()
        except Exception as exc:
            logger.error("Gemini Service Chat failed: %s", exc)
            return f"Unable to process query: {exc}"


# Singleton — import and call GeminiService() once per request context.
_gemini_service: GeminiService | None = None


def get_gemini_service() -> GeminiService:
    """FastAPI dependency: returns a cached GeminiService instance."""
    global _gemini_service
    if _gemini_service is None:
        _gemini_service = GeminiService()
    return _gemini_service
