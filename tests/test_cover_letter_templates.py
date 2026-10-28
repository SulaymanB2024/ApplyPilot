# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Offline tests for review-only cover-letter templates."""

import json
from datetime import date
from pathlib import Path

import pytest

from applypilot.profile_v2 import ProfileV2
from applypilot.scoring.cover_letter_templates import (
    AI_BODY_PLACEHOLDER,
    CoverLetterTemplate,
    render_draft_pdf,
    render_template,
)


def _profile() -> ProfileV2:
    fixture = Path("benchmarks/public_postings/synthetic-applicant-v2.json")
    return ProfileV2.model_validate(json.loads(fixture.read_text(encoding="utf-8")))


def test_template_resolves_profile_and_job_placeholders_but_keeps_ai_body_visible() -> None:
    template = CoverLetterTemplate(
        "standard",
        "{date}\n{name} | {email} | {phone}\n{company}: {role}\n{ai_body}\nSkills: {skill_highlight}",
    )
    draft = render_template(
        template, profile=_profile(), company="Example Corp", role="Engineer",
        rendered_on=date(2026, 10, 28),
    )
    assert "Morgan Example | morgan@example.test | +14155550139" in draft.text
    assert "Example Corp: Engineer" in draft.text
    assert AI_BODY_PLACEHOLDER in draft.text
    assert "Skills: Python, SQL" in draft.text
    assert draft.state == "draft"
    assert draft.job_id is None
    with pytest.raises(ValueError, match="approved"):
        draft.bind_after_approval("job-1")
    assert draft.approve().bind_after_approval("job-1").job_id == "job-1"


def test_template_requires_a_known_placeholder() -> None:
    with pytest.raises(ValueError, match="at least one placeholder"):
        CoverLetterTemplate("invalid", "Dear Hiring Manager")
    with pytest.raises(ValueError, match="unknown"):
        CoverLetterTemplate("invalid", "{candidate}")


def test_pdf_bytes_are_deterministic_for_synthetic_applicant(tmp_path: Path) -> None:
    draft = render_template(
        CoverLetterTemplate("short", "{name}\n{email}\n{company} {role}\n{ai_body}"),
        profile=_profile(), company="Example Corp", role="Engineer",
        rendered_on=date(2026, 10, 28), ai_body="I build reliable Python services.",
    )
    first = render_draft_pdf(draft, tmp_path / "first.pdf").read_bytes()
    second = render_draft_pdf(draft, tmp_path / "second.pdf").read_bytes()
    assert first.startswith(b"%PDF")
    assert first == second
