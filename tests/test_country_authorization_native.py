# SPDX-License-Identifier: AGPL-3.0-only
"""Offline Chromium checks for authorization tied to an approved country picker."""
import pytest

from applypilot.answers import Answer, AnswerBank, AnswerSource, AnswerStatus
from applypilot.autofill import AutofillEngine, AutofillSettings
from applypilot.autopilot import fill_guard
from applypilot.copilot.service import FormAssistant, JobContext
from applypilot.copilot.settings import CopilotSettings
from applypilot.profile_v2 import ProfileV2


JOB = JobContext("https://jobs.example.test/fictional/apply", "Fictional Labs", "Intern",
                 location="Toronto, Canada")
COUNTRY = "In which of the following employment eligible countries are you seeking to work, if hired?"
AUTHORIZATION = "Are you legally authorized to work in that country?"
COMBOBOX = """
<div data-combobox>
  <input id="country" role="combobox" placeholder="Start typing..." aria-required="true"
         aria-controls="country-options" aria-expanded="false">
</div>
"""
SELECT = """
<select id="country" required>
  <option disabled selected value="">Choose</option>
  <option value="ca">Canada</option><option value="us">United States</option>
</select>
"""


@pytest.fixture
def page(monkeypatch):
    from playwright.sync_api import sync_playwright

    monkeypatch.setenv("PYTHON_KEYRING_BACKEND", "keyring.backends.fail.Keyring")
    monkeypatch.delenv("APPLYPILOT_KEYCHAIN", raising=False)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
        context = browser.new_context(service_workers="block", ignore_https_errors=False)
        yield context.new_page()
        context.close()
        browser.close()


def _form(behavior):
    country_control = SELECT if behavior in {"native-select", "option-value-drift"} else COMBOBOX
    split = '</form><form id="separate">' if behavior == "separate-form" else ""
    drift_after = "changeCountry('Canada');" if behavior == "drift-after" else ""
    return f"""<form id="application">
      <div data-application-question><label for="country">{COUNTRY}</label>{country_control}</div>
      <div data-application-question>
        <label for="other">If you selected "Other", please provide additional information.</label>
        <textarea id="other"></textarea>
      </div>
      {split}
      <div data-application-question>
        <div id="authorization" role="group" aria-label="{AUTHORIZATION}" aria-required="true">
          <button type="button" aria-pressed="false">Yes</button>
          <button type="button" aria-pressed="false">No</button>
        </div>
      </div>
    </form>
    <script>
      const country = document.querySelector('#country');
      const buttons = [...document.querySelectorAll('#authorization button')];
      window.presses = [];
      window.submits = 0;
      function changeCountry(value) {{
        if (country.tagName === 'SELECT') {{
          country.value = value === 'Canada' ? 'ca' : 'us';
          return;
        }}
        const owner = country.closest('[data-combobox]');
        owner.querySelector('[data-single-value]')?.remove();
        const selected = document.createElement('span');
        selected.setAttribute('data-single-value', '');
        selected.textContent = value;
        owner.prepend(selected);
      }}
      window.changeCountry = changeCountry;
      function close() {{
        document.getElementById('country-options')?.remove();
        country.setAttribute('aria-expanded', 'false');
      }}
      if (country.matches('input')) country.addEventListener('keydown', event => {{
        if (event.key === 'Escape') close();
        if (event.key !== 'ArrowDown' || document.getElementById('country-options')) return;
        const menu = document.createElement('div');
        menu.id = 'country-options';
        menu.setAttribute('role', 'listbox');
        for (const value of ['Canada', 'United States']) {{
          const option = document.createElement('div');
          option.textContent = value;
          option.setAttribute('role', 'option');
          option.addEventListener('click', () => {{ changeCountry(value); close(); }});
          menu.append(option);
        }}
        document.body.append(menu);
        country.setAttribute('aria-expanded', 'true');
      }});
      for (const button of buttons) button.addEventListener('click', () => {{
        for (const candidate of buttons) candidate.setAttribute('aria-pressed', String(candidate === button));
        window.presses.push(button.textContent);
        {drift_after}
      }});
      for (const form of document.forms) form.addEventListener('submit', event => {{
        event.preventDefault();
        window.submits++;
      }});
    </script>"""


@pytest.mark.parametrize("behavior", [
    "approved-combobox", "native-select", "missing-approval", "separate-form", "drift-before", "drift-after",
    "option-value-drift",
])
def test_authorization_reads_the_same_approved_country_during_the_native_write(page, monkeypatch, behavior):
    requests = []

    def respond(route):
        request = (route.request.method, route.request.url)
        requests.append(request)
        if request == ("GET", JOB.url) and len(requests) == 1:
            route.fulfill(status=200, content_type="text/html", body=_form(behavior))
        else:
            route.abort()

    page.context.route("**/*", respond)
    fill_guard.install(page)
    page.goto(JOB.url, wait_until="domcontentloaded")
    profile = ProfileV2.model_validate({"work_authorization": {"authorized": True, "countries": ["United States"]}})
    bank = AnswerBank()
    assistant = FormAssistant(answer_bank=bank, settings=CopilotSettings(tailor_resume=False))
    capture = AutofillEngine(page)
    fields = capture.enumerate_options(capture.discover())
    proposals = {item.label: item for item in assistant.plan(fields, profile, JOB).fields}
    parent = proposals[COUNTRY]
    assert parent.state == "needs_review" and set(parent.options) == {"United States", "Canada"}
    assert proposals[AUTHORIZATION].state == "needs_review"
    if behavior != "missing-approval":
        bank.approve(Answer(parent.field_id, parent.label, "United States", AnswerSource.SAVED, AnswerStatus.APPROVED,
                            context_key=parent.answer_context_key, choices=parent.options))
        approved = next(item for item in assistant.plan(fields, profile, JOB).fields if item.label == COUNTRY)
        assert (approved.state, approved.value) == ("ready", "United States")
        assert approved.slot != "contact.phone_country_code"
    if behavior in {"drift-before", "option-value-drift"}:
        scroll = AutofillEngine._scroll_to_field
        drift = ("changeCountry('Canada')" if behavior == "drift-before"
                 else "document.querySelector('#country').selectedOptions[0].value = 'ca'")

        def change_before_write(engine, frame, selector):
            scroll(engine, frame, selector)
            if selector == "#authorization":
                frame.evaluate(drift)

        monkeypatch.setattr(AutofillEngine, "_scroll_to_field", change_before_write)
    result = assistant.run(page, profile, JOB, settings=AutofillSettings(dry_run=False))
    checked = next(field for field in result["plan"]["fields"] if field["label"] == AUTHORIZATION)
    child_audits = [row for row in result["final_audits"] if row["field"]["label"] == AUTHORIZATION]
    parent_writes = [row["status"] for row in result["filled_claims"] if row["field"]["control_id"] == "country"]
    assert parent_writes == ([] if behavior == "missing-approval" else ["filled"])
    if behavior in {"approved-combobox", "native-select"}:
        assert (checked["state"], checked["value"]) == ("ready", "Yes")
        assert [audit["status"] for audit in child_audits] == ["filled"]
        assert page.evaluate("window.presses") == ["Yes"]
    else:
        assert checked["state"] == "needs_review" and checked["value"] is None
        assert all(audit["status"] != "filled" for audit in child_audits)
        assert page.evaluate("window.presses") == (["Yes"] if behavior == "drift-after" else [])
    assert page.evaluate("window.submits") == 0 and requests == [("GET", JOB.url)]
