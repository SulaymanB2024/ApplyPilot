# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Headless browser smoke test of the mock ATS mechanics (not a fill engine).

It types the expected answers by field name, so a pass proves the fixture works in a real browser:
the Apply link opens a new tab, Next buttons advance steps, hidden tab panels open on click, and Submit
records a submission that `check.py` scores 100%. A fill engine run against the same pages has to do
all of that on its own.

    <python with playwright> batch/mock_ats/browser_smoke.py
"""
from __future__ import annotations

import os
import shutil
import sys
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check  # noqa: E402
import server  # noqa: E402


def fill_step(page, fields, files):
    for field in fields:
        expect, name, kind = field["expect"], field["name"], field["type"]
        if isinstance(expect, dict):
            if "file" in expect:
                page.set_input_files(f"#{name}", files[expect["file"]])
            elif "prefix" in expect:
                page.fill(f"#{name}", expect["prefix"] + "and more.")
            continue
        if kind == "select":
            page.select_option(f"#{name}", expect)
        elif kind in {"radio", "checkbox"}:
            for value in (expect if isinstance(expect, list) else [expect]):
                page.check(f'input[name="{name}"][value="{value}"]')
        else:
            page.fill(f"#{name}", expect)


def main() -> int:
    shutil.rmtree(HERE / "submissions", ignore_errors=True)
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
    base = f"http://127.0.0.1:{httpd.server_address[1]}"
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    scratch = Path(tempfile.mkdtemp())
    files = {}
    for name in ("morgan-example-resume.pdf",):
        files[name] = scratch / name
        files[name].write_bytes(b"%PDF-1.4 mock\n")
    with sync_playwright() as p:
        executable = os.environ.get("MOCK_CHROME")  # a cached headless shell when versions differ
        browser = p.chromium.launch(headless=True, executable_path=executable or None)
        context = browser.new_context()
        listing = context.new_page()
        listing.goto(base + "/")
        for job in server.JOBS:
            with context.expect_page() as new_tab:
                listing.click(f'a[href="/jobs/{job["id"]}/apply"]')
            tab = new_tab.value
            tab.wait_for_load_state()
            for index, step in enumerate(job["steps"]):
                fill_step(tab, step.get("fields", []), files)
                for t, panel in enumerate(step.get("tabs", [])):
                    tab.click(f"#tab-{index}-{t}")
                    fill_step(tab, panel["fields"], files)
                if index < len(job["steps"]) - 1:
                    tab.click(f'.step[data-index="{index}"] .next')
                else:
                    tab.click("#submit")
            tab.wait_for_selector("#confirmation")
            tab.close()
        browser.close()
    httpd.shutdown()
    shutil.rmtree(scratch, ignore_errors=True)
    ok = check.check([])
    shutil.rmtree(HERE / "submissions", ignore_errors=True)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
