# SPDX-License-Identifier: AGPL-3.0-only
"""Cloud-only non-disclosure radio writes through the composed Terra engine."""
import pytest

from applypilot.answers import AnswerBank
from applypilot.answers.response_policy import ResponsePolicy, is_authorized_response
from applypilot.autofill import AutofillSettings
from applypilot.autopilot.fill_guard import install
from applypilot.copilot import CopilotSettings, JobContext
from applypilot.copilot.terra import TerraFormAssistant
from applypilot.profile_v2 import ProfileV2
from applypilot.terra_policy import TerraPolicy


@pytest.mark.parametrize("question", ["Gender", "Race"])
def test_native_decline_clears_existing_radio_choice_without_inventing_a_fact(tmp_path, monkeypatch, question):
    from playwright.sync_api import sync_playwright

    def no_model(*_args, **_kwargs):
        raise AssertionError("A complete offered non-disclosure needs no model call")

    monkeypatch.setattr("applypilot.apply.field_resolver.subprocess.run", no_model)
    bank = AnswerBank()
    policy = ResponsePolicy(True, "a" * 64, "b" * 64, bank.fingerprint(), "Fictional radio fixture")
    profile = ProfileV2()
    before = profile.model_dump(mode="json")
    job = JobContext("https://employer.example/jobs/fixture", "Fictional Employer", "Intern")
    assistant = TerraFormAssistant(
        policy=TerraPolicy(enabled=True, max_calls_per_job=2), fact_profile=before,
        worker_root=tmp_path / "model", policy_app_dir=tmp_path, answer_bank=bank, response_policy=policy,
        settings=CopilotSettings(automatic_application_answers=True, tailor_resume=False),
    )
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
        context = browser.new_context(service_workers="block")
        context.route("**/*", lambda route: route.abort())
        context.set_offline(True)
        page = context.new_page()
        install(page)
        page.set_content('''<!doctype html><form><fieldset><legend>''' + question + ''' *</legend>
          <label><input id="first" name="disclosure" type="radio" value="first" required checked>First factual option</label>
          <label><input id="second" name="disclosure" type="radio" value="second" required>Second factual option</label>
          <label><input id="decline" name="disclosure" type="radio" value="decline" required>Prefer not to answer</label>
          </fieldset><button type="submit">Submit</button></form><script>
          window.submissions = 0; document.querySelector('form').addEventListener('submit', event => {
            event.preventDefault(); window.submissions++;
          });</script>''')
        output = assistant.run(page, profile, job, settings=AutofillSettings(dry_run=False))
        selected = [field for field in output["plan"]["fields"] if field["state"] == "ready"]
        assert len(selected) == 1 and selected[0]["option_label"] == "Prefer not to answer"
        assert selected[0]["value"] is True
        assert is_authorized_response(selected[0], policy=policy, profile=profile, job=job)
        assert page.locator("#decline").is_checked() and not page.locator("#first").is_checked()
        assert not page.locator("#second").is_checked()
        assert not output["plan"]["required_unresolved"] and not output["plan"]["holds"]
        assert all(field["value"] is None and not field["autonomous_response"]
                   for field in output["plan"]["fields"] if field["state"] != "ready")
        assert len(output["filled_claims"]) == 1
        assert any(audit["field"]["field_id"] == selected[0]["field_id"] and audit["status"] == "filled"
                   for audit in output["final_audits"])
        assert profile.model_dump(mode="json") == before and page.evaluate("window.submissions") == 0
        assert output["terra"]["calls"] == output["terra"]["completed_calls"] == 0
        context.close()
        browser.close()
