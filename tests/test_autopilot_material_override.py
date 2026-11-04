# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Fictional old-cohort to new-profile preparations; no browser or model call."""
from __future__ import annotations

import hashlib
import json
from contextlib import contextmanager
from dataclasses import replace
from types import SimpleNamespace

import pytest
from test_autopilot import Page
from test_material_replacement import write_pdf
from test_workflow import FORM_PROFILE

from applypilot.answers import AnswerBank
from applypilot.autofill import FieldState
from applypilot.autopilot.review import ReviewQueue
from applypilot.autopilot.runner import AutopilotRunner, Posting
from applypilot.copilot import CopilotSettings, FormAssistant, JobContext
from applypilot.copilot.service import load_profile
from applypilot.identity import posting_id
from applypilot.profile_v2 import DocumentKind, DocumentVariant
from applypilot.workflow import WorkflowStore
from applypilot.workflow_material_replacement import replace_resume_material


class NativeAssistant:
    """Observe actual runner inputs and use the real pure planner, never claim a fill."""
    def __init__(self, app_dir, settings, fact_digest):
        self.settings, self.fact_digest = settings, fact_digest
        self.answer_bank = AnswerBank(app_dir / "fictional-answers.json")
        self.calls = []
        # A mutable scalar deliberately detects assistant copies that hide wrapper telemetry.
        self.completed_rpc = 0

    def run(self, page, profile, job, *, settings, documents):
        self.completed_rpc += 1
        fields = [FieldState("resume", job.url, "#resume", "input", "file", "Resume", required=True)]
        plan = FormAssistant(settings=self.settings, answer_bank=self.answer_bank).plan(
            fields, profile, job, documents=documents, source_fact_digest=self.fact_digest,
        ).to_dict()
        self.calls.append({"url": job.url, "documents": documents, "plan": plan,
                           "uploads_allowed": settings.allow_file_uploads})
        return {"plan": plan, "actions": [], "final_audits": []}


def cohort(tmp_path, *, confirmed=True, nine=False):
    settings = CopilotSettings(auto_submit=False, tailor_resume=True)
    old_profile = load_profile(FORM_PROFILE)
    master = write_pdf(tmp_path / "master-resume.pdf", "Fictional global master resume.")
    original = write_pdf(tmp_path / "original-tailored-resume.pdf", "Fictional original tailored resume.")
    combined = write_pdf(tmp_path / "combined-reviewed.pdf", "Fictional resume followed by research.")
    global_documents = (DocumentVariant(document_id="master-resume", kind=DocumentKind.RESUME,
                                        path=str(master), applicant_reviewed=True),)
    jobs = []
    for index in range(9 if nine else 1):
        employer = "Fictional Viking Research" if index == 0 else f"Fictional Employer {index}"
        url = f"https://job-boards.greenhouse.io/fictional{index}/jobs/{100 + index}"
        identity = posting_id(employer=employer, role="Research Intern", canonical_url=url,
                              requisition_id=str(100 + index))
        jobs.append(Posting(f"fictional-job-{index}", employer, "Research Intern", url, matched=True,
                            metadata={"posting_id": identity, "requisition_id": str(100 + index)}))
    old_queue = ReviewQueue(tmp_path, old_profile, settings, fact_profile=FORM_PROFILE,
                            resume_text="Fictional reviewed source resume.")
    old_assistant = FormAssistant(settings=settings, answer_bank=AnswerBank(tmp_path / "fictional-answers.json"))
    held_saved = None
    for index, job in enumerate(jobs):
        documents = global_documents if index else (
            DocumentVariant(document_id="original-tailored", kind=DocumentKind.RESUME,
                            path=str(original), applicant_reviewed=True),)
        fields = [FieldState("resume", job.url, "#resume", "input", "file", "Resume", required=True)]
        plan = old_assistant.plan(fields, old_profile, JobContext(job.url, job.employer, job.role),
                                  documents=documents, source_fact_digest=old_queue.facts.digest).to_dict()
        saved = old_queue(job, {"plan": plan, "actions": [], "final_audits": []},
                          SimpleNamespace(status="waiting", reason="fictional_unfilled_fixture"))
        if index == 0:
            held_saved = saved
    run_id, candidate_id = held_saved["run_id"], held_saved["candidate_id"]
    with WorkflowStore(tmp_path / "workflow.sqlite3") as store:
        row = store.connection.execute("SELECT * FROM workflow_candidates WHERE run_id=? AND candidate_id=?",
                                       (run_id, candidate_id)).fetchone()
        packet = json.loads(row["form_review_json"])
        hold = store.add_material_review_hold(
            run_id, candidate_id, packet_digest=packet["packet_digest"], reason_code="missing_combined_research_pdf",
            requirement="One PDF: resume first, research supplement second.", evidence_url=jobs[0].url,
        )
        replacement = replace_resume_material(store, run_id, candidate_id, expected_material_digest=row["material_digest"],
                                               expected_packet_digest=packet["packet_digest"], resume_pdf=combined)
        if confirmed:
            store.confirm_material_review(run_id, candidate_id, hold_id=hold["hold_id"],
                                           packet_digest=packet["packet_digest"],
                                           material_digest=replacement["material_digest"], applicant_confirmed_contents=True)
    new_raw = {**FORM_PROFILE, "personal": {"phone": "555-0199"}}
    new_profile = load_profile(new_raw)
    new_queue = ReviewQueue(tmp_path, new_profile, settings, fact_profile=new_raw,
                            resume_text="Fictional reviewed source resume.")
    assert new_queue.run_id != old_queue.run_id
    assistant = NativeAssistant(tmp_path, settings, new_queue.facts.digest)
    navigations = []

    @contextmanager
    def browser():
        navigations.append("opened")
        yield Page()

    task = AutopilotRunner(
        app_dir=tmp_path, discover=lambda: jobs, score=lambda _job: True, browser_context=browser,
        assistant=assistant, profile=new_profile,
        job_context=lambda job: JobContext(job.url, job.employer, job.role,
                                           requisition_id=str(job.metadata["requisition_id"])),
        settings=settings, documents=global_documents, review=new_queue,
    )
    old_profile_bytes = json.dumps(FORM_PROFILE).encode()
    (tmp_path / "profile.json").write_bytes(old_profile_bytes)
    task._record_seen(jobs)
    assert task._seen(jobs[0])
    (tmp_path / "profile.json").write_text(json.dumps(new_raw))
    assert not task._seen(jobs[0])
    return SimpleNamespace(task=task, assistant=assistant, jobs=jobs, navigations=navigations,
                           original=original, combined=combined, global_documents=global_documents,
                           packet_path=held_saved["packet_path"], replacement=replacement,
                           old_run_id=run_id, candidate_id=candidate_id, new_queue=new_queue)


def test_changed_profile_reprepares_nine_jobs_with_only_viking_using_exact_confirmed_pdf(tmp_path, monkeypatch):
    fixture = cohort(tmp_path, nine=True)
    packet_before = open(fixture.packet_path, "rb").read()
    original_before = fixture.original.read_bytes()
    combined_before = fixture.combined.read_bytes()
    # If tailoring ever tries to read a posting or render a replacement, fail;
    # the existing no-sidecar hook must preserve these fixtures as-is.
    from applypilot.resume_tailor import hook
    monkeypatch.setattr(hook, "_posting", lambda *_a, **_kw: pytest.fail("reviewed PDF entered tailoring"))
    summary = fixture.task.run()
    assert len(summary.jobs) == 9 and len(fixture.assistant.calls) == 9
    assert fixture.assistant.completed_rpc == 9
    assert fixture.task.assistant is fixture.assistant and fixture.assistant.settings.tailor_resume is True
    calls = {call["url"]: call for call in fixture.assistant.calls}
    viking = calls[fixture.jobs[0].url]
    assert viking["plan"]["documents"]["resume"]["path"] == str(fixture.combined)
    assert viking["plan"]["documents"]["resume"]["sha256"] == hashlib.sha256(combined_before).hexdigest()
    assert viking["uploads_allowed"] is True
    for job in fixture.jobs[1:]:
        assert calls[job.url]["documents"] == fixture.global_documents
        assert calls[job.url]["plan"]["documents"]["resume"]["path"] == fixture.global_documents[0].path
    assert fixture.original.read_bytes() == original_before and fixture.combined.read_bytes() == combined_before
    assert open(fixture.packet_path, "rb").read() == packet_before
    assert all(job.verified_fields == 0 and job.status == "waiting" for job in summary.jobs)
    with WorkflowStore(tmp_path / "workflow.sqlite3", read_only=True) as store:
        row = store.connection.execute("SELECT material_paths_json FROM workflow_candidates WHERE run_id=? AND candidate_id=?",
                                       (fixture.new_queue.run_id, fixture.candidate_id)).fetchone()
        assert json.loads(row[0]) == {"resume_pdf": str(fixture.combined)}
        assert store.connection.execute("SELECT COUNT(*) FROM workflow_submission_registry").fetchone()[0] == 0
        assert store.connection.execute("SELECT COUNT(*) FROM workflow_approvals").fetchone()[0] == 0


@pytest.mark.parametrize("defect", ["unconfirmed", "changed", "missing", "sidecar", "identity", "url", "newer_unconfirmed"])
def test_unusable_override_stops_before_browser_fill_or_preparation_mutation(tmp_path, defect):
    fixture = cohort(tmp_path, confirmed=defect != "unconfirmed")
    job = fixture.jobs[0]
    if defect == "changed":
        write_pdf(fixture.combined, "Unreviewed changed contents.")
    elif defect == "missing":
        fixture.combined.unlink()
    elif defect == "sidecar":
        fixture.combined.with_suffix(".json").write_text("{}")
    elif defect == "identity":
        job = replace(job, metadata={**job.metadata, "posting_id": "posting-v1-" + "f" * 64})
    elif defect == "url":
        job = replace(job, url="https://job-boards.greenhouse.io/different/jobs/999")
    elif defect == "newer_unconfirmed":
        with WorkflowStore(tmp_path / "workflow.sqlite3") as store:
            replace_resume_material(store, fixture.old_run_id, fixture.candidate_id,
                                    expected_material_digest=fixture.replacement["material_digest"],
                                    expected_packet_digest=fixture.replacement["packet_digest"],
                                    resume_pdf=write_pdf(tmp_path / "newer-unconfirmed.pdf", "A second unreviewed PDF."))
    with WorkflowStore(tmp_path / "workflow.sqlite3", read_only=True) as store:
        before = tuple(store.connection.iterdump())
    packet_before = open(fixture.packet_path, "rb").read()
    result = fixture.task._process(job)
    assert result.status == "waiting" and result.reason == "material_replacement_requires_review"
    assert fixture.navigations == [] and fixture.assistant.calls == [] and fixture.assistant.completed_rpc == 0
    assert open(fixture.packet_path, "rb").read() == packet_before
    with WorkflowStore(tmp_path / "workflow.sqlite3", read_only=True) as store:
        assert tuple(store.connection.iterdump()) == before


def test_missing_expected_history_never_bootstraps_or_opens_a_browser(tmp_path):
    fixture = cohort(tmp_path)
    for suffix in ("", "-wal", "-shm"):
        path = tmp_path / ("workflow.sqlite3" + suffix)
        if path.exists():
            path.unlink()
    result = fixture.task._process(fixture.jobs[0])
    assert result.status == "waiting" and fixture.navigations == [] and fixture.assistant.calls == []
    assert not (tmp_path / "workflow.sqlite3").exists()
