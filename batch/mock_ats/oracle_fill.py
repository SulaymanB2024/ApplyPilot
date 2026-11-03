# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Oracle driver for the mock ATS: proves the spreadsheet runner end to end. NOT a fill engine.

It knows each mock job's expected answers (jobs.json), opens the job URL headless, fills every field
it may (an attestation stays for approval), walks steps, tabs, iframes and page-per-step flows, and
writes the runner's JSON contract. It clicks Submit only with --submit. Swap it for ApplyPilot's fill
command in `sheet_apply.py --fill-cmd` to measure the real engine on the same pages.

    <python with playwright> batch/mock_ats/oracle_fill.py <job-url> <out.json> [--submit]
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check  # noqa: E402
from browser_smoke import fill_step  # noqa: E402

JOBS = {j["id"]: j for j in json.loads((HERE / "jobs.json").read_text())}


def main() -> int:
    url, out, submit = sys.argv[1], Path(sys.argv[2]), "--submit" in sys.argv
    job = JOBS[url.split("?")[0].split("/jobs/")[1].split("/")[0]]
    held = [f["name"] for f in check.fields_of(job) if isinstance(f["expect"], dict) and f["expect"].get("held")]
    fields = list(check.fields_of(job))
    scratch = Path(tempfile.mkdtemp())
    files = {"morgan-example-resume.pdf": scratch / "morgan-example-resume.pdf"}
    files["morgan-example-resume.pdf"].write_bytes(b"%PDF-1.4 mock\n")
    result = {"status": "filled", "fields": len(fields), "filled": 0, "verified": 0, "left": [], "detail": "", "receipt": ""}
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, executable_path=os.environ.get("MOCK_CHROME") or None)
        context = browser.new_context()
        tab = context.new_page()
        tab.goto(url)
        if not url.split("?")[0].rstrip("/").endswith("/apply"):  # a job page: Apply opens the form in a new tab
            with context.expect_page() as new_tab:
                tab.click(".apply-button")
            tab = new_tab.value
            tab.wait_for_load_state()
        scope = tab.frame_locator("#ats_iframe") if job.get("embed") == "iframe" else tab
        for index, step in enumerate(job["steps"]):
            fillable = [f for f in step.get("fields", []) if f["name"] not in held]
            fill_step(scope, fillable, files)
            for t, panel in enumerate(step.get("tabs", [])):
                scope.locator(f"#tab-{index}-{t}").click()
                fill_step(scope, [f for f in panel["fields"] if f["name"] not in held], files)
            last = index == len(job["steps"]) - 1
            if last:
                break
            if job.get("multipage"):
                with tab.expect_navigation():
                    tab.click(".continue")
            else:
                scope.locator(f'.step[data-index="{index}"] .next').click()
        result["filled"] = result["verified"] = len(fields) - len(held)
        result["left"] = [f"{name} (held for approval)" for name in held]
        if submit and not held:
            scope.locator("#submit").click()
            confirmation = scope.locator("#confirmation")
            confirmation.wait_for()
            result.update(status="submitted", receipt=confirmation.inner_text())
        browser.close()
    out.write_text(json.dumps(result) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
