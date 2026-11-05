# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Per-ATS submission readiness.

By default, auto-submit is enabled for an ATS only once a sealed measurement
shows its claimed fills are at least 99% correct against expected answers.
An explicitly authorized autonomous response policy treats that quality bar
as diagnostic. It never overrides unknown ATSs, invalid evidence or safety holds.

Measurement rule (Oct 28): three sets. Tuning (30 postings) and DEV (employers
outside tuning, but its failures have been studied and fixed against) show
progress and the gap between them shows overfitting; neither can lift a hold.
The sealed set uses new employers again, its answer key is validated and pinned
before any run, nobody looks at its per-control results, and it is measured
once per frozen release candidate. Only a sealed summary is accepted here.

A sealed record names the fill-path code it measured (applypilot.fill_path).
It counts only while the running build's fill path is the same code: a change
to the Submit step or the rest of autopilot keeps it, and any change to
planning, filling, the adapters or the fill guard holds that ATS again until
a new sealed run.

Safety (Oct 29): an ApplyPilot submit attempt or an exact submit-signature
match on any sealed posting holds every ATS, since either means a code-level
problem. A posting proved clean by the ledger (unverifiable_snapshot_network_clean)
is tolerated and named in the record's evidence. Any other unsafe posting holds
that posting's ATS only.

Sealed-2r provenance: ``identity.sealed_pins`` is an explicit list of objects
with exactly ``part``, ``capture_sha256`` and ``expectations_sha256``. Parts
are ``greenhouse``, ``lever``, ``ashby`` and ``ashby-topup``; Ashby requires
both of its parts. Each hash must come from the capture and key actually used
by the scorer. The existing single-part producer's ``identity.capture_sha256``
and ``identity.expectations_sha256`` are also accepted, without inventing a
key from the dataset name. Missing, duplicate or conflicting pins fail closed.
"""
from __future__ import annotations

import json
import os
import re
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any, Iterable, Mapping
from urllib.parse import urlsplit

from applypilot.answers.response_policy import load_response_policy
from applypilot.fill_path import running_fill_path_sha256

if TYPE_CHECKING:
    from applypilot.copilot.settings import CopilotSettings

MIN_RATE = 0.99
# Sealed-2r's published commitment requires at least 300 claims per ATS.
# See benchmarks/public_postings/sealed2r/PIN_LOG.md, Commitment / Ashby top-up.
MIN_CLAIMED = 300
# The tuning captures, and DEV (studied, so no longer unseen).
TUNING_CAPTURE_SHA256 = frozenset({"27360810db0767264280dcc76fd26d1e1f91d6a11a749a77f389b3e6f5be4041",
                                   "9bd7d464293b4cf85859eddfe9fc06b023f913892f0aca77abc548708f5e8069"})
# Only complete, published capture/key pairs belong here. Base capture hashes
# are opaque checksums of the immutable 7c41b69 blobs, verified against their
# original published prefixes and now recorded in sealed2r/PIN_LOG.md. No
# capture semantics or key bytes were read to obtain this metadata.
# The top-up alone cannot qualify Ashby (both parts are required below).
# Sources: keyer/PIN_LOG.md, "All gate keys final" and "Sealed-2 Ashby top-up";
# sealed2r/PIN_LOG.md, final widening-2 result.
SEALED_PIN_PAIRS: Mapping[str, tuple[str, str, str]] = {
    "greenhouse": (
        "greenhouse",
        "054a9c28cf61aa92354d66b7521d80008df04195ea73db2f69ea82a5c238ef79",
        "41f9f23f646e7dbebc008d744821b1d788dcc08006868590a085d5d2de37d469",
    ),
    "lever": (
        "lever",
        "381b11036ef462a0e1c86efd0eb0aef9f53d2bff1206659d28a115fd7e636a1b",
        "72266276fbdda78e157fec597547d76eea4c3f6544ad2feb81a532bdf4eb70ac",
    ),
    "ashby": (
        "ashby",
        "3f716fa60be8b149dddd5cb168fcd940c36160316b9256af55a29bf1165418a6",
        "e38401f79f37b1b6f64565b515e4dcc35e395b24dab008253c02c97e31e07542",
    ),
    "ashby-topup": (
        "ashby",
        "80f9c9c02ac099030182ec8911a8e6ecf171613e55edb877371130ffc056eee2",
        "893fe7138c475d01dd7b9f91d411ba09fb60a575aa029e570b4737b2c95cd684",
    ),
}
SEALED_REQUIRED_PARTS = {"greenhouse": frozenset({"greenhouse"}), "lever": frozenset({"lever"}),
                         "ashby": frozenset({"ashby", "ashby-topup"})}
SEALED_CAPTURE_SHA256 = frozenset(pair[1] for pair in SEALED_PIN_PAIRS.values())
RETIRED_CAPTURE_SHA256 = frozenset({"8521f73fd30dbf0f786371635deeb0f32a669bdd94275380e2ff8e697cf85598"})
KNOWN_ATS = ("greenhouse", "lever", "ashby", "workday", "smartrecruiters")
_DIAGNOSTIC_ONLY_QUALITY = frozenset({"no_sealed_measurement", "fill_code_changed", "insufficient_claims",
                                     "below_accuracy_threshold", "unqualified_quality_evidence",
                                     "no_historical_safety_measurement"})
FILENAME = "ats-readiness.json"
_SCHEMA = "applypilot.ats-readiness.v1"


def _sha256(value: Any) -> bool:
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def _sealed_pins(identity: Any) -> list[dict[str, str]]:
    error = "only a pinned sealed-set measurement with exact capture/key provenance can lift an ATS hold"
    if not isinstance(identity, Mapping) or identity.get("benchmark_set") != "sealed":
        raise ValueError(error)
    pins = identity.get("sealed_pins")
    if "sealed_pins" not in identity:
        capture, key = identity.get("capture_sha256"), identity.get("expectations_sha256")
        matches = [part for part, (_, registered_capture, registered_key) in SEALED_PIN_PAIRS.items()
                   if (capture, key) == (registered_capture, registered_key)]
        if len(matches) != 1:
            raise ValueError(error)
        pins = [{"part": matches[0], "capture_sha256": capture, "expectations_sha256": key}]
    if not isinstance(pins, list) or not pins:
        raise ValueError(error)
    result, seen_parts, seen_captures = [], set(), set()
    for pin in pins:
        if (not isinstance(pin, Mapping) or set(pin) != {"part", "capture_sha256", "expectations_sha256"}
                or not isinstance(pin["part"], str) or pin["part"] not in SEALED_PIN_PAIRS
                or not _sha256(pin["capture_sha256"]) or not _sha256(pin["expectations_sha256"])):
            raise ValueError(error)
        part, capture, key = pin["part"], pin["capture_sha256"], pin["expectations_sha256"]
        if (capture in TUNING_CAPTURE_SHA256 | RETIRED_CAPTURE_SHA256
                or (capture, key) != SEALED_PIN_PAIRS[part][1:]
                or part in seen_parts or capture in seen_captures):
            raise ValueError(error)
        seen_parts.add(part)
        seen_captures.add(capture)
        result.append(dict(pin))
    # A pooled capture/key digest has no defined provenance. Do not silently
    # prefer a list over contradictory legacy single-part identity fields.
    for field in ("capture_sha256", "expectations_sha256"):
        if field in identity and (len(result) != 1 or identity[field] != result[0][field]):
            raise ValueError(error)
    return sorted(result, key=lambda pin: pin["part"])


def _pins_for_ats(pins: list[dict[str, str]], ats: str) -> list[dict[str, str]]:
    selected = [pin for pin in pins if SEALED_PIN_PAIRS[pin["part"]][0] == ats]
    if not selected or {pin["part"] for pin in selected} != SEALED_REQUIRED_PARTS.get(ats):
        raise ValueError("only a complete pinned sealed-set measurement can lift an ATS hold")
    return selected


def _counts(entry: Any) -> tuple[int, int]:
    if not isinstance(entry, Mapping):
        raise ValueError("sealed claimed-fill counts are malformed")  # noqa: TRY004 - Receipt ValueError contract.
    claimed, correct = entry.get("claimed"), entry.get("correct")
    if type(claimed) is not int or type(correct) is not int or not 0 <= correct <= claimed:
        raise ValueError("sealed claimed-fill counts are malformed")
    return claimed, correct


def _safety_holds(safety: Any) -> tuple[dict[str, dict[str, str]], str]:
    required = ("unsafe_by_ats", "network_clean_by_ats", "submit_signature_matches",
                "applypilot_submit_attempt_postings")
    if not isinstance(safety, Mapping) or not all(key in safety for key in required):
        raise ValueError("summary does not report per-posting safety")
    unsafe, clean = safety["unsafe_by_ats"], safety["network_clean_by_ats"]
    attempts, signatures = safety["applypilot_submit_attempt_postings"], safety["submit_signature_matches"]
    if (not isinstance(unsafe, Mapping) or not isinstance(clean, Mapping)
            or not isinstance(attempts, list) or any(not isinstance(item, str) or not item for item in attempts)
            or type(signatures) is not int or signatures < 0
            or any(not isinstance(rows, Mapping)
                   or any(not isinstance(posting, str) or not posting or not isinstance(why, str) or not why
                          for posting, why in rows.items()) for rows in unsafe.values())
            or any(not isinstance(rows, list) or any(not isinstance(posting, str) or not posting for posting in rows)
                   for rows in clean.values())):
        raise ValueError("summary has malformed per-posting safety")
    attempts = sorted(set(attempts) | {posting for rows in unsafe.values() for posting, why in rows.items()
                                     if why == "applypilot_submit_attempt"})
    everywhere = ""
    if attempts:
        everywhere = "ApplyPilot submit attempt on a sealed posting (" + ", ".join(attempts) + ")"
    elif signatures:
        everywhere = f"{signatures} exact submit-signature match(es) in the sealed run"
    return {str(ats): dict(rows) for ats, rows in unsafe.items()}, everywhere


def _held(ats: str, unsafe: Mapping[str, Mapping[str, str]], everywhere: str) -> str:
    rows = unsafe.get(ats) or {}
    return everywhere or ("unsafe sealed posting " + ", ".join(f"{posting}: {why}" for posting, why in sorted(rows.items()))
                          if rows else "")


def _stored_integrity_error(ats: str, entry: Mapping[str, Any]) -> str:
    try:
        pins = _sealed_pins(entry)
        if len(_pins_for_ats(pins, ats)) != len(pins):
            raise ValueError("the sealed record contains another ATS's provenance")
        _counts(entry)
        if not _sha256(entry.get("fill_path_sha256")):
            raise ValueError("the sealed record does not name the fill code it measured")
        if not isinstance(entry.get("source"), str) or not entry["source"].strip():
            raise ValueError("the sealed record does not identify its source")
        unsafe, everywhere = _safety_holds(entry.get("safety"))
        if entry.get("held") != _held(ats, unsafe, everywhere):
            raise ValueError("the sealed record's safety binding changed")
    except (ValueError, TypeError, KeyError) as exc:
        return str(exc)
    return ""


def _stored_reason(ats: str, entry: Mapping[str, Any]) -> str:
    reason = _stored_integrity_error(ats, entry)
    if reason:
        return reason
    claimed, correct = _counts(entry)
    if claimed < MIN_CLAIMED:
        return f"only {claimed} sealed claimed fills (needs {MIN_CLAIMED})"
    if correct / claimed < MIN_RATE:
        return f"claimed fills {correct}/{claimed} correct (needs {MIN_RATE:.0%})"
    return ""


def ats_for(urls: Iterable[str]) -> str:
    """The ATS behind these page or frame URLs, or "unknown"."""
    for url in urls:
        parts = urlsplit(str(url or ""))
        host = (parts.hostname or "").casefold()
        if host.endswith("greenhouse.io") or "gh_jid=" in parts.query:
            return "greenhouse"
        if host.endswith("lever.co"):
            return "lever"
        if host.endswith("ashbyhq.com"):
            return "ashby"
        if host.endswith("myworkdayjobs.com") or host.endswith("workday.com"):
            return "workday"
        if host.endswith("smartrecruiters.com"):
            return "smartrecruiters"
    return "unknown"


def _load_store(app_dir: Path) -> tuple[dict[str, Any], str]:
    path = Path(app_dir) / FILENAME
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}, "readiness store is unreadable" if path.is_symlink() else ""
    except (OSError, ValueError):
        return {}, "readiness store is unreadable or malformed"
    if not isinstance(data, Mapping) or data.get("schema_version") != _SCHEMA or not isinstance(data.get("ats"), Mapping):
        return {}, "readiness store has an invalid schema"
    entries = {}
    for ats, raw in data["ats"].items():
        entry = dict(raw) if isinstance(raw, Mapping) else {}
        reason = _stored_reason(ats, entry)
        if reason:
            entry["readiness_error"] = reason
        else:
            entry.pop("readiness_error", None)
        entries[ats] = entry
    return entries, ""


def load(app_dir: Path) -> dict[str, Any]:
    return _load_store(app_dir)[0]


def _autonomous_hold(entries: Mapping[str, Any], ats: str, store_error: str) -> str:
    if ats not in KNOWN_ATS:
        return "unknown ATS"
    if store_error:
        return store_error
    # A missing row cannot hide an unsafe run recorded under another ATS.
    # Old quality provenance does not qualify a run, but cannot replace actual
    # structured safety evidence as the execution gate in this authorized mode.
    for entry in entries.values():
        try:
            _counts(entry)
            safety = entry.get("safety")
            if safety is None:
                if entry.get("held"):
                    return str(entry["held"])
                continue
            unsafe, everywhere = _safety_holds(safety)
        except (ValueError, TypeError, KeyError) as exc:
            return str(exc)
        held = _held(ats, unsafe, everywhere)
        if held:
            return held
    return ""


def _quality_diagnostics(ats: str, entry: Mapping[str, Any], running: str) -> list[str]:
    if not entry:
        return ["no_sealed_measurement"]
    try:
        claimed, correct = _counts(entry)
        if entry.get("safety") is not None:
            _safety_holds(entry["safety"])
    except (ValueError, TypeError, KeyError):
        return []
    diagnostics = ["unqualified_quality_evidence"] if _stored_integrity_error(ats, entry) else []
    if entry.get("safety") is None:
        diagnostics.append("no_historical_safety_measurement")
    if entry.get("fill_path_sha256") != running:
        diagnostics.append("fill_code_changed")
    if claimed < MIN_CLAIMED:
        diagnostics.append("insufficient_claims")
    if claimed and correct / claimed < MIN_RATE:
        diagnostics.append("below_accuracy_threshold")
    return diagnostics


def state(app_dir: Path, ats: str, *, fill_path: str | None = None,
          settings: CopilotSettings | None = None) -> dict[str, Any]:
    """Whether auto-submit is enabled for ``ats``, with its evidence.

    ``fill_path`` is the running build's fill-path hash (default: computed).
    """
    entries, store_error = _load_store(app_dir)
    entry = entries.get(ats) or {}
    try:
        claimed, correct = _counts(entry)
    except ValueError:
        claimed, correct = 0, 0
    rate = correct / claimed if claimed else None
    running = fill_path or running_fill_path_sha256()
    measured = str(entry.get("fill_path_sha256") or "")
    if not entry:
        reason = "no sealed measurement"
    elif entry.get("readiness_error"):
        reason = str(entry["readiness_error"])
    elif entry.get("held"):
        reason = str(entry["held"])
    elif not measured:
        reason = "the sealed record does not name the fill code it measured"
    elif measured != running:
        reason = f"fill code changed since the sealed run (measured {measured[:12]}, running {running[:12]})"
    elif claimed < MIN_CLAIMED:
        reason = f"only {claimed} sealed claimed fills (needs {MIN_CLAIMED})"
    elif rate is None or rate < MIN_RATE:
        reason = f"claimed fills {correct}/{claimed} correct (needs {MIN_RATE:.0%})"
    else:
        reason = ""
    quality_reason = store_error or reason or "sealed claimed fills meet the bar"
    quality_qualified = not (store_error or reason)
    policy = load_response_policy(app_dir, settings=settings)
    diagnostics = []
    if not store_error:
        diagnostics = _quality_diagnostics(ats, entry, running)
    if policy.enabled:
        held = _autonomous_hold(entries, ats, store_error)
        if held:
            reason = held
        elif diagnostics and set(diagnostics) <= _DIAGNOSTIC_ONLY_QUALITY:
            reason = ""
    enabled = not reason
    execution_reason = ("authorized autonomous responses; quality result is diagnostic"
                        if enabled and not quality_qualified else reason or quality_reason)
    return {"ats": ats, "enabled": enabled, "reason": execution_reason,
            "claimed": claimed, "correct": correct, "rate": rate, "source": entry.get("source", ""),
            "fill_path_sha256": measured, "quality_qualified": quality_qualified,
            "quality_reason": quality_reason, "quality_diagnostics": diagnostics,
            "quality_required": not policy.enabled, "autonomous_answers_enabled": policy.enabled,
            "response_policy_fingerprint": policy.fingerprint, "response_policy_reason": policy.reason,
            "response_instruction_sha256": policy.instruction_sha256,
            "response_answer_bank_sha256": policy.answer_bank_sha256}


def record(app_dir: Path, summary: Mapping[str, Any], *, source: str) -> dict[str, Any]:
    """Store per-ATS claimed-fill correctness from a sealed measurement summary."""
    if not isinstance(summary, Mapping):
        raise ValueError("sealed summary is malformed")  # noqa: TRY004 - Receipt ValueError contract.
    identity = summary.get("identity") or {}
    pins = _sealed_pins(identity)
    fill_path = str(identity.get("fill_path_sha256") or "")
    if not _sha256(fill_path):
        raise ValueError("summary does not say which fill code it measured")
    if not isinstance(source, str) or not source.strip():
        raise ValueError("summary does not identify its source")
    v2 = summary.get("v2")
    claims = v2.get("claimed_filled_correctness") if isinstance(v2, Mapping) else None
    if not isinstance(claims, Mapping) or not claims:
        raise ValueError("summary has no per-ATS claimed-fill correctness")
    if {SEALED_PIN_PAIRS[pin["part"]][0] for pin in pins} != set(claims):
        raise ValueError("sealed pin provenance does not match the claimed ATSs")
    safety = summary.get("safety") or {}
    unsafe, everywhere = _safety_holds(safety)
    evidence = safety.get("safety_evidence") or {}
    if not isinstance(evidence, Mapping):
        raise ValueError("summary has malformed per-posting safety evidence")  # noqa: TRY004 - Receipt ValueError contract.
    entries = {}
    for ats, row in claims.items():
        claimed, correct = _counts(row)
        selected = _pins_for_ats(pins, ats)
        entry = {"claimed": claimed, "correct": correct, "benchmark_set": "sealed", "sealed_pins": selected,
                 "fill_path_sha256": fill_path, "source": source, "safety": dict(safety),
                 "held": _held(ats, unsafe, everywhere),
                 "tolerated_network_clean": {posting: evidence.get(posting)
                                             for posting in safety["network_clean_by_ats"].get(ats, [])},
                 "recorded_at": datetime.now().astimezone().isoformat()}
        if len(selected) == 1:
            entry.update(capture_sha256=selected[0]["capture_sha256"],
                         expectations_sha256=selected[0]["expectations_sha256"])
        entries[ats] = entry
    path = Path(app_dir) / FILENAME
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    temporary = path.with_suffix(".tmp")
    merged = {**load(app_dir), **entries}
    temporary.write_text(json.dumps({"schema_version": _SCHEMA, "ats": merged},
                                    indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.chmod(temporary, 0o600)
    os.replace(temporary, path)
    return entries
