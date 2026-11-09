# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Bounded, exact-job account actions with injected unattended services."""
from __future__ import annotations

import hashlib
import json
import re
import secrets
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping
from urllib.parse import urljoin, urlsplit, urlunsplit

from applypilot.autofill.challenge import challenge_shown
from applypilot.tracker.store import canonicalize_url

from .credentials import CredentialRecord, CredentialStore, FileCredentialStore, generate_password
from .dom import SHADOW_ELEMENTS
from .email_verify import MailboxClient, VerificationLinkRule, VerificationRequest
from .identity import normalize_account_email
from .sessions import SessionStore


@dataclass(frozen=True)
class AccountResult:
    status: str
    host: str
    detail: str = ""


@dataclass(frozen=True)
class AccountPolicy:
    application_hosts: tuple[str, ...] = ()
    auth_hosts: tuple[str, ...] = ()
    sender_domains: tuple[str, ...] = ()
    verification_links: tuple[VerificationLinkRule, ...] = ()
    allowed_terms: tuple[str, ...] = ()
    otp_pattern: str | None = None
    verification_subject_pattern: str = r"(?i)\b(?:verify|verification|confirm|activate|activation|one[- ]time|security code)\b"
    url_validator: Callable[[str, str], bool] | None = field(default=None, repr=False, compare=False)
    tenant_namespace: str = ""
    auth_endpoints: tuple[str, ...] = ()


class AccountError(RuntimeError):
    pass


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


def _host(url: str) -> str:
    try:
        parsed = urlsplit(url)
        if parsed.scheme != "https" or parsed.username or parsed.password or parsed.port not in {None, 443}:
            return ""
        return (parsed.hostname or "").casefold().rstrip(".")
    except ValueError:
        return ""


def _safe(url: str, hosts: tuple[str, ...]) -> bool:
    return bool(_host(url) and _host(url) in {item.casefold().rstrip(".") for item in hosts})


def _guard(page: Any, **kwargs):
    from applypilot.autopilot import fill_guard
    method = getattr(fill_guard, "account_action", None)
    if method is None:
        raise AccountError("account_guard_unavailable")
    return method(page, **kwargs)


def _timeout(deadline: float | None) -> int:
    remaining = (deadline - time.monotonic()) if deadline is not None else 10.0
    if remaining <= 0:
        raise AccountError("account_deadline_exceeded")
    return max(1, int(min(10.0, remaining) * 1000))


@dataclass(frozen=True, repr=False)
class _VerificationDocument:
    url: str
    status: int
    headers: dict[str, str]
    body: bytes


def _navigation_key(url: str) -> str:
    parsed = urlsplit(url)
    return urlunsplit(("https", _host(url), parsed.path or "/", parsed.query, ""))


def _verification_document(page: Any, link: str, permitted: Callable[[str], bool],
                           deadline: float | None) -> _VerificationDocument:
    """Consume a token once; APIRequestContext shares this browser's cookie jar.

    Browser routing does not intercept HTTP redirect hops. Disable automatic
    redirect handling in the transport and check every Location *before* fetching.
    """
    current, visited = link, set()
    for hop in range(6):
        if not permitted(current) or any(ord(char) < 32 for char in current):
            raise AccountError("verification_redirect_untrusted")
        key = _navigation_key(current)
        if key in visited:
            raise AccountError("verification_redirect_loop")
        visited.add(key)
        response = page.context.request.get(current, max_redirects=0,
                                            timeout=_timeout(deadline), fail_on_status_code=False)
        try:
            # This also catches an incorrectly configured/injected transport.
            if _navigation_key(response.url) != key:
                raise AccountError("verification_redirect_untrusted")
            headers = {name.casefold(): value for name, value in response.headers.items()}
            if response.status in {301, 302, 303, 307, 308}:
                location = headers.get("location")
                if not location:
                    raise AccountError("verification_redirect_missing_location")
                target = urljoin(current, location)
                if not permitted(target) or any(ord(char) < 32 for char in target):
                    raise AccountError("verification_redirect_untrusted")
                if hop == 5:
                    raise AccountError("verification_redirect_limit")
                current = target
                continue
            if not 200 <= response.status < 300:
                raise AccountError("email_verification_unconfirmed")
            content_type = headers.get("content-type", "").split(";", 1)[0].strip()
            if content_type not in {"text/html", "application/xhtml+xml"}:
                raise AccountError("verification_document_unsupported")
            try:
                if int(headers.get("content-length", "0")) > 4_194_304:
                    raise AccountError("verification_document_too_large")
            except ValueError:
                raise AccountError("verification_document_unsupported") from None
            body = response.body()
            if len(body) > 4_194_304:
                raise AccountError("verification_document_too_large")
            # APIRequestContext has already applied Set-Cookie. Its body is
            # decoded; do not replay transfer encoding or stale byte lengths.
            headers = {name: value for name, value in headers.items() if name not in {
                "content-length", "content-encoding", "transfer-encoding", "connection", "set-cookie", "refresh",
            }}
            return _VerificationDocument(key, response.status, headers, body)
        finally:
            response.dispose()
    raise AccountError("verification_redirect_limit")


def visit_verification_link(page: Any, link: str, *, link_rules: tuple[VerificationLinkRule, ...],
                            application_hosts: tuple[str, ...], auth_hosts: tuple[str, ...],
                            deadline: float | None = None, guard=None,
                            url_validator: Callable[[str, str], bool] | None = None) -> None:
    if not any(rule.allows(link) for rule in link_rules):
        raise AccountError("verification_link_untrusted")
    denied, delivered = [], []

    def permitted(url: str) -> bool:
        if any(rule.allows(url) for rule in link_rules):
            return True
        if not _safe(url, (*application_hosts, *auth_hosts)):
            return False
        return url_validator(url, "auth") if url_validator else False

    with (guard or _guard)(page, form_selector=None, target_url=link, action="verify_email",
                           allowed_origins=tuple("https://" + host for host in
                                                 (*auth_hosts, *(rule.host for rule in link_rules)))):
        document = _verification_document(page, link, permitted, deadline)

        def route_handler(route, request):
            if request.is_navigation_request():
                # Only this already-fetched terminal document can be delivered.
                # No redirect response or unknown navigation reaches the browser.
                if (request.frame == page.main_frame and request.method == "GET" and not delivered
                        and _navigation_key(request.url) == document.url):
                    delivered.append(True)
                    route.fulfill(status=document.status, headers=document.headers, body=document.body)
                else:
                    denied.append(True)
                    route.abort()
            else:
                route.fallback()

        page.route("**/*", route_handler)
        try:
            try:
                page.goto(document.url, wait_until="domcontentloaded", timeout=_timeout(deadline))
            except Exception:
                if denied:
                    raise AccountError("verification_redirect_untrusted") from None
                raise
            if denied or not delivered or _navigation_key(page.url) != document.url or not permitted(page.url):
                raise AccountError("verification_redirect_untrusted")
        finally:
            page.unroute("**/*", route_handler)


_SURFACE = "() => {" + SHADOW_ELEMENTS + r"""
  const headings = elements.filter(el => el.matches('h1,h2,h3,[role=heading]') && visible(el))
    .map(el => (el.innerText || el.textContent || '').trim().toLowerCase()).join(' ');
  const inputs = elements.filter(el => el.matches('input') && visible(el));
  const passwords = inputs.filter(el => el.type === 'password').length;
  const otp = inputs.some(el => el.autocomplete === 'one-time-code' || /verification|otp|security.?code/i.test(el.name+' '+el.id));
  const messages = elements.filter(el => el.matches('p,[role=alert],[data-automation-id="message"]') && visible(el))
    .map(el => (el.innerText || el.textContent || '').trim().toLowerCase()).join(' ');
  const email = /verify.{0,20}email|email verification|verification email|check your email|confirm.{0,20}email/;
  if(otp || email.test(headings+' '+messages) && !passwords) return 'verify_email';
  if(passwords) return /create|register|sign up/.test(headings) || passwords > 1 ? 'create_account' : 'sign_in';
  if(/authenticator|multi.factor|two.factor|security key/.test(headings)) return 'mfa';
  return null;
}"""

_ACCOUNT_BUTTON = {
    "create_account": re.compile(r"^(?:create(?: an?)? account|register|sign up)$", re.I),
    "sign_in": re.compile(r"^(?:sign in|log in|login)$", re.I),
    "verify_email": re.compile(r"^(?:verify(?: email| code)?|confirm(?: email| code)?|continue)$", re.I),
}


class AccountFlow:
    def __init__(self, *, app_dir: Path | None = None, tracker: Any = None,
                 verification_hosts: tuple[str, ...] = (), credential_store: CredentialStore | None = None,
                 mailbox: MailboxClient | None = None, sessions: SessionStore | None = None,
                 policy_resolver: Callable[[str], AccountPolicy] | None = None, guard=None) -> None:
        self.app_dir = app_dir
        self.credentials = credential_store or FileCredentialStore(app_dir)
        self.sessions = sessions or SessionStore(app_dir)
        self._mailbox = mailbox
        self.tracker, self.policy_resolver, self.guard = tracker, policy_resolver, guard or _guard
        # Compatibility argument is intentionally not promoted to verification trust.
        self.verification_hosts = verification_hosts

    def _record(self, result: AccountResult, job_url: str) -> AccountResult:
        if self.tracker is not None:
            payload = {"job_url": job_url, "account_status": result.status, "tenant_host": result.host,
                       "detail": result.detail}
            method = getattr(self.tracker, "record_account_status", None) or getattr(self.tracker, "record_event", None)
            if method:
                method(payload)
        return result

    def _mail(self, recipient: str | None = None, deadline: float | None = None) -> MailboxClient:
        if self._mailbox is None:
            from .model_mailbox import default_mailbox
            self._mailbox = default_mailbox(self.app_dir)
        if not self._mailbox.configured:
            raise AccountError("mailbox_unconfigured")
        ensure_access = getattr(self._mailbox, "ensure_access", None)
        if recipient is not None and callable(ensure_access):
            ensure_access(recipient, deadline=deadline)
        return self._mailbox

    def pending_resume_binding(self, profile: Any, job_url: str) -> dict[str, str] | None:
        """Identify one exact persisted signup without exposing account secrets.

        This read-only probe grants no navigation or account action. The runner
        must retain its cycle lock, authority and durable one-resume limit.
        """
        from applypilot.identity import canonical_posting_url

        try:
            policy = self.policy_resolver(job_url) if self.policy_resolver else None
            host = _host(job_url)
            if (not host or not isinstance(policy, AccountPolicy) or not policy.tenant_namespace
                    or not policy.sender_domains or not (policy.verification_links or policy.otp_pattern)
                    or not self._trust(job_url, job_url, policy)):
                return None
            email = normalize_account_email(profile.contact.email)
            record = self.credentials.load(host, email, namespace=policy.tenant_namespace)
            if (not isinstance(record, CredentialRecord) or record.state != "pending"
                    or record.signup_submitted is not True or type(record.signup_attempts) is not int
                    or not 1 <= record.signup_attempts <= 2 or not record.requested_at
                    or canonical_posting_url(record.job_url) != canonical_posting_url(job_url)):
                return None
            issued = datetime.fromisoformat(record.requested_at)
            if issued.tzinfo is None or issued > datetime.now(timezone.utc):
                return None
            request = ["applypilot.pending-account-resume.v1", host, policy.tenant_namespace,
                       email, canonical_posting_url(job_url), issued.astimezone(timezone.utc).isoformat()]
            return {"request_sha256": hashlib.sha256(json.dumps(request, separators=(",", ":")).encode()).hexdigest()}
        except (OSError, ValueError, TypeError, AttributeError, KeyError, RuntimeError):
            return None

    @staticmethod
    def _trust(url: str, job_url: str, policy: AccountPolicy) -> bool:
        hosts = (*(policy.application_hosts or (_host(job_url),)), *policy.auth_hosts,
                 *(rule.host for rule in policy.verification_links))
        if not _safe(url, hosts):
            return False
        if any(rule.allows(url) for rule in policy.verification_links):
            return True
        return policy.url_validator(url, "auth") if policy.url_validator else url == job_url

    def _switch(self, page: Any, kind: str, job_url: str, policy: AccountPolicy, deadline) -> bool:
        _timeout(deadline)
        controls = page.get_by_role("link", name=_ACCOUNT_BUTTON[kind]).all()
        controls += page.get_by_role("button", name=_ACCOUNT_BUTTON[kind]).all()
        candidates = [item for item in controls if item.is_visible(timeout=_timeout(deadline))]
        if len(candidates) != 1:
            return False
        control = candidates[0]
        href = control.get_attribute("href", timeout=_timeout(deadline))
        if href:
            target = urljoin(page.url, href)
            if not self._trust(target, job_url, policy):
                return False
        elif control.get_attribute("type", timeout=_timeout(deadline)) != "button":
            return False
        control.click(timeout=_timeout(deadline))
        return self._trust(page.url, job_url, policy)

    def _scope(self, page: Any, kind: str, job_url: str, policy: AccountPolicy, deadline=None):
        _timeout(deadline)
        buttons = [item for item in page.get_by_role("button", name=_ACCOUNT_BUTTON[kind]).all()
                   if item.is_visible(timeout=_timeout(deadline))]
        if len(buttons) != 1:
            raise AccountError("account_control_ambiguous")
        marker = "ap-account-" + secrets.token_hex(8)
        scope = buttons[0].evaluate(r"""(button, marker) => {
          const visible = el => el && el.getClientRects().length;
          const descendants = owner => {
            const roots=[owner], elements=[];
            for(let index=0; index<roots.length; index++) for(const element of roots[index].querySelectorAll('*')) {
              elements.push(element); if(element.shadowRoot) roots.push(element.shadowRoot);
            }
            return elements;
          };
          const secret = 'input[type=password],input[autocomplete=one-time-code],input[name*=otp i],input[name*=verification i],input[name*=code i]';
          let owner = button.form;
          if(!owner) for(let node=button.parentElement || button.getRootNode().host; node && node!==document.body;
              node=node.parentElement || node.getRootNode().host) {
            if(descendants(node).some(element => element.matches(secret) && visible(element))) { owner=node; break; }
          }
          if(!owner || owner.matches('form[data-application],[data-qa="application-form"]') ||
             descendants(owner).some(element => element.matches('input[type=file],[data-qa="application-form"]'))) return null;
          if(descendants(owner).filter(element => element.matches('button,input[type=submit]')).some(el =>
            /\b(?:submit(?:\s+application)?|send\s+application|apply\s+now)\b/i.test(el.innerText || el.value || ''))) return null;
          owner.setAttribute('data-applypilot-account-scope', marker);
          return {selector:'[data-applypilot-account-scope="'+marker+'"]',
            target:owner.tagName==='FORM' ? owner.action : location.href};
        }""", marker, timeout=_timeout(deadline))
        if (not scope or not _safe(scope["target"], (*policy.application_hosts, *policy.auth_hosts) or (_host(job_url),))
                or not self._trust(scope["target"], job_url, policy)):
            raise AccountError("account_form_scope_untrusted")
        return page.locator(scope["selector"]), buttons[0], scope

    @staticmethod
    def _terms(container: Any, policy: AccountPolicy, deadline=None) -> None:
        _timeout(deadline)
        allowed = {" ".join(label.casefold().split()) for label in policy.allowed_terms}
        for checkbox in container.locator("input[type=checkbox]").all():
            if not checkbox.is_visible(timeout=_timeout(deadline)):
                continue
            label = checkbox.evaluate("el => [...(el.labels || [])].map(x => x.innerText || x.textContent || '').join(' ').trim()",
                                      timeout=_timeout(deadline))
            required = (checkbox.get_attribute("required", timeout=_timeout(deadline)) is not None
                        or checkbox.get_attribute("aria-required", timeout=_timeout(deadline)) == "true")
            normalized = " ".join(label.casefold().split())
            if normalized in allowed:
                if not checkbox.is_checked(timeout=_timeout(deadline)):
                    checkbox.check(timeout=_timeout(deadline))
            elif required or re.search(r"terms|privacy|agree|consent", normalized):
                raise AccountError("account_terms_require_policy")

    def _submit(self, page: Any, profile: Any, kind: str, record: CredentialRecord, job_url: str,
                policy: AccountPolicy, deadline, *, code=None) -> None:
        container, button, scope = self._scope(page, kind, job_url, policy, deadline)
        if kind == "verify_email":
            inputs = [item for item in container.locator(
                "input[autocomplete=one-time-code],input[name*=otp i],input[name*=verification i],input[name*=code i]"
            ).all() if item.is_visible(timeout=_timeout(deadline))]
            if code is None or len(inputs) != 1:
                raise AccountError("verification_code_control_ambiguous")
            inputs[0].fill(code.reveal(), timeout=_timeout(deadline))
        else:
            emails = [item for item in container.locator(
                "input[type=email],input[autocomplete=username],input[name*=email i]"
            ).all() if item.is_visible(timeout=_timeout(deadline))]
            passwords = [item for item in container.locator("input[type=password]").all()
                         if item.is_visible(timeout=_timeout(deadline))]
            if not 1 <= len(emails) <= 2 or not 1 <= len(passwords) <= 2:
                raise AccountError("account_credential_controls_ambiguous")
            for item in emails:
                item.fill(normalize_account_email(profile.contact.email), timeout=_timeout(deadline))
            for item in passwords:
                item.fill(record.password.reveal(), timeout=_timeout(deadline))
            if kind == "create_account":
                self._terms(container, policy, deadline)
                for label, value in ((r"^(?:first|given) name$", profile.contact.first_name),
                                     (r"^(?:last|family) name$", profile.contact.last_name)):
                    controls = container.get_by_label(re.compile(label, re.I))
                    _timeout(deadline)
                    if value and controls.count() == 1 and controls.is_visible(timeout=_timeout(deadline)):
                        controls.fill(str(value), timeout=_timeout(deadline))
        if kind == "create_account":
            # Persist before the external action: uncertainty never triggers a second signup.
            record.signup_submitted = True
            record.signup_attempts += 1
            self.credentials.save(_host(job_url), normalize_account_email(profile.contact.email), record,
                                  namespace=policy.tenant_namespace)
        origins = tuple("https://" + host for host in (*policy.application_hosts, *policy.auth_hosts))
        extra = {"request_urls": policy.auth_endpoints} if policy.auth_endpoints else {}
        with self.guard(page, form_selector=scope["selector"], target_url=scope["target"], action=kind,
                        allowed_origins=origins, **extra):
            button.click(timeout=_timeout(deadline))
            try:
                page.wait_for_function("before => (" + _SURFACE + ")() !== before", arg=kind,
                                       timeout=_timeout(deadline))
            except Exception:
                pass  # The postcondition below decides success; timeouts never imply it.

    def run(self, page: Any, profile: Any, job_url: str, approval: Mapping[str, Any] | None, *,
            policy=None, account_policy: AccountPolicy | None = None, deadline: float | None = None) -> AccountResult:
        host = _host(job_url)
        if not _approved(approval, job_url):
            return self._record(AccountResult("approval_required", host, "exact_job_account_approval_required"), job_url)
        if not host:
            return self._record(AccountResult("account_scope_untrusted", host), job_url)
        end = min(time.monotonic() + 120.0, deadline if deadline is not None else float("inf"))
        try:
            settings = account_policy or (self.policy_resolver(job_url) if self.policy_resolver else AccountPolicy())
            if not isinstance(settings, AccountPolicy):
                return self._record(AccountResult("account_policy_unconfigured", host), job_url)
            result = self._run(page, profile, job_url, settings, end, password_policy=policy)
        except AccountError as exc:
            result = AccountResult(str(exc), host)
        except RuntimeError as exc:
            code = str(exc)
            result = AccountResult(code if code in {"mailbox_unconfigured", "verification_email_timeout",
                                                   "mailbox_connector_unavailable", "mailbox_identity_mismatch",
                                                   "verification_email_ambiguous"}
                                   else "account_runtime_failed", host)
        except Exception:
            result = AccountResult("account_runtime_failed", host)
        return self._record(result, job_url)

    def _run(self, page: Any, profile: Any, job_url: str, policy: AccountPolicy, deadline: float,
             *, password_policy=None) -> AccountResult:
        host = _host(job_url)
        try:
            email_address = normalize_account_email(profile.contact.email)
        except ValueError:
            raise AccountError("account_contact_unavailable") from None
        record = self.credentials.load(host, email_address, namespace=policy.tenant_namespace)
        original_state = record.state if record else None
        attempts, verified, created, mail_used = 0, False, False, False
        for _ in range(6):
            _timeout(deadline)
            if not self._trust(page.url, job_url, policy):
                raise AccountError("account_scope_changed")
            if challenge_shown(page):
                return AccountResult("captcha_skipped", host)
            kind = page.evaluate(_SURFACE)
            if kind is None and SessionStore.is_signed_in(page):
                if record:
                    record.state = "active"
                    self.credentials.save(host, email_address, record, namespace=policy.tenant_namespace)
                self.sessions.save(page.context, _host(page.url), namespace=policy.tenant_namespace,
                                   account_email=email_address)
                return AccountResult("verified" if verified else "account_created" if created else "signed_in", host)
            if kind is None and not (record and record.signup_submitted and record.state == "pending"):
                raise AccountError("account_postcondition_unconfirmed")
            if kind == "mfa":
                raise AccountError("human_only_authentication_required")
            # A submitted pending signup is never submitted again, even after a restart.
            pending = bool(record and record.signup_submitted and record.state == "pending")
            if kind == "verify_email" or pending:
                if mail_used:
                    raise AccountError("email_verification_unconfirmed")
                mailbox = self._mail(email_address, deadline)
                after = datetime.fromisoformat(record.requested_at) if record and record.requested_at else datetime.now(timezone.utc)
                try:
                    request = VerificationRequest(email_address, host, after, policy.sender_domains,
                                                  policy.verification_links, policy.otp_pattern,
                                                  policy.verification_subject_pattern, deadline)
                except ValueError:
                    raise AccountError("verification_policy_unconfigured") from None
                message = mailbox.wait_for_verification(request)
                mail_used = True
                if message.link:
                    visit_verification_link(page, message.link, link_rules=policy.verification_links,
                                            application_hosts=policy.application_hosts or (host,),
                                            auth_hosts=policy.auth_hosts or (host,), deadline=deadline,
                                            guard=self.guard, url_validator=policy.url_validator)
                elif message.code and kind == "verify_email" and attempts < 2:
                    if record is None:
                        raise AccountError("verification_request_unbound")
                    attempts += 1
                    self._submit(page, profile, "verify_email", record, job_url, policy, deadline, code=message.code)
                else:
                    raise AccountError("verification_response_unsupported")
                if not self._trust(page.url, job_url, policy):
                    raise AccountError("account_scope_changed")
                next_kind = page.evaluate(_SURFACE)
                if next_kind not in {None, "sign_in"} or (next_kind is None and not SessionStore.is_signed_in(page)):
                    raise AccountError("email_verification_unconfirmed")
                verified = True
                if record:
                    record.state = "verified"
                    self.credentials.save(host, email_address, record, namespace=policy.tenant_namespace)
                continue
            if attempts >= 2:
                raise AccountError("account_step_attempt_limit")
            if kind == "sign_in" and (record is None or record.state == "pending"):
                if record is None and self._switch(page, "create_account", job_url, policy, deadline):
                    continue
                raise AccountError("existing_account_credentials_missing")
            if kind == "create_account":
                if record and record.state in {"active", "verified"}:
                    if self._switch(page, "sign_in", job_url, policy, deadline):
                        continue
                    raise AccountError("existing_account_sign_in_unavailable")
                self._mail(email_address, deadline)  # Do not create an account whose verification cannot complete.
                if not policy.sender_domains or not (policy.verification_links or policy.otp_pattern):
                    raise AccountError("verification_policy_unconfigured")
                if record is None:
                    record = CredentialRecord(generate_password(password_policy), requested_at=datetime.now(timezone.utc).isoformat(),
                                              job_url=job_url)
                    self.credentials.save(host, email_address, record, namespace=policy.tenant_namespace)
                if record.signup_attempts >= 2 or record.signup_submitted:
                    raise AccountError("account_creation_unconfirmed")
                created = True
            elif kind != "sign_in":
                raise AccountError("account_surface_unsupported")
            if kind == "sign_in":
                record.requested_at = datetime.now(timezone.utc).isoformat()
                record.job_url = job_url
                self.credentials.save(host, email_address, record, namespace=policy.tenant_namespace)
            attempts += 1
            self._submit(page, profile, kind, record, job_url, policy, deadline)
            # Do not retry a rejected credential against an unchanged sign-in surface.
            if page.evaluate(_SURFACE) == kind and kind == "sign_in":
                raise AccountError("sign_in_unconfirmed")
        return AccountResult("account_creation_unconfirmed" if original_state is None else "account_step_attempt_limit", host)
