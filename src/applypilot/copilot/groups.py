# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Conservative answers for one-question, multi-value form controls."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable

from applypilot.autofill import FieldState
from applypilot.profile_v2 import ProfileV2


@dataclass(frozen=True)
class GroupAnswer:
    """A complete group decision; values are keyed by discovered field id."""

    ready: bool
    values: dict[str, bool | list[str]]
    reason: str


_EEO = re.compile(r"\b(gender|race|ethnic|hispanic|veteran|disabil)\w*\b", re.I)
_CONSENT = re.compile(r"\b(consent|agree|certif|attest|privacy|terms)\w*\b", re.I)
_LANGUAGE = re.compile(r"\blanguages?\b", re.I)
_COUNTRY = re.compile(r"\bcountr(?:y|ies)\b", re.I)
_CITIZENSHIP = re.compile(r"\b(citizen\w*|nationality|passport\w*)\b", re.I)
_PERMANENT_RESIDENCE = re.compile(r"\bpermanent[ -]?residen(?:ce|cy|t)\b", re.I)
_REFERRAL = re.compile(r"\b(?:how|where)(?:'d| did| do)? you (?:first )?(?:hear|heard|find out|found out|learn(?:ed)?) about\b|\b(?:referral source|referred by|source)\b", re.I)
_MULTI_CONTROL_TYPES = {"custom-dropdown", "combobox", "multi-select"}
# Residence is the contact country, not a work-authorization list.
_RESIDENCE = re.compile(r"\b(?:reside|residence|currently live|based in)\b", re.I)
# Authorization and relocation facts do not establish an applicant's choice of
# work countries for this job. Exact reviewed answers still resolve normally.
_WORK_COUNTRY_INTENT = re.compile(
    r"\b(?:anticipat\w*\s+(?:\w+\s+){0,3}work\w*|"
    r"(?:plan\w*|intend\w*|expect\w*|want\w*|prefer\w*|wish\w*|seek\w*)\s+(?:(?:to|on)\s+)?work\w*|"
    r"would\s+(?:you\s+)?(?:like\s+to\s+)?work\w*)\b", re.I,
)
_COUNTRY_AUTHORIZATION = re.compile(r"\b(?:authori[sz]\w*|right to work|allowed to work|permitted to work|can work)\b", re.I)
_COUNTRY_RELOCATION = re.compile(r"\brelocat\w*\b", re.I)
_YES_NO = re.compile(r"^(?:yes|no)\b", re.I)
# Reasons the run loop uses to gate the follow-up on its parent's verified readback.
SANCTIONS_PARENT_REASON = "explicit citizenship and residence facts exclude listed sanctions jurisdictions"
SANCTIONS_FOLLOW_UP_REASON = "prior sanctions group selected none; explicit not-applicable follow-up"
_SANCTIONS_QUESTION = re.compile(r"\b(?:sanctions?|export controls?)\b|\bany of (?:the )?(?:below|following) applies?\b", re.I)
_FOLLOW_UP = re.compile(r"\bprior question\b.*\bother than\b.*\bnone of the above\b", re.I)
_NONE = re.compile(r"^none of (?:the )?(?:above|these)(?: apply(?: to me)?)?[.! ]*$", re.I)
_NOT_APPLICABLE = re.compile(
    r"^not applicable\b.*\bselected\b.*\bnone of the above\b.*\bprior question\b", re.I,
)
_SANCTIONED = re.compile(
    r"\b(?:cuba|cuban|iran|iranian|north korea|north korean|syria|syrian|crimea|crimean|"
    r"donetsk|luhansk|lugansk|russia|russian|belarus|belarusian|venezuela|venezuelan|"
    r"zaporizhzhia|kherson)\b", re.I,
)


def _is_yes_no(options: Iterable[str]) -> bool:
    """A yes/no question about a country is a fact question, not a country list."""
    offered = [str(option).strip() for option in options if str(option).strip()]
    return bool(offered) and len(offered) <= 4 and any(_YES_NO.match(option) for option in offered)


def _words(value: str) -> tuple[str, ...]:
    return tuple(re.findall(r"[a-z0-9]+", value.casefold()))


def _matches(wanted: str, option: str, *, kind: str) -> bool:
    wanted_text = " ".join(_words(wanted))
    option_text = " ".join(_words(option))
    if not wanted_text:
        return False
    if kind in {"country", "relocation_country", "citizenship", "permanent_residence"}:
        aliases = {
            "us": {"us", "usa", "united states", "united states of america"},
            "gb": {"gb", "uk", "united kingdom", "great britain"},
        }
        accepted = next((values for values in aliases.values() if wanted_text in values), {wanted_text})
        return option_text in accepted
    if option_text == wanted_text:
        return True
    # Language codes are the sole accepted qualified spelling.  Labels such as
    # "English - native proficiency" assert a fact the profile does not hold.
    return kind == "language" and bool(re.fullmatch(
        re.escape(wanted.strip()) + r"\s*\([A-Za-z]{2,4}\)", option.strip(), re.I,
    ))


def _question(field: FieldState) -> str:
    return field.section_heading or field.label


def work_country_intent(question: str) -> bool:
    """A role-specific country choice needs its own confirmed answer."""
    return bool(_COUNTRY.search(question) and _WORK_COUNTRY_INTENT.search(question))


def work_location_intent(question: str) -> bool:
    """A future work place is an applicant choice, separate from residence."""
    return bool(_WORK_COUNTRY_INTENT.search(question) and re.search(
        r"\b(?:where|countr(?:y|ies)|cit(?:y|ies)|locations?|offices?|remote|onsite)\b", question, re.IGNORECASE,
    ))


def _kind(question: str) -> str | None:
    if _EEO.search(question) or _CONSENT.search(question):
        return None
    if _PERMANENT_RESIDENCE.search(question):
        return "permanent_residence"
    if _CITIZENSHIP.search(question):
        return "citizenship"
    if _LANGUAGE.search(question):
        return "language"
    if _COUNTRY.search(question) and not (_RESIDENCE.search(question) or work_country_intent(question)):
        if _COUNTRY_RELOCATION.search(question):
            return "relocation_country"
        if _COUNTRY_AUTHORIZATION.search(question):
            return "country"
    if _REFERRAL.search(question):
        return "referral"
    return None


def _wanted(profile: ProfileV2, kind: str) -> list[str]:
    if kind == "language":
        return list(profile.screening.languages)
    if kind == "country":
        return list(profile.work_authorization.countries)
    if kind == "relocation_country":
        return list(profile.relocation.destinations)
    if kind == "citizenship":
        return list(profile.screening.citizenships)
    if kind == "permanent_residence":
        return list(profile.screening.permanent_residencies)
    source = profile.screening.referral_source
    return [source] if source else []


def _resolve(options: list[str], wanted: list[str], kind: str) -> tuple[list[str] | None, str]:
    if kind == "referral":
        # A13 (v4f): the first real option in page order, never one naming a person, agency or relationship
        # who sent him or an employee-only channel; "select all that apply" takes that one option.
        from applypilot.decide.forms.screening_facts import _PERSON_REFERRAL, _PLACEHOLDER_OPTION
        real = [option for option in options if option.strip() and not _PLACEHOLDER_OPTION.search(option)
                and not _PERSON_REFERRAL.search(option)]
        return ([real[0]], "first offered option (A13)") if real else (None, "no real option offered")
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
        if field.control_type not in {"checkbox", "radio"}:
            continue
        if field.group_id:
            key = ("id", field.group_id)
        elif field.section_heading and field.name:
            key = ("question-name", " ".join(field.section_heading.casefold().split()), field.name)
        else:
            continue
        buckets.setdefault(key, []).append(field)

    answers: dict[str, GroupAnswer] = {}
    prior_none_selected = False
    for members in buckets.values():
        if len(members) < 2:
            continue
        question = _question(members[0])
        labels = [member.label or member.option_value for member in members]
        if _FOLLOW_UP.search(question):
            matches = [label for label in labels if _NOT_APPLICABLE.search(label.strip())]
            ready = prior_none_selected and len(matches) == 1
            reason = SANCTIONS_FOLLOW_UP_REASON if ready else "conditional sanctions follow-up requires review"
            values = {
                member.field_id: labels[index] == matches[0]
                for index, member in enumerate(members)
            } if ready else {}
            decision = GroupAnswer(ready, values, reason)
            answers.update({member.field_id: decision for member in members})
            continue
        none_matches = [label for label in labels if _NONE.fullmatch(label.strip())]
        jurisdiction_options = [label for label in labels if _SANCTIONED.search(label)]
        if _SANCTIONS_QUESTION.search(question) and jurisdiction_options:
            facts = list(profile.screening.citizenships)
            locations = facts + list(profile.screening.permanent_residencies)
            if profile.contact.country:
                locations.append(profile.contact.country)
            conflicts = any(_SANCTIONED.search(location) for location in locations)
            # A legal attestation: every option must be a recognised listed
            # jurisdiction or the single "none" choice. A vague or unrecognised
            # option ("Other", "Prefer not to say") sends the group to review.
            recognised = all(_NONE.fullmatch(label.strip()) or _SANCTIONED.search(label) for label in labels)
            ready = bool(facts) and not conflicts and recognised and len(none_matches) == 1
            reason = SANCTIONS_PARENT_REASON if ready else "sanctions screening group requires review"
            values = {
                member.field_id: labels[index] == none_matches[0]
                for index, member in enumerate(members)
            } if ready else {}
            decision = GroupAnswer(ready, values, reason)
            answers.update({member.field_id: decision for member in members})
            prior_none_selected = ready
            continue
        if members[0].control_type == "radio":
            continue
        kind = _kind(_question(members[0]))
        if kind is None or _is_yes_no(member.label for member in members):
            continue
        # Browser values are frequently opaque database ids (notably
        # Greenhouse).  The visible label is the offered option applicants can
        # compare with a profile fact; use the value only when no label exists.
        selected, reason = _resolve(labels, _wanted(profile, kind), kind)
        ready = selected is not None
        values = {member.field_id: (labels[index] in selected) for index, member in enumerate(members)} if ready else {}
        decision = GroupAnswer(ready, values, reason)
        answers.update({member.field_id: decision for member in members})

    for field in fields:
        if field.control_type not in _MULTI_CONTROL_TYPES or not field.options:
            continue
        kind = _kind(_question(field))
        if kind is None or _is_yes_no(field.options):
            continue
        selected, reason = _resolve(list(field.options), _wanted(profile, kind), kind)
        if selected is not None and field.control_type != "multi-select":
            if len(selected) != 1:
                selected, reason = None, "single-select control requires exactly one requested value"
            else:
                selected = selected[0]
        answers[field.field_id] = GroupAnswer(selected is not None, {field.field_id: selected} if selected is not None else {}, reason)
    return answers
