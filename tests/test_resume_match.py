# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Offline tests for auditable résumé keyword matching."""

from applypilot.profile_v2 import DocumentKind, DocumentVariant, JobDocumentContext, select_documents
from applypilot.profile_v2.match import extract_job_keywords, keyword_match_score, make_resume_scorer, score_resume_variants


def _resume(document_id: str, text: str, skills: list[str]) -> DocumentVariant:
    return DocumentVariant(
        document_id=document_id,
        kind=DocumentKind.RESUME,
        path=f"/{document_id}.pdf",
        skills=skills,
        parsed_text=text,
        applicant_reviewed=True,
    )


def test_keywords_and_scores_are_deterministic_keyword_matches() -> None:
    description = "Python and SQL are required for machine learning and data analysis. Python matters."
    keywords = extract_job_keywords(description)
    assert keywords == tuple(sorted(set(keywords)))
    assert "machine learning" in keywords
    assert keyword_match_score(("python", "sql", "machine learning"), "Python, SQL; machine learning") == 100.0

    scores = score_resume_variants([_resume("python", "Python SQL", ["Python"])], description)
    assert scores[0].label == "keyword match"
    assert 0 < scores[0].score < 100


def test_suggests_only_a_higher_variant_at_or_above_seventy() -> None:
    job = JobDocumentContext(job_id="job-1", title="Engineer", required_skills=["Python"])
    selected = _resume("selected", "Python", ["Python"])
    below = _resume("below", "Python SQL", [])
    description = "Python SQL Go Java"
    unchanged = select_documents(job, [selected, below], variant_scorer=make_resume_scorer(description))
    assert unchanged.resume_id == "selected"

    better = _resume("better", "Python SQL Go", [])
    changed = select_documents(job, [selected, better], variant_scorer=make_resume_scorer(description))
    assert changed.resume_id == "better"


def test_declared_skills_are_used_when_parsed_text_is_unavailable() -> None:
    variant = DocumentVariant(
        document_id="skills-only", kind=DocumentKind.RESUME, path="/resume.pdf",
        skills=["Python", "SQL"], applicant_reviewed=True,
    )
    score = score_resume_variants([variant], "Python SQL")[0]
    assert score.score == 100.0
