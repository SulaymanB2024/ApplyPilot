# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Review-only cover-letter templates rendered from profile and job facts."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from string import Formatter

from applypilot.profile_v2 import ProfileV2
from applypilot.scoring.pdf import convert_to_pdf

PLACEHOLDERS = frozenset({"name", "email", "phone", "company", "role", "date", "ai_body", "skill_highlight"})
AI_BODY_PLACEHOLDER = "[Draft the job-specific body before approval]"


@dataclass(frozen=True)
class CoverLetterTemplate:
    name: str
    template: str

    def __post_init__(self) -> None:
        fields = {field for _, field, _, _ in Formatter().parse(self.template) if field}
        if not fields:
            raise ValueError("cover-letter template must contain at least one placeholder")
        unknown = fields - PLACEHOLDERS
        if unknown:
            raise ValueError(f"unknown cover-letter placeholders: {', '.join(sorted(unknown))}")


@dataclass(frozen=True)
class DraftCoverLetter:
    template_name: str
    text: str
    job_id: str | None = None
    approved: bool = False
    state: str = "draft"

    def bind_after_approval(self, job_id: str) -> "DraftCoverLetter":
        if not self.approved:
            raise ValueError("a draft cover letter must be approved before it is bound to a job")
        return DraftCoverLetter(self.template_name, self.text, job_id, True)

    def approve(self) -> "DraftCoverLetter":
        return DraftCoverLetter(self.template_name, self.text, self.job_id, True)


def render_template(
    template: CoverLetterTemplate,
    *,
    profile: ProfileV2,
    company: str,
    role: str,
    rendered_on: date,
    ai_body: str | None = None,
    skill_highlight: str | None = None,
) -> DraftCoverLetter:
    """Resolve a named template without inventing missing profile facts."""
    contact = profile.contact
    highlight = skill_highlight or ", ".join(skill.name for skill in profile.skills[:3])
    values = {
        "name": contact.full_name or contact.preferred_name or "[Name]",
        "email": contact.email or "[Email]",
        "phone": contact.phone or "[Phone]",
        "company": company,
        "role": role,
        "date": rendered_on.isoformat(),
        "ai_body": ai_body.strip() if ai_body and ai_body.strip() else AI_BODY_PLACEHOLDER,
        "skill_highlight": highlight or "[Skill highlight]",
    }
    text = template.template.format_map(values)
    from applypilot.answers.standing import violates_copy_rules

    if violates_copy_rules(text, profile.standing):
        raise ValueError("cover letter mentions a term excluded by the applicant's copy rules")
    return DraftCoverLetter(template.name, text)


def render_draft_pdf(draft: DraftCoverLetter, output_path: Path) -> Path:
    """Render through the existing PDF path and normalize volatile PDF dates."""
    output_path = Path(output_path)
    text_path = output_path.with_suffix(".txt")
    text_path.write_text(draft.text, encoding="utf-8")
    try:
        result = convert_to_pdf(text_path, output_path=output_path)
        data = result.read_bytes()
        data = re.sub(rb"/(CreationDate|ModDate) \(D:\d{14}\+00'00'\)", rb"/\1 (D:20000101000000+00'00')", data)
        result.write_bytes(data)
        return result
    finally:
        text_path.unlink(missing_ok=True)
