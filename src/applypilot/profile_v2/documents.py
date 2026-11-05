# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Per-job selection of existing applicant-reviewed document variants."""

from __future__ import annotations

from collections.abc import Callable
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class DocumentKind(StrEnum):
    """Supported application document roles."""

    RESUME = "resume"
    COVER_LETTER = "cover_letter"


class DocumentVariant(BaseModel):
    """Metadata for an existing local document; content is never sent to a ranker."""

    model_config = ConfigDict(extra="forbid")
    document_id: str
    kind: DocumentKind
    path: str
    skills: list[str] = Field(default_factory=list)
    labels: list[str] = Field(default_factory=list)
    parsed_text: str | None = None
    applicant_reviewed: bool = False


class JobDocumentContext(BaseModel):
    """Bounded job facts used to select variants."""

    model_config = ConfigDict(extra="forbid")
    job_id: str
    title: str
    required_skills: list[str] = Field(default_factory=list)


class DocumentSelection(BaseModel):
    """Selected document IDs and auditable ranking details."""

    model_config = ConfigDict(extra="forbid")
    resume_id: str | None = None
    cover_letter_id: str | None = None
    ranked_skills: list[str] = Field(default_factory=list)
    needs_review: list[str] = Field(default_factory=list)


SkillRanker = Callable[[JobDocumentContext, list[str]], list[str]]
VariantScorer = Callable[[JobDocumentContext, list[DocumentVariant]], dict[str, float]]


def select_documents(
    job: JobDocumentContext,
    variants: list[DocumentVariant],
    decision_model: SkillRanker | None = None,
    variant_scorer: VariantScorer | None = None,
) -> DocumentSelection:
    """Choose reviewed variants, with optional skill-order and résumé-score hooks."""

    candidates = sorted({skill for variant in variants for skill in variant.skills})
    if decision_model is not None and candidates:
        ranked = decision_model(job, candidates)
        if set(ranked) != set(candidates) or len(ranked) != len(candidates):
            raise ValueError("decision model must return each candidate skill exactly once")
    else:
        required = {skill.casefold() for skill in job.required_skills}
        ranked = sorted(candidates, key=lambda skill: (skill.casefold() not in required, skill.casefold()))
    weights = {skill: len(ranked) - index for index, skill in enumerate(ranked)}

    def pick(kind: DocumentKind) -> DocumentVariant | None:
        eligible = [variant for variant in variants if variant.kind == kind and variant.applicant_reviewed]
        return max(
            eligible,
            key=lambda variant: (sum(weights.get(skill, 0) for skill in variant.skills), variant.document_id),
            default=None,
        )

    resume = pick(DocumentKind.RESUME)
    if resume is not None and variant_scorer is not None:
        eligible_resumes = [
            variant for variant in variants
            if variant.kind == DocumentKind.RESUME and variant.applicant_reviewed
        ]
        scores = variant_scorer(job, eligible_resumes)
        unknown = set(scores) - {variant.document_id for variant in eligible_resumes}
        if unknown:
            raise ValueError("variant scorer returned an unknown document ID")
        suggestions = [
            variant for variant in eligible_resumes
            if scores.get(variant.document_id, 0.0) >= 70.0
            and scores.get(variant.document_id, 0.0) > scores.get(resume.document_id, 0.0)
        ]
        if suggestions:
            resume = max(suggestions, key=lambda variant: (scores[variant.document_id], variant.document_id))
    cover = pick(DocumentKind.COVER_LETTER)
    needs_review = []
    if resume is None:
        needs_review.append("resume")
    if cover is None:
        needs_review.append("cover_letter")
    return DocumentSelection(
        resume_id=resume.document_id if resume else None,
        cover_letter_id=cover.document_id if cover else None,
        ranked_skills=ranked,
        needs_review=needs_review,
    )
