# SPDX-License-Identifier: AGPL-3.0-only
"""Synthetic browser coverage for native ownership of button choices."""
import pytest

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldStatus
from applypilot.autofill.engine import _READ_SCRIPT
from applypilot.autopilot import fill_guard


URL = "https://application.example.test/choice"


@pytest.mark.parametrize(("widget", "behavior"), [
    ("ashby", "unrelated"),
    ("pressed", "unrelated"),
    ("ashby", "duplicate"),
    ("ashby", "implicit-submit"),
    ("ashby", "disabled"),
    ("ashby", "covered"),
    ("ashby", "replace-option"),
    ("ashby", "replace-group"),
    ("ashby", "replace-after-write"),
    ("pressed", "change-question-after-write"),
    ("pressed", "does-not-commit"),
])
def test_button_choice_binds_owned_option_through_activation_and_readback(monkeypatch, widget, behavior):
    from playwright.sync_api import sync_playwright

    monkeypatch.setenv("PYTHON_KEYRING_BACKEND", "keyring.backends.fail.Keyring")
    monkeypatch.delenv("APPLYPILOT_KEYCHAIN", raising=False)
    ashby = widget == "ashby"
    group = 'class="ashby-application-form-input-yesno"' if ashby else 'role="group"'
    yes_option = 'data-option="yes"' if ashby else ""
    no_option = 'data-option="no"' if ashby else ""
    no_type = "" if behavior == "implicit-submit" else 'type="button"'
    disabled = "disabled" if behavior == "disabled" else ""
    extra = ""
    if behavior in {"unrelated", "does-not-commit"}:
        extra = '<aside><button id="helper" type="button" aria-pressed="true">No</button></aside>'
    if behavior == "duplicate":
        extra = '<button id="duplicate" data-option="duplicate" type="button" aria-pressed="false">No</button>'
    commit = "false" if behavior == "does-not-commit" else "true"
    cover = '<div style="position:fixed;inset:0;z-index:100"></div>' if behavior == "covered" else ""
    html = f"""<!doctype html><link rel="icon" href="data:,">
    <form id="application">
      <span id="question">Choose a response</span>
      <div id="choice" {group} aria-labelledby="question">
        <button id="yes" type="button" {yes_option} aria-pressed="false">Yes</button>
        <button id="no" {no_type} {no_option} {disabled} aria-pressed="false">No</button>
        {extra}
      </div>
      <button id="neighbor" type="button">No</button>
      <button id="submit" type="submit">Submit application</button>
    </form>
    {cover}
    <script>
      window.fixtureClicks = [];
      window.fixtureSubmits = 0;
      document.addEventListener('click', event => {{
        const button = event.target.closest('button');
        if (!button) return;
        window.fixtureClicks.push(button.id);
        if (button.id === 'no' && {commit}) button.setAttribute('aria-pressed', 'true');
      }});
      document.getElementById('application').addEventListener('submit', event => {{
        event.preventDefault();
        window.fixtureSubmits++;
      }});
    </script>"""

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
        context = browser.new_context(service_workers="block", ignore_https_errors=False)
        page = context.new_page()
        requests = []

        def respond(route):
            request = (route.request.method, route.request.url)
            requests.append(request)
            if request == ("GET", URL):
                route.fulfill(status=200, content_type="text/html", body=html)
            else:
                route.abort()

        context.route("**/*", respond)
        fill_guard.install(page)
        page.goto(URL, wait_until="domcontentloaded")
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        choice, = [field for field in engine.discover() if field.control_type == "button-choice"]
        if behavior in {"replace-option", "replace-group"}:
            scroll = engine._scroll_to_field
            replaced = "#no" if behavior == "replace-option" else "#choice"

            def replace_during_scroll(frame, selector):
                scroll(frame, selector)
                frame.evaluate("selector => { const node = document.querySelector(selector); "
                               "node.replaceWith(node.cloneNode(true)); }", replaced)

            monkeypatch.setattr(engine, "_scroll_to_field", replace_during_scroll)

        action = engine._write(choice, "No")
        if behavior in {"unrelated", "replace-after-write", "change-question-after-write"}:
            assert (action.status, action.observed) == (FieldStatus.FILLED, "No")
            if behavior == "unrelated":
                assert page.evaluate(_READ_SCRIPT, [choice.selector]) == {"found": True, "value": "No"}
            if behavior == "replace-after-write":
                page.evaluate("() => { const group = document.getElementById('choice'); "
                              "group.replaceWith(group.cloneNode(true)); }")
            if behavior == "change-question-after-write":
                page.locator("#question").evaluate("label => label.textContent = 'Choose a different response'")
            current, = [field for field in engine.discover() if field.control_type == "button-choice"]
            if behavior == "change-question-after-write":
                assert current.label == "Choose a different response"
                assert current.options == choice.options
            verify = engine.verify(current, "No")
            assert verify.status == (FieldStatus.FILLED if behavior == "unrelated" else FieldStatus.FAILED)
            assert page.evaluate("window.fixtureClicks") == ["no"]
        elif behavior == "does-not-commit":
            assert (action.status, action.observed) == (FieldStatus.FAILED, None)
            assert page.evaluate("window.fixtureClicks") == ["no"]
        else:
            assert action.status == FieldStatus.NEEDS_REVIEW
            assert page.evaluate("window.fixtureClicks") == []
        assert requests == [("GET", URL)]
        assert page.evaluate("window.fixtureSubmits") == 0
        assert fill_guard.blocked_attempts(page) == 0
        context.close()
        browser.close()
