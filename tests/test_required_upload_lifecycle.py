# SPDX-License-Identifier: AGPL-3.0-only
"""A failed real upload cannot disappear from required completion evidence."""
from types import SimpleNamespace

import pytest

from applypilot.autofill import AutofillSettings, FieldAction, FieldState, FieldStatus
from applypilot.copilot import service
from applypilot.copilot.service import FieldProposal, FormAssistant, FormPlan, JobContext
from applypilot.profile_v2 import ProfileV2

JOB = JobContext("https://jobs.example.test/apply/123", "Example", "Engineer", location="US")


class Assistant(FormAssistant):
    def plan(self, fields, profile, job, **kwargs):
        return FormPlan(job, tuple(FieldProposal(
            field.field_id, field.label, field.selector, field.frame_url, "documents.resume" if field.control_type == "file" else "contact.first_name",
            "ready", "explicit reviewed profile value", field.required,
            "/fictional/reviewed.pdf" if field.control_type == "file" else "Ada", control_type=field.control_type,
        ) for field in fields), None, "synthetic-profile")


def run_case(monkeypatch, *, disappears=True, recovers=False, control_type="file"):
    upload = FieldState("upload", JOB.url, "#resume", "input", control_type, "Resume/CV", True)
    name = FieldState("name", JOB.url, "#name", "input", "text", "First name", True)

    class Engine:
        def __init__(self, page, settings):
            self.page, self.settings = page, settings
            self.failed = False
            self.discovery_errors = []
            self.discovery_gates = []

        def discover(self):
            return [name] if self.failed and disappears else [upload, name]

        def enumerate_options(self, fields):
            return fields

        def _write(self, field, value):
            if field.field_id == "upload":
                self.failed = True
                return FieldAction(field, FieldStatus.FAILED, "readback_mismatch", value, [])
            return FieldAction(field, FieldStatus.FILLED, "verified", value, value)

        def _frame(self, field):
            return object()

        def same_context(self, old, current):
            return True

        def verify(self, field, expected):
            status = FieldStatus.FILLED if field.field_id != "upload" or recovers else FieldStatus.FAILED
            return FieldAction(field, status, "verified" if status == FieldStatus.FILLED else "readback_mismatch", expected, expected)

    monkeypatch.setattr(service, "AutofillEngine", Engine)
    monkeypatch.setattr(service, "detect_account_gate", lambda *_args: None)
    return Assistant().run(SimpleNamespace(url=JOB.url), ProfileV2(), JOB,
                           settings=AutofillSettings(dry_run=False, fill_all_pages=False))


def test_failed_required_upload_remains_unresolved_after_input_disappears(monkeypatch):
    result = run_case(monkeypatch)
    assert result["plan"]["required_unresolved"] == ["upload"]
    assert any(field["field_id"] == "upload" and field["state"] == "needs_review" for field in result["plan"]["fields"])
    assert result["blocked"] == "write_verification_requires_review"
    assert any(audit["field"]["field_id"] == "upload" and audit["status"] == "failed" for audit in result["final_audits"])


def test_later_positive_upload_readback_resolves_the_same_observed_slot(monkeypatch):
    result = run_case(monkeypatch, disappears=False, recovers=True)
    assert not result.get("blocked")
    assert result["plan"]["required_unresolved"] == []
    assert all(field["state"] == "ready" for field in result["plan"]["fields"])
    assert any(audit["field"]["field_id"] == "upload" and audit["status"] == "filled" for audit in result["final_audits"])


def test_unrelated_conditional_text_disappearance_does_not_create_an_upload_hold(monkeypatch):
    result = run_case(monkeypatch, control_type="text")
    assert result["plan"]["required_unresolved"] == []
    assert not result.get("blocked")


@pytest.mark.parametrize("pending", [["education.1"], ["profile.education.1"]])
def test_history_pending_markers_preserve_source_namespace(pending):
    from applypilot.autofill.history import history_answer

    value = ProfileV2.model_validate({"education": [{"institution": "First"}, {"institution": "Second"}], "review_required": pending})
    field = FieldState("school", JOB.url, "#school", "input", "text", "School", True,
                       history_group="education", history_index=1)
    assert history_answer(field, value).value is None
