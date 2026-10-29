# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from benchmarks.public_postings.guard_policy import TypeaheadGuardPolicy
from applypilot.autofill import AutofillEngine, AutofillSettings, FieldStatus


class Request:
    def __init__(self, url: str, *, method: str = "GET", navigation: bool = False,
                 body: str | None = None) -> None:
        self.url = url
        self.method = method
        self.post_data = body
        self._navigation = navigation

    def is_navigation_request(self) -> bool:
        return self._navigation


def test_typeahead_policy_is_default_off_and_get_only() -> None:
    url = "https://jobs.lever.co/searchLocations?text=San%20Francisco"
    assert not TypeaheadGuardPolicy().allows(Request(url))
    policy = TypeaheadGuardPolicy(enabled=True)
    assert policy.allows(Request(url))
    assert not policy.allows(Request(url, method="POST"))
    assert not policy.allows(Request(url, navigation=True))
    assert not policy.allows(Request("https://unknown.example/searchLocations?text=x"))
    assert not policy.allows(Request(url, body="unexpected"))


def test_allowed_request_is_recorded_without_query_text() -> None:
    policy = TypeaheadGuardPolicy(enabled=True)
    called: list[str] = []
    route = SimpleNamespace(request=Request("https://jobs.lever.co/searchLocations?text=Austin"),
                            continue_=lambda: called.append("continue"), abort=lambda: called.append("abort"))
    policy.handle(route)
    assert called == ["continue"]
    assert policy.ledger == [{
        "method": "GET",
        "origin_path": "https://jobs.lever.co/searchLocations",
        "query_sha256": "43b81dd3b91caadb9ad85161592320037818d5126f2a2bc186755a6caba2e016",
    }]


def test_typeahead_policy_rejects_changed_origins_and_credentials() -> None:
    policy = TypeaheadGuardPolicy(enabled=True)
    for url in (
        "http://jobs.lever.co/searchLocations",
        "https://user:password@jobs.lever.co/searchLocations",
        "https://jobs.lever.co:8443/searchLocations",
        "https://jobs.lever.co:invalid/searchLocations",
        "https://jobs.lever.co/searchLocations#unexpected",
        "https://jobs.lever.co.evil.example/searchLocations",
        "https://jobs.ashbyhq.com/api/non-user-graphql?op=OtherOperation",
        "https://jobs.ashbyhq.com/api/non-user-graphql?op=ApiAutocompleteGeoLocation&op=OtherOperation",
    ):
        assert not policy.allows(Request(url)), url
    assert policy.allows(Request("https://jobs.lever.co:443/searchLocations"))


def test_offline_location_typeahead_is_selected_and_verified() -> None:
    from playwright.sync_api import sync_playwright

    fixture = Path(__file__).parent / "fixtures/forms/location_typeahead.html"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.route("https://jobs.lever.co/searchLocations?*", lambda route: route.fulfill(
            status=200, content_type="application/json", body=(
                '[{"id":"wrong","name":"Austin, Ontario, Canada"},'
                '{"id":"sf-ca-us","name":"San Francisco, California, United States"}]'
            )))
        page.goto(fixture.as_uri())
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        actions = engine.fill({"current location": "San Francisco, California, United States"})
        filled = [action for action in actions if action.status == FieldStatus.FILLED]
        assert len(filled) == 1
        assert filled[0].observed == "San Francisco, California, United States"
        assert engine.verify(filled[0].field, filled[0].expected).status == FieldStatus.FILLED
        browser.close()
