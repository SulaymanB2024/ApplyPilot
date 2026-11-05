# SPDX-License-Identifier: AGPL-3.0-only
"""Cloud-native proof for an approved closed choice after its placeholder vanishes."""
import json

import pytest

from applypilot.answers import Answer, AnswerBank, AnswerSource, AnswerStatus
from applypilot.autofill import AutofillEngine, AutofillSettings
from applypilot.autopilot import fill_guard
from applypilot.autopilot.submit import _plan_reason
from applypilot.copilot.service import FormAssistant, JobContext
from applypilot.copilot.settings import CopilotSettings
from applypilot.profile_v2 import ProfileV2


JOB = JobContext("https://job-boards.greenhouse.io/fictional/jobs/123", "Fictional Studio", "Intern")
INPUT_ID = "react-select-5-input"
PLACEHOLDER_ID = "react-select-5-placeholder"
APPROVED = "Product analytics"
OPTIONS = (APPROVED, "Platform tooling")
HELP_BEFORE = "This choice applies to the current program."
HELP_AFTER = "This choice applies to a different program."


HTML = """<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,">
<form>
  <label for="react-select-5-input">Which program track interests you?</label>
  <div id="choice-owner" class="fixture-select__control" data-combobox>
    <div id="react-select-5-placeholder" class="fixture-select__placeholder">Select…</div>
    <input id="react-select-5-input" role="combobox" aria-required="true" aria-expanded="false"
           aria-controls="react-select-5-listbox" aria-describedby="react-select-5-placeholder"
           autocomplete="off">
  </div>
  <button type="submit">Submit application</button>
</form>
<script>
const behavior = __BEHAVIOR__;
const labels = __OPTIONS__;
const owner = document.getElementById('choice-owner');
const input = document.getElementById('react-select-5-input');
const menuId = 'react-select-5-listbox';
const help = document.createElement('p');
help.id = 'choice-help';
if (behavior === 'authored-help') {
  help.textContent = __HELP_BEFORE__;
  owner.append(help);
  input.setAttribute('aria-describedby', 'react-select-5-placeholder choice-help');
}
window.fixtureOriginal = { owner, input, document };
window.fixtureSelections = 0;
window.fixtureSubmits = 0;
function wire(widget) {
  const control = widget.querySelector('[role=combobox]');
  function close() {
    document.getElementById(menuId)?.remove();
    control.setAttribute('aria-expanded', 'false');
  }
  function open() {
    if (document.getElementById(menuId)) return;
    const menu = document.createElement('div');
    menu.id = menuId;
    menu.setAttribute('role', 'listbox');
    for (const label of labels) {
      const option = document.createElement('div');
      option.setAttribute('role', 'option');
      option.textContent = label;
      option.addEventListener('click', () => {
        window.fixtureSelections++;
        widget.querySelector('#react-select-5-placeholder')?.remove();
        const committed = document.createElement('div');
        committed.id = 'react-select-5-single-value';
        committed.setAttribute('data-single-value', '');
        committed.textContent = label;
        control.before(committed);
        control.value = '';
        control.setAttribute('aria-describedby', behavior === 'authored-help' ? 'choice-help' : '');
        if (behavior === 'authored-help') widget.querySelector('#choice-help').textContent = __HELP_AFTER__;
        close();
        if (behavior === 'replace-owner') {
          const replacement = widget.cloneNode(true);
          widget.replaceWith(replacement);
          wire(replacement);
        }
      });
      menu.append(option);
    }
    document.body.append(menu);
    control.setAttribute('aria-expanded', 'true');
  }
  control.addEventListener('click', open);
  control.addEventListener('keydown', event => {
    if (event.key === 'ArrowDown') { event.preventDefault(); open(); }
    if (event.key === 'Escape') { event.preventDefault(); close(); }
  });
}
wire(owner);
document.querySelector('form').addEventListener('submit', event => {
  event.preventDefault(); window.fixtureSubmits++;
});
</script>"""


@pytest.fixture
def page(monkeypatch):
    from playwright.sync_api import sync_playwright

    monkeypatch.setenv("PYTHON_KEYRING_BACKEND", "keyring.backends.fail.Keyring")
    monkeypatch.delenv("APPLYPILOT_KEYCHAIN", raising=False)
    with sync_playwright() as runtime:
        browser = runtime.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
        context = browser.new_context(service_workers="block", ignore_https_errors=False)
        yield context.new_page()
        context.close()
        browser.close()


@pytest.mark.parametrize("behavior", ["placeholder-only", "authored-help", "replace-owner"])
def test_verified_closed_choice_retains_only_its_original_native_approval(page, monkeypatch, behavior):
    body = (HTML.replace("__BEHAVIOR__", json.dumps(behavior)).replace("__OPTIONS__", json.dumps(OPTIONS))
            .replace("__HELP_BEFORE__", json.dumps(HELP_BEFORE)).replace("__HELP_AFTER__", json.dumps(HELP_AFTER)))
    requests = []

    def respond(route):
        request = route.request.method, route.request.url
        requests.append(request)
        if request == ("GET", JOB.url) and len(requests) == 1:
            route.fulfill(status=200, content_type="text/html; charset=utf-8", body=body)
        else:
            route.abort()

    def provider(*_args, **_kwargs):
        pytest.fail("An exact approved choice must not call a model provider")

    monkeypatch.setattr("applypilot.apply.field_resolver.subprocess.run", provider)
    page.context.route("**/*", respond)
    fill_guard.install(page)
    page.goto(JOB.url, wait_until="domcontentloaded")
    assert page.locator(f"#choice-owner #{PLACEHOLDER_ID}").inner_text() == "Select…"
    described_by = page.locator(f"#{INPUT_ID}").get_attribute("aria-describedby")
    assert described_by == (f"{PLACEHOLDER_ID} choice-help" if behavior == "authored-help" else PLACEHOLDER_ID)
    assert page.locator(f"[aria-controls='react-select-5-listbox']").count() == 1

    profile, bank = ProfileV2(), AnswerBank()
    assistant = FormAssistant(answer_bank=bank, settings=CopilotSettings(tailor_resume=False))
    capture = AutofillEngine(page)
    observed, = capture.enumerate_options(capture.discover())
    assert observed.control_id == INPUT_ID and observed.control_type == "custom-dropdown"
    assert observed.required and observed.options == OPTIONS
    original, = assistant.plan([observed], profile, JOB).fields
    assert original.state == "needs_review"
    bank.approve(Answer(original.field_id, original.label, APPROVED, AnswerSource.SAVED, AnswerStatus.APPROVED,
                        context_key=original.answer_context_key, choices=original.options))
    approved, = assistant.plan([observed], profile, JOB).fields
    assert (approved.state, approved.value, approved.reason) == ("ready", APPROVED, "exact-context user-approved answer")

    output = assistant.run(page, profile, JOB, settings=AutofillSettings(dry_run=False))
    assert page.locator(f"#{PLACEHOLDER_ID}").count() == 0
    assert page.locator("#choice-owner [data-single-value]").inner_text() == APPROVED
    assert page.locator(f"#{INPUT_ID}").input_value() == ""
    assert page.locator(f"#{INPUT_ID}").get_attribute("aria-describedby") == (
        "choice-help" if behavior == "authored-help" else ""
    )
    if behavior == "authored-help":
        assert page.locator("#choice-help").inner_text() == HELP_AFTER
    assert page.evaluate("""() => [document === window.fixtureOriginal.document,
        document.getElementById('choice-owner') === window.fixtureOriginal.owner,
        document.getElementById('react-select-5-input') === window.fixtureOriginal.input]""") == [
        True, behavior != "replace-owner", behavior != "replace-owner",
    ]
    # A fresh native readback sees the committed choice even after the owner is replaced.
    readback = AutofillEngine(page)
    current, = readback.discover()
    assert readback.verify(current, APPROVED).status == "filled"
    plan = output["plan"]
    reason = output.get("blocked") or _plan_reason(plan, output["final_audits"])
    if behavior == "placeholder-only":
        final, = plan["fields"]
        audit, = output["final_audits"]
        assert (final["state"], final["value"]) == ("ready", APPROVED)
        assert (audit["status"], audit["expected"], audit["observed"]) == ("filled", APPROVED, APPROVED)
        assert reason is None
    else:
        assert reason in {"required_field_unresolved", "field_not_verified", "write_verification_requires_review"}
    assert page.evaluate("window.fixtureSelections") == 1
    assert requests == [("GET", JOB.url)]
    assert page.evaluate("window.fixtureSubmits") == fill_guard.blocked_attempts(page) == 0
    assert output["submission_authorized"] is False
