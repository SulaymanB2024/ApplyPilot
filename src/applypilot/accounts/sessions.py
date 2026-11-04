# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Private, tenant-scoped Playwright sessions."""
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


def _safe_host(host: str) -> str:
    host = host.casefold().strip().rstrip(".")
    if not host or not re.fullmatch(r"[a-z0-9]+(?:[.-][a-z0-9]+)*", host):
        raise ValueError("invalid tenant host")
    return host


class SessionStore:
    def __init__(self, app_dir: Path | None = None) -> None:
        self.directory = Path(app_dir or config.APP_DIR) / "sessions"

    def path(self, host: str, *, namespace: str = "") -> Path:
        suffix = "--" + hashlib.sha256(namespace.encode()).hexdigest() if namespace else ""
        return self.directory / f"{_safe_host(host)}{suffix}.json"

    def exists(self, host: str, *, namespace: str = "") -> bool:
        return self.path(host, namespace=namespace).is_file()

    def load(self, host: str, *, namespace: str = "") -> str | None:
        path = self.path(host, namespace=namespace)
        if not path.exists():
            return None
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o600:
            raise ValueError("account_session_permissions_invalid")
        self._state(host, namespace=namespace)
        return str(path)

    def _state(self, host: str, *, namespace: str = "") -> dict:
        try:
            value = json.loads(self.path(host, namespace=namespace).read_text(encoding="utf-8"))
            if (not isinstance(value, dict) or not isinstance(value.get("cookies", []), list)
                    or not isinstance(value.get("origins", []), list)):
                raise ValueError
        except (ValueError, TypeError, UnicodeError):
            raise ValueError("account_session_state_invalid") from None
        # A tenant's file must not restore credentials/cookies for other sites.
        for cookie in value.get("cookies", []):
            if not isinstance(cookie, dict):
                raise ValueError("account_session_scope_invalid")
            domain = str(cookie.get("domain", "")).lstrip(".").casefold()
            if domain != _safe_host(host):
                raise ValueError("account_session_scope_invalid")
        from urllib.parse import urlsplit
        for origin in value.get("origins", []):
            if not isinstance(origin, dict):
                raise ValueError("account_session_scope_invalid")
            parsed = urlsplit(str(origin.get("origin", "")))
            if (parsed.scheme != "https" or parsed.hostname != _safe_host(host) or parsed.port not in {None, 443}
                    or parsed.username is not None or parsed.password is not None):
                raise ValueError("account_session_scope_invalid")
        return value

    def context_options(self, host: str, *, namespace: str = "") -> dict:
        """Pass these options to browser.new_context before creating the page."""
        path = self.load(host, namespace=namespace)
        return {"storage_state": path} if path else {}

    def restore(self, page: Any, host: str, *, namespace: str = "") -> bool:
        """Cookie/localStorage adapter; full IndexedDB restore needs context_options/new_context."""
        if not self.load(host, namespace=namespace):
            return False
        state = self._state(host, namespace=namespace)
        page.context.add_cookies(state.get("cookies", []))
        payload = json.dumps({"host": _safe_host(host), "origins": state.get("origins", [])})
        page.add_init_script("""(() => { const state = %s;
          if (location.protocol !== 'https:' || location.hostname !== state.host) return;
          for (const row of state.origins) if (row.origin === location.origin)
            for (const item of row.localStorage || []) localStorage.setItem(item.name, item.value);
        })()""" % payload)
        return True

    def save(self, context: Any, host: str, *, namespace: str = "") -> Path:
        """Save full tenant auth state, including IndexedDB, with no reduced-state fallback.

        Playwright >=1.51, and injected providers, must support the
        ``storage_state(path=..., indexed_db=True)`` keyword contract.
        """
        if self.directory.is_symlink():
            raise ValueError("account_session_directory_invalid")
        self.directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        os.chmod(self.directory, 0o700)
        path = self.path(host, namespace=namespace)
        descriptor, temporary = tempfile.mkstemp(prefix=".session-", dir=self.directory)
        os.close(descriptor)
        try:
            context.storage_state(path=temporary, indexed_db=True)
            state = json.loads(Path(temporary).read_text(encoding="utf-8"))
            # Browser storage includes third-party widgets; retain this tenant only.
            state["cookies"] = [cookie for cookie in state.get("cookies", [])
                                if str(cookie.get("domain", "")).lstrip(".").casefold() == _safe_host(host)]
            state["origins"] = [origin for origin in state.get("origins", [])
                                if origin.get("origin") == "https://" + _safe_host(host)]
            Path(temporary).write_text(json.dumps(state), encoding="utf-8")
            os.chmod(temporary, 0o600)
            os.replace(temporary, path)
        finally:
            Path(temporary).unlink(missing_ok=True)
        return path

    def forget(self, host: str, *, namespace: str = "") -> bool:
        path = self.path(host, namespace=namespace)
        existed = path.exists()
        path.unlink(missing_ok=True)
        return existed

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
