# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Profile-grounded narrative drafts that always require applicant approval."""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from typing import Any

from applypilot.llm import LLMClient, get_client
from applypilot.profile_v2 import ProfileV2


@dataclass(frozen=True)
class NarrativeDraft:
    """A job-bound proposal; ``drafted`` is deliberately not a fillable state."""

    question: str
    field_id: str
    job_context_key: str
    value: str
    sources_used: tuple[str, ...]
    word_limit: int | None
    state: str = "drafted"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def is_optional_additional_information(question: str, *, required: bool) -> bool:
    """Recognize catch-all optional prompts, which should remain empty by default."""
    normalized = " ".join(question.casefold().split())
    return not required and bool(re.search(
        r"\badditional (?:information|comments?)\b|\banything else\b|\bany other (?:context|information|details|comments?)\b",
        normalized,
    ))


def word_limit_for(question: str, maxlength: int | None = None) -> int | None:
    """Return an explicit word bound, falling back to a conservative maxlength bound."""
    matches = re.findall(r"\b(\d{1,4})\s*(?:-| )?words?\b", question, re.IGNORECASE)
    if matches:
        return min(int(item) for item in matches)
    # HTML maxlength counts characters. Six characters per word (including its
    # following space) gives a conservative word ceiling without exceeding it.
    return max(1, maxlength // 6) if maxlength and maxlength > 0 else None


def _facts(profile: ProfileV2) -> list[tuple[str, str]]:
    facts: list[tuple[str, str]] = []
    for index, experience in enumerate(profile.experience):
        facts.append((f"experience.{index}.title", experience.title))
        facts.append((f"experience.{index}.organization", experience.organization))
        for bullet_index, bullet in enumerate(experience.bullets):
            if bullet.source.strip():
                facts.append((f"experience.{index}.bullets.{bullet_index}.source", bullet.source.strip()))
    for index, skill in enumerate(profile.skills):
        facts.append((f"skills.{index}.name", skill.name))
    for index, education in enumerate(profile.education):
        facts.append((f"education.{index}.institution", education.institution))
        if education.degree:
            facts.append((f"education.{index}.degree", education.degree))
        if education.field_of_study:
            facts.append((f"education.{index}.field_of_study", education.field_of_study))
    return [(source, value) for source, value in facts if value.strip()]


def _trim_words(value: str, limit: int | None) -> str:
    words = value.split()
    if limit is None or len(words) <= limit:
        return value
    return " ".join(words[:limit]).rstrip(" ,;:") + ("." if limit else "")


def _template(profile: ProfileV2, employer: str, title: str, limit: int | None) -> tuple[str, tuple[str, ...]]:
    facts = _facts(profile)
    used: list[str] = []
    sentences = [f"I am interested in the {title} role at {employer}."]
    experiences = [(source, value) for source, value in facts if source.startswith("experience.")]
    if len(experiences) >= 2:
        title_fact, organization = experiences[0], experiences[1]
        sentences.append(f"My experience includes working as {title_fact[1]} at {organization[1]}.")
        used.extend((title_fact[0], organization[0]))
    skills = [(source, value) for source, value in facts if source.startswith("skills.")]
    if skills:
        selected = skills[:4]
        sentences.append("My profile includes skills in " + ", ".join(value for _, value in selected) + ".")
        used.extend(source for source, _ in selected)
    education = [(source, value) for source, value in facts if source.startswith("education.")]
    if education:
        sentences.append("My education includes " + " in ".join(value for _, value in education[:3]) + ".")
        used.extend(source for source, _ in education[:3])
    return _trim_words(" ".join(sentences), limit), tuple(used)


def build_narrative_draft(
    *, question: str, field_id: str, job_context_key: str, profile: ProfileV2,
    employer: str, title: str, description: str = "", maxlength: int | None = None,
    llm_client: LLMClient | None = None, use_configured_llm: bool = True,
    extra_facts: tuple[tuple[str, str], ...] | list[tuple[str, str]] = (),
) -> NarrativeDraft:
    """Create a factual draft with deterministic offline fallback.

    The LLM is optional and receives only enumerated profile facts. Its output is
    still a draft and therefore cannot authorize a form write.
    """
    from applypilot.answers.standing import apply_copy_rules, violates_copy_rules

    limit = word_limit_for(question, maxlength)
    profile = apply_copy_rules(profile)
    template, sources = _template(profile, employer, title, limit)
    client = llm_client
    if client is None and use_configured_llm:
        try:
            client = get_client()
        except RuntimeError:
            client = None
    value = template
    if client is not None:
        facts = _facts(profile) + [(source, fact) for source, fact in extra_facts if fact.strip()]
        prompt = {
            "question": question,
            "job": {"employer": employer, "title": title, "description": description},
            "profile_facts": [{"source": source, "value": fact} for source, fact in facts],
            "word_limit": limit,
            "rules": "Use only the supplied facts. Do not add employers, dates, metrics, or claims. Return the draft text only.",
        }
        generated = client.chat([
            {"role": "system", "content": "Draft a review-only job application answer using only supplied profile facts."},
            {"role": "user", "content": json.dumps(prompt, ensure_ascii=False)},
        ], temperature=0.0, max_tokens=1024).strip()
        if generated and not violates_copy_rules(generated, profile.standing):
            value = _trim_words(generated, limit)
            sources = tuple(source for source, _ in facts)
    if violates_copy_rules(value, profile.standing):
        value = ""  # never offer copy that mentions an excluded term
    return NarrativeDraft(question, field_id, job_context_key, value, sources, limit)
