# SPDX-License-Identifier: AGPL-3.0-only
"""Automatic narratives assembled only from confirmed applicant statements.

Models may help resolve supported scalar facts elsewhere. This path composes
prose from verbatim source bullets and typed facts, so drafting cannot add an
unsupported achievement, metric, employer, or personal story.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass, is_dataclass
from types import SimpleNamespace
from typing import Any

from applypilot.answers.ai_batch import UnresolvedQuestion, is_ai_safe
from applypilot.answers.drafts import word_limit_for
from applypilot.answers.standing import violates_copy_rules


@dataclass(frozen=True)
class GroundedNarrative:
    value: str
    sources_used: tuple[str, ...]


def grounded_profile_digest(profile: Any) -> str:
    """Hash the confirmed typed narrative sources, never credentials/resume prose."""
    pending = tuple(path.removeprefix("profile.") for path in profile.review_required)
    sources = {}
    for index, record in enumerate(profile.experience):
        if violates_copy_rules(" ".join((record.organization, record.title,
                                         *(bullet.source for bullet in record.bullets))), profile.standing):
            continue
        candidates = {f"experience.{index}.organization": record.organization,
                      f"experience.{index}.title": record.title,
                      **{f"experience.{index}.bullets.{number}.source": bullet.source
                         for number, bullet in enumerate(record.bullets)}}
        for path, value in candidates.items():
            if not any(path == item or path.startswith(item + ".") or item.startswith(path + ".") for item in pending):
                sources[path] = value
    payload = {"schema": "applypilot.grounded-sources.v1", "sources": sources,
               "copy_rules": profile.standing.copy_rules.model_dump(mode="json")}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def validate_grounded_narrative(
    proposal: Any, audit: Any, *, profile: Any = None, job: Any = None,
    facts_digest: str = "", enabled: bool = False,
) -> bool:
    """Recompute exact prose from authoritative typed facts and a native audit.

    Context-free callers always reject. ``facts_digest`` is the plan's
    narrative_fact_digest; the existing raw-ledger source_fact_digest retains
    its separate meaning and must be checked by callers when applicable.
    """
    from applypilot.autofill import FieldState
    from applypilot.platforms import resolve_platform

    if enabled is not True or profile is None or job is None:
        return False
    try:
        if not facts_digest or facts_digest != grounded_profile_digest(profile):
            return False
        item = asdict(proposal) if is_dataclass(proposal) else dict(proposal)
        proof = asdict(audit) if is_dataclass(audit) else dict(audit)
        raw = proof.get("field")
        if (item.get("reason") != "automatic narrative from confirmed source statements" or item.get("state") != "ready"
                or proof.get("status") != "filled" or not isinstance(raw, dict)
                or raw.get("field_id") != item.get("field_id")
                or raw.get("frame_url") != item.get("frame_url")
                or proof.get("expected") != item.get("value")):
            return False
        observed = FieldState(**{key: value for key, value in raw.items() if key in FieldState.__dataclass_fields__})
        context = SimpleNamespace(**job) if isinstance(job, dict) else job
        binding = resolve_platform(context.url, source_binding=getattr(context, "source_binding", None))
        if (not binding.same_application(observed.frame_url) if binding is not None
                else observed.frame_url != context.url):
            return False
        answer = grounded_narrative(observed, profile, context)
        return (answer is not None and answer.value == item.get("value")
                and answer.sources_used == tuple(item.get("source_fact_ids") or ()))
    except (AttributeError, TypeError, ValueError):
        return False


def grounded_narrative(field: Any, profile: Any, job: Any) -> GroundedNarrative | None:
    """Answer supported required essay families, abstaining on novel claims."""
    question = field.label
    if (not field.required or field.control_type not in {"text", "textarea"}
            or not is_ai_safe(UnresolvedQuestion(field.field_id, question,
                                                section=field.section_heading,
                                                form_context=field.nearby_text))
            or re.search(r"\b(?:referr\w*|relative\w*|previously applied|conflict\w*|weakness\w*|"
                         r"fail(?:ed|ure)?|disagree\w*|challenge\w*|overcame|leadership|"
                         r"how many|years? of|salary|compensation|willing|able|availability|"
                         r"relocat\w*|on.?site|travel|visa|sponsor\w*|authori[sz]\w*|"
                         r"leave|left|departure|layoff)\b", question, re.IGNORECASE)):
        return None
    interest = bool(re.search(r"\bwhy\b.*\b(?:want|join|apply|interested)\b|"
                              r"\bwhat\b.*\b(?:interests|attracted)\b", question, re.IGNORECASE)
                    or (job.employer.strip() and re.fullmatch(r"why\s+" + re.escape(job.employer.strip()) + r"\??", question.strip(), re.IGNORECASE)))
    project = bool(re.search(r"\b(?:describe|share|tell|provide)\b.*\b(?:project|achievement|accomplishment|built)\b", question, re.IGNORECASE))
    background = bool(re.search(r"\b(?:describe|tell|summarize|outline)\b.*\b(?:yourself|background|experience|skills)\b", question, re.IGNORECASE))
    if not any((interest, project, background)):
        return None
    pending = tuple(path.removeprefix("profile.") for path in profile.review_required)

    def confirmed(path: str) -> bool:
        return not any(path == item or path.startswith(item + ".") or item.startswith(path + ".")
                       for item in pending)

    # A generic work statement does not answer a claim about a named former
    # employer/role, leadership, or an unprovided personal episode.
    record_indexes: set[int] | None = None
    if project or background:
        if re.search(r"\b(?:where|that|when|during|under|which|demonstrat\w*|showcas\w*)\b", question, re.IGNORECASE):
            return None
        qualifier = re.search(r"\b(?:at|for)\s+(.+?)[?.]?$", question, re.IGNORECASE)
        if qualifier:
            organization = qualifier.group(1).strip().rstrip(".?").casefold()
            record_indexes = {index for index, record in enumerate(profile.experience)
                              if record.organization.strip().casefold() == organization
                              and confirmed(f"experience.{index}.organization")}
            if not record_indexes:
                return None
        role = re.search(r"\bas\s+(?:an?\s+)?(.+?)[?.]?$", question, re.IGNORECASE)
        if role:
            title = role.group(1).strip().rstrip(".?").casefold()
            matches = {index for index, record in enumerate(profile.experience)
                       if record.title.strip().casefold() == title and confirmed(f"experience.{index}.title")}
            record_indexes = matches if record_indexes is None else record_indexes & matches
            if not record_indexes:
                return None
    leadership = re.search(r"\b(?:led|managed|supervised)\b", question, re.IGNORECASE)
    terms = set(re.findall(r"[a-z0-9+#]+", job.title.casefold() + " " + job.description.casefold() + " " + question.casefold()))
    blocks: list[tuple[str, tuple[str, ...]]] = []
    for index, experience in enumerate(profile.experience):
        if record_indexes is not None and index not in record_indexes:
            continue
        prefix = f"experience.{index}"
        if violates_copy_rules(" ".join((experience.organization, experience.title,
                                         *(bullet.source for bullet in experience.bullets))), profile.standing):
            continue
        for number, bullet in enumerate(experience.bullets):
            path = f"{prefix}.bullets.{number}.source"
            if confirmed(path) and bullet.source.strip():
                if leadership and not re.search(r"\b" + re.escape(leadership.group()) + r"\b", bullet.source, re.IGNORECASE):
                    continue
                # Verbatim complete applicant statement, with no inferred role.
                blocks.append((bullet.source.strip(), (path,)))
    blocks.sort(key=lambda item: -len(terms & set(re.findall(r"[a-z0-9+#]+", item[0].casefold()))))
    if not blocks:
        return None
    qualifier = re.search(r"\b(?:using|with)\s+(.+?)[?.]?$", question, re.IGNORECASE)
    if qualifier:
        requested = set(re.findall(r"[a-z0-9+#]+", qualifier.group(1).casefold())) - {
            "a", "an", "the", "your", "you", "and", "or", "of", "our", "team", "us",
        }
        supported = set(re.findall(r"[a-z0-9+#]+", " ".join(block[0] for block in blocks).casefold()))
        if requested and not requested & supported:
            return None
    sentences: list[tuple[str, tuple[str, ...]]] = []
    if interest:
        if not job.employer.strip() or not job.title.strip() or re.search(r"[\r\n]", job.employer + job.title):
            return None
        introduction = (f"I am applying for the {json.dumps(job.title, ensure_ascii=False)} role at "
                        + f"{json.dumps(job.employer, ensure_ascii=False)}.")
        sentences.append((introduction, ("job.title", "job.employer")))
    # A question about a project gets a supplied project/work statement, not a
    # newly invented anecdote or an unsupported claim that the applicant led it.
    sentences.extend(blocks[:2 if background or interest else 1])
    limit = word_limit_for(question, field.maxlength)
    selected: list[str] = []
    sources: list[str] = []
    for sentence, fact_ids in sentences:
        proposed = " ".join((*selected, sentence))
        if ((limit is not None and len(proposed.split()) > limit)
                or (field.maxlength is not None and len(proposed) > field.maxlength)):
            continue
        selected.append(sentence)
        sources.extend(fact_ids)
    value = " ".join(selected)
    # An interest sentence alone does not answer a required essay.
    if not value or not any(source.startswith("experience.") for source in sources):
        return None
    if violates_copy_rules(value, profile.standing):
        return None
    return GroundedNarrative(value, tuple(dict.fromkeys(sources)))
