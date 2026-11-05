# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Conservative classification of approval-bound consent controls."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal, Sequence

ConsentKind = Literal[
    "unscoped_consent",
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
_MARKETING = re.compile(r"\b(whats\s*app|sms|text messages?|marketing|promotional|job alerts?|receive messages?|"
                        r"contact me about (?:future|other|new) (?:job )?opportunit\w*|future (?:job )?opportunities)\b", re.I)
_ARBITRATION = re.compile(r"\barbitration\b", re.I)
_PRIVACY = re.compile(r"\b(privacy|data (?:processing|protection)|processed in accordance)\b", re.I)
_ATTESTATION = re.compile(r"\b(certif(?:y|ication)|attest|acknowledge|i understand|agree|true and (?:correct|complete)|information provided)\b", re.I)
_BARE_ASSENT = re.compile(r"(?:i )?(?:agree|accept|consent|acknowledge|certify|attest|understand)[.!:]?", re.I)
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

    Bare assent requires exact-job review without a proposed choice. Other
    ambiguous legal-looking controls remain ordinary ``needs_review`` fields.
    Proposals are exact offered values, except a standalone required checkbox,
    whose affirmative choice is the boolean value ``True``.
    """
    offered = tuple(str(option) for option in options if str(option).strip())
    # A checkbox can say only "I agree" while its separate terms authorize
    # unrelated contact or data use. No standing decision covers bare assent.
    if _BARE_ASSENT.fullmatch(" ".join(text.split())):
        return ConsentHold(field_id, "unscoped_consent", required, offered, None)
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
