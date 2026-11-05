# SPDX-License-Identifier: AGPL-3.0-only
"""Cloud-only native generated responses survive the review/submit handoff."""
from __future__ import annotations

import copy
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from applypilot import config
from applypilot.answers import AnswerBank
from applypilot.answers.response_policy import INSTRUCTION_PATH, INSTRUCTION_SCHEMA, load_response_policy
from applypilot.autofill import AutofillSettings
from applypilot.autopilot import submit
from applypilot.autopilot.employer_policy import posting_source_binding
from applypilot.autopilot.fill_guard import install
from applypilot.autopilot.review import ReviewQueue
from applypilot.autopilot.runner import Posting
from applypilot.copilot import CopilotSettings, FormAssistant, JobContext
from applypilot.copilot.service import digest, write_private_json
from applypilot.profile_v2 import ProfileV2
from applypilot.workflow import WorkflowError, WorkflowStore


def test_native_generated_tag_survives_review_restore_and_fresh_pre_submit(tmp_path, monkeypatch):
    from playwright.sync_api import sync_playwright

    monkeypatch.setattr(config, "APP_DIR", tmp_path)
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "tracker.sqlite3")
    monkeypatch.delenv("APPLYPILOT_NO_SUBMIT", raising=False)
    settings = CopilotSettings(
        automatic_application_answers=True, tailor_resume=False, auto_submit=True, daily_submit_cap=1,
    )
    settings.save(tmp_path)
    write_private_json(tmp_path / "answers.json", {"version": 1, "answers": {}})
    write_private_json(tmp_path / INSTRUCTION_PATH, {
        "schema_version": INSTRUCTION_SCHEMA,
        "authority": "Fictional applicant confirmation for this isolated native fixture.",
        "autonomous_answering": {
            "enabled": True, "allow_reasonable_grounded_inference": True,
            "ask_application_questions": False, "some_answer_errors_acceptable": True,
            "uncertainty_action": "record_and_continue", "unknown_optional": "leave_blank_or_decline",
            "unanswerable_required": "valid_nonassertive_option_or_skip_application",
        },
    })
    policy = load_response_policy(tmp_path, settings=settings)
    assert policy.enabled
    profile = ProfileV2.model_validate({
        "contact": {"full_name": "Morgan Fixture", "email": "fixture@sample-person.org"},
    })
    posting = Posting(
        "native-boundary-fixture", "Fictional Tools", "Engineering Intern",
        "https://job-boards.greenhouse.io/fictional/jobs/123", matched=True,
        metadata={"description": "Build Python tools for structured records."},
    )
    job = JobContext(
        posting.url, posting.employer, posting.role, description=posting.metadata["description"],
        heard_from="Fictional university career fair", source_binding=posting_source_binding(posting),
    )
    assistant = FormAssistant(
        settings=settings, app_dir=tmp_path, answer_bank=AnswerBank(tmp_path / "answers.json"),
    )
    queue = ReviewQueue(tmp_path, profile, settings)
    result = SimpleNamespace(status="ready_to_submit", reason="")
    guarded_settings = SimpleNamespace(**settings.model_dump(), app_dir=tmp_path)
    tracker = submit.SubmissionTracker(tmp_path)

    # This test owns the generated-response handoff, not ATS qualification or
    # material approval. Every response, audit, context and ledger stays real.
    monkeypatch.setattr(submit.readiness, "state", lambda *_args, **_kwargs: {"enabled": True})
    monkeypatch.setattr(submit, "material_review_reason", lambda *_args, **_kwargs: None)

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
        try:
            context = browser.new_context(service_workers="block")
            context.route("**/*", lambda route: route.abort())
            context.set_offline(True)
            page = context.new_page()
            install(page)
            page.set_content('''<!doctype html><meta charset="utf-8"><form>
              <label for="name">Full name</label><input id="name" required>
              <label for="why">Why are you interested in this role?</label><textarea id="why" required></textarea>
              <button type="submit">Submit</button>
            </form><script>
              window.submitCount = 0;
              document.querySelector('form').addEventListener('submit', event => {
                event.preventDefault(); window.submitCount++;
              });
            </script>''')
            output = assistant.run(page, profile, job, settings=AutofillSettings(dry_run=False))
            original_output = copy.deepcopy(output)
            answer = next(field for field in output["plan"]["fields"] if field["selector"] == "#why")
            assert answer["state"] == "ready" and answer["autonomous_response"]
            assert "Engineering Intern" in page.locator("#why").input_value()
            assert not output.get("blocked") and not output["plan"]["required_unresolved"]
            assert any(audit["field"]["field_id"] == answer["field_id"] and audit["status"] == "filled"
                       for audit in output["final_audits"])

            saved = queue(posting, output, result)
            packet_path = Path(saved["packet_path"])
            restored = json.loads(packet_path.read_text())
            assert output == original_output
            assert restored["status"] == "ready_to_submit" and not restored["submission_authorized"]
            assert restored["plan"] == json.loads(json.dumps(output["plan"]))
            assert restored["final_audits"] == json.loads(json.dumps(output["final_audits"]))
            with WorkflowStore(tmp_path / "workflow.sqlite3") as store:
                row, = store.queue(saved["run_id"])
                assert row["state"] == "review_required" and not row["attempts"]
            assert submit.pre_submit_reason(posting, output, guarded_settings, tracker, profile) is None
            assert submit.pre_submit_reason(posting, restored, guarded_settings, tracker, profile) is None

            # Keep valid native readbacks and a valid plan digest, so only the
            # changed response provenance can explain this rejected handoff.
            changed = copy.deepcopy(restored)
            changed_answer = next(field for field in changed["plan"]["fields"] if field["selector"] == "#why")
            changed_answer["autonomous_response"]["value_sha256"] = "0" * 64
            changed["plan"]["sha256"] = digest({
                key: value for key, value in changed["plan"].items() if key != "sha256"
            })
            assert submit.pre_submit_reason(posting, changed, guarded_settings, tracker, profile) == (
                "assisted_plan_needs_applicant_review"
            )
            with pytest.raises(WorkflowError, match="incomplete preparation"):
                queue(posting, changed, result)
            assert json.loads(packet_path.read_text()) == restored
            assert submit.pre_submit_reason(
                posting, json.loads(packet_path.read_text()), guarded_settings, tracker, profile,
            ) is None
            assert not tracker.records and page.evaluate("window.submitCount") == 0
        finally:
            browser.close()
