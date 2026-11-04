# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""An explicit preparation review reaches normal dry-run and approval gates."""

import json
from dataclasses import asdict
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest
from typer.testing import CliRunner

from applypilot import cli, config
from applypilot.autofill import FieldState
from applypilot.autonomy.first_party import CachedFirstPartyVerifier
from applypilot.autonomy.models import RoleCandidate
from applypilot.autopilot import runtime
from applypilot.autopilot.runner import Posting
from applypilot.copilot import CopilotSettings, JobContext
from applypilot.workflow import WorkflowStore

URL = "https://jobs.lever.co/fixture/analytics-intern"
TITLE = "Business Analytics Intern"


@pytest.fixture
def handoff(tmp_path, monkeypatch):
    for name, value in {"APP_DIR": tmp_path, "PROFILE_PATH": tmp_path / "profile.json",
                        "RESUME_PATH": tmp_path / "resume.txt", "RESUME_PDF_PATH": tmp_path / "resume.pdf",
                        "DB_PATH": tmp_path / "tracker.sqlite3"}.items():
        monkeypatch.setattr(config, name, value)
    raw = {"personal": {"full_name": "Fixture Candidate", "phone": "512-555-0100"},
           "work_authorization": {"legally_authorized_to_work": True, "require_sponsorship": False},
           "availability": {"earliest_start_date": "2027-06-01", "preferred_locations": ["Austin, TX"]},
           "experience": {"target_role": "data analytics internships", "education_level": "Bachelor of Business Analytics"}}
    config.PROFILE_PATH.write_text(json.dumps(raw))
    config.RESUME_PATH.write_text("Fixture Candidate\nBachelor of Business Analytics\nPython and SQL")
    config.RESUME_PDF_PATH.write_bytes(b"%PDF-1.4\nfixture master")
    CopilotSettings(tailor_resume=False).save(tmp_path)
    monkeypatch.setattr(cli, "_bootstrap_config_only", lambda: None)
    runner = runtime.build_runner()
    job = Posting("fixture", "Fixture", TITLE, URL, matched=True, metadata={"location": "Austin, TX"})
    field = FieldState("phone", URL, "#phone", "input", "tel", "Phone", required=True)
    plan = runner.assistant.plan([field], runner.profile, JobContext(URL, "Fixture", TITLE),
                                 documents=runner.documents).to_dict()
    saved = runner.review(job, {"plan": plan, "final_audits": [{"field": {"field_id": "phone"}, "status": "filled"}]},
                          SimpleNamespace(status="ready_to_submit", reason=""))
    snapshot = tmp_path / "snapshot.json"
    snapshot.write_text(json.dumps({"url": URL + "/apply", "fields": [{**asdict(field), "frame_url": URL + "/apply"}]}))
    navigation = tmp_path / "navigation.txt"
    navigation.write_text("Observed Apply from the official posting to its application")
    role = RoleCandidate(company="Fixture", title=TITLE, official_url=URL, location="Austin, TX")
    now = datetime.now(UTC)
    verification = tmp_path / "verification.json"
    payload = {"schema_version": CachedFirstPartyVerifier.SCHEMA_VERSION, "candidate_id": role.candidate_id,
               "requested_url": URL, "evidence": {
                   "official_url": URL, "fetched_at": now.isoformat(), "first_party": True, "resolved": True,
                   "open_state": True, "posted_date": (now - timedelta(days=1)).date().isoformat(),
                   "updated_date": None, "start_window": None, "status_code": 200, "title": TITLE,
                   "description": "Business analytics internship in Austin, TX. Analyze data using Python and SQL. Bachelor's degree in Business Analytics required.",
                   "evidence": ["isolated fictional open posting"], "provider_error": "",
                   "opportunity_kind": "posted_employment", "application_surface": "provider_requisition", "requisition_id": "",
               }}
    verification.write_text(json.dumps(payload))
    args = ["copilot", "resume-preparation", "--run-id", saved["run_id"], "--candidate", saved["candidate_id"],
            "--snapshot", str(snapshot), "--verification", str(verification),
            "--reviewed-application-url", URL + "/apply", "--navigation-evidence", str(navigation)]
    return saved, args, payload, verification


def test_actual_cli_resume_reaches_normal_dry_run_then_explicit_fictional_approval(tmp_path, handoff):
    saved, args, _evidence, _verification = handoff
    runner = CliRunner()
    resumed = runner.invoke(cli.app, args)
    assert resumed.exit_code == 0, resumed.output
    plan = json.loads(resumed.output)
    assert plan["submission_authorized"] is False and plan["required_unresolved"] == []
    bound_plan = json.loads(Path(plan["plan_path"]).read_text())
    assert bound_plan["source_fact_digest"]
    assert bound_plan["fields"][0]["frame_url"] == bound_plan["application_binding"]["application_url"] == URL + "/apply"
    with WorkflowStore(tmp_path / "workflow.sqlite3") as store:
        assert store.candidate_status(saved["run_id"], saved["candidate_id"])["state"] == "materials_ready"
        assert store.connection.execute("SELECT COUNT(*) FROM workflow_attempts").fetchone()[0] == 0
        assert store.connection.execute("SELECT COUNT(*) FROM workflow_approvals").fetchone()[0] == 0
    base = ["--run-id", saved["run_id"], "--candidate", saved["candidate_id"]]
    requested = runner.invoke(cli.app, ["copilot", "dry-run", *base])
    assert requested.exit_code == 0, requested.output
    request_path = json.loads(requested.output)["requests"][0]
    request = json.loads(Path(request_path).read_text())
    evidence = tmp_path / "fictional-review.png"
    evidence.write_bytes(b"isolated synthetic browser review evidence")
    response = {key: request[key] for key in ("schema_version", "request_id", "run_id", "candidate_id", "mode",
                                             "material_digest", "form_fact_digest", "copilot_plan_digest")}
    response.update(status="dry_run_verified", final_submission_performed=False, review_page_reached=True,
                    evidence_artifacts=[str(evidence)])
    response_path = tmp_path / "response.json"
    response_path.write_text(json.dumps(response))
    imported = runner.invoke(cli.app, ["copilot", "dry-run", *base, "--request", request_path, "--response", str(response_path)])
    assert imported.exit_code == 0, imported.output
    with WorkflowStore(tmp_path / "workflow.sqlite3") as store:
        assert store.connection.execute("SELECT COUNT(*) FROM workflow_attempts").fetchone()[0] == 0
    approved = runner.invoke(cli.app, ["copilot", "approve", *base, "--plan-digest", plan["sha256"]])
    assert approved.exit_code == 0, approved.output
    with WorkflowStore(tmp_path / "workflow.sqlite3") as store:
        history = store.candidate_history(saved["run_id"], saved["candidate_id"])
        assert [attempt["status"] for attempt in history["attempts"]] == ["approved"]
        assert store.connection.execute("SELECT COUNT(*) FROM workflow_submission_registry").fetchone()[0] == 0


@pytest.mark.parametrize("failure", ["unknown_phone", "changed_resume", "closed", "navigation", "changed_material", "wrong_title"])
def test_resume_keeps_existing_fact_posting_navigation_and_material_gates(tmp_path, handoff, failure):
    saved, args, evidence, verification = handoff
    if failure == "unknown_phone":
        raw = json.loads(config.PROFILE_PATH.read_text())
        raw["personal"]["phone"] = "UNKNOWN"
        config.PROFILE_PATH.write_text(json.dumps(raw))
    elif failure == "changed_resume":
        config.RESUME_PATH.write_text("changed after preparing")
    elif failure == "changed_material":
        config.RESUME_PDF_PATH.write_bytes(b"changed after preparing")
    elif failure == "closed":
        evidence["evidence"]["open_state"] = False
        verification.write_text(json.dumps(evidence))
    elif failure == "wrong_title":
        evidence["evidence"]["title"] = "Different Analytics Intern"
        verification.write_text(json.dumps(evidence))
    else:
        args = args[:-4]  # no explicit navigation approval/evidence

    response = CliRunner().invoke(cli.app, args)

    assert response.exit_code != 0
    with WorkflowStore(tmp_path / "workflow.sqlite3") as store:
        assert store.candidate_status(saved["run_id"], saved["candidate_id"])["state"] == "review_required"
        assert store.connection.execute("SELECT COUNT(*) FROM workflow_attempts").fetchone()[0] == 0
        assert store.connection.execute("SELECT COUNT(*) FROM workflow_approvals").fetchone()[0] == 0
