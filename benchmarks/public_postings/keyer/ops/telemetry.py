"""Telemetry for the overnight sweep: one row per posting, plus a summary to review.

Reads each posting's hosted-results.synthetic.json, meta.json and run.log under <run-dir>, and the sheet
(jobs.csv). Writes <run-dir>/telemetry.csv, telemetry.json and summary.md. Unscored: no key exists for these
postings, so the runner's own correctness fields are left out. Coverage is what ApplyPilot filled and verified
by itself, and why the rest wasn't.

    telemetry.py <run-dir> [<publish-dir>]
"""
import csv
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

O = Path(__file__).resolve().parent


def outcome(p: dict | None, meta: dict) -> str:
    if p is None:
        return "timeout" if meta.get("exit") in (124, 137) else f"no_results(exit {meta.get('exit')})"
    if p.get("gate"):
        return f"gated:{p['gate']}"
    if p.get("load_error"):
        return f"load_error:{p['load_error']}"
    if p.get("pipeline_error"):
        return "pipeline_error"
    if p.get("blocked"):
        return f"blocked:{p['blocked']}"
    return "filled"


def short(text: str, n: int = 60) -> str:
    return " ".join(str(text or "").split())[:n]


def main(run: Path, publish: Path | None) -> None:
    sheet = {r["id"]: r for r in csv.DictReader((O / "jobs.csv").open())}
    rows, head = [], {}
    reasons_review, reasons_failed = defaultdict(Counter), defaultdict(Counter)
    for bid, job in sheet.items():
        folder = run / bid
        if not folder.exists():
            continue
        meta = json.loads((folder / "meta.json").read_text()) if (folder / "meta.json").exists() else {}
        data, p = None, None
        if (folder / "hosted-results.synthetic.json").exists():
            data = json.loads((folder / "hosted-results.synthetic.json").read_text())
            p = (data.get("postings") or [None])[0]
            head = head or {k: data.get(k) for k in ("source_sha", "runtime_tree_sha256", "runner_sha256",
                                                     "synthetic_applicant_sha256", "capture_sha256")}
        ats = job["ats"]
        row = {"id": bid, "ats": ats, "employer": job["employer"], "title": job["title"], "list": job["list"],
               "url": job["url"], "outcome": outcome(p, meta), "exit": meta.get("exit"), "wall_s": meta.get("wall_s")}
        if p:
            states = Counter((v[0] if isinstance(v, list) and v else str(v)) for v in (p.get("plan_states") or {}).values())
            for v in (p.get("plan_states") or {}).values():
                if isinstance(v, list) and v and v[0] == "needs_review":
                    reasons_review[ats][short(v[1] if len(v) > 1 else "", 70)] += 1
            for a in p.get("attempts") or []:
                if a.get("status") != "filled":
                    reasons_failed[ats][f"{a.get('status')}: {short(a.get('reason'), 60)}"] += 1
            observed, claimed = int(p.get("observed_controls") or 0), int(p.get("claimed_filled") or 0)
            verified = sum(1 for a in p.get("audits") or [] if a.get("final_verified"))
            row.update({"observed_controls": observed, "claimed_filled": claimed, "verified": verified,
                        "automatic_pct": round(100 * verified / observed, 1) if observed else "",
                        "attempted": p.get("attempted"), "failed_attempts": p.get("failed_attempts"),
                        "needs_review": p.get("needs_review"), "not_attempted": p.get("not_attempted"),
                        "plan_ready": states.get("ready", 0), "plan_needs_review": states.get("needs_review", 0),
                        "uploads": "; ".join(d.get("reason", "?") for d in p.get("upload_decisions") or []),
                        "posting_safe": p.get("posting_safe"), "applypilot_submit_attempts": p.get("applypilot_submit_attempts"),
                        "page_submit_attempts": p.get("page_submit_attempts"), "snapshot": p.get("snapshot"),
                        "discovery_errors": len(p.get("discovery_errors") or []), "approval_error": p.get("approval_error") or "",
                        "screenshot_error": short(p.get("screenshot_error"), 80),
                        "pipeline_error": short(p.get("pipeline_error"), 120),
                        "load_s": round((p.get("timing_ms") or {}).get("public_load_and_discovery", 0) / 1000, 1),
                        "fill_s": round((p.get("timing_ms") or {}).get("guarded_fill_and_audit", 0) / 1000, 1),
                        "total_s": round((p.get("timing_ms") or {}).get("total", 0) / 1000, 1)})
            if data and data.get("safety_invariants_met") is not True:
                row["outcome"] += " (safety_invariants_met false)"
        rows.append(row)
    names = ["id", "ats", "employer", "title", "list", "outcome", "observed_controls", "claimed_filled", "verified", "automatic_pct",
             "plan_ready", "plan_needs_review", "attempted", "failed_attempts", "needs_review", "not_attempted", "uploads",
             "posting_safe", "applypilot_submit_attempts", "page_submit_attempts", "snapshot", "discovery_errors",
             "approval_error", "screenshot_error", "pipeline_error", "load_s", "fill_s", "total_s", "wall_s", "exit", "url"]
    names += sorted({k for r in rows for k in r} - set(names))
    with (run / "telemetry.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=names)
        writer.writeheader()
        writer.writerows(rows)
    lines = [f"# Overnight sweep telemetry ({len(rows)} of {len(sheet)} postings run)", "",
             f"Head `{(head.get('source_sha') or '')[:7]}`, runner `{(head.get('runner_sha256') or '')[:8]}`, runtime "
             f"`{(head.get('runtime_tree_sha256') or '')[:8]}`, fictional applicant `{(head.get('synthetic_applicant_sha256') or '')[:8]}`. "
             "Guarded hosted runner: offline behind the fail-closed route, nothing submitted, unscored (no key).", ""]
    summary = {}
    for ats in ("greenhouse", "ashby", "lever"):
        items = [r for r in rows if r["ats"] == ats]
        if not items:
            continue
        filled = [r for r in items if r["outcome"] == "filled"]
        obs = sum(r.get("observed_controls") or 0 for r in filled)
        clm = sum(r.get("verified") or 0 for r in filled)
        claimed = sum(r.get("claimed_filled") or 0 for r in filled)
        times = [r["total_s"] for r in items if r.get("total_s")]
        out = Counter(r["outcome"] for r in items)
        unsafe = sum(1 for r in items if r.get("posting_safe") is False)
        attempts = sum(int(r.get("applypilot_submit_attempts") or 0) for r in items)
        summary[ats] = {"postings": len(items), "outcomes": dict(out), "observed_controls": obs, "claimed_filled": clm,
                        "verified_pct_on_filled_pages": round(100 * clm / obs, 1) if obs else None, "claimed_filled": claimed,
                        "median_total_s": statistics.median(times) if times else None, "unsafe_postings": unsafe,
                        "applypilot_submit_attempts": attempts}
        lines += [f"## {ats.capitalize()}: {len(items)} postings", "",
                  f"- Outcomes: " + ", ".join(f"{k} {v}" for k, v in out.most_common()),
                  f"- On pages it filled: {clm} of {obs} controls filled and readback-verified by itself"
                  + (f" ({100 * clm / obs:.1f}%)" if obs else "") + f" ({claimed} claimed); median {summary[ats]['median_total_s']} s per posting",
                  f"- Safety: {unsafe} unsafe postings, {attempts} ApplyPilot submit attempts", "",
                  "Why fields were left for review (plan states, top 12):", "", "| Fields | Reason |", "| ---: | --- |"]
        lines += [f"| {n} | {reason or '(no reason)'} |" for reason, n in reasons_review[ats].most_common(12)] or ["(none)"]
        lines += ["", "Writes that didn't verify or were held (top 8):", "", "| Writes | Status: reason |", "| ---: | --- |"]
        lines += [f"| {n} | {reason} |" for reason, n in reasons_failed[ats].most_common(8)] or ["(none)"]
        lines += [""]
    errors = Counter(r["pipeline_error"][:80] for r in rows if r.get("pipeline_error"))
    if errors:
        lines += ["## Pipeline errors", "", "| Postings | Error |", "| ---: | --- |"] + [f"| {n} | {e} |" for e, n in errors.most_common(10)] + [""]
    (run / "summary.md").write_text("\n".join(lines) + "\n")
    (run / "telemetry.json").write_text(json.dumps({"head": head, "by_ats": summary,
        "needs_review_reasons": {a: dict(c.most_common(30)) for a, c in reasons_review.items()},
        "attempt_failures": {a: dict(c.most_common(30)) for a, c in reasons_failed.items()}, "rows": rows}, indent=1) + "\n")
    if publish:
        publish.mkdir(parents=True, exist_ok=True)
        for name in ("telemetry.csv", "telemetry.json", "summary.md"):
            (publish / name).write_bytes((run / name).read_bytes())
        (publish / "jobs.csv").write_bytes((O / "jobs.csv").read_bytes())
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else None)
