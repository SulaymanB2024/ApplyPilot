# SPDX-License-Identifier: AGPL-3.0-only
"""Cloud-only composed autonomous planning, writes, readback and final-action guard."""
from dataclasses import asdict
import json
from types import SimpleNamespace

import pytest

from applypilot.answers import AnswerBank
from applypilot.answers.response_policy import INSTRUCTION_PATH, is_authorized_response, load_response_policy
from applypilot.autofill import AutofillSettings
from applypilot.autopilot.fill_guard import install
from applypilot.autopilot.runner import AutopilotRunner, Posting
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

    model_requests = []

    def bounded_abstention(_args, **kwargs):
        assert unknown_required, "supported autonomous preparation must not spend model calls"
        request = json.loads(kwargs["input"])
        model_requests.append(request)
        assert request["fields"] and all("GPA" in field["field"]["label"] for field in request["fields"])
        return SimpleNamespace(returncode=0, stdout=json.dumps({"answers": [
            {"field_id": field["field_id"], "value": None, "confidence": 0.0, "abstain": True,
             "support_fact_ids": [], "reason": "No supplied GPA fact"}
            for field in request["fields"]
        ]}))

    monkeypatch.setattr("applypilot.apply.field_resolver.subprocess.run", bounded_abstention)
    bank = AnswerBank()
    settings = CopilotSettings(automatic_application_answers=True, tailor_resume=False)
    settings.save(tmp_path)
    instruction_path = tmp_path / INSTRUCTION_PATH
    instruction_path.parent.mkdir(mode=0o700)
    instruction_path.write_text(json.dumps({
        "schema_version": "applypilot.confirmed_response_instructions.v1", "authority": "Fictional fixture authority",
        "autonomous_answering": {"enabled": True, "allow_reasonable_grounded_inference": True,
                                "ask_application_questions": False, "some_answer_errors_acceptable": True,
                                "uncertainty_action": "record_and_continue", "unknown_optional": "leave_blank_or_decline",
                                "unanswerable_required": "valid_nonassertive_option_or_skip_application"},
    }))
    instruction_path.chmod(0o600)
    policy = load_response_policy(tmp_path, settings=settings)
    assert policy.enabled
    profile = ProfileV2.model_validate({"contact": {"full_name": "Morgan Fixture"},
                                        "standing": {"consents": {"attestation": True}},
                                        "review_required": ["standing.consents"] if pending_consent else []})
    job = JobContext("https://example.test/jobs/fixture", "Fixture Labs", "Engineering Intern",
                     heard_from="Public fixture board")
    assistant = TerraFormAssistant(
        policy=TerraPolicy(enabled=True, max_calls_per_job=2), fact_profile=profile.model_dump(mode="json"),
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
        assert len(model_requests) == int(unknown_required)
        assert output["terra"]["calls"] == output["terra"]["completed_calls"] == len(model_requests)
        assert assistant.policy.max_calls_per_job == 2
        runner = AutopilotRunner(
            app_dir=tmp_path, discover=lambda: (), score=lambda _job: True, browser_context=lambda: None,
            assistant=assistant, profile=profile, job_context=lambda _job: job, settings=settings,
        )
        posting = Posting("fixture", job.employer, job.title, job.url)
        result = runner._guarded_submit(page, posting, output, "fixture", len(output["final_audits"]),
                                        output["plan"]["sha256"])
        assert result.status == ("waiting" if unknown_required or pending_consent else "ready_to_submit")
        assert page.evaluate("window.submitCount") == 0
        context.close()
        browser.close()
