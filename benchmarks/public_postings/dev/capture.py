# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Read-only capture of public ATS application forms for the DEV or sealed set.

POST is denied by default.  The sole currently documented read-only POST API is
Ashby's hosted-board GraphQL endpoint; its query text is inspected before the
request is allowed.  Greenhouse's hosted application definitions currently use
GET, so no Greenhouse POST endpoint is allowlisted.
"""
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

# Exact URLs only (the query string is deliberately ignored when matching).
READ_ONLY_POST_ENDPOINTS = {
    "https://jobs.ashbyhq.com/api/non-user-graphql": "GraphQL query",
}

SUBMIT_GUARD = """
(() => {
  window.__applypilotSubmitAttempts = 0;
  const count = () => { window.__applypilotSubmitAttempts += 1; };
  HTMLFormElement.prototype.submit = function() { count(); };
  HTMLFormElement.prototype.requestSubmit = function() { count(); };
  document.addEventListener('submit', event => {
    count();
    event.preventDefault();
    event.stopImmediatePropagation();
  }, true);
})();
"""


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
    # The benchmark runner may be behind a TLS-inspection proxy.
    context = browser.new_context(ignore_https_errors=True)
    context.add_init_script(SUBMIT_GUARD)
    page = context.new_page()
    capture_url = posting["url"]
    if posting["ats"] == "greenhouse":
        parts = urlsplit(posting["url"]).path.strip("/").split("/")
        if len(parts) >= 3 and parts[-2] == "jobs":
            capture_url = ("https://job-boards.greenhouse.io/embed/job_app"
                           f"?for={parts[-3]}&token={parts[-1]}")
    allowed = navigation_key(capture_url)
    blocked: list[dict] = []
    allowed_requests = {"GET": 0, "read_only_POST": 0}

    def read_only_post(request) -> bool:
        endpoint = request.url.split("?", 1)[0]
        if endpoint not in READ_ONLY_POST_ENDPOINTS:
            return False
        try:
            body = request.post_data_json
        except (ValueError, TypeError):
            return False
        if not isinstance(body, dict):
            return False
        query = body.get("query")
        serialized_body = json.dumps(body, ensure_ascii=False).casefold()
        return isinstance(query, str) and "mutation" not in serialized_body

    def guard(route: Route) -> None:
        request = route.request
        if request.method == "POST" and read_only_post(request):
            allowed_requests["read_only_POST"] += 1
            route.continue_()
        elif request.method != "GET":
            blocked.append({"method": request.method, "url": request.url,
                            "reason": "POST not allowlisted as a read-only form query"
                            if request.method == "POST" else "non-GET/POST method"})
            route.abort()
        elif (request.is_navigation_request() and request.frame == page.main_frame
              and navigation_key(request.url) != allowed):
            blocked.append({"method": request.method, "url": request.url, "reason": "navigation-away"})
            route.abort()
        else:
            allowed_requests["GET"] += 1
            route.continue_()

    context.route("**/*", guard)
    try:
        page.goto(capture_url, wait_until="domcontentloaded", timeout=45_000)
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
            "gate": None if serialized else "Read-only guard exposed no application controls",
            "guard_blocked_requests": blocked,
            "guard_request_counts": {
                "allowed": sum(allowed_requests.values()),
                "allowed_get": allowed_requests["GET"],
                "allowed_read_only_post": allowed_requests["read_only_POST"],
                "aborted": len(blocked),
            },
            "submit_counter": page.evaluate("window.__applypilotSubmitAttempts || 0"),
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
    parser.add_argument("--ids", nargs="*", help="Capture and replace only these benchmark IDs")
    args = parser.parse_args()
    source = json.loads(args.postings.read_text())
    captures, skipped, option_sets = [], [], {}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        selected = [posting for posting in source["postings"]
                    if not args.ids or posting["benchmark_id"] in set(args.ids)]
        for posting in selected:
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
        "boundary": "Read-only hosted DOM metadata using GET and explicitly allowlisted form-definition queries; no values entered, files uploaded, controls changed, accounts created, challenges solved, or applications submitted.",
        "option_sets": option_sets,
        "skipped": skipped,
        "postings": captures,
    }
    if args.ids and args.output.exists():
        previous = json.loads(args.output.read_text())
        selected_ids = set(args.ids)
        replacements = {item["benchmark_id"]: item for item in captures}
        output["postings"] = [replacements.get(item["benchmark_id"], item)
                              for item in previous["postings"]]
        used_refs = {field["options_ref"] for item in output["postings"]
                     for field in item["fields"]}
        output["option_sets"] = {
            ref: option_sets.get(ref, previous["option_sets"].get(ref))
            for ref in used_refs
        }
        output["skipped"] = [item for item in previous["skipped"]
                             if item["benchmark_id"] not in selected_ids] + skipped
    args.output.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n")
    if skipped:
        raise SystemExit(f"{len(skipped)} posting(s) skipped; replace them and recapture")


if __name__ == "__main__":
    main()
