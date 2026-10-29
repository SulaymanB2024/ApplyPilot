# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Offline coverage for review-gated AI answer batching."""

from __future__ import annotations

import json

from applypilot.answers import AnswerBank, AnswerService
from applypilot.answers.ai_batch import UnresolvedQuestion, suggest_answers
from applypilot.autofill import FieldState
from applypilot.copilot.service import FormAssistant, JobContext
from applypilot.profile_v2 import ProfileV2


class FakeLLM:
    model = "fake-offline-model"

    def __init__(self, responses: list[str] | None = None) -> None:
        self.calls: list[list[dict[str, str]]] = []
        self.responses = list(responses or [])

    def chat(self, messages: list[dict[str, str]], **_kwargs: object) -> str:
        self.calls.append(messages)
        if self.responses:
            return self.responses.pop(0)
        request = json.loads(messages[1]["content"])
        return json.dumps({"answers": [
            {"id": item["id"], "value": item["options"][0] if item["options"] else "Synthetic answer"}
            for item in request["questions"]
        ]})


def test_batches_45_questions_into_three_calls_with_job_and_form_context() -> None:
    client = FakeLLM()
    questions = [UnresolvedQuestion(str(index), f"Question {index}", section="Preferences", form_context="Page 2") for index in range(45)]
    answers = suggest_answers(
        questions, employer="Example Corp", title="Engineer", description="Build tools",
        llm_client=client,
    )
    assert len(answers) == 45
    assert [len(json.loads(call[1]["content"])["questions"]) for call in client.calls] == [20, 20, 5]
    request = json.loads(client.calls[0][1]["content"])
    assert request["job"] == {"employer": "Example Corp", "title": "Engineer", "description": "Build tools"}
    assert request["questions"][0]["section"] == "Preferences"
    assert request["questions"][0]["form_context"] == "Page 2"
    assert answers[0].model == "fake-offline-model"
    assert len(answers[0].prompt_hash) == 64


def test_invalid_option_and_overlong_text_are_discarded() -> None:
    client = FakeLLM([json.dumps({"answers": [
        {"id": "choice", "value": "Hybrid"},
        {"id": "text", "value": "too long"},
    ]})])
    answers = suggest_answers([
        UnresolvedQuestion("choice", "Work style", ("Remote", "Office")),
        UnresolvedQuestion("text", "Three-letter tag", maxlength=3),
    ], employer="Example", title="Engineer", description="", llm_client=client)
    assert answers == []


def test_abstention_is_not_a_suggestion_and_malformed_output_retries_once() -> None:
    client = FakeLLM(["not json", '{"answers":[{"id":"one","value":"not enough information"}]}'])
    assert suggest_answers(
        [UnresolvedQuestion("one", "Preferred editor?")], employer="Example",
        title="Engineer", description="", llm_client=client,
    ) == []
    assert len(client.calls) == 2


def test_sensitive_consent_citizenship_password_and_ids_never_reach_model() -> None:
    client = FakeLLM()
    questions = [UnresolvedQuestion(str(index), label) for index, label in enumerate((
        "What is your gender?", "I agree to the privacy terms", "Are you a citizen?",
        "Choose a password", "Enter your Social Security number", "Government ID",
    ))]
    assert suggest_answers(questions, employer="Example", title="Engineer", description="", llm_client=client) == []
    assert client.calls == []


def _choice_plan() -> tuple[FormAssistant, object, FakeLLM]:
    client = FakeLLM()
    assistant = FormAssistant()
    job = JobContext("https://jobs.example.test/roles/1", "Example", "Engineer", description="Tools")
    field = FieldState("style", job.url, "#style", "select", "select", "Preferred work style", True, ("Remote", "Office"))
    plan = assistant.plan([field], ProfileV2(), job)
    return assistant, plan, client


def test_suggestions_never_become_ready_by_default() -> None:
    assistant, plan, client = _choice_plan()
    result = assistant.suggest(plan, AnswerService(AnswerBank(), llm_client=client))
    field = result.fields[0]
    assert field.state == "needs_review"
    assert field.value is None
    assert field.suggested_value["value"] == "Remote"
    assert field.suggested_value["state"] == "needs_review"


def test_best_effort_flags_and_job_dict_never_confirm_a_model_guess() -> None:
    assistant, plan, client = _choice_plan()
    service = AnswerService(AnswerBank(), llm_client=client)
    approval = {"approved": True, "job_url": plan.job.url}
    assert assistant.suggest(plan, service, best_effort_ai_answers=True,
                             approval_binding=approval, dry_run=True).fields[0].state == "needs_review"
    assert assistant.suggest(plan, service, best_effort_ai_answers=True,
                             approval_binding={"approved": True, "job_url": "https://jobs.example.test/other"},
                             dry_run=False).fields[0].state == "needs_review"
    proposal = assistant.suggest(plan, service, best_effort_ai_answers=True,
                              approval_binding=approval, dry_run=False).fields[0]
    assert proposal.state == "needs_review" and proposal.value is None
    assert proposal.suggested_value["value"] == "Remote"
