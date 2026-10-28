# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Deterministic résumé keyword matching, explicitly not a hiring prediction."""

from __future__ import annotations

import json
import re
from collections.abc import Iterable
from dataclasses import dataclass

from applypilot.llm import LLMClient

from .documents import DocumentVariant, JobDocumentContext, VariantScorer

KEYWORD_MATCH_LABEL = "keyword match"
DEFAULT_PHRASES = (
    "artificial intelligence", "continuous integration", "data analysis",
    "machine learning", "project management", "software engineering",
    "user experience", "web development",
)
_STOPWORDS = frozenset({
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "in",
    "is", "it", "of", "on", "or", "our", "that", "the", "their", "this", "to",
    "we", "will", "with", "you", "your",
})


def _tokens(text: str) -> set[str]:
    return {
        token for token in re.findall(r"[a-z0-9]+(?:[.+#-][a-z0-9]+)*", text.casefold())
        if len(token) > 1 and token not in _STOPWORDS
    }


def extract_job_keywords(
    description: str,
    *,
    phrases: Iterable[str] = DEFAULT_PHRASES,
    llm_client: LLMClient | None = None,
) -> tuple[str, ...]:
    """Extract stable keywords, optionally augmenting them with a configured client.

    The optional client must be passed explicitly. This keeps the default path
    offline and prevents keyword extraction from silently sending job text away.
    """
    normalized = " ".join(description.casefold().split())
    keywords = _tokens(normalized)
    keywords.update(phrase.casefold() for phrase in phrases if phrase.casefold() in normalized)
    if llm_client is not None:
        response = llm_client.chat([
            {"role": "system", "content": "Extract job-skill keywords. Return a JSON array of strings only."},
            {"role": "user", "content": description},
        ], max_tokens=256, temperature=0.0)
        try:
            values = json.loads(response)
        except json.JSONDecodeError as exc:
            raise ValueError("keyword extractor did not return JSON") from exc
        if not isinstance(values, list) or not all(isinstance(value, str) for value in values):
            raise ValueError("keyword extractor must return a JSON string array")
        keywords.update(" ".join(value.casefold().split()) for value in values if value.strip())
    return tuple(sorted(keywords))


def keyword_match_score(keywords: Iterable[str], resume_text: str) -> float:
    """Return the percentage of distinct job keywords found in résumé text."""
    expected = {keyword.casefold().strip() for keyword in keywords if keyword.strip()}
    if not expected:
        return 0.0
    normalized = " ".join(resume_text.casefold().split())
    resume_tokens = _tokens(normalized)
    present = sum(
        1 for keyword in expected
        if (" " in keyword and keyword in normalized) or (" " not in keyword and keyword in resume_tokens)
    )
    return round(100.0 * present / len(expected), 2)


@dataclass(frozen=True)
class ResumeMatch:
    """Auditable keyword overlap for one résumé variant."""

    document_id: str
    score: float
    label: str = KEYWORD_MATCH_LABEL


def score_resume_variants(
    variants: Iterable[DocumentVariant], job_description: str, *, llm_client: LLMClient | None = None,
) -> tuple[ResumeMatch, ...]:
    """Score résumé variants from parsed text, falling back to declared skills."""
    keywords = extract_job_keywords(job_description, llm_client=llm_client)
    return tuple(
        ResumeMatch(
            variant.document_id,
            keyword_match_score(keywords, variant.parsed_text or " ".join(variant.skills)),
        )
        for variant in variants
    )


def make_resume_scorer(job_description: str, *, llm_client: LLMClient | None = None) -> VariantScorer:
    """Build the scorer hook accepted by :func:`select_documents`."""
    def score(_job: JobDocumentContext, variants: list[DocumentVariant]) -> dict[str, float]:
        return {match.document_id: match.score for match in score_resume_variants(
            variants, job_description, llm_client=llm_client,
        )}

    return score
