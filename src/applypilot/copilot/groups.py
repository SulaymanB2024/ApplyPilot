# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Conservative answers for one-question, multi-value form controls."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable

from applypilot.autofill import FieldState
from applypilot.profile_v2 import ProfileV2
from applypilot.decide.forms.answers import screening_wording_requires_review


@dataclass(frozen=True)
class GroupAnswer:
    """A complete group decision; values are keyed by discovered field id."""

    ready: bool
    values: dict[str, bool | list[str]]
    reason: str


_EEO = re.compile(r"\b(gender|race|ethnic|hispanic|veteran|disabil|religion|sexual|pronoun|date of birth|marital|pregnan)\w*\b", re.I)
_CONSENT = re.compile(r"\b(consent|agree|certif|attest|privacy|terms)\w*\b", re.I)
_LANGUAGE = re.compile(r"\blanguages?\b", re.I)
_COUNTRY = re.compile(r"\bcountr(?:y|ies)\b", re.I)
_CITIZENSHIP = re.compile(r"\b(citizen\w*|nationality|passport\w*)\b", re.I)
_PERMANENT_RESIDENCE = re.compile(r"\bpermanent[ -]?residen(?:ce|cy|t)\b", re.I)
_REFERRAL = re.compile(r"\b(how did you hear|referral source|where did you (?:hear|learn) about)\b", re.I)
_MULTI_CONTROL_TYPES = {"custom-dropdown", "combobox", "multi-select"}


def _words(value: str) -> tuple[str, ...]:
    return tuple(re.findall(r"[a-z0-9]+", value.casefold()))


def _matches(wanted: str, option: str, *, kind: str) -> bool:
    wanted_text = " ".join(_words(wanted))
    option_text = " ".join(_words(option))
    if not wanted_text:
        return False
    if kind in {"country", "citizenship", "permanent_residence"}:
        aliases = {
            "us": {"us", "usa", "united states", "united states of america"},
            "gb": {"gb", "uk", "united kingdom", "great britain"},
        }
        canonical = " ".join(_words(wanted))
        accepted = next((values for values in aliases.values() if canonical in values), {canonical})
        return " ".join(_words(option)) in accepted
    if option_text == wanted_text:
        return True
    codes = {"english": {"en", "eng"}, "french": {"fr", "fra", "fre"}}
    return kind == "language" and any(re.fullmatch(
        re.escape(wanted.strip()) + r"\s*\(" + re.escape(code) + r"\)", option.strip(), re.I,
    ) for code in codes.get(wanted_text, set()))



def _question(field: FieldState) -> str:
    return " ".join((field.section_heading, field.label, field.nearby_text))


def _kind(question: str, prompt: str) -> str | None:
    if screening_wording_requires_review(prompt):
        return None
    if _EEO.search(question) or _CONSENT.search(question):
        return None
    if _PERMANENT_RESIDENCE.search(question):
        return "permanent_residence"
    if _CITIZENSHIP.search(question):
        return "citizenship"
    if _LANGUAGE.search(question):
        return "language"
    if _COUNTRY.search(question):
        return "country"
    if _REFERRAL.search(question):
        return "referral"
    return None


def _wanted(profile: ProfileV2, kind: str, question: str) -> list[str]:
    if kind == "language":
        name = "native_languages" if re.search(r"native|mother tongue", question, re.I) else (
            "fluent_languages" if re.search(r"fluent(?:ly)?", question, re.I) else "languages")
        values, paths = list(getattr(profile.screening, name)), ("screening." + name,)
    elif kind == "country":
        if re.search(r"\b(formerly|previously|past|former)\b", question, re.I):
            return []  # Present authorization/preferences do not establish history.
        if re.search(r"authorized|authorised|legally|right to work", question, re.I):
            values = list(profile.work_authorization.countries) if profile.work_authorization.authorized is True else []
            paths = ("work_authorization",)
        elif re.search(r"relocat", question, re.I):
            values = list(profile.relocation.destinations) if profile.relocation.willing is True else []
            paths = ("relocation",)
        elif re.search(r"anticipat", question, re.I):
            values, paths = list(profile.screening.anticipated_work_countries), ("screening.anticipated_work_countries",)
        else:
            return []
    elif kind in {"citizenship", "permanent_residence"}:
        name = "citizenships" if kind == "citizenship" else "permanent_residencies"
        values, paths = list(getattr(profile.screening, name)), ("screening." + name,)
    else:
        source = profile.screening.referral_source
        values, paths = [source] if source else [], ("screening.referral_source",)
    if any(path == pending or path.startswith(pending + ".") or pending.startswith(path + ".")
           for path in paths for pending in profile.review_required):
        return []
    return values


def _resolve(options: list[str], wanted: list[str], kind: str) -> tuple[list[str] | None, str]:
    if not wanted:
        return None, "profile has no explicit answer for this multi-select group"
    selected: list[str] = []
    for value in wanted:
        matches = [option for option in options if _matches(value, option, kind=kind)]
        if len(matches) != 1:
            return None, "each requested group value must match exactly one offered option"
        if matches[0] in selected:
            return None, "requested group values do not map one-to-one to offered options"
        selected.append(matches[0])
    return selected, "explicit reviewed profile multi-select values"


def answer_groups(fields: Iterable[FieldState], profile: ProfileV2) -> dict[str, GroupAnswer]:
    """Resolve supported checkbox groups and option-bearing multi-value controls.

    A checkbox group is discovered by its group id, falling back to a shared
    question heading and input name. Unsupported, sensitive, and legal groups
    are omitted so their existing review policy remains authoritative.
    """
    fields = list(fields)
    buckets: dict[tuple[str, ...], list[FieldState]] = {}
    for field in fields:
        if field.control_type != "checkbox":
            continue
        if field.group_id:
            key = ("id", field.group_id)
        elif field.section_heading and field.name:
            key = ("question-name", " ".join(field.section_heading.casefold().split()), field.name)
        else:
            continue
        buckets.setdefault(key, []).append(field)

    answers: dict[str, GroupAnswer] = {}
    for members in buckets.values():
        if len(members) < 2:
            continue
        question = " ".join(_question(member) for member in members)
        prompt = members[0].section_heading
        if not prompt:
            continue  # Choice labels alone do not establish the group question.
        kind = _kind(question, prompt)
        if kind is None:
            continue
        labels = [member.label or member.option_value for member in members]
        selected, reason = _resolve(labels, _wanted(profile, kind, prompt), kind)
        ready = selected is not None
        values = {member.field_id: (labels[index] in selected) for index, member in enumerate(members)} if ready else {}
        decision = GroupAnswer(ready, values, reason)
        answers.update({member.field_id: decision for member in members})

    for field in fields:
        if field.control_type not in _MULTI_CONTROL_TYPES or not field.options:
            continue
        question = _question(field)
        prompt = " ".join((field.section_heading, field.label))
        kind = _kind(question, prompt)
        if kind is None:
            continue
        selected, reason = _resolve(list(field.options), _wanted(profile, kind, prompt), kind)
        if selected is not None and field.control_type != "multi-select":
            if len(selected) != 1:
                selected, reason = None, "single-select control requires exactly one requested value"
            else:
                selected = selected[0]
        answers[field.field_id] = GroupAnswer(selected is not None, {field.field_id: selected} if selected is not None else {}, reason)
    return answers
