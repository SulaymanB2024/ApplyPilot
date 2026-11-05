# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Pure fail-only diagnostics: original decisions remain the scoring evidence."""
from __future__ import annotations

import json
from dataclasses import FrozenInstanceError, asdict, replace
from types import SimpleNamespace

import pytest
from test_upload_controls import Engine, Frame, observed

from applypilot.autofill.models import FieldAction, FieldStatus
from applypilot.autofill.upload_controls import (
    _FAILURE_SNAPSHOT_SCRIPT,
    _READ_SCRIPT,
    NativeUploadControls,
)
from applypilot.copilot.service import _ConvergedAudits


@pytest.fixture
def harness(monkeypatch, tmp_path):
    clock = [0.0]
    monkeypatch.setattr("applypilot.autofill.upload_controls.time.monotonic", lambda: clock[0])
    frame, uploads = Frame(clock), NativeUploadControls()
    engine = Engine(frame)
    path = tmp_path / "synthetic-private-name.pdf"
    path.write_bytes(b"%PDF-1.4\n% Synthetic fixture only\n%%EOF\n")
    field, container, control = observed((frame, engine, uploads, path), kind="input")
    frame.states[container] = [{"found": True, "files": [], "native_current": True, "native_files": [],
                                "uploading": False, "upload_error": False, "completed": False, "completed_files": []}]
    result = SimpleNamespace(frame=frame, engine=engine, uploads=uploads, path=path, field=field,
                             container=container, control=control, probes=[], forced_read=None,
                             snapshot={"native_document_current": True, "container_connected": True,
                                       "container_document_current": True, "container_visible": True,
                                       "control_connected": True, "control_owned": True,
                                       "control_disabled": False, "native_file_count": 0,
                                       "native_files_match_expected": False})
    original = frame.evaluate

    def evaluate(script, arg):
        if script == _FAILURE_SNAPSHOT_SCRIPT:
            result.probes.append(arg)
            if isinstance(result.snapshot, Exception):
                raise result.snapshot
            return dict(result.snapshot)
        if script == _READ_SCRIPT and result.forced_read is not None:
            return dict(result.forced_read)
        return original(script, arg)

    monkeypatch.setattr(frame, "evaluate", evaluate)
    return result


def _filename_only(harness):
    state = {"found": True, "files": [harness.path.name], "native_current": True, "native_files": [],
             "uploading": False, "upload_error": False, "completed": False, "completed_files": []}
    harness.control.after_write = lambda: harness.frame.states.__setitem__(harness.container, [state])
    return state


def test_success_stays_an_ordinary_action_and_never_collects_a_failure_snapshot(harness):
    action = harness.uploads.write(harness.engine, harness.field, harness.path)
    assert action.status == FieldStatus.FILLED
    assert type(action) is FieldAction
    assert "upload_diagnostics" not in asdict(action)
    assert harness.probes == []
    assert "upload_diagnostics" not in asdict(harness.uploads.verify(harness.engine, harness.field, harness.path))
    assert harness.probes == []


def test_interim_rejected_reads_do_not_collect_diagnostics_when_upload_eventually_succeeds(harness):
    harness.control.after_write = lambda: harness.frame.states.__setitem__(harness.container, [
        {"found": True, "files": [harness.path.name], "uploading": True, "completed": False},
        {"found": True, "files": [harness.path.name], "uploading": False, "completed": True},
    ])
    action = harness.uploads.write(harness.engine, harness.field, harness.path)
    assert action.status == FieldStatus.FILLED and harness.frame.clock[0] > 0
    assert "upload_diagnostics" not in asdict(action) and harness.probes == []


def test_terminal_consumed_filename_only_read_stays_failed_and_has_one_later_snapshot(harness):
    state = _filename_only(harness)
    action = harness.uploads.write(harness.engine, harness.field, harness.path)
    slot = harness.uploads._slots[harness.field.stable_key]
    original = harness.uploads._result(harness.field, harness.path, slot, state)
    encoded = asdict(action)
    assert {key: value for key, value in encoded.items() if key != "upload_diagnostics"} == asdict(original)
    assert action.status == FieldStatus.FAILED and action.reason == "native_upload_not_confirmed"
    assert len(harness.probes) == 1
    metadata = action.upload_diagnostics
    assert metadata.stage == "failure_snapshot" and metadata.readback_phase == "post_write"
    assert metadata.readback_stage == "read"
    assert metadata.readback_filename_count == 1 and metadata.readback_filename_matches_expected is True
    assert metadata.readback_completed is False and metadata.readback_fresh_completion is False
    assert metadata.snapshot_native_file_count == 0 and metadata.snapshot_native_files_match_expected is False
    assert metadata.baseline_completed is False and metadata.saw_progress is False
    assert metadata.readback_trigger_changed is None  # This read did not validate a trigger.


@pytest.mark.parametrize("changed", ["changed_label", "changed_trigger"])
def test_early_failed_read_keeps_unobserved_flags_unknown_but_can_observe_owned_original_input(harness, changed):
    harness.forced_read = {"found": False, changed: True}
    harness.snapshot.update(native_file_count=1, native_files_match_expected=True)
    action = harness.uploads.write(harness.engine, harness.field, harness.path)
    assert action.status == FieldStatus.FAILED and action.reason == "native_upload_control_changed"
    assert harness.control.writes == [] and len(harness.probes) == 1
    metadata = action.upload_diagnostics
    assert metadata.readback_stage == ("question_changed" if changed == "changed_label" else "trigger_changed")
    assert metadata.snapshot_native_file_count == 1 and metadata.snapshot_native_files_match_expected is True
    assert metadata.readback_filename_count is None and metadata.readback_filename_matches_expected is None
    assert metadata.readback_uploading is None and metadata.readback_completed is None
    assert metadata.readback_fresh_completion is None and metadata.baseline_completed is None
    assert metadata.saw_progress is None and metadata.saw_completion_reset is None
    if changed == "changed_label":
        assert metadata.readback_question_changed is True and metadata.readback_trigger_changed is None
    else:
        assert metadata.readback_question_changed is False and metadata.readback_trigger_changed is True


def test_snapshot_uses_exact_retained_container_control_and_native_document(harness):
    _filename_only(harness)
    harness.uploads.write(harness.engine, harness.field, harness.path)
    container, control, document, kind, expected = harness.probes[0]
    assert container.value is harness.container and control.value is harness.control
    assert document.value is harness.frame.document
    assert kind == "input" and expected == harness.path.name


def test_snapshot_failure_cannot_change_the_original_rejection_or_make_unknown_counts_zero(harness):
    _filename_only(harness)
    harness.snapshot = RuntimeError("synthetic destroyed document")
    action = harness.uploads.write(harness.engine, harness.field, harness.path)
    assert action.status == FieldStatus.FAILED and action.reason == "native_upload_not_confirmed"
    assert action.observed == [harness.path.name]
    metadata = action.upload_diagnostics
    assert metadata.snapshot_native_document_current is None
    assert metadata.snapshot_container_connected is None
    assert metadata.snapshot_native_file_count is None
    assert metadata.snapshot_native_files_match_expected is None
    assert metadata.snapshot_lever_success_visible is None
    assert metadata.readback_filename_count == 1  # The original rejected read remains distinct.


def test_snapshot_never_falls_back_to_a_current_document_without_the_original_binding(harness):
    state = _filename_only(harness)
    original = FieldAction(harness.field, FieldStatus.FAILED, "native_upload_not_confirmed", harness.path, [])
    harness.engine._frame_bindings = SimpleNamespace(_binding=lambda _field: None)
    slot = harness.uploads._slots[harness.field.stable_key]
    action = harness.uploads._failure_snapshot(harness.engine, original, slot, state, phase="verification")
    assert harness.probes == [] and action.upload_diagnostics.snapshot_native_file_count is None
    assert action.status == original.status and action.observed == original.observed


def test_diagnostic_construction_failure_preserves_the_exact_original_action(harness):
    class UnprintableExpected:
        def __str__(self):
            raise RuntimeError("synthetic diagnostic conversion failure")

    original = FieldAction(harness.field, FieldStatus.FAILED, "native_upload_not_confirmed", UnprintableExpected(), [])
    slot = harness.uploads._slots[harness.field.stable_key]
    result = harness.uploads._failure_snapshot(harness.engine, original, slot, {}, phase="verification")
    assert result is original and harness.probes == []


def test_metadata_is_fixed_scalar_only_and_does_not_leak_dom_urls_names_or_paths(harness):
    _filename_only(harness)
    marker = "private-example-marker"
    harness.snapshot.update(dom=marker, url="https://" + marker, filename=marker + ".pdf", path="/private/" + marker,
                            container_visible=marker, native_file_count=10**100,
                            lever_success_visible=True, lever_failure_visible="attribute-value")
    action = harness.uploads.write(harness.engine, harness.field, harness.path)
    metadata = asdict(action.upload_diagnostics)
    assert action.status == FieldStatus.FAILED  # A visible generic Lever success is never proof.
    assert metadata["snapshot_lever_success_visible"] is True
    assert metadata["snapshot_lever_failure_visible"] is None
    assert metadata["snapshot_container_visible"] is None and metadata["snapshot_native_file_count"] is None
    encoded = json.dumps(metadata)
    assert marker not in encoded and harness.path.name not in encoded and str(harness.path) not in encoded
    assert len(metadata) <= 32
    enumerated = {"readback_phase", "readback_stage", "control_kind", "stage"}
    assert all(type(value) in (bool, int, type(None)) for key, value in metadata.items() if key not in enumerated)


def test_frozen_subclass_serializes_through_existing_actions_and_audit_history(harness):
    _filename_only(harness)
    action = harness.uploads.write(harness.engine, harness.field, str(harness.path))
    assert isinstance(action, FieldAction)
    with pytest.raises(FrozenInstanceError):
        action.upload_diagnostics = None
    with pytest.raises(FrozenInstanceError):
        action.upload_diagnostics.snapshot_native_file_count = 99
    ledger = _ConvergedAudits()
    ledger.add(harness.engine, action)
    packet = {"actions": [asdict(action)], "final_audits": [asdict(row) for row in ledger.finish()],
              "audit_history": [asdict(row) for row in ledger.history]}
    recovered = json.loads(json.dumps(packet))
    for key in ("actions", "final_audits", "audit_history"):
        assert recovered[key][0]["upload_diagnostics"]["stage"] == "failure_snapshot"
        assert recovered[key][0]["status"] == "failed"
    assert ledger.finish()[0] is action


@pytest.mark.parametrize("gate", ["permission", "dry_run", "missing_file", "nonupload"])
def test_nonreadback_gates_and_nonupload_actions_have_no_diagnostic_key(harness, gate):
    field, path = harness.field, harness.path
    if gate == "permission":
        harness.engine.settings = replace(harness.engine.settings, allow_file_uploads=False)
    elif gate == "dry_run":
        harness.engine.settings = replace(harness.engine.settings, dry_run=True)
    elif gate == "missing_file":
        path = path.with_name("not-created.pdf")
    else:
        field = replace(field, control_type="text", field_role="")
    action = harness.uploads.write(harness.engine, field, path)
    if gate == "nonupload":
        assert action is None
    else:
        assert "upload_diagnostics" not in asdict(action)
    assert harness.probes == []
