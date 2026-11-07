# SPDX-License-Identifier: AGPL-3.0-only
"""Invented offline DOM flows; execute only in Linux Codex Cloud."""

import sys

import pytest
from test_platform_registry import JOBS, UUID

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldStatus
from applypilot.platforms import resolve_platform

pytestmark = pytest.mark.skipif(sys.platform != "linux", reason="Native adapter qualification runs in Codex Cloud")


@pytest.fixture(scope="module")
def native_browser():
    from playwright.sync_api import sync_playwright

    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("PYTHON_KEYRING_BACKEND", "keyring.backends.fail.Keyring")
        patch.delenv("APPLYPILOT_KEYCHAIN", raising=False)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(
                headless=True, args=["--use-mock-keychain", "--password-store=basic"],
            )
            yield browser
            browser.close()


@pytest.fixture
def native_page(native_browser):
    context = native_browser.new_context(service_workers="block", ignore_https_errors=False)
    context.route("**/*", lambda route: route.abort())
    context.set_offline(True)
    yield context.new_page()
    context.close()


_SHADOW_STEPS = """<!doctype html><h1>Application</h1><div id="application"></div><script>
window.submits=0;
const root=document.querySelector('#application').attachShadow({mode:'open'});
root.innerHTML=`<form onsubmit="event.preventDefault();window.submits++">
  <label>First name<input id="first" required></label>
  <label>Last name<input id="last" required></label>
  <button type="button" id="next">Next</button></form>`;
root.querySelector('#next').onclick=()=>{
  root.innerHTML=`<form onsubmit="event.preventDefault();window.submits++">
    <label>Email<input id="email" type="email" required></label>
    <button type="submit">Submit application</button></form>`;
};
</script>"""

_NATIVE_JOBS = [pytest.param(*row, id=row[0]) for row in JOBS]
_NATIVE_JOBS.append(pytest.param(
    "ashby",
    f"https://jobs.ashbyhq.com/Acme%20Research/{UUID}",
    f"https://jobs.ashbyhq.com/Acme%20Research/{UUID}/application",
    f"https://jobs.ashbyhq.com/Other%20Research/{UUID}/application",
    id="ashby-encoded-tenant",
))


@pytest.mark.parametrize("family,job,application,other", _NATIVE_JOBS)
def test_native_all_registered_families_fill_exact_native_fields_through_shadow_steps(
    native_page, family, job, application, other,
):
    native_page.route(job, lambda route: route.fulfill(body=_SHADOW_STEPS, content_type="text/html"))
    native_page.goto(job)
    match = resolve_platform(native_page.url)
    assert match is not None and match.platform_id == family
    assert match.same_application(application)
    engine = AutofillEngine(native_page, AutofillSettings(
        dry_run=False, fill_all_pages=True, auto_continue=True, max_pages=3,
    ))
    actions = engine.run({"first name": "Morgan", "last name": "Example", "email": "synthetic@example.test"})
    assert len(actions) == 3
    assert all(action.status is FieldStatus.FILLED for action in actions)
    assert {action.field.label for action in actions} == {"First name", "Last name", "Email"}
    assert native_page.locator("#email").input_value() == "synthetic@example.test"
    assert native_page.evaluate("window.submits") == 0
    assert engine.discovery_errors == []


@pytest.mark.parametrize("family,job,application,other", _NATIVE_JOBS)
def test_native_next_to_another_requisition_stops_before_its_fields_are_written(
    native_page, family, job, application, other,
):
    import json

    first = ("<label>First name<input id='first' required></label>"
             f"<button type='button' onclick='location.href={json.dumps(other)}'>Next</button>")
    second = "<label>Email<input id='email' type='email'></label><button type='submit'>Submit application</button>"
    native_page.route(job, lambda route: route.fulfill(body=first, content_type="text/html"))
    native_page.route(other, lambda route: route.fulfill(body=second, content_type="text/html"))
    native_page.goto(job)
    engine = AutofillEngine(native_page, AutofillSettings(
        dry_run=False, fill_all_pages=True, auto_continue=True, max_pages=3,
    ))
    actions = engine.run({"first name": "Morgan", "email": "synthetic@example.test"})
    assert len(actions) == 1 and actions[0].status is FieldStatus.FILLED
    native_page.locator("#email").wait_for()
    assert native_page.locator("#email").input_value() == ""
    assert engine.discovery_errors == ["application_scope_changed_requires_review"]
