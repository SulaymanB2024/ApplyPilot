# SPDX-License-Identifier: AGPL-3.0-only
"""Cloud-only, offline Terra composition for an authored conditional explanation."""
from html import escape

import pytest

from applypilot.answers import AnswerBank
from applypilot.answers.response_policy import ResponsePolicy
from applypilot.autofill import AutofillSettings
from applypilot.autopilot import fill_guard
from applypilot.copilot.service import JobContext
from applypilot.copilot.settings import CopilotSettings
from applypilot.copilot.terra import TerraFormAssistant
from applypilot.profile_v2 import ProfileV2
from applypilot.terra_policy import TerraPolicy


JOB = JobContext("https://jobs.example.test/fictional/apply", "Fictional Motors", "Intern")
PRIOR = "Have you ever been employed by Fictional Motors or its affiliates? *"
FAMILY = "Do you have any relatives working previously or presently at Fictional Motors or its affiliates? *"
EXPLAIN = 'If you answered “Yes” to either of the questions above, please explain. *'


def _parent(identifier, question):
    return f"""<div><label for="{identifier}">{escape(question)}</label>
      <select id="{identifier}" name="{identifier}" required>
        <option value="" selected disabled>Choose</option>
        <option value="yes">Yes</option><option value="no">No</option>
      </select></div>"""


def _page_body(behavior):
    intervening = """<div><label for="supplement">Optional cover letter</label>
      <input id="supplement" name="cover_letter" type="file" accept="application/pdf"></div>""" if behavior == "intervening-file" else ""
    drift = "true" if behavior == "parent-drift" else "false"
    return f"""<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,">
      <form>{_parent('prior', PRIOR)}{_parent('family', FAMILY)}{intervening}
      <div><label for="explain">{escape(EXPLAIN)}</label><textarea id="explain" name="explain" required></textarea></div>
      <button type="submit">Submit</button></form>
      <script>
        const prior = document.getElementById('prior');
        const family = document.getElementById('family');
        const explain = document.getElementById('explain');
        let keepPriorYes = false;
        window.fixtureEvents = [];
        window.submitCount = 0;
        for (const event of ['input', 'change', 'blur']) {{
          prior.addEventListener(event, () => {{ if (keepPriorYes) prior.value = 'yes'; }});
        }}
        prior.addEventListener('change', () => window.fixtureEvents.push(['prior', prior.value]));
        family.addEventListener('change', () => {{
          window.fixtureEvents.push(['family', family.value]);
          if ({drift} && family.value === 'no') {{
            keepPriorYes = true;
            prior.value = 'yes';
            window.fixtureEvents.push(['drift', prior.value]);
          }}
        }});
        explain.addEventListener('input', () => {{
          window.fixtureEvents.push(['explain', explain.value, prior.value, family.value]);
        }});
        document.querySelector('form').addEventListener('submit', event => {{
          event.preventDefault(); window.submitCount++;
        }});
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


def _rows(output, bucket, identifier):
    return [row for row in output[bucket] if row["field"]["control_id"] == identifier]


@pytest.mark.parametrize("behavior", ["intact", "parent-drift", "intervening-file"])
def test_conditionally_inapplicable_explanation_requires_both_current_native_no_parents(page, tmp_path, monkeypatch, behavior):
    requests = []

    def respond(route):
        request = route.request.method, route.request.url
        requests.append(request)
        if request == ("GET", JOB.url) and len(requests) == 1:
            route.fulfill(status=200, content_type="text/html; charset=utf-8", body=_page_body(behavior))
        else:
            route.abort()

    def provider(*_args, **_kwargs):
        pytest.fail("This authored conditional must never call a model provider")

    monkeypatch.setattr("applypilot.apply.field_resolver.subprocess.run", provider)
    page.context.route("**/*", respond)
    fill_guard.install(page)
    page.goto(JOB.url, wait_until="domcontentloaded")
    if behavior == "intervening-file":
        assert page.locator("form :is(select,input,textarea)").evaluate_all("els => els.map(el => el.id)") == [
            "prior", "family", "supplement", "explain",
        ]
    profile = ProfileV2.model_validate({"standing": {
        "employer_prior_employment": "No", "employer_family_affiliation": "No",
    }})
    original = profile.model_dump(mode="json")
    bank = AnswerBank()
    response_policy = ResponsePolicy(
        enabled=True, fingerprint="a" * 64, instruction_sha256="b" * 64, answer_bank_sha256=bank.fingerprint(),
        _instructions={"authority": "Fictional confirmed autonomous mode", "autonomous_answering": {
            "enabled": True, "allow_reasonable_grounded_inference": True, "ask_application_questions": False,
            "some_answer_errors_acceptable": True, "uncertainty_action": "record_and_continue",
            "unknown_optional": "leave_blank_or_decline",
            "unanswerable_required": "valid_nonassertive_option_or_skip_application",
        }},
    )
    assistant = TerraFormAssistant(
        policy=TerraPolicy(enabled=True, max_calls_per_job=2), fact_profile=original,
        worker_root=tmp_path / "terra", policy_app_dir=tmp_path, app_dir=tmp_path,
        settings=CopilotSettings(automatic_application_answers=True, tailor_resume=False),
        answer_bank=bank, response_policy=response_policy,
    )
    output = assistant.run(page, profile, JOB, settings=AutofillSettings(dry_run=False, allow_file_uploads=False))

    events = page.evaluate("window.fixtureEvents")
    assert events.index(["prior", "no"]) < events.index(["family", "no"])
    assert page.locator("#family").input_value() == "no"
    for identifier in ("prior", "family"):
        assert any(row["status"] == "filled" and row["expected"] == "No"
                   for row in _rows(output, "filled_claims", identifier))
    prior, = _rows(output, "final_audits", "prior")
    family, = _rows(output, "final_audits", "family")
    assert family["status"] == "filled" and family["expected"] == "No"
    assert prior["status"] == ("failed" if behavior == "parent-drift" else "filled")
    assert page.locator("#prior").input_value() == ("yes" if behavior == "parent-drift" else "no")
    child = next(field for field in output["plan"]["fields"] if "questions above, please explain" in field["label"])
    child_events = [event for event in events if event[0] == "explain"]
    if behavior == "intact":
        assert page.locator("#explain").input_value() == "N/A"
        assert child_events == [["explain", "N/A", "no", "no"]]
        assert events.index(["family", "no"]) < events.index(child_events[0])
        claim, = _rows(output, "filled_claims", "explain")
        audit, = _rows(output, "final_audits", "explain")
        for row in (claim, audit):
            assert (row["status"], row["expected"], row["observed"]) == ("filled", "N/A", "N/A")
        verified = [row["field"]["control_id"] for row in output["audit_history"] if row["status"] == "filled"]
        assert verified.index("prior") < verified.index("explain")
        assert verified.index("family") < verified.index("explain")
        assert child["field_id"] not in output["plan"]["required_unresolved"]
    else:
        assert page.locator("#explain").input_value() == "" and not child_events
        assert not _rows(output, "filled_claims", "explain")
        assert not any(row["status"] == "filled" for row in _rows(output, "final_audits", "explain"))
        assert child["field_id"] in output["plan"]["required_unresolved"]
    assert profile.model_dump(mode="json") == original
    assert output["terra"]["enabled"] is True
    assert output["terra"]["calls"] == output["terra"]["completed_calls"] == 0
    assert output["terra"]["max_calls_per_job"] == 2
    assert requests == [("GET", JOB.url)]
    assert page.evaluate("window.submitCount") == fill_guard.blocked_attempts(page) == 0
    assert output["submission_authorized"] is False
