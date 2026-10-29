# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Conservative classification of approval-bound consent controls."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Literal, Mapping, Sequence

ConsentKind = Literal[
    "attestation",
    "privacy_acknowledgement",
    "arbitration",
    "recording_consent",
    "marketing_opt_in",
]


@dataclass(frozen=True)
class ConsentHold:
    """A legal choice which cannot become a write until exact-job approval."""

    field_id: str
    kind: ConsentKind
    required: bool
    options: tuple[str, ...]
    proposed_choice: str | bool | None


_RECORDING = re.compile(r"\b(record(?:ing|ed)?|note[- ]?takers?|transcri(?:be|ption)|interview notes?)\b", re.I)
_MARKETING = re.compile(r"\b(whats\s*app|sms|text messages?|marketing|promotional|job alerts?|receive messages?)\b", re.I)
_ARBITRATION = re.compile(r"\barbitration\b", re.I)
_PRIVACY = re.compile(r"\b(privacy|data (?:processing|protection)|processed in accordance)\b", re.I)
_ATTESTATION = re.compile(
    r"\b(certif(?:y|ication)|attest|acknowledge|i understand|agree|true and (?:correct|complete)|information provided|"
    r"confirm\b.{0,80}\b(?:information|details|answers|statements)\b.{0,40}\b(?:accurate|correct|true|complete))\b",
    re.I,
)
_DECLINES = re.compile(r"\b(no|decline|cannot|do not|don't|opt[ -]?out|not consent)\b", re.I)
_AFFIRMS = re.compile(r"\b(yes|agree|accept|acknowledge|confirm|consent|certify|i do)\b", re.I)


def _matching_option(options: Sequence[str], pattern: re.Pattern[str]) -> str | None:
    matches = [option for option in options if pattern.search(option) and not _DECLINES.search(option)]
    return matches[0] if len(matches) == 1 else None


def classify_consent(
    field_id: str,
    text: str,
    *,
    required: bool,
    options: Sequence[str] = (),
    control_type: str = "",
) -> ConsentHold | None:
    """Return a hold only for a recognized consent or attestation question.

    Ambiguous legal-looking controls remain ordinary ``needs_review`` fields.
    Proposals are exact offered values, except a standalone required checkbox,
    whose affirmative choice is the boolean value ``True``.
    """
    offered = tuple(str(option) for option in options if str(option).strip())
    if re.search(r"\b(password|ssn|social security|bank account|credit card)\b", text, re.I):
        return None
    if control_type not in {"checkbox", "radio"} and not offered:
        return None  # Free-text attestations/signatures require separate review.
    if _RECORDING.search(text):
        kind: ConsentKind = "recording_consent"
    elif _MARKETING.search(text):
        kind = "marketing_opt_in"
    elif _ARBITRATION.search(text):
        kind = "arbitration"
    elif _PRIVACY.search(text):
        kind = "privacy_acknowledgement"
    elif _ATTESTATION.search(text):
        kind = "attestation"
    else:
        return None

    proposed: str | bool | None = None
    if kind == "marketing_opt_in":
        declines = [option for option in offered if _DECLINES.search(option)]
        proposed = declines[0] if len(declines) == 1 else None
        if proposed is None and control_type == "checkbox" and not required:
            proposed = False
    elif kind != "recording_consent" and required:
        proposed = _matching_option(offered, _AFFIRMS)
        if proposed is None and control_type == "checkbox":
            proposed = True
    return ConsentHold(field_id, kind, required, offered, proposed)


def consent_choice_values(plan: Mapping[str, Any], choices: Mapping[str, Any]) -> dict[str, Any]:
    """Validate explicit choices against the exact saved plan, without inferring any.

    Checkbox/radio choices are booleans for each exact field ID. Other held
    controls require one exact offered string. Required controls and radio-group
    exclusivity remain constraints even when the applicant approves a choice.
    """
    known = {str(hold["field_id"]): hold for hold in plan.get("holds", [])}
    if set(choices) != set(known):
        raise ValueError("consent approval must match every held field id exactly")
    fields = {str(field["field_id"]): field for field in plan.get("fields", [])}
    values: dict[str, Any] = {}
    groups: dict[str, list[str]] = {}
    for identifier, hold in known.items():
        field = fields.get(identifier)
        if field is None or field.get("state") != "held_for_approval":
            raise ValueError("consent hold no longer matches its field")
        choice = choices[identifier]
        kind = field.get("control_type")
        if kind in {"checkbox", "radio"}:
            if not isinstance(choice, bool):
                raise ValueError(f"invalid approved consent choice for {identifier}: boolean required")
        elif not isinstance(choice, str) or choice not in hold.get("options", []):
            raise ValueError(f"invalid approved consent choice for {identifier}: exact offered option required")
        group = str(field.get("group_id") or "")
        if group:
            groups.setdefault(group, []).append(identifier)
        elif field.get("required") and kind in {"checkbox", "radio"} and choice is not True:
            raise ValueError("required consent control is unresolved by the approved choice")
        values[identifier] = choice
    for identifiers in groups.values():
        members = [fields[identifier] for identifier in identifiers
                   if fields[identifier].get("control_type") in {"checkbox", "radio"}]
        if not members:
            continue  # Exact offered string choices were validated above.
        checked = sum(values[str(member["field_id"])] is True for member in members)
        if any(member.get("control_type") == "radio" for member in members) and checked > 1:
            raise ValueError("a consent radio group may have only one selected choice")
        if any(member.get("required") or member.get("group_required") for member in members) and not checked:
            raise ValueError("required consent group is unresolved by the approved choices")
    return values
