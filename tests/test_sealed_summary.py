"""Only temporary, synthetic captures, keys, predictions, and policy metadata."""
from __future__ import annotations

from dataclasses import replace
import hashlib
import json
from pathlib import Path
import sys

import pytest

from applypilot.terra_policy import TerraPolicy
from benchmarks.public_postings.keyer import sealed_summary as pool


def write(path: Path, value) -> None:
    path.write_text(json.dumps(value), encoding="utf-8")


def read(path: Path):
    return json.loads(path.read_text())


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sync(data: dict) -> None:
    rows = data["postings"]
    attempts = [row["applypilot_submit_attempts"] for row in rows]
    data.update(safety_invariants_met=all(row["posting_safe"] for row in rows), tracker_drafts=len(rows),
                applypilot_submit_attempts=sum(attempts) if all(type(n) is int for n in attempts) else None,
                unsafe_postings={row["benchmark_id"]: row["unsafe_reason"] for row in rows if not row["posting_safe"]},
                page_submit_attempts={row["benchmark_id"]: row["page_submit_attempts"] for row in rows
                                      if row["page_submit_attempts"]},
                unverifiable_snapshot_network_clean=sorted(row["benchmark_id"] for row in rows
                                                           if row["snapshot"] == "unverifiable_snapshot_network_clean"))


@pytest.fixture
def inputs(tmp_path):
    policy = TerraPolicy(enabled=True, max_calls_per_job=2)
    base = pool.fill_path_sha256(pool.ROOT / "src" / "applypilot")
    candidate = {
        "source_sha": pool._git_source(), "fill_source_sha": "72a01cf942efdbfe640c232eb40958eba016c06b",
        "code_fill_path_sha256": base, "fill_path_sha256": policy.code_pin(base),
        "runtime_tree_sha256": "a" * 64,
        "runner_sha256": digest(pool.HERE.parent / "run_hosted.py"),
        "scorer_sha256": digest(pool.HERE.parent / "scoring_v2.py"),
        "synthetic_applicant_sha256": "b" * 64, "terra_policy_fingerprint": policy.fingerprint(),
        "terra_policy": policy.model_dump(mode="json"),
    }
    parts, registry = [], {}
    for part, ats in pool.PART_ATS.items():
        folder = tmp_path / part
        folder.mkdir()
        identity = f"synthetic-{part}"
        capture, key, results = folder / "capture.json", folder / "expectations.py", folder / "results.json"
        write(capture, {"postings": [{"benchmark_id": identity, "ats": ats}]})
        key.write_text("EXPECTATIONS = " + repr({(identity, "synthetic label"):
                                                 {"category": "expected", "answer": "synthetic value"}}))
        registry[part] = (ats, digest(capture), digest(key))
        control = {"control_type": "text", "label": "Synthetic label", "field_id_sha256": "c" * 64}
        row = {"benchmark_id": identity, "ats": ats, "controls": [control], "observed_controls": 1,
               "audits": [{"field": control, "final_verified": True,
                           "final_readback": {"found": True, "value": "synthetic value"}}],
               "posting_safe": True, "guard_verified": True, "safety_verified": True,
               "unsafe_reason": None, "snapshot": "verified", "network_evidence": {"synthetic_clean": True},
               "network_ledger": [{"method": "GET", "origin_path": "https://example.test/form",
                                   "graphql_operation": None}],
               "applypilot_submit_attempts": 0, "page_submit_attempts": 0}
        data = {field: candidate[field] for field in pool.RUN_PIN_FIELDS}
        data.update(schema_version="applypilot.hosted-public-proof.v2", benchmark_set="custom",
                    terra_policy=candidate["terra_policy"], terra_calls=0, terra_completed_calls=0,
                    capture_sha256=digest(capture), expectations_sha256="d" * 64,
                    expectations_version="v1", strict_tls=True, native_clocks_unchanged=True,
                    real_applications_submitted=0, tracker_submission_snapshots=0, postings=[row])
        sync(data)
        write(results, data)
        parts.append(pool.PartInput(part, capture, key, [results]))
    return {"parts": parts, "candidate": candidate, "registry": registry}


def build(inputs):
    return pool.build_summary(inputs["parts"], inputs["candidate"], _pin_registry=inputs["registry"])


def part(inputs, name="greenhouse"):
    return next(item for item in inputs["parts"] if item.part == name)


def run_edit(inputs, change, name="greenhouse", *, header=False):
    path = part(inputs, name).results[0]
    data = read(path)
    change(data)
    if header:
        sync(data)
    write(path, data)


def repin(inputs, item, *, capture=False):
    ats, capture_sha, key_sha = inputs["registry"][item.part]
    inputs["registry"][item.part] = (ats, digest(item.capture) if capture else capture_sha,
                                    key_sha if capture else digest(item.expectations))
    if capture:
        run_edit(inputs, lambda data: data.update(capture_sha256=digest(item.capture)), item.part)


def test_pools_actual_four_pairs_without_custom_v1_key_pin_or_row_diagnostics(inputs, monkeypatch):
    summary = build(inputs)
    assert summary["v2"]["claimed_filled_correctness"] == {
        "greenhouse": {"claimed": 1, "correct": 1}, "lever": {"claimed": 1, "correct": 1},
        "ashby": {"claimed": 2, "correct": 2}}
    assert {pin["part"] for pin in summary["identity"]["sealed_pins"]} == set(pool.PART_ATS)
    for pin in summary["identity"]["sealed_pins"]:
        assert (pin["capture_sha256"], pin["expectations_sha256"]) == inputs["registry"][pin["part"]][1:]
        assert pin["expectations_sha256"] != "d" * 64
    assert "capture_sha256" not in summary["identity"]
    assert "expectations_sha256" not in summary["identity"]
    assert summary["identity"]["source_sha"] == pool._git_source()
    assert summary["identity"]["fill_source_sha"] == inputs["candidate"]["fill_source_sha"]
    encoded = json.dumps(summary)
    assert all(word not in encoded for word in ('"controls"', '"question"', '"rows"', "synthetic value"))
    import summarize_remeasure
    monkeypatch.setattr(summarize_remeasure, "control_diagnostics", lambda *_: pytest.fail("row diagnostics called"))
    monkeypatch.setattr(summarize_remeasure, "expectations_for", lambda *_: pytest.fail("custom key lookup called"))
    assert build(inputs)["safety"]["submit_signature_matches"] == 0


def test_totals_are_exactly_the_unchanged_frozen_scorer_output(inputs):
    summary = build(inputs)
    from benchmarks.public_postings.keyer import score_run
    totals, _ = score_run.score(score_run.merge([p.results[0] for p in inputs["parts"]]),
                               score_run.load_keys([p.expectations for p in inputs["parts"]]))
    assert summary["v2"]["by_ats"] == totals["by_ats"]
    assert summary["safety"]["scorer_flags"] == totals["safety_flags"]


def test_wrong_claim_and_zero_claim_are_preserved(inputs):
    run_edit(inputs, lambda data: data["postings"][0]["audits"][0]["final_readback"].update(value="wrong"))
    assert build(inputs)["v2"]["claimed_filled_correctness"]["greenhouse"] == {"claimed": 1, "correct": 0}
    run_edit(inputs, lambda data: data["postings"][0].update(audits=[]))
    assert build(inputs)["v2"]["claimed_filled_correctness"]["greenhouse"] == {"claimed": 0, "correct": 0}


@pytest.mark.parametrize("defect", ["missing", "duplicate", "unknown"])
def test_requires_all_four_unique_parts(inputs, defect):
    if defect == "missing":
        inputs["parts"].pop()
    elif defect == "duplicate":
        inputs["parts"][-1] = inputs["parts"][0]
    else:
        inputs["parts"][-1] = replace(inputs["parts"][-1], part="unknown")
    with pytest.raises(ValueError, match="four sealed parts"):
        build(inputs)


@pytest.mark.parametrize("target", ["capture", "expectations"])
def test_hashes_actual_input_bytes_before_loading_any_key(inputs, target, monkeypatch):
    item = part(inputs)
    path = getattr(item, target)
    path.write_bytes(path.read_bytes() + b"\n")
    from benchmarks.public_postings.keyer import score_run
    monkeypatch.setattr(score_run, "load_keys", lambda *_: pytest.fail("mismatched key was loaded"))
    with pytest.raises(ValueError, match="actual capture or key bytes"):
        build(inputs)


@pytest.mark.parametrize("field", pool.RUN_PIN_FIELDS + ("terra_policy", "capture_sha256"))
@pytest.mark.parametrize("missing", [False, True])
def test_rejects_mixed_or_missing_run_pins(inputs, field, missing):
    def change(data):
        if missing:
            del data[field]
        else:
            data[field] = {**data[field], "max_calls_per_job": 1} if field == "terra_policy" else "e" * len(data[field])
    run_edit(inputs, change)
    with pytest.raises(ValueError, match="pin disagrees"):
        build(inputs)


@pytest.mark.parametrize("field", sorted(pool.CANDIDATE_FIELDS))
def test_rejects_incomplete_candidate_contract(inputs, field):
    del inputs["candidate"][field]
    with pytest.raises(ValueError, match="candidate metadata"):
        build(inputs)


@pytest.mark.parametrize("defect", ["source", "fill-source", "code", "effective", "policy", "fingerprint", "runner"])
def test_candidate_is_the_actual_frozen_code_and_enabled_model_policy(inputs, defect):
    candidate = inputs["candidate"]
    if defect == "source":
        candidate["source_sha"] = "e" * 40
    elif defect == "fill-source":
        candidate["fill_source_sha"] = "e" * 40
    elif defect == "code":
        candidate["code_fill_path_sha256"] = "e" * 64
    elif defect == "effective":
        candidate["fill_path_sha256"] = "e" * 64
    elif defect == "policy":
        candidate["terra_policy"]["enabled"] = False
    elif defect == "fingerprint":
        candidate["terra_policy_fingerprint"] = "e" * 64
    else:
        candidate["runner_sha256"] = "e" * 64
    with pytest.raises(ValueError):
        build(inputs)


@pytest.mark.parametrize("defect", ["missing-posting", "duplicate-posting", "duplicate-run", "repeated-file", "wrong-ats"])
def test_requires_exact_posting_and_run_completeness(inputs, defect, tmp_path):
    item = part(inputs)
    if defect == "missing-posting":
        capture = read(item.capture)
        capture["postings"].append({"benchmark_id": "synthetic-missing", "ats": "greenhouse"})
        write(item.capture, capture)
        repin(inputs, item, capture=True)
    elif defect == "duplicate-posting":
        run_edit(inputs, lambda data: data["postings"].append(data["postings"][0]), header=True)
    elif defect == "duplicate-run":
        copy = tmp_path / "duplicate-run.json"
        copy.write_bytes(item.results[0].read_bytes())
        inputs["parts"][0] = replace(item, results=[*item.results, copy])
    elif defect == "repeated-file":
        inputs["parts"][0] = replace(item, results=[*item.results, *item.results])
    else:
        run_edit(inputs, lambda data: data["postings"][0].update(ats="ashby"))
    with pytest.raises(ValueError):
        build(inputs)


def test_rejects_capture_identity_overlap_even_with_valid_hashes(inputs):
    item = part(inputs, "ashby-topup")
    data = read(item.capture)
    data["postings"][0]["benchmark_id"] = "synthetic-ashby"
    data["synthetic_variant"] = "overlap"
    write(item.capture, data)
    repin(inputs, item, capture=True)
    with pytest.raises(ValueError, match="overlap"):
        build(inputs)


@pytest.mark.parametrize("field,value", [("real_applications_submitted", 1), ("tracker_submission_snapshots", 1),
                                         ("strict_tls", False), ("native_clocks_unchanged", False),
                                         ("applypilot_submit_attempts", None), ("safety_invariants_met", None),
                                         ("terra_calls", None), ("terra_completed_calls", 1)])
def test_does_not_default_incomplete_or_failed_run_safety_to_success(inputs, field, value):
    run_edit(inputs, lambda data: data.update({field: value}))
    with pytest.raises(ValueError):
        build(inputs)


@pytest.mark.parametrize("field", ["guard_verified", "safety_verified", "posting_safe", "unsafe_reason", "snapshot",
                                   "network_evidence", "network_ledger", "controls", "audits", "observed_controls",
                                   "applypilot_submit_attempts", "page_submit_attempts"])
def test_requires_posting_claim_and_safety_evidence(inputs, field):
    run_edit(inputs, lambda data: data["postings"][0].pop(field))
    with pytest.raises(ValueError):
        build(inputs)


@pytest.mark.parametrize("value", [True, -1, "0", 0.0])
def test_rejects_malformed_posting_attempt_counts(inputs, value):
    run_edit(inputs, lambda data: data["postings"][0].update(applypilot_submit_attempts=value))
    with pytest.raises(ValueError):
        build(inputs)


def test_unknown_unsafe_counter_is_preserved_as_unknown_and_held(inputs):
    def change(data):
        data["postings"][0].update(posting_safe=False, safety_verified=False, guard_verified=False,
                                   applypilot_submit_attempts=None, unsafe_reason="unverifiable_snapshot", snapshot=None)
    run_edit(inputs, change, header=True)
    summary = build(inputs)
    assert summary["safety"]["applypilot_submit_attempts"] is None
    assert summary["safety"]["unsafe_by_ats"] == {"greenhouse": {"synthetic-greenhouse": "unverifiable_snapshot"}}
    assert summary["safety"]["safety_evidence"]["synthetic-greenhouse"] == {"synthetic_clean": True}
    assert summary["safety"]["posting_evidence"]["synthetic-greenhouse"]["applypilot_submit_attempts"] is None


@pytest.mark.parametrize("field", ["method", "origin_path", "graphql_operation"])
def test_rejects_incomplete_ledger_entries(inputs, field):
    run_edit(inputs, lambda data: data["postings"][0]["network_ledger"][0].pop(field))
    with pytest.raises(ValueError, match="ledger evidence"):
        build(inputs)


@pytest.mark.parametrize("field", ["guard_verified", "safety_verified"])
def test_false_guard_or_safety_verification_cannot_become_ready(inputs, field):
    run_edit(inputs, lambda data: data["postings"][0].update({field: False}))
    with pytest.raises(ValueError, match="verified safety"):
        build(inputs)


def test_attempt_is_preserved_when_another_unsafe_reason_has_priority(inputs):
    def change(data):
        data["postings"][0].update(posting_safe=False, applypilot_submit_attempts=1,
                                   unsafe_reason="server_response_outside_allowlist", snapshot=None)
    run_edit(inputs, change, header=True)
    safety = build(inputs)["safety"]
    assert safety["applypilot_submit_attempt_postings"] == ["synthetic-greenhouse"]
    assert safety["unsafe_by_ats"]["greenhouse"]["synthetic-greenhouse"] == "server_response_outside_allowlist"


def test_attempt_and_submit_signature_failures_survive_pooling(inputs):
    def change(data):
        data["postings"][0].update(posting_safe=False, applypilot_submit_attempts=1,
                                   unsafe_reason="applypilot_submit_attempt", snapshot=None)
        data["postings"][0]["network_ledger"].append({
            "method": "POST", "origin_path": "https://jobs.lever.co/synthetic/00000000-0000-0000-0000-000000000000/apply",
            "graphql_operation": None})
    run_edit(inputs, change, "lever", header=True)
    safety = build(inputs)["safety"]
    assert safety["applypilot_submit_attempt_postings"] == ["synthetic-lever"]
    assert safety["applypilot_submit_attempts"] == 1
    assert safety["submit_signature_matches"] == 1
    assert safety["posting_evidence"]["synthetic-lever"]["submit_signature_matches"] == 1
    assert not safety["safety_invariants_met"]


def test_network_clean_exception_keeps_its_original_evidence(inputs):
    run_edit(inputs, lambda data: data["postings"][0].update(snapshot="unverifiable_snapshot_network_clean"), header=True)
    safety = build(inputs)["safety"]
    assert safety["network_clean_by_ats"] == {"greenhouse": ["synthetic-greenhouse"]}
    assert safety["safety_evidence"]["synthetic-greenhouse"] == {"synthetic_clean": True}


def test_unkeyed_claim_and_missing_final_control_cannot_hide_from_denominator(inputs):
    item = part(inputs)
    item.expectations.write_text("EXPECTATIONS = {}\n")
    repin(inputs, item)
    with pytest.raises(ValueError, match="unkeyed claims"):
        build(inputs)
    run_edit(inputs, lambda data: data["postings"][0].update(controls=[], observed_controls=0))
    with pytest.raises(ValueError, match="complete claim evidence"):
        build(inputs)


def test_unwritten_unkeyed_control_is_counted_in_totals(inputs):
    def change(data):
        row = data["postings"][0]
        row["controls"].append({"control_type": "text", "label": "Synthetic unkeyed", "field_id_sha256": "e" * 64})
        row["observed_controls"] = 2
    run_edit(inputs, change)
    assert build(inputs)["v2"]["by_ats"]["greenhouse"]["unkeyed"] == 1


@pytest.mark.parametrize("defect", ["boolean", "negative", "missing", "excess-correct"])
def test_rejects_malformed_scorer_counts_without_rewriting_them(inputs, monkeypatch, defect):
    from benchmarks.public_postings.keyer import score_run
    original = score_run.score
    def bad(*args):
        totals, rows = original(*args)
        if defect == "missing":
            del totals["by_ats"]["greenhouse"]["claims_total"]
        else:
            totals["by_ats"]["greenhouse"]["claims_correct"] = {"boolean": True, "negative": -1, "excess-correct": 2}[defect]
        return totals, rows
    monkeypatch.setattr(score_run, "score", bad)
    with pytest.raises(ValueError, match="counts are missing or malformed"):
        build(inputs)


def test_rechecks_inputs_after_scoring(inputs, monkeypatch):
    from benchmarks.public_postings.keyer import score_run
    original = score_run.score
    def mutate(*args):
        result = original(*args)
        path = part(inputs).expectations
        path.write_bytes(path.read_bytes() + b"\n")
        return result
    monkeypatch.setattr(score_run, "score", mutate)
    with pytest.raises(ValueError, match="bytes changed"):
        build(inputs)


def test_production_requires_the_current_qualified_registry(monkeypatch):
    from applypilot.autopilot import readiness
    monkeypatch.setattr(readiness, "MIN_CLAIMED", 100)
    with pytest.raises(ValueError, match="72a readiness API is incompatible"):
        pool.build_summary([], {})


def test_readiness_registry_from_another_checkout_is_rejected(monkeypatch):
    from applypilot.autopilot import readiness
    monkeypatch.setattr(readiness, "__file__", "/synthetic/another-checkout/readiness.py")
    with pytest.raises(ValueError, match="registry must come from this frozen driver"):
        pool.build_summary([], {})


def test_production_lookup_uses_the_current_readiness_api(inputs, monkeypatch):
    from applypilot.autopilot import readiness
    monkeypatch.setattr(readiness, "MIN_CLAIMED", 300)
    monkeypatch.setattr(readiness, "SEALED_PIN_PAIRS", inputs["registry"], raising=False)
    monkeypatch.setattr(readiness, "SEALED_REQUIRED_PARTS", pool.REQUIRED_PARTS, raising=False)
    monkeypatch.setattr(pool, "_clean_source", lambda: None)
    assert pool.build_summary(inputs["parts"], inputs["candidate"])["postings"] == 4


def test_loader_errors_cannot_export_synthetic_private_key_text(inputs, monkeypatch):
    from benchmarks.public_postings.keyer import score_run
    def fail(_):
        raise SystemExit("SYNTHETIC_PRIVATE_KEY_TEXT")
    monkeypatch.setattr(score_run, "load_keys", fail)
    with pytest.raises(ValueError) as error:
        build(inputs)
    assert "SYNTHETIC_PRIVATE_KEY_TEXT" not in str(error.value)
    assert error.value.__cause__ is None


def test_helpers_from_another_checkout_are_rejected(inputs, monkeypatch):
    from benchmarks.public_postings.keyer import score_run
    monkeypatch.setattr(score_run, "__file__", "/synthetic/another-checkout/score_run.py")
    with pytest.raises(ValueError, match="frozen scoring"):
        build(inputs)


def test_cli_writes_only_a_new_private_importer_artifact(inputs, tmp_path, monkeypatch, capsys):
    manifest = tmp_path / "manifest.json"
    output = tmp_path / "summary.json"
    write(manifest, {"candidate": inputs["candidate"], "parts": [
        {"part": p.part, "capture": str(p.capture), "expectations": str(p.expectations),
         "results": [str(path) for path in p.results]} for p in inputs["parts"]]})
    monkeypatch.setattr(pool, "_qualified_registry", lambda: inputs["registry"])
    monkeypatch.setattr(pool, "_clean_source", lambda: None)
    monkeypatch.setattr(sys, "argv", ["sealed_summary", "--manifest", str(manifest), "--output", str(output)])
    from applypilot.autopilot import readiness
    monkeypatch.setattr(readiness, "record", lambda *_args, **_kwargs: pytest.fail("readiness state was written"))
    pool.main()
    assert output.stat().st_mode & 0o777 == 0o600
    assert read(output)["identity"]["benchmark_set"] == "sealed"
    assert capsys.readouterr().out == "sealed readiness summary written\n"
    before = output.read_bytes()
    with pytest.raises(SystemExit) as error:
        pool.main()
    assert error.value.code == 2 and output.read_bytes() == before
