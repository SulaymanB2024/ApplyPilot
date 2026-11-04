# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Explicit standing choices for narrowly scoped employer questions.

These helpers inspect public question text and observed option labels only.
They neither infer personal facts nor provide defaults for missing decisions.
The caller must pass a complete choice group; standalone controls stay held.
"""
from __future__ import annotations

import re
from collections.abc import Sequence
from typing import Literal

_Kind = Literal["prior", "family", "both"]
_CHOICE_CONTROLS = frozenset({"select", "select-one", "custom-dropdown", "combobox", "radio", "radiogroup"})
_INVERSE = re.compile(r"\b(?:never|not|no|none|neither|nor|without|false|untrue|except|excluding)\b|n't\b")
_FAMILY = (
    r"(?:(?:any|a) (?:of )?)?(?:your )?"
    r"(?:(?:immediate )?family members? or relatives?|relatives? or (?:immediate )?family members?|"
    r"relatives?|(?:immediate )?family members?|members? of your (?:immediate )?family|"
    r"anyone in your (?:immediate )?family|(?:immediate )?family)"
)
_WHEN = r"(?:(?:currently|previously|ever|presently|formerly) )?"
_END_WHEN = r"(?: (?:before|previously|in the past|at any time))?"
_ROLE = r"(?:an? )?(?:(?:current or former|former or current|current|former|previous|past) )?(?:employee|intern|contractor)"
_FAMILY_WORKING = r"working (?:(?:previously or presently|presently or previously) )?(?:for|at)"


def _normalise(text: str) -> str:
    text = text.casefold().replace("’", "'").replace("–", "-").replace("—", "-")
    return " ".join(text.split()).strip(" ?!.:;")


def _normalise_question(text: str) -> str:
    # Remove one separate required marker before trimming punctuation. This
    # preserves literal employer-name stars before '?' and never alters names
    # passed to _target or the offered option labels.
    return _normalise(re.sub(r"\s+\*\s*$", "", text))


def _target(employer: str) -> str | None:
    name = _normalise(employer)
    if not name:
        return None
    entity = r"(?:subsidiar(?:y|ies)|affiliates?|affiliated compan(?:y|ies)|parent compan(?:y|ies)|divisions?)"
    entities = rf"{entity}(?:(?:, |,? and |,? or | and/or ){entity})*"
    company = rf"(?:{re.escape(name)}|our company|this company|the company|our organization|this employer|us|here)"
    owned = rf"(?:(?:any|one) of )?our {entities}"
    suffix = rf"(?: (?:or|and|and/or) (?:any )?(?:of )?(?:its|our|their) {entities})?"
    return (
        rf"(?:{company}{suffix}|{owned}|{re.escape(name)}'s {entities}|"
        rf"(?:any |a |an )?{entity} of {company}|"
        rf"{company} \(including (?:its |our )?{entities}\))"
    )


def _relationship_kind(question: str, target: str) -> _Kind | None:
    text = _normalise_question(question)
    if _INVERSE.search(text):
        return None
    subject = rf"you (?:or|and|and/or) {_FAMILY}"
    combined = (
        rf"(?:do|did) {subject} {_WHEN}work (?:for|at) {target}{_END_WHEN}",
        rf"(?:are|were) {subject} {_WHEN}employed (?:by|at|with) {target}{_END_WHEN}",
        rf"have {subject} {_WHEN}(?:worked (?:for|at)|been employed (?:by|at|with)) {target}{_END_WHEN}",
    )
    family = (
        rf"(?:do|does|did) {_FAMILY} {_WHEN}work (?:for|at) {target}{_END_WHEN}",
        rf"(?:have|has|had) {_FAMILY} {_WHEN}(?:worked (?:for|at)|been employed (?:by|at|with)) {target}{_END_WHEN}",
        (rf"(?:are|is|were|was) {_FAMILY} {_WHEN}(?:employed (?:by|at|with)|{_FAMILY_WORKING}|affiliated with) "
         rf"{target}{_END_WHEN}"),
        (rf"do you have {_FAMILY} (?:(?:who|that) (?:are|is) )?{_WHEN}"
         rf"(?:employed (?:by|at|with)|{_FAMILY_WORKING}|affiliated with) {target}{_END_WHEN}"),
        rf"do you have {_FAMILY} (?:who|that) {_WHEN}works? (?:for|at) {target}{_END_WHEN}",
        rf"(?:do|does) {_FAMILY} have (?:an? |any )?(?:affiliation|employment relationship) with {target}",
        rf"(?:are|were) you related to (?:any |an? )?(?:(?:current|former) )?employees? (?:of|at) {target}",
    )
    # Company-wide employment is a separate explicit scope of the applicant's
    # configured decision. It does not widen the family/combined predicates.
    companies = rf"(?:{target}|any (?:other )?company|any companies|another company|other companies|a company)"
    prior = (
        rf"(?:have|had) you {_WHEN}(?:worked (?:for|at)|been employed (?:by|at|with)) {companies}{_END_WHEN}",
        rf"(?:do|did) you {_WHEN}work (?:for|at) {companies}{_END_WHEN}",
        rf"(?:are|were) you {_WHEN}(?:employed (?:by|at|with)|working (?:for|at)) {companies}{_END_WHEN}",
        rf"(?:are|were) you {_WHEN}{_ROLE} (?:of|at|for) {companies}{_END_WHEN}",
        rf"have you {_WHEN}been {_ROLE} (?:of|at|for) {companies}{_END_WHEN}",
        rf"do you have (?:any )?(?:prior|previous|past|current) employment (?:with|at) {companies}",
        rf"(?:prior|previous|past|current) employment (?:with|at) {companies}",
        (rf"(?:are you currently or have you previously been|are you or have you ever been) "
         rf"employed (?:by|at|with) {companies}"),
    )
    scoped_patterns: tuple[tuple[_Kind, tuple[str, ...]], ...] = (
        ("both", combined), ("family", family), ("prior", prior),
    )
    for kind, patterns in scoped_patterns:
        if any(re.fullmatch(pattern, text) for pattern in patterns):
            return kind
    return None


def _negative_option(option: str, *, target: str, kind: _Kind) -> bool:
    text = _normalise(option)
    if re.fullmatch(r"no(?:[,;: -]+(?:i (?:have not|haven't|do not|don't|am not)|none))?", text):
        return True
    statement = re.sub(r"^no[,;: -]+", "", text)
    # Convert only complete, plainly negative statements back to a positive
    # question of the same scope. A leading "No, but ..." is insufficient.
    transforms = (
        (r"i have never (.+)", r"have you ever \1"),
        (r"i (?:have not|haven't) (.+)", r"have you \1"),
        (r"i am not (.+)", r"are you \1"),
        (r"i (?:do not|don't) (.+)", r"do you \1"),
        (r"i have no (.+)", r"do you have any \1"),
        (r"none of my (.+?) (?:are|is) (.+)", r"are any of your \1 \2"),
        (r"none of my (.+)", r"do any of your \1"),
    )
    for pattern, replacement in transforms:
        if re.fullmatch(pattern, statement):
            positive = re.sub(pattern, replacement, statement).replace("my ", "your ")
            return _relationship_kind(positive, target) == kind
    return False


def standing_employer_relationship_choice(
    question: str,
    *,
    employer: str,
    options: Sequence[str],
    control_type: str,
    prior_employment: Literal["No"] | None = None,
    family_affiliation: Literal["No"] | None = None,
) -> str | None:
    """Return one exact observed negative label, or hold with ``None``.

    ``prior_employment`` covers the applicant's current/prior employment at
    the target employer, its affiliates, or any company. ``family_affiliation``
    covers relatives' employment/affiliation at the target employer/affiliates.
    Both explicit decisions are required when a question combines them.
    No values are inferred from
    experience, profile omissions, booleans, or a missing standing decision.

    Pass the complete radio/select option group, never a single radio label.
    Checkboxes, free text, inverse questions and conditional explanations are
    intentionally unresolved; the caller owns per-option radio mapping.
    """
    control = control_type.strip().casefold()
    if control not in _CHOICE_CONTROLS:
        return None
    if control in {"radio", "radiogroup"} and sum(bool(option.strip()) for option in options) < 2:
        return None
    target = _target(employer) or r"(?!)"
    kind = _relationship_kind(question, target)
    if kind is None:
        return None
    if kind in {"prior", "both"} and prior_employment != "No":
        return None
    if kind in {"family", "both"} and family_affiliation != "No":
        return None
    matches = [option for option in options if _negative_option(option, target=target, kind=kind)]
    return matches[0] if len(matches) == 1 else None


_ROTATION = r"(?:an? )?international (?:rotations?|rotational assignments?)"
_DEVELOPMENT = (
    r"(?:as part of|during|for) your (?:career development|professional development|career|development)"
)
_ROTATION_ACTIONS = (
    r"(?:participating in|participate in|taking part in|take part in|undertaking|undertake|doing|do|completing|complete) "
)


def _rotation_question(question: str, *, require_context: bool = True) -> bool:
    text = _normalise_question(question)
    if _INVERSE.search(text):
        return False
    willingness = (
        rf"(?:(?:are you|would you be) open to (?:{_ROTATION_ACTIONS})?|"
        rf"(?:are you|would you be) willing to (?:{_ROTATION_ACTIONS}))"
        rf"{_ROTATION}"
    )
    with_context = rf"(?:{willingness} {_DEVELOPMENT}|{_DEVELOPMENT},? {willingness})"
    return re.fullmatch(with_context if require_context else rf"(?:{with_context}|{willingness})", text) is not None


def _affirmative_rotation_option(option: str) -> bool:
    text = _normalise(option)
    if re.fullmatch(r"yes(?:[,;: -]+i (?:am|would|am willing|would be willing))?", text):
        return True
    statement = re.sub(r"^yes[,;: -]+", "", text)
    for pattern, replacement in ((r"i am (.+)", r"are you \1"), (r"i would be (.+)", r"would you be \1")):
        if re.fullmatch(pattern, statement):
            question = re.sub(pattern, replacement, statement).replace("my ", "your ")
            return _rotation_question(question, require_context=False)
    return False


def standing_international_rotation_choice(
    question: str,
    *,
    options: Sequence[str],
    control_type: str,
    international_rotation: Literal["Yes"] | None = None,
) -> str | None:
    """Express explicit openness to a career-development international rotation.

    This never answers general travel, required relocation, work permission,
    financial or other preference questions. Only a complete radio/select
    group with one observed affirmative label can be answered.
    """
    control = control_type.strip().casefold()
    if international_rotation != "Yes" or control not in _CHOICE_CONTROLS:
        return None
    if control in {"radio", "radiogroup"} and sum(bool(option.strip()) for option in options) < 2:
        return None
    if not _rotation_question(question):
        return None
    matches = [option for option in options if _affirmative_rotation_option(option)]
    return matches[0] if len(matches) == 1 else None
