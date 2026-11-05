# SPDX-License-Identifier: AGPL-3.0-only
"""Cloud-only composed autonomous planning, writes, readback and final-action guard."""
from dataclasses import asdict

import pytest

from applypilot.answers import AnswerBank
from applypilot.answers.response_policy import ResponsePolicy, is_authorized_response
from applypilot.autofill import AutofillSettings
from applypilot.autopilot.fill_guard import install
from applypilot.copilot import CopilotSettings, JobContext
from applypilot.copilot.terra import TerraFormAssistant
from applypilot.profile_v2 import ProfileV2
from applypilot.terra_policy import TerraPolicy


@pytest.mark.parametrize("unknown_required", [False, True])
@pytest.mark.parametrize("pending_consent", [False, True])
def test_autonomous_terra_run_keeps_provenance_native_audits_and_submit_guard(
    tmp_path, monkeypatch, unknown_required, pending_consent,
):
    from playwright.sync_api import sync_playwright

    def no_model(*_args, **_kwargs):
        raise AssertionError("deterministic autonomous preparation must not spend model calls")

    monkeypatch.setattr("applypilot.apply.field_resolver.subprocess.run", no_model)
    bank = AnswerBank()
    policy = ResponsePolicy(True, "a" * 64, "b" * 64, bank.fingerprint(), "fixture authority")
    settings = CopilotSettings(automatic_application_answers=True, tailor_resume=False)
    profile = ProfileV2.model_validate({"contact": {"full_name": "Morgan Fixture"},
                                        "standing": {"consents": {"attestation": True}},
                                        "review_required": ["standing.consents"] if pending_consent else []})
    job = JobContext("https://example.test/jobs/fixture", "Fixture Labs", "Engineering Intern",
                     heard_from="Public fixture board")
    assistant = TerraFormAssistant(
        policy=TerraPolicy(enabled=True), fact_profile=profile.model_dump(mode="json"),
        policy_app_dir=tmp_path, worker_root=tmp_path / "model", settings=settings,
        answer_bank=bank, response_policy=policy,
    )
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
        context = browser.new_context(service_workers="block")
        context.route("**/*", lambda route: route.abort())
        context.set_offline(True)
        page = context.new_page()
        install(page)
        page.set_content('''<!doctype html><meta charset="utf-8"><form>
          <label for="name">Full name</label><input id="name" required>
          <label for="why">Why are you interested in this role?</label><textarea id="why" required></textarea>
          <label for="optional">Additional information</label><textarea id="optional"></textarea>
          <label for="gpa">What is your GPA?</label><input id="gpa">
          <label><input id="certify" type="checkbox" required>I certify the information provided is true and correct</label>
          <button type="submit">Submit</button>
        </form><script>
          window.submitCount = 0;
          document.querySelector('form').addEventListener('submit', event => {
            event.preventDefault(); window.submitCount++;
          });
        </script>''')
        page.locator("#gpa").evaluate("(input, required) => input.required = required", unknown_required)
        output = assistant.run(page, profile, job, settings=AutofillSettings(dry_run=False))
        fields = {field["selector"]: field for field in output["plan"]["fields"]}
        why = fields["#why"]
        assert why["state"] == "ready" and "Engineering Intern" in page.locator("#why").input_value()
        assert is_authorized_response(why, policy=policy, profile=profile, job=asdict(job))
        assert page.locator("#name").input_value() == "Morgan Fixture"
        assert page.locator("#certify").is_checked() is not pending_consent
        assert page.locator("#optional").input_value() == page.locator("#gpa").input_value() == ""
        assert fields["#optional"]["state"] == "skipped" and not fields["#optional"]["autonomous_response"]
        assert fields["#gpa"]["state"] == ("needs_review" if unknown_required else "skipped")
        assert bool(output["plan"]["required_unresolved"]) is unknown_required
        assert bool(output["plan"]["holds"]) is pending_consent
        assert any(audit["field"]["field_id"] == why["field_id"] and audit["status"] == "filled"
                   for audit in output["final_audits"])
        assert page.evaluate("window.submitCount") == 0
        assert not output["plan"]["submission_authorized"]
        assert output["terra"]["calls"] == output["terra"]["completed_calls"] == 0
        assert assistant.policy.max_calls_per_job == 2
        context.close()
        browser.close()
