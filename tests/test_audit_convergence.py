# SPDX-License-Identifier: AGPL-3.0-only
"""Pure wizard proofs retain native frame/Document identity without a browser."""
from dataclasses import replace
from types import SimpleNamespace

import pytest

from applypilot.autofill import AutofillSettings, FieldAction, FieldState, FieldStatus
from applypilot.autofill.bindings import FrameBindings
from applypilot.autopilot.submit import _plan_reason
from applypilot.copilot import service
from applypilot.copilot.service import FieldProposal, FormAssistant, FormPlan, JobContext
from applypilot.copilot.settings import CopilotSettings
from applypilot.profile_v2 import ProfileV2

JOB = JobContext("https://jobs.example.test/apply/123", "Example", "Engineer", location="US")
VALUES = {"contact": "Ada", "resume": "/synthetic/reviewed.pdf", "first-step": "Lovelace",
          "second-step": "ada@example.test"}


class DocumentHandle:
    def __init__(self, document):
        self.document = document

    def dispose(self):
        pass


class Frame:
    url = JOB.url

    def __init__(self):
        self.document = object()

    def evaluate_handle(self, script):
        assert script == "() => document"
        return DocumentHandle(self.document)

    def evaluate(self, script, value):
        if script == "captured => captured === document":
            return value.document is self.document
        assert script == "([old, current]) => old === current && current === document"
        return value[0].document is value[1].document is self.document


class Assistant(FormAssistant):
    def plan(self, fields, profile, job, **kwargs):
        proposals = tuple(FieldProposal(
            field.field_id, field.label, field.selector, field.frame_url,
            "documents.resume" if field.control_type == "file" else "contact.first_name",
            "ready", "explicit reviewed profile value", field.required, VALUES[field.field_id],
            control_type=field.control_type,
        ) for field in fields if field.field_id != "narrative")
        narratives = [field for field in fields if field.field_id == "narrative"]
        if narratives:
            grounded = super().plan(narratives, profile, job, **kwargs)
            return replace(grounded, fields=(*proposals, *grounded.fields))
        return FormPlan(job, proposals, None, "synthetic-profile")


def run_wizard(monkeypatch, scenario="normal", *, state=None):
    page = SimpleNamespace(url=JOB.url, frames=[Frame()], step=0)

    class Engine:
        def __init__(self, page, settings):
            self.page, self.settings = page, settings
            self.discovery_errors, self.discovery_gates = [], []
            self.bindings = FrameBindings(page)
            self.writes = []

        def discover(self):
            contact = FieldState("contact", JOB.url, "#contact", "input", "text", "First name", True,
                                 stable_key="#contact")
            resume = FieldState("resume", JOB.url, "#resume", "input", "file", "Resume/CV", True,
                                stable_key="#resume")
            if page.step and scenario == "changed-selector":
                contact = replace(contact, selector="#replacement", stable_key="#replacement")
            if page.step and scenario == "changed-question":
                contact = replace(contact, label="Different question")
            if page.step and scenario == "changed-upload-label":
                resume = replace(resume, label="Resume/CV reviewed.pdf", nearby_text="reviewed.pdf Uploaded")
            identifier = "second-step" if page.step else "first-step"
            fields = [FieldState(identifier, JOB.url, "#" + identifier, "input", "text", identifier, True)]
            if not page.step or scenario not in {"unique-new-document", "stale-before-next"}:
                fields[:0] = [contact, resume]
            if scenario == "grounded":
                fields.append(FieldState("narrative", JOB.url, "#why", "textarea", "textarea",
                                         "Why do you want to join Example?", True, stable_key="#why"))
            snapshot = self.bindings.capture_frame(page.frames[0])
            for field in fields:
                self.bindings.bind(field, snapshot)
            if scenario == "failed-context-reason" and len(self.writes) == 3 and not getattr(self, "replaced", False):
                page.frames[0].document = object()
                self.replaced = True
            return fields

        def enumerate_options(self, fields):
            return fields

        def _frame(self, field):
            return self.bindings.validate_resolution(field, page.frames[field.frame_index])

        def same_context(self, old, current):
            return self.bindings.same_context(old, current)

        def _write(self, field, value):
            self._frame(field)
            self.writes.append((page.step, field.field_id))
            if page.step and scenario == "contact-write-fails" and field.field_id == "contact":
                return FieldAction(field, FieldStatus.FAILED, "readback_mismatch", value, "changed")
            if page.step and scenario == "upload-recovers" and field.field_id == "resume":
                return FieldAction(field, FieldStatus.FAILED, "upload_not_finished", value, [])
            return FieldAction(field, FieldStatus.FILLED, "verified", value, value)

        def verify(self, field, expected):
            self._frame(field)
            if page.step and scenario in {"contact-fails", "resume-fails"}:
                if field.field_id == scenario.removesuffix("-fails"):
                    return FieldAction(field, FieldStatus.FAILED, "readback_mismatch", expected, "changed")
            return FieldAction(field, FieldStatus.FILLED, "verified", expected, expected)

        def _open_next_tab(self, visited):
            if not page.step and scenario == "stale-before-next":
                page.frames[0].document = object()
            return False

        def _observed_page(self):
            return str(page.step)

        def _click_named_button(self, names):
            if page.step:
                return False
            page.step = 1
            if scenario in {"new-document", "unique-new-document", "unexpected-document"}:
                page.frames[0].document = object()
            if scenario == "new-frame":
                page.frames[0] = Frame()
            return True

        def _await_page_change(self, before, timeout):
            return scenario != "unexpected-document"

    monkeypatch.setattr(service, "AutofillEngine", Engine)
    monkeypatch.setattr(service, "detect_account_gate", lambda *args: None)
    profile = ProfileV2.model_validate({"experience": [{"organization": "Example Labs", "title": "Engineer",
                                                        "bullets": [{"source": "Built Python tools."}]}]})
    result = Assistant(settings=CopilotSettings(automatic_grounded_narratives=True)).run(page, profile, JOB, settings=AutofillSettings(
        dry_run=False, fill_all_pages=True, auto_continue=True, allow_file_uploads=True,
    ))
    if state is not None:
        state["next_count"] = page.step
    return result


def test_persistent_same_document_controls_converge_to_unique_current_proof(monkeypatch):
    result = run_wizard(monkeypatch)
    assert not result.get("blocked")
    assert _plan_reason(result["plan"], result["final_audits"]) is None
    assert len(result["audit_history"]) == 6
    assert len(result["final_audits"]) == 4
    assert len(result["filled_claims"]) == 6
    assert len({audit["field"]["field_id"] for audit in result["final_audits"]}) == 4
    assert result["submission_authorized"] is False


def test_converged_narrative_still_passes_the_strict_unique_grounded_proof_gate(monkeypatch):
    result = run_wizard(monkeypatch, "grounded")
    profile = ProfileV2.model_validate({"experience": [{"organization": "Example Labs", "title": "Engineer",
                                                        "bullets": [{"source": "Built Python tools."}]}]})
    assert not result.get("blocked")
    assert len([audit for audit in result["final_audits"] if audit["field"]["field_id"] == "narrative"]) == 1
    assert _plan_reason(result["plan"], result["final_audits"], profile=profile, job=JOB,
                        allow_grounded_narratives=True) is None


@pytest.mark.parametrize("scenario", ["contact-fails", "resume-fails"])
def test_latest_same_context_failure_replaces_proof_but_retains_write_claims(monkeypatch, scenario):
    result = run_wizard(monkeypatch, scenario)
    identifier = scenario.removesuffix("-fails")
    history = [audit["status"] for audit in result["audit_history"] if audit["field"]["field_id"] == identifier]
    assert history == ["filled", "failed"]
    current, = [audit for audit in result["final_audits"] if audit["field"]["field_id"] == identifier]
    assert current["status"] == "failed"
    assert any(claim["field"]["field_id"] == identifier and claim["status"] == "filled"
               for claim in result["filled_claims"])
    assert result["blocked"] == "write_verification_requires_review"
    assert _plan_reason(result["plan"], result["final_audits"]) == "field_not_verified"


def test_positive_same_context_upload_recovery_retains_one_current_proof(monkeypatch):
    result = run_wizard(monkeypatch, "upload-recovers")
    assert any(action["status"] == "failed" and action["field"]["field_id"] == "resume" for action in result["actions"])
    assert not result.get("blocked")
    assert result["plan"]["required_unresolved"] == []
    current, = [audit for audit in result["final_audits"] if audit["field"]["field_id"] == "resume"]
    assert current["status"] == "filled"
    assert _plan_reason(result["plan"], result["final_audits"]) is None


def test_later_failed_write_cannot_leave_an_earlier_positive_audit_authoritative(monkeypatch):
    result = run_wizard(monkeypatch, "contact-write-fails")
    current, = [audit for audit in result["final_audits"] if audit["field"]["field_id"] == "contact"]
    assert current["status"] == "failed"
    original, = [claim for claim in result["filled_claims"] if claim["field"]["field_id"] == "contact"]
    assert original["status"] == "filled" and original["observed"] == "Ada"
    assert "contact" in result["plan"]["required_unresolved"]


def test_committed_upload_label_changes_keep_existing_semantic_equivalence(monkeypatch):
    result = run_wizard(monkeypatch, "changed-upload-label")
    assert not result.get("blocked")
    assert _plan_reason(result["plan"], result["final_audits"]) is None


@pytest.mark.parametrize("scenario", ["new-document", "new-frame", "changed-selector", "changed-question"])
def test_reused_field_id_cannot_transfer_old_proof_to_another_identity(monkeypatch, scenario):
    result = run_wizard(monkeypatch, scenario)
    assert result["blocked"] == "write_verification_requires_review"
    current, = [audit for audit in result["final_audits"] if audit["field"]["field_id"] == "contact"]
    assert current["status"] == "failed"
    proposal, = [field for field in result["plan"]["fields"] if field["field_id"] == "contact"]
    assert proposal["state"] == "needs_review" and proposal["required"]
    assert "contact" in result["plan"]["required_unresolved"]
    assert any(claim["field"]["field_id"] == "contact" and claim["field"]["selector"] == "#contact"
               and claim["status"] == "filled" for claim in result["filled_claims"])
    assert _plan_reason(result["plan"], result["final_audits"]) is not None


def test_authorized_next_preserves_retired_proofs_when_new_document_uses_distinct_ids(monkeypatch):
    result = run_wizard(monkeypatch, "unique-new-document")
    assert not result.get("blocked")
    assert len(result["final_audits"]) == 4
    assert _plan_reason(result["plan"], result["final_audits"]) is None


def test_unconfirmed_document_transition_cannot_retire_old_positive_proofs(monkeypatch):
    result = run_wizard(monkeypatch, "unexpected-document")
    assert result["blocked"] == "navigation_did_not_change_the_observed_page"
    assert all(audit["status"] == "failed" for audit in result["final_audits"])
    assert len(result["filled_claims"]) == 3
    assert all(claim["status"] == "filled" for claim in result["filled_claims"])


def test_document_changed_before_next_cannot_be_laundered_by_distinct_later_ids(monkeypatch):
    state = {}
    result = run_wizard(monkeypatch, "stale-before-next", state=state)
    assert state["next_count"] == 0
    assert result["blocked"] == "write_verification_requires_review"
    assert all(audit["status"] == "failed" for audit in result["final_audits"])
    assert len(result["filled_claims"]) == 3
    assert all(claim["status"] == "filled" for claim in result["filled_claims"])
    assert result["plan"]["required_unresolved"]
    assert _plan_reason(result["plan"], result["final_audits"]) is not None


def test_existing_failed_native_audit_reason_survives_final_context_convergence(monkeypatch):
    result = run_wizard(monkeypatch, "failed-context-reason")
    assert result["blocked"] == "write_verification_requires_review"
    assert all(audit["status"] == "failed" and audit["reason"] == "control_context_changed_after_other_writes"
               for audit in result["final_audits"])
    assert len(result["filled_claims"]) == 3
    assert all(claim["status"] == "filled" for claim in result["filled_claims"])
