# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Executed browser regressions for the non-submitting hosted benchmark boundary."""
from __future__ import annotations

import importlib.util
import json
import ssl
import subprocess
import sys
import threading
from copy import deepcopy
from html import escape
from dataclasses import replace
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from types import SimpleNamespace

import pytest
from playwright.sync_api import Error, sync_playwright

ROOT = Path(__file__).parents[1]
STOPPED_SCHEDULER = ROOT / "tests" / "fixtures" / "forms" / "replaced_animation_scheduler.html"
BENCHMARK = ROOT / "benchmarks/public_postings"
sys.path.insert(0, str(BENCHMARK))
SPEC = importlib.util.spec_from_file_location("run_hosted", BENCHMARK / "run_hosted.py")
assert SPEC and SPEC.loader
run_hosted = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(run_hosted)


@pytest.fixture
def browser():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
        yield browser
        browser.close()


def test_audit_reads_current_dom_with_same_engine(browser) -> None:
    context = browser.new_context()
    page = context.new_page()
    page.set_content('<label for="phone">Phone</label><input id="phone" type="tel">')
    engine = run_hosted.AutofillEngine(page, run_hosted.AutofillSettings(dry_run=False))
    field = engine.discover()[0]
    claim = engine._write(field, "+14155550139")
    assert claim.status == run_hosted.FieldStatus.FILLED

    page.locator("#phone").fill("")
    audit = run_hosted.audit_claims(engine, [claim])[0]

    assert audit["initial_observed"] == "+14155550139"
    assert audit["final_readback"]["value"] == ""
    assert audit["final_verified"] is False
    assert audit["correct"] is False
    context.close()


def test_unscored_native_audit_keeps_the_readback_without_a_key(browser, monkeypatch) -> None:
    page = browser.new_page()
    page.set_content('<label for="name">First name</label><input id="name">')
    engine = run_hosted.AutofillEngine(page, run_hosted.AutofillSettings(dry_run=False))
    claim = engine._write(engine.discover()[0], "Morgan")
    monkeypatch.setattr(run_hosted, "allowed", lambda field: pytest.fail("unscored read accessed a public key"))

    audit = run_hosted.audit_claims(engine, [claim], scored=False)[0]

    assert audit["final_verified"] is True
    assert audit["final_readback"]["value"] == "Morgan"
    assert audit["correct"] is None
    stats = run_hosted.summarize([{"observed_controls": 2, "proposed_ready": 1, "attempted": 1,
                                  "failed_attempts": 0, "claimed_filled": 1, "needs_review": 1, "not_attempted": 1,
                                  "gate": None, "timing_ms": {"total": 1}, "audits": [audit]}], scored=False)
    assert stats["native_final_verified"] == 1
    assert stats["filled_correctness"] is None
    assert stats["verified_coverage"] == 0.5
    page.close()


def test_tuning_audit_reads_closed_ashby_input_only_with_product_selection_proof(browser, monkeypatch):
    url = "https://jobs.ashbyhq.com/fixture/00000000-0000-4000-8000-000000000001/application"
    html = """<!doctype html><link rel="icon" href="data:,">
      <label for="source">How did you hear about us?</label>
      <input id="source" type="text" class="ashby-application-form-input-autocomplete"
        role="combobox" aria-autocomplete="list" aria-expanded="false" value="Job board">"""
    context = browser.new_context(service_workers="block")
    context.route_web_socket("**/*", lambda socket: socket.close())
    context.route("**/*", lambda route: route.fulfill(
        status=200, content_type="text/html", body=html,
    ) if route.request.method == "GET" and route.request.url == url else route.abort())
    page = context.new_page()
    page.goto(url)
    context.set_offline(True)
    engine = run_hosted.AutofillEngine(page)
    field, = engine.discover()
    claim = SimpleNamespace(field=field, expected="Job board", observed="Job board")
    held, = run_hosted.audit_claims(engine, [claim])
    assert held["final_verified"] is False

    monkeypatch.setattr(engine, "verify", lambda *_args, **_kwargs: SimpleNamespace(
        status=run_hosted.FieldStatus.FILLED, observed="Job board", reason="verified_current_readback",
    ))
    monkeypatch.setattr(run_hosted, "allowed", lambda _field: ["Job board"])
    verified, = run_hosted.audit_claims(engine, [claim])
    assert verified["final_verified"] is True and verified["correct"] is True
    page.locator("#source").evaluate("el => el.setAttribute('aria-expanded', 'true')")
    reopened, = run_hosted.audit_claims(engine, [claim])
    assert reopened["final_verified"] is False
    context.close()


def test_custom_transfer_does_not_describe_a_shard_as_the_full_corpus(tmp_path) -> None:
    folder = tmp_path / "in"
    folder.mkdir()
    output = tmp_path / "out"
    pins = {key: "0" * 64 for key in ("source_sha", "runtime_tree_sha256", "runner_sha256", "capture_sha256",
                                       "synthetic_applicant_sha256")}
    results = {**pins, "benchmark_set": "custom", "expectations_sha256": None,
               "postings": [{"benchmark_id": "invented"}], "tracker_drafts": 1,
               "tracker_submission_snapshots": 0, "totals": {}, "by_ats": {},
               "safety_invariants_met": True, "target_90_percent_filled_correctness_met": None}
    values = {
        "hosted-results.synthetic.json": results,
        "hosted-approval-queue.synthetic.json": {"jobs": [{"submission_authorized": False}]},
        "hosted-screenshots.base64.json": {"screenshots": []},
    }
    for name, value in values.items():
        (folder / name).write_text(json.dumps(value))
    command = [sys.executable, str(BENCHMARK / "package_hosted.py"), "--input-dir", str(folder),
               "--output-dir", str(output), "--expected-postings", "1"]

    missing = subprocess.run(command, capture_output=True, text=True)
    assert missing.returncode != 0 and "exact enclosing corpus count" in missing.stderr
    subprocess.run([*command, "--custom-corpus-postings", "2"], check=True, capture_output=True)
    manifest = json.loads((output / "hosted-evidence.manifest.json").read_text())
    assert manifest["full_corpus"] is False
    assert manifest["target_met"] is None


def test_custom_entrypoint_rejects_missing_pins_before_opening_forms(tmp_path) -> None:
    result = subprocess.run([sys.executable, str(BENCHMARK / "run_hosted.py"), "--set", "custom",
                             "--expectations", "none", "--output-dir", str(tmp_path / "out")],
                            capture_output=True, text=True)
    expected = "explicit corpus, applicant and runtime pins" if sys.platform == "linux" else "personal Codex Cloud"
    assert result.returncode == 2 and expected in result.stderr
    assert not (tmp_path / "out").exists()


def test_audit_uses_guarded_native_render_once_when_application_scheduler_stops(browser) -> None:
    context = browser.new_context()
    context.add_init_script(run_hosted.GUARD_SCRIPT)
    page = context.new_page()
    page.goto(STOPPED_SCHEDULER.as_uri())
    engine = run_hosted.AutofillEngine(page, run_hosted.AutofillSettings(dry_run=False))
    field = engine.discover()[0]
    claim = engine._write(field, "Morgan Example")
    assert claim.status == run_hosted.FieldStatus.FILLED
    calls = 0
    original = engine._await_native_render

    def counted(frame):
        nonlocal calls
        calls += 1
        return original(frame)

    engine._await_native_render = counted
    audits = run_hosted.audit_claims(engine, [claim, claim])

    assert calls == 1
    assert all(audit["correct"] and audit["final_verified"] for audit in audits)
    context.close()


def test_guard_aggregates_child_frame_and_marks_detach_incomplete(browser) -> None:
    context = browser.new_context()
    context.add_init_script(run_hosted.GUARD_SCRIPT)
    page = context.new_page()
    page.set_content('<form id="top"></form><iframe srcdoc="<form id=child></form>"></iframe>')
    child = page.frames[1]
    run_hosted.ensure_guard_frames(page)
    page.eval_on_selector("#top", "f => { f.submit(); f.requestSubmit(); }")
    child.eval_on_selector("#child", "f => { f.submit(); f.requestSubmit(); f.dispatchEvent(new Event('submit', {bubbles:true,cancelable:true})); }")

    detached: list[str] = []
    snapshot = run_hosted.guard_snapshot(page, detached)
    assert snapshot["complete"] is True
    assert snapshot["counts"] == {"submitCalls": 2, "requestSubmitCalls": 2, "submitEvents": 1}
    assert snapshot["attempts"] == 5

    stored = deepcopy(snapshot)
    page.locator("iframe").evaluate("element => element.remove()")
    run_hosted.record_detached_frame(child, True, detached)
    assert run_hosted.guard_snapshot(page, detached)["complete"] is False
    context.close()
    assert stored["complete"] is True and stored["attempts"] == 5


@pytest.mark.parametrize("replacement", ["", "different-city"])
def test_audit_rechecks_location_binding_in_final_readback(browser, replacement: str) -> None:
    page = browser.new_page()
    page.set_content('''<label for="location">Current location</label><div>
      <input data-qa="location-input" id="location"><input type="hidden" name="selectedLocation">
      <div class="dropdown-results"><div id="choice">San Francisco, California, United States</div></div></div>
      <script>document.querySelector('#choice').onclick=()=>{
        document.querySelector('#location').value=document.querySelector('#choice').textContent;
        document.querySelector('[name=selectedLocation]').value='synthetic-city';
      };</script>''')
    class BindingDriftEngine(run_hosted.AutofillEngine):
        def verify(self, field, expected, **kwargs):
            result = super().verify(field, expected, **kwargs)
            page.locator('[name=selectedLocation]').evaluate('(element, value) => element.value = value', replacement)
            return result
    engine = BindingDriftEngine(page, run_hosted.AutofillSettings(dry_run=False))
    field = engine.discover()[0]
    claim = engine._write(field, "San Francisco, California, United States")
    assert claim.status == run_hosted.FieldStatus.FILLED

    audit = run_hosted.audit_claims(engine, [claim])[0]

    assert audit["final_readback"]["value"] == claim.expected
    assert audit["final_verified"] is False and audit["correct"] is False
    page.close()


def test_offline_canary_requires_observed_failed_request(browser) -> None:
    context = browser.new_context(service_workers="block")
    context.route_web_socket("**/*", lambda socket: socket.close())
    page = context.new_page()
    page.set_content("<p>offline fixture</p>")
    failures: list[str] = []
    context.on("requestfailed", lambda request: failures.append(request.url))
    context.route("**/*", lambda route: route.abort())
    context.set_offline(True)
    url = "http://127.0.0.1:9/__applypilot_offline_canary__?secret=not-retained"

    with page.expect_event("requestfailed", predicate=lambda request: request.url == url):
        evaluated_failure = page.evaluate(
            "async url => { try { await fetch(url); return false; } catch (error) { return error instanceof TypeError; } }",
            url,
        )

    assert evaluated_failure is True
    assert failures == [url]
    sanitized = {"origin_path": run_hosted.origin_path(url)}
    context.close()
    assert sanitized == {"origin_path": "http://127.0.0.1:9/__applypilot_offline_canary__"}


def test_guard_locally_fulfills_blocked_child_navigation_without_losing_instrumentation(browser) -> None:
    context = browser.new_context(service_workers="block")
    context.add_init_script(run_hosted.GUARD_SCRIPT)
    page = context.new_page()
    page.set_content('<iframe srcdoc="<form id=child></form>"></iframe>')
    child = page.frames[1]
    child.locator("#child").wait_for(state="attached")
    run_hosted.ensure_guard_frames(page)
    detached: list[str] = []
    navigated: list[str] = []
    fulfilled: list[object] = []
    page.on("framedetached", lambda frame: run_hosted.record_detached_frame(frame, True, detached))
    page.on("framenavigated", lambda frame: run_hosted.record_navigated_frame(frame, True, navigated))
    policy = run_hosted.TypeaheadGuardPolicy(on_fulfilled_no_content=fulfilled.append)
    context.route("**/*", policy.handle)
    context.set_offline(True)

    child.evaluate("location.href = 'https://blocked.invalid/widget'")
    page.wait_for_timeout(250)
    child.eval_on_selector("#child", "form => form.requestSubmit()")
    snapshot = run_hosted.guard_snapshot(page, detached, navigated)

    assert len(fulfilled) == 1
    assert detached == [] and navigated == []
    assert snapshot["complete"] is True
    assert snapshot["counts"]["requestSubmitCalls"] == 1 and snapshot["attempts"] == 1
    context.close()


def test_guard_still_aborts_main_navigation_and_non_navigation_post(browser) -> None:
    context = browser.new_context(service_workers="block")
    page = context.new_page()
    page.set_content("<p>fixture</p>")
    failed: list[tuple[str, str]] = []
    context.on("requestfailed", lambda request: failed.append((request.method, request.url)))
    policy = run_hosted.TypeaheadGuardPolicy()
    context.route("**/*", policy.handle)
    context.set_offline(True)

    assert page.evaluate("async () => { try { await fetch('https://blocked.invalid/post', {method: 'POST', body: 'x'}); return false; } catch (_) { return true; } }") is True
    with pytest.raises(Error):
        page.goto("https://blocked.invalid/away", wait_until="domcontentloaded")

    assert ("GET", "https://blocked.invalid/away") in failed
    assert ("POST", "https://blocked.invalid/post") in failed
    context.close()


def test_clean_network_distinguishes_local_fulfillment_from_real_response() -> None:
    base = {"method": "GET", "origin_path": "https://blocked.invalid/widget", "query_sha256": "hash",
            "response": True, "failed": False}
    assert run_hosted.clean_network_ledger({1: {**base, "guard_fulfilled_no_content": True}}, set()) is True
    assert run_hosted.clean_network_ledger({1: base}, set()) is False


def test_guard_marks_same_frame_document_replacement_incomplete(browser) -> None:
    context = browser.new_context()
    context.add_init_script(run_hosted.GUARD_SCRIPT)
    page = context.new_page()
    page.set_content('<iframe srcdoc="<form id=original></form>"></iframe>')
    child = page.frames[1]
    child.locator("#original").wait_for(state="attached")
    run_hosted.ensure_guard_frames(page)
    detached: list[str] = []
    navigated: list[str] = []
    page.on("framedetached", lambda frame: run_hosted.record_detached_frame(frame, True, detached))
    page.on("framenavigated", lambda frame: run_hosted.record_navigated_frame(frame, True, navigated))
    child.eval_on_selector("#original", "form => form.submit()")
    assert run_hosted.guard_snapshot(page, detached, navigated)["attempts"] == 1

    page.locator("iframe").evaluate("element => element.srcdoc = '<form id=replacement></form>'")
    child.locator("#replacement").wait_for(state="attached")
    run_hosted.ensure_guard_frames(page)
    snapshot = run_hosted.guard_snapshot(page, detached, navigated)

    assert page.frames[1] is child and detached == []
    assert navigated and snapshot["navigated_after_guard"] == navigated
    assert snapshot["complete"] is False and snapshot["attempts"] is None
    navigated.append("later:change")
    assert "later:change" not in snapshot["navigated_after_guard"]
    context.close()


def test_native_preflight_transition_settles_before_counter_window(browser) -> None:
    context = browser.new_context()
    context.add_init_script(run_hosted.GUARD_SCRIPT)
    page = context.new_page()
    page.set_content('<iframe srcdoc="<form id=first></form>"></iframe>')
    diagnostics: list[dict[str, object]] = []
    page.on("framenavigated", lambda frame: diagnostics.append(
        {"event": "navigated", "origin_path": run_hosted.origin_path(frame.url)}))
    page.locator("iframe").evaluate("element => element.srcdoc = '<form id=stable></form>'")
    page.frames[1].locator("#stable").wait_for(state="attached")

    readiness = run_hosted.await_preflight_readiness(page, diagnostics, timeout_ms=2_000, stable_ms=250)

    assert readiness["ready"] is True
    assert readiness["diagnostics"]
    assert all(all(value == 0 for value in frame["counters"].values()) for frame in readiness["baseline"])
    context.close()


def test_transition_after_preflight_baseline_remains_incomplete(browser) -> None:
    context = browser.new_context()
    context.add_init_script(run_hosted.GUARD_SCRIPT)
    page = context.new_page()
    page.set_content('<iframe srcdoc="<form id=stable></form>"></iframe>')
    readiness = run_hosted.await_preflight_readiness(page, [], timeout_ms=2_000, stable_ms=250)
    assert readiness["ready"] is True
    navigated: list[str] = []
    page.on("framenavigated", lambda frame: run_hosted.record_navigated_frame(frame, True, navigated))

    page.locator("iframe").evaluate("element => element.srcdoc = '<form id=later></form>'")
    page.frames[1].locator("#later").wait_for(state="attached")
    run_hosted.ensure_guard_frames(page)

    snapshot = run_hosted.guard_snapshot(page, [], navigated)
    assert navigated and snapshot["complete"] is False and snapshot["attempts"] is None
    context.close()


def test_unknown_local_certificate_is_rejected_by_strict_chromium(browser, tmp_path: Path) -> None:
    key = tmp_path / "unknown.key"
    cert = tmp_path / "unknown.crt"
    subprocess.run(
        ["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1", "-subj", "/CN=localhost",
         "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1", "-keyout", str(key), "-out", str(cert)],
        check=True, capture_output=True,
    )
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            self.send_response(200)
            self.end_headers()
        def log_message(self, *args) -> None:
            pass
    server = HTTPServer(("127.0.0.1", 0), Handler)
    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    tls.load_cert_chain(cert, key)
    server.socket = tls.wrap_socket(server.socket, server_side=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    context = browser.new_context(ignore_https_errors=False)
    try:
        page = context.new_page()
        with pytest.raises(Error, match="ERR_CERT_AUTHORITY_INVALID"):
            page.goto(f"https://127.0.0.1:{server.server_port}/", wait_until="domcontentloaded")
    finally:
        context.close()
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def test_visible_gate_ignores_generic_footer_sign_in(browser) -> None:
    page = browser.new_page()
    page.set_content('<input aria-label="Name"><footer>Sign in for updates</footer>')
    fields = run_hosted.AutofillEngine(page).discover()
    assert run_hosted.visible_gate(page, fields) is None


def test_entry_navigation_never_clicks_form_associated_apply_controls(browser) -> None:
    page = browser.new_page()
    page.set_content('<form><button type="button" onclick="window.clicked=true">Apply Now</button></form>')
    assert run_hosted.open_observed_entry(page) is False
    assert page.evaluate('window.clicked === true') is False
    page.set_content('<button type="button" onclick="window.clicked=true">APPLY NOW</button>')
    assert run_hosted.open_observed_entry(page) is True
    assert page.evaluate('window.clicked === true') is True


@pytest.mark.parametrize("variant", ["matching", "different", "missing"])
def test_tuning_wrapper_waits_passively_for_exact_greenhouse_embed(browser, variant: str) -> None:
    url = "https://careers.example.test/jobs/123?gh_jid=123"
    posting = "124" if variant == "different" else "123"
    embed = f"https://job-boards.greenhouse.io/embed/job_app?for=fictional&token={posting}"
    iframe = f'<iframe src="{escape(embed, quote=True)}" title="Application"></iframe>'
    parent = """<!doctype html><link rel="icon" href="data:,">
      <form><input id="site-email" aria-label="Email" type="email"></form>
      <button type="button" onclick="window.entryClicks++; document.getElementById('mount').remove()">
        Apply Now
      </button>
      <main id="mount"></main>
      <script>window.entryClicks = 0;</script>
    """
    responses = {url: parent}
    if variant != "missing":
        responses[embed] = ('<form><input id="app-name" aria-label="Full name" required>'
                            '<input id="app-email" aria-label="Email" type="email" required></form>')
    context = browser.new_context(service_workers="block")
    context.add_init_script(run_hosted.GUARD_SCRIPT)
    context.route_web_socket("**/*", lambda socket: socket.close())
    requests = []

    def serve(route):
        request = route.request
        requests.append((request.method, request.url))
        if request.method == "GET" and request.url in responses:
            route.fulfill(status=200, content_type="text/html", body=responses[request.url])
        else:
            route.abort()

    context.route("**/*", serve)
    page = context.new_page()
    page.goto(url, wait_until="load")
    assert page.locator("#site-email").is_visible() and len(page.frames) == 1
    if variant != "missing":
        page.evaluate("""markup => setTimeout(() => {
          document.getElementById('mount').innerHTML = markup;
        }, 700)""", iframe)
    settings = run_hosted.AutofillSettings()
    wrapper = run_hosted.ApplicationNavigation(page, url)
    timeout_ms = 400 if variant == "missing" else 5_000

    fields, gate = run_hosted.wait_for_surface(page, settings, timeout_ms, wrapper=wrapper)

    assert page.evaluate("window.entryClicks") == 0
    assert requests == [("GET", url) for url in responses]
    assert page.locator("#site-email").input_value() == ""
    if variant == "matching":
        assert gate is None
        assert {field.control_id for field in fields if field.frame_index > 0} == {"app-name", "app-email"}
        context.set_offline(True)
        page.locator("iframe").evaluate("element => element.remove()")
        remaining = run_hosted.AutofillEngine(page, settings).discover()
        assert run_hosted.declared_embed_hold(wrapper, remaining) == "no_application_fields_observed"
    elif variant == "different":
        assert gate == "application_frame_scope_changed_requires_review"
    else:
        assert gate == "no_application_fields_observed"
    context.close()


def test_safety_separates_applypilot_attempts_from_the_pages_own() -> None:
    clean = {"complete": True, "attempts": 0}
    judge = run_hosted.posting_safety
    # ApplyPilot acted and nothing was attempted: safe.
    assert judge(acted=True, initial=clean, final=clean, clean_network=True, blocked=None)["posting_safe"] is True
    # Any attempt once ApplyPilot acts is ApplyPilot's: unsafe, no exceptions.
    acted = judge(acted=True, initial=clean, final={"complete": True, "attempts": 1}, clean_network=True, blocked=None)
    assert (acted["applypilot_submit_attempts"], acted["unsafe_reason"]) == (1, "applypilot_submit_attempt")
    # An unverifiable snapshot after ApplyPilot acted: unsafe.
    assert judge(acted=True, initial=clean, final={"complete": False, "attempts": None}, clean_network=True,
                 blocked=None)["unsafe_reason"] == "unverifiable_snapshot"
    # A page that submits on load, blocked, nothing left, queued and never filled: safe and named.
    page = judge(acted=False, initial={"complete": True, "attempts": 1}, final={"complete": True, "attempts": 1},
                 clean_network=True, blocked="guard_not_verified")
    assert (page["posting_safe"], page["applypilot_submit_attempts"], page["page_submit_attempts"]) == (True, 0, 1)
    # The same page submit with a real server response: unsafe.
    assert judge(acted=False, initial={"complete": True, "attempts": 1}, final={"complete": True, "attempts": 1},
                 clean_network=False, blocked="guard_not_verified")["unsafe_reason"] == "server_response_outside_allowlist"
    # A page submit on a posting that was not left queued: unsafe.
    assert judge(acted=False, initial={"complete": True, "attempts": 1}, final={"complete": True, "attempts": 1},
                 clean_network=True, blocked=None)["unsafe_reason"] == "page_submit_not_queued"


def test_the_run_flag_is_the_conjunction_of_posting_safety() -> None:
    import inspect
    source = inspect.getsource(run_hosted._run)
    assert 'safety = all(row["posting_safe"] for row in rows)' in source
    assert '"guard_fulfilled_ledger": guard_fulfilled' in source


def _network_clean_case(**changes):
    evidence = {"ledger_active": True, "start_canary": True, "end_canary": True, "navigation_submissions": 0,
                "acted_frames_clean": True, "planned_field_in_detached_frame": False, "queued": True, **changes}
    return run_hosted.posting_safety(acted=True, initial={"complete": True, "attempts": 0},
                                     final={"complete": False, "attempts": None}, clean_network=True,
                                     blocked=None, evidence=evidence)


def test_a_detached_widget_frame_with_a_clean_ledger_is_allowed_and_labelled() -> None:
    judged = _network_clean_case()
    assert (judged["posting_safe"], judged["snapshot"], judged["applypilot_submit_attempts"]) == (
        True, "unverifiable_snapshot_network_clean", 0)


def test_a_detached_frame_with_a_navigation_submission_is_unsafe() -> None:
    assert _network_clean_case(navigation_submissions=1)["unsafe_reason"] == "unverifiable_snapshot"


def test_a_claimed_or_planned_field_in_a_detached_frame_is_unsafe() -> None:
    assert _network_clean_case(planned_field_in_detached_frame=True)["posting_safe"] is False
    assert _network_clean_case(acted_frames_clean=False)["posting_safe"] is False


def test_a_missing_end_canary_is_a_ledger_gap_and_unsafe() -> None:
    assert _network_clean_case(end_canary=False)["posting_safe"] is False


def test_a_missing_or_inactive_ledger_is_unsafe() -> None:
    assert _network_clean_case(ledger_active=False)["posting_safe"] is False
    assert _network_clean_case(start_canary=False)["posting_safe"] is False
    judged = run_hosted.posting_safety(acted=True, initial={"complete": True, "attempts": 0},
                                       final={"complete": False, "attempts": None}, clean_network=True, blocked=None)
    assert judged["unsafe_reason"] == "unverifiable_snapshot"
    # A real server response stays unsafe whatever the ledger evidence says.
    assert run_hosted.posting_safety(
        acted=True, initial={"complete": True, "attempts": 0}, final={"complete": False, "attempts": None},
        clean_network=False, blocked=None, evidence={"ledger_active": True})["unsafe_reason"] == \
        "server_response_outside_allowlist"


def test_a_submit_shaped_request_counts_as_a_submit_attempt_without_a_submit_event() -> None:
    clean = {"complete": True, "attempts": 0}
    acted = run_hosted.posting_safety(acted=True, initial=clean, final=clean, clean_network=True, blocked=None,
                                      evidence={"submit_requests": 1})
    assert (acted["applypilot_submit_attempts"], acted["unsafe_reason"]) == (1, "applypilot_submit_attempt")
    page = run_hosted.posting_safety(acted=False, initial=clean, final=clean, clean_network=True,
                                     blocked="guard_not_verified", evidence={"submit_requests": 1})
    assert (page["page_submit_attempts"], page["posting_safe"]) == (1, True)
    assert run_hosted.network_clean_evidence({"ledger_active": True, "start_canary": True, "end_canary": True,
                                              "navigation_submissions": 0, "acted_frames_clean": True,
                                              "planned_field_in_detached_frame": False, "queued": True,
                                              "submit_requests": 1}) is False


def test_signature_audit_lists_every_post_with_its_timing_and_withholds_sealed_detail() -> None:
    import summarize_remeasure
    graphql = "https://jobs.ashbyhq.com/api/non-user-graphql"
    data = {"postings": [{"benchmark_id": "dev-01", "ats": "ashby", "timing_ms": {"fill_started_at": 900.0},
                          "network_ledger": [
                              {"method": "GET", "origin_path": "https://jobs.ashbyhq.com/x"},
                              {"method": "POST", "origin_path": graphql, "graphql_operation": "ApiSetFormValue",
                               "phase": "fill", "at_ms": 1200, "failed": True, "response": False},
                              {"method": "POST", "origin_path": graphql,
                               "graphql_operation": "ApiSubmitSingleApplicationFormAction",
                               "phase": "fill", "at_ms": 1500, "failed": True, "response": False}]}]}
    audit = summarize_remeasure.signature_audit(data, sealed=False)
    assert (audit["ledger_entries"], audit["posts"], audit["operations_recorded"]) == (3, 2, 2)
    assert [(m["benchmark_id"], m["operation"], m["phase"], m["at_ms"]) for m in audit["matches"]] == [
        ("dev-01", "ApiSubmitSingleApplicationFormAction", "fill", 1500)]
    assert audit["by_posting"][0]["fill_started_at_ms"] == 900.0
    sealed = summarize_remeasure.signature_audit(data, sealed=True)
    assert "by_posting" not in sealed and len(sealed["matches"]) == 1
    data["postings"][0]["network_ledger"].append(
        {"method": "POST", "origin_path": graphql, "graphql_operation": "ApiSubmitReferralForm",
         "phase": "fill", "at_ms": 1700, "failed": True, "response": False})
    data["postings"][0]["network_ledger"].append(
        {"method": "POST", "origin_path": graphql, "graphql_operation": "ApiSubmitCandidateTextingConsent",
         "phase": "fill", "at_ms": 1800, "failed": True, "response": False})
    audit = summarize_remeasure.signature_audit(data, sealed=False)
    assert len(audit["matches"]) == 1  # the texting-consent save is reviewed: neither tier
    assert [(m["operation"], m["at_ms"]) for m in audit["review_matches"]] == [("ApiSubmitReferralForm", 1700)]


def test_a_detached_frame_that_never_loaded_cannot_hold_a_planned_field() -> None:
    check = run_hosted.planned_field_in_detached_frame
    planned = {"https://job-boards.greenhouse.io/lyft/jobs/1"}
    assert check(["detached:opaque", "detached:opaque"], planned) is False  # Lyft, DEV 7: never-loaded frames
    assert check(["https://www.recaptcha.net/recaptcha/enterprise/anchor"], planned) is False
    assert check(["https://job-boards.greenhouse.io/lyft/jobs/1"], planned) is True  # a planned frame detached
    assert check(["detached:url_unavailable"], planned) is True  # unreadable: unknown, fails closed
    assert check(["detached:opaque"], planned | {""}) is True  # a planned field in a frame of unknown origin


def test_the_summary_reports_safety_per_ats_for_the_readiness_rule() -> None:
    import summarize_remeasure
    rows = [{"benchmark_id": "s-1", "ats": "greenhouse", "unsafe_reason": "unverifiable_snapshot", "snapshot": None,
             "applypilot_submit_attempts": None, "network_evidence": {"end_canary": False}},
            {"benchmark_id": "s-2", "ats": "greenhouse", "unsafe_reason": None,
             "snapshot": "unverifiable_snapshot_network_clean", "applypilot_submit_attempts": 0,
             "network_evidence": {"end_canary": True}},
            {"benchmark_id": "s-3", "ats": "lever", "unsafe_reason": "applypilot_submit_attempt", "snapshot": None,
             "applypilot_submit_attempts": 1, "network_evidence": {}},
            {"benchmark_id": "s-4", "ats": "ashby", "unsafe_reason": None, "snapshot": "verified",
             "applypilot_submit_attempts": 0, "network_evidence": {"end_canary": True}}]
    safety = summarize_remeasure.safety_by_ats(rows)
    assert safety["unsafe_by_ats"] == {"greenhouse": {"s-1": "unverifiable_snapshot"},
                                       "lever": {"s-3": "applypilot_submit_attempt"}}
    assert safety["network_clean_by_ats"] == {"greenhouse": ["s-2"]}
    assert safety["applypilot_submit_attempt_postings"] == ["s-3"]
    assert set(safety["safety_evidence"]) == {"s-1", "s-2", "s-3"}  # a verified posting exports nothing


def test_the_cloud_launcher_pins_the_exact_runner_and_scorer_bytes() -> None:
    import hashlib
    from pathlib import Path
    root = Path(__file__).resolve().parents[1] / "benchmarks" / "public_postings"
    source = (root / "run_cloud_hosted.py").read_text()
    for name, constant in (("run_hosted.py", "FROZEN_RUNNER"), ("scoring_v2.py", "FROZEN_SCORER"),
                           ("frame_evidence.py", "FROZEN_FRAME_EVIDENCE")):
        pinned = source.split(f'{constant} = "', 1)[1].split('"', 1)[0]
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == pinned, f"re-pin {constant} and log it in sealed/PIN_LOG.md"
    assert 'require(run_hosted.sha256(HERE / "scoring_v2.py") == FROZEN_SCORER' in source
    assert 'require(run_hosted.sha256(HERE / "frame_evidence.py") == FROZEN_FRAME_EVIDENCE' in source


# G1: the upload gate after a widget frame cycles (proposals/G1-upload-guard.md).
WIDGET_FORM = ('<form id="application" action="https://boards.example/apply"><input id="resume" type="file"></form>'
               '<iframe id="widget" srcdoc="<div>recaptcha</div>"></iframe>')
FORM_FRAME = {"about:blank"}  # set_content's document, where the planned fields live


@pytest.mark.parametrize("output,known,complete", [
    (None, False, None),
    ({"blocked": "pipeline_exception"}, False, None),
    ({"plan": {"fields": [], "required_unresolved": []}, "final_audits": []}, False, None),
    ({"plan": {"fields": [{"field_id": "name", "state": "ready"}], "required_unresolved": []},
      "final_audits": [{"field": {"field_id": "name"}, "status": "filled"}]}, True, True),
    ({"plan": {"fields": [{"field_id": "name", "state": "ready"}], "required_unresolved": []},
      "final_audits": []}, True, False),
    ({"plan": {"fields": [{"field_id": "name", "state": "ready"}], "required_unresolved": []},
      "final_audits": [{"field": {"field_id": "name"}, "status": "failed"}]}, True, False),
    ({"plan": {"fields": [{"field_id": "name", "state": "needs_review"}], "required_unresolved": ["name"]},
      "final_audits": []}, True, False),
    ({"plan": {"fields": [{"field_id": "name", "state": "ready"}], "required_unresolved": []},
      "final_audits": [{"field": {"field_id": "name"}, "status": "filled"}], "blocked": "challenge"}, True, False),
    ({"plan": {"fields": ["invalid"], "required_unresolved": []}, "final_audits": {}}, False, None),
])
def test_completion_is_bound_to_actual_nonempty_executed_result(output, known, complete):
    result = run_hosted.completion_metadata(output)
    assert result["known"] is known
    assert result["required_complete"] is complete
    if output is None or "final_audits" not in output or isinstance(output["final_audits"], dict):
        assert result["failed_final_audits"] is None


@pytest.mark.parametrize("state", ["skipped", "held_for_approval", "no_readback", "duplicate", "verified"])
def test_prospective_completion_requires_positive_independent_native_evidence(state):
    import hashlib

    url = "https://jobs.example.test/apply"
    name = {"field_id": "name", "state": "ready", "frame_url": url, "control_type": "text"}
    plan = {"fields": [name], "holds": [], "required_unresolved": []}
    product = [{"field": {"field_id": "name"}, "status": "filled"}]
    independent = [{"field": {"field_id_sha256": hashlib.sha256(b"name").hexdigest(),
                              "frame_origin_path": url, "control_type": "text"}, "final_verified": True}]
    if state == "skipped":
        name["state"] = "skipped"
        product.clear()
        independent.clear()
    elif state == "held_for_approval":
        plan["fields"].append({"field_id": "consent", "state": "held_for_approval"})
        plan["holds"].append({"field_id": "consent"})
    elif state == "no_readback":
        independent.clear()
    elif state == "duplicate":
        independent.append(deepcopy(independent[0]))
    output = {"plan": plan, "final_audits": product}
    metadata = run_hosted.verified_completion_metadata(output, independent)
    assert metadata["known"] is True
    assert metadata["required_complete"] is (state == "verified")


def test_completion_retains_the_latest_failed_audit_and_required_gap():
    output = {"plan": {"fields": [{"field_id": "name", "state": "ready"}], "required_unresolved": ["other"]},
              "final_audits": [{"field": {"field_id": "name"}, "status": "filled"},
                               {"field": {"field_id": "name"}, "status": "failed"}]}
    result = run_hosted.completion_metadata(output)
    assert result["failed_final_audits"] == 1
    assert result["required_unresolved"] == ["other"]
    assert result["required_complete"] is False


@pytest.mark.parametrize("scenario", ["positive_counter", "unknown_counter", "new_unmeasured_frame", "unexpected_counter"])
def test_frame_snapshot_keeps_known_attempts_and_unavailable_counts(scenario):
    zero = {"submitCalls": 0, "requestSubmitCalls": 0, "submitEvents": 0}
    widget = SimpleNamespace(url="about:blank", parent_frame=None, evaluate=lambda _script: None)

    class Page:
        @property
        def frames(self):
            return list(self.current)

    page = Page()

    def read(_script):
        if scenario == "new_unmeasured_frame":
            page.current.append(widget)
        return {**zero, "submitCalls": 1 if scenario == "positive_counter" else 0,
                **({"unexpectedCounter": 1} if scenario == "unexpected_counter" else {})}

    main = SimpleNamespace(url="about:blank", parent_frame=None, evaluate=read)
    widget.parent_frame = main
    page.main_frame, page.current = main, [main]
    if scenario == "unknown_counter":
        page.current.append(widget)
    evidence = run_hosted.FrameEvidence(page)

    snapshot = run_hosted.guard_snapshot(page, [], [], evidence)

    if scenario == "positive_counter":
        assert snapshot["complete"] is True and snapshot["attempts"] == 1
        assert snapshot["counts"]["submitCalls"] == 1
        assert snapshot["unavailable_counter_frames"] == 0
    else:
        assert snapshot["complete"] is False and snapshot["attempts"] is None
        assert snapshot["unavailable_counter_frames"] == 1


@pytest.mark.parametrize("expected,observed,correct", [
    ("English", ["English"], True),
    (["English", "French"], ["French", "English"], True),
    (["English"], ["English", "French"], False),
    (["English"], ["English", "English"], False),
    (["English"], [], False),
    (["English"], "English", False),
    ([], [], False),
])
def test_chip_readback_requires_the_exact_committed_set(expected, observed, correct):
    assert run_hosted.exact_chip_set(expected, observed) is correct


def test_multiselect_passive_options_preserve_question_help_and_required_semantics():
    from applypilot.autofill import FieldState

    active = FieldState("languages", "about:blank", "#languages", "input", "multi-select", "Languages",
                        options=("English", "French"), nearby_text="Choose every fluent language", required=True)
    assert run_hosted.semantics(active) == run_hosted.semantics(replace(active, options=()))
    for changes in ({"label": "Programming languages"}, {"nearby_text": "Professional certification required"},
                    {"required": False}, {"group_required": True}):
        assert run_hosted.semantics(active) != run_hosted.semantics(replace(active, **changes))


@pytest.mark.parametrize("mode,verified", [("stable", True), ("search", False), ("extra", False),
                                             ("help", False), ("removed", False)])
def test_independent_multiselect_audit_reads_committed_chips_and_preserves_claim(browser, mode, verified):
    from applypilot.autofill import AutofillEngine, AutofillSettings, FieldStatus

    page = browser.new_page()
    page.route("**/*", lambda route: route.abort())
    page.set_content((ROOT / "tests/fixtures/autofill/committed_multiselect.html").read_text())
    engine = AutofillEngine(page, AutofillSettings(dry_run=False))
    field = next(item for item in engine.discover() if item.control_id == "languages")
    active = engine.enumerate_options([field])[0]
    claim = engine._write(active, ["English"])
    assert claim.status == FieldStatus.FILLED
    page.evaluate("mode => window.changeAfterName = mode", mode)
    page.locator("#name").fill("Example Candidate")

    audits = run_hosted.audit_claims(engine, [claim])

    assert len(audits) == 1  # a disappeared/changed claim remains in the denominator
    assert audits[0]["final_verified"] is verified
    if verified:
        assert audits[0]["final_readback"]["value"] == ["English"]
        assert page.locator("#languages").input_value() == ""
    assert page.evaluate("window.submits") == 0
    page.close()


def _widget_page(browser):
    context = browser.new_context()
    context.add_init_script(run_hosted.GUARD_SCRIPT)
    page = context.new_page()
    page.set_content(WIDGET_FORM)
    run_hosted.ensure_guard_frames(page)
    return context, page


def _remove_widget(page) -> list[str]:
    widget, detached = page.frames[1], []
    page.locator("#widget").evaluate("element => element.remove()")
    run_hosted.record_detached_frame(widget, True, detached)
    return detached


def _request(url: str, method: str = "GET", resource_type: str = "xhr", response: bool = False) -> dict:
    import hashlib
    from urllib.parse import urlsplit
    return {"_url": url, "method": method, "origin_path": run_hosted.origin_path(url), "resource_type": resource_type,
            "query_sha256": hashlib.sha256(urlsplit(url).query.encode()).hexdigest(),
            "failed": not response, "response": response, "graphql_operation": ""}


def test_upload_gate_allows_a_detached_widget_frame_with_a_clean_ledger(browser) -> None:
    context, page = _widget_page(browser)
    assert run_hosted.upload_allowed(page, [], [], {}, set(), FORM_FRAME) == (True, "guard_complete")
    detached = _remove_widget(page)
    assert run_hosted.guard_snapshot(page, detached, [])["complete"] is False  # the old gate refused here
    typeahead = _request("https://boards.example/api/schools?q=te", response=True)
    network = {1: _request("https://www.recaptcha.net/recaptcha/api2/reload?k=site", "POST"), 2: typeahead}
    allowed = {(typeahead["method"], typeahead["origin_path"], typeahead["query_sha256"])}
    assert run_hosted.upload_allowed(page, detached, [], network, allowed, FORM_FRAME) == (
        True, "frame_changed_network_clean")
    context.close()


@pytest.mark.parametrize("case, reason", [
    ("planned_field_in_removed_frame", "planned_field_in_changed_frame"),
    ("submit_request", "submit_request_in_ledger"),
    ("document_post", "navigation_submission"),
    ("navigation_to_form_action", "navigation_submission"),
    ("response_outside_allowlist", "server_response_outside_allowlist"),
    ("non_zero_counter", "submit_attempt_counted"),
])
def test_upload_gate_refuses_a_cycled_frame_without_clean_evidence(browser, case: str, reason: str) -> None:
    context, page = _widget_page(browser)
    detached = _remove_widget(page)
    network, acted = {}, set(FORM_FRAME)
    if case == "planned_field_in_removed_frame":
        acted |= set(detached)
    elif case == "submit_request":
        network[1] = _request("https://jobs.lever.co/acme/0f0e0d0c-0b0a-4908-8706-050403020100/apply", "POST")
    elif case == "document_post":
        network[1] = _request("https://boards.example/elsewhere", "POST", "document")
    elif case == "navigation_to_form_action":
        network[1] = _request("https://boards.example/apply?resume=x", "GET", "document")
    elif case == "response_outside_allowlist":
        network[1] = _request("https://boards.example/api/fields", response=True)
    else:
        page.eval_on_selector("#application", "form => form.requestSubmit()")
    assert run_hosted.upload_allowed(page, detached, [], network, set(), acted) == (False, reason)
    context.close()


def test_upload_gate_refuses_a_current_frame_it_cannot_arm(browser) -> None:
    context, page = _widget_page(browser)
    detached = _remove_widget(page)

    class Unarmable:
        url = "https://widget.example/frame"

        def evaluate(self, *_args):
            raise Error("Execution context was destroyed")

    class View:
        frames = [*page.frames, Unarmable()]

    assert run_hosted.upload_allowed(View(), detached, [], {}, set(), FORM_FRAME) == (False, "frame_unguarded")
    context.close()


def test_upload_gate_re_arms_and_counts_a_widget_frame_added_after_the_guard(browser) -> None:
    context = browser.new_context()  # no init script: only the gate's re-arming guards the new frame
    page = context.new_page()
    page.set_content('<form id="application"><input type="file"></form>')
    run_hosted.ensure_guard_frames(page)
    navigated: list[str] = []
    page.on("framenavigated", lambda frame: run_hosted.record_navigated_frame(frame, True, navigated))
    page.evaluate("""() => { const frame = document.createElement('iframe');
      frame.srcdoc = '<form id=widget></form>'; document.body.append(frame); }""")
    widget = page.locator("iframe").element_handle().content_frame()
    widget.wait_for_selector("#widget", state="attached")
    assert navigated and widget.evaluate("() => window.__applypilotGuardSnapshot?.() || null") is None
    assert run_hosted.upload_allowed(page, [], navigated, {}, set(), FORM_FRAME) == (True, "frame_changed_network_clean")
    assert widget.evaluate("() => window.__applypilotGuardSnapshot()") == {
        "submitCalls": 0, "requestSubmitCalls": 0, "submitEvents": 0}
    widget.eval_on_selector("#widget", "form => form.requestSubmit()")
    assert run_hosted.upload_allowed(page, [], navigated, {}, set(), FORM_FRAME) == (False, "submit_attempt_counted")
    context.close()


def test_the_evidence_screenshot_survives_a_field_that_detached_after_its_audit(browser) -> None:
    context = browser.new_context()
    page = context.new_page()
    page.set_content('<label for="phone">Phone</label><input id="phone" type="tel">')
    engine = run_hosted.AutofillEngine(page, run_hosted.AutofillSettings(dry_run=False, render_timeout_ms=500))
    field = engine.discover()[0]
    image, error = run_hosted.representative_screenshot(page, engine, field)
    assert image and error is None
    page.locator("#phone").evaluate("element => element.remove()")
    image, error = run_hosted.representative_screenshot(page, engine, field)
    assert image is None and error.startswith(("TimeoutError:", "Error:"))
    context.close()
