# SPDX-License-Identifier: AGPL-3.0-only
"""Offline native qualification of the composed executor; run in Linux Cloud."""
import sys

import pytest

from applypilot.answers import AnswerBank
from applypilot.autofill import AutofillEngine, AutofillSettings, FieldStatus
from applypilot.autopilot import fill_guard
from applypilot.copilot.service import FormAssistant, JobContext
from applypilot.copilot.terra import TerraFormAssistant
from applypilot.profile_v2 import ProfileV2
from applypilot.terra_policy import TerraPolicy

pytestmark = pytest.mark.skipif(sys.platform != "linux", reason="native browser qualification runs in Cloud")
JOB = "https://job-boards.greenhouse.io/acme/jobs/123"


@pytest.fixture
def browser():
    from playwright.sync_api import sync_playwright

    with sync_playwright() as runtime:
        instance = runtime.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
        yield instance
        instance.close()


@pytest.fixture
def page(browser):
    context = browser.new_context(service_workers="block")
    result = context.new_page()
    yield result
    context.close()


def mount(page, html, url=JOB):
    posts = []

    def respond(route):
        if route.request.method == "POST":
            posts.append(route.request.url)
        route.fulfill(status=200, content_type="text/html", body=html)

    page.route("**/*", respond)
    page.goto(url)
    return posts


def profile():
    return ProfileV2.model_validate({"contact": {"first_name": "Ada", "last_name": "Lovelace", "email": "ada@example.test"}})


def test_composed_terra_detects_shadow_step_changes_and_verifies_both_pages(page, tmp_path):
    mount(page, """<h1>Application</h1><div id=host></div><script>
      const root=document.querySelector('#host').attachShadow({mode:'open'});
      root.innerHTML='<label for=first>First name</label><input id=first required><button type=button>Next</button>';
      root.querySelector('button').onclick=()=>root.innerHTML='<label for=last>Last name</label><input id=last required>';
    </script>""")
    assistant = TerraFormAssistant(policy=TerraPolicy(), fact_profile=profile().model_dump(mode="json"),
                                   worker_root=tmp_path / "workers", answer_bank=AnswerBank(tmp_path / "answers.json"))
    result = assistant.run(page, profile(), JobContext(JOB, "Acme", "Engineer"),
                           settings=AutofillSettings(dry_run=False, fill_all_pages=True, auto_continue=True))
    assert not result.get("blocked")
    assert len(result["final_audits"]) == 2
    assert all(audit["status"] == "filled" for audit in result["final_audits"])
    assert result["terra"]["completed_calls"] == 0
    assert result["submission_authorized"] is False


def test_composed_path_stops_a_different_requisition_before_writing(page, tmp_path):
    mount(page, """<label for=first>First name</label><input id=first required>
      <button type=button onclick="location.href='/acme/jobs/124'">Next</button>""")
    assistant = FormAssistant(answer_bank=AnswerBank(tmp_path / "answers.json"))
    result = assistant.run(page, profile(), JobContext(JOB, "Acme", "Engineer"),
                           settings=AutofillSettings(dry_run=False, fill_all_pages=True, auto_continue=True))
    assert result["blocked"] == "application_scope_changed_requires_review"
    assert page.locator("#first").input_value() == ""


def test_search_only_is_not_an_application(page, tmp_path):
    mount(page, '<label for=search>Search</label><input id=search type=search>')
    result = FormAssistant(answer_bank=AnswerBank(tmp_path / "answers.json")).run(
        page, profile(), JobContext(JOB, "Acme", "Engineer"), settings=AutofillSettings(dry_run=False))
    assert result["blocked"] == "no_application_fields_observed"
    assert result["actions"] == [] and result["final_audits"] == []


@pytest.mark.parametrize("attribute,value", [
    ("formaction", "https://auth.example.test/jobs/123/submit"), ("formmethod", "get"), ("formtarget", "_blank"),
])
def test_account_submitter_cannot_override_the_bound_form_after_permission(page, attribute, value):
    posts = mount(page, """<form id=login method=post action=/accounts/login>
      <label>Email<input name=email value=ada@example.test></label>
      <label>Password<input name=password type=password value=test-only></label>
      <button id=go type=submit>Sign in</button></form>""", "https://auth.example.test/accounts/login")
    with fill_guard.account_action(page, form_selector="#login", target_url=page.url, action="sign_in"):
        page.evaluate("([name,value])=>{const button=document.querySelector('#go');button.setAttribute(name,value);document.querySelector('#login').requestSubmit(button)}", [attribute, value])
    assert posts == []
    assert fill_guard.blocked_attempts(page) == 1


@pytest.mark.parametrize("mask,expected_status", [("MM/DD/YYYY", FieldStatus.FILLED), ("", FieldStatus.FAILED), ("DD/MM/YYYY", FieldStatus.FAILED)])
def test_formatted_date_requires_observed_widget_mask_and_native_readback(page, mask, expected_status):
    mount(page, f"""<label for=start>Start date</label><input id=start data-date-format="{mask}" placeholder="Pick a date">
      <script>document.querySelector('#start').addEventListener('input',e=>e.target.value='05/04/2027')</script>""")
    engine = AutofillEngine(page, AutofillSettings(dry_run=False))
    field = engine.discover()[0]
    result = engine._write(field, "May 4, 2027")
    assert result.status == expected_status
    if expected_status == FieldStatus.FILLED:
        current = engine.discover()[0]
        assert engine.verify(current, "May 4, 2027").status == FieldStatus.FILLED


def test_repeated_history_binds_each_observed_row_to_its_record(page, tmp_path):
    mount(page, """<div data-automation-id=educationSection>
      <div data-automation-id=education-0><label for=s0>School</label><input id=s0 required></div>
      <div data-automation-id=education-1><label for=s1>School</label><input id=s1 required></div></div>""",
          "https://acme.wd5.myworkdayjobs.com/en-US/Careers/job/Austin/Engineer_JR123")
    value = profile().model_copy(update={"education": ProfileV2.model_validate({"education": [
        {"institution": "First University"}, {"institution": "Second University"},
    ]}).education})
    result = FormAssistant(answer_bank=AnswerBank(tmp_path / "answers.json")).run(
        page, value, JobContext(page.url, "Acme", "Engineer"), settings=AutofillSettings(dry_run=False))
    assert not result.get("blocked")
    assert page.locator("#s0").input_value() == "First University"
    assert page.locator("#s1").input_value() == "Second University"
