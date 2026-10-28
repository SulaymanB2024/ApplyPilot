# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Executed browser regressions for the non-submitting hosted benchmark boundary."""
from __future__ import annotations

from copy import deepcopy
from http.server import BaseHTTPRequestHandler, HTTPServer
import importlib.util
from pathlib import Path
import ssl
import subprocess
import sys
import threading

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
        browser = playwright.chromium.launch(headless=True)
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


def _combo_claim(page):
    markup = (ROOT / "tests/fixtures/forms/greenhouse_react_select.html").read_text()
    page.set_content(markup.replace("Are you authorized to work in the United States?", "Are you authorized to work lawfully in the US?"))
    engine = run_hosted.AutofillEngine(page, run_hosted.AutofillSettings(dry_run=False))
    field = next(field for field in engine.enumerate_options(engine.discover()) if field.control_id == "authorization")
    claim = engine._write(field, "Yes")
    assert claim.status == run_hosted.FieldStatus.FILLED
    return engine, claim


def test_dropdown_audit_refreshes_choices_and_reads_committed_display_after_render(browser):
    page = browser.new_page()
    engine, claim = _combo_claim(page)
    audit = run_hosted.audit_claims(engine, [claim])[0]
    assert audit["final_verified"] is True and audit["correct"] is True, audit
    assert audit["final_readback"]["search_text"] == ""
    assert audit["final_readback"]["value"] == "Yes"
    assert engine.final_audit_fields[0].options == ("Yes", "No")
    page.close()


@pytest.mark.parametrize("drift", ["question", "options", "nearby", "render", "scroll"])
def test_dropdown_audit_never_waives_question_choice_or_context_drift(browser, drift):
    page = browser.new_page()
    engine, claim = _combo_claim(page)
    change = "document.querySelector('label[for=authorization]').textContent='Do you consent to privacy terms?'"
    if drift == "question":
        page.evaluate(change)
    elif drift == "options":
        page.evaluate("choices.authorization=['Yes','Maybe']")
    elif drift == "nearby":
        page.evaluate("document.querySelector('#authorization').setAttribute('aria-describedby','terms'); document.body.insertAdjacentHTML('beforeend','<p id=terms>I consent to promotional messages</p>')")
    else:
        method = "_await_native_render" if drift == "render" else "_scroll_to_field"
        original = getattr(engine, method)
        armed = [True]
        def mutate_after_preparation(*args, **kwargs):
            result = original(*args, **kwargs)
            if armed[0]:
                armed[0] = False
                page.evaluate(change)
            return result
        setattr(engine, method, mutate_after_preparation)
    audit = run_hosted.audit_claims(engine, [claim])[0]
    assert audit["final_verified"] is False and audit["correct"] is False, audit
    assert audit["expected"] == "Yes"  # The original claim is retained.
    page.close()


def test_later_option_inspection_invalidates_an_earlier_changed_domain(browser):
    page = browser.new_page()
    engine, first = _combo_claim(page)
    residence = next(field for field in engine.enumerate_options(engine.discover()) if field.control_id == "residence")
    second = engine._write(residence, "United States")
    assert second.status == run_hosted.FieldStatus.FILLED
    page.evaluate("document.querySelector('#residence').addEventListener('keydown',e=>{if(e.key==='ArrowDown')choices.authorization=['Yes','Maybe']})")
    audits = run_hosted.audit_claims(engine, [first, second])
    assert audits[0]["final_verified"] is False
    assert audits[0]["reason"] == "option_domain_changed_during_audit"
    assert audits[0]["option_domain_observations"] == [("Yes", "No"), ("Yes", "Maybe")]
    page.close()


def test_failed_render_preparation_cannot_credit_a_correct_raw_value(browser):
    page = browser.new_page()
    page.set_content('<label for="phone">Phone</label><input id="phone" type="tel">')
    engine = run_hosted.AutofillEngine(page, run_hosted.AutofillSettings(dry_run=False))
    claim = engine._write(engine.discover()[0], "+14155550139")
    assert claim.status == run_hosted.FieldStatus.FILLED
    def fail_render(_frame):
        raise RuntimeError("synthetic stalled render")
    engine._await_native_render = fail_render
    audit = run_hosted.audit_claims(engine, [claim])[0]
    assert audit["final_verified"] is False and audit["correct"] is False
    assert "render" in audit["reason"]
    page.close()
