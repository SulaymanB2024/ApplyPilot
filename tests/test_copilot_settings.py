# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Applicant settings remain typed, local, and unable to authorize submission."""
from __future__ import annotations

import json

import pytest
from pydantic import ValidationError

from applypilot.autofill import FieldState
from applypilot.copilot import CopilotSettings, FormAssistant, JobContext
from applypilot.profile_v2 import ProfileV2


def test_settings_defaults_and_round_trip(tmp_path):
    defaults = CopilotSettings.load(tmp_path)
    assert defaults == CopilotSettings()
    assert defaults.continuous_fill is False
    assert defaults.auto_continue is False
    assert defaults.hide_drafts is False
    assert defaults.best_effort_ai_answers is False
    assert defaults.use_application_email is False
    assert defaults.application_email == ""
    assert defaults.resume_filename_style == "profile"
    assert defaults.excluded_categories == frozenset()
    assert defaults.excluded_fields == frozenset()

    configured = CopilotSettings(
        continuous_fill=True,
        auto_continue=True,
        resume_filename_style="original",
        excluded_categories=frozenset({"links", "eeo"}),
        excluded_fields=frozenset({"question:portfolio"}),
    )
    path = configured.save(tmp_path)
    assert path.name == "copilot-settings.json"
    assert path.stat().st_mode & 0o777 == 0o600
    assert CopilotSettings.load(tmp_path) == configured


def test_plan_honours_category_and_exact_field_exclusions():
    profile = ProfileV2.model_validate({
        "contact": {"full_name": "Morgan Example", "email": "morgan@example.test"},
        "links": [{"label": "github", "url": "https://github.com/morgan-example"}],
    })
    fields = [
        FieldState("name", "https://jobs.example.test/apply", "#name", "input", "text", "Full name", stable_key="question:name"),
        FieldState("github", "https://jobs.example.test/apply", "#github", "input", "url", "GitHub", stable_key="question:github"),
        FieldState("email", "https://jobs.example.test/apply", "#email", "input", "email", "Email", stable_key="question:email"),
    ]
    settings = CopilotSettings(
        excluded_categories=frozenset({"links"}),
        excluded_fields=frozenset({"question:email"}),
    )
    plan = FormAssistant(settings=settings).plan(
        fields, profile, JobContext("https://jobs.example.test/apply", "Example", "Engineer"),
    )
    assert plan.fields[0].state == "ready"
    assert [(item.state, item.reason) for item in plan.fields[1:]] == [
        ("skipped", "excluded_by_settings"),
        ("skipped", "excluded_by_settings"),
    ]


def test_application_email_override_is_explicit():
    profile = ProfileV2.model_validate({"contact": {"email": "morgan@example.test"}})
    field = FieldState("email", "https://jobs.example.test/apply", "#email", "input", "email", "Email")
    job = JobContext("https://jobs.example.test/apply", "Example", "Engineer")
    assert FormAssistant().plan([field], profile, job).fields[0].value == "morgan@example.test"
    settings = CopilotSettings(use_application_email=True, application_email="jobs@morgan.example.test")
    assert FormAssistant(settings=settings).plan([field], profile, job).fields[0].value == "jobs@morgan.example.test"


def test_authorization_exclusion_covers_scoped_slots_and_common_wording():
    profile = ProfileV2(work_authorization={"authorized": True, "countries": ["US"]},
                        sponsorship={"requires_now": False, "requires_future": False},
                        screening={"citizenships": ["United States"]})
    job = JobContext("https://jobs.example.test/apply", "Example", "Engineer")
    questions = ["Are you authorized to work lawfully in the US?",
                 "Will you now or in the future require sponsorship for employment visa status?",
                 "Are you a US citizen?"]
    fields = [FieldState(str(index), job.url, "#f"+str(index), "select", "select-one", label, options=("Yes", "No"))
              for index, label in enumerate(questions)]
    assert all(field.state == "ready" for field in FormAssistant().plan(fields, profile, job).fields)
    assistant = FormAssistant(settings=CopilotSettings(excluded_categories=["work_authorization"]))
    assert all(field.state == "skipped" and field.reason == "excluded_by_settings"
               for field in assistant.plan(fields, profile, job).fields)


def test_no_settings_key_can_enable_submission(tmp_path):
    for key in ("auto_submit", "submit", "submission_authorized"):
        with pytest.raises(ValidationError):
            CopilotSettings.model_validate({key: True})
        (tmp_path / "copilot-settings.json").write_text(json.dumps({key: True}), encoding="utf-8")
        with pytest.raises(ValidationError):
            CopilotSettings.load(tmp_path)
    assert all("submit" not in key for key in CopilotSettings.model_fields)
