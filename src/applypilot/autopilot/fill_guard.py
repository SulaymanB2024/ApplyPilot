# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Block form submission while an unattended run fills an application.

A write that presses Enter in a field or clicks a button whose type defaults
to submit would send an incomplete application before any submit gate runs.
While filling, every form ``submit()``/``requestSubmit()`` call and submit
event is stopped and counted in each frame. The submit gate refuses a job when
anything was stopped or a frame lacks the guard, and lifts the guard only for
its own single click.
"""
from __future__ import annotations

import json
import re
from collections.abc import Collection, Iterator
from contextlib import contextmanager
from typing import Any
from urllib.parse import parse_qs, urlsplit, urlunsplit
from weakref import WeakKeyDictionary

from applypilot.platforms import https_origin

_ACCOUNT_REQUESTS: WeakKeyDictionary[Any, dict[str, Any]] = WeakKeyDictionary()

_GUARD = r"""
(() => {
  if (window.__applypilotFillGuard) return true;
  const state = {blocked: 0, allowed: false, account: null};
  Object.defineProperty(window, '__applypilotFillGuard', {value: state, configurable: false, writable: false});
  const nativeSubmit = HTMLFormElement.prototype.submit;
  const nativeRequest = HTMLFormElement.prototype.requestSubmit;
  const applicationAllowed = (form, submitter, consume) => {
    const permit = state.allowed;
    if (!permit || permit.remaining !== 1 || form !== permit.form || submitter !== permit.control ||
        !form.isConnected || !submitter.isConnected || submitter.form !== form ||
        (form.target && form.target !== '_self') ||
        ['formaction','formmethod','formtarget'].some(name=>submitter.hasAttribute(name))) return false;
    if (consume) permit.remaining = 0;
    return true;
  };
  const accountAllowed = (form, consume, submitter = null) => {
    const permit = state.account;
    if (!permit || permit.remaining !== 1 || form !== permit.form || !form.isConnected) return false;
    if (submitter && ['formaction', 'formmethod', 'formtarget'].some(name => submitter.hasAttribute(name))) return false;
    if (form.target && form.target !== '_self') return false;
    if (form.querySelector('input[type=file]') || form.matches('[data-application], [data-application-form], form.application-form')) return false;
    let target;
    try { target = new URL(form.action || location.href, location.href); target.hash = ''; }
    catch (_) { return false; }
    if (target.href !== permit.target || form.method.toLowerCase() !== 'post') return false;
    if (consume) permit.remaining = 0;
    return true;
  };
  HTMLFormElement.prototype.submit = function () {
    if (accountAllowed(this, true)) return nativeSubmit.call(this);
    state.blocked += 1;
  };
  if (nativeRequest) {
    HTMLFormElement.prototype.requestSubmit = function (...values) {
      // requestSubmit emits a submit event; consume its one permission there.
      if (applicationAllowed(this, values[0], false) || accountAllowed(this, false, values[0]))
        return nativeRequest.apply(this, values);
      state.blocked += 1;
    };
  }
  const handled = new WeakSet();
  const denySubmit = event => {
    if (handled.has(event)) return;
    handled.add(event);
    if (applicationAllowed(event.target, event.submitter, true) ||
        accountAllowed(event.target, true, event.submitter)) return;
    state.blocked += 1;
    event.preventDefault();
    event.stopImmediatePropagation();
  };
  window.addEventListener('submit', denySubmit, true);
  const watched = new WeakSet();
  const watch = root => {
    if(watched.has(root)) return; watched.add(root);
    if(root instanceof ShadowRoot) root.addEventListener('submit', denySubmit, true);
    for(const el of root.querySelectorAll('*')) if(el.shadowRoot) watch(el.shadowRoot);
    new MutationObserver(records => {
      for(const record of records) for(const node of record.addedNodes) if(node instanceof Element) {
        if(node.shadowRoot) watch(node.shadowRoot);
        for(const el of node.querySelectorAll('*')) if(el.shadowRoot) watch(el.shadowRoot);
      }
    }).observe(root, {childList:true, subtree:true});
  };
  watch(document);
  const nativeAttachShadow=Element.prototype.attachShadow;
  Element.prototype.attachShadow=function(...args) {
    const root=nativeAttachShadow.apply(this,args);
    if(root.mode==='open') watch(root);
    return root;
  };
  return true;
})()
"""


def install(page: Any) -> None:
    """Guard every current frame and every document the page loads later."""
    page.add_init_script(_GUARD)
    for frame in page.frames:
        try:
            frame.evaluate(_GUARD)
        except Exception:  # noqa: BLE001 - a frame without the guard fails blocked_attempts
            continue


def blocked_attempts(page: Any) -> int | None:
    """Submissions stopped so far, or None when any frame is unguarded.

    Every frame counts, a captcha widget's included: a frame the guard does not
    cover sends the job to the applicant's queue. Nothing here ever interacts
    with a challenge frame.
    """
    total = 0
    for frame in page.frames:
        try:
            count = frame.evaluate("() => window.__applypilotFillGuard ? window.__applypilotFillGuard.blocked : null")
        except Exception:  # noqa: BLE001
            return None
        if not isinstance(count, int):
            return None
        total += count
    return total


def allow(frame: Any, *, form: Any, control: Any) -> None:
    """Arm the exact native form and submitter for one submit event."""
    permitted = frame.evaluate("""([form, control]) => {
        const guard=window.__applypilotFillGuard;
        if (!guard || guard.allowed || guard.account || !form.isConnected || !control.isConnected ||
            control.form !== form) return false;
        guard.allowed = {form, control, remaining: 1};
        return true;
    }""", [form, control])
    if not permitted:
        raise ValueError("native application changed before submit")


def _account_target(url: str) -> tuple[str, str]:
    """Normalize an account destination without accepting credential-bearing URLs."""
    try:
        parsed = urlsplit(url)
        if (not https_origin(url) or parsed.scheme != "https" or not parsed.hostname or parsed.username is not None
                or parsed.password is not None or parsed.port not in {None, 443}):
            raise ValueError("account action requires a public HTTPS destination")
        host = parsed.hostname.lower().rstrip(".")
        if host in {"localhost", "127.0.0.1", "::1"} or ":" in host:
            raise ValueError("account action requires a public HTTPS destination")
        origin = "https://" + host
        return origin, urlunsplit(("https", host, parsed.path or "/", parsed.query, ""))
    except (ValueError, TypeError) as exc:
        raise ValueError("invalid account action destination") from exc


_ACCOUNT_PERMISSION = r"""
({selector, target, action}) => {
  const guard = window.__applypilotFillGuard;
  if (!guard || guard.allowed || guard.account) return false;
  const query=(root,selector)=>{const found=[...root.querySelectorAll(selector)];
    for(const el of root.querySelectorAll('*')) if(el.shadowRoot) found.push(...query(el.shadowRoot,selector)); return found;};
  const matches = query(document,selector);
  if (matches.length !== 1) return false;
  const container = matches[0];
  if (!container.getClientRects().length) return false;
  const visible = el => el.getClientRects().length && !el.disabled;
  const secrets = query(container,'input').filter(el => visible(el) &&
    (el.type === 'password' || el.autocomplete === 'one-time-code' ||
     /(?:verification|security|one.?time|otp|code)/i.test(el.name + ' ' + el.id + ' ' + (el.getAttribute('aria-label') || ''))));
  if (!secrets.length || query(container,'input[type=file]').length) return false;
  const controls = query(container,'button,input[type=submit]').filter(visible);
  if (controls.some(el => ['formaction', 'formmethod', 'formtarget'].some(name => el.hasAttribute(name)))) return false;
  if (container.matches('[data-application], [data-application-form], form.application-form') ||
      controls.some(el => /\b(?:submit|send)\s+(?:your\s+)?application\b|^apply(?:\s+now)?$/i.test(
        el.innerText || el.value || el.getAttribute('aria-label') || ''))) return false;
  const accountName = action === 'create_account' ? /create\s+(?:an?\s+)?account|sign\s*up|register/i :
    action === 'sign_in' ? /sign\s*in|log\s*in|continue/i : /verify|confirm|activate|continue/i;
  if (!controls.some(el => accountName.test(el.innerText || el.value || el.getAttribute('aria-label') || ''))) return false;
  const forms = container.tagName === 'FORM' ? [container] : query(container,'form');
  if (forms.length > 1) return false;
  const form = forms[0] || null;
  if (form) {
    let actual;
    try { actual = new URL(form.action || location.href, location.href); actual.hash = ''; }
    catch (_) { return false; }
    if (actual.href !== target || form.method.toLowerCase() !== 'post' || (form.target && form.target !== '_self')) return false;
  }
  // A form-less account widget may use XHR; it gains no form-submit authority.
  guard.account = {form, target, remaining: form ? 1 : 0};
  return true;
}
"""


@contextmanager
def account_action(
    page: Any, *, form_selector: str | None, target_url: str, action: str,
    allowed_origins: Collection[str] = (), request_urls: Collection[str] = (),
) -> Iterator[None]:
    """Permit one exact account form, without releasing application submission.

    The caller must already hold account authority for this job and validate
    redirects. Link verification keeps all form submissions blocked. Account
    widgets using XHR likewise never receive general submit permission.
    """
    if action not in {"create_account", "sign_in", "verify_email"}:
        raise ValueError("unsupported account action")
    origin, target = _account_target(target_url)
    current_origin, _ = _account_target(page.url)
    approved_origins = {current_origin, *(_account_target(value)[0] for value in allowed_origins)}
    if origin not in approved_origins:
        raise ValueError("account destination is outside the bound origins")
    targets = {target}
    for raw in request_urls:
        endpoint_origin, endpoint = _account_target(raw)
        if endpoint_origin not in approved_origins:
            raise ValueError("account endpoint is outside the bound origins")
        targets.add(endpoint)
    if form_selector is None and action != "verify_email":
        raise ValueError("an exact account form is required")
    install(page)
    frame = page.main_frame
    if form_selector is not None:
        permitted = frame.evaluate(_ACCOUNT_PERMISSION, {"selector": form_selector, "target": target, "action": action})
        if permitted is not True:
            raise ValueError("account form is ambiguous or is not a bounded account action")
    try:
        _ACCOUNT_REQUESTS[page] = {"target": target, "targets": targets, "action": action, "remaining": 1}
        yield
    finally:
        _ACCOUNT_REQUESTS.pop(page, None)
        try:
            frame.evaluate("() => { if (window.__applypilotFillGuard) window.__applypilotFillGuard.account = null; }")
        except Exception:  # the replaced document receives the deny-by-default init script
            pass


def account_request_allowed(page: Any, request: Any) -> bool:
    """Recognize one authorized auth POST without masking application submits.

    Only key names and a small authentication operation allowlist are used;
    passwords, codes and other request values never enter watcher records.
    Exact known application-submit signatures are checked first by the caller.
    """
    permit = _ACCOUNT_REQUESTS.get(page)
    if not permit or permit["remaining"] != 1 or str(request.method).upper() != "POST":
        return False
    try:
        if _account_target(request.url)[1] not in permit.get("targets", {permit["target"]}):
            return False
        content_type = str((request.headers or {}).get("content-type", "")).lower()
        raw = request.post_data or ""
        if len(raw) > 32768:
            return False
        if "json" in content_type:
            body = json.loads(raw)
            operation = body.get("operationName", "") if isinstance(body, dict) else ""
            if operation and not re.fullmatch(r"(?:Api)?(?:CreateAccount|SignIn|Login|VerifyEmail|ConfirmEmail)", operation):
                return False
            keys: set[str] = set()

            def collect(value: Any) -> None:
                if isinstance(value, dict):
                    for name, child in value.items():
                        keys.add(re.sub(r"[^a-z]", "", str(name).casefold()))
                        collect(child)
                elif isinstance(value, list):
                    for child in value:
                        collect(child)

            collect(body)
        elif "application/x-www-form-urlencoded" in content_type:
            keys = {re.sub(r"[^a-z]", "", name.casefold()) for name in parse_qs(raw)}
        else:
            return False
        if any(re.search(r"application|resume|coverletter|education|experience|requisition|jobid|attachment", key)
               for key in keys):
            return False
        secret = bool(keys & ({"code", "otp", "verificationcode", "onetimecode"}
                              if permit["action"] == "verify_email" else {"password", "newpassword"}))
        identity = permit["action"] == "verify_email" or bool(keys & {"email", "username", "emailaddress"})
        if not secret or not identity:
            return False
        permit["remaining"] = 0
        return True
    except (AttributeError, TypeError, ValueError):
        return False
