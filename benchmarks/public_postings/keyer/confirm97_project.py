# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""CONFIRM-97 claims projection, from form structure and the key only (PIN_LOG "Check after keying").

Projected pooled claims per ATS = DEV-2 check run 1 claims + each top-up posting's scorable controls (controls
with a key row not marked unscorable; 0 on a page that submits on load) x run 1's claims per scorable control
on open pages. No ApplyPilot output is read.

    confirm97_project.py <ats> <captures.json> <expectations.py>
"""
from __future__ import annotations

import json
import sys
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from rules_keyer import normalize_question  # noqa: E402

sys.modules.setdefault("expectations_v2", types.SimpleNamespace(EXPECTATIONS={}, normalize_question=normalize_question))
import scoring_v2 as sv  # noqa: E402
from score_run import load_keys  # noqa: E402

RUN1 = {"greenhouse": (221, 221 / 476), "ashby": (283, 283 / 468), "lever": (316, 316 / 637)}
FLOOR = 315


def project(ats: str, captures: Path, key: Path) -> dict:
    keys = load_keys([key])
    base, rate = RUN1[ats]
    per = {}
    for posting in json.loads(captures.read_text())["postings"]:
        scorable = 0
        for control in posting["fields"]:
            row = sv.expectation_row(keys, posting["benchmark_id"], sv._question(control))
            if row is None:
                continue
            override = row.get("by_label", {}).get(sv._key(control.get("label")))
            if not ((override or row).get("unscorable") or row.get("unscorable")):
                scorable += 1
        open_page = not posting.get("submit_counter") and not posting.get("gate")
        per[posting["benchmark_id"]] = {"scorable": scorable, "open": open_page,
                                        "projected": round(scorable * rate, 1) if open_page else 0.0}
    projected = base + sum(p["projected"] for p in per.values())
    return {"ats": ats, "run1_claims": base, "rate": round(rate, 3), "postings": per,
            "projected_pooled_claims": round(projected, 1), "meets_floor": projected >= FLOOR}


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    print(json.dumps(project(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])), indent=1))
