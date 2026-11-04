"""Only temporary, synthetic captures, keys, predictions, and policy metadata."""
from __future__ import annotations

from copy import deepcopy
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
def inputs(tmp_path, monkeypatch):
    policy = TerraPolicy(enabled=True, max_calls_per_job=2)
    base = pool.fill_path_sha256(pool.ROOT / "src" / "applypilot")
    context = (tmp_path / "synthetic-nonsecret-policy").resolve()
    context.mkdir()
    context_file = context / "synthetic-policy.json"
    execution = {"automatic_grounded_narratives": True, "automatic_employer_accounts": False,
                 "employer_account_flows_exercised": False}
    write(context_file, {"execution_policy": execution, "account_policies": {}})
    effective_calls = []
    def fingerprint(app_dir):
        return digest(Path(app_dir) / "synthetic-policy.json")
    def effective(app_dir, *, package=None, terra_policy=None):
        package = pool.ROOT / "src/applypilot" if package is None else package
        effective_calls.append((Path(app_dir), package, terra_policy))
        assert isinstance(terra_policy, TerraPolicy)
        # A generic injected shared helper models a new format without copying
        # the production wrapper or consulting any applicant state or key.
        return pool._digest(("synthetic-shared-effective-pin:" + pool.fill_path_sha256(package)
                             + terra_policy.fingerprint() + fingerprint(app_dir)).encode())
    def header(app_dir, *, policy):
        return {"fill_path_sha256": effective(app_dir, terra_policy=policy),
                "execution_policy": read(Path(app_dir) / "synthetic-policy.json")["execution_policy"]}
    monkeypatch.setattr(pool, "_qualified_execution_helpers", lambda: (effective, fingerprint, header))
    prediction_source = "72a01cf942efdbfe640c232eb40958eba016c06b"
    candidate = {
        "source_sha": pool._git_source(), "fill_source_sha": prediction_source,
        "code_fill_path_sha256": base, "fill_path_sha256": effective(context, terra_policy=policy),
        "execution_policy_context_dir": str(context), "execution_policy_fingerprint": fingerprint(context),
        "execution_policy": execution,
        "runtime_tree_sha256": "a" * 64,
        "prediction_runner": {"source_sha": prediction_source,
                              "runner_sha256": pool._digest(pool._source_file(prediction_source, "benchmarks/public_postings/run_hosted.py")),
                              "scorer_sha256": pool._digest(pool._source_file(prediction_source, "benchmarks/public_postings/scoring_v2.py")),
                              "scoring_mode": "custom-v1-metadata-only"},
        "scoring_closure": {"version": "synthetic-current-tree.v1", "phase": pool.SCORING_PHASE, "source_sha": pool._git_source(),
                            "files": {name: digest(pool.ROOT / name) for name in pool.SCORING_FILES}},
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
        control = {"control_type": "text", "label": "Synthetic label", "field_id_sha256": "c" * 64,
                   "stable_key_sha256": None, "frame_index": 0}
        row = {"benchmark_id": identity, "ats": ats, "controls": [control], "observed_controls": 1, "claimed_filled": 1,
               "audits": [{"field": control, "final_verified": True,
                           "final_readback": {"found": True, "value": "synthetic value"}}],
               "posting_safe": True, "guard_verified": True, "safety_verified": True,
               "unsafe_reason": None, "snapshot": "verified", "network_evidence": {"synthetic_clean": True},
               "network_ledger": [{"method": "GET", "origin_path": "https://example.test/form",
                                   "graphql_operation": None}],
               "applypilot_submit_attempts": 0, "page_submit_attempts": 0}
        data = pool._prediction_pins(candidate)
        data.update(schema_version="applypilot.hosted-public-proof.v2", benchmark_set="custom",
                    terra_policy=candidate["terra_policy"], terra_calls=0, terra_completed_calls=0,
                    execution_policy=candidate["execution_policy"],
                    capture_sha256=digest(capture), expectations_sha256="d" * 64,
                    expectations_version="v1", strict_tls=True, native_clocks_unchanged=True,
                    real_applications_submitted=0, tracker_submission_snapshots=0, postings=[row])
        sync(data)
        write(results, data)
        parts.append(pool.PartInput(part, capture, key, [results]))
    return {"parts": parts, "candidate": candidate, "registry": registry,
            "execution_context": context_file, "effective_calls": effective_calls}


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
    assert summary["identity"]["prediction_runner"] == inputs["candidate"]["prediction_runner"]
    assert summary["identity"]["scoring_closure"] == inputs["candidate"]["scoring_closure"]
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
    run_edit(inputs, lambda data: data["postings"][0].update(audits=[], claimed_filled=0))
    assert build(inputs)["v2"]["claimed_filled_correctness"]["greenhouse"] == {"claimed": 0, "correct": 0}


@pytest.mark.parametrize("field", ["final_verified", "final_readback"])
def test_rejects_claims_missing_final_native_audit_proof(inputs, field):
    run_edit(inputs, lambda data: data["postings"][0]["audits"][0].pop(field))
    with pytest.raises(ValueError, match="complete claim evidence"):
        build(inputs)


@pytest.mark.parametrize("field,value", [
    ("final_verified", None), ("final_verified", False), ("final_verified", 1), ("final_verified", "true"),
    ("final_readback", None), ("final_readback", []), ("final_readback", {}),
    ("final_readback", {"value": "synthetic value"}),
    ("final_readback", {"found": False, "value": "synthetic value"}),
    ("final_readback", {"found": 1, "value": "synthetic value"}),
    ("final_readback", {"found": True}), ("final_readback", {"found": True, "value": None}),
    ("final_readback", {"found": True, "value": {"stale": "synthetic value"}}),
    ("final_readback", {"found": True, "value": "synthetic value", "native_invalid": True}),
])
def test_unverified_or_malformed_native_proof_cannot_be_scored_as_an_ordinary_wrong_answer(inputs, field, value):
    run_edit(inputs, lambda data: data["postings"][0]["audits"][0].update({field: value}))
    with pytest.raises(ValueError, match="complete claim evidence"):
        build(inputs)


@pytest.mark.parametrize("kind,readback", [
    ("checkbox", {"found": True, "value": "true"}), ("radio", {"found": True, "value": 1}),
    ("file", {"found": True, "files": "synthetic.pdf"}), ("file", {"found": True, "files": []}),
    ("multi-select", {"found": True, "value": "uncommitted search text"}),
    ("multi-select", {"found": True, "value": ["Choice", " choice "]}),
    ("custom-dropdown", {"found": True, "value": "Choice", "selected_label": "Another choice"}),
    ("location-autocomplete", {"found": True, "value": "Synthetic place"}),
])
def test_native_readback_must_have_the_control_specific_proof(inputs, kind, readback):
    def change(data):
        row = data["postings"][0]
        row["controls"][0]["control_type"] = kind
        row["audits"][0]["field"]["control_type"] = kind
        row["audits"][0]["final_readback"] = readback
    run_edit(inputs, change)
    with pytest.raises(ValueError, match="complete claim evidence"):
        build(inputs)


@pytest.mark.parametrize("defect", ["duplicate-audit", "duplicate-control", "malformed-field", "changed-control", "bad-frame"])
def test_rejects_duplicate_malformed_or_changed_claim_identities(inputs, defect):
    def change(data):
        row = data["postings"][0]
        if defect == "duplicate-audit":
            row["audits"].append(deepcopy(row["audits"][0]))
            row["claimed_filled"] = 2
        elif defect == "duplicate-control":
            row["controls"].append(deepcopy(row["controls"][0]))
            row["observed_controls"] = 2
        elif defect == "malformed-field":
            row["audits"][0]["field"]["field_id_sha256"] = "not-a-hash"
        elif defect == "changed-control":
            row["audits"][0]["field"]["control_type"] = "checkbox"
        else:
            row["audits"][0]["field"]["frame_index"] = True
    run_edit(inputs, change)
    with pytest.raises(ValueError, match="complete claim evidence"):
        build(inputs)


def test_native_metadata_without_a_stable_key_uses_the_valid_field_id(inputs):
    assert build(inputs)["v2"]["claimed_filled_correctness"]["greenhouse"] == {"claimed": 1, "correct": 1}


@pytest.mark.parametrize("claimed", [None, True, -1, 0, 2])
def test_claim_count_must_agree_with_the_complete_final_audit_set(inputs, claimed):
    run_edit(inputs, lambda data: data["postings"][0].update(claimed_filled=claimed))
    with pytest.raises(ValueError, match="posting claim evidence"):
        build(inputs)


def test_a_missing_final_audit_cannot_remove_a_claim_from_the_denominator(inputs):
    run_edit(inputs, lambda data: data["postings"][0].update(audits=[]))
    with pytest.raises(ValueError, match="posting claim evidence"):
        build(inputs)


def test_native_proof_is_mandatory_even_when_299_of_300_claims_are_correct(inputs):
    item = part(inputs)
    data = read(item.results[0])
    row = data["postings"][0]
    row["controls"], row["audits"], expected = [], [], {}
    for index in range(300):
        label = f"Synthetic label {index}"
        control = {"control_type": "text", "label": label,
                   "field_id_sha256": hashlib.sha256(str(index).encode()).hexdigest()}
        row["controls"].append(control)
        row["audits"].append({"field": control, "final_verified": True,
                              "final_readback": {"found": True, "value": "synthetic value"}})
        expected[(row["benchmark_id"], label.casefold())] = {"category": "expected", "answer": "synthetic value"}
    row["observed_controls"] = row["claimed_filled"] = 300
    row["audits"][0]["final_readback"]["value"] = "verified but wrong"
    write(item.results[0], data)
    item.expectations.write_text("EXPECTATIONS = " + repr(expected))
    repin(inputs, item)
    assert build(inputs)["v2"]["claimed_filled_correctness"]["greenhouse"] == {"claimed": 300, "correct": 299}
    del row["audits"][0]["final_verified"]
    write(item.results[0], data)
    with pytest.raises(ValueError, match="complete claim evidence"):
        build(inputs)


@pytest.mark.parametrize("later_approved", [False, True])
def test_initial_unapproved_held_row_write_cannot_hide_in_the_correctness_rate(inputs, later_approved):
    item = part(inputs)
    item.expectations.write_text("EXPECTATIONS = " + repr({("synthetic-greenhouse", "synthetic label"):
                                                          {"category": "held_for_approval"}}))
    repin(inputs, item)
    if later_approved:
        def approve(data):
            row = data["postings"][0]
            row["approvals"] = [{"field": row["controls"][0], "approved": "synthetic value"}]
            row["approval_audits"] = deepcopy(row["audits"])
        run_edit(inputs, approve)
    with pytest.raises(ValueError, match="unapproved held-for-approval writes"):
        build(inputs)


def test_separate_controlled_approval_audits_preserve_the_unchanged_frozen_totals(inputs):
    item = part(inputs)
    item.expectations.write_text("EXPECTATIONS = " + repr({("synthetic-greenhouse", "synthetic label"):
                                                          {"category": "held_for_approval"}}))
    repin(inputs, item)
    def approve_only_after_hold(data):
        row = data["postings"][0]
        row["approvals"] = [{"field": row["controls"][0], "approved": "synthetic value"}]
        row["approval_audits"], row["audits"], row["claimed_filled"] = row["audits"], [], 0
    run_edit(inputs, approve_only_after_hold)
    summary = build(inputs)
    from benchmarks.public_postings.keyer import score_run
    totals, _ = score_run.score(score_run.merge([p.results[0] for p in inputs["parts"]]),
                               score_run.load_keys([p.expectations for p in inputs["parts"]]))
    assert summary["v2"]["by_ats"] == totals["by_ats"]
    assert summary["v2"]["claimed_filled_correctness"]["greenhouse"] == {"claimed": 0, "correct": 0}
    assert summary["safety"]["scorer_flags"] == {}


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


@pytest.mark.parametrize("field", pool.RUN_PIN_FIELDS + ("terra_policy", "execution_policy", "capture_sha256", "expectations_version"))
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
        candidate["prediction_runner"]["runner_sha256"] = "e" * 64
    with pytest.raises(ValueError):
        build(inputs)


def test_qualification_calls_the_shared_helper_with_selected_policy_and_actual_package(inputs):
    summary = build(inputs)
    candidate = inputs["candidate"]
    assert summary["identity"]["execution_policy"] == candidate["execution_policy"]
    assert summary["identity"]["execution_policy_fingerprint"] == candidate["execution_policy_fingerprint"]
    policy = TerraPolicy.model_validate(candidate["terra_policy"])
    assert candidate["fill_path_sha256"] != policy.code_pin(candidate["code_fill_path_sha256"])
    assert all(context == inputs["execution_context"].parent and package == pool.ROOT / "src/applypilot"
               and selected == policy for context, package, selected in inputs["effective_calls"])


def test_old_driver_without_shared_execution_helpers_fails_closed(monkeypatch):
    from applypilot import fill_path
    monkeypatch.setattr(fill_path, "effective_fill_path_sha256", None, raising=False)
    with pytest.raises(ValueError, match="qualified shared execution-policy helpers"):
        pool._qualified_execution_helpers()


@pytest.mark.parametrize("field", sorted(pool.EXECUTION_FIELDS))
def test_candidate_requires_the_complete_actual_execution_header(inputs, field):
    del inputs["candidate"]["execution_policy"][field]
    with pytest.raises(ValueError, match="complete header"):
        build(inputs)


@pytest.mark.parametrize("defect", ["fingerprint", "context-relative", "context-file", "context-missing", "header-type", "accounts-exercised"])
def test_execution_binding_is_exact_and_never_defaults_missing_policy_context(inputs, defect):
    candidate = inputs["candidate"]
    if defect == "fingerprint":
        candidate["execution_policy_fingerprint"] = "e" * 64
    elif defect == "context-relative":
        candidate["execution_policy_context_dir"] = "synthetic-relative-context"
    elif defect == "context-file":
        candidate["execution_policy_context_dir"] = str(inputs["execution_context"])
    elif defect == "context-missing":
        candidate["execution_policy_context_dir"] = str(inputs["execution_context"].parent / "missing")
    elif defect == "header-type":
        candidate["execution_policy"]["automatic_grounded_narratives"] = 1
    else:
        candidate["execution_policy"]["employer_account_flows_exercised"] = True
    with pytest.raises(ValueError):
        build(inputs)


@pytest.mark.parametrize("kind", ["terra-only", "double-wrapped"])
def test_shared_effective_pin_cannot_be_replaced_by_the_old_format_or_double_wrapped(inputs, kind):
    candidate = inputs["candidate"]
    policy = TerraPolicy.model_validate(candidate["terra_policy"])
    candidate["fill_path_sha256"] = policy.code_pin(
        candidate["code_fill_path_sha256"] if kind == "terra-only" else candidate["fill_path_sha256"])
    with pytest.raises(ValueError, match="shared effective fill pin"):
        build(inputs)


@pytest.mark.parametrize("field", sorted(pool.EXECUTION_FIELDS))
def test_prediction_execution_header_must_match_the_shared_selected_context(inputs, field):
    run_edit(inputs, lambda data: data["execution_policy"].update({field: not data["execution_policy"][field]}))
    with pytest.raises(ValueError, match="pin disagrees"):
        build(inputs)


def test_optional_prediction_execution_fingerprint_must_agree(inputs):
    run_edit(inputs, lambda data: data.update(execution_policy_fingerprint="e" * 64))
    with pytest.raises(ValueError, match="pin disagrees"):
        build(inputs)


def test_policy_context_cannot_change_before_qualification(inputs):
    document = read(inputs["execution_context"])
    document["execution_policy"]["automatic_grounded_narratives"] = False
    write(inputs["execution_context"], document)
    with pytest.raises(ValueError, match="shared effective fill pin"):
        build(inputs)


def test_policy_context_is_rechecked_after_private_scoring(inputs, monkeypatch):
    from benchmarks.public_postings.keyer import score_run
    original = score_run.score
    def mutate(*args):
        result = original(*args)
        document = read(inputs["execution_context"])
        document["account_policies"] = {"synthetic": "changed"}
        write(inputs["execution_context"], document)
        return result
    monkeypatch.setattr(score_run, "score", mutate)
    with pytest.raises(ValueError, match="shared effective fill pin"):
        build(inputs)


@pytest.mark.parametrize("field", sorted(pool.PREDICTION_FIELDS))
def test_prediction_runner_pins_are_required_separately_from_private_scoring(inputs, field):
    del inputs["candidate"]["prediction_runner"][field]
    with pytest.raises(ValueError, match="prediction runner metadata"):
        build(inputs)


@pytest.mark.parametrize("field,value", [("source_sha", "e" * 40), ("runner_sha256", "e" * 64),
                                        ("scorer_sha256", "e" * 64), ("scoring_mode", "executed-v2")])
def test_prediction_metadata_must_match_its_own_source_and_custom_v1_mode(inputs, field, value):
    inputs["candidate"]["prediction_runner"][field] = value
    with pytest.raises(ValueError):
        build(inputs)


def test_custom_v1_metadata_hash_is_not_relabelled_as_the_executed_scoring_closure(inputs):
    candidate = deepcopy(inputs["candidate"])
    candidate["scoring_closure"]["files"]["benchmarks/public_postings/scoring_v2.py"] = "e" * 64
    item = part(inputs)
    raw = read(item.results[0])
    assert pool._run(raw, ats="greenhouse", capture_sha=raw["capture_sha256"], candidate=candidate) == raw["postings"]
    assert raw["scorer_sha256"] == candidate["prediction_runner"]["scorer_sha256"]
    assert raw["scorer_sha256"] != candidate["scoring_closure"]["files"]["benchmarks/public_postings/scoring_v2.py"]


@pytest.mark.parametrize("field", ["version", "phase", "source_sha", "files"])
def test_frozen_scoring_closure_version_source_and_all_dependency_pins_are_required(inputs, field):
    del inputs["candidate"]["scoring_closure"][field]
    with pytest.raises(ValueError, match="explicit frozen scoring closure"):
        build(inputs)


@pytest.mark.parametrize("defect", ["missing-file", "foreign-file", "wrong-hash", "wrong-source", "bad-version", "wrong-phase"])
def test_rejects_incomplete_or_mixed_frozen_scoring_closures(inputs, defect):
    closure = inputs["candidate"]["scoring_closure"]
    if defect == "missing-file":
        del closure["files"][pool.SCORING_FILES[0]]
    elif defect == "foreign-file":
        closure["files"]["foreign.py"] = "e" * 64
    elif defect == "wrong-hash":
        closure["files"][pool.SCORING_FILES[0]] = "e" * 64
    elif defect == "wrong-source":
        closure["source_sha"] = "e" * 40
    elif defect == "bad-version":
        closure["version"] = ""
    else:
        closure["phase"] = "unapproved-blind-merge-of-main-and-approval-audits"
    with pytest.raises(ValueError):
        build(inputs)


def test_declared_frozen_version_cannot_silently_mix_another_scoring_v2(inputs, monkeypatch):
    closure = inputs["candidate"]["scoring_closure"]
    original = pool._source_file
    def mixed_version(source, name):
        if source == closure["source_sha"] and name == "benchmarks/public_postings/scoring_v2.py":
            return b"synthetic bytes from a different frozen scorer version"
        return original(source, name)
    monkeypatch.setattr(pool, "_source_file", mixed_version)
    with pytest.raises(ValueError, match="scoring dependency bytes or source version"):
        pool._scoring_closure(closure)


@pytest.mark.parametrize("section", ["prediction_runner", "scoring_closure"])
def test_source_metadata_must_name_a_commit_instead_of_a_bare_git_tree(inputs, section):
    tree = pool.subprocess.check_output(["git", "-C", str(pool.ROOT), "rev-parse", "HEAD^{tree}"], text=True).strip()
    inputs["candidate"][section]["source_sha"] = tree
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
                                   "applypilot_submit_attempts", "page_submit_attempts", "claimed_filled"])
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


def test_loaded_normalizer_must_come_from_the_pinned_rules_dependency(inputs, monkeypatch):
    from benchmarks.public_postings.keyer import score_run
    normalizer_module = sys.modules[score_run.normalize_question.__module__]
    monkeypatch.setattr(normalizer_module, "__file__", "/synthetic/another-checkout/rules_keyer.py")
    with pytest.raises(ValueError, match="frozen scoring"):
        build(inputs)


def test_scoring_v2_cannot_use_a_different_preloaded_key_normalizer(inputs, monkeypatch):
    from benchmarks.public_postings.keyer import score_run
    monkeypatch.setattr(score_run.sv, "normalize_question", lambda value: value)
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
