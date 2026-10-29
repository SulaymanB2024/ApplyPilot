"""Offline browser tests for extension page filling.

Copyright (C) 2026 ApplyPilot contributors
SPDX-License-Identifier: AGPL-3.0-only
"""

from __future__ import annotations

from pathlib import Path

import pytest
from playwright.sync_api import Page, sync_playwright


ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def page():
    """Use the repository's explicit Playwright dependency without a plugin."""
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        browser_page = browser.new_page()
        yield browser_page
        browser.close()


def _load(page: Page, html: str) -> None:
    page.set_content(html)
    page.evaluate("""globalThis.chrome = {
      storage: {local: {get: async () => ({continuousFill: true, autoContinue: true})}},
      runtime: {
        onMessage: {listeners: [], addListener(listener) { this.listeners.push(listener); }},
        async sendMessage(message) {
          globalThis.companionMessages = [...(globalThis.companionMessages || []), message];
          if (message.type === "APPLYPILOT_PLAN") {
            const field = message.payload.fields[0];
            return {plan: {sha256: "abc", actions: []}, values: {[field.field_id]: "Morgan Example"},
              documents: {}, settings: {auto_continue: true, continuous_fill: true}};
          }
          if (message.type === "APPLYPILOT_RESULTS") return {application_id: "draft-1"};
          throw new Error(`Unexpected message: ${message.type}`);
        }
      }
    }""")
    for relative in ("generated/discover.js", "generated/write.js", "generated/read.js", "content/fill.js"):
        page.add_script_tag(path=str(ROOT / "extension" / relative))


def test_fill_is_verified_and_submit_is_never_clicked(page: Page) -> None:
    _load(page, """<form><label for='name'>Full name</label><input id='name'>
        <button id='submit' type='submit'>Submit application</button></form>
        <script>window.submitted=false;document.querySelector('form').onsubmit=e=>{e.preventDefault();window.submitted=true}</script>""")

    result = page.evaluate("ApplyPilotExtension.fill()")
    assert page.locator("#name").input_value() == "Morgan Example"
    assert result["states"][0]["status"] == "filled"
    assert page.evaluate("window.submitted") is False
    assert page.evaluate("companionMessages.map(message => message.type)") == ["APPLYPILOT_PLAN", "APPLYPILOT_RESULTS"]


def test_double_injection_keeps_state_and_one_message_listener(page: Page) -> None:
    _load(page, "<label for='name'>Full name</label><input id='name'>")
    first = page.evaluate("ApplyPilotExtension.fill()")
    page.add_script_tag(path=str(ROOT / "extension" / "content" / "fill.js"))
    assert page.evaluate("chrome.runtime.onMessage.listeners.length") == 1
    assert page.evaluate("ApplyPilotExtension.getState()") == first


def test_sign_in_page_stops_before_companion_request(page: Page) -> None:
    _load(page, "<h1>Sign in</h1><label>Email<input type='email'></label><label>Password<input type='password'></label>")
    requests: list[str] = []
    page.on("request", lambda request: requests.append(request.url))
    result = page.evaluate("ApplyPilotExtension.fill()")
    assert result["states"] == [{"field_id": "account", "question": "Account step", "status": "needs_review", "reason": "Sign in yourself, then press Scan"}]
    assert not any("127.0.0.1:47821" in url for url in requests)
    assert page.locator('input[type="password"]').input_value() == ""
