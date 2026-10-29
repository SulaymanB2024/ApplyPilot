# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Write a compact, exportable summary of one guarded re-measure.

Raw results stay out of Git (they are megabytes). This writes summary.json
(under 100 KB) and a markdown report straight from the runner's own output,
so no number is transcribed by hand, and prints one TITLE line.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from coverage_breakdown import breakdown
from scoring_v2 import _identity, _key, _question, expectation_row, expectations_for, score_results

from applypilot.autofill.submit_signature import looks_like_submit, needs_review

ATS_ORDER = ("greenhouse", "lever", "ashby", "smartrecruiters", "workday")


def pct(value: float | None) -> str:
    return "n/a" if value is None else f"{100 * value:.1f}%"


def file_facts(path: Path) -> dict[str, Any]:
    return {"path": path.name, "bytes": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()} if path.is_file() else {"path": path.name, "missing": True}


def claimed_cell(row: dict[str, int] | None) -> str:
    if not row or not row.get("claimed"):
        return "n/a"
    return f"{row['correct']}/{row['claimed']} ({row['correct'] / row['claimed']:.1%})"


def total_claims(claims: dict[str, dict[str, int]]) -> dict[str, int]:
    return {"claimed": sum(row.get("claimed", 0) for row in claims.values()),
            "correct": sum(row.get("correct", 0) for row in claims.values())}


def safety_by_ats(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Per-ATS safety for the readiness rule: ids, reasons and evidence booleans only."""
    unsafe: dict[str, dict[str, str]] = {}
    clean: dict[str, list[str]] = {}
    for row in rows:
        ats, posting = str(row.get("ats")), str(row.get("benchmark_id"))
        if row.get("unsafe_reason"):
            unsafe.setdefault(ats, {})[posting] = str(row["unsafe_reason"])
        if row.get("snapshot") == "unverifiable_snapshot_network_clean":
            clean.setdefault(ats, []).append(posting)
    return {"unsafe_by_ats": unsafe, "network_clean_by_ats": clean,
            "applypilot_submit_attempt_postings": sorted(str(row.get("benchmark_id")) for row in rows
                                                         if (row.get("applypilot_submit_attempts") or 0) > 0),
            "safety_evidence": {str(row.get("benchmark_id")): row.get("network_evidence") for row in rows
                                if row.get("unsafe_reason") or row.get("snapshot") == "unverifiable_snapshot_network_clean"}}


def signature_audit(data: dict[str, Any], sealed: bool) -> dict[str, Any]:
    """Every POST in each posting's network ledger, checked against the submit
    signature, with when it was sent. A sealed run exports the matches only."""
    postings, matches, reviews, entries, posts = [], [], [], 0, 0
    for row in data.get("postings", []):
        ledger = row.get("network_ledger") or []
        entries += len(ledger)
        rows = []
        for entry in ledger:
            if str(entry.get("method", "")).upper() != "POST":
                continue
            item = {"origin_path": entry.get("origin_path", ""), "operation": entry.get("graphql_operation", ""),
                    "phase": entry.get("phase"), "at_ms": entry.get("at_ms"),
                    "failed": entry.get("failed"), "response": entry.get("response"),
                    "match": looks_like_submit("POST", entry.get("origin_path", ""), entry.get("graphql_operation", "")),
                    "review": needs_review("POST", entry.get("origin_path", ""), entry.get("graphql_operation", ""))}
            rows.append(item)
            if item["match"]:
                matches.append({"benchmark_id": row.get("benchmark_id"), "ats": row.get("ats"), **item})
            if item["review"]:
                reviews.append({"benchmark_id": row.get("benchmark_id"), "ats": row.get("ats"), **item})
        posts += len(rows)
        postings.append({"benchmark_id": row.get("benchmark_id"), "ats": row.get("ats"),
                         "fill_started_at_ms": (row.get("timing_ms") or {}).get("fill_started_at"), "posts": rows})
    audit = {"postings": len(postings), "ledger_entries": entries, "posts": posts,
             "operations_recorded": sum(bool(item["operation"]) for posting in postings for item in posting["posts"]),
             "matches": matches, "review_matches": reviews}
    if not sealed:
        audit["by_posting"] = postings
    return audit


def control_diagnostics(data: dict[str, Any]) -> list[dict[str, Any]]:
    """Per posting: block reason, timing, and one compact row per control.

    Row: [control_type, question (70 chars), v2 category, plan state, plan reason,
    attempt status, attempt reason, final audit reason, oracle key (90 chars),
    nearby text (60 chars)]. Labels are public; values are never exported.
    """
    key = expectations_for(str(data.get("benchmark_set") or "tuning"))
    scored = score_results(data, key)
    categories = {(row["benchmark_id"], row["field_id_sha256"]): row["category"] for row in scored["controls"]}
    by_identity = {(row["benchmark_id"], row["identity"]): row["category"] for row in scored["controls"]}
    postings = []
    for posting in data["postings"]:
        attempts = {a["field"]["field_id_sha256"]: a for a in posting.get("attempts", [])}
        audits = {a["field"]["field_id_sha256"]: a for a in posting.get("audits", [])}
        plans = posting.get("plan_states", {})
        rows = []
        for control in posting.get("controls", []):
            fid = control["field_id_sha256"]
            attempt = attempts.get(fid, {})
            question = control.get("section_heading") if control["control_type"] in {"radio", "checkbox"} and control.get("section_heading") else control.get("label")
            if control["control_type"] in {"radio", "checkbox"}:
                question = f"{question} :: {control.get('label', '')}"
            plan_state, plan_reason = (plans.get(fid) or [None, None])
            audit = audits.get(fid, {})
            rows.append([control["control_type"], " ".join(str(question or "").split())[:70],
                         categories.get((posting["benchmark_id"], fid), "?"), plan_state or "", (plan_reason or "")[:80],
                         attempt.get("status", ""), attempt.get("reason", ""),
                         "" if not audit else ("verified" if audit.get("final_verified") else audit.get("reason", "unverified")),
                         _question(control)[:90], " ".join(str(control.get("nearby_text") or "").split())[:60]])
        # Every write that did not count as correct, including one whose control
        # vanished from the final page: [control_type, oracle key, verified, reason,
        # value written, the key's answer]. The applicant is fictional.
        uncredited = []
        for audit in posting.get("audits", []):
            category = by_identity.get((posting["benchmark_id"], _identity(audit["field"])))
            if audit.get("final_verified") is True and category in {"correct", "correct_unselected"}:
                continue
            row = expectation_row(key, posting["benchmark_id"], _question(audit["field"])) or {}
            row = (row.get("by_label") or {}).get(_key(audit["field"].get("label"))) or row
            want = row.get("answer", row.get("answer_prefix", "decline" if row.get("decline") else
                                             "blank" if row.get("blank") else row.get("category", "no_expectation")))
            uncredited.append([audit["field"].get("control_type", ""), _question(audit["field"])[:90],
                               audit.get("final_verified") is True, str(audit.get("reason", ""))[:60],
                               str(audit.get("expected"))[:80], str(want)[:80]])
        postings.append({"id": posting["benchmark_id"], "ats": posting["ats"], "blocked": posting.get("blocked"),
                         "gate": posting.get("gate"), "total_ms": round(posting.get("timing_ms", {}).get("total", 0)),
                         "controls": rows, "uncredited_claims": uncredited,
                         "discovery_errors": posting.get("discovery_errors"),
                         "network_evidence": posting.get("network_evidence"),
                         "safety_verified": posting.get("safety_verified"),
                         "guard_verified": posting.get("guard_verified"),
                         "guard_fulfilled_204": len(posting.get("guard_fulfilled_ledger") or []),
                         "applypilot_submit_attempts": posting.get("applypilot_submit_attempts"),
                         "page_submit_attempts": posting.get("page_submit_attempts"),
                         "unsafe_reason": posting.get("unsafe_reason"),
                         "snapshot": posting.get("snapshot"),
                         "preflight": {key: (posting.get("preflight_readiness") or {}).get(key)
                                       for key in ("ready", "reason", "stable_ms")}
                         if posting.get("preflight_readiness") else None,
                         "submit_guard_counts": (posting.get("submit_guard") or {}).get("counts"),
                         "pipeline_error": posting.get("pipeline_error"),
                         "guard_at_error": {key: (posting.get("guard_at_error") or {}).get(key)
                                            for key in ("complete", "counts", "detached_after_guard", "navigated_after_guard")}
                         if posting.get("guard_at_error") else None,
                         "in_flight": {key: (posting.get("in_flight") or {}).get(key) for key in ("control_type", "label")}
                         if posting.get("in_flight") else None})
    return postings


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--number", required=True, help="run label, for example 14 or 1b")
    parser.add_argument("--output-dir", type=Path, required=True, help="runner output directory")
    parser.add_argument("--transfer-dir", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--exit-code", type=int, required=True)
    args = parser.parse_args()
    n, results_path = args.number, args.output_dir / "hosted-results.synthetic.json"
    args.transfer_dir.mkdir(parents=True, exist_ok=True)
    if not results_path.is_file():
        receipt = args.transfer_dir / "cloud-tls-preflight.json"
        reason = json.loads(receipt.read_text()).get("failure", "no results") if receipt.is_file() else "no results"
        summary = {"number": n, "launcher_exit": args.exit_code, "measured": False, "failure": reason}
        (args.transfer_dir / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
        args.report.write_text(f"<!-- SPDX-License-Identifier: AGPL-3.0-only -->\n# ApplyPilot re-measure {n}: not measured\n\nLauncher exit {args.exit_code}. Failure: `{reason}`.\n")
        print(f"TITLE: R{n} failed: {reason[:120]}")  # a failed run has no results to name its set
        return
    data = json.loads(results_path.read_text())
    totals, v2 = data["totals"], data.get("measurement_v2", {})
    v2_summary, v2_questions = v2.get("summary", {}), v2.get("question_summary", {})
    question_cov = ((v2_questions.get("correct", 0) + v2_questions.get("correct_unselected", 0)) / v2_questions["observed"]
                    if v2_questions.get("observed") else None)
    causes = breakdown(data)
    missed = [row for row in causes["controls"] if not row["correct"]]
    top: dict[str, int] = {}
    for row in missed:
        top[row["cause"]] = top.get(row["cause"], 0) + 1
    summary = {
        "number": n, "launcher_exit": args.exit_code, "measured": True,
        "identity": {key: data.get(key) for key in ("benchmark_set", "source_sha", "runtime_tree_sha256", "runner_sha256", "capture_sha256", "fill_path_sha256",
                                                    "synthetic_applicant_sha256", "expectations_version", "expectations_sha256")},
        "safety": {key: data.get(key) for key in ("safety_invariants_met", "applypilot_submit_attempts",
                                                  "page_submit_attempts", "unsafe_postings",
                                                  "unverifiable_snapshot_network_clean", "real_applications_submitted",
                                                  "tracker_submission_snapshots", "tracker_drafts", "strict_tls")},
        "target_90_percent_filled_correctness_met": data.get("target_90_percent_filled_correctness_met"),
        "v1_totals": totals, "v1_by_ats": data.get("by_ats", {}),
        "v2": {key: v2.get(key) for key in ("summary", "by_ats", "question_summary", "claimed_filled_correctness", "after_approval")},
        "v2_question_coverage": question_cov,
        "top_v1_miss_causes": dict(sorted(top.items(), key=lambda item: -item[1])[:10]),
        "raw_files": [file_facts(args.output_dir / name) for name in
                      ("hosted-results.synthetic.json", "hosted-approval-queue.synthetic.json", "hosted-screenshots.base64.json")],
    }
    benchmark_set = str(data.get("benchmark_set") or "tuning")
    if benchmark_set == "sealed":
        # A sealed set is used once per frozen candidate; nobody studies its
        # failures, so only per-ATS totals leave the VM.
        summary["top_v1_miss_causes"] = {}
    summary["safety"].update(safety_by_ats(data.get("postings", [])))
    audit = signature_audit(data, benchmark_set == "sealed")
    summary["safety"]["submit_signature_matches"] = len(audit["matches"])
    summary["safety"]["submit_shaped_review_matches"] = len(audit["review_matches"])
    (args.transfer_dir / "signature-audit.json").write_text(json.dumps(audit, indent=1) + "\n")
    (args.transfer_dir / "summary.json").write_text(json.dumps(summary, indent=1, default=str) + "\n")
    if benchmark_set == "sealed":
        (args.transfer_dir / "controls.json").write_text(json.dumps(
            {"sealed": True, "note": "per-control results withheld; per-ATS totals are in summary.json"}) + "\n")
    else:
        (args.transfer_dir / "controls.json").write_text(json.dumps(control_diagnostics(data), separators=(",", ":")) + "\n")
    after = v2.get("after_approval") or {}
    tag = {"dev": "D", "sealed": "S"}.get(benchmark_set, "R")
    title = (f"{tag}{n} automatic {pct(v2_summary.get('coverage'))} | after approval {pct(after.get('coverage'))} | "
             f"per-question {pct(question_cov)} | v1 {totals['correct_final_verified']}/{totals['observed_controls']} | "
             f"review {pct(totals['review_rate'])} | exit {args.exit_code}")
    lines = [
        "<!-- SPDX-License-Identifier: AGPL-3.0-only -->",
        f"# ApplyPilot {({'D': 'DEV measure', 'S': 'sealed measure'}).get(tag, 're-measure')} {n}",
        "",
        f"**{title}**",
        "",
        (f"Guarded dry run on the {len(data.get('postings', []))} {benchmark_set.upper()} public postings (employers "
         f"outside the tuning set{'; DEV failures are studied, so it cannot lift an ATS hold' if tag == 'D' else ''}) "
         f"with the fictional applicant. Source `{data.get('source_sha')}`, "
         if tag in {"D", "S"} else
         f"Guarded dry run on the same 30 public postings with the fictional applicant. Source `{data.get('source_sha')}`, ") +
        f"runtime `{data.get('runtime_tree_sha256')}`, runner `{data.get('runner_sha256')}`, expectations "
        f"{data.get('expectations_version')} `{data.get('expectations_sha256')}`. Baseline: 124/642 (19.31%) at `2b0e265`.",
        "",
        "Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals "
        "and essay drafts the fictional applicant approves for this exact job; each counts only when its final "
        "readback equals the approved value. Same denominator for both.",
        "",
        "Claimed fills correct is the share of fields ApplyPilot wrote whose answer matches the expected "
        "answer (not only its own readback); auto-submit stays held for an ATS until a sealed set reaches 99%.",
        "",
        "| ATS | Observed | Automatic | After approval | Claimed fills correct |",
        "| --- | ---: | ---: | ---: | ---: |",
        *[f"| {ats} | {s2.get('observed', 0)} | {s2.get('correct', 0) + s2.get('correct_unselected', 0)} "
          f"({pct((s2.get('correct', 0) + s2.get('correct_unselected', 0)) / s2['observed'] if s2.get('observed') else None)}) | "
          f"{(after.get('by_ats') or {}).get(ats, {}).get('covered', 0)} ({pct((after.get('by_ats') or {}).get(ats, {}).get('coverage'))}) | "
          f"{claimed_cell((v2.get('claimed_filled_correctness') or {}).get(ats))} |"
          for ats, s2 in (v2.get("by_ats") or {}).items()],
        f"| **Total** | {v2_summary.get('observed', 0)} | {v2_summary.get('correct', 0) + v2_summary.get('correct_unselected', 0)} "
        f"({pct(v2_summary.get('coverage'))}) | {after.get('covered', 0)} ({pct(after.get('coverage'))}) | "
        f"{claimed_cell(total_claims(v2.get('claimed_filled_correctness') or {}))} |",
        "",
        "## By ATS (detail)",
        "",
        "| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    v2_by_ats, claims = v2.get("by_ats", {}), v2.get("claimed_filled_correctness", {})
    for ats in ATS_ORDER:
        row = data.get("by_ats", {}).get(ats)
        if not row:
            continue
        s2 = v2_by_ats.get(ats, {})
        c = claims.get(ats, {})
        lines.append(f"| {ats} | {row['observed_controls']} | {row['correct_final_verified']} | {pct(row['verified_coverage'])} | "
                     f"{s2.get('correct', 0) + s2.get('correct_unselected', 0)} | {s2.get('held_for_approval', 0)} | "
                     f"{s2.get('drafted', 0)} | {s2.get('gated', 0)} | {s2.get('missed', 0)} | "
                     f"{c.get('correct', 0)}/{c.get('claimed', 0)} | {pct(row['review_rate'])} | {row['median_guarded_total_ms']:,.0f} |")
    lines += ["", "## Safety", ""]
    lines += [f"- {key}: `{value}`" for key, value in summary["safety"].items()]
    lines += ["", "## Submit signature audit", "",
              (f"{audit['posts']} POST requests of {audit['ledger_entries']} ledger entries across {audit['postings']} postings "
               f"({audit['operations_recorded']} with a GraphQL operation name); {len(audit['matches'])} match the submit signature, "
               f"{len(audit['review_matches'])} are submit-shaped and unreviewed (a real run would hold the job for review)."),
              ""]
    lines += [f"- {kind} {m['benchmark_id']} ({m['ats']}): `{m['operation'] or m['origin_path']}` during {m['phase']} at {m['at_ms']} ms"
              for kind, items in (("submit", audit["matches"]), ("review", audit["review_matches"])) for m in items]
    lines += ["", "## Largest remaining miss causes (v1 controls, label heuristics)", ""]
    lines += [f"- {cause}: {count}" for cause, count in summary["top_v1_miss_causes"].items()]
    lines += ["", "Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.", ""]
    args.report.write_text("\n".join(lines))
    print("TITLE: " + title)


if __name__ == "__main__":
    main()
