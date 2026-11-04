# SPDX-License-Identifier: AGPL-3.0-only
"""Synthetic private preparations retain evidence without granting authority."""
import json
from copy import deepcopy
from dataclasses import asdict
from pathlib import Path
from types import SimpleNamespace

import pytest

from applypilot import config
from applypilot.autofill import FieldAction, FieldState, FieldStatus
from applypilot.autopilot.review import ReviewQueue
from applypilot.autopilot.runner import Posting
from applypilot.copilot.service import FieldProposal, FormPlan, JobContext, digest
from applypilot.copilot.settings import CopilotSettings
from applypilot.profile_v2 import ProfileV2
from applypilot.workflow import WorkflowStore

URL = "https://jobs.lever.co/fixture/packet-retention"
JOB = Posting("packet-retention", "Fixture", "Engineer", URL, matched=True)
FAILURE = "control_context_changed_after_other_writes"


@pytest.fixture
def preparation(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "APP_DIR", tmp_path)
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "tracker.sqlite3")
    profile = ProfileV2.model_validate({"contact": {
        "full_name": "Fixture Candidate", "email": "candidate@example.test",
    }})
    settings = CopilotSettings(tailor_resume=False)
    fields = [FieldState("name", URL, "#name", "input", "text", "Full name", True),
              FieldState("email", URL, "#email", "input", "email", "Email", True)]
    values = [profile.contact.full_name, profile.contact.email]
    plan = FormPlan(JobContext(URL, "Fixture", "Engineer"), tuple(FieldProposal(
        field.field_id, field.label, field.selector, field.frame_url, "contact." + field.field_id,
        "ready", "explicit reviewed profile value", True, value, control_type=field.control_type,
    ) for field, value in zip(fields, values, strict=True)), None, digest(profile.model_dump(mode="json"))).to_dict()
    writes = [asdict(FieldAction(field, FieldStatus.FILLED, "verified", value, value))
              for field, value in zip(fields, values, strict=True)]
    failure = asdict(FieldAction(fields[0], FieldStatus.FAILED, FAILURE, values[0]))
    output = {"plan": plan, "actions": [*deepcopy(writes), deepcopy(writes[0]), deepcopy(failure)],
              "filled_claims": [*deepcopy(writes), deepcopy(writes[0])],
              "final_audits": [deepcopy(failure), deepcopy(writes[1])],
              "audit_history": [*deepcopy(writes), deepcopy(failure)],
              "blocked": "write_verification_requires_review"}
    result = SimpleNamespace(status="waiting", reason="write_verification_requires_review")
    return SimpleNamespace(app_dir=tmp_path, profile=profile, settings=settings, output=output, result=result)


def save(preparation, output=None):
    queue = ReviewQueue(preparation.app_dir, preparation.profile, preparation.settings)
    saved = queue(JOB, preparation.output if output is None else output, preparation.result)
    path = Path(saved["packet_path"])
    return saved, path, json.loads(path.read_text())


def normalized(value):
    return json.loads(json.dumps(value))


def test_original_claims_and_failed_audit_history_survive_private_roundtrip_and_restart(preparation):
    saved, path, packet = save(preparation)
    before = path.read_bytes()
    for key in ("plan", "actions", "final_audits", "audit_history", "filled_claims"):
        assert packet[key] == normalized(preparation.output[key])
    assert [claim["field"]["field_id"] for claim in packet["filled_claims"]] == ["name", "email", "name"]
    assert all(claim["status"] == "filled" for claim in packet["filled_claims"])
    assert [audit["status"] for audit in packet["audit_history"]] == ["filled", "filled", "failed"]
    assert packet["final_audits"][0]["status"] == "failed"
    assert packet["final_audits"][0]["reason"] == FAILURE
    assert packet["status"] == "waiting" and packet["submission_authorized"] is False
    assert path.stat().st_mode & 0o777 == 0o600
    again, restarted_path, restarted = save(preparation)
    assert again["packet_path"] == saved["packet_path"]
    assert restarted_path.read_bytes() == before and restarted == packet
    with WorkflowStore(preparation.app_dir / "workflow.sqlite3") as store:
        row, = store.queue(saved["run_id"])
        assert row["state"] == "review_required" and row["attempts"] == []
        assert row["form_review"]["packet_digest"] == digest(packet)
        assert store.connection.execute("SELECT COUNT(*) FROM workflow_approvals").fetchone()[0] == 0
        assert store.connection.execute("SELECT COUNT(*) FROM workflow_submission_registry").fetchone()[0] == 0
        assert store.connection.execute("SELECT form_review_digest FROM workflow_candidates").fetchone()[0] == ""


def test_later_history_creates_a_new_packet_without_rewriting_or_concatenating_old_evidence(preparation):
    _saved, original_path, original = save(preparation)
    original_bytes = original_path.read_bytes()
    later = deepcopy(preparation.output)
    later["audit_history"].append(deepcopy(later["audit_history"][-1]))
    _updated, later_path, packet = save(preparation, later)
    assert later_path != original_path and later_path.is_file()
    assert original_path.read_bytes() == original_bytes
    assert packet["audit_history"] == normalized(later["audit_history"])
    assert packet["audit_history"][:-1] == original["audit_history"]
    for key in ("filled_claims", "plan", "actions", "final_audits"):
        assert packet[key] == original[key]
    assert packet["submission_authorized"] is False and packet["status"] == "waiting"
    assert later_path.stat().st_mode & 0o777 == 0o600


@pytest.mark.parametrize("present", [(), ("audit_history",), ("filled_claims",), ("audit_history", "filled_claims")])
def test_absent_input_evidence_stays_absent_and_present_empty_lists_stay_present(preparation, present):
    output = deepcopy(preparation.output)
    for key in ("audit_history", "filled_claims"):
        output.pop(key)
    output.update(dict.fromkeys(present, []))
    _saved, _path, packet = save(preparation, output)
    for key in ("audit_history", "filled_claims"):
        if key in present:
            assert key in packet and packet[key] == []
        else:
            assert key not in packet
