# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Decision-first, review-gated application question answering.

This package is licensed under the GNU Affero General Public License v3.0.
"""

from __future__ import annotations

import json
import hashlib
from dataclasses import replace
from collections.abc import Sequence
from typing import Protocol

from applypilot.llm import LLMClient, get_client
from applypilot.model_routing import ModelRoute

from .bank import AnswerBank
from .models import Answer, AnswerSource, AnswerStatus, Question, QuestionKind

MAX_BATCH_SIZE = 20
TEXT_RULES = (
    "Use a concise, professional, direct tone. Answer only the question. "
    "Do not invent applicant facts, authorization, sponsorship, demographic, disability, "
    "veteran, or EEO information. Respect max_characters when provided."
)

ANSWER_ROUTE = ModelRoute(
    task_class="application_question_answering",
    surface="configured_llm",
    requested_model="configured_provider_model",
    requested_effort="",
    routing_reason="bounded unknown-question batches after saved and local decisions",
)


class DecisionModel(Protocol):
    """Local typed-choice decision interface.

    Implementations return only a choice (or choices) explicitly present on the
    question, or ``None`` when evidence is insufficient.
    """

    def decide(self, question: Question) -> str | tuple[str, ...] | None:
        """Resolve a typed choice or abstain."""


class AnswerService:
    """Resolve saved answers, local typed choices, then bounded LLM batches."""

    def __init__(
        self,
        bank: AnswerBank,
        decision_model: DecisionModel | None = None,
        llm_client: LLMClient | None = None,
    ) -> None:
        self.bank = bank
        self.decision_model = decision_model
        self._llm_client = llm_client

    def answer(
        self,
        questions: Sequence[Question],
        *,
        job_description: str,
        form_context: str,
    ) -> list[Answer]:
        """Propose answers without approving or persisting any generated value."""
        binding = hashlib.sha256(json.dumps([job_description, form_context]).encode()).hexdigest()
        questions = [replace(q, context_key=q.context_key or hashlib.sha256((binding + ":" + q.question_id).encode()).hexdigest()) for q in questions]
        if len({q.question_id for q in questions}) != len(questions):
            raise ValueError("question IDs must be unique")
        resolved: dict[str, Answer] = {}
        unknown: list[Question] = []
        for question in questions:
            saved = self.bank.lookup(
                question.question_id, question.text, context_key=question.context_key,
                choices=question.choices, max_characters=question.max_characters,
            )
            if saved is not None:
                resolved[question.question_id] = saved
                continue
            if question.needs_explicit_fact:
                continue
            decision = self._local_decision(question)
            if decision is not None:
                resolved[question.question_id] = Answer(
                    question.question_id,
                    question.text,
                    decision,
                    AnswerSource.DECISION_MODEL,
                    AnswerStatus.NEEDS_REVIEW,
                    context_key=question.context_key, choices=question.choices,
                    max_characters=question.max_characters,
                )
            else:
                unknown.append(question)

        for offset in range(0, len(unknown), MAX_BATCH_SIZE):
            batch = unknown[offset : offset + MAX_BATCH_SIZE]
            for answer in self._ask_llm(batch, job_description, form_context):
                resolved[answer.question_id] = answer
        return [resolved[q.question_id] for q in questions if q.question_id in resolved]

    def approve(self, answer: Answer) -> Answer:
        """Record explicit user approval, enabling future reuse."""
        return self.bank.approve(answer)

    def _local_decision(self, question: Question) -> str | tuple[str, ...] | None:
        if self.decision_model is None or question.kind == QuestionKind.TEXT:
            return None
        decision = self.decision_model.decide(question)
        if decision is None:
            return None
        selected = (decision,) if isinstance(decision, str) else decision
        if not selected or any(item not in question.choices for item in selected):
            raise ValueError(f"decision model returned an invalid choice for {question.question_id}")
        if question.kind == QuestionKind.SINGLE_CHOICE and len(selected) != 1:
            raise ValueError(f"decision model returned multiple single-choice values for {question.question_id}")
        return selected[0] if question.kind == QuestionKind.SINGLE_CHOICE else tuple(selected)

    def _ask_llm(self, questions: Sequence[Question], job_description: str, form_context: str) -> list[Answer]:
        if not questions:
            return []
        request = {
            "route": ANSWER_ROUTE.to_dict(),
            "rules": TEXT_RULES,
            "job_description": job_description,
            "form_context": form_context,
            "questions": [
                {
                    "id": q.question_id,
                    "question": q.text,
                    "kind": q.kind.value,
                    "choices": list(q.choices),
                    "max_characters": q.max_characters,
                }
                for q in questions
            ],
        }
        client = self._llm_client or get_client()
        raw = client.chat(
            [
                {
                    "role": "system",
                    "content": (
                        'Return JSON only as {"answers":[{"id":...,"value":...}]}. '
                        "Omit any answer requiring unknown applicant facts."
                    ),
                },
                {"role": "user", "content": json.dumps(request, ensure_ascii=False)},
            ],
            temperature=0.0,
            max_tokens=4096,
        )
        return self._parse_llm_answers(raw, questions)

    @staticmethod
    def _parse_llm_answers(raw: str, questions: Sequence[Question]) -> list[Answer]:
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError("LLM answer response was not valid JSON") from exc
        items = payload.get("answers") if isinstance(payload, dict) else None
        if not isinstance(items, list):
            raise ValueError("LLM answer response must contain an answers list")
        expected = {question.question_id: question for question in questions}
        answers: list[Answer] = []
        seen: set[str] = set()
        for item in items:
            if not isinstance(item, dict) or not isinstance(item.get("id"), str):
                raise ValueError("LLM answer item is malformed")
            question_id = item["id"]
            if question_id in seen or question_id not in expected:
                raise ValueError("LLM returned a duplicate or unknown question id")
            question = expected[question_id]
            value = item.get("value")
            if question.kind == QuestionKind.MULTIPLE_CHOICE:
                if not isinstance(value, list) or not value or any(not isinstance(v, str) for v in value):
                    raise ValueError("multiple-choice answers must be non-empty string arrays")
                value = tuple(dict.fromkeys(v.strip() for v in value))
            elif not isinstance(value, str) or not value.strip():
                raise ValueError("LLM answer values must be non-empty strings")
            else:
                value = value.strip()
            selected = (value,) if isinstance(value, str) else value
            if question.kind != QuestionKind.TEXT and any(v not in question.choices for v in selected):
                raise ValueError("LLM returned a value outside the offered choices")
            if question.max_characters is not None and any(len(v) > question.max_characters for v in selected):
                raise ValueError("LLM answer exceeds the form character limit")
            seen.add(question_id)
            answers.append(
                Answer(
                    question_id,
                    question.text,
                    value,
                    AnswerSource.LLM,
                    AnswerStatus.NEEDS_REVIEW,
                    context_key=question.context_key, choices=question.choices,
                    max_characters=question.max_characters,
                )
            )
        return answers
