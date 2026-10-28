"""Data contracts for question answering.

This package is licensed under the GNU Affero General Public License v3.0.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import StrEnum
from typing import Any


class QuestionKind(StrEnum):
    """Supported application-question control types."""

    TEXT = "text"
    SINGLE_CHOICE = "single_choice"
    MULTIPLE_CHOICE = "multiple_choice"


class AnswerStatus(StrEnum):
    """Whether an answer may be filled without another user decision."""

    APPROVED = "approved"
    NEEDS_REVIEW = "needs_review"


class AnswerSource(StrEnum):
    """Origin of an answer."""

    SAVED = "saved"
    DECISION_MODEL = "decision_model"
    LLM = "llm"


@dataclass(frozen=True)
class Question:
    """One unresolved form question with safe, non-profile context."""

    question_id: str
    text: str
    kind: QuestionKind = QuestionKind.TEXT
    choices: tuple[str, ...] = ()
    max_characters: int | None = None
    requires_applicant_fact: bool = False


@dataclass(frozen=True)
class Answer:
    """A proposed or user-approved answer."""

    question_id: str
    question: str
    value: str | tuple[str, ...]
    source: AnswerSource
    status: AnswerStatus

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-compatible representation."""
        data = asdict(self)
        data["source"] = self.source.value
        data["status"] = self.status.value
        if isinstance(self.value, tuple):
            data["value"] = list(self.value)
        return data
