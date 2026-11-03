# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""The applicant's own résumé content, as structured units a tailor may reorder.

A source is read from a JSON file in this schema or parsed from the plain-text
layout of a one-page résumé (the ``resume.txt`` beside ``resume.pdf``). Every
string here is the applicant's; tailoring only selects and orders these units
and never writes new ones.
"""
from __future__ import annotations

import hashlib
import json
import re
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field


class SectionKind(StrEnum):
    EDUCATION = "education"
    EXPERIENCE = "experience"
    PROJECTS = "projects"
    ACTIVITIES = "activities"
    SKILLS = "skills"
    OTHER = "other"


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Bullet(_Model):
    """One bullet in the applicant's words, with any alternative wordings they stored."""

    text: str
    # Alternative wordings the applicant wrote and reviewed; the tailor may pick
    # one of these instead of ``text``, and never writes its own.
    variants: list[str] = Field(default_factory=list)
    # Always kept, whatever the posting asks for.
    pinned: bool = False


class Entry(_Model):
    """A role, school, project or activity: a header line, detail lines and bullets."""

    heading: str = ""
    dates: str = ""
    details: list[str] = Field(default_factory=list)
    bullets: list[Bullet] = Field(default_factory=list)


class SkillLine(_Model):
    label: str = ""
    items: list[str] = Field(default_factory=list)


class Section(_Model):
    title: str
    kind: SectionKind = SectionKind.OTHER
    entries: list[Entry] = Field(default_factory=list)
    skills: list[SkillLine] = Field(default_factory=list)


class ResumeSource(_Model):
    """A whole résumé. ``contact`` holds the pieces of the line under the name."""

    name: str
    contact: list[str] = Field(default_factory=list)
    sections: list[Section] = Field(default_factory=list)

    def digest(self) -> str:
        return hashlib.sha256(self.model_dump_json().encode()).hexdigest()

    def texts(self) -> list[str]:
        """Every applicant-written string a rendered résumé may contain."""
        out = [self.name, *self.contact]
        for section in self.sections:
            out.append(section.title)
            for entry in section.entries:
                out += [entry.heading, entry.dates, *entry.details]
                for bullet in entry.bullets:
                    out += [bullet.text, *bullet.variants]
            for line in section.skills:
                out += [line.label, *line.items]
        return [text for text in out if text]

    def vocabulary(self) -> list[str]:
        """Skill and technology names the applicant lists: skills lines and project tech stacks."""
        out: list[str] = []
        for section in self.sections:
            for line in section.skills:
                out += line.items
            if section.kind == SectionKind.PROJECTS:
                for entry in section.entries:
                    for part in entry.heading.split("|")[1:]:
                        out += [item.strip() for item in part.split(",")]
        return [item for item in dict.fromkeys(out) if 0 < len(item) <= 40]


_KINDS = (
    (SectionKind.EDUCATION, r"educat|academic"),
    (SectionKind.EXPERIENCE, r"experience|employment|work history|professional"),
    (SectionKind.PROJECTS, r"project|portfolio"),
    (SectionKind.SKILLS, r"skill|technolog|tools|competenc"),
    (SectionKind.ACTIVITIES, r"leadership|activit|distinction|award|honou?r|involvement|volunteer|extracurricular"),
)


def section_kind(title: str) -> SectionKind:
    for kind, pattern in _KINDS:
        if re.search(pattern, title, re.I):
            return kind
    return SectionKind.OTHER


_BULLET = re.compile(r"^\s*[•●▪◦‣∙·\-–*]\s+")
_GAP = re.compile(r"\S\s{3,}\S")
_DATE = re.compile(
    r"(?:\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?\s+\d{4}"
    r"|\b(?:19|20)\d{2}\b|\bpresent\b|\bcurrent\b)",
    re.I,
)
_SKILL_LINE = re.compile(r"^([^:]{2,40}):\s+(.+)$")


def _is_heading(line: str) -> bool:
    text = line.strip()
    letters = re.sub(r"[^A-Za-z]", "", text)
    return (bool(letters) and len(text) <= 40 and text == text.upper() and not _BULLET.match(line)
            and not _DATE.search(text) and "|" not in text)


def _join(previous: str, continuation: str) -> str:
    """Rejoin a wrapped line; a break after a hyphen keeps the compound word whole."""
    continuation = continuation.strip()
    if previous.endswith("-") and continuation[:1].islower():
        return previous + continuation
    return previous + " " + continuation


def _split_items(text: str) -> list[str]:
    """Split a skills list on top-level commas (not inside parentheses)."""
    items, depth, current = [], 0, ""
    for char in text:
        depth += char == "("
        depth -= char == ")"
        if char == "," and depth == 0:
            items.append(current.strip())
            current = ""
        else:
            current += char
    items.append(current.strip())
    return [item for item in items if item]


def parse_text(text: str) -> ResumeSource:
    """Parse the text layout of a one-page résumé.

    The shape is the common one: the name, a contact line split by ``|``,
    ALL-CAPS section headings, entry header lines whose dates sit at the right
    after a run of spaces, detail lines (title, degree), ``•`` bullets with
    indented continuation lines, and ``Label: a, b, c`` skill lines.
    """
    lines = [line.rstrip() for line in text.replace("\r\n", "\n").split("\n")]
    lines = [line for line in lines if line.strip()]
    if not lines:
        raise ValueError("empty résumé text")
    name = lines[0].strip()
    index = 1
    contact: list[str] = []
    if index < len(lines) and not _is_heading(lines[index]):
        contact = [part.strip() for part in lines[index].split("|") if part.strip()]
        index += 1
    sections: list[Section] = []
    section: Section | None = None
    entry: Entry | None = None
    last: str | None = None  # "bullet", "detail" or "skill": what a continuation line extends
    for line in lines[index:]:
        stripped = line.strip()
        if _is_heading(line):
            section = Section(title=stripped, kind=section_kind(stripped))
            sections.append(section)
            entry, last = None, None
            continue
        if section is None:
            raise ValueError(f"text before the first section heading: {stripped[:40]!r}")
        if section.kind == SectionKind.SKILLS:
            match = _SKILL_LINE.match(stripped)
            if match:
                section.skills.append(SkillLine(label=match.group(1).strip(), items=_split_items(match.group(2))))
                last = "skill"
            elif last == "skill" and section.skills:
                skill = section.skills[-1]
                skill.items = _split_items(_join(", ".join(skill.items), stripped))
            else:
                section.skills.append(SkillLine(items=_split_items(stripped)))
                last = "skill"
            continue
        if _BULLET.match(line):
            if entry is None:
                entry = Entry()
                section.entries.append(entry)
            entry.bullets.append(Bullet(text=_BULLET.sub("", line).strip()))
            last = "bullet"
            continue
        if last == "bullet" and line[:1].isspace() and entry is not None:
            entry.bullets[-1].text = _join(entry.bullets[-1].text, stripped)
            continue
        gap = _GAP.search(line)
        right = line[gap.start() + 1:].strip() if gap else ""
        if gap and _DATE.search(right) and len(right) <= 40:
            entry = Entry(heading=line[:gap.start() + 1].strip(), dates=right)
            section.entries.append(entry)
            last = "detail"
            continue
        if entry is None or entry.bullets:
            # A header without dates (or a new entry after another's bullets).
            entry = Entry(heading=stripped)
            section.entries.append(entry)
        else:
            entry.details.append(stripped)
        last = "detail"
    if not sections:
        raise ValueError("no section headings found")
    return ResumeSource(name=name, contact=contact, sections=sections)


def load_source(path: Path) -> ResumeSource:
    """Load a source from ``.json`` (this schema) or any text layout file."""
    raw = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        return ResumeSource.model_validate(json.loads(raw))
    return parse_text(raw)


def source_for_document(pdf: Path) -> Path | None:
    """The structured source that belongs to this résumé PDF, if there is one.

    Only a file with the same stem in the same folder counts (``resume.json`` or
    ``resume.txt`` beside ``resume.pdf``), so another applicant's documents can
    never pick up a source by accident.
    """
    for suffix in (".json", ".txt"):
        candidate = pdf.with_suffix(suffix)
        if candidate.is_file():
            return candidate
    return None


def same_person(source: ResumeSource, full_name: str) -> bool:
    """Whether the source's name line is the applicant's name (case and spacing aside)."""
    def norm(value: str) -> list[str]:
        return re.sub(r"[^a-z ]", "", value.casefold()).split()
    have, want = norm(source.name), norm(full_name)
    return bool(have) and bool(want) and (have == want or (have[0] == want[0] and have[-1] == want[-1]))
