# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Offline tests for the version-two profile and document layer."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from applypilot.profile_v2 import (
    DocumentKind,
    DocumentVariant,
    JobDocumentContext,
    ProfileV2,
    ResumeFormat,
    migrate_legacy_profile,
    propose_resume_import,
    select_documents,
)


def test_profile_is_typed_strict_and_sensitive_defaults_need_review() -> None:
    profile = ProfileV2()

    assert profile.work_authorization.authorized is None
    assert profile.sponsorship.requires_now is None
    assert profile.eeo.gender.preference == "needs_review"
    with pytest.raises(ValidationError):
        ProfileV2(unexpected="not allowed")


def test_resume_import_requires_explicit_field_acceptance() -> None:
    proposal = propose_resume_import(
        """Synthetic Candidate
synthetic@example.test | +1 (555) 010-2000
https://www.linkedin.com/in/synthetic
SKILLS
Python, SQL | Accessibility
EXPERIENCE
Example work
""",
        ResumeFormat.DOCX_TEXT,
    )

    assert proposal.proposed_fields == ["contact.email", "contact.phone", "links", "skills"]
    assert proposal.draft.work_authorization.authorized is None
    assert proposal.draft.sponsorship.requires_now is None
    accepted = proposal.accept({"contact.email", "skills"})
    assert accepted.contact.email == "synthetic@example.test"
    assert accepted.contact.phone is None
    assert [skill.name for skill in accepted.skills] == ["Python", "SQL", "Accessibility"]
    assert accepted.review_required == ["contact.phone", "links"]


def test_resume_import_rejects_empty_text_and_unproposed_acceptance() -> None:
    with pytest.raises(ValueError, match="empty"):
        propose_resume_import("  ", ResumeFormat.PDF_TEXT)
    proposal = propose_resume_import("synthetic@example.test", ResumeFormat.PDF_TEXT)
    with pytest.raises(ValueError, match="not proposed"):
        proposal.accept({"contact.full_name"})


def test_migrates_repository_example_without_inference() -> None:
    legacy = json.loads(Path("profile.example.json").read_text())
    profile = migrate_legacy_profile(legacy)

    assert profile.schema_version == "2.0"
    assert profile.contact.full_name == "YOUR_LEGAL_NAME"
    assert profile.work_authorization.authorized is None
    assert "work_authorization.authorized" in profile.review_required
    assert {skill.name for skill in profile.skills} >= {"Python", "React", "PostgreSQL"}
    assert profile.eeo.gender.preference == "decline_to_answer"
    assert profile.eeo.veteran_status.preference == "applicant_provided"
    assert profile.eeo.veteran_status.answer == "I am not a protected veteran"


def test_document_selection_calls_ranker_with_metadata_only() -> None:
    calls: list[tuple[str, list[str]]] = []

    def rank(job: JobDocumentContext, skills: list[str]) -> list[str]:
        calls.append((job.job_id, skills))
        return ["SQL", "Python", "Writing"]

    variants = [
        DocumentVariant(
            document_id="resume-python",
            kind=DocumentKind.RESUME,
            path="fixtures/resume-python.pdf",
            skills=["Python"],
            applicant_reviewed=True,
        ),
        DocumentVariant(
            document_id="resume-data",
            kind=DocumentKind.RESUME,
            path="fixtures/resume-data.pdf",
            skills=["SQL", "Python"],
            applicant_reviewed=True,
        ),
        DocumentVariant(
            document_id="letter-data",
            kind=DocumentKind.COVER_LETTER,
            path="fixtures/letter-data.pdf",
            skills=["Writing", "SQL"],
            applicant_reviewed=True,
        ),
    ]
    job = JobDocumentContext(job_id="synthetic-job", title="Data Engineer", required_skills=["SQL"])

    selection = select_documents(job, variants, rank)

    assert calls == [("synthetic-job", ["Python", "SQL", "Writing"])]
    assert selection.resume_id == "resume-data"
    assert selection.cover_letter_id == "letter-data"
    assert selection.needs_review == []


def test_document_selection_excludes_unreviewed_and_validates_model_ranking() -> None:
    job = JobDocumentContext(job_id="synthetic", title="Engineer", required_skills=["Python"])
    variants = [
        DocumentVariant(
            document_id="draft",
            kind=DocumentKind.RESUME,
            path="draft.pdf",
            skills=["Python"],
            applicant_reviewed=False,
        )
    ]

    selection = select_documents(job, variants)
    assert selection.resume_id is None
    assert selection.needs_review == ["resume", "cover_letter"]
    with pytest.raises(ValueError, match="exactly once"):
        select_documents(job, variants, lambda _job, _skills: [])
