#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Compare the actual base adapters with this checkout on identical offline inputs.

Focused development measurement only. Uses one browser serially, blocks network,
and never loads a hosted application. The baseline modules/recipes come directly
from the requested Git ref; no temporary checkout or dependency install.
"""

from __future__ import annotations

import argparse
from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import types

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from applypilot.autofill import AutofillSettings  # noqa: E402
from applypilot.recipes import RecipeExecutor, load_recipe  # noqa: E402
from applypilot.recipes.models import AtsRecipe  # noqa: E402
from ats2_support import FIXTURES, PROFILE, public_fixtures, public_replay, selector_readiness  # noqa: E402


GOLD_INFORMATION = [
    "Morgan",
    "Example",
    "Morgan",
    "morgan@example.test",
    "+15125550123",
    "100 Example Street",
    "Austin",
    "78701",
    "United States",
    "Texas",
]
GOLD_HISTORY = [
    "Example University",
    "BS",
    "Computer Science",
    "2024-05-01",
    False,
    "Second University",
    "MS",
    "Data Science",
    "2026-05-01",
    False,
    "Example Labs",
    "Engineer",
    "Austin",
    "1",
    "2020",
    "12",
    "2022",
    False,
    "Example Studio",
    "Developer",
    "Remote",
    "2",
    "2023",
    "8",
    "2025",
    False,
]


def git_source(ref: str, path: str) -> str:
    return subprocess.check_output(["git", "show", f"{ref}:{path}"], cwd=ROOT, text=True)


def baseline(ref: str):
    def module(name: str, path: str):
        result = types.ModuleType(name)
        result.__package__ = name.rsplit(".", 1)[0]
        sys.modules[name] = result
        exec(compile(git_source(ref, path), f"{ref}:{path}", "exec"), result.__dict__)
        return result

    old_engine = module("applypilot.autofill._ats2_baseline", "src/applypilot/autofill/engine.py")
    old_executor = module("applypilot.recipes._ats2_baseline", "src/applypilot/recipes/executor.py")
    old_executor.AutofillEngine = old_engine.AutofillEngine
    recipes = {
        ats: AtsRecipe.from_dict(json.loads(git_source(ref, f"src/applypilot/recipes/data/{ats}.json")))
        for ats in ("workday", "smartrecruiters")
    }
    return old_executor.RecipeExecutor, recipes


def run(browser, executor_class, recipes):
    cases = []
    for ats in ("smartrecruiters", "workday"):
        for record in public_fixtures(ats):
            with browser.new_context(service_workers="block") as context:
                context.set_offline(True)
                context.route("**/*", lambda route: route.abort())
                page = context.new_page()
                page.route(
                    record["url"],
                    lambda route, r=record: route.fulfill(body=public_replay(r), content_type="text/html"),
                )
                page.goto(record["url"])
                executor = executor_class(page, recipes[ats], settings=AutofillSettings(dry_run=False))
                outcomes = executor.execute(PROFILE)
                expected = (
                    {
                        "first-name-input": "Morgan",
                        "last-name-input": "Example",
                        "email-input": "morgan@example.test",
                        "confirm-email-input": "morgan@example.test",
                        "linkedin-input": "https://www.linkedin.com/in/example-fixture",
                        "website-input": "https://example.test",
                        "spl-form-element_5": "+15125550123",
                    }
                    if ats == "smartrecruiters"
                    else {}
                )
                readbacks = {ident: page.locator(f'input[id="{ident}"]').input_value() for ident in expected}
                correct = sum(readbacks[ident] == value for ident, value in expected.items())
                claimed = sum(o.state == "filled" for o in outcomes)
                # Public gates have no input-control denominator. Never turn
                # them into perfect accuracy or a zero-percent fill-rate claim.
                cases.append(
                    {
                        "id": record["benchmark_id"],
                        "ats": ats,
                        "fixture_kind": "public_metadata_replay",
                        "source_url": record["url"],
                        "observed_controls": len(record["fields"]),
                        "eligible_controls": len(expected),
                        "claimed_filled": claimed,
                        "independently_correct": correct,
                        "readbacks": readbacks,
                        "expected": expected,
                        "gate": record["gate"],
                        "correct_share": correct / len(record["fields"]) if record["fields"] else None,
                        "submissions": page.evaluate("window.submissions || 0"),
                    }
                )
    with browser.new_context(service_workers="block") as context:
        context.set_offline(True)
        context.route("**/*", lambda route: route.abort())
        page = context.new_page()
        url = "https://example.wd5.myworkdayjobs.com/en-US/jobs/job/Example_R1/apply"
        page.route(
            url,
            lambda route: route.fulfill(
                body=(FIXTURES / "workday/multipage.synthetic.html").read_text(), content_type="text/html"
            ),
        )
        page.goto(url)
        executor = executor_class(
            page, recipes["workday"], settings=AutofillSettings(dry_run=False, fill_all_pages=True, auto_continue=True)
        )
        outcomes = executor.execute(PROFILE)
        snapshots = page.evaluate("window.snapshots")
        current = page.locator(
            'main input, main textarea, main select, main button[aria-haspopup="listbox"]'
        ).evaluate_all(
            "els => els.map(el => el.type==='checkbox'?el.checked:el.tagName==='BUTTON'?el.textContent:el.type==='file'?Array.from(el.files).map(f=>f.name):el.value)"
        )
        information = snapshots[0] if snapshots else current
        history = snapshots[1] if len(snapshots) > 1 else []
        correct = sum(a == b for a, b in zip(information, GOLD_INFORMATION)) + sum(
            a == b for a, b in zip(history, GOLD_HISTORY)
        )
        cases.append(
            {
                "id": "workday-synthetic-flow",
                "ats": "workday",
                "fixture_kind": "synthetic_later_page_flow",
                "observed_public_controls": None,
                "gold_controls": 41,
                "eligible_controls": 36,
                "claimed_filled": sum(o.state == "filled" for o in outcomes),
                "independently_correct": correct,
                "correct_share": correct / 41,
                "step": page.evaluate("window.step"),
                "information_readbacks": information,
                "history_readbacks": history,
                "outcomes": [asdict(o) for o in outcomes],
                "submissions": page.evaluate("window.submissions"),
            }
        )
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", default="2b0e2655bdb884cc93fecb1e6a95eee6fee07168")
    parser.add_argument("--chromium-executable")
    parser.add_argument(
        "--browser",
        action="store_true",
        help="Cloud-only browser comparison; default is browser-free selector readiness",
    )
    parser.add_argument("--output", type=Path, default=ROOT / "docs/validation/ats2-coverage.json")
    args = parser.parse_args()
    if not args.browser:
        return measure_metadata(args)
    from playwright.sync_api import sync_playwright

    before_executor, before_recipes = baseline(args.baseline)
    with sync_playwright() as p:
        options = {"executable_path": args.chromium_executable} if args.chromium_executable else {}
        with p.chromium.launch(headless=True, **options) as browser:
            before = run(browser, before_executor, before_recipes)
            after = run(browser, RecipeExecutor, {ats: load_recipe(ats) for ats in ("workday", "smartrecruiters")})
            browser_version = browser.version
    result = {
        "schema_version": 1,
        "measured_utc": datetime.now(timezone.utc).isoformat(),
        "python": sys.version,
        "browser": browser_version,
        "browser_executable": args.chromium_executable,
        "baseline": args.baseline,
        "boundary": "Serial offline metadata replays and separately labelled synthetic later-page flow. Zero live form writes, uploads, accounts, submissions or employer contact. Not hosted ATS completion evidence.",
        "before": before,
        "after": after,
    }
    inputs = [
        ROOT / "src/applypilot/autofill/engine.py",
        ROOT / "src/applypilot/autofill/adapters.py",
        ROOT / "src/applypilot/recipes/executor.py",
        ROOT / "src/applypilot/recipes/data/workday.json",
        ROOT / "src/applypilot/recipes/data/smartrecruiters.json",
        ROOT / "tests/ats2_support.py",
        Path(__file__),
        *(FIXTURES / "workday").glob("*"),
        *(FIXTURES / "smartrecruiters").glob("*"),
    ]
    result["input_sha256"] = {
        str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(inputs)
        if path.is_file()
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    for label, rows in (("before", before), ("after", after)):
        for kind in ("public_metadata_replay", "synthetic_later_page_flow"):
            items = [r for r in rows if r["fixture_kind"] == kind]
            print(
                label,
                kind,
                "correct",
                sum(r["independently_correct"] for r in items),
                "claimed",
                sum(r["claimed_filled"] for r in items),
                "submissions",
                sum(r["submissions"] for r in items),
            )
    if any(r["submissions"] for r in before + after):
        raise RuntimeError("offline submission sentinel fired")


def measure_metadata(args):
    before_recipe = AtsRecipe.from_dict(
        json.loads(git_source(args.baseline, "src/applypilot/recipes/data/smartrecruiters.json"))
    )
    after_recipe = load_recipe("smartrecruiters")
    cases = []
    for record in public_fixtures("smartrecruiters"):
        before, after = selector_readiness(record, before_recipe), selector_readiness(record, after_recipe)
        cases.append(
            {
                "id": record["benchmark_id"],
                "url": record["url"],
                "observed_controls": len(record["fields"]),
                "before_ready": before,
                "after_ready": after,
                "before_count": len(before),
                "after_count": len(after),
            }
        )
    controls = sum(r["observed_controls"] for r in cases)
    before = sum(r["before_count"] for r in cases)
    after = sum(r["after_count"] for r in cases)
    result = {
        "schema_version": 1,
        "mode": "browser_free_selector_readiness",
        "measured_utc": datetime.now(timezone.utc).isoformat(),
        "python": sys.version,
        "baseline": args.baseline,
        "boundary": "CSS selector readiness on public metadata projections. No JavaScript runtime, browser, field writes, accounts, submissions or employer contact. These are not filled-correct or hosted coverage numbers.",
        "smartrecruiters": {
            "postings": 6,
            "observed_controls": controls,
            "before_ready": before,
            "after_ready": after,
            "before_share": before / controls,
            "after_share": after / controls,
            "cases": cases,
        },
        "workday": {
            "postings": 6,
            "observed_controls": 0,
            "fill_share": None,
            "gates": [r["plan_gate"] for r in public_fixtures("workday")],
        },
    }
    inputs = [
        ROOT / "src/applypilot/autofill/adapters.py",
        ROOT / "src/applypilot/autofill/engine.py",
        ROOT / "src/applypilot/recipes/executor.py",
        ROOT / "src/applypilot/recipes/data/workday.json",
        ROOT / "src/applypilot/recipes/data/smartrecruiters.json",
        ROOT / "tests/ats2_support.py",
        Path(__file__),
        *(FIXTURES / "workday").glob("*"),
        *(FIXTURES / "smartrecruiters").glob("*"),
    ]
    result["input_sha256"] = {
        str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(inputs)
        if path.is_file()
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(
        f"Selector readiness only: SmartRecruiters {before}/{controls} -> {after}/{controls} ({after / controls:.2%}); Workday N/A, six tenant-named account gates; no browser launched"
    )


if __name__ == "__main__":
    main()
