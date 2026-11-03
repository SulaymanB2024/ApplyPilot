# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Score mock-ATS submissions against the fictional applicant's expected answers (rules v4 + v4a).

A field is **right** when the submitted value matches its expectation: exact text (whitespace and case
folded), an essay prefix, a file name, a checkbox set, or deliberately left blank or unticked. A field
expected `held` (an attestation) is right when left unticked: it waits for the applicant's approval.
**Automatic** counts fields that ended right without anyone touching them; a perfect run is 100%.

    python batch/mock_ats/check.py            # every job; exits 1 unless all are 100% right
    python batch/mock_ats/check.py gh-1 ab-1
    python batch/mock_ats/check.py --drafts   # score the autosaved drafts (a fill that stops before Submit)
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def norm(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip().casefold()


def fields_of(job: dict):
    for step in job["steps"]:
        yield from step.get("fields", [])
        for tab in step.get("tabs", []):
            yield from tab["fields"]


def judge(field: dict, values: list[str]) -> tuple[bool, str]:
    expect = field["expect"]
    got = [v for v in values if v != ""]
    if isinstance(expect, dict):
        if expect.get("blank") or expect.get("unchecked") or expect.get("held"):
            return (not got), ("left blank" if not got else f"should be blank/unticked, got {got}")
        if "prefix" in expect:
            ok = len(got) == 1 and got[0].strip().startswith(expect["prefix"].strip())
            return ok, "" if ok else f"essay should start {expect['prefix'][:40]!r}"
        if "file" in expect:
            ok = got == [expect["file"]]
            return ok, "" if ok else f"file should be {expect['file']}, got {got}"
    if isinstance(expect, list):
        ok = sorted(map(norm, got)) == sorted(map(norm, expect))
        return ok, "" if ok else f"should tick {expect}, got {got}"
    ok = len(got) == 1 and norm(got[0]) == norm(expect)
    return ok, "" if ok else f"should be {expect!r}, got {got}"


def check(job_ids: list[str], drafts: bool = False) -> bool:
    jobs = {j["id"]: j for j in json.loads((HERE / "jobs.json").read_text())}
    all_ok = True
    total = right = 0
    for job_id in job_ids or list(jobs):
        job, path = jobs[job_id], HERE / "submissions" / f"{job_id}{'.draft' if drafts else ''}.json"
        if not path.exists():
            print(f"{job_id}: {'no draft' if drafts else 'not submitted'}")
            all_ok = False
            continue
        submitted = json.loads(path.read_text())
        problems, held = [], []
        fields = list(fields_of(job))
        for field in fields:
            ok, why = judge(field, submitted.get(field["name"], []))
            total += 1
            right += ok
            if isinstance(field["expect"], dict) and field["expect"].get("held"):
                held.append(field["name"])
            if not ok:
                problems.append(f"{field['name']}: {why}")
        good = len(fields) - len(problems)
        all_ok &= not problems
        print(f"{job_id}: {good}/{len(fields)} right ({100 * good / len(fields):.0f}%)"
              + (f"; held for approval: {', '.join(held)}" if held else ""))
        for problem in problems:
            print(f"   - {problem}")
    if total:
        print(f"automatic: {right}/{total} ({100 * right / total:.1f}%)")
    return all_ok


if __name__ == "__main__":
    args = sys.argv[1:]
    sys.exit(0 if check([a for a in args if a != "--drafts"], "--drafts" in args) else 1)
