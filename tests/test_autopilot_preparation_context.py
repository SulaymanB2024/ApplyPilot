# SPDX-License-Identifier: AGPL-3.0-only
"""Fictional selection and crash regressions; no browser, model or submit call."""
from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from applypilot import config, fill_path
from applypilot.answers.bank import AnswerBank
from applypilot.answers.models import Answer, AnswerSource, AnswerStatus
from applypilot.autopilot.employer_policy import execution_policy_fingerprint
from applypilot.autopilot.preparation_context import CLAIMS_KEY, CONTEXT_KEY, digest
from applypilot.autopilot.review import ReviewQueue
from applypilot.autopilot.runner import AutopilotRunner, JobResult, Posting
from applypilot.autopilot.submit import SubmissionTracker
from applypilot.autopilot.target import ApplicationTarget
from applypilot.copilot.settings import CopilotSettings
from applypilot.profile_v2 import DocumentKind, DocumentVariant, ProfileV2
from applypilot.terra_policy import TerraPolicy
from applypilot.workflow import WorkflowStore


def make_preparation(tmp_path, monkeypatch, request):
    monkeypatch.setattr(config, "APP_DIR", tmp_path)
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "tracker.sqlite3")
    version = ["a" * 64]

    def effective(app_dir, *, terra_policy):
        # A seam for the separately owned fill-pin integration. Always require
        # the actual assistant policy, never use global/private APP state.
        assert app_dir == tmp_path and isinstance(terra_policy, TerraPolicy)
        return digest([version[0], terra_policy.fingerprint(), execution_policy_fingerprint(app_dir)])

    monkeypatch.setattr(fill_path, "effective_fill_path_sha256", effective, raising=False)
    settings = CopilotSettings(tailor_resume=False)
    settings.save(tmp_path)
    profile = ProfileV2.model_validate({"contact": {"full_name": "Fictional Applicant"}})
    (tmp_path / "profile.json").write_text(profile.model_dump_json())
    job = Posting("fictional-job", "Fictional Employer", "Intern", "https://jobs.lever.co/fictional/job-1")
    reason = getattr(request, "param", "required_fields_need_review")
    field = {"field_id": "q", "label": "Fictional screening question", "state": "needs_review",
             "reason": "no confirmed profile mapping", "required": True, "options": ["Yes", "No"],
             "answer_context_key": "fictional-exact-context", "tier": 0}
    if reason == "role_schedule_unconfirmed":
        field.update(state="ready", tier=2, value="No")
    plan = {"schema_version": "applypilot.copilot-plan.v1",
            "job": {"url": job.url, "employer": job.employer, "title": job.role},
            "fields": [field],
            "documents": {}, "holds": [], "required_unresolved": ["q"], "submission_authorized": False}
    plan["sha256"] = digest(plan)
    output = {"plan": plan, "actions": [], "final_audits": [], "blocked": reason}
    queue = ReviewQueue(tmp_path, profile, settings)
    assistant = SimpleNamespace(settings=settings, answer_bank=AnswerBank(tmp_path / "answers.json"),
                                policy=TerraPolicy())
    selected = []
    runner = AutopilotRunner(
        app_dir=tmp_path, discover=lambda: [job], score=lambda _job: True,
        browser_context=lambda: pytest.fail("pure context test opened a browser"),
        assistant=assistant, profile=profile, job_context=lambda value: value,
        tracker=SubmissionTracker(tmp_path), settings=settings, review=queue,
        submit=lambda *_a: pytest.fail("pure context test submitted"),
    )

    def process(value):
        selected.append(value.job_id)
        result = JobResult(value.job_id, value.employer, value.role, "0/1", "waiting", reason,
                           plan_digest=plan["sha256"])
        saved = queue(value, output, result)
        return replace(result, review_run_id=saved["run_id"], review_candidate_id=saved["candidate_id"],
                       review_projection_pending=saved["projection_pending"])

    runner._process = process
    assert len(runner.run().jobs) == 1
    selected.clear()
    return SimpleNamespace(runner=runner, job=job, version=version, selected=selected, output=output,
                           path=tmp_path / "autopilot-seen.json", process=process, app_dir=tmp_path)


@pytest.fixture
def preparation(tmp_path, monkeypatch, request):
    return make_preparation(tmp_path, monkeypatch, request)


def load(fixture):
    return json.loads(fixture.path.read_text())


def save(fixture, state):
    fixture.path.write_text(json.dumps(state))


def approve(bank, *, context="fictional-exact-context", value="No"):
    return bank.approve(Answer("q", "Fictional screening question", value, AnswerSource.SAVED,
                               AnswerStatus.APPROVED, context_key=context, choices=("Yes", "No")))


@pytest.mark.parametrize("preparation", ["required_fields_need_review", "required_field_unresolved",
                                        "field_not_verified", "unanswered_essay",
                                        "write_verification_requires_review"], indirect=True)
def test_changed_code_releases_each_safe_reason_once_without_output_generation_loop(preparation):
    f = preparation
    before = f.path.read_bytes()
    assert f.runner.run().jobs == () and f.selected == []
    assert f.path.read_bytes() == before
    f.version[0] = "b" * 64
    assert len(f.runner.run().jobs) == 1 and f.selected == [f.job.job_id]
    state = load(f)
    assert len(state[CLAIMS_KEY]) == 1
    assert state["postings"][-1][CONTEXT_KEY] == state[CLAIMS_KEY][0][CONTEXT_KEY]
    # The canonical packet generation changed, while the actual inputs did not.
    assert f.runner.run().jobs == () and len(f.selected) == 1
    f.version[0] = "a" * 64
    assert f.runner.run().jobs == () and len(f.selected) == 1


@pytest.mark.parametrize("prior_uncertainty", [False, True])
@pytest.mark.parametrize("preparation", ["role_schedule_unconfirmed"], indirect=True)
def test_fit_override_releases_only_proven_unsubmitted_schedule_hold(preparation, prior_uncertainty):
    f = preparation
    assert f.runner.run().jobs == ()
    if prior_uncertainty:
        state = load(f)
        last = state["postings"][-1]
        state["postings"].insert(0, {**last, "seen_at": last["seen_at"] - 86401,
                                     "result": {**last["result"], "reason": "submit_watch_unverified"}})
        save(f, state)
    f.runner._ignore_job_fit_for = ApplicationTarget(f.job.job_id, f.job.url)
    assert len(f.runner.run().jobs) == (0 if prior_uncertainty else 1)


def test_exact_approved_answer_change_releases_without_profile_change(preparation):
    f = preparation
    profile = (f.app_dir / "profile.json").read_bytes()
    approve(f.runner.assistant.answer_bank)
    assert len(f.runner.run().jobs) == 1
    assert (f.app_dir / "profile.json").read_bytes() == profile
    assert f.runner.run().jobs == () and len(f.selected) == 1


def test_disk_answer_change_does_not_claim_inputs_the_loaded_assistant_cannot_use(preparation):
    f = preparation
    approve(AnswerBank(f.app_dir / "answers.json"))
    assert f.runner.run().jobs == () and f.selected == []
    f.runner.assistant.answer_bank = AnswerBank(f.app_dir / "answers.json")
    assert len(f.runner.run().jobs) == 1


def test_actual_model_policy_and_grounded_opt_in_each_release_once(preparation):
    f = preparation
    f.runner.assistant.policy = TerraPolicy(enabled=True)
    assert len(f.runner.run().jobs) == 1
    assert f.runner.run().jobs == ()
    changed = f.runner.settings.model_copy(update={"automatic_grounded_narratives": True})
    changed.save(f.app_dir)
    # Persisted settings alone cannot pretend the actual assistant adopted them.
    assert f.runner.run().jobs == ()
    f.runner.assistant.settings = changed
    assert len(f.runner.run().jobs) == 1
    assert f.runner.run().jobs == ()


def test_reviewed_document_bytes_change_but_preparation_output_does_not_drive_context(preparation):
    f = preparation
    path = f.app_dir / "fictional-reviewed.pdf"
    path.write_bytes(b"fictional reviewed material one")
    f.runner.documents = (DocumentVariant(document_id="fictional-reviewed", kind=DocumentKind.RESUME,
                                          path=str(path), applicant_reviewed=True),)
    assert len(f.runner.run().jobs) == 1
    assert f.runner.run().jobs == ()
    path.write_bytes(b"fictional reviewed material two")
    assert len(f.runner.run().jobs) == 1
    assert f.runner.run().jobs == ()


def test_legacy_missing_context_needs_canonical_packet_and_is_consumed_once(preparation):
    f = preparation
    state = load(f)
    del state["postings"][-1][CONTEXT_KEY]
    save(f, state)
    assert len(f.runner.run().jobs) == 1
    assert f.runner.run().jobs == ()
    assert len(load(f)[CLAIMS_KEY]) == 1


@pytest.mark.parametrize("defect", ["missing_packet", "missing_review_id", "projection", "receipt", "result_identity"])
def test_legacy_rows_with_incomplete_or_uncertain_proof_never_release(preparation, defect):
    f = preparation
    state = load(f)
    row = state["postings"][-1]
    del row[CONTEXT_KEY]
    if defect == "missing_packet":
        with WorkflowStore(f.app_dir / "workflow.sqlite3", read_only=True) as store:
            packet = store._material_review_packet(store._candidate(
                row["result"]["review_run_id"], row["result"]["review_candidate_id"],
            ))
        Path(packet["packet_path"]).unlink()
    elif defect == "missing_review_id":
        row["result"]["review_run_id"] = ""
    elif defect == "projection":
        row["result"]["review_projection_pending"] = True
    elif defect == "receipt":
        row["result"]["receipt_path"] = "fictional-receipt.png"
    else:
        row["result"]["job_id"] = "different-fictional-job"
    save(f, state)
    before = f.path.read_bytes()
    assert f.runner.run().jobs == () and f.selected == []
    assert f.path.read_bytes() == before


def test_crash_consumes_claim_and_aba_cannot_reopen_it(preparation):
    f = preparation
    f.version[0] = "b" * 64

    def crash(_job):
        assert len(load(f)[CLAIMS_KEY]) == 1
        raise KeyboardInterrupt("fictional process stopped before terminal result")

    f.runner._process = crash
    with pytest.raises(KeyboardInterrupt):
        f.runner.run()
    assert len(load(f)["postings"]) == 1
    f.runner._process = f.process
    assert f.runner.run().jobs == ()
    f.version[0] = "a" * 64
    assert f.runner.run().jobs == ()
    f.version[0] = "b" * 64
    assert f.runner.run().jobs == () and f.selected == []


def test_failure_consumes_claim_and_does_not_open_another_automatic_failure_retry(preparation):
    f = preparation
    f.version[0] = "b" * 64
    f.runner._process = lambda job: JobResult(job.job_id, job.employer, job.role, "0/0", "failed", "WorkflowError")
    assert f.runner.run().jobs[0].status == "failed"
    f.version[0] = "c" * 64
    f.runner._process = f.process
    assert f.runner.run().jobs == () and f.selected == []


@pytest.mark.parametrize("reason", ["submit_watch_unverified", "submit_shaped_request_needs_review",
                                   "submit_request_seen_while_filling", "held_for_approval", "captcha_skipped"])
def test_expired_unsafe_history_cannot_be_overridden_by_newer_safe_preparation(preparation, reason):
    f = preparation
    state = load(f)
    old = json.loads(json.dumps(state["postings"][-1]))
    old["seen_at"] -= 48 * 3600
    old["result"]["reason"] = reason
    state["postings"].insert(0, old)
    save(f, state)
    f.version[0] = "b" * 64
    assert f.runner.run().jobs == () and f.selected == []


@pytest.mark.parametrize("status", ["submit_attempted", "submitted", "submit_unconfirmed", "possibly_submitted", "held_for_review"])
def test_tracker_remains_first_and_blocks_new_context(preparation, status, monkeypatch):
    f = preparation
    f.runner.tracker.record(f.job, status=status, reason="fictional earlier final action")
    f.version[0] = "b" * 64
    monkeypatch.setattr(f.runner, "_capture_preparation_context", lambda _job: pytest.fail("tracker was bypassed"))
    assert f.runner.run().jobs == ()


def test_missing_explicit_effective_pin_fails_closed(preparation, monkeypatch):
    f = preparation
    monkeypatch.delattr(fill_path, "effective_fill_path_sha256")
    f.version[0] = "b" * 64
    assert f.runner.run().jobs == () and f.selected == []


def test_approved_answer_fingerprint_is_stable_and_contains_no_values(tmp_path):
    bank = AnswerBank(tmp_path / "approved.json")
    empty = bank.fingerprint()
    approve(bank)
    changed = bank.fingerprint()
    assert changed != empty and len(changed) == 64 and "No" not in changed
    assert AnswerBank(bank.path).fingerprint() == changed
    approve(bank)
    assert bank.fingerprint() == changed
