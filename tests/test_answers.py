"""Offline tests for review-gated application answers."""

from __future__ import annotations

import json

import pytest

from applypilot.answers import (
    AnswerBank,
    AnswerService,
    AnswerSource,
    AnswerStatus,
    Question,
    QuestionKind,
)


class FakeLLM:
    def __init__(self) -> None:
        self.calls: list[tuple[list[dict], dict]] = []

    def chat(self, messages: list[dict], **kwargs: object) -> str:
        self.calls.append((messages, kwargs))
        request = json.loads(messages[1]["content"])
        return json.dumps(
            {"answers": [{"id": item["id"], "value": "Concise synthetic answer."} for item in request["questions"]]}
        )


class ChoiceModel:
    def decide(self, question: Question) -> str | None:
        return "Remote" if "Remote" in question.choices else None


def test_saved_answer_normalizes_and_reuses_only_after_approval(tmp_path) -> None:
    bank = AnswerBank(tmp_path / "answers.json")
    fake = FakeLLM()
    service = AnswerService(bank, llm_client=fake)  # type: ignore[arg-type]
    question = Question("one", "Why are you interested in this role?")

    proposed = service.answer([question], job_description="Synthetic role", form_context="Page 1")[0]
    assert proposed.status == AnswerStatus.NEEDS_REVIEW
    assert AnswerBank(tmp_path / "answers.json").lookup("later", question.text) is None

    service.approve(proposed)
    saved = AnswerBank(tmp_path / "answers.json").lookup(
        "later", "  WHY are you interested in this role  ", context_key=proposed.context_key,
    )
    assert saved is not None
    assert saved.status == AnswerStatus.APPROVED
    assert saved.source == AnswerSource.SAVED
    assert saved.value == "Concise synthetic answer."
    assert AnswerBank(tmp_path / "answers.json").lookup("later", question.text, context_key="different-job") is None
    assert (tmp_path / "answers.json").stat().st_mode & 0o777 == 0o600


def test_local_typed_choice_runs_before_llm() -> None:
    fake = FakeLLM()
    service = AnswerService(AnswerBank(), ChoiceModel(), fake)  # type: ignore[arg-type]
    answer = service.answer(
        [Question("location", "Preferred location", QuestionKind.SINGLE_CHOICE, ("Remote", "Office"))],
        job_description="Synthetic role",
        form_context="Preferences",
    )[0]
    assert answer.value == "Remote"
    assert answer.source == AnswerSource.DECISION_MODEL
    assert answer.status == AnswerStatus.NEEDS_REVIEW
    assert not fake.calls


def test_unknowns_are_batched_at_twenty_with_context() -> None:
    fake = FakeLLM()
    service = AnswerService(AnswerBank(), llm_client=fake)  # type: ignore[arg-type]
    questions = [Question(str(index), f"Synthetic question {index}") for index in range(45)]
    answers = service.answer(questions, job_description="Synthetic JD", form_context="Synthetic form")
    assert len(answers) == 45
    assert [len(json.loads(call[0][1]["content"])["questions"]) for call in fake.calls] == [20, 20, 5]
    request = json.loads(fake.calls[0][0][1]["content"])
    assert request["job_description"] == "Synthetic JD"
    assert request["form_context"] == "Synthetic form"
    assert "Do not invent applicant facts" in request["rules"]
    assert all(answer.status == AnswerStatus.NEEDS_REVIEW for answer in answers)


def test_applicant_owned_sensitive_fact_abstains_without_model_call() -> None:
    fake = FakeLLM()
    service = AnswerService(AnswerBank(), llm_client=fake)  # type: ignore[arg-type]
    answers = service.answer(
        [Question("auth", "Will you need sponsorship?", requires_applicant_fact=True)],
        job_description="Synthetic JD",
        form_context="Eligibility",
    )
    assert answers == []
    assert fake.calls == []


def test_character_limit_and_choice_are_enforced() -> None:
    class BadLLM(FakeLLM):
        def chat(self, messages: list[dict], **kwargs: object) -> str:
            return '{"answers":[{"id":"one","value":"too long"}]}'

    service = AnswerService(AnswerBank(), llm_client=BadLLM())  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="character limit"):
        service.answer(
            [Question("one", "Tagline", max_characters=3)],
            job_description="Synthetic JD",
            form_context="Profile",
        )
