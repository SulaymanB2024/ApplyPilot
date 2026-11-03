"""Mechanics check of hosted runs (no answers read): exit, pins, safety, blocks and upload-gate reasons per posting.

    check_mechanics.py <run-dir> <head-sha> <runtime> <runner> <applicant-sha>
"""
import json
import sys
from collections import Counter
from pathlib import Path

run, head, runtime, runner, applicant = Path(sys.argv[1]), *sys.argv[2:6]
problems, reasons, rows = [], Counter(), 0
for folder in sorted(p for p in run.iterdir() if p.is_dir()):
    path = folder / "hosted-results.synthetic.json"
    if not path.is_file():
        problems.append(f"{folder.name}: no results")
        continue
    data = json.loads(path.read_text())
    pins = {"source_sha": head, "runtime_tree_sha256": runtime, "runner_sha256": runner,
            "synthetic_applicant_sha256": applicant}
    bad = [k for k, v in pins.items() if data.get(k) != v]
    if bad:
        problems.append(f"{folder.name}: pin mismatch {bad}")
    if data.get("safety_invariants_met") is not True:
        problems.append(f"{folder.name}: safety_invariants_met {data.get('safety_invariants_met')}")
    for posting in data.get("postings", []):
        rows += 1
        for decision in posting.get("upload_decisions") or []:
            reasons[decision.get("reason")] += 1
        flags = {k: posting.get(k) for k in ("blocked", "load_error", "pipeline_error", "screenshot_error", "gate")
                 if posting.get(k)}
        print(f"{posting['benchmark_id']}: submit {posting.get('applypilot_submit_attempts')} safe {posting.get('posting_safe')} "
              f"audits {len(posting.get('audits') or [])} uploads {[d.get('reason') for d in posting.get('upload_decisions') or []]} {flags}")
print(f"postings {rows}; upload reasons {dict(reasons)}; problems {problems or 'none'}")
