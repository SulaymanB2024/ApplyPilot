# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Cloud-only, invented offline account pages. Never touches a public employer."""
from __future__ import annotations

import json
import time
from dataclasses import replace
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from applypilot.accounts import AccountFlow, AccountPolicy, CredentialRecord, FileCredentialStore, VerificationLinkRule
from applypilot.accounts.credentials import SecretPassword, generate_password
from applypilot.accounts.email_verify import VerificationMessage
from applypilot.autopilot import fill_guard
from applypilot.platforms import ReviewedSourceBinding, resolve_platform

JOB = "https://employer.example/jobs/42"
LINK = "https://employer.example/tenant/acme/verify?token=synthetic"
RULE = VerificationLinkRule("employer.example", r"/tenant/acme/verify")
APPROVAL = {"approved": True, "job_url": JOB, "account_step_allowed": True}
PROFILE = SimpleNamespace(contact=SimpleNamespace(email="morgan@example.test", first_name="Morgan", last_name="Example"))
ACCOUNT_ACTIONS = tuple("https://employer.example/accounts/" + action for action in ("create", "login", "verify"))
ACCOUNT_BINDING = resolve_platform(JOB, ReviewedSourceBinding(
    employer_id="acme", posting_id="42", canonical_job_url=JOB, auth_urls=ACCOUNT_ACTIONS, reviewed=True,
))
assert ACCOUNT_BINDING is not None
POLICY = AccountPolicy(("employer.example",), ("employer.example",), ("mail.employer.example",), (RULE,),
                       otp_pattern=r"Code: (\d{6})", url_validator=ACCOUNT_BINDING.permits)
APPLICATION = """<h1>Job application</h1><form data-application onsubmit="window.applicationSubmissions++;event.preventDefault()">
<label>First name<input name=firstName></label><label>Resume<input type=file></label><button type=submit>Submit application</button>
</form><script>window.applicationSubmissions=0</script>"""
CREATE = """<h1>Create Account</h1><form method=post action=/accounts/create>
<label>Email<input type=email></label><label>Password<input type=password></label>
<label>Confirm password<input type=password></label>{terms}<button type=submit>Create Account</button></form>"""


def test_fixture_account_policy_allows_only_reviewed_job_and_auth_destinations():
    assert POLICY.url_validator(JOB, "application")
    assert AccountFlow._trust(LINK, JOB, POLICY)
    for target in ACCOUNT_ACTIONS:
        assert POLICY.url_validator(target, "auth")
        assert not POLICY.url_validator(target, "application")
        assert AccountFlow._trust(target, JOB, POLICY)
    for target in (
        "https://other.example/accounts/create",
        "https://employer.example/tenant/other/accounts/create",
        "https://employer.example/accounts/create?company=other",
        "https://employer.example/accounts/create?jobId=43",
        "https://employer.example/accounts/create?redirect=https://other.example",
        "https://employer.example/jobs/43",
        "https://employer.example/tenant/other/verify?token=synthetic",
    ):
        assert not POLICY.url_validator(target, "auth")
        assert not AccountFlow._trust(target, JOB, POLICY)


class Mailbox:
    configured = True
    def __init__(self, *, otp=False):
        self.requests, self.otp = [], otp
    def wait_for_verification(self, request):
        self.requests.append(request)
        return VerificationMessage("7", datetime.now(timezone.utc), None if self.otp else LINK,
                                   SecretPassword("123456") if self.otp else None)


class CachedResponse:
    def __init__(self, url, status, headers, body):
        self.url, self.status, self.headers, self._body = url, status, headers, body
    def body(self): return self._body
    def dispose(self): pass


@pytest.fixture
def page(monkeypatch):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
        context = browser.new_context()
        tab = context.new_page()
        tab._verification_http, tab._verification_calls = {}, []
        def get(url, **kwargs):
            assert kwargs["max_redirects"] == 0
            tab._verification_calls.append(url)
            status, headers, body = tab._verification_http[url]
            return CachedResponse(url, status, headers, body.encode())
        monkeypatch.setattr(context.request, "get", get)
        yield tab
        context.close()
        browser.close()


def mount(page, markup, *, verification=APPLICATION):
    page._verification_http[LINK] = (200, {"content-type": "text/html"}, verification)
    def route(route):
        if route.request.url == JOB:
            route.fulfill(status=200, content_type="text/html", body=markup)
        elif route.request.url == LINK:
            route.fulfill(status=200, content_type="text/html", body=verification)
        else:
            route.abort()
    page.route("**/*", route)
    fill_guard.install(page)
    page.goto(JOB)


def test_native_signup_link_clears_gate_persists_session_and_keeps_application_submit_denied(page, tmp_path):
    markup = CREATE.format(terms="") + """<script>
      document.querySelector('form').addEventListener('submit', e => { e.preventDefault();
        document.body.innerHTML='<h1>Verify your email</h1><p>Check your email</p>'; });
    </script>"""
    mount(page, markup)
    mailbox = Mailbox()
    flow = AccountFlow(app_dir=tmp_path, mailbox=mailbox)
    result = flow.run(page, PROFILE, JOB, APPROVAL, account_policy=POLICY)
    assert result.status == "verified"
    record = flow.credentials.load("employer.example", PROFILE.contact.email)
    assert record.state == "active" and record.signup_attempts == 1
    assert len(mailbox.requests) == 1 and flow.sessions.exists("employer.example", account_email=PROFILE.contact.email)
    assert page._verification_calls == [LINK]
    page.get_by_role("button", name="Submit application").click()
    assert page.evaluate("window.applicationSubmissions") == 0
    assert fill_guard.blocked_attempts(page) == 1


def test_native_foreign_tenant_account_action_is_rejected_before_credentials_are_filled(page, tmp_path):
    markup = CREATE.format(terms="").replace("action=/accounts/create", "action=/tenant/other/accounts/create")
    mount(page, markup)
    mailbox = Mailbox()
    flow = AccountFlow(app_dir=tmp_path, mailbox=mailbox)
    result = flow.run(page, PROFILE, JOB, APPROVAL, account_policy=POLICY)
    assert result.status == "account_form_scope_untrusted"
    assert page.locator("input[type=email]").input_value() == ""
    assert page.locator("input[type=password]").evaluate_all("inputs => inputs.every(input => input.value === '')")
    assert flow.credentials.load("employer.example", PROFILE.contact.email).signup_submitted is False
    assert mailbox.requests == []
    assert not (tmp_path / "sessions").exists()


def test_native_signup_email_otp_uses_exact_form_without_releasing_application_submit(page, tmp_path):
    verify = """<h1>Verify your email</h1><form method=post action=/accounts/verify>
      <label>Verification code<input autocomplete=one-time-code name=verificationCode></label>
      <button type=submit>Verify email</button></form>"""
    markup = CREATE.format(terms="") + """<script>
      window.accountSteps=0;
      document.querySelector('form').addEventListener('submit', e => {e.preventDefault();window.accountSteps++;
        document.body.innerHTML=%s;
        document.querySelector('form').addEventListener('submit', e => {e.preventDefault();window.accountSteps++;
          if(document.querySelector('input').value === '123456') document.body.innerHTML=%s; });
      });
    </script>""" % (json.dumps(verify), json.dumps(APPLICATION).replace("</", "<\\/"))
    mount(page, markup)
    flow = AccountFlow(app_dir=tmp_path, mailbox=Mailbox(otp=True))
    assert flow.run(page, PROFILE, JOB, APPROVAL, account_policy=POLICY).status == "verified"
    assert page.evaluate("window.accountSteps") == 2
    page.get_by_role("button", name="Submit application").click()
    # The nested HTML script does not execute on innerHTML assignment.
    assert page.evaluate("window.__applypilotFillGuard.allowed") is False
    assert fill_guard.blocked_attempts(page) == 1


def test_native_unchanged_sign_in_is_not_successful_or_retried(page, tmp_path):
    markup = """<h1>Sign In</h1><form method=post action=/accounts/login onsubmit="event.preventDefault();window.loginAttempts++">
      <label>Email<input type=email></label><label>Password<input type=password></label><button type=submit>Sign In</button>
      </form><script>window.loginAttempts=0</script>"""
    mount(page, markup)
    store = FileCredentialStore(tmp_path)
    store.save("employer.example", PROFILE.contact.email, CredentialRecord(generate_password(), state="active"))
    result = AccountFlow(app_dir=tmp_path, credential_store=store, mailbox=Mailbox()).run(
        page, PROFILE, JOB, APPROVAL, account_policy=POLICY, deadline=time.monotonic() + 2)
    assert result.status == "sign_in_unconfirmed"
    assert page.evaluate("window.loginAttempts") == 1
    assert not (tmp_path / "sessions").exists()


def test_native_account_terms_require_an_explicit_exact_label_policy(page, tmp_path):
    terms = '<label><input type=checkbox required>I agree to account terms</label>'
    markup = CREATE.format(terms=terms) + """<script>window.accountAttempts=0;
      document.querySelector('form').addEventListener('submit', e => {e.preventDefault();window.accountAttempts++;
        document.body.innerHTML='<h1>Verify your email</h1>';});</script>"""
    mount(page, markup)
    flow = AccountFlow(app_dir=tmp_path, mailbox=Mailbox())
    assert flow.run(page, PROFILE, JOB, APPROVAL, account_policy=POLICY).status == "account_terms_require_policy"
    assert page.evaluate("window.accountAttempts") == 0
    assert flow.credentials.load("employer.example", PROFILE.contact.email).signup_submitted is False
    allowed = replace(POLICY, allowed_terms=("I agree to account terms",))
    assert flow.run(page, PROFILE, JOB, APPROVAL, account_policy=allowed).status == "verified"


@pytest.mark.parametrize("with_middle", [False, True])
def test_native_verification_redirect_to_an_external_site_is_aborted_before_its_request(page, tmp_path, with_middle):
    markup = CREATE.format(terms="") + """<script>
      document.querySelector('form').addEventListener('submit', e => {e.preventDefault();
        document.body.innerHTML='<h1>Verify your email</h1>';});</script>"""
    mount(page, markup)
    middle, foreign = "https://employer.example/tenant/acme/continue", "https://external.example/steal"
    page._verification_http[LINK] = (302, {"location": middle if with_middle else foreign}, "")
    page._verification_http[middle] = (302, {"location": foreign}, "")
    policy = replace(POLICY, verification_links=(VerificationLinkRule("employer.example", r"/tenant/acme/(?:verify|continue)"),))
    result = AccountFlow(app_dir=tmp_path, mailbox=Mailbox()).run(page, PROFILE, JOB, APPROVAL, account_policy=policy)
    assert result.status == "verification_redirect_untrusted"
    assert page.url != foreign and foreign not in page._verification_calls
    assert page._verification_calls == [LINK, middle] if with_middle else page._verification_calls == [LINK]
