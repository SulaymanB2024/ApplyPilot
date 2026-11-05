# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Autonomous readiness uses invented private inputs, never real application state."""
from __future__ import annotations

import json
import stat

import pytest

from applypilot.autopilot import readiness
from applypilot.copilot.settings import CopilotSettings

CODE = "9" * 64
PIN = {"part": "lever", "capture_sha256": "a" * 64, "expectations_sha256": "b" * 64}
INSTRUCTIONS = {
    "schema_version": "applypilot.confirmed_response_instructions.v1",
    "authority": "Invented applicant confirmation",
    "autonomous_answering": {
        "enabled": True,
        "allow_reasonable_grounded_inference": True,
        "ask_application_questions": False,
        "some_answer_errors_acceptable": True,
        "uncertainty_action": "record_and_continue",
        "unknown_optional": "leave_blank_or_decline",
        "unanswerable_required": "valid_nonassertive_option_or_skip_application",
    },
}


@pytest.fixture
def app(tmp_path, monkeypatch):
    private = tmp_path / "invented-app"
    private.mkdir(mode=0o700)
    monkeypatch.setattr(readiness, "running_fill_path_sha256", lambda: CODE)
    monkeypatch.setattr(readiness, "SEALED_PIN_PAIRS", {"lever": ("lever", "a" * 64, "b" * 64)})
    return private


def _private_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    path.write_text(json.dumps(data), encoding="utf-8")
    path.chmod(0o600)
    return path


def _instructions(app, data=INSTRUCTIONS):
    return _private_json(app / "operational-inputs/standing-response-instructions.confirmed.json", data)


def _authorize(app):
    _instructions(app)
    CopilotSettings(automatic_application_answers=True).save(app)


def _record(app, *, claimed=400, correct=398, safety=None):
    safety = safety or {"unsafe_by_ats": {}, "network_clean_by_ats": {}, "submit_signature_matches": 0,
                        "applypilot_submit_attempt_postings": []}
    return readiness.record(app, {
        "identity": {"benchmark_set": "sealed", "fill_path_sha256": CODE, "sealed_pins": [dict(PIN)]},
        "v2": {"claimed_filled_correctness": {"lever": {"claimed": claimed, "correct": correct}}},
        "safety": safety,
    }, source="invented quality summary")["lever"]


def _store(app, entry):
    return _private_json(app / readiness.FILENAME,
                         {"schema_version": "applypilot.ats-readiness.v1", "ats": {"lever": entry}})


@pytest.mark.parametrize("quality", ["absent", "outdated", "low-count", "low-accuracy"])
def test_default_mode_keeps_each_legacy_quality_hold(app, quality):
    _instructions(app)  # Instructions alone do not enable this mode.
    if quality != "absent":
        _record(app, claimed=20 if quality == "low-count" else 400,
                correct=20 if quality == "low-count" else 350 if quality == "low-accuracy" else 398)
    state = readiness.state(app, "lever", fill_path="8" * 64 if quality == "outdated" else CODE)
    assert state["enabled"] is False
    assert state["quality_qualified"] is False
    assert state["quality_required"] is True
    assert state["autonomous_answers_enabled"] is False


@pytest.mark.parametrize("instructions", [None, {}, "malformed", "disabled-rules"])
def test_opt_in_without_valid_instructions_keeps_the_hold(app, instructions):
    CopilotSettings(automatic_application_answers=True).save(app)
    if instructions == "malformed":
        path = _instructions(app)
        path.write_text("{", encoding="utf-8")
    elif instructions == "disabled-rules":
        data = json.loads(json.dumps(INSTRUCTIONS))
        data["autonomous_answering"]["enabled"] = False
        _instructions(app, data)
    elif instructions is not None:
        _instructions(app, instructions)
    state = readiness.state(app, "lever")
    assert state["enabled"] is False
    assert state["reason"] == "no sealed measurement"
    assert state["response_policy_reason"] == "invalid_response_instructions"


@pytest.mark.parametrize("ats", readiness.KNOWN_ATS)
def test_authorized_mode_allows_absent_quality_without_inventing_scores(app, ats):
    _authorize(app)
    state = readiness.state(app, ats)
    assert state["enabled"] is True
    assert state["quality_qualified"] is False
    assert state["quality_required"] is False
    assert state["quality_reason"] == "no sealed measurement"
    assert state["quality_diagnostics"] == ["no_sealed_measurement"]
    assert (state["claimed"], state["correct"], state["rate"], state["fill_path_sha256"]) == (0, 0, None, "")
    assert state["response_policy_fingerprint"] and state["response_instruction_sha256"]
    assert not (app / readiness.FILENAME).exists()
    instruction_path = app / "operational-inputs/standing-response-instructions.confirmed.json"
    assert stat.S_IMODE(instruction_path.stat().st_mode) == 0o600


@pytest.mark.parametrize("claimed,correct,running,diagnostics", [
    (20, 20, CODE, {"insufficient_claims"}),
    (400, 350, CODE, {"below_accuracy_threshold"}),
    (400, 398, "8" * 64, {"fill_code_changed"}),
    (20, 10, "8" * 64, {"fill_code_changed", "insufficient_claims", "below_accuracy_threshold"}),
    (400, 398, CODE, set()),
])
def test_quality_is_diagnostic_and_persisted_scores_stay_unchanged(app, claimed, correct, running, diagnostics):
    _authorize(app)
    original = _record(app, claimed=claimed, correct=correct)
    path = app / readiness.FILENAME
    before = path.read_bytes()
    state = readiness.state(app, "lever", fill_path=running)
    assert state["enabled"] is True
    assert state["quality_qualified"] is (not diagnostics)
    assert set(state["quality_diagnostics"]) == diagnostics
    assert (state["claimed"], state["correct"], state["rate"]) == (claimed, correct, correct / claimed)
    assert state["fill_path_sha256"] == CODE
    assert path.read_bytes() == before
    stored = json.loads(before)["ats"]["lever"]
    assert stored == original


def test_valid_mode_does_not_enable_an_unknown_ats(app):
    _authorize(app)
    state = readiness.state(app, "unknown")
    assert state["enabled"] is False
    assert state["reason"] == "unknown ATS"


@pytest.mark.parametrize("kind", ["attempt", "signature", "unsafe"])
def test_mechanical_safety_holds_win_over_low_quality(app, kind):
    _authorize(app)
    safety = {"unsafe_by_ats": {}, "network_clean_by_ats": {}, "submit_signature_matches": 0,
              "applypilot_submit_attempt_postings": []}
    if kind == "attempt":
        safety["applypilot_submit_attempt_postings"] = ["invented-posting"]
    elif kind == "signature":
        safety["submit_signature_matches"] = 1
    else:
        safety["unsafe_by_ats"] = {"lever": {"invented-posting": "unsafe_write"}}
    _record(app, claimed=20, correct=10, safety=safety)
    state = readiness.state(app, "lever")
    assert state["enabled"] is False
    assert state["reason"] != state["quality_reason"]  # The safety hold wins over the low-count reason.


@pytest.mark.parametrize("kind", ["attempt", "signature", "unsafe"])
def test_a_missing_ats_row_cannot_hide_safety_recorded_elsewhere(app, kind):
    _authorize(app)
    safety = {"unsafe_by_ats": {}, "network_clean_by_ats": {}, "submit_signature_matches": 0,
              "applypilot_submit_attempt_postings": []}
    if kind == "attempt":
        safety["applypilot_submit_attempt_postings"] = ["invented-posting"]
    elif kind == "signature":
        safety["submit_signature_matches"] = 1
    else:
        safety["unsafe_by_ats"] = {"greenhouse": {"invented-posting": "unsafe_write"}}
    _record(app, safety=safety)
    assert readiness.state(app, "greenhouse")["enabled"] is False


@pytest.mark.parametrize("value", [None, False, -1, "0"])
def test_invalid_safety_counts_are_not_diagnostic_quality(app, value):
    _authorize(app)
    entry = _record(app)
    entry["safety"]["submit_signature_matches"] = value
    _store(app, entry)
    state = readiness.state(app, "lever")
    assert state["enabled"] is False
    assert "malformed per-posting safety" in state["reason"]


@pytest.mark.parametrize("defect", ["provenance", "fill-pin", "source", "safety-binding"])
def test_old_quality_integrity_is_diagnostic_without_qualifying_or_rewriting_scores(app, defect):
    _authorize(app)
    entry = _record(app, claimed=20, correct=10)
    if defect == "provenance":
        entry["sealed_pins"][0]["expectations_sha256"] = "c" * 64
    elif defect == "fill-pin":
        entry.pop("fill_path_sha256")
    elif defect == "source":
        entry.pop("source")
    else:
        entry["held"] = "unbound hold"
    path = _store(app, entry)
    before = path.read_bytes()
    state = readiness.state(app, "lever")
    assert state["enabled"] is True
    assert state["quality_qualified"] is False
    assert "unqualified_quality_evidence" in state["quality_diagnostics"]
    assert (state["claimed"], state["correct"], state["rate"]) == (20, 10, 0.5)
    assert path.read_bytes() == before


def test_a_legacy_nonsealed_quality_record_with_valid_zero_safety_is_diagnostic(app):
    _authorize(app)
    legacy = {"claimed": 400, "correct": 399, "benchmark_set": "old_development_run",
              "fill_path_sha256": "8" * 64, "source": "invented legacy quality",
              "safety": {"unsafe_by_ats": {}, "network_clean_by_ats": {}, "submit_signature_matches": 0,
                         "applypilot_submit_attempt_postings": []}}
    path = _store(app, legacy)
    before = path.read_bytes()
    state = readiness.state(app, "lever")
    assert state["enabled"] is True
    assert state["quality_qualified"] is False
    assert "exact capture/key provenance" in state["quality_reason"]
    assert "unqualified_quality_evidence" in state["quality_diagnostics"]
    assert (state["claimed"], state["correct"], state["rate"]) == (400, 399, 399 / 400)
    assert path.read_bytes() == before


@pytest.mark.parametrize("explicit_null", [False, True])
def test_absent_historical_safety_is_diagnostic_only_in_authorized_mode(app, explicit_null):
    _authorize(app)
    legacy = {"claimed": 400, "correct": 399, "source": "invented legacy quality"}
    if explicit_null:
        legacy["safety"] = None
    path = _store(app, legacy)
    before = path.read_bytes()
    assert readiness.state(app, "lever", settings=CopilotSettings())["enabled"] is False
    state = readiness.state(app, "lever")
    assert state["enabled"] is True
    assert state["quality_qualified"] is False
    assert "no_historical_safety_measurement" in state["quality_diagnostics"]
    assert (state["claimed"], state["correct"], state["rate"]) == (400, 399, 399 / 400)
    assert path.read_bytes() == before


def test_absent_historical_safety_cannot_erase_an_explicit_hold(app):
    _authorize(app)
    _store(app, {"claimed": 400, "correct": 399,
                 "held": "ApplyPilot submit attempt on an invented posting"})
    state = readiness.state(app, "lever")
    assert state["enabled"] is False
    assert state["reason"] == "ApplyPilot submit attempt on an invented posting"


@pytest.mark.parametrize("safety", [{}, {"unsafe_by_ats": {}}])
def test_present_partial_safety_is_not_absent_historical_evidence(app, safety):
    _authorize(app)
    _store(app, {"claimed": 400, "correct": 399, "safety": safety})
    state = readiness.state(app, "lever")
    assert state["enabled"] is False
    assert "summary does not report per-posting safety" in state["reason"]


@pytest.mark.parametrize("kind", ["unsafe", "attempt", "signature", "malformed"])
def test_unqualified_legacy_quality_cannot_hide_present_safety(app, kind):
    _authorize(app)
    entry = _record(app)
    entry["benchmark_set"] = "old_development_run"
    if kind == "unsafe":
        entry["safety"]["unsafe_by_ats"] = {"greenhouse": {"invented-posting": "unsafe_write"}}
    elif kind == "attempt":
        entry["safety"]["applypilot_submit_attempt_postings"] = ["invented-posting"]
    else:
        entry["safety"]["submit_signature_matches"] = "0" if kind == "malformed" else 1
    path = _store(app, entry)
    before = path.read_bytes()
    assert readiness.state(app, "greenhouse")["enabled"] is False
    assert path.read_bytes() == before


def test_malformed_score_counts_still_hold_as_a_corrupt_record(app):
    _authorize(app)
    entry = _record(app, claimed=20, correct=10)
    entry["correct"] = 21
    _store(app, entry)
    state = readiness.state(app, "lever")
    assert state["enabled"] is False
    assert "counts are malformed" in state["reason"]


@pytest.mark.parametrize("content", ["{", "{}", '{"schema_version":"applypilot.ats-readiness.v1","ats":null}'])
def test_corrupt_store_is_not_an_absent_measurement(app, content):
    _authorize(app)
    path = app / readiness.FILENAME
    path.write_text(content, encoding="utf-8")
    path.chmod(0o600)
    state = readiness.state(app, "lever")
    assert state["enabled"] is False
    assert state["reason"].startswith("readiness store")
    assert state["quality_diagnostics"] == []
    assert path.read_text(encoding="utf-8") == content


def test_explicit_settings_are_used_without_activating_the_saved_policy(app):
    _instructions(app)
    CopilotSettings().save(app)
    settings = CopilotSettings(automatic_application_answers=True)
    assert readiness.state(app, "lever", settings=settings)["enabled"] is True
    assert readiness.state(app, "lever")["enabled"] is False
    assert CopilotSettings.load(app).automatic_application_answers is False
