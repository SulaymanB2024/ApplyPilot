# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
from __future__ import annotations

from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

from applypilot.autofill.entry import open_embedded_entry


FIXTURE = Path(__file__).parent / "fixtures" / "forms" / "embedded_entry.html"
FRAME_HTML = """<!doctype html><html><body>
<form><label for=name>Full name</label><input id=name></form>
</body></html>"""


@pytest.fixture
def browser():
    with sync_playwright() as playwright:
        instance = playwright.chromium.launch(headless=True)
        yield instance
        instance.close()


def test_opens_the_single_apply_entry_and_returns_greenhouse_frame(browser) -> None:
    context = browser.new_context()
    requests: list[str] = []

    def abort_network(route) -> None:
        requests.append(route.request.url)
        if route.request.url == "https://job-boards.greenhouse.io/local-fixture":
            route.fulfill(status=200, content_type="text/html", body=FRAME_HTML)
        else:
            route.abort()

    context.route("**/*", abort_network)
    page = context.new_page()
    page.set_content(FIXTURE.read_text())

    frame = open_embedded_entry(page)

    assert frame is not None
    assert frame.url == "https://job-boards.greenhouse.io/local-fixture"
    assert frame.get_by_label("Full name").count() == 1
    assert requests == ["https://job-boards.greenhouse.io/local-fixture"]
    context.close()


def test_refuses_submit_sign_in_and_off_domain_entries(browser) -> None:
    unsafe_pages = (
        '<form><button type="submit" onclick="window.activated=true">Apply</button></form>',
        '<a href="/account/sign-in" onclick="window.activated=true">Apply now</a>',
        '<a href="https://evil.example/apply" onclick="window.activated=true">Apply for this job</a>',
    )
    for html in unsafe_pages:
        page = browser.new_page()
        page.set_content(html)
        assert open_embedded_entry(page, timeout_ms=100) is None
        assert page.evaluate("window.activated === true") is False
        page.close()


def test_aborts_all_network_while_refusing_unsafe_entries(browser) -> None:
    context = browser.new_context()
    requested: list[str] = []
    context.route("**/*", lambda route: (requested.append(route.request.url), route.abort()))
    page = context.new_page()
    page.set_content('<a href="https://outside.example/apply">Apply</a>')

    assert open_embedded_entry(page, timeout_ms=100) is None
    assert requested == []
    context.close()
