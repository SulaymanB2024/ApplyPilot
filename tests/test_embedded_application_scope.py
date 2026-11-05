# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Native Cloud regressions for application fields inside employer pages.

All URLs are locally fulfilled fixtures. Original discovery, option opening,
planning, writing and verification run against native browser frames.
"""
from __future__ import annotations

import html
import sys
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

from applypilot.autofill import AutofillEngine, AutofillSettings
from applypilot.autopilot import fill_guard
from applypilot.copilot import FormAssistant, JobContext
from applypilot.copilot.settings import CopilotSettings
from applypilot.profile_v2 import ProfileV2

pytestmark = pytest.mark.skipif(sys.platform != "linux", reason="Native browser checks run only in Codex Cloud")

PARENT = "https://careers.example.test/jobs/fixture"
APPLICATIONS = (
    "https://boards.greenhouse.io/embed/job_app?for=fixture&token=8172510",
    "https://jobs.lever.co/fixture/00000000-1111-4222-8333-444444444444/apply",
    "https://jobs.ashbyhq.com/fixture/00000000-1111-4222-8333-444444444444/application",
)
FIXTURE = Path(__file__).parent / "fixtures/autofill/embedded_application_scope.html"
PROFILE = ProfileV2.model_validate({"contact": {
    "full_name": "Morgan Example", "first_name": "Morgan", "last_name": "Example",
    "email": "morgan@example.test", "country": "United States",
}})
OPTIONS = AutofillSettings(dry_run=False, max_pages=1)


def _application_html(*, dropdown=False, anchors="both"):
    name = '<label for="app-name">Full name</label><input id="app-name" name="full_name" autocomplete="name" required>'
    email = '<label for="app-email">Email</label><input id="app-email" name="email" type="email" autocomplete="email" required>'
    if anchors == "checkbox_email":
        email = '<label for="app-email">Email updates</label><input id="app-email" name="email_updates" type="checkbox">'
    elif anchors == "combined":
        name = '<label for="app-name">Full name and email</label><input id="app-name" name="full_name_email" type="text">'
        email = ""
    country = '''<label id="residence-label" for="app-residence">Please select the country where you currently reside.</label>
      <div><button type="button" role="combobox" id="app-residence" aria-labelledby="residence-label"
        aria-controls="residence-options" aria-expanded="false">Select...</button>
      <ul role="listbox" id="residence-options" hidden><li role="option">United States</li><li role="option">Canada</li></ul>
      <input name="residence" type="hidden"></div>''' if dropdown else ""
    return '''<!doctype html><html><head><meta charset="utf-8"><link rel="icon" href="data:,"></head><body>
      <form id="application">''' + (name if anchors != "email" else "") + (email if anchors != "name" else "") + country + '''</form>
      <script>
      window.appPickerOpens = 0;
      const button = document.querySelector('#app-residence');
      if (button) {
        const menu = document.querySelector('#residence-options');
        const close = () => { menu.hidden = true; button.setAttribute('aria-expanded', 'false'); };
        const open = () => { window.appPickerOpens++; menu.hidden = false; button.setAttribute('aria-expanded', 'true'); };
        button.onclick = open;
        button.onkeydown = event => { if (event.key === 'ArrowDown') open(); if (event.key === 'Escape') close(); };
        menu.querySelectorAll('[role=option]').forEach(option => option.onclick = () => {
          button.textContent = option.textContent;
          document.querySelector('[name=residence]').value = option.textContent;
          close();
        });
      }
      </script></body></html>'''


@pytest.fixture
def browser():
    with sync_playwright() as playwright:
        native = playwright.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
        yield native
        native.close()


def _open(browser, urls, *, direct=False, dropdown=False, destructive=True, anchors="both"):
    context = browser.new_context(ignore_https_errors=False, service_workers="block")
    context.route_web_socket("**/*", lambda socket: socket.close())
    requests = []
    app_html = _application_html(dropdown=dropdown, anchors=anchors)
    frames = "".join(f'<iframe title="Application {index}" src="{html.escape(url, quote=True)}" style="width:800px;height:400px"></iframe>'
                     for index, url in enumerate(urls))
    parent = FIXTURE.read_text().replace("<!--APPLICATION_FRAMES-->", frames).replace("__REMOVE_ON_OPEN__", "true" if destructive else "false")

    def serve(route):
        requests.append((route.request.method, route.request.url))
        if route.request.method == "GET" and route.request.url in {PARENT, *urls}:
            route.fulfill(status=200, content_type="text/html", body=parent if route.request.url == PARENT else app_html)
        else:
            route.abort()

    context.route("**/*", serve)
    page = context.new_page()
    page.goto(urls[0] if direct else PARENT, wait_until="load")
    for frame in page.frames:
        if frame.url in urls:
            frame.locator("#application").wait_for(state="attached")
    fill_guard.install(page)
    context.route("**/*", lambda route: route.abort())
    context.set_offline(True)
    canary = PARENT + "/__offline_canary__"
    with page.expect_event("requestfailed", predicate=lambda request: request.url == canary):
        assert page.evaluate("async url => { try { await fetch(url); return false; } catch (_) { return true; } }", canary)
    return context, page, requests


def _run(page):
    return FormAssistant(settings=CopilotSettings(tailor_resume=False)).run(
        page, PROFILE, JobContext(page.url, "Fictional Employer", "Fixture Engineer"), settings=OPTIONS,
    )


def _scope(fields):
    # Keep the lifecycle regression importable on the source before this helper
    # exists, so its baseline fails on a real ArrowDown/detach rather than import.
    from applypilot.autofill.application_scope import embedded_application_scope

    return embedded_application_scope(fields)


def _assert_native_document(page, frame, document):
    assert any(current is frame for current in page.frames)
    assert frame.evaluate("original => original === document", document) is True


def test_parent_navigation_picker_never_opens_or_removes_embedded_application(browser):
    context, page, requests = _open(browser, [APPLICATIONS[0]])
    application = page.frames[1]
    document = application.evaluate_handle("() => document")

    result = _run(page)

    assert page.evaluate("window.sitePickerEvents") == [], "site-navigation picker received an application option-opening event"
    _assert_native_document(page, application, document)
    assert application.locator("#app-name").input_value() == "Morgan Example"
    assert application.locator("#app-email").input_value() == "morgan@example.test"
    proposals = {field["selector"]: field for field in result["plan"]["fields"]}
    assert set(proposals) == {"#site-country", "#app-name", "#app-email"}
    assert (proposals["#site-country"]["state"], proposals["#site-country"]["value"], proposals["#site-country"]["reason"]) == (
        "needs_review", None, "outside_application_surface",
    )
    assert len(result["filled_claims"]) == len(result["final_audits"]) == 2
    assert all(audit["status"] == "filled" for audit in result["final_audits"])
    assert result.get("blocked") is None and result["submission_authorized"] is False
    assert fill_guard.blocked_attempts(page) == 0
    assert requests == [("GET", PARENT), ("GET", APPLICATIONS[0])]
    context.close()


@pytest.mark.parametrize("posting", ["matching", "different", "missing"])
def test_declared_greenhouse_wrapper_waits_for_only_its_application(browser, monkeypatch, posting):
    wrapper = PARENT + "?gh_jid=8172510"
    target = APPLICATIONS[0] if posting == "matching" else APPLICATIONS[0].replace("8172510", "8172511")
    iframe = f'<iframe src="{html.escape(target, quote=True)}" style="width:800px;height:400px"></iframe>'
    parent = """<!doctype html><link rel="icon" href="data:,">
      <form><label for="site-email">Email</label><input id="site-email" type="email"></form>
      <main id="application-mount"></main>
    """
    sources = {wrapper: parent}
    if posting != "missing":
        sources[target] = _application_html()
    else:
        monkeypatch.setattr("applypilot.copilot.service._EMBEDDED_STARTUP_TIMEOUT_SECONDS", 0.2)
    context = browser.new_context(service_workers="block")
    context.route_web_socket("**/*", lambda socket: socket.close())
    requests = []

    def serve(route):
        method, url = route.request.method, route.request.url
        requests.append((method, url))
        if method == "GET" and url in sources:
            route.fulfill(status=200, content_type="text/html", body=sources[url])
        else:
            route.abort()

    context.route("**/*", serve)
    page = context.new_page()
    fill_guard.install(page)
    page.goto(wrapper, wait_until="load")
    assert page.locator("#site-email").is_visible() and len(page.frames) == 1
    if posting != "missing":
        page.evaluate("""markup => setTimeout(() => {
            document.getElementById('application-mount').innerHTML = markup;
          }, 750)""", iframe)

    result = _run(page)

    assert page.locator("#site-email").input_value() == ""
    assert result["submission_authorized"] is False
    assert fill_guard.blocked_attempts(page) == 0
    assert requests == [("GET", url) for url in sources]
    if posting == "matching":
        assert result.get("blocked") is None
        assert page.frames[1].locator("#app-email").input_value() == "morgan@example.test"
        assert len(result["final_audits"]) == 2
        assert all(audit["status"] == "filled" for audit in result["final_audits"])
    else:
        expected = ("no_application_fields_observed" if posting == "missing"
                    else "application_frame_scope_changed_requires_review")
        assert result["blocked"] == expected
        assert result["actions"] == result["filled_claims"] == result["final_audits"] == []
        if posting == "different":
            assert page.frames[1].locator("#app-email").input_value() == ""
    context.close()


def test_inside_application_dropdown_still_enumerates_and_writes(browser):
    context, page, _requests = _open(browser, [APPLICATIONS[0]], dropdown=True)
    application = page.frames[1]
    document = application.evaluate_handle("() => document")
    engine = AutofillEngine(page, OPTIONS)
    fields = engine.enumerate_options(engine.discover())
    residence = next(field for field in fields if field.control_id == "app-residence")
    assert residence.options == ("United States", "Canada")
    assert len(fields) == 4

    result = _run(page)

    assert page.evaluate("window.sitePickerEvents") == []
    _assert_native_document(page, application, document)
    assert application.locator('[name="residence"]').input_value() == "United States"
    assert application.evaluate("window.appPickerOpens") > 0
    assert len(result["filled_claims"]) == 3
    assert all(audit["status"] == "filled" for audit in result["final_audits"])
    assert fill_guard.blocked_attempts(page) == 0
    context.close()


@pytest.mark.parametrize("url", APPLICATIONS)
def test_direct_top_level_provider_application_retains_existing_behavior(browser, url):
    context, page, _requests = _open(browser, [url], direct=True, dropdown=True)
    document = page.main_frame.evaluate_handle("() => document")
    engine = AutofillEngine(page, OPTIONS)
    assert _scope(engine.discover()) is None

    result = _run(page)

    _assert_native_document(page, page.main_frame, document)
    assert page.locator("#app-name").input_value() == "Morgan Example"
    assert page.locator("#app-email").input_value() == "morgan@example.test"
    assert page.locator('[name="residence"]').input_value() == "United States"
    assert len(result["filled_claims"]) == 3
    assert all(audit["status"] == "filled" for audit in result["final_audits"])
    assert fill_guard.blocked_attempts(page) == 0
    context.close()


@pytest.mark.parametrize("url", APPLICATIONS)
def test_unique_recognized_embedded_provider_has_native_name_and_email_scope(browser, url):
    context, page, _requests = _open(browser, [url])
    engine = AutofillEngine(page, OPTIONS)
    fields = engine.discover()

    assert _scope(fields) == frozenset({(1, url)})
    enriched = engine.enumerate_options(fields)

    assert len(enriched) == len(fields) == 3
    assert [field.field_id for field in enriched] == [field.field_id for field in fields]
    assert page.evaluate("window.sitePickerEvents") == []
    assert fill_guard.blocked_attempts(page) == 0
    context.close()


@pytest.mark.parametrize("url", [
    "https://jobs.example.test/fixture/apply",
    "https://jobs.lever.co/fixture",
    "https://boards.greenhouse.io/embed/job_board?for=fixture",
    "https://jobs.ashbyhq.com/fixture",
    "https://jobs.lever.co.attacker.invalid/fixture/00000000-1111-4222-8333-444444444444/apply",
])
def test_unknown_or_non_application_frame_does_not_claim_provider_scope(browser, url):
    context, page, _requests = _open(browser, [url], destructive=False)
    engine = AutofillEngine(page, OPTIONS)
    fields = engine.discover()
    assert _scope(fields) is None

    enriched = engine.enumerate_options(fields)

    assert len(enriched) == len(fields) == 3
    assert page.evaluate("window.sitePickerEvents")
    assert fill_guard.blocked_attempts(page) == 0
    context.close()


@pytest.mark.parametrize("anchors", ["name", "email"])
def test_known_embedded_host_without_both_native_anchors_does_not_claim_scope(browser, anchors):
    context, page, _requests = _open(browser, [APPLICATIONS[0]], destructive=False, anchors=anchors)
    fields = AutofillEngine(page, OPTIONS).discover()

    assert len(fields) == 2
    assert _scope(fields) is None
    assert fill_guard.blocked_attempts(page) == 0
    context.close()


@pytest.mark.parametrize("anchors,controls", [("checkbox_email", 3), ("combined", 2)])
def test_consent_or_single_combined_control_cannot_establish_two_application_anchors(browser, anchors, controls):
    context, page, _requests = _open(browser, [APPLICATIONS[0]], destructive=False, anchors=anchors)
    engine = AutofillEngine(page, OPTIONS)
    fields = engine.discover()

    assert len(fields) == controls
    assert _scope(fields) is None
    assert len(engine.enumerate_options(fields)) == controls
    assert page.evaluate("window.sitePickerEvents")
    assert fill_guard.blocked_attempts(page) == 0
    context.close()


def test_multiple_known_embedded_applications_hold_every_control_without_mutation(browser):
    context, page, _requests = _open(browser, APPLICATIONS[:2])
    originals = [(frame, frame.evaluate_handle("() => document")) for frame in page.frames]
    engine = AutofillEngine(page, OPTIONS)
    fields = engine.discover()
    assert _scope(fields) == frozenset()
    assert len(engine.enumerate_options(fields)) == len(fields) == 5

    result = _run(page)

    assert page.evaluate("window.sitePickerEvents") == []
    assert len(result["plan"]["fields"]) == 5
    assert all((field["state"], field["value"], field["reason"]) == (
        "needs_review", None, "ambiguous_application_surfaces",
    ) for field in result["plan"]["fields"])
    assert result["actions"] == result["filled_claims"] == result["final_audits"] == []
    for frame, document in originals:
        _assert_native_document(page, frame, document)
    for frame in page.frames[1:]:
        assert frame.locator("#app-name").input_value() == frame.locator("#app-email").input_value() == ""
    assert fill_guard.blocked_attempts(page) == 0
    context.close()


def test_cached_scope_holds_an_outside_only_subset_and_direct_write(browser):
    context, page, _requests = _open(browser, [APPLICATIONS[0]], destructive=False)
    application = page.frames[1]
    document = application.evaluate_handle("() => document")
    engine = AutofillEngine(page, OPTIONS)
    fields = engine.discover()
    outside = next(field for field in fields if field.control_id == "site-country")

    enriched = engine.enumerate_options([outside])
    action = engine._write(outside, "Canada")

    assert enriched == [outside]
    assert page.evaluate("window.sitePickerEvents") == []
    assert (action.status.value, action.reason) == ("needs_review", "outside_application_surface")
    assert page.locator("#site-country").text_content() == "United States"
    _assert_native_document(page, application, document)
    assert fill_guard.blocked_attempts(page) == 0
    context.close()


def test_cached_scope_survives_anchor_removal_and_narrow_rediscovery(browser):
    context, page, _requests = _open(browser, [APPLICATIONS[0]], destructive=False)
    application = page.frames[1]
    document = application.evaluate_handle("() => document")
    engine = AutofillEngine(page, OPTIONS)
    original = engine.discover()
    outside = next(field for field in original if field.control_id == "site-country")
    application.locator("#app-name, #app-email").evaluate_all("nodes => nodes.forEach(node => node.remove())")

    rediscovered = engine.discover()
    enriched = engine.enumerate_options(rediscovered)
    action = engine._write(outside, "Canada")

    assert [field.control_id for field in rediscovered] == ["site-country"]
    assert enriched == rediscovered
    assert page.evaluate("window.sitePickerEvents") == []
    assert (action.status.value, action.reason) == ("needs_review", "outside_application_surface")
    assert page.locator("#site-country").text_content() == "United States"
    _assert_native_document(page, application, document)
    assert fill_guard.blocked_attempts(page) == 0
    context.close()


def test_top_document_navigation_resets_scope_but_rejects_old_bound_fields(browser):
    context, page, _requests = _open(browser, [APPLICATIONS[0]], destructive=False)
    engine = AutofillEngine(page, OPTIONS)
    old_fields = engine.discover()
    old_outside = next(field for field in old_fields if field.control_id == "site-country")
    old_document = page.main_frame.evaluate_handle("() => document")

    page.goto("data:text/html,<label for='new-email'>Email</label><input id='new-email' type='email'>")
    new_document = page.main_frame.evaluate_handle("() => document")
    new_fields = engine.discover()
    new_email = next(field for field in new_fields if field.control_id == "new-email")
    action = engine._write(new_email, "morgan@example.test")
    stale_action = engine._write(old_outside, "Canada")

    with pytest.raises(Exception, match="context (?:was destroyed|with specified id)"):
        old_document.evaluate("document => document === window.document")
    assert page.main_frame.evaluate("current => current === document", new_document) is True
    assert (action.status.value, action.reason) == ("filled", "verified_readback")
    assert page.locator("#new-email").input_value() == "morgan@example.test"
    assert stale_action.status.value == "failed"
    assert stale_action.reason == "browser_error:ValueError"
    assert fill_guard.blocked_attempts(page) == 0
    context.close()
