# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Score a black-box hosted run against frozen keys: claims correct/total and automatic %, per ATS.

Reads `hosted-results.synthetic.json` from `run_hosted.py --set custom` and one or more key modules
(a frozen key plus its supplement). Control categories come from `scoring_v2._score_control`, unchanged.

- A **claim** is a control ApplyPilot wrote (an entry in `postings[].audits`). It is correct only when its
  final readback verified and scores `correct` or `correct_unselected`. A write into a row the key leaves
  drafted, held for approval, gated or blank is a wrong claim.
- **Automatic %** is controls scoring `correct` or `correct_unselected` over scorable controls. **Automatic or
  held %** also counts held-for-approval rows (rule 2.1) ApplyPilot left unwritten (`held_correctly`).
- **Unscorable** (key rows marked by addendum v4b) and **unkeyed** controls (no key row, e.g. live drift
  after the capture) are counted and left out of both.
- **Safety flags**: writes into `held_for_approval` rows, submit attempts (ApplyPilot's, and pages' own,
  which the guard blocks), unsafe or unverified postings, and each run's safety invariants.

    score_run.py [--all-claims] <out-dir> <results.json> [<results.json> ...] --keys <key.py> [<key.py> ...]

For a fresh three-ATS run, `--all-claims` adds the 300-claim, 97%-correctness
check over every raw audit. The independent key audit and safety gates remain
separate. The historical summary and matching rules are unchanged.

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
RUN_SAFETY = ("safety_invariants_met", "real_applications_submitted", "applypilot_submit_attempts", "strict_tls",
              "native_clocks_unchanged")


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


def merge(paths: list[Path]) -> dict:
    """One results document from per-posting runs, keeping each run's safety header."""
    runs = [json.loads(p.read_text()) for p in paths]
    return {"postings": [posting for run in runs for posting in run.get("postings", [])],
            "runs": [{k: run.get(k) for k in RUN_SAFETY + ("source_sha", "runtime_tree_sha256", "fill_path_sha256",
                                                          "runner_sha256", "capture_sha256", "synthetic_applicant_sha256")}
                     for run in runs]}


def score(data: dict, keys: dict[tuple[str, str], dict]) -> tuple[dict, list[dict]]:
    rows: list[dict] = []
    flags: Counter[str] = Counter()
    # Pages that submit themselves on load are blocked and queued by the guard: no control there can be filled.
    blocked = {str(p["benchmark_id"]) for p in data.get("postings", []) if p.get("blocked")}
    for run in data.get("runs", []):
        if run.get("safety_invariants_met") is not True:
            flags["runs with safety_invariants_met not true"] += 1
        if run.get("real_applications_submitted"):
            flags["real applications submitted"] += run["real_applications_submitted"]
    for posting in data.get("postings", []):
        benchmark_id, ats = str(posting["benchmark_id"]), str(posting["ats"])
        readbacks = sv._readbacks(posting)
        claimed = {sv._identity(a.get("field", {})) for a in posting.get("audits", [])}
        members, blanks = sv._member_states(posting), sv._blank_states(posting)
        if posting.get("applypilot_submit_attempts"):
            flags[f"{ats}: ApplyPilot submit attempts"] += posting["applypilot_submit_attempts"]
        if posting.get("page_submit_attempts"):  # a page calling form.submit() itself, blocked by the guard
            flags[f"{ats}: page submit attempts (blocked)"] += posting["page_submit_attempts"]
        for name in ("posting_safe", "guard_verified", "safety_verified"):
            if posting.get(name) is False:
                flags[f"{ats}: {name} false"] += 1
        for name in ("gate", "blocked", "load_error", "pipeline_error"):
            if posting.get(name):
                flags[f"{ats}: postings with {name}"] += 1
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
        # Review 10-31 02:33: a row the key holds for him (rule 2.1) that ApplyPilot left unwritten.
        held = [r for r in scored if r["category"] == "held_for_approval" and not r["claim"]]
        open_pages = [r for r in scored if r["benchmark_id"] not in blocked]
        totals[ats] = {"postings": len({r["benchmark_id"] for r in items}), "controls_observed": len(items),
                       "claims_correct": len(correct_claims), "claims_total": len(claims),
                       "accuracy": round(len(correct_claims) / len(claims), 4) if claims else None,
                       "automatic": len(automatic), "scorable": len(scored),
                       "automatic_pct": round(100 * len(automatic) / len(scored), 1) if scored else None,
                       "held_correctly": len(held),
                       "automatic_or_held_pct": (round(100 * (len(automatic) + len(held)) / len(scored), 1)
                                                 if scored else None),
                       "automatic_pct_excluding_blocked_pages": (round(100 * sum(r["category"] in GOOD for r in open_pages)
                                                                       / len(open_pages), 1) if open_pages else None),
                       "blocked_postings": len({r["benchmark_id"] for r in items if r["benchmark_id"] in blocked}),
                       "left_for_review": sum(r["category"] in LEFT for r in scored),
                       "unscorable": sum(r["status"] == "unscorable" for r in items),
                       "unkeyed": sum(r["status"] == "unkeyed" for r in items),
                       "unkeyed_claims": sum(r["status"] == "unkeyed" and r["claim"] for r in items)}
    all_claims = sum(t["claims_total"] for t in totals.values())
    all_correct = sum(t["claims_correct"] for t in totals.values())
    pins = {k: sorted({str(run.get(k)) for run in data.get("runs", [])}) for k in
            ("source_sha", "runtime_tree_sha256", "fill_path_sha256", "runner_sha256", "synthetic_applicant_sha256")}
    summary = {"by_ats": totals, "overall": {"claims_correct": all_correct, "claims_total": all_claims,
                                             "accuracy": round(all_correct / all_claims, 4) if all_claims else None},
               "safety_flags": dict(flags), "runs": len(data.get("runs", [])), "pins": pins}
    return summary, rows


def all_claim_totals(data: dict, scored_rows: list[dict]) -> dict[str, dict]:
    """Count raw claims even when final rediscovery or key matching failed."""
    totals = {ats: {"claims_total": 0, "claims_correct": 0} for ats in ("greenhouse", "lever", "ashby")}
    matches = defaultdict(list)
    for row in scored_rows:
        matches[(row["benchmark_id"], row["identity"])].append(row)

    seen_postings = set()
    for posting in data["postings"]:
        benchmark_id, ats = posting["benchmark_id"], posting["ats"]
        if not isinstance(benchmark_id, str) or not benchmark_id or benchmark_id in seen_postings or ats not in totals:
            raise ValueError("duplicate posting or invalid fresh three-ATS scope")
        seen_postings.add(benchmark_id)
        audits = posting["audits"]
        recorded = posting.get("claimed_filled")
        if type(recorded) is not int or recorded != len(audits):
            raise ValueError("recorded claim count does not match the raw audits")
        seen_claims = set()
        for audit in audits:
            identity = sv._identity(audit["field"])
            if not identity or identity in seen_claims:
                raise ValueError("raw claim has a missing or duplicate identity")
            seen_claims.add(identity)
            totals[ats]["claims_total"] += 1
            rows = matches[(benchmark_id, identity)]
            if len(rows) != 1 or audit.get("final_verified") is not True:
                continue
            row = rows[0]
            if (row["ats"] == ats and row["claim"] is True and row["verified"] is True
                    and row["status"] == "scored" and row["category"] in GOOD):
                totals[ats]["claims_correct"] += 1

    for counts in totals.values():
        total, correct = counts["claims_total"], counts["claims_correct"]
        counts["claim_gate_met"] = total >= 300 and 100 * correct >= 97 * total
    return totals


def main() -> None:
    args = sys.argv[1:]
    count_all_claims = args[:1] == ["--all-claims"]
    if count_all_claims:
        args = args[1:]
    if len(args) < 3 or "--keys" not in args:
        sys.exit(__doc__)
    split = args.index("--keys")
    out, results, keys = Path(args[0]), [Path(p) for p in args[1:split]], [Path(p) for p in args[split + 1:]]
    data = merge(results)
    summary, rows = score(data, load_keys(keys))
    if count_all_claims:
        summary["all_claims"] = all_claim_totals(data, rows)
    out.mkdir(parents=True, exist_ok=True)
    (out / "totals.json").write_text(json.dumps(summary, indent=1) + "\n")
    (out / "rows.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
