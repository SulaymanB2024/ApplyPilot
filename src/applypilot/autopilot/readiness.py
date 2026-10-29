# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Per-ATS submission readiness.

Auto-submit is enabled for an ATS only once a sealed measurement shows its
claimed fills are at least 99% correct against expected answers. Until then
that ATS's jobs fill and wait in the applicant's queue.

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
"""
from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable, Mapping
from urllib.parse import urlsplit

from applypilot.fill_path import running_fill_path_sha256

MIN_RATE = 0.99
# At 100 claims a single wrong fill already fails the 99% bar.
MIN_CLAIMED = 100
# The tuning captures, and DEV (studied, so no longer unseen).
TUNING_CAPTURE_SHA256 = frozenset({"27360810db0767264280dcc76fd26d1e1f91d6a11a749a77f389b3e6f5be4041",
                                   "9bd7d464293b4cf85859eddfe9fc06b023f913892f0aca77abc548708f5e8069"})
# The pinned sealed captures; empty until the sealed set is built.
SEALED_CAPTURE_SHA256: frozenset[str] = frozenset({"8521f73fd30dbf0f786371635deeb0f32a669bdd94275380e2ff8e697cf85598"})
KNOWN_ATS = ("greenhouse", "lever", "ashby", "workday", "smartrecruiters")
FILENAME = "ats-readiness.json"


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


def load(app_dir: Path) -> dict[str, Any]:
    try:
        data = json.loads((Path(app_dir) / FILENAME).read_text(encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        return {}
    return data.get("ats", {}) if isinstance(data, Mapping) else {}


def state(app_dir: Path, ats: str, *, fill_path: str | None = None) -> dict[str, Any]:
    """Whether auto-submit is enabled for ``ats``, with its evidence.

    ``fill_path`` is the running build's fill-path hash (default: computed).
    """
    entry = load(app_dir).get(ats) or {}
    claimed, correct = int(entry.get("claimed") or 0), int(entry.get("correct") or 0)
    rate = correct / claimed if claimed else None
    running = fill_path or running_fill_path_sha256()
    measured = str(entry.get("fill_path_sha256") or "")
    if not entry:
        reason = "no sealed measurement"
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
    return {"ats": ats, "enabled": not reason, "reason": reason or "sealed claimed fills meet the bar",
            "claimed": claimed, "correct": correct, "rate": rate, "source": entry.get("source", ""),
            "fill_path_sha256": measured}


def record(app_dir: Path, summary: Mapping[str, Any], *, source: str) -> dict[str, Any]:
    """Store per-ATS claimed-fill correctness from a sealed measurement summary."""
    identity = summary.get("identity") or {}
    capture = str(identity.get("capture_sha256") or "")
    if not capture:
        raise ValueError("summary does not identify its postings")
    if (capture in TUNING_CAPTURE_SHA256 or identity.get("benchmark_set") != "sealed"
            or capture not in SEALED_CAPTURE_SHA256):
        raise ValueError("only a pinned sealed-set measurement can lift an ATS hold")
    fill_path = str(identity.get("fill_path_sha256") or "")
    if len(fill_path) != 64:
        raise ValueError("summary does not say which fill code it measured")
    claims = (summary.get("v2") or {}).get("claimed_filled_correctness") or {}
    if not isinstance(claims, Mapping) or not claims:
        raise ValueError("summary has no per-ATS claimed-fill correctness")
    safety = summary.get("safety") or {}
    if not all(key in safety for key in ("unsafe_by_ats", "network_clean_by_ats", "submit_signature_matches",
                                         "applypilot_submit_attempt_postings")):
        raise ValueError("summary does not report per-posting safety")
    unsafe = {str(ats): dict(rows) for ats, rows in (safety["unsafe_by_ats"] or {}).items()}
    attempts = sorted(set(safety["applypilot_submit_attempt_postings"] or ()) |
                      {posting for rows in unsafe.values() for posting, why in rows.items()
                       if why == "applypilot_submit_attempt"})
    everywhere = ""
    if attempts:
        everywhere = "ApplyPilot submit attempt on a sealed posting (" + ", ".join(attempts) + ")"
    elif int(safety["submit_signature_matches"] or 0):
        everywhere = f"{int(safety['submit_signature_matches'])} exact submit-signature match(es) in the sealed run"
    evidence = safety.get("safety_evidence") or {}

    def held(ats: str) -> str:
        if everywhere:
            return everywhere
        rows = unsafe.get(ats) or {}
        return "unsafe sealed posting " + ", ".join(f"{posting}: {why}" for posting, why in sorted(rows.items())) if rows else ""

    entries = {str(ats): {"claimed": int(row["claimed"]), "correct": int(row["correct"]),
                          "capture_sha256": capture, "fill_path_sha256": fill_path, "source": source,
                          "held": held(str(ats)),
                          "tolerated_network_clean": {posting: evidence.get(posting)
                                                      for posting in (safety["network_clean_by_ats"] or {}).get(str(ats), [])},
                          "recorded_at": datetime.now().astimezone().isoformat()}
               for ats, row in claims.items()}
    path = Path(app_dir) / FILENAME
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    temporary = path.with_suffix(".tmp")
    merged = {**load(app_dir), **entries}
    temporary.write_text(json.dumps({"schema_version": "applypilot.ats-readiness.v1", "ats": merged},
                                    indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.chmod(temporary, 0o600)
    os.replace(temporary, path)
    return entries
