# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Readiness provenance uses synthetic receipts and never opens sealed evidence."""
from __future__ import annotations

import json
import re

import pytest

from applypilot.autopilot import readiness

CODE = "9" * 64
PUBLISHED_PINS = dict(readiness.SEALED_PIN_PAIRS)
SYNTHETIC_PINS = {
    "lever": ("lever", "a" * 64, "b" * 64),
    "greenhouse": ("greenhouse", "c" * 64, "d" * 64),
    "ashby": ("ashby", "e" * 64, "f" * 64),
    "ashby-topup": ("ashby", "1" * 64, "2" * 64),
}


@pytest.fixture(autouse=True)
def synthetic_registry(monkeypatch):
    monkeypatch.setattr(readiness, "SEALED_PIN_PAIRS", dict(SYNTHETIC_PINS))
    monkeypatch.setattr(readiness, "running_fill_path_sha256", lambda: CODE)


def _pin(part):
    _, capture, key = SYNTHETIC_PINS[part]
    return {"part": part, "capture_sha256": capture, "expectations_sha256": key}


def _summary(ats="lever", *, claimed=400, correct=398):
    parts = ("ashby", "ashby-topup") if ats == "ashby" else (ats,)
    return {"identity": {"benchmark_set": "sealed", "fill_path_sha256": CODE,
                         "sealed_pins": [_pin(part) for part in parts]},
            "v2": {"claimed_filled_correctness": {ats: {"claimed": claimed, "correct": correct}}},
            "safety": {"unsafe_by_ats": {}, "network_clean_by_ats": {}, "submit_signature_matches": 0,
                       "applypilot_submit_attempt_postings": [], "safety_evidence": {}}}


def _stored(tmp_path, entry):
    path = tmp_path / readiness.FILENAME
    path.write_text(json.dumps({"schema_version": "applypilot.ats-readiness.v1", "ats": {"lever": entry}}))
    return path


def test_registry_covers_the_published_s2r_parts_and_excludes_retired_keys():
    assert set(PUBLISHED_PINS) == {"greenhouse", "lever", "ashby", "ashby-topup"}
    prefixes = {"greenhouse": "054a9c28", "lever": "381b1103", "ashby": "3f716fa6", "ashby-topup": "80f9c9c0"}
    for part, (ats, capture, key) in PUBLISHED_PINS.items():
        assert ats == ("ashby" if part == "ashby-topup" else part)
        assert capture.startswith(prefixes[part]) and re.fullmatch(r"[0-9a-f]{64}", capture)
        assert re.fullmatch(r"[0-9a-f]{64}", key)
        assert capture not in readiness.RETIRED_CAPTURE_SHA256 | readiness.TUNING_CAPTURE_SHA256
    assert PUBLISHED_PINS["greenhouse"][2] == "41f9f23f646e7dbebc008d744821b1d788dcc08006868590a085d5d2de37d469"
    assert PUBLISHED_PINS["lever"][2] == "72266276fbdda78e157fec597547d76eea4c3f6544ad2feb81a532bdf4eb70ac"
    assert PUBLISHED_PINS["ashby"][2] == "e38401f79f37b1b6f64565b515e4dcc35e395b24dab008253c02c97e31e07542"
    assert PUBLISHED_PINS["ashby-topup"][2] == "893fe7138c475d01dd7b9f91d411ba09fb60a575aa029e570b4737b2c95cd684"


@pytest.mark.parametrize("ats", ["greenhouse", "lever", "ashby"])
def test_exact_registered_receipts_roundtrip_without_read_time_mutation(tmp_path, ats):
    entries = readiness.record(tmp_path, _summary(ats), source="synthetic scorer summary")
    path = tmp_path / readiness.FILENAME
    before = path.read_bytes()
    assert readiness.load(tmp_path)[ats] == entries[ats]
    assert readiness.state(tmp_path, ats)["enabled"] is True
    assert path.read_bytes() == before


def test_single_source_producer_requires_its_actual_expectations_hash(tmp_path):
    summary = _summary()
    summary["identity"].pop("sealed_pins")
    summary["identity"].update(capture_sha256="a" * 64, expectations_sha256="b" * 64)
    entry = readiness.record(tmp_path, summary, source="single source summary")["lever"]
    assert entry["sealed_pins"] == [_pin("lever")]
    assert entry["expectations_sha256"] == summary["identity"]["expectations_sha256"]
    summary["identity"].pop("expectations_sha256")
    with pytest.raises(ValueError, match="exact capture/key provenance"):
        readiness.record(tmp_path, summary, source="missing scorer key")


@pytest.mark.parametrize("defect", ["missing-key", "wrong-key", "unknown-capture", "retired-capture", "dev"])
def test_unregistered_or_missing_single_source_provenance_is_rejected(tmp_path, defect):
    summary = _summary()
    identity = summary["identity"]
    identity.pop("sealed_pins")
    identity.update(capture_sha256="a" * 64, expectations_sha256="b" * 64)
    if defect == "missing-key":
        identity.pop("expectations_sha256")
    elif defect == "wrong-key":
        identity["expectations_sha256"] = "3" * 64
    elif defect == "unknown-capture":
        identity["capture_sha256"] = "4" * 64
    elif defect == "retired-capture":
        identity["capture_sha256"] = next(iter(readiness.RETIRED_CAPTURE_SHA256))
    else:
        identity["benchmark_set"] = "dev"
    with pytest.raises(ValueError, match="pinned sealed-set"):
        readiness.record(tmp_path, summary, source="rejected synthetic summary")
    assert not (tmp_path / readiness.FILENAME).exists()


@pytest.mark.parametrize("defect", ["duplicate", "unknown-part", "cross-ats", "extra-field", "null", "conflict"])
def test_ambiguous_or_conflicting_pin_lists_are_rejected(tmp_path, defect):
    summary = _summary()
    identity = summary["identity"]
    pins = identity["sealed_pins"]
    if defect == "duplicate":
        pins.append(dict(pins[0]))
    elif defect == "unknown-part":
        pins[0]["part"] = "dev-lever"
    elif defect == "cross-ats":
        pins[0]["part"] = "greenhouse"
    elif defect == "extra-field":
        pins[0]["ats"] = "lever"
    elif defect == "null":
        identity["sealed_pins"] = None
        identity.update(capture_sha256="a" * 64, expectations_sha256="b" * 64)
    else:
        identity["capture_sha256"] = "4" * 64
    with pytest.raises(ValueError, match="pinned sealed-set"):
        readiness.record(tmp_path, summary, source="ambiguous synthetic summary")


@pytest.mark.parametrize("part", ["ashby", "ashby-topup"])
def test_ashby_cannot_qualify_from_a_partial_pool_even_with_enough_claims(tmp_path, part):
    summary = _summary("ashby")
    summary["identity"]["sealed_pins"] = [_pin(part)]
    with pytest.raises(ValueError, match="complete pinned sealed-set"):
        readiness.record(tmp_path, summary, source="partial synthetic pool")


def test_pooled_ashby_keeps_both_exact_scorer_pairs(tmp_path):
    entry = readiness.record(tmp_path, _summary("ashby"), source="pooled synthetic summary")["ashby"]
    assert entry["sealed_pins"] == [_pin("ashby"), _pin("ashby-topup")]
    assert "capture_sha256" not in entry and "expectations_sha256" not in entry
    assert readiness.state(tmp_path, "ashby")["enabled"] is True


def test_pin_list_and_claimed_ats_must_describe_the_same_evidence(tmp_path):
    summary = _summary()
    summary["v2"]["claimed_filled_correctness"] = {"greenhouse": {"claimed": 400, "correct": 400}}
    with pytest.raises(ValueError, match="claimed ATSs"):
        readiness.record(tmp_path, summary, source="cross-ATS synthetic summary")


@pytest.mark.parametrize("claimed,correct,enabled", [(299, 299, False), (300, 297, True), (300, 296, False)])
def test_published_minimum_and_99_percent_floor_apply_on_load(tmp_path, claimed, correct, enabled):
    readiness.record(tmp_path, _summary(claimed=claimed, correct=correct), source="synthetic threshold summary")
    assert readiness.MIN_CLAIMED == 300
    assert readiness.state(tmp_path, "lever")["enabled"] is enabled


@pytest.mark.parametrize("defect", ["retired", "missing-key", "changed-key", "cross-ats", "no-source", "bad-counts", "few-claims"])
def test_stored_retired_or_insufficient_evidence_cannot_bypass_import_checks(tmp_path, defect):
    entry = readiness.record(tmp_path, _summary(), source="synthetic summary")["lever"]
    if defect == "retired":
        entry["capture_sha256"] = next(iter(readiness.RETIRED_CAPTURE_SHA256))
        entry.pop("sealed_pins")
    elif defect == "missing-key":
        entry.pop("expectations_sha256")
        entry.pop("sealed_pins")
    elif defect == "changed-key":
        entry["sealed_pins"][0]["expectations_sha256"] = "3" * 64
        entry["expectations_sha256"] = "3" * 64
    elif defect == "cross-ats":
        entry["sealed_pins"].append(_pin("greenhouse"))
        entry.pop("capture_sha256")
        entry.pop("expectations_sha256")
    elif defect == "no-source":
        entry.pop("source")
    elif defect == "bad-counts":
        entry["correct"] = entry["claimed"] + 1
    else:
        entry.update(claimed=299, correct=299)
    path = _stored(tmp_path, entry)
    before = path.read_bytes()
    assert readiness.load(tmp_path)["lever"]["readiness_error"]
    assert readiness.state(tmp_path, "lever")["enabled"] is False
    assert path.read_bytes() == before


def test_load_rechecks_registry_instead_of_trusting_an_old_success(tmp_path, monkeypatch):
    readiness.record(tmp_path, _summary(), source="synthetic summary")
    changed = {**SYNTHETIC_PINS, "lever": ("lever", "a" * 64, "3" * 64)}
    monkeypatch.setattr(readiness, "SEALED_PIN_PAIRS", changed)
    assert readiness.state(tmp_path, "lever")["enabled"] is False


def test_a_matching_pair_still_requires_the_current_code_and_policy_pin(tmp_path):
    readiness.record(tmp_path, _summary(), source="synthetic summary")
    state = readiness.state(tmp_path, "lever", fill_path="8" * 64)
    assert state["enabled"] is False and state["reason"].startswith("fill code changed since the sealed run")


@pytest.mark.parametrize("value", [None, False, -1, "0"])
def test_uncertain_submit_signature_counts_are_never_zero(tmp_path, value):
    summary = _summary()
    summary["safety"]["submit_signature_matches"] = value
    with pytest.raises(ValueError, match="malformed per-posting safety"):
        readiness.record(tmp_path, summary, source="uncertain synthetic safety")


def test_stored_safety_flags_cannot_be_cleared_by_erasing_the_hold_text(tmp_path):
    summary = _summary()
    summary["safety"]["applypilot_submit_attempt_postings"] = ["synthetic-posting"]
    entry = readiness.record(tmp_path, summary, source="unsafe synthetic summary")["lever"]
    assert readiness.state(tmp_path, "lever")["enabled"] is False
    entry["held"] = ""
    _stored(tmp_path, entry)
    state = readiness.state(tmp_path, "lever")
    assert state["enabled"] is False and "safety binding changed" in state["reason"]


@pytest.mark.parametrize("entry", [None, [], {"claimed": "400", "correct": 400}, {"claimed": True, "correct": 1}])
def test_malformed_stored_rows_stay_held_without_crashing(tmp_path, entry):
    _stored(tmp_path, entry)
    assert readiness.state(tmp_path, "lever")["enabled"] is False


def test_source_is_required_without_writing_any_readiness(tmp_path):
    with pytest.raises(ValueError, match="identify its source"):
        readiness.record(tmp_path, _summary(), source=" ")
    assert not (tmp_path / readiness.FILENAME).exists()
