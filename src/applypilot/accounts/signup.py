# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Approval-bound Workday-style signup and sign-in flow."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Mapping
from urllib.parse import urlsplit

from applypilot.tracker.store import canonicalize_url

from .credentials import generate_password, load_password, save_password
from .email_verify import verify_email
from .sessions import SessionStore


@dataclass(frozen=True)
class AccountResult:
    status: str
    host: str
    detail: str = ""


def _approved(approval: Mapping[str, Any] | None, job_url: str) -> bool:
    if not approval or approval.get("approved") is not True:
        return False
    try:
        same_job = canonicalize_url(str(approval.get("job_url", ""))) == canonicalize_url(job_url)
    except (TypeError, ValueError):
        return False
    allowed = approval.get("account_step_allowed", approval.get("allow_account_creation", approval.get("accounts", False)))
    if isinstance(allowed, Mapping):
        allowed = allowed.get("approved", allowed.get("allowed", False))
    return same_job and allowed is True


def _captcha(page: Any) -> bool:
    for frame in page.frames:
        value = " ".join((str(getattr(frame, "url", "")), str(getattr(frame, "name", "")))).casefold()
        if any(word in value for word in ("captcha", "recaptcha", "hcaptcha", "turnstile")):
            return True
    return bool(page.locator("iframe[src*='captcha'], iframe[src*='turnstile'], .g-recaptcha, .h-captcha, [data-sitekey]").count())


def _fill_first(page: Any, selectors: tuple[str, ...], value: str) -> bool:
    for selector in selectors:
        item = page.locator(selector).first
        if item.count() and item.is_visible():
            item.fill(value)
            return True
    return False


class AccountFlow:
    def __init__(self, *, app_dir=None, tracker: Any = None, verification_hosts: tuple[str, ...] = ()) -> None:
        self.sessions = SessionStore(app_dir)
        self.tracker = tracker
        self.verification_hosts = verification_hosts

    def _record(self, result: AccountResult, job_url: str) -> None:
        if self.tracker is None:
            return
        payload = {"job_url": job_url, "account_status": result.status, "tenant_host": result.host,
                   "detail": result.detail}
        method = getattr(self.tracker, "record_account_status", None) or getattr(self.tracker, "record_event", None)
        if method:
            method(payload)

    def run(self, page: Any, profile: Any, job_url: str, approval: Mapping[str, Any] | None, *, policy=None) -> AccountResult:
        host = (urlsplit(job_url).hostname or urlsplit(str(page.url)).hostname or "").casefold()
        if not _approved(approval, job_url):
            result = AccountResult("approval_required", host, "exact-job account approval required")
            self._record(result, job_url)
            return result
        if _captcha(page):
            result = AccountResult("captcha_skipped", host, "CAPTCHA requires applicant action")
            self._record(result, job_url)
            return result
        email_address = str(profile.contact.email)
        password = load_password(host, email_address)
        known_account = password is not None
        if password is None:
            password = generate_password(policy)
            save_password(host, email_address, password)
        started = datetime.now(timezone.utc)
        password_input = page.locator("input[type=password]")
        heading = " ".join(page.locator("h1,h2,[role=heading]").all_inner_texts()).casefold()
        if known_account and "create" in heading:
            sign_in_control = page.get_by_role("link", name="Sign In", exact=False)
            if not sign_in_control.count():
                sign_in_control = page.get_by_role("button", name="Sign In", exact=False)
            if sign_in_control.count():
                sign_in_control.first.click()
                page.wait_for_load_state("domcontentloaded")
                password_input = page.locator("input[type=password]")
                heading = " ".join(page.locator("h1,h2,[role=heading]").all_inner_texts()).casefold()
        sign_in = "sign in" in heading or (password_input.count() == 1 and "create" not in heading)
        _fill_first(page, ("input[type=email]", "input[name*=email i]", "input[autocomplete=username]"), email_address)
        if not sign_in:
            _fill_first(page, ("input[name*=confirm][name*=email i]", "input[data-automation-id*=verifyEmail]"), email_address)
        password_input.first.fill(password.reveal())
        if not sign_in and password_input.count() > 1:
            password_input.nth(1).fill(password.reveal())
        if not sign_in:
            terms = page.locator("input[type=checkbox][name*=term i], input[type=checkbox][id*=term i]")
            if terms.count() and not terms.first.is_checked():
                terms.first.check()
        label = "Sign In" if sign_in else "Create Account"
        page.get_by_role("button", name=label, exact=False).click()
        page.wait_for_load_state("domcontentloaded")
        if _captcha(page):
            result = AccountResult("captcha_skipped", host, "CAPTCHA requires applicant action")
        else:
            body = page.locator("body").inner_text().casefold()
            if any(text in body for text in ("verify your email", "verification email", "check your email")):
                verify_email(page, host, host, started, known_verification_hosts=self.verification_hosts)
                result = AccountResult("verified", host)
            else:
                result = AccountResult("signed_in" if sign_in else "account_created", host)
            self.sessions.save(page.context, host)
        self._record(result, job_url)
        return result
