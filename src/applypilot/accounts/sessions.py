# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Private Playwright sessions bound to the exact host, tenant and account."""
from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import tempfile
from pathlib import Path
from typing import Any

from applypilot import config

from .identity import normalize_account_email

_VERSION = "applypilot.account-session.v2"


def _safe_host(host: str) -> str:
    host = host.casefold().strip().rstrip(".")
    if not host or not re.fullmatch(r"[a-z0-9]+(?:[.-][a-z0-9]+)*", host):
        raise ValueError("invalid tenant host")
    return host


class SessionStore:
    def __init__(self, app_dir: Path | None = None) -> None:
        self.directory = Path(app_dir or config.APP_DIR) / "sessions"

    @staticmethod
    def _binding(host: str, namespace: str, account_email: str | None) -> dict[str, str]:
        if not isinstance(namespace, str):
            raise ValueError("account_session_namespace_invalid")
        email = normalize_account_email(account_email)
        return {"host": _safe_host(host), "tenant_namespace": namespace,
                "account_sha256": hashlib.sha256(email.encode()).hexdigest()}

    def path(self, host: str, *, namespace: str = "", account_email: str | None = None) -> Path:
        binding = self._binding(host, namespace, account_email)
        tenant = hashlib.sha256(namespace.encode()).hexdigest()
        # The literal version prefix cannot collide with any old unbound name.
        return self.directory / f"{binding['host']}--v2--{tenant}--{binding['account_sha256']}.json"

    @staticmethod
    def _missing_identity(account_email: str | None) -> bool:
        return account_email is None or isinstance(account_email, str) and not account_email.strip()

    def exists(self, host: str, *, namespace: str = "", account_email: str | None = None) -> bool:
        return self.load(host, namespace=namespace, account_email=account_email) is not None

    def load(self, host: str, *, namespace: str = "", account_email: str | None = None) -> dict | None:
        """Return validated raw browser state; legacy/unbound files are never read."""
        if self._missing_identity(account_email):
            return None
        binding = self._binding(host, namespace, account_email)
        path = self.path(host, namespace=namespace, account_email=account_email)
        if self.directory.is_symlink():
            raise ValueError("account_session_directory_invalid")
        if not path.exists():
            return None
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o600:
            raise ValueError("account_session_permissions_invalid")
        try:
            envelope = json.loads(path.read_text(encoding="utf-8"))
        except (ValueError, TypeError, UnicodeError):
            raise ValueError("account_session_state_invalid") from None
        if (not isinstance(envelope, dict) or envelope.get("version") != _VERSION
                or envelope.get("binding") != binding):
            raise ValueError("account_session_binding_invalid")
        state = envelope.get("storage_state")
        self._validate_state(state, binding["host"])
        return state

    @staticmethod
    def _validate_state(value: Any, host: str) -> None:
        if (not isinstance(value, dict) or set(value) != {"cookies", "origins"}
                or not isinstance(value.get("cookies"), list) or not isinstance(value.get("origins"), list)):
            raise ValueError("account_session_state_invalid")
        # A tenant's file must not restore credentials/cookies for other sites.
        for cookie in value.get("cookies", []):
            if not isinstance(cookie, dict):
                raise ValueError("account_session_scope_invalid")
            domain = str(cookie.get("domain", "")).lstrip(".").casefold()
            if domain != host:
                raise ValueError("account_session_scope_invalid")
        for origin in value.get("origins", []):
            if not isinstance(origin, dict):
                raise ValueError("account_session_scope_invalid")
            if origin.get("origin") != "https://" + host:
                raise ValueError("account_session_scope_invalid")

    def context_options(self, host: str, *, namespace: str = "", account_email: str | None = None) -> dict:
        """Pass these options to browser.new_context before creating the page."""
        state = self.load(host, namespace=namespace, account_email=account_email)
        return {"storage_state": state} if state is not None else {}

    def restore(self, page: Any, host: str, *, namespace: str = "", account_email: str | None = None) -> bool:
        """Bound cookie/localStorage adapter; IndexedDB requires a new context."""
        state = self.load(host, namespace=namespace, account_email=account_email)
        if state is None:
            return False
        if any(origin.get("indexedDB") for origin in state["origins"]):
            raise ValueError("account_session_new_context_required")
        page.context.add_cookies(state.get("cookies", []))
        payload = json.dumps({"host": _safe_host(host), "origins": state.get("origins", [])})
        page.add_init_script("""(() => { const state = %s;
          if (location.protocol !== 'https:' || location.hostname !== state.host) return;
          for (const row of state.origins) if (row.origin === location.origin)
            for (const item of row.localStorage || []) localStorage.setItem(item.name, item.value);
        })()""" % payload)
        return True

    def save(self, context: Any, host: str, *, namespace: str = "", account_email: str | None = None) -> Path:
        """Save full tenant auth state, including IndexedDB, with no reduced-state fallback.

        Playwright >=1.51, and injected providers, must support the
        ``storage_state(path=..., indexed_db=True)`` keyword contract.
        """
        binding = self._binding(host, namespace, account_email)
        path = self.path(host, namespace=namespace, account_email=account_email)
        if self.directory.is_symlink():
            raise ValueError("account_session_directory_invalid")
        self.directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        os.chmod(self.directory, 0o700)
        descriptor, temporary = tempfile.mkstemp(prefix=".session-", dir=self.directory)
        os.close(descriptor)
        try:
            context.storage_state(path=temporary, indexed_db=True)
            raw = json.loads(Path(temporary).read_text(encoding="utf-8"))
            if (not isinstance(raw, dict) or set(raw) - {"cookies", "origins"}
                    or not isinstance(raw.get("cookies", []), list)
                    or not isinstance(raw.get("origins", []), list)
                    or any(not isinstance(row, dict) for row in [*raw.get("cookies", []), *raw.get("origins", [])])):
                raise ValueError("account_session_state_invalid")
            # Browser storage includes third-party widgets; retain this tenant only.
            state = {"cookies": [cookie for cookie in raw.get("cookies", [])
                                 if str(cookie.get("domain", "")).lstrip(".").casefold() == binding["host"]],
                     "origins": [origin for origin in raw.get("origins", [])
                                 if origin.get("origin") == "https://" + binding["host"]]}
            self._validate_state(state, binding["host"])
            envelope = {"version": _VERSION, "binding": binding, "storage_state": state}
            Path(temporary).write_text(json.dumps(envelope), encoding="utf-8")
            os.chmod(temporary, 0o600)
            os.replace(temporary, path)
        finally:
            Path(temporary).unlink(missing_ok=True)
        return path

    def forget(self, host: str, *, namespace: str = "", account_email: str | None = None) -> bool:
        if self.load(host, namespace=namespace, account_email=account_email) is None:
            return False
        path = self.path(host, namespace=namespace, account_email=account_email)
        path.unlink(missing_ok=True)
        return True

    @staticmethod
    def is_signed_in(page: Any) -> bool:
        """Passively infer auth state without clicking or reading field values."""
        return bool(page.evaluate("""() => {
          const visible = e => e && e.getClientRects().length;
          const auth = [...document.querySelectorAll('input[type=password]')].some(visible);
          const text = [...document.querySelectorAll('button,a')].filter(visible)
            .map(e => (e.innerText || '').trim().toLowerCase());
          const headings = [...document.querySelectorAll('h1,h2,h3,[role=heading]')]
            .filter(visible).map(e => (e.innerText || '').trim().toLowerCase());
          const application = [...document.querySelectorAll('input[type=file], [data-automation-id="jobApplication"], '
            + 'form[data-application], [data-qa="application-form"]')].some(visible);
          return !auth && (text.some(t => /^(sign out|log out|my account|candidate home)$/.test(t)) ||
            application && headings.some(t => /application|my experience|my information|review/.test(t)));
        }"""))
