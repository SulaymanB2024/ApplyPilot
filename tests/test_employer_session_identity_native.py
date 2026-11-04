# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Actual native contexts follow the current effective applicant account."""
from contextlib import contextmanager
from urllib.parse import urlsplit

import pytest
from test_account_session_native import _READ, _SEED
from test_account_session_native import native_browser as native_browser  # noqa: PLC0414
from test_employer_runtime import JOB, _configure, _entry, _policies, _posting

from applypilot import config
from applypilot.accounts.sessions import SessionStore
from applypilot.autopilot import runtime
from applypilot.autopilot.employer_policy import account_namespace
from applypilot.platforms import resolve_platform


@pytest.mark.parametrize("change", ["profile", "application_value", "application_flag"])
def test_native_runtime_never_restores_a_previous_effective_applicant(native_browser, tmp_path, monkeypatch, change):
    emails = ("first@example.test", "second@example.test", "third@example.test")
    _configure(tmp_path, monkeypatch, automatic_employer_accounts=True, use_application_email=change != "profile",
               application_email=emails[1], auto_submit=False, daily_submit_cap=0)
    match = resolve_platform(JOB)
    _policies(tmp_path, {account_namespace(match): _entry()})
    config.PROFILE_PATH.write_text(config.PROFILE_PATH.read_text().replace("synthetic@example.test", emails[0]))
    host = urlsplit(JOB).hostname
    sessions = SessionStore(tmp_path)

    def context(options=None):
        value = native_browser.new_context(service_workers="block", **(options or {}))
        value.route("**/*", lambda route: route.fulfill(status=200, content_type="text/html",
                    body="<!doctype html><title>Synthetic account</title>"))
        return value

    for index, email in enumerate(emails):
        seeded = context()
        try:
            page = seeded.new_page()
            page.goto(JOB)
            page.evaluate(_SEED, "account-" + str(index))
            seeded.add_cookies([{"name": "fixture-account", "value": str(index), "url": "https://" + host + "/",
                                 "secure": True, "httpOnly": True, "sameSite": "Lax"}])
            sessions.save(seeded, host, namespace=account_namespace(match), account_email=email)
        finally:
            seeded.close()

    @contextmanager
    def browser(**options):
        restored = context(options)
        try:
            yield restored.new_page()
        finally:
            restored.close()

    monkeypatch.setattr(runtime, "_browser", browser)
    runner = runtime.build_runner()

    def assert_account(index):
        with runner.browser_context.for_job(_posting()) as restored:
            restored.goto(JOB)
            assert restored.evaluate(_READ) == "account-" + str(index)
            assert [cookie["value"] for cookie in restored.context.cookies() if cookie["name"] == "fixture-account"] == [str(index)]

    assert_account(0 if change == "profile" else 1)
    if change == "profile":
        runner.profile = runner.profile.model_copy(update={"contact": runner.profile.contact.model_copy(
            update={"email": emails[2]})})
        assert_account(2)
    elif change == "application_value":
        runner.settings.model_copy(update={"application_email": emails[2]}).save(tmp_path)
        runner = runtime.build_runner()
        assert_account(2)
    else:
        runner.settings.model_copy(update={"use_application_email": False}).save(tmp_path)
        runner = runtime.build_runner()
        assert_account(0)
