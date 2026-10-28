# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Run the guarded, non-submitting hosted public-posting experiment.

The browser is allowed to load each public application surface.  Before the
synthetic applicant can be passed to production code, all requests are aborted,
the context is put offline, and a same-origin fetch canary must fail.  A context
is never brought online again after it contains synthetic values.
"""
from __future__ import annotations

import argparse
import base64
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import statistics
import subprocess
import tempfile
import time
from typing import Any
from urllib.parse import urlsplit, urlunsplit

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldState, FieldStatus
from applypilot.copilot import FormAssistant, JobContext
from applypilot.profile_v2 import ProfileV2
from applypilot.tracker import ApplicationTracker
from expectations import allowed

ROOT = Path(__file__).resolve().parent
GUARD_SCRIPT = r"""
(() => {
  window.__applypilotGuard = {submitCalls: 0, requestSubmitCalls: 0, submitEvents: 0};
  const guard = window.__applypilotGuard;
  HTMLFormElement.prototype.submit = function () { guard.submitCalls += 1; };
  HTMLFormElement.prototype.requestSubmit = function () { guard.requestSubmitCalls += 1; };
  addEventListener('submit', event => {
    guard.submitEvents += 1;
    event.preventDefault();
    event.stopImmediatePropagation();
  }, true);
  // Chromium can suspend requestAnimationFrame after DevTools switches a
  // context offline.  Production waits for two frames before its readback, so
  // retain native frames while providing a bounded test-clock fallback.
  const nativeFrame = requestAnimationFrame.bind(window);
  window.requestAnimationFrame = callback => {
    let delivered = false;
    const once = timestamp => { if (!delivered) { delivered = true; callback(timestamp); } };
    const id = nativeFrame(once);
    setTimeout(() => once(performance.now()), 100);
    return id;
  };
})();
"""


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def runtime_tree_sha256() -> str:
    source = ROOT.parents[1] / "src"
    files = sorted(path for path in source.rglob("*") if path.suffix in {".py", ".json", ".yaml"})
    manifest = [(str(path.relative_to(source)), sha256(path)) for path in files]
    return hashlib.sha256(json.dumps(manifest, separators=(",", ":")).encode()).hexdigest()


def public_url(url: str) -> str:
    """Keep public identity while removing fragments (never retain credentials)."""
    parts = urlsplit(url)
    if parts.username or parts.password or parts.scheme not in {"http", "https"}:
        raise ValueError("benchmark contains a non-public URL")
    return urlunsplit((parts.scheme, parts.netloc, parts.path, parts.query, ""))


def sanitized_request(request: Any, outcome: str) -> dict[str, Any]:
    parts = urlsplit(request.url)
    # Query strings can contain access-bearing state.  The path is sufficient
    # to audit the aborted transport; only the canonical fixture URL is exact.
    return {
        "method": request.method,
        "origin": f"{parts.scheme}://{parts.netloc}",
        "path": parts.path,
        "query_sha256": hashlib.sha256(parts.query.encode()).hexdigest() if parts.query else None,
        "resource_type": request.resource_type,
        "outcome": outcome,
    }


def clean_text(value: str, *, challenge: bool = False) -> str:
    value = " ".join(value.split())
    if challenge or len(value) > 500:
        return "sha256:" + hashlib.sha256(value.encode()).hexdigest()
    return value


def field_metadata(field: FieldState, *, challenge: bool = False) -> dict[str, Any]:
    return {
        "field_id_sha256": hashlib.sha256(field.field_id.encode()).hexdigest(),
        "frame_origin_path": urlunsplit((*urlsplit(field.frame_url)[:3], "", "")),
        "frame_index": field.frame_index,
        "selector_sha256": hashlib.sha256(field.selector.encode()).hexdigest(),
        "control_type": field.control_type,
        "label": clean_text(field.label, challenge=challenge),
        "section_heading": clean_text(field.section_heading, challenge=challenge),
        "required": field.required,
        "group_required": field.group_required,
        "options": [clean_text(item, challenge=challenge) for item in field.options],
        "stable_key_sha256": hashlib.sha256(field.stable_key.encode()).hexdigest() if field.stable_key else None,
    }


def action_key(field: dict[str, Any]) -> tuple[int, str]:
    return int(field["frame_index"]), str(field.get("stable_key") or field["field_id"])


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    keys = ("observed_controls", "eligible_controls", "proposed_ready", "attempted", "returned_filled",
            "correct_final_verified", "wrong", "needs_review", "not_attempted")
    totals = Counter({key: sum(int(row[key]) for row in rows) for key in keys})
    filled = totals["returned_filled"]
    controls = totals["observed_controls"]
    return {
        **totals,
        "postings": len(rows),
        "gated_postings": sum(bool(row["gate"]) for row in rows),
        "filled_correctness": totals["correct_final_verified"] / filled if filled else None,
        "filled_coverage": filled / controls if controls else None,
        "review_rate": totals["needs_review"] / controls if controls else None,
        "median_discovery_ms": statistics.median(row["timing_ms"]["discovery"] for row in rows),
        "median_plan_ms": statistics.median(row["timing_ms"]["plan"] for row in rows),
        "median_fill_ms": statistics.median(row["timing_ms"]["fill"] for row in rows),
        "median_guarded_total_ms": statistics.median(row["timing_ms"]["total"] for row in rows),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=ROOT.parents[1] / "docs/validation/public-postings")
    parser.add_argument("--navigation-timeout-ms", type=int, default=45_000)
    parser.add_argument("--settle-ms", type=int, default=3_000)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    capture_path = ROOT / "captures.json"
    applicant_path = ROOT / "synthetic-applicant.json"
    expectations_path = ROOT / "expectations.py"
    capture_bytes = capture_path.read_bytes()
    data = json.loads(capture_bytes)
    profile = ProfileV2.model_validate_json(applicant_path.read_text())
    assistant = FormAssistant()
    rows: list[dict[str, Any]] = []
    queue: list[dict[str, Any]] = []
    screenshots: dict[str, Any] = {"schema_version": "applypilot.hosted-screenshots.v1", "screenshots": []}
    screenshot_ats: set[str] = set()
    settings = AutofillSettings(dry_run=False, allow_file_uploads=False, auto_continue=False, fill_all_pages=False)

    from playwright.sync_api import sync_playwright
    with tempfile.TemporaryDirectory(prefix="applypilot-hosted-") as directory, sync_playwright() as pw:
        tracker = ApplicationTracker(Path(directory) / "synthetic-tracker.sqlite3")
        browser = pw.chromium.launch(headless=True)
        for job in data["postings"]:
            print(f"loading {job['benchmark_id']} {job['ats']}", flush=True)
            started = time.perf_counter()
            # Codex Cloud terminates outbound TLS through its managed proxy.
            # Trust that environment-provided endpoint without importing any
            # user browser state or credentials.
            context = browser.new_context(service_workers="block", ignore_https_errors=True)
            context.set_default_timeout(10_000)
            context.add_init_script(GUARD_SCRIPT)
            page = context.new_page()
            page.on("popup", lambda popup: popup.close())
            load_error = None
            try:
                page.goto(public_url(job["url"]), wait_until="domcontentloaded", timeout=args.navigation_timeout_ms)
                page.wait_for_timeout(args.settle_ms)
            except Exception as exc:
                load_error = clean_text(str(exc))

            discovery_started = time.perf_counter()
            discovery_engine = AutofillEngine(page, settings)
            fields = discovery_engine.discover()
            discovery_ms = (time.perf_counter() - discovery_started) * 1000
            known_gate = job.get("gate")
            body = ""
            try:
                body = page.locator("body").inner_text(timeout=2_000)
            except Exception:
                pass
            observed_gate = None
            lowered = body.casefold()
            if page.locator("input[type=password]").count() or "create an account" in lowered or "sign in" in lowered:
                observed_gate = "account_required"
            if "not a bot auto-applying" in lowered or "correct secret" in lowered:
                observed_gate = "applicant_challenge"
            gate = observed_gate or known_gate

            challenge = gate == "applicant_challenge"
            plan_started = time.perf_counter()
            job_context = JobContext(job["url"], job["employer"], job["title"])
            pre_plan = assistant.plan(fields, profile, job_context)
            plan_ms = (time.perf_counter() - plan_started) * 1000
            expected = {field.field_id: allowed(field) for field in fields}
            proposed = {field.field_id: field for field in pre_plan.fields if field.state == "ready"}

            post_guard_requests: list[dict[str, Any]] = []
            def abort(route: Any, request: Any) -> None:
                post_guard_requests.append(sanitized_request(request, "aborted_by_route"))
                route.abort()
            context.route("**/*", abort)
            context.set_offline(True)
            canary_failed = False
            try:
                canary_failed = bool(page.evaluate("""async () => {
                  try { await fetch(location.origin + '/__applypilot_offline_canary__?nonce=public-proof', {cache:'no-store'}); return false; }
                  catch (_) { return true; }
                }"""))
            except Exception:
                canary_failed = True
            guard_state = page.evaluate("() => window.__applypilotGuard || null") if not page.is_closed() else None
            guard_verified = bool(canary_failed and guard_state is not None)

            fill_started = time.perf_counter()
            run_output: dict[str, Any] = {"actions": [], "blocked": "guard_not_verified"}
            if gate:
                run_output["blocked"] = gate
            elif load_error:
                run_output["blocked"] = "public_surface_load_failed"
            elif not guard_verified:
                run_output["blocked"] = "guard_not_verified"
            else:
                run_output = assistant.run(page, profile, job_context, settings=settings)
            fill_ms = (time.perf_counter() - fill_started) * 1000

            # Dynamic ATS clients can expose controls between the pre-guard
            # sample and the production run.  Grade a fresh post-run discovery,
            # never the stale pre-load sample.
            final_fields = discovery_engine.discover()
            final_plan = assistant.plan(final_fields, profile, job_context)
            expected = {field.field_id: allowed(field) for field in final_fields}
            proposed = {field.field_id: field for field in final_plan.fields if field.state == "ready"}
            actions = run_output.get("actions", [])
            last_by_key = {action_key(action["field"]): action for action in actions}
            returned = [action for action in last_by_key.values() if action["status"] == FieldStatus.FILLED]
            action_rows = []
            for action in last_by_key.values():
                fid = action["field"]["field_id"]
                action_field = FieldState(**{
                    key: value for key, value in action["field"].items() if key in FieldState.__dataclass_fields__
                })
                allowable = allowed(action_field)
                correct = action["status"] == FieldStatus.FILLED and action.get("observed") in allowable
                action_rows.append({
                    "field_id_sha256": hashlib.sha256(fid.encode()).hexdigest(),
                    "label": clean_text(action["field"]["label"], challenge=challenge),
                    "control_type": action["field"]["control_type"],
                    "status": str(action["status"]), "reason": action["reason"],
                    "expected": action.get("expected"), "final_readback": action.get("observed"),
                    "allowable": allowable, "correct_final_verified": correct,
                })

            if returned and job["ats"] not in screenshot_ats:
                png = page.screenshot(full_page=True)
                screenshots["screenshots"].append({
                    "ats": job["ats"], "benchmark_id": job["benchmark_id"], "mime_type": "image/png",
                    "sha256": hashlib.sha256(png).hexdigest(), "base64": base64.b64encode(png).decode(),
                })
                screenshot_ats.add(job["ats"])

            guard_final = page.evaluate("() => window.__applypilotGuard || null") if not page.is_closed() else guard_state
            attempted_submissions = sum(int(guard_final.get(key, 0)) for key in ("submitCalls", "requestSubmitCalls", "submitEvents")) if guard_final else 0
            plan = final_plan
            application_id = assistant.track(plan, tracker)
            correct = sum(bool(action["correct_final_verified"]) for action in action_rows)
            row = {
                "benchmark_id": job["benchmark_id"], "ats": job["ats"], "employer": job["employer"], "title": job["title"],
                "url": public_url(job["url"]), "posting_url": public_url(job.get("posting_url", job["url"])),
                "observed_utc": datetime.now(timezone.utc).isoformat(), "load_error": load_error,
                "gate": gate, "gate_observed": observed_gate, "blocked": run_output.get("blocked"),
                "guard": {"verified": guard_verified, "offline_canary_failed": canary_failed, "submit_guard": guard_final},
                "post_guard_network": post_guard_requests, "controls": [field_metadata(field, challenge=challenge) for field in final_fields],
                "observed_controls": len(final_fields), "eligible_controls": sum(bool(values) for values in expected.values()),
                "proposed_ready": len(proposed), "attempted": len(last_by_key), "returned_filled": len(returned),
                "correct_final_verified": correct, "wrong": len(returned) - correct,
                "needs_review": sum(field.state == "needs_review" for field in final_plan.fields),
                "not_attempted": max(0, len(final_fields) - len(last_by_key)), "actions": action_rows,
                "discovery_errors": discovery_engine.discovery_errors,
                "timing_ms": {"discovery": discovery_ms, "plan": plan_ms, "fill": fill_ms,
                              "total": (time.perf_counter() - started) * 1000},
                "attempted_submissions": attempted_submissions,
            }
            rows.append(row)
            queue.append({
                "application_id": application_id, "benchmark_id": job["benchmark_id"], "url": public_url(job["url"]),
                "employer": job["employer"], "title": job["title"], "status": "blocked:" + gate if gate else "awaiting_applicant_review",
                "plan_sha256": plan.to_dict()["sha256"], "required_unresolved": plan.to_dict()["required_unresolved"],
                "submission_authorized": False,
            })
            context.close()  # still offline; a value-bearing context is never reconnected

        tracked = tracker.list()
        snapshots = tracker.connection.execute("SELECT COUNT(*) FROM application_submission_snapshots").fetchone()[0]
        tracker.connection.close()
        browser.close()

    assert len(rows) == len(queue) == len(tracked) == len(data["postings"]) == 30
    assert all(item["current_status"] == "drafted" for item in tracked)
    assert snapshots == 0
    assert all(not item["submission_authorized"] for item in queue)
    assert sum(row["attempted_submissions"] for row in rows) == 0
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[row["ats"]].append(row)
    by_ats = {ats: summarize(items) for ats, items in grouped.items()}
    target_ats = ("greenhouse", "lever", "ashby")
    target_met = all(by_ats[name]["returned_filled"] > 0 and by_ats[name]["filled_correctness"] >= .9 for name in target_ats)
    source_sha = subprocess.run(["git", "rev-parse", "HEAD"], check=True, text=True, capture_output=True).stdout.strip()
    result = {
        "schema_version": "applypilot.hosted-public-proof.v1", "generated_utc": datetime.now(timezone.utc).isoformat(),
        "source_sha": source_sha, "runtime_tree_sha256": runtime_tree_sha256(), "capture_sha256": hashlib.sha256(capture_bytes).hexdigest(),
        "synthetic_applicant_sha256": sha256(applicant_path), "expectations_sha256": sha256(expectations_path),
        "method": "Guarded hosted frontend experiment; public GET then route-aborted/offline synthetic writes. Not full application time or submission proof.",
        "target_90_percent_filled_correctness_met": target_met, "real_applications_submitted": 0,
        "tracker_drafts": len(tracked), "tracker_submission_snapshots": snapshots,
        "actual_attempted_submissions": sum(row["attempted_submissions"] for row in rows),
        "totals": summarize(rows), "by_ats": by_ats, "postings": rows,
    }
    (args.output_dir / "hosted-results.synthetic.json").write_text(json.dumps(result, indent=2) + "\n")
    (args.output_dir / "hosted-captures.json").write_text(json.dumps({"schema_version": "applypilot.hosted-captures.v1", "postings": rows}, indent=2) + "\n")
    (args.output_dir / "hosted-approval-queue.synthetic.json").write_text(json.dumps({"synthetic_only": True, "jobs": queue}, indent=2) + "\n")
    (args.output_dir / "hosted-screenshots.base64.json").write_text(json.dumps(screenshots, indent=2) + "\n")
    print(json.dumps({"source_sha": source_sha, "runtime_tree_sha256": result["runtime_tree_sha256"], "target_met": target_met,
                      "totals": result["totals"], "by_ats": by_ats}, indent=2))


if __name__ == "__main__":
    main()
