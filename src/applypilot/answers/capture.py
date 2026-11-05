# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Review-first capture of answers changed in the applicant's browser.

Capture is deliberately split into two operations.  :func:`capture_proposals`
only describes possible updates; :func:`apply_proposal` is the explicit
applicant action which changes an answer bank or profile object.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any, Iterable, Mapping

from applypilot.profile_v2 import ProfileV2

from .bank import AnswerBank
from .models import Answer, AnswerSource, AnswerStatus


class CaptureKind(StrEnum):
    """How the applicant's final answer differs from the form plan."""

    CORRECTED = "corrected"
    ANSWERED = "answered"
    CLEARED = "cleared"


class CaptureTarget(StrEnum):
    """The store that an approved proposal will update."""

    ANSWER_BANK = "answer_bank"
    PROFILE = "profile"


@dataclass(frozen=True)
class CaptureProposal:
    """A pending, non-persistent suggestion shown with Update / Not now."""

    field_id: str
    question: str
    value: Any
    previous_value: Any
    kind: CaptureKind
    target: CaptureTarget
    context_key: str = ""
    profile_path: str = ""
    choices: tuple[str, ...] = ()
    sensitive: bool = False


_SENSITIVE_SLOTS = {"consent", "eeo", "legal", "sensitive"}
_RECURRING_PREFIXES = (
    "screening.", "contact.", "work_authorization.", "sponsorship.",
    "relocation.", "start_date.", "salary.",
)


def _get(item: Any, name: str, default: Any = None) -> Any:
    if isinstance(item, Mapping):
        return item.get(name, default)
    return getattr(item, name, default)


def _clean(value: Any) -> Any:
    if isinstance(value, str):
        return " ".join(value.split())
    if isinstance(value, list):
        return tuple(value)
    return value


def _empty(value: Any) -> bool:
    return value is None or value == "" or value == () or value == []


def _action_field_id(action: Any) -> str:
    field = _get(action, "field")
    return str(_get(field, "field_id", _get(action, "field_id", "")))


def _observed(action: Any) -> Any:
    # Companion result packets use final_readback while FieldAction uses observed.
    readback = _get(action, "final_readback")
    if isinstance(readback, Mapping):
        for key in ("selected_label", "value", "checked"):
            if key in readback and readback[key] is not None:
                return readback[key]
    return _get(action, "observed")


def _last_session_value(history: list[Any]) -> Any:
    """Return the last meaningful value, ignoring transient blank readbacks."""
    values = [_clean(_observed(action)) for action in history]
    nonempty = [value for value in values if not _empty(value)]
    return nonempty[-1] if nonempty else (values[-1] if values else None)


def _is_sensitive(field: Any) -> bool:
    text = " ".join((str(_get(field, "slot", "")), str(_get(field, "reason", "")),
                     str(_get(field, "label", "")))).casefold()
    return (_get(field, "state") == "held_for_approval" or
            any(token in text for token in (
                "consent", "attest", "gender", "race", "ethnic", "veteran",
                "disabil", "religion", "sexual", "citizen", "sensitive",
            )))


def _profile_path(field: Any, sensitive: bool) -> str:
    slot = str(_get(field, "slot", ""))
    if sensitive or slot == "unknown" or not slot.startswith(_RECURRING_PREFIXES):
        return ""
    return slot


def capture_proposals(plan: Any, actions: Iterable[Any]) -> tuple[CaptureProposal, ...]:
    """Compare a plan with session readbacks and return up to three proposals.

    Repeated readbacks are accepted so a companion can sample while the
    applicant edits. Blank intermediate samples never erase the last non-blank
    answer. This function has no persistence side effects.
    """
    histories: dict[str, list[Any]] = {}
    for action in actions:
        histories.setdefault(_action_field_id(action), []).append(action)

    proposals: list[tuple[int, int, CaptureProposal]] = []
    for index, field in enumerate(_get(plan, "fields", ())):
        field_id = str(_get(field, "field_id", ""))
        history = histories.get(field_id, [])
        if not history:
            continue
        planned = _clean(_get(field, "value"))
        final = _last_session_value(history)
        if final == planned or (_empty(final) and _empty(planned)):
            continue
        state = str(_get(field, "state", ""))
        if _empty(final):
            kind = CaptureKind.CLEARED
        elif _empty(planned) or state == "needs_review":
            kind = CaptureKind.ANSWERED
        else:
            kind = CaptureKind.CORRECTED
        sensitive = _is_sensitive(field)
        profile_path = _profile_path(field, sensitive)
        target = CaptureTarget.PROFILE if profile_path else CaptureTarget.ANSWER_BANK
        context_key = str(_get(field, "answer_context_key", ""))
        proposal = CaptureProposal(
            field_id=field_id, question=str(_get(field, "label", field_id)),
            value=final, previous_value=planned, kind=kind, target=target,
            context_key=context_key, profile_path=profile_path,
            choices=tuple(_get(field, "options", ()) or ()), sensitive=sensitive,
        )
        # Stable ordering: reusable profile facts, then recurring exact questions,
        # then page-specific questions. Preserve form order within a tier.
        recurring = str(_get(field, "slot", "")).startswith(_RECURRING_PREFIXES)
        rank = 0 if target is CaptureTarget.PROFILE else 1 if recurring else 2
        proposals.append((rank, index, proposal))
    proposals.sort(key=lambda item: (item[0], item[1]))
    return tuple(item[2] for item in proposals[:3])


def apply_proposal(
    proposal: CaptureProposal, *, answer_bank: AnswerBank | None = None,
    profile: ProfileV2 | None = None,
) -> ProfileV2 | Answer:
    """Apply one proposal after the applicant explicitly chooses ``Update``."""
    if proposal.target is CaptureTarget.ANSWER_BANK:
        if answer_bank is None:
            raise ValueError("answer_bank is required for an exact-context proposal")
        value = proposal.value
        if not isinstance(value, (str, tuple)):
            value = str(value)
        return answer_bank.approve(Answer(
            question_id=proposal.field_id, question=proposal.question, value=value,
            source=AnswerSource.SAVED, status=AnswerStatus.APPROVED,
            context_key=proposal.context_key, choices=proposal.choices,
        ))
    if profile is None:
        raise ValueError("profile is required for a profile proposal")
    if not proposal.profile_path or proposal.sensitive:
        raise ValueError("sensitive answers cannot be generalized into the profile")
    updated = profile.model_copy(deep=True)
    owner: Any = updated
    parts = proposal.profile_path.split(".")
    for part in parts[:-1]:
        owner = getattr(owner, part)
    current = getattr(owner, parts[-1])
    value = proposal.value
    if isinstance(current, list) and not isinstance(value, list):
        value = list(value) if isinstance(value, tuple) else [value]
    setattr(owner, parts[-1], value)
    return ProfileV2.model_validate(updated.model_dump())
