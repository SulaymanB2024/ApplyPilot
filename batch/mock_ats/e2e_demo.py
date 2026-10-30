# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""End to end on the mock ATS: spreadsheet → sheet_apply.py → fill command per job → submit → check.

Starts the mock server in-process on a free port (never a fixed one), writes a sheet of its job links
plus one duplicate, runs the runner once dry and once with submit allowed, then scores with check.py.

    <python with playwright> batch/mock_ats/e2e_demo.py [--fill-cmd '<engine command>'] [--out DIR]

Without --fill-cmd it uses the labelled oracle driver; pass ApplyPilot's command to measure the engine.
With --no-submit the runner runs once, nothing is submitted, and the forms' autosaved drafts are scored:
the way to measure an engine that always stops before Submit.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check  # noqa: E402
import server  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--fill-cmd", default=f"{sys.executable} -I {HERE / 'oracle_fill.py'} {{url}} {{out}} {{submit}}")
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--job-pages", action="store_true", help="sheet holds job-description URLs (Apply opens a new tab)")
    parser.add_argument("--no-submit", action="store_true", help="one dry run; score the autosaved drafts")
    args = parser.parse_args()
    shutil.rmtree(HERE / "submissions", ignore_errors=True)
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
    base = f"http://127.0.0.1:{httpd.server_address[1]}"
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    out = args.out or Path(tempfile.mkdtemp())
    out.mkdir(parents=True, exist_ok=True)
    sheet = out / "jobs.csv"
    suffix = "" if args.job_pages else "/apply"
    sheet.write_text("Company,Title,Location,Job link\n" + "".join(
        f"{j['employer']},{j['title'].replace(',', ' ')},{j['location'].replace(',', ' ')},{base}/jobs/{j['id']}{suffix}\n"
        for j in server.JOBS)
                     + f"{server.JOBS[0]['employer']},x,x,{base}/jobs/{server.JOBS[0]['id']}{suffix}?ref=duplicate\n")
    runner = [sys.executable, str(HERE.parent / "sheet_apply.py"), str(sheet), "--fill-cmd", args.fill_cmd, "--timeout", "180"]
    print("== dry run")
    subprocess.run(runner, check=True)
    if not args.no_submit:
        print("== submit allowed for this mock host only")
        subprocess.run(runner + ["--redo", "--submit", "--submit-ats", "other"], check=True)
    print((out / "jobs.results.csv").read_text())
    ok = check.check([], drafts=args.no_submit)
    httpd.shutdown()
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
