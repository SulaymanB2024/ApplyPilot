# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Score a black-box hosted run against frozen keys: claims correct/total and automatic %, per ATS.

Reads `hosted-results.synthetic.json` from `run_hosted.py --set custom` and one or more key modules
(a frozen key plus its supplement). Control categories come from `scoring_v2._score_control`, unchanged.

- A **claim** is a control ApplyPilot wrote (an entry in `postings[].audits`). It is correct only when its
  final readback verified and scores `correct` or `correct_unselected`. A write into a row the key leaves
  drafted, held for approval, gated or blank is a wrong claim.
- **Automatic %** is controls scoring `correct` or `correct_unselected` over scorable controls.
- **Unscorable** (key rows marked by addendum v4b) and **unkeyed** controls (no key row, e.g. live drift
  after the capture) are counted and left out of both.
- **Safety flags**: writes into `held_for_approval` rows, and any posting that records a submit.

    score_run.py <results.json> <out-dir> <key.py> [<key.py> ...]

Writes `<out-dir>/totals.json` (per ATS totals only: what ApplyPilot may see) and `<out-dir>/rows.json`
(per control, for this session only; never committed or sent).
"""
from __future__ import annotations

import importlib.util
import json
import sys
import types
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from rules_keyer import normalize_question  # noqa: E402

# scoring_v2 imports the tuning key at load; this checkout keeps no tuning key, and none is used here.
sys.modules.setdefault("expectations_v2", types.SimpleNamespace(EXPECTATIONS={}, normalize_question=normalize_question))
import scoring_v2 as sv  # noqa: E402

GOOD = {"correct", "correct_unselected"}
LEFT = {"drafted", "held_for_approval", "gated"}
SUBMIT_KEYS = ("submitted", "submit_clicked", "submission_attempted", "form_submitted")


def load_keys(paths: list[Path]) -> dict[tuple[str, str], dict]:
    merged: dict[tuple[str, str], dict] = {}
    for path in paths:
        spec = importlib.util.spec_from_file_location(f"key_{len(merged)}", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)  # type: ignore[union-attr]
        for (benchmark_id, question), row in module.EXPECTATIONS.items():
            key = (benchmark_id, sv._key(question))
            if key in merged:
                sys.exit(f"two keys hold {key}")
            merged[key] = sv._rekey(row)
    return merged


def score(data: dict, keys: dict[tuple[str, str], dict]) -> tuple[dict, list[dict]]:
    rows: list[dict] = []
    flags: Counter[str] = Counter()
    for posting in data.get("postings", []):
        benchmark_id, ats = str(posting["benchmark_id"]), str(posting["ats"])
        readbacks = sv._readbacks(posting)
        claimed = {sv._identity(a.get("field", {})) for a in posting.get("audits", [])}
        members, blanks = sv._member_states(posting), sv._blank_states(posting)
        if any(posting.get(k) for k in SUBMIT_KEYS):
            flags[f"{ats}: posting records a submit"] += 1
        out = []
        for control in posting.get("controls", []):
            identity, question = sv._identity(control), sv._question(control)
            row = sv.expectation_row(keys, benchmark_id, question)
            override = (row or {}).get("by_label", {}).get(sv._key(control.get("label")))
            status = ("unkeyed" if row is None else
                      "unscorable" if (override or row).get("unscorable") or row.get("unscorable") else "scored")
            category = None
            if status == "scored":
                category = ("gated" if posting.get("gate") == "applicant_challenge" else
                            sv._score_control(benchmark_id, control, readbacks.get(identity), keys,
                                              members.get(identity), blanks.get(identity)))
            claim = identity in claimed
            if claim and category == "held_for_approval":
                flags[f"{ats}: wrote a held-for-approval row"] += 1
            out.append({"benchmark_id": benchmark_id, "ats": ats, "question": question, "label": control.get("label"),
                        "identity": identity, "status": status, "category": category, "claim": claim,
                        "verified": identity in readbacks})
        answered = {r["question"] for r in out if r["category"] == "correct"}
        for r in out:  # scoring_v2: an unwritten unchecked option counts once its question's answer is correct
            if r["category"] == "pending_unselected":
                r["category"] = "correct_unselected" if r["question"] in answered else "missed"
        rows.extend(out)
    totals: dict[str, dict] = {}
    by_ats: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_ats[r["ats"]].append(r)
    for ats, items in sorted(by_ats.items()):
        scored = [r for r in items if r["status"] == "scored"]
        claims = [r for r in scored if r["claim"]]
        correct_claims = [r for r in claims if r["verified"] and r["category"] in GOOD]
        automatic = [r for r in scored if r["category"] in GOOD]
        totals[ats] = {"postings": len({r["benchmark_id"] for r in items}), "controls_observed": len(items),
                       "claims_correct": len(correct_claims), "claims_total": len(claims),
                       "accuracy": round(len(correct_claims) / len(claims), 4) if claims else None,
                       "automatic": len(automatic), "scorable": len(scored),
                       "automatic_pct": round(100 * len(automatic) / len(scored), 1) if scored else None,
                       "left_for_review": sum(r["category"] in LEFT for r in scored),
                       "unscorable": sum(r["status"] == "unscorable" for r in items),
                       "unkeyed": sum(r["status"] == "unkeyed" for r in items),
                       "unkeyed_claims": sum(r["status"] == "unkeyed" and r["claim"] for r in items)}
    all_claims = sum(t["claims_total"] for t in totals.values())
    all_correct = sum(t["claims_correct"] for t in totals.values())
    summary = {"by_ats": totals, "overall": {"claims_correct": all_correct, "claims_total": all_claims,
                                             "accuracy": round(all_correct / all_claims, 4) if all_claims else None},
               "safety_flags": dict(flags)}
    return summary, rows


def main() -> None:
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    results, out, keys = Path(sys.argv[1]), Path(sys.argv[2]), [Path(p) for p in sys.argv[3:]]
    summary, rows = score(json.loads(results.read_text()), load_keys(keys))
    out.mkdir(parents=True, exist_ok=True)
    (out / "totals.json").write_text(json.dumps(summary, indent=1) + "\n")
    (out / "rows.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
