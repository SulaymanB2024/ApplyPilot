# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""A matching readback must also satisfy the native control's constraints."""

from pathlib import Path

import pytest

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldStatus
from applypilot.copilot import CopilotSettings, FormAssistant, JobContext
from applypilot.profile_v2 import ProfileV2


@pytest.fixture
def page():
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True, args=["--use-mock-keychain", "--password-store=basic"],
        )
        page = browser.new_page()
        page.route("**/*", lambda route: route.abort())
        yield page
        browser.close()


@pytest.mark.parametrize("attributes,value", [
    ('type="email"', "candidate"),
    ('type="url"', "example-candidate"),
    ('type="number" min="0" max="100"', "105"),
    ('type="number" step="1"', "4.5"),
    ('pattern="[0-9]{5}"', "123"),
    ('required', ""),
])
def test_matching_native_invalid_values_are_never_verified(page, attributes, value):
    page.set_content(f'<label for="answer">Answer</label><input id="answer" {attributes}>')
    page.evaluate("window.invalidEvents = 0; document.addEventListener('invalid', () => invalidEvents++, true)")
    engine = AutofillEngine(page, AutofillSettings(dry_run=False))
    field = engine.discover()[0]

    action = engine._write(field, value)
    audit = engine.verify(field, value)

    assert page.locator("#answer").input_value() == value
    assert page.locator("#answer").evaluate("el => el.validity.valid") is False
    for result in (action, audit):
        assert (result.status, result.reason) == (FieldStatus.FAILED, "native_constraint_invalid")
    assert page.evaluate("window.invalidEvents") == 0


@pytest.mark.parametrize("attributes,value", [
    ('type="email" required', "candidate@example.test"),
    ('type="url" required', "https://example.test/project"),
    ('type="number" min="0" max="100" step="0.5"', "4.5"),
    ('pattern="[0-9]{5}"', "12345"),
    ('type="url"', ""),
])
def test_native_valid_values_and_optional_empty_controls_still_verify(page, attributes, value):
    page.set_content(f'<label for="answer">Answer</label><input id="answer" {attributes}>')
    engine = AutofillEngine(page, AutofillSettings(dry_run=False))
    field = engine.discover()[0]

    assert engine._write(field, value).status == FieldStatus.FILLED
    assert engine.verify(field, value).status == FieldStatus.FILLED


def test_native_radio_group_can_select_after_clearing_another_option(page):
    page.set_content('<label for="first">First</label><input id="first" type="radio" name="choice" required>'
                     '<label for="second">Second</label><input id="second" type="radio" name="choice" required>')
    engine = AutofillEngine(page, AutofillSettings(dry_run=False))
    first, second = engine.discover()

    assert engine._write(first, False).status == FieldStatus.FILLED
    assert engine._write(second, True).status == FieldStatus.FILLED
    assert engine.verify(first, False).status == FieldStatus.FILLED
    assert engine.verify(second, True).status == FieldStatus.FILLED


def test_later_custom_validity_error_blocks_completion_without_changing_the_value(page):
    page.set_content('''<form>
      <label for="email">Email</label><input id="email" type="email" required>
      <label for="name">Full name</label><input id="name" required>
      <button type="submit">Submit</button>
    </form><script>
      window.submitCount = 0; window.invalidEvents = 0;
      document.querySelector('#name').addEventListener('input', () => {
        document.querySelector('#email').setCustomValidity('Email requires review');
      });
      document.addEventListener('invalid', () => invalidEvents++, true);
      document.querySelector('form').addEventListener('submit', event => {
        event.preventDefault(); submitCount++;
      });
    </script>''')
    profile = ProfileV2.model_validate({"contact": {
        "email": "candidate@example.test", "full_name": "Example Candidate",
    }})

    result = FormAssistant(settings=CopilotSettings(tailor_resume=False)).run(
        page, profile, JobContext("https://jobs.example.test/native-validity", "Example", "Engineer"),
        settings=AutofillSettings(dry_run=False),
    )

    email = next(audit for audit in result["final_audits"] if audit["field"]["control_id"] == "email")
    assert page.locator("#email").input_value() == "candidate@example.test"
    assert (email["status"], email["reason"]) == ("failed", "native_constraint_invalid")
    assert result["blocked"] == "write_verification_requires_review"
    assert result["submission_authorized"] is False
    assert page.evaluate("window.submitCount + window.invalidEvents") == 0


def _extension(page, values):
    page.evaluate("values => { window.plannedValues = values; window.results = []; }", values)
    page.evaluate('''globalThis.chrome = {
      storage: {local: {get: async () => ({continuousFill: true, autoContinue: true})}},
      runtime: {
        onMessage: {addListener() {}},
        async sendMessage(message) {
          if (message.type === 'APPLYPILOT_PLAN') {
            const values = Object.fromEntries(message.payload.fields.map(field =>
              [field.field_id, plannedValues[field.control_id]]));
            return {plan: {sha256: 'synthetic'}, values, documents: {}};
          }
          if (message.type === 'APPLYPILOT_RESULTS') { results.push(message.payload); return {}; }
          throw new Error('Unexpected message');
        }
      }
    }''')
    for relative in ("generated/discover.js", "generated/write.js", "generated/read.js", "content/fill.js"):
        page.add_script_tag(path=str(Path(__file__).resolve().parents[1] / "extension" / relative))
    return page.evaluate("ApplyPilotExtension.fill()")


@pytest.mark.parametrize("value,valid", [("example-candidate", False), ("https://example.test/", True)])
def test_extension_reports_native_invalid_values_and_only_advances_valid_forms(page, value, valid):
    page.set_content('''<form><label for="website">Website</label><input id="website" type="url" required>
      <button type="button" onclick="nextCount++">Next</button><button type="submit">Submit</button></form>
      <script>window.nextCount = 0; window.submitCount = 0;
        document.querySelector('form').onsubmit = event => {event.preventDefault(); submitCount++};
      </script>''')

    result = _extension(page, {"website": value})

    assert result["states"][0]["status"] == ("filled" if valid else "failed")
    assert result["states"][0]["reason"] == ("" if valid else "native_constraint_invalid")
    assert page.evaluate("window.results[0].actions[0].status") == ("filled" if valid else "failed")
    assert page.evaluate("window.nextCount") == int(valid)
    assert page.evaluate("window.submitCount") == 0


def test_extension_rechecks_native_validity_after_other_answers(page):
    page.set_content('''<form><label for="email">Email</label><input id="email" type="email" required>
      <label for="name">Full name</label><input id="name" required>
      <button type="button" onclick="nextCount++">Next</button><button type="submit">Submit</button></form>
      <script>window.nextCount = 0; window.submitCount = 0;
        document.querySelector('#name').oninput = () => {
          document.querySelector('#email').setCustomValidity('Email requires review');
        };
        document.querySelector('form').onsubmit = event => {event.preventDefault(); submitCount++};
      </script>''')

    result = _extension(page, {"email": "candidate@example.test", "name": "Example Candidate"})

    email = next(action for action in result["states"] if action["observed"] == "candidate@example.test")
    assert (email["status"], email["reason"]) == ("failed", "native_constraint_invalid")
    assert page.evaluate("window.nextCount + window.submitCount") == 0


def _boolean_form(kind):
    second = ('<label for="second">Second</label><input id="second" type="radio" name="choice" required>'
              if kind == "radio" else "")
    return (f'<form><label for="first">First</label><input id="first" type="{kind}" name="choice" required>'
            + second + '''<button type="button" onclick="nextCount++">Next</button>
              <button type="submit">Submit</button></form><script>
              window.nextCount = 0; window.submitCount = 0;
              document.querySelector('form').onsubmit = event => {event.preventDefault(); submitCount++};
              </script>''')


@pytest.mark.parametrize("kind", ["checkbox", "radio"])
def test_required_boolean_final_audit_rejects_an_unanswered_group(page, kind):
    page.set_content(_boolean_form(kind))
    engine = AutofillEngine(page, AutofillSettings(dry_run=False))
    fields = engine.discover()

    for field in fields:
        assert engine._write(field, False).status == FieldStatus.FILLED
    for field in fields:
        audit = engine.verify(field, False)
        assert (audit.status, audit.reason) == (FieldStatus.FAILED, "native_constraint_invalid")
    assert page.evaluate("window.nextCount + window.submitCount") == 0


@pytest.mark.parametrize("kind", ["checkbox", "radio"])
def test_extension_required_boolean_final_audit_stops_unanswered_groups(page, kind):
    page.set_content(_boolean_form(kind))

    result = _extension(page, {"first": False, "second": False})

    assert all((action["status"], action["reason"]) == ("failed", "native_constraint_invalid")
               for action in result["states"])
    assert page.evaluate("window.nextCount + window.submitCount") == 0


def test_extension_radio_group_allows_a_later_selected_member(page):
    page.set_content(_boolean_form("radio"))

    result = _extension(page, {"first": False, "second": True})

    assert [action["status"] for action in result["states"]] == ["filled", "filled"]
    assert page.evaluate("window.nextCount") == 1
    assert page.evaluate("window.submitCount") == 0
