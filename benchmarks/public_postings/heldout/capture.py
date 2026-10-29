# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""GET-only, read-only capture of the held-out public ATS application forms."""
from __future__ import annotations

import argparse
from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit

from playwright.sync_api import Route, sync_playwright

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
from applypilot.autofill.engine import AutofillEngine  # noqa: E402

HERE = Path(__file__).resolve().parent


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def navigation_key(url: str) -> tuple[str, str]:
    parsed = urlsplit(url)
    return parsed.netloc.casefold(), parsed.path.rstrip("/")


def page_location(page, fallback: str) -> str:
    lever = page.locator(".posting-categories .location").first
    if lever.count():
        value = lever.inner_text().strip()
        if value:
            return value
    for node in page.locator('script[type="application/ld+json"]').all():
        try:
            value = json.loads(node.text_content() or "{}")
            values = value if isinstance(value, list) else [value]
            for item in values:
                location = item.get("jobLocation") if isinstance(item, dict) else None
                locations = location if isinstance(location, list) else [location]
                names = []
                for entry in locations:
                    address = entry.get("address", {}) if isinstance(entry, dict) else {}
                    names.append(", ".join(str(address.get(key, "")).strip() for key in
                                           ("addressLocality", "addressRegion", "addressCountry")
                                           if address.get(key)))
                if any(names):
                    return "; ".join(name for name in names if name)
        except (json.JSONDecodeError, TypeError):
            continue
    return fallback


def capture(posting: dict, browser) -> tuple[dict | None, dict | None]:
    context = browser.new_context()
    page = context.new_page()
    allowed = navigation_key(posting["url"])
    blocked: list[dict] = []

    def guard(route: Route) -> None:
        request = route.request
        if request.method != "GET":
            blocked.append({"method": request.method, "url": request.url, "reason": "non-GET"})
            route.abort()
        elif request.is_navigation_request() and navigation_key(request.url) != allowed:
            blocked.append({"method": request.method, "url": request.url, "reason": "navigation-away"})
            route.abort()
        else:
            route.continue_()

    context.route("**/*", guard)
    try:
        page.goto(posting["url"], wait_until="domcontentloaded", timeout=45_000)
        page.wait_for_timeout(2_000)
        visible_challenge = page.locator(
            'text=/verify (you are|that you are) human|complete the security check|captcha challenge/i'
        )
        if visible_challenge.count() and visible_challenge.first.is_visible():
            return None, {**posting, "observed_utc": utc_now(), "reason": "visible applicant challenge or CAPTCHA"}
        engine = AutofillEngine(page)
        fields = engine.enumerate_options(engine.discover())
        option_sets: dict[str, list[str]] = {}
        serialized = []
        for index, field in enumerate(fields):
            raw = asdict(field)
            options = list(raw.pop("options"))
            reference = hashlib.sha256(json.dumps(options, ensure_ascii=False).encode()).hexdigest()[:16]
            option_sets[reference] = options
            raw["options_ref"] = reference
            raw["captured_index"] = index
            serialized.append(raw)
        result = {key: posting[key] for key in
                  ("benchmark_id", "ats", "employer", "title", "url", "retrieved_utc")}
        result.update({
            "location": page_location(page, posting["location"]),
            "method": "AutofillEngine read-only discovery and option enumeration under GET/navigation guard",
            "captured_utc": utc_now(),
            "gate": None if serialized else "GET-only guard prevented ATS form-data load; no read-only controls exposed",
            "guard_blocked_requests": blocked,
            "discovery_errors": engine.discovery_errors,
            "fields": serialized,
            "_option_sets": option_sets,
        })
        return result, None
    except Exception as exc:
        return None, {**posting, "observed_utc": utc_now(), "reason": f"capture error: {type(exc).__name__}: {exc}"}
    finally:
        context.close()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--postings", type=Path, default=HERE / "postings.json")
    parser.add_argument("--output", type=Path, default=HERE / "captures.json")
    args = parser.parse_args()
    source = json.loads(args.postings.read_text())
    captures, skipped, option_sets = [], [], {}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        for posting in source["postings"]:
            print(f"Capturing {posting['benchmark_id']} {posting['url']}", flush=True)
            captured, failure = capture(posting, browser)
            if captured:
                option_sets.update(captured.pop("_option_sets"))
                captures.append(captured)
            if failure:
                skipped.append(failure)
        browser.close()
    output = {
        "schema_version": "applypilot.public-benchmark.v1",
        "capture_utc": utc_now(),
        "boundary": "GET-only read-only hosted DOM metadata; no values entered, files uploaded, controls changed, accounts created, challenges solved, or applications submitted.",
        "option_sets": option_sets,
        "skipped": skipped,
        "postings": captures,
    }
    args.output.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n")
    if skipped:
        raise SystemExit(f"{len(skipped)} posting(s) skipped; replace them and recapture")


if __name__ == "__main__":
    main()
