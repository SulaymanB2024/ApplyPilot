# SPDX-License-Identifier: AGPL-3.0-only
"""Cloud-native proof for an exact approved choice and its owned popup."""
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
MENU_ID = "react-select-5-listbox"
APPROVED = "Product analytics"
OPTIONS = (APPROVED, "Platform tooling")
DRIFTED_OPTIONS = (APPROVED, "Design research")
HELP_BEFORE = "This choice applies to the current program."
HELP_AFTER = "This choice applies to a different program."
BEFORE_SELECTION_HOLDS = ("write-options-drift", "shared-aria-controls", "shared-aria-owns", "foreign-menu-open", "ambiguous-hint")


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
const driftedLabels = __DRIFTED_OPTIONS__;
const owner = document.getElementById('choice-owner');
const input = document.getElementById('react-select-5-input');
if (behavior === 'ambiguous-hint') {
  const hint = owner.querySelector('#react-select-5-placeholder');
  document.body.append(hint.cloneNode(true));
}
const originalHint = document.getElementById('react-select-5-placeholder');
const menuId = 'react-select-5-listbox';
const help = document.createElement('p');
help.id = 'choice-help';
if (behavior === 'authored-help') {
  help.textContent = __HELP_BEFORE__;
  owner.append(help);
  input.setAttribute('aria-describedby', 'react-select-5-placeholder choice-help');
}
window.fixtureOriginal = { owner, input, hint: originalHint, document };
window.fixtureOpenedMenus = [];
window.fixtureSelections = 0;
window.fixtureSubmits = 0;
if (behavior.startsWith('shared-aria-')) {
  const other = document.createElement('input');
  other.id = 'other-combobox';
  other.setAttribute('role', 'combobox');
  other.setAttribute('aria-hidden', 'true');
  other.setAttribute(behavior.slice('shared-'.length), menuId);
  document.body.append(other);
}
if (behavior === 'foreign-menu-open') {
  const foreign = document.createElement('div');
  foreign.id = 'foreign-menu';
  foreign.setAttribute('role', 'listbox');
  const option = document.createElement('div');
  option.setAttribute('role', 'option');
  option.textContent = labels[0];
  option.addEventListener('click', () => window.fixtureSelections++);
  foreign.append(option);
  document.body.append(foreign);
}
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
    // The independent capture and the run's enumeration both see the approved set.
    const opened = behavior === 'write-options-drift' && window.fixtureOpenedMenus.length >= 2
      ? driftedLabels : labels;
    window.fixtureOpenedMenus.push(opened);
    for (const label of opened) {
      const option = document.createElement('div');
      option.setAttribute('role', 'option');
      option.textContent = label;
      option.addEventListener('click', () => {
        window.fixtureSelections++;
        if (behavior === 'connected-hint-changes') {
          originalHint.id = 'changed-hint';
          originalHint.textContent = __HELP_AFTER__;
        } else {
          widget.querySelector('#react-select-5-placeholder')?.remove();
        }
        const committed = document.createElement('div');
        committed.id = 'react-select-5-single-value';
        committed.setAttribute('data-single-value', '');
        committed.textContent = label;
        control.before(committed);
        control.value = '';
        if (behavior === 'connected-hint-changes') {
          control.removeAttribute('aria-describedby');
        } else {
          control.setAttribute('aria-describedby', behavior === 'authored-help' ? 'choice-help' : '');
        }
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


def _assert_required_hold(output):
    final, = output["plan"]["fields"]
    assert (final["state"], final["value"]) == ("needs_review", None)
    assert final["field_id"] in output["plan"]["required_unresolved"]
    assert all(audit["status"] != "filled" for audit in output["final_audits"])


@pytest.mark.parametrize(
    "behavior",
    ["placeholder-only", "authored-help", "replace-owner", "connected-hint-changes", *BEFORE_SELECTION_HOLDS],
)
def test_verified_closed_choice_retains_only_its_original_native_approval(page, monkeypatch, behavior):
    body = (HTML.replace("__BEHAVIOR__", json.dumps(behavior)).replace("__OPTIONS__", json.dumps(OPTIONS))
            .replace("__DRIFTED_OPTIONS__", json.dumps(DRIFTED_OPTIONS))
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
    assert page.locator(f"#{INPUT_ID}").get_attribute("aria-controls") == MENU_ID
    if behavior.startswith("shared-aria-"):
        other = page.locator("#other-combobox")
        assert other.get_attribute("aria-hidden") == "true"
        assert other.get_attribute(behavior.removeprefix("shared-")) == MENU_ID
    if behavior == "foreign-menu-open":
        assert page.locator("#foreign-menu").is_visible()
    if behavior == "ambiguous-hint":
        assert page.locator(f"[id='{PLACEHOLDER_ID}']").count() == 2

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
    if behavior in BEFORE_SELECTION_HOLDS:
        opened = page.evaluate("window.fixtureOpenedMenus")
        assert opened[:2] == [list(OPTIONS), list(OPTIONS)]
        assert page.evaluate("window.fixtureSelections") == 0
        if behavior == "write-options-drift":
            assert opened[2:] == [list(DRIFTED_OPTIONS)]
        if behavior == "foreign-menu-open":
            assert len(opened) == 2
            assert page.locator("#foreign-menu").is_visible()
        if behavior == "ambiguous-hint":
            assert len(opened) == 2 and output["actions"][0]["reason"] == "approved_choice_native_widget_unproven"
        assert page.locator(f"#choice-owner #{PLACEHOLDER_ID}").inner_text() == "Select…"
        assert page.locator(f"#{INPUT_ID}").input_value() == ""
        assert page.locator("#choice-owner [data-single-value]").count() == 0
        assert any(action["field"]["control_id"] == INPUT_ID and action["expected"] == APPROVED
                   and action["status"] in {"needs_review", "failed"} for action in output["actions"])
        assert output["filled_claims"] == []
        _assert_required_hold(output)
    else:
        assert page.locator(f"#{PLACEHOLDER_ID}").count() == 0
        assert page.locator("#choice-owner [data-single-value]").inner_text() == APPROVED
        assert page.locator(f"#{INPUT_ID}").input_value() == ""
        described_by_after = {"authored-help": "choice-help", "connected-hint-changes": None}.get(behavior, "")
        assert page.locator(f"#{INPUT_ID}").get_attribute("aria-describedby") == described_by_after
        assert page.evaluate("window.fixtureOriginal.hint.isConnected") == (behavior == "connected-hint-changes")
        if behavior == "authored-help":
            assert page.locator("#choice-help").inner_text() == HELP_AFTER
        if behavior == "connected-hint-changes":
            assert page.evaluate("window.fixtureOriginal.hint === document.getElementById('changed-hint')")
            assert page.locator("#choice-owner #changed-hint").inner_text() == HELP_AFTER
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
        if behavior == "connected-hint-changes":
            _assert_required_hold(output)
        assert page.evaluate("window.fixtureSelections") == 1
    assert requests == [("GET", JOB.url)]
    assert page.evaluate("window.fixtureSubmits") == fill_guard.blocked_attempts(page) == 0
    assert output["submission_authorized"] is False
