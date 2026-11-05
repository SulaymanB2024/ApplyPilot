# SPDX-License-Identifier: AGPL-3.0-only
"""Record one offline-after-load preparation from the existing local inbox."""

import argparse
from collections import Counter
from contextlib import contextmanager
from dataclasses import replace
from datetime import UTC, datetime
import fcntl
import json
import os
import shutil
import time
from urllib.parse import parse_qs, urlsplit

from applypilot.autofill.submit_signature import ashby_read_only_request
from applypilot.platforms import PlatformMatch


def ashby_bootstrap_for(match: PlatformMatch, method: str, url: str, body: str | None) -> bool:
    """Allow only a public read of the current Ashby posting or its organization."""
    if match.platform_id != "ashby" or not ashby_read_only_request(method, url, body):
        return False
    payload = json.loads(body)
    params = parse_qs(urlsplit(url).query, keep_blank_values=True)
    if params and params != {"op": [payload["operationName"]]}:
        return False
    variables = payload["variables"]
    return (variables["organizationHostedJobsPageName"].casefold() == match.tenant
            and variables.get("jobPostingId", match.posting_id).casefold() == match.posting_id)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ats", choices=("greenhouse", "ashby", "lever"))
    args = parser.parse_args()
    os.environ["APPLYPILOT_NO_SUBMIT"] = "1"
    os.environ["PYTHON_KEYRING_BACKEND"] = "keyring.backends.fail.Keyring"
    os.environ.pop("APPLYPILOT_KEYCHAIN", None)
    os.umask(0o077)

    from playwright.sync_api import sync_playwright

    from applypilot import config
    from applypilot.autofill import AutofillEngine
    from applypilot.autopilot.runtime import _source_settings, build_runner
    from applypilot.copilot import FormAssistant
    from applypilot.platforms import resolve_platform

    if os.getloadavg()[0] > 2 * (os.cpu_count() or 1):
        raise SystemExit("Local load is above the browser admission limit.")
    if shutil.disk_usage(config.APP_DIR).free < 4 * 1024**3:
        raise SystemExit("Local free space is below the browser admission limit.")
    with (config.APP_DIR / "overnight.lock").open("rb") as lease:
        fcntl.flock(lease, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if _source_settings()["direct_ats"]:
            raise SystemExit("This cycle requires saved inbox discovery without board refresh.")
        runner = build_runner(prepare_only=True)
        choices = (
            (job, match)
            for job in runner.discover().postings
            if (match := resolve_platform(job.url))
            and match.platform_id in {"greenhouse", "ashby", "lever"}
            and (args.ats is None or match.platform_id == args.ats)
            and runner.score(job)
            and not runner._seen(job)
        )
        selected = next(choices, None)
        if selected is None:
            raise SystemExit("No unseen eligible posting in the saved inbox.")
        job, match = selected
        destination = config.APP_DIR / "local-preparation-traces" / datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
        destination.mkdir(parents=True)
        metrics = {"ats": match.platform_id, "mode": "prepare_only", "blocked_requests": 0,
                   "ashby_bootstrap_reads": 0, "offline": False}

        class RecordedAssistant(FormAssistant):
            def run(self, page, profile, context, **kwargs):
                # Keep the reviewed documents in the plan while holding every file action.
                kwargs["settings"] = replace(kwargs["settings"], allow_file_uploads=False)
                output = super().run(page, profile, context, **kwargs)
                plan = output.get("plan", {})
                metrics["planned_material_kinds"] = sorted(plan.get("documents", {}))
                metrics["required_unresolved"] = len(plan.get("required_unresolved", []))
                metrics["actions"] = dict(Counter(action["status"] for action in output["actions"]))
                return output

        @contextmanager
        def recorded_browser():
            with sync_playwright() as pw:
                browser = pw.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
                context = browser.new_context(service_workers="block")
                context.route_web_socket("**/*", lambda socket: socket.close())
                page = context.new_page()
                frozen = False

                def route_request(route):
                    request = route.request
                    if not frozen:
                        if (request.method == "GET" and urlsplit(request.url).scheme == "https"
                                and (not request.is_navigation_request() or match.same_application(request.url))):
                            route.continue_()
                            return
                        if (request.method == "POST" and not request.is_navigation_request()
                                and ashby_bootstrap_for(match, request.method, request.url, request.post_data)):
                            metrics["ashby_bootstrap_reads"] += 1
                            route.continue_()
                            return
                    metrics["blocked_requests"] += 1
                    route.abort()

                context.route("**/*", route_request)
                context.tracing.start(screenshots=True, snapshots=False, sources=False)
                native_goto = page.goto

                def load_once(url, **_kwargs):
                    nonlocal frozen
                    if url != job.url or frozen:
                        raise ValueError("local preparation requires the exact saved posting")
                    started = time.monotonic()
                    try:
                        response = native_goto(url, wait_until="load", timeout=20_000)
                        if response and response.ok and match.platform_id == "ashby" and match.same_application(page.url):
                            engine = AutofillEngine(page)
                            deadline = time.monotonic() + 8
                            while time.monotonic() < deadline and match.same_application(page.url):
                                fields = engine.discover()
                                if engine.discovery_gates or any(
                                    field.frame_index == 0 and field.tag == "input"
                                    and (field.control_type == "email" or field.label.strip(" *:").casefold() == "email")
                                    for field in fields
                                ):
                                    break
                                page.wait_for_timeout(150)
                    finally:
                        frozen = True
                        context.set_offline(True)
                        metrics["load_ms"] = round(1000 * (time.monotonic() - started))
                    metrics["http_status"] = response.status if response else None
                    if not response or not response.ok or not match.same_application(page.url):
                        raise RuntimeError("local preparation did not load the saved posting")
                    metrics["offline"] = page.evaluate("""async () => {
                      if (navigator.onLine) return false;
                      try { await fetch('/__applypilot_offline_check__', {cache: 'no-store'}); return false; }
                      catch (_) { return true; }
                    }""")
                    if not metrics["offline"]:
                        raise RuntimeError("local preparation could not establish the exact offline page")
                    return response

                page.goto = load_once
                try:
                    yield page
                finally:
                    try:
                        context.tracing.stop(path=destination / "browser-trace.zip")
                    finally:
                        context.close()
                        browser.close()

        runner.discover = lambda: [job]
        runner.browser_context = recorded_browser
        runner.assistant = RecordedAssistant(settings=runner.settings.model_copy(update={"tailor_resume": False}),
                                             answer_bank=runner.assistant.answer_bank)
        runner.retries, runner.job_timeout_seconds = 0, 75
        started = time.monotonic()
        try:
            summary = runner.run()
            metrics["counts"] = dict(summary.counts)
            if summary.jobs:
                result = summary.jobs[0]
                metrics.update(status=result.status, reason=result.reason, verified_fields=result.verified_fields,
                               in_review_queue=bool(result.review_candidate_id))
        except Exception as exc:
            metrics.update(status="error", reason=type(exc).__name__)
        finally:
            metrics["duration_ms"] = round(1000 * (time.monotonic() - started))
            metrics["recording"] = (destination / "browser-trace.zip").is_file()
            (destination / "telemetry.json").write_text(json.dumps(metrics, indent=2) + "\n")
            print(json.dumps(metrics))
            print(destination)
        if not (metrics.get("in_review_queue") and metrics["recording"] and metrics["offline"]):
            raise SystemExit(1)


if __name__ == "__main__":
    main()
