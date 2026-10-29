# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Account hand-off classification and secret-field safety tests."""
from __future__ import annotations

from pathlib import Path

import pytest

from applypilot.autofill.account_gate import detect_account_gate
from applypilot.autofill.engine import AutofillEngine
from applypilot.autofill.models import FieldState
from applypilot.copilot.review_queue import build_review_queue, render_html
from applypilot.copilot.service import FormAssistant, JobContext
from applypilot.profile_v2 import ProfileV2


def _field(label: str, *, kind: str = "text", heading: str = "") -> FieldState:
    return FieldState(label.casefold().replace(" ", "-"), "https://nvidia.wd5.myworkdayjobs.com/job",
                      "#field", "input", kind, label, section_heading=heading)


def test_classifies_workday_style_sign_in_and_create_account() -> None:
    assert detect_account_gate([_field("Password", kind="password", heading="Sign In")])["gate"] == "sign_in"
    assert detect_account_gate([_field("Email", heading="Create an Account")])["gate"] == "create_account"


def test_classifies_email_verification_and_mfa() -> None:
    assert detect_account_gate([_field("Email verification code", heading="Verify your email")])["gate"] == "verify_email"
    assert detect_account_gate([_field("Authenticator code", heading="Multi-factor authentication")])["gate"] == "mfa"


def test_guest_apply_is_reported_but_not_activated() -> None:
    result = detect_account_gate([
        _field("Password", kind="password", heading="Sign In"),
        _field("Apply without an account"),
    ])
    assert result == {"gate": "sign_in", "host": "nvidia.wd5.myworkdayjobs.com", "guest_option": True,
                      "resume_hint": "sign in yourself, then re-scan"}


def test_password_and_challenge_responses_are_absent_from_plan() -> None:
    fields = [_field("Password", kind="password"), _field("Email verification code"), _field("Legal name")]
    plan = FormAssistant().plan(fields, ProfileV2(), JobContext("https://example.test/job", "Example", "Engineer"))
    assert [field.label for field in plan.fields] == ["Legal name"]
    assert "password" not in str(plan.to_dict()).casefold()
    assert "verification code" not in str(plan.to_dict()).casefold()


@pytest.fixture()
def browser_page():
    pytest.importorskip("playwright.sync_api")
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.route("**/*", lambda route: route.abort())
        yield page
        browser.close()


def test_unrelated_candidate_login_widget_does_not_gate_application(browser_page) -> None:
    fixture = Path(__file__).parent / "fixtures/forms/account_widget_beside_application.html"
    browser_page.set_content(fixture.read_text())
    fields = AutofillEngine(browser_page).discover()

    assert [field.label for field in fields] == ["", "Full name"]
    assert detect_account_gate(browser_page, fields) is None


def test_queue_displays_account_host_and_guest_hint() -> None:
    plan = {"job": {"url": "https://nvidia.wd5.myworkdayjobs.com/job", "employer": "NVIDIA", "title": "Engineer"},
            "fields": [], "account_gate": {"gate": "sign_in", "host": "nvidia.wd5.myworkdayjobs.com",
                                             "guest_option": True, "resume_hint": "sign in yourself, then re-scan"}}
    queue = build_review_queue([{"candidate_id": "nvidia"}], {"nvidia": plan}, run_id="run")
    job = queue["jobs"][0]
    assert job["gates"] == ["account required at nvidia.wd5.myworkdayjobs.com; guest option available (open it yourself)"]
    page = render_html(queue)
    assert "account required at nvidia.wd5.myworkdayjobs.com" in page
    assert "open it yourself" in page
    assert "<button" not in page


class _Frame:
    def __init__(self) -> None:
        self.gated = True

    def evaluate(self, _script, _selectors):
        if self.gated:
            return {"headings": ["Sign In"], "controls": [],
                    "inputs": [{"type": "password", "words": "password"}]}
        return {"headings": [], "controls": [], "inputs": []}


class _Page:
    url = "https://nvidia.wd5.myworkdayjobs.com/job"

    def __init__(self) -> None:
        self.frames = [_Frame()]


def test_next_run_rescans_after_gate_disappears(monkeypatch) -> None:
    page = _Page()
    first = FormAssistant().run(page, ProfileV2(), JobContext(page.url, "NVIDIA", "Engineer"))
    assert first["gate"] == "sign_in"
    assert first["blocked"] == "account_gate_requires_specific_job_review"

    class EmptyEngine:
        discovery_errors = []

        def __init__(self, _page, _settings):
            pass

        def discover(self):
            return []

    page.frames[0].gated = False
    monkeypatch.setattr("applypilot.copilot.service.AutofillEngine", EmptyEngine)
    second = FormAssistant().run(page, ProfileV2(), JobContext(page.url, "NVIDIA", "Engineer"))
    assert "gate" not in second
    assert second["blocked"] == "no_application_fields_observed"


def test_a_frame_held_for_a_challenge_reports_the_challenge_not_an_empty_form(monkeypatch) -> None:
    page = _Page()
    page.frames[0].gated = False

    class ChallengedEngine:
        discovery_errors = ["challenge requires user action at jobs.example.test"]
        discovery_gates = ["challenge_requires_user_action"]

        def __init__(self, _page, _settings):
            pass

        def discover(self):
            return []  # the adapter skipped the only frame: it shows a CAPTCHA

    monkeypatch.setattr("applypilot.copilot.service.AutofillEngine", ChallengedEngine)
    result = FormAssistant().run(page, ProfileV2(), JobContext(page.url, "Example", "Engineer"))
    assert result["blocked"] == "challenge_requires_user_action"  # the runner logs it as captcha_skipped
    assert result["discovery_errors"] == ["challenge requires user action at jobs.example.test"]
