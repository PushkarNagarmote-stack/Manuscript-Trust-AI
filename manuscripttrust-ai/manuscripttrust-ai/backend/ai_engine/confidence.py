"""Confidence scoring helpers for the ManuscriptTrust AI engine."""

from rapidfuzz import fuzz
from rapidfuzz import process


def fuzzy_similarity(a: str, b: str) -> float:
    """Return a 0..1 similarity between two strings using RapidFuzz.

    Uses a blend of token-sort ratio (robust to word reordering) and the
    standard ratio. Handles empty strings gracefully.
    """
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    a = a.strip().lower()
    b = b.strip().lower()
    if a == b:
        return 1.0
    ratio = fuzz.ratio(a, b) / 100.0
    token_sort = fuzz.token_sort_ratio(a, b) / 100.0
    return round((ratio + token_sort) / 2.0, 4)


def semantic_similarity(a: str, b: str) -> float:
    """Heuristic semantic similarity based on shared n-grams and token overlap.

    This is a lightweight, dependency-free stand-in for an embedding model.
    It rewards shared meaningful tokens and penalizes length disparity.
    """
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    a = _normalize_tokens(a)
    b = _normalize_tokens(b)
    if not a or not b:
        return 0.0

    set_a = set(a)
    set_b = set(b)
    if not set_a or not set_b:
        return 0.0

    jaccard = len(set_a & set_b) / len(set_a | set_b)
    # bigram overlap
    big_a = _bigrams(a)
    big_b = _bigrams(b)
    bigram_jaccard = 0.0
    if big_a and big_b:
        bigram_jaccard = len(big_a & big_b) / len(big_a | big_b)

    return round((jaccard * 0.6 + bigram_jaccard * 0.4), 4)


def _normalize_tokens(text: str):
    import re
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    return [t for t in tokens if len(t) > 1]


def _bigrams(tokens):
    return set(zip(tokens, tokens[1:]))


def combined_similarity(a: str, b: str, weight_fuzzy: float = 0.5, weight_semantic: float = 0.5) -> float:
    """Blend fuzzy and semantic similarity into a single 0..1 score."""
    if a == b and a != "":
        return 1.0
    fuzzy = fuzzy_similarity(a, b)
    semantic = semantic_similarity(a, b)
    return round(weight_fuzzy * fuzzy + weight_semantic * semantic, 4)


def confidence_from_similarity(similarity: float) -> float:
    """Map a similarity score to a confidence indicator (0..1)."""
    return round(max(0.0, min(1.0, similarity)), 4)


def best_match_score(query: str, candidates, threshold: float = 0.0):
    """Return the best (score, index) among candidates using combined similarity.

    Args:
        query: the string to match.
        candidates: iterable of strings.
        threshold: minimum score to consider a match valid.

    Returns:
        (best_score, best_index) or (0.0, -1) if nothing meets threshold.
    """
    best_score = 0.0
    best_index = -1
    for i, cand in enumerate(candidates):
        score = combined_similarity(query, cand)
        if score > best_score:
            best_score = score
            best_index = i
    if best_score < threshold:
        return 0.0, -1
    return best_score, best_index
