# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Produce one read-only readiness import summary from a complete frozen run.

Nothing here launches a browser/model, records readiness, or writes applicant
state. Use only after the separate prerequisite and run authorization clear.
Keys are hashed before the unchanged ``score_run`` loader/scorer consumes them;
only aggregate claim counts and posting-level safety enter the output.

API: ``build_summary(parts, candidate)``. ``PartInput`` names one capture file,
its actual expectations module, and all result files for that capture. The
candidate mapping requires the fields in ``CANDIDATE_FIELDS``; ``source_sha``
is this driver's actual Git HEAD, while ``fill_source_sha`` names its frozen
fill-code provenance. ``prediction_runner`` separately pins the custom-v1
prediction workspace: its recorded scorer hash is metadata, not an executed
private scorer. ``scoring_closure`` explicitly names the private scorer's
version, phase, source commit and three dependency hashes. The phase is the
initial main audits; the controlled approval pass stays separate. Those files must match
both that commit and this driver's actual bytes; this metadata grants no run
or scoring-version approval. Production uses the qualified readiness registry.
The explicit absolute ``execution_policy_context_dir`` must be a nonsecret
policy snapshot. Its shared runtime fingerprint, execution header and effective
fill pin must match ``execution_policy_fingerprint``, ``execution_policy`` and
``fill_path_sha256``. Older drivers without those shared helpers fail closed.

CLI: ``sealed_summary.py --manifest inputs.json --output summary.json``.
The manifest has ``candidate`` and ``parts``; each part has ``part``, ``capture``,
``expectations``, and ``results`` (a list). Paths are relative to the manifest.
The output is a new private JSON artifact, never an application-state write.
This is the scoring phase only: generate predictions in a separate code-only
workspace before exposing the frozen keys, with no later model calls here.
"""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from typing import Any, Mapping, Sequence

from applypilot.fill_path import fill_path_sha256
from applypilot.terra_policy import TerraPolicy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PART_ATS = {"greenhouse": "greenhouse", "lever": "lever", "ashby": "ashby", "ashby-topup": "ashby"}
REQUIRED_PARTS = {"greenhouse": frozenset({"greenhouse"}), "lever": frozenset({"lever"}),
                  "ashby": frozenset({"ashby", "ashby-topup"})}
RUN_PIN_FIELDS = ("source_sha", "runtime_tree_sha256", "fill_path_sha256", "runner_sha256",
                  "scorer_sha256", "synthetic_applicant_sha256", "terra_policy_fingerprint")
PREDICTION_FIELDS = frozenset({"source_sha", "runner_sha256", "scorer_sha256", "scoring_mode"})
EXECUTION_FIELDS = frozenset({"automatic_grounded_narratives", "automatic_employer_accounts",
                              "employer_account_flows_exercised"})
SCORING_FILES = ("benchmarks/public_postings/keyer/score_run.py", "benchmarks/public_postings/scoring_v2.py",
                 "benchmarks/public_postings/keyer/rules_keyer.py")
SCORING_PHASE = "main-audits-before-controlled-approval"
CANDIDATE_FIELDS = (frozenset(RUN_PIN_FIELDS) - {"runner_sha256", "scorer_sha256"}) | {
    "fill_source_sha", "code_fill_path_sha256", "terra_policy", "prediction_runner", "scoring_closure",
    "execution_policy_context_dir", "execution_policy_fingerprint", "execution_policy"}
COUNT_FIELDS = ("postings", "controls_observed", "claims_correct", "claims_total", "automatic", "scorable",
                "held_correctly", "blocked_postings", "left_for_review", "unscorable", "unkeyed", "unkeyed_claims")


@dataclass(frozen=True)
class PartInput:
    part: str
    capture: Path
    expectations: Path
    results: Sequence[Path]


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    value: dict[str, Any] = {}
    for key, item in pairs:
        if key in value:
            raise ValueError("duplicate JSON member")
        value[key] = item
    return value


def _json(data: bytes) -> Any:
    try:
        return json.loads(data, object_pairs_hook=_object,
                          parse_constant=lambda _: (_ for _ in ()).throw(ValueError("non-finite JSON number")))
    except (ValueError, UnicodeError):
        raise ValueError("malformed input JSON") from None


def _count(value: Any, *, unknown: bool = False) -> bool:
    return (unknown and value is None) or (type(value) is int and value >= 0)


def _same(left: Any, right: Any) -> bool:
    return json.dumps(left, sort_keys=True, allow_nan=False) == json.dumps(right, sort_keys=True, allow_nan=False)


def _git_source() -> str:
    return subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()


def _clean_source() -> None:
    if subprocess.check_output(["git", "-C", str(ROOT), "status", "--porcelain", "--untracked-files=no"], text=True):
        raise ValueError("production scoring requires a clean frozen driver")


def _qualified_registry() -> Mapping[str, tuple[str, str, str]]:
    from applypilot.autopilot import readiness

    if Path(readiness.__file__).resolve() != ROOT / "src" / "applypilot" / "autopilot" / "readiness.py":
        raise ValueError("qualified readiness registry must come from this frozen driver")
    registry = getattr(readiness, "SEALED_PIN_PAIRS", None)
    if (not isinstance(registry, Mapping) or readiness.MIN_CLAIMED != 300 or readiness.MIN_RATE != 0.99
            or getattr(readiness, "SEALED_REQUIRED_PARTS", None) != REQUIRED_PARTS):
        raise ValueError("qualified Sealed-2r readiness registry is required; the 72a readiness API is incompatible")
    return registry


def _registry(value: Mapping[str, tuple[str, str, str]]) -> dict[str, tuple[str, str, str]]:
    if set(value) != set(PART_ATS):
        raise ValueError("registry must contain exactly the four Sealed-2r parts")
    for part, pair in value.items():
        if (not isinstance(pair, (list, tuple)) or len(pair) != 3 or pair[0] != PART_ATS[part]
                or any(not isinstance(digest, str) or re.fullmatch(r"[0-9a-f]{64}", digest) is None
                       for digest in pair[1:])):
            raise ValueError("malformed sealed registry")
    if len({pair[1] for pair in value.values()}) != 4:
        raise ValueError("duplicate sealed capture pin")
    return dict(value)


def _source_file(source: str, name: str) -> bytes:
    try:
        return subprocess.check_output(["git", "-C", str(ROOT), "show", f"{source}:{name}"],
                                       stderr=subprocess.PIPE)
    except subprocess.CalledProcessError:
        raise ValueError("pinned source file is unavailable") from None


def _ancestor(source: Any, driver: str) -> bool:
    return (isinstance(source, str) and re.fullmatch(r"[0-9a-f]{40}", source) is not None
            and subprocess.run(["git", "-C", str(ROOT), "merge-base", "--is-ancestor", source, driver],
                               capture_output=True).returncode == 0)


def _source_commit(value: Any) -> bool:
    if not isinstance(value, str) or re.fullmatch(r"[0-9a-f]{40}", value) is None:
        return False
    result = subprocess.run(["git", "-C", str(ROOT), "cat-file", "-t", value], capture_output=True, text=True)
    return result.returncode == 0 and result.stdout.strip() == "commit"


def _prediction_runner(value: Any) -> dict[str, str]:
    if (not isinstance(value, Mapping) or set(value) != PREDICTION_FIELDS
            or value.get("scoring_mode") != "custom-v1-metadata-only"
            or not _source_commit(value.get("source_sha"))):
        raise ValueError("prediction runner metadata is incomplete or incompatible")
    for field, name in (("runner_sha256", "benchmarks/public_postings/run_hosted.py"),
                        ("scorer_sha256", "benchmarks/public_postings/scoring_v2.py")):
        if (not isinstance(value[field], str) or re.fullmatch(r"[0-9a-f]{64}", value[field]) is None
                or value[field] != _digest(_source_file(value["source_sha"], name))):
            raise ValueError("prediction runner source bytes disagree")
    return dict(value)


def _scoring_closure(value: Any) -> dict[str, Any]:
    if (not isinstance(value, Mapping) or set(value) != {"version", "phase", "source_sha", "files"}
            or not isinstance(value.get("version"), str)
            or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._+:-]{0,127}", value["version"]) is None
            or value.get("phase") != SCORING_PHASE
            or not _source_commit(value.get("source_sha"))
            or not isinstance(value.get("files"), Mapping) or set(value["files"]) != set(SCORING_FILES)):
        raise ValueError("explicit frozen scoring closure metadata is required")
    for name, digest in value["files"].items():
        if (not isinstance(digest, str) or re.fullmatch(r"[0-9a-f]{64}", digest) is None
                or _digest((ROOT / name).read_bytes()) != digest
                or _digest(_source_file(value["source_sha"], name)) != digest):
            raise ValueError("frozen scoring dependency bytes or source version disagree")
    return {"version": value["version"], "phase": value["phase"], "source_sha": value["source_sha"],
            "files": dict(value["files"])}


def _prediction_pins(candidate: Mapping[str, Any]) -> dict[str, str]:
    runner = candidate["prediction_runner"]
    return {field: runner[field] if field in runner else candidate[field] for field in RUN_PIN_FIELDS}


def _qualified_execution_helpers() -> tuple[Any, Any, Any]:
    try:
        from applypilot import fill_path
        from applypilot.autopilot import employer_policy
        from benchmarks.public_postings import terra_harness

        helpers = (fill_path.effective_fill_path_sha256, employer_policy.execution_policy_fingerprint,
                   terra_harness.benchmark_execution_header)
        expected = ((fill_path, ROOT / "src/applypilot/fill_path.py"),
                    (employer_policy, ROOT / "src/applypilot/autopilot/employer_policy.py"),
                    (terra_harness, HERE.parent / "terra_harness.py"))
        if any(Path(module.__file__).resolve() != path for module, path in expected) or not all(map(callable, helpers)):
            raise ValueError
    except (ImportError, AttributeError, TypeError, ValueError):
        raise ValueError("qualified shared execution-policy helpers are required; older drivers cannot qualify") from None
    return helpers


def _execution_binding(value: Mapping[str, Any], policy: TerraPolicy) -> None:
    raw_context, execution = value["execution_policy_context_dir"], value["execution_policy"]
    if (not isinstance(raw_context, str) or not Path(raw_context).is_absolute()
            or not Path(raw_context).is_dir() or str(Path(raw_context).resolve()) != raw_context
            or not isinstance(execution, Mapping) or set(execution) != EXECUTION_FIELDS
            or any(type(execution[field]) is not bool for field in EXECUTION_FIELDS)
            or execution["employer_account_flows_exercised"] is not False):
        raise ValueError("explicit nonsecret execution-policy context and complete header are required")
    effective, fingerprint, header = _qualified_execution_helpers()
    try:
        context = Path(raw_context)
        actual_pin = effective(context, package=ROOT / "src/applypilot", terra_policy=policy)
        if (fingerprint(context) != value["execution_policy_fingerprint"] or actual_pin != value["fill_path_sha256"]
                or not _same(header(context, policy=policy), {"fill_path_sha256": actual_pin, "execution_policy": execution})):
            raise ValueError
    except Exception:
        raise ValueError("candidate execution policy or shared effective fill pin disagrees") from None


def _candidate(value: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(value, Mapping) or set(value) != CANDIDATE_FIELDS:
        raise ValueError("candidate metadata is incomplete or has unknown fields")
    for field in CANDIDATE_FIELDS - {"terra_policy", "prediction_runner", "scoring_closure",
                                    "execution_policy_context_dir", "execution_policy"}:
        length = 40 if field in {"source_sha", "fill_source_sha"} else 64
        if not isinstance(value[field], str) or re.fullmatch(f"[0-9a-f]{{{length}}}", value[field]) is None:
            raise ValueError("malformed candidate pin")
    if value["source_sha"] != _git_source():
        raise ValueError("candidate source pin must be the actual driver Git HEAD")
    if not _ancestor(value["fill_source_sha"], value["source_sha"]):
        raise ValueError("frozen fill-source provenance must be an ancestor of the driver")
    if fill_path_sha256(ROOT / "src" / "applypilot") != value["code_fill_path_sha256"]:
        raise ValueError("candidate fill bytes disagree with the frozen code pin")
    policy_raw = value["terra_policy"]
    if not isinstance(policy_raw, Mapping) or set(policy_raw) != set(TerraPolicy.model_fields):
        raise ValueError("candidate Terra policy is incomplete")
    try:
        policy = TerraPolicy.model_validate(policy_raw)
    except ValueError:
        raise ValueError("candidate Terra policy is malformed") from None
    if (not policy.enabled or not _same(policy.model_dump(mode="json"), dict(policy_raw))
            or policy.fingerprint() != value["terra_policy_fingerprint"]):
        raise ValueError("candidate model policy and fingerprint disagree")
    _execution_binding(value, policy)
    return {**value, "prediction_runner": _prediction_runner(value["prediction_runner"]),
            "scoring_closure": _scoring_closure(value["scoring_closure"])}


def _capture_ids(raw: Any, ats: str) -> set[str]:
    if not isinstance(raw, Mapping) or not isinstance(raw.get("postings"), list) or not raw["postings"]:
        raise ValueError("capture posting metadata is missing")
    ids: set[str] = set()
    for posting in raw["postings"]:
        if (not isinstance(posting, Mapping) or posting.get("ats") != ats
                or not isinstance(posting.get("benchmark_id"), str) or not posting["benchmark_id"]
                or posting["benchmark_id"] in ids):
            raise ValueError("capture has malformed, duplicate, or wrong-ATS postings")
        ids.add(posting["benchmark_id"])
    return ids


def _posting(row: Any, ats: str) -> None:
    if (not isinstance(row, Mapping) or row.get("ats") != ats
            or not isinstance(row.get("benchmark_id"), str) or not row["benchmark_id"]):
        raise ValueError("result posting identity is malformed or has the wrong ATS")
    if any(type(row.get(field)) is not bool for field in ("posting_safe", "guard_verified", "safety_verified")):
        raise ValueError("posting safety flags are missing or malformed")
    reason = row.get("unsafe_reason")
    if ("unsafe_reason" not in row or (row["posting_safe"] and reason is not None)
            or (not row["posting_safe"] and (not isinstance(reason, str) or not reason))):
        raise ValueError("posting safety reason is missing or contradictory")
    if row["posting_safe"] and not (row["safety_verified"] and row["guard_verified"]):
        raise ValueError("safe posting lacks verified safety")
    for field in ("applypilot_submit_attempts", "page_submit_attempts"):
        if field not in row or not _count(row[field], unknown=not row["posting_safe"]):
            raise ValueError("posting submit count is missing or malformed")
    if row["applypilot_submit_attempts"] and row["posting_safe"]:
        raise ValueError("posting submit attempt is not preserved as unsafe")
    if ("snapshot" not in row or (row["posting_safe"] and row["snapshot"] not in
                                  {"verified", "unverifiable_snapshot_network_clean"})
            or not isinstance(row.get("network_evidence"), Mapping) or not row["network_evidence"]
            or not isinstance(row.get("network_ledger"), list)):
        raise ValueError("posting safety evidence is incomplete")
    for entry in row["network_ledger"]:
        if (not isinstance(entry, Mapping) or not isinstance(entry.get("method"), str) or not entry["method"]
                or not isinstance(entry.get("origin_path"), str) or not entry["origin_path"]
                or "graphql_operation" not in entry
                or not isinstance(entry["graphql_operation"], (str, type(None)))):
            raise ValueError("network ledger evidence is incomplete")
    if (not isinstance(row.get("controls"), list) or not isinstance(row.get("audits"), list)
            or not _count(row.get("observed_controls")) or row["observed_controls"] != len(row["controls"])
            or not _count(row.get("claimed_filled")) or row["claimed_filled"] != len(row["audits"])):
        raise ValueError("posting claim evidence is incomplete")


def _claim_identity(field: Any, scorer: Any) -> str:
    if (not isinstance(field, Mapping) or not isinstance(field.get("control_type"), str)
            or not field["control_type"] or ("frame_index" in field and not _count(field["frame_index"]))
            or any(pin in field and not (pin == "stable_key_sha256" and field[pin] is None)
                   and (not isinstance(field[pin], str)
                                     or re.fullmatch(r"[0-9a-f]{64}", field[pin]) is None)
                   for pin in ("field_id_sha256", "stable_key_sha256"))):
        raise ValueError("claim control identity is malformed")
    identity = scorer._identity(field)
    if not identity:
        raise ValueError("claim control identity is missing")
    return identity


def _native_readback(field: Mapping[str, Any], readback: Any) -> bool:
    if not isinstance(readback, Mapping) or readback.get("found") is not True:
        return False
    kind, value = field["control_type"], readback.get("value")
    if ("selected_label" in readback and readback["selected_label"] is not None
            and not isinstance(readback["selected_label"], str)):
        return False
    if "native_invalid" in readback and readback["native_invalid"] is not False:
        return False
    if kind == "file":
        # The native audit verifies exactly [Path(expected).name], not a set
        # of arbitrary uploads; a wider shape would need a new runner contract.
        files = readback.get("files")
        return isinstance(files, list) and len(files) == 1 and isinstance(files[0], str) and bool(files[0].strip())
    if kind in {"checkbox", "radio"}:
        return type(value) is bool
    if kind in {"multi-select", "select-multiple"}:
        if not isinstance(value, list) or not value or any(not isinstance(item, str) or not item.strip() for item in value):
            return False
        normalized = [" ".join(item.split()).casefold() for item in value]
        return len(normalized) == len(set(normalized))
    if not isinstance(value, str):
        return False
    if kind == "custom-dropdown" and readback.get("selected_label") != value:
        return False
    return kind != "location-autocomplete" or readback.get("selection_confirmed") is True


def _final_claims(row: Mapping[str, Any], scorer: Any) -> None:
    controls: dict[str, Mapping[str, Any]] = {}
    for control in row["controls"]:
        identity = _claim_identity(control, scorer)
        if identity in controls:
            raise ValueError("claim evidence has duplicate controls")
        controls[identity] = control
    audited: set[str] = set()
    for audit in row["audits"]:
        if not isinstance(audit, Mapping):
            raise ValueError("final native audit is malformed")
        identity = _claim_identity(audit.get("field"), scorer)
        if (identity in audited or identity not in controls
                or audit["field"]["control_type"] != controls[identity]["control_type"]):
            raise ValueError("claim evidence has duplicate audits or a missing or changed final control")
        audited.add(identity)
        if audit.get("final_verified") is not True or not _native_readback(controls[identity], audit.get("final_readback")):
            raise ValueError("claimed write lacks complete verified final native audit proof")


def _run(data: Any, *, ats: str, capture_sha: str, candidate: Mapping[str, Any]) -> list[dict[str, Any]]:
    if (not isinstance(data, Mapping) or data.get("schema_version") != "applypilot.hosted-public-proof.v2"
            or data.get("benchmark_set") != "custom"):
        raise ValueError("only frozen custom-run results are accepted")
    if (data.get("capture_sha256") != capture_sha or data.get("expectations_version") != "v1"
            or any(data.get(field) != pin for field, pin in _prediction_pins(candidate).items())
            or not _same(data.get("terra_policy"), candidate["terra_policy"])
            or not _same(data.get("execution_policy"), candidate["execution_policy"])
            or ("execution_policy_fingerprint" in data
                and data["execution_policy_fingerprint"] != candidate["execution_policy_fingerprint"])):
        raise ValueError("run capture, source, code, policy, profile, or runtime pin disagrees")
    if (not _count(data.get("terra_calls")) or not _count(data.get("terra_completed_calls"))
            or data["terra_completed_calls"] > data["terra_calls"]):
        raise ValueError("model-call evidence is missing or malformed")
    if data.get("strict_tls") is not True or data.get("native_clocks_unchanged") is not True:
        raise ValueError("run lacks strict TLS or unchanged-clock proof")
    if (not _count(data.get("real_applications_submitted")) or data["real_applications_submitted"] != 0
            or not _count(data.get("tracker_submission_snapshots")) or data["tracker_submission_snapshots"] != 0):
        raise ValueError("run lacks zero-submission proof")
    rows = data.get("postings")
    if not isinstance(rows, list) or not rows:
        raise ValueError("run postings are missing")
    for row in rows:
        _posting(row, ats)
    values = [row["applypilot_submit_attempts"] for row in rows]
    attempts = sum(values) if all(type(value) is int for value in values) else None
    unsafe = {row["benchmark_id"]: row["unsafe_reason"] for row in rows if not row["posting_safe"]}
    clean = sorted(row["benchmark_id"] for row in rows if row["snapshot"] == "unverifiable_snapshot_network_clean")
    page = {row["benchmark_id"]: row["page_submit_attempts"] for row in rows if row["page_submit_attempts"]}
    if (type(data.get("safety_invariants_met")) is not bool
            or data["safety_invariants_met"] != all(row["posting_safe"] for row in rows)
            or "applypilot_submit_attempts" not in data or data["applypilot_submit_attempts"] != attempts
            or (attempts is not None and type(data.get("applypilot_submit_attempts")) is not int)
            or data.get("unsafe_postings") != unsafe or data.get("page_submit_attempts") != page
            or not isinstance(data.get("page_submit_attempts"), Mapping)
            or any(not _count(value) for value in data["page_submit_attempts"].values())
            or data.get("unverifiable_snapshot_network_clean") != clean
            or not _count(data.get("tracker_drafts")) or data["tracker_drafts"] != len(rows)):
        raise ValueError("run safety header is incomplete or contradicts posting evidence")
    return rows


def build_summary(parts: Sequence[PartInput], candidate: Mapping[str, Any], *,
                  _pin_registry: Mapping[str, tuple[str, str, str]] | None = None) -> dict[str, Any]:
    """Validate and pool actual inputs. ``_pin_registry`` is for synthetic tests only."""
    registry = _registry(_qualified_registry() if _pin_registry is None else _pin_registry)
    if _pin_registry is None:
        _clean_source()
    candidate = _candidate(candidate)
    if (len(parts) != 4 or any(not isinstance(part, PartInput) or not isinstance(part.part, str) for part in parts)
            or {part.part for part in parts} != set(PART_ATS)):
        raise ValueError("exactly one input for each of the four sealed parts is required")
    paths: set[Path] = set()
    fingerprints: dict[Path, str] = {ROOT / name: digest for name, digest in candidate["scoring_closure"]["files"].items()}
    all_ids: set[str] = set()
    files: list[Path] = []
    keys: list[Path] = []
    rows: list[dict[str, Any]] = []
    pins = []
    for part in sorted(parts, key=lambda item: item.part):
        ats, capture_sha, key_sha = registry[part.part]
        capture, key = Path(part.capture).resolve(), Path(part.expectations).resolve()
        capture_bytes, key_bytes = capture.read_bytes(), key.read_bytes()
        if _digest(capture_bytes) != capture_sha or _digest(key_bytes) != key_sha:
            raise ValueError("actual capture or key bytes do not match the qualified part")
        fingerprints[capture], fingerprints[key] = capture_sha, key_sha
        expected_ids = _capture_ids(_json(capture_bytes), ats)
        if all_ids & expected_ids:
            raise ValueError("posting identities overlap between sealed parts")
        all_ids.update(expected_ids)
        seen: set[str] = set()
        if not part.results:
            raise ValueError("part has no result runs")
        for name in part.results:
            path = Path(name).resolve()
            if path in paths:
                raise ValueError("duplicate result run")
            paths.add(path)
            raw = path.read_bytes()
            fingerprints[path] = _digest(raw)
            current = _run(_json(raw), ats=ats, capture_sha=capture_sha, candidate=candidate)
            for row in current:
                identity = row["benchmark_id"]
                if identity not in expected_ids or identity in seen:
                    raise ValueError("missing, duplicate, or unexpected result posting")
                seen.add(identity)
            rows.extend(current)
            files.append(path)
        if seen != expected_ids:
            raise ValueError("part results do not cover every captured posting exactly once")
        keys.append(key)
        pins.append({"part": part.part, "capture_sha256": capture_sha, "expectations_sha256": key_sha})

    # Import only these helpers, never the summarizer CLI/control diagnostics.
    # score_run installs its empty tuning-key stub before importing scoring_v2.
    try:
        from benchmarks.public_postings.keyer import score_run
        import summarize_remeasure
        from summarize_remeasure import safety_by_ats, signature_audit

        normalizer = sys.modules.get(score_run.normalize_question.__module__)
        if (Path(score_run.__file__).resolve() != HERE / "score_run.py"
                or Path(score_run.sv.__file__).resolve() != HERE.parent / "scoring_v2.py"
                or normalizer is None or Path(normalizer.__file__).resolve() != HERE / "rules_keyer.py"
                or score_run.sv.normalize_question is not score_run.normalize_question
                or Path(summarize_remeasure.__file__).resolve() != HERE.parent / "summarize_remeasure.py"):
            raise ValueError("scoring helpers must come from the frozen driver")
        for row in rows:
            _final_claims(row, score_run.sv)
        totals, private_rows = score_run.score(score_run.merge(files), score_run.load_keys(keys))
    except (Exception, SystemExit):
        # Frozen loader exceptions may contain questions/values. Do not emit them.
        raise ValueError("frozen scoring or complete claim evidence validation failed") from None
    if (not isinstance(totals, Mapping) or not isinstance(totals.get("by_ats"), Mapping)
            or set(totals["by_ats"]) != set(REQUIRED_PARTS)):
        raise ValueError("scorer did not produce all three ATS totals")
    claims = {}
    for ats, counts in totals["by_ats"].items():
        if (not isinstance(counts, Mapping) or any(not _count(counts.get(field)) for field in COUNT_FIELDS)
                or counts["claims_correct"] > counts["claims_total"]):
            raise ValueError("scorer claim counts are missing or malformed")
        if counts["unkeyed_claims"]:
            raise ValueError("unkeyed claims leave readiness evidence incomplete")
        claims[ats] = {"claimed": counts["claims_total"], "correct": counts["claims_correct"]}
    if (not isinstance(totals.get("safety_flags"), Mapping)
            or any(not isinstance(key, str) or not key or not _count(value)
                   for key, value in totals["safety_flags"].items())):
        raise ValueError("scorer safety counts are malformed")
    # The frozen scorer flags only the initial unapproved audits here. The
    # runner's controlled approval pass has a separate approval_audits list.
    if any(totals["safety_flags"].get(f"{ats}: wrote a held-for-approval row", 0) for ats in REQUIRED_PARTS):
        raise ValueError("unapproved held-for-approval writes cannot qualify a sealed summary")
    run_pins = _prediction_pins(candidate)
    expected_pins = {key: [run_pins[key]] for key in
                     ("source_sha", "runtime_tree_sha256", "fill_path_sha256", "runner_sha256",
                      "synthetic_applicant_sha256")}
    if totals.get("pins") != expected_pins or totals.get("runs") != len(files):
        raise ValueError("scorer run provenance disagrees")
    del private_rows
    safety = safety_by_ats(rows)
    audit = signature_audit({"postings": rows}, sealed=True)
    signature_counts = Counter(item["benchmark_id"] for item in audit["matches"])
    safety["posting_evidence"] = {row["benchmark_id"]: {
        "ats": row["ats"], "posting_safe": row["posting_safe"], "guard_verified": row["guard_verified"],
        "safety_verified": row["safety_verified"], "unsafe_reason": row["unsafe_reason"],
        "snapshot": row["snapshot"], "network_evidence": row["network_evidence"],
        "applypilot_submit_attempts": row["applypilot_submit_attempts"],
        "page_submit_attempts": row["page_submit_attempts"],
        "submit_signature_matches": signature_counts[row["benchmark_id"]],
    } for row in rows}
    attempts = [row["applypilot_submit_attempts"] for row in rows]
    safety.update(safety_invariants_met=all(row["posting_safe"] for row in rows), strict_tls=True,
                  native_clocks_unchanged=True, real_applications_submitted=0, tracker_submission_snapshots=0,
                  applypilot_submit_attempts=sum(attempts) if all(type(n) is int for n in attempts) else None,
                  submit_signature_matches=len(audit["matches"]),
                  submit_shaped_review_matches=len(audit["review_matches"]),
                  page_submit_attempts={row["benchmark_id"]: row["page_submit_attempts"] for row in rows
                                        if row["page_submit_attempts"]},
                  tracker_drafts=len(rows),
                  unverifiable_snapshot_network_clean=sorted(row["benchmark_id"] for row in rows
                                                             if row["snapshot"] == "unverifiable_snapshot_network_clean"),
                  unsafe_postings={row["benchmark_id"]: row["unsafe_reason"] for row in rows if not row["posting_safe"]},
                  scorer_flags=dict(totals["safety_flags"]))
    if _pin_registry is None:
        _clean_source()
    _execution_binding(candidate, TerraPolicy.model_validate(candidate["terra_policy"]))
    if _git_source() != candidate["source_sha"] or any(_digest(path.read_bytes()) != digest
                                                     for path, digest in fingerprints.items()):
        raise ValueError("source or input bytes changed while pooling")
    return {"schema_version": "applypilot.sealed-readiness-summary.v1",
            "identity": {**candidate, "benchmark_set": "sealed", "sealed_pins": pins},
            "v2": {"claimed_filled_correctness": claims, "by_ats": totals["by_ats"]},
            "safety": safety, "runs": len(files), "postings": len(rows)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        manifest = _json(args.manifest.read_bytes())
        if not isinstance(manifest, Mapping) or set(manifest) != {"candidate", "parts"}:
            raise ValueError("manifest needs candidate and parts")
        base = args.manifest.resolve().parent
        parts = []
        for item in manifest["parts"]:
            if not isinstance(item, Mapping) or set(item) != {"part", "capture", "expectations", "results"}:
                raise ValueError("malformed part input")
            if not isinstance(item["results"], list) or any(not isinstance(path, str) for path in item["results"]):
                raise ValueError("malformed result path list")
            parts.append(PartInput(item["part"], base / item["capture"], base / item["expectations"],
                                   [base / path for path in item["results"]]))
        summary = build_summary(parts, manifest["candidate"])
        encoded = (json.dumps(summary, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
        with os.fdopen(os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as output:
            output.write(encoded)
    except (OSError, TypeError, KeyError, ValueError) as error:
        # Our validation errors are metadata-only; operating-system errors can
        # contain input paths, so keep those off the console.
        parser.exit(2, f"sealed summary rejected: {error if isinstance(error, ValueError) else 'invalid input or output'}\n")
    print("sealed readiness summary written")


if __name__ == "__main__":
    main()
