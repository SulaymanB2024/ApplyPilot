# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Per-ATS submission readiness.

Auto-submit is enabled for an ATS only once a held-out measurement shows its
claimed fills are at least 99% correct against expected answers. Until then
that ATS's jobs fill and wait in the applicant's queue. The readiness record
lives beside the applicant's profile and is written only from a re-measure
summary of postings other than the 30 the planner was tuned on.
"""
from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable, Mapping
from urllib.parse import urlsplit

MIN_RATE = 0.99
# At 100 claims a single wrong fill already fails the 99% bar.
MIN_CLAIMED = 100
# The public-posting captures the planner was tuned on; a summary measured on
# them is not held out.
TUNING_CAPTURE_SHA256 = frozenset({"27360810db0767264280dcc76fd26d1e1f91d6a11a749a77f389b3e6f5be4041"})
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


def state(app_dir: Path, ats: str) -> dict[str, Any]:
    """Whether auto-submit is enabled for ``ats``, with its evidence."""
    entry = load(app_dir).get(ats) or {}
    claimed, correct = int(entry.get("claimed") or 0), int(entry.get("correct") or 0)
    rate = correct / claimed if claimed else None
    if not entry:
        reason = "no held-out measurement"
    elif claimed < MIN_CLAIMED:
        reason = f"only {claimed} held-out claimed fills (needs {MIN_CLAIMED})"
    elif rate is None or rate < MIN_RATE:
        reason = f"claimed fills {correct}/{claimed} correct (needs {MIN_RATE:.0%})"
    else:
        reason = ""
    return {"ats": ats, "enabled": not reason, "reason": reason or "held-out claimed fills meet the bar",
            "claimed": claimed, "correct": correct, "rate": rate, "source": entry.get("source", "")}


def record(app_dir: Path, summary: Mapping[str, Any], *, source: str) -> dict[str, Any]:
    """Store per-ATS claimed-fill correctness from a held-out re-measure summary."""
    identity = summary.get("identity") or {}
    capture = str(identity.get("capture_sha256") or "")
    if not capture:
        raise ValueError("summary does not identify its postings")
    if capture in TUNING_CAPTURE_SHA256 or identity.get("benchmark_set") != "heldout":
        raise ValueError("summary measures the tuning postings, not a held-out set")
    claims = (summary.get("v2") or {}).get("claimed_filled_correctness") or {}
    if not isinstance(claims, Mapping) or not claims:
        raise ValueError("summary has no per-ATS claimed-fill correctness")
    entries = {str(ats): {"claimed": int(row["claimed"]), "correct": int(row["correct"]),
                          "capture_sha256": capture, "source": source,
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
