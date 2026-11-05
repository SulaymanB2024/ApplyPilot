"""Cloud-only native writes and final audits through the Terra-enabled runner."""

import json
from types import SimpleNamespace

import pytest

from applypilot.answers import AnswerBank
from applypilot.answers.response_policy import ResponsePolicy, is_authorized_response
from applypilot.autofill import AutofillSettings
from applypilot.autopilot.fill_guard import install
from applypilot.copilot import CopilotSettings, JobContext
from applypilot.copilot.service import load_profile
from applypilot.copilot.terra import TerraFormAssistant
from applypilot.terra_policy import TerraPolicy


@pytest.fixture
def page():
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True, args=["--use-mock-keychain", "--password-store=basic"],
        )
        context = browser.new_context(service_workers="block")
        context.route("**/*", lambda route: route.abort())
        context.set_offline(True)
        page = context.new_page()
        install(page)
        page.set_content('''<!doctype html><meta charset="utf-8"><form>
          <label for="name">Full name</label><input id="name" required>
          <label for="tool">Which primary collaboration tool is listed in your experience?</label>
          <select id="tool" required><option value="">Select</option><option>Jira</option><option>Asana</option></select>
          <label><input id="certify" type="checkbox" required>I certify the information provided is true and correct</label>
          <button type="submit">Submit</button>
        </form><script>
          window.submitCount = 0;
          document.querySelector('form').addEventListener('submit', event => {
            event.preventDefault(); window.submitCount++;
          });
        </script>''')
        yield page
        context.close()
        browser.close()


@pytest.mark.parametrize("answer,expected", [("Jira", "Jira"), ("Asana", "")])
@pytest.mark.parametrize("required", [True, False])
def test_terra_native_write_uses_supported_fact_and_keeps_final_action_gates(
    page, tmp_path, monkeypatch, answer, expected, required,
):
    calls = []

    def model(_args, **kwargs):
        request = json.loads(kwargs["input"])
        calls.append(request)
        return SimpleNamespace(returncode=0, stdout=json.dumps({"answers": [
            {"field_id": field["field_id"], "value": answer, "confidence": 0.99,
             "abstain": False, "support_fact_ids": ["experience.primary_tool"], "reason": "Supplied fact"}
            for field in request["fields"]
        ]}))

    monkeypatch.setattr("applypilot.apply.field_resolver.subprocess.run", model)
    raw = {"personal": {"full_name": "Example Candidate"},
           "experience": {"primary_tool": "Jira"}}
    if required:
        raw["standing"] = {"consents": {"attestation": True}}
    bank = AnswerBank()
    policy = ResponsePolicy(
        enabled=not required, fingerprint="1" * 64, instruction_sha256="2" * 64,
        answer_bank_sha256=bank.fingerprint(),
    )
    page.locator("#tool").evaluate("(select, required) => select.required = required", required)
    assistant = TerraFormAssistant(policy=TerraPolicy(enabled=True, max_calls_per_job=2), fact_profile=raw,
                                   policy_app_dir=tmp_path, worker_root=tmp_path / "model",
                                   settings=CopilotSettings(tailor_resume=False,
                                                            automatic_application_answers=not required),
                                   answer_bank=bank, response_policy=policy)
    original_plan = TerraFormAssistant.plan
    observed = []

    def observe(owner, fields, *args, **kwargs):
        plan = original_plan(owner, fields, *args, **kwargs)
        observed.append(plan)
        return plan

    monkeypatch.setattr(TerraFormAssistant, "plan", observe)
    profile, job = load_profile(raw), JobContext("https://example.test/job", "Example", "Engineer")
    output = assistant.run(page, profile, job, settings=AutofillSettings(dry_run=False))
    assert page.locator("#name").input_value() == "Example Candidate"
    assert page.locator("#tool").input_value() == expected
    assert not page.locator("#certify").is_checked()
    assert page.evaluate("window.submitCount") == 0
    assert 1 <= output["terra"]["calls"] == len(calls) <= 2
    assert output["terra"]["completed_calls"] == len(calls)
    assert not output["plan"]["submission_authorized"]
    assert output["plan"]["holds"]
    assert observed
    tool = next(field for field in output["plan"]["fields"] if "collaboration tool" in field["label"])
    if expected:
        assert tool["state"] == "ready" and tool["value"] == "Jira"
        if not required:
            assert tool["source_fact_ids"] == ("experience.primary_tool",)
            assert is_authorized_response(tool, policy=policy, profile=profile, job=job)
        assert any(audit["field"]["field_id"] == tool["field_id"] and audit["status"] == "filled"
                   for audit in output["final_audits"])
    else:
        assert tool["state"] == ("needs_review" if required else "skipped")
