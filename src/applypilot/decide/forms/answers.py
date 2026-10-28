"""Truthful, profile-driven answers for common screening questions."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any, Mapping

from .classifier import FieldClassifier, FieldControl


class AnswerState(StrEnum):
    """Outcome of deciding whether a screening field can be filled."""

    FILLED = "filled"
    NEEDS_REVIEW = "needs_review"


@dataclass(frozen=True)
class AnswerDecision:
    """A value only when supported by an explicit applicant profile fact."""

    state: AnswerState
    slot: str
    value: str | None
    confidence: float
    reason: str


_PROFILE_PATHS: dict[str, tuple[tuple[str, ...], ...]] = {
    "screening.work_authorization": (("work_authorization", "authorized"), ("authorization", "work_authorized")),
    "screening.sponsorship": (
        ("work_authorization", "requires_sponsorship"),
        ("authorization", "requires_sponsorship"),
    ),
    "screening.relocation": (("preferences", "willing_to_relocate"),),
    "screening.start_date": (("availability", "start_date"),),
    "screening.salary_expectations": (("compensation", "salary_expectation"), ("compensation", "salary_range")),
    "education.graduation_date": (("education", "graduation_date"),),
}


def _lookup(profile: Mapping[str, Any], paths: tuple[tuple[str, ...], ...]) -> Any:
    for path in paths:
        value: Any = profile
        for part in path:
            if not isinstance(value, Mapping) or part not in value:
                break
            value = value[part]
        else:
            if value is not None and value != "":
                return value
    return None


def _render(value: Any) -> str | None:
    if isinstance(value, bool):
        return "Yes" if value else "No"
    if isinstance(value, (str, int, float)) and not isinstance(value, bool):
        return str(value)
    if isinstance(value, (list, tuple)) and len(value) == 2:
        return f"{value[0]}–{value[1]}"
    return None


def answer_screening_question(
    control: FieldControl,
    profile: Mapping[str, Any],
    *,
    classifier: FieldClassifier | None = None,
) -> AnswerDecision:
    """Answer a supported question or abstain; never infer authorization or EEO facts."""
    prediction = (classifier or FieldClassifier()).classify(control)
    if prediction.slot not in _PROFILE_PATHS:
        return AnswerDecision(
            AnswerState.NEEDS_REVIEW,
            prediction.slot,
            None,
            prediction.confidence,
            "new, unsupported, or low-confidence question",
        )
    value = _lookup(profile, _PROFILE_PATHS[prediction.slot])
    rendered = _render(value)
    if rendered is None:
        return AnswerDecision(
            AnswerState.NEEDS_REVIEW,
            prediction.slot,
            None,
            prediction.confidence,
            "explicit profile fact is missing or not a supported scalar/range",
        )
    return AnswerDecision(
        AnswerState.FILLED,
        prediction.slot,
        rendered,
        prediction.confidence,
        "explicit profile fact",
    )
