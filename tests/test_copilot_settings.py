# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Applicant settings remain typed, local, and unable to authorize submission."""
from __future__ import annotations

import json

import pytest
from pydantic import ValidationError
from typer.testing import CliRunner

from applypilot import config
from applypilot.autopilot.cli import autopilot_app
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


def test_optional_skip_preserves_required_fields_and_required_radio_groups(tmp_path):
    settings = CopilotSettings(skip_optional_fields=True)
    settings.save(tmp_path)
    assert CopilotSettings.load(tmp_path).skip_optional_fields is True
    profile = ProfileV2.model_validate({
        "contact": {"full_name": "Morgan Example"}, "links": [{"label": "github", "url": "https://github.com/example"}],
        "sponsorship": {"requires_now": False, "requires_future": False},
    })
    url = "https://jobs.example.test/apply"
    fields = [
        FieldState("name", url, "#name", "input", "text", "Full name", required=True),
        FieldState("github", url, "#github", "input", "url", "GitHub", required=False),
        FieldState("extra", url, "#extra", "textarea", "textarea", "Additional information", required=False),
        *[FieldState("sponsor-" + label, url, "#sponsor-" + label, "input", "radio", label,
                     required=False, group_required=True, group_id="sponsorship", options=("Yes", "No"),
                     section_heading="Will you now or in the future require sponsorship?", option_value=label)
          for label in ("Yes", "No")],
    ]
    plan = FormAssistant(settings=settings).plan(fields, profile, JobContext(url, "Example", "Engineer"))
    assert plan.fields[0].state == "ready"
    assert [(p.state, p.reason, p.value) for p in plan.fields[1:3]] == [
        ("skipped", "optional_field_skipped", None), ("skipped", "optional_field_skipped", None),
    ]
    assert all(p.reason != "optional_field_skipped" for p in plan.fields[3:])
    assert plan.fields[4].state == "ready"


def test_only_explicit_settings_key_can_enable_guarded_submission(tmp_path):
    assert CopilotSettings(auto_submit=True, daily_submit_cap=1).auto_submit is True
    for key in ("submit", "submission_authorized"):
        with pytest.raises(ValidationError):
            CopilotSettings.model_validate({key: True})
        (tmp_path / "copilot-settings.json").write_text(json.dumps({key: True}), encoding="utf-8")
        with pytest.raises(ValidationError):
            CopilotSettings.load(tmp_path)
    assert CopilotSettings().auto_submit is False
    assert CopilotSettings().daily_submit_cap == 0


def test_unlimited_submission_is_an_explicit_cli_choice(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "APP_DIR", tmp_path)
    existing = CopilotSettings(auto_continue=True, daily_submit_cap=12)
    existing.save(tmp_path)
    runner = CliRunner()

    result = runner.invoke(autopilot_app, ["enable", "--daily-cap", "12", "--unlimited"])
    assert result.exit_code == 2
    assert CopilotSettings.load(tmp_path) == existing

    result = runner.invoke(autopilot_app, ["enable", "--unlimited"])
    assert result.exit_code == 0, result.output
    assert CopilotSettings.load(tmp_path) == existing.model_copy(
        update={"auto_submit": True, "daily_submit_cap": "unlimited"}
    )
    status = runner.invoke(autopilot_app, ["status"])
    assert status.exit_code == 0, status.output
    assert json.loads(status.output)["daily_submit_cap"] == "unlimited"

    result = runner.invoke(autopilot_app, ["enable"])
    assert result.exit_code == 0, result.output
    assert CopilotSettings.load(tmp_path).daily_submit_cap == 10
