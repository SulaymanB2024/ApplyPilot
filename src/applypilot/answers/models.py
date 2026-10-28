# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Data contracts for question answering.

This package is licensed under the GNU Affero General Public License v3.0.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import StrEnum
import re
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
    context_key: str = ""

    @property
    def needs_explicit_fact(self) -> bool:
        """Sensitive screening facts never enter generative answering."""
        return self.requires_applicant_fact or bool(re.search(
            r"\b(sponsor\w*|authori[sz]\w*|visa|citizen\w*|gender|race|ethnic\w*|"
            r"hispanic|latin[oa]x?|indigenous|pronouns?|marital|pregnan\w*|"
            r"languages?|fluent\w*|speak|graduat\w*|education|degrees?|"
            r"veteran|disabil\w*|religion|salary|compensation|relocat\w*|criminal|ssn)\b",
            self.text, re.IGNORECASE,
        ))


@dataclass(frozen=True)
class Answer:
    """A proposed or user-approved answer."""

    question_id: str
    question: str
    value: str | tuple[str, ...]
    source: AnswerSource
    status: AnswerStatus
    context_key: str = ""
    choices: tuple[str, ...] = ()
    max_characters: int | None = None

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-compatible representation."""
        data = asdict(self)
        data["source"] = self.source.value
        data["status"] = self.status.value
        if isinstance(self.value, tuple):
            data["value"] = list(self.value)
        return data
