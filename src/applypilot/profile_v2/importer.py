# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Conservative resume-text import with a mandatory review boundary."""

from __future__ import annotations

import re
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field

from .models import Contact, Link, ProfileV2, Skill


class ResumeFormat(StrEnum):
    """Supported sources after PDF or DOCX text extraction."""

    PDF_TEXT = "pdf_text"
    DOCX_TEXT = "docx_text"


class ImportProposal(BaseModel):
    """Untrusted parsing output that cannot be used until explicitly accepted."""

    model_config = ConfigDict(extra="forbid")
    source_format: ResumeFormat
    draft: ProfileV2
    proposed_fields: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)

    def accept(self, accepted_fields: set[str]) -> ProfileV2:
        """Return a profile containing only explicitly accepted scalar proposals."""

        unknown = accepted_fields.difference(self.proposed_fields)
        if unknown:
            raise ValueError(f"fields were not proposed: {sorted(unknown)}")
        profile = ProfileV2(review_required=[])
        for path in sorted(accepted_fields):
            if path.startswith("contact."):
                name = path.removeprefix("contact.")
                setattr(profile.contact, name, getattr(self.draft.contact, name))
            elif path == "links":
                profile.links = list(self.draft.links)
            elif path == "skills":
                profile.skills = list(self.draft.skills)
        profile.review_required = sorted(set(self.proposed_fields).difference(accepted_fields))
        return profile


_EMAIL = re.compile(r"(?<![\w.+-])[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
_PHONE = re.compile(r"(?<!\d)(?:\+?\d[\d .()\-]{7,}\d)")
_URL = re.compile(r"https?://[^\s<>]+")
_SKILLS_HEADING = re.compile(r"^\s*(?:technical\s+)?skills\s*:?[ \t]*$", re.IGNORECASE)
_SECTION_HEADING = re.compile(r"^[A-Z][A-Z &/]{2,}:?\s*$")


def propose_resume_import(text: str, source_format: ResumeFormat) -> ImportProposal:
    """Parse extracted PDF/DOCX text into proposals requiring applicant review.

    The parser intentionally does not infer authorization, sponsorship, EEO,
    salary, dates, education, or employment relationships from prose.
    """

    if not text.strip():
        raise ValueError("resume text is empty")
    contact = Contact()
    proposed: list[str] = []
    email = _EMAIL.search(text)
    if email:
        contact.email = email.group(0)
        proposed.append("contact.email")
    phone = _PHONE.search(text)
    if phone:
        contact.phone = re.sub(r"\s+", " ", phone.group(0)).strip()
        proposed.append("contact.phone")

    links: list[Link] = []
    for raw_url in dict.fromkeys(_URL.findall(text)):
        url = raw_url.rstrip(".,;)")
        label = "linkedin" if "linkedin.com" in url.lower() else "portfolio"
        links.append(Link(label=label, url=url))
    if links:
        proposed.append("links")

    skills = _extract_skills(text)
    if skills:
        proposed.append("skills")
    draft = ProfileV2(contact=contact, links=links, skills=skills, review_required=proposed)
    return ImportProposal(
        source_format=source_format,
        draft=draft,
        proposed_fields=proposed,
        warnings=[
            "Every imported value is unconfirmed until accepted.",
            "Authorization, sponsorship, salary, and EEO answers were not inferred.",
            "Employment and education prose requires manual structured review.",
        ],
    )


def _extract_skills(text: str) -> list[Skill]:
    lines = text.splitlines()
    values: list[str] = []
    for index, line in enumerate(lines):
        if not _SKILLS_HEADING.match(line):
            continue
        for candidate in lines[index + 1 :]:
            if _SECTION_HEADING.match(candidate.strip()):
                break
            values.extend(part.strip() for part in re.split(r"[,|•]", candidate) if part.strip())
    return [Skill(name=value) for value in dict.fromkeys(values)]
