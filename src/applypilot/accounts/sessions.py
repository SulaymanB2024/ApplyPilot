# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Private, tenant-scoped Playwright sessions."""
from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any

from applypilot import config


def _safe_host(host: str) -> str:
    host = host.casefold().strip().rstrip(".")
    if not host or not re.fullmatch(r"[a-z0-9.-]+", host):
        raise ValueError("invalid tenant host")
    return host


class SessionStore:
    def __init__(self, app_dir: Path | None = None) -> None:
        self.directory = Path(app_dir or config.APP_DIR) / "sessions"

    def path(self, host: str) -> Path:
        return self.directory / f"{_safe_host(host)}.json"

    def exists(self, host: str) -> bool:
        return self.path(host).is_file()

    def load(self, host: str) -> str | None:
        path = self.path(host)
        return str(path) if path.is_file() else None

    def save(self, context: Any, host: str) -> Path:
        self.directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        os.chmod(self.directory, 0o700)
        path = self.path(host)
        context.storage_state(path=str(path))
        os.chmod(path, 0o600)
        return path

    def forget(self, host: str) -> bool:
        path = self.path(host)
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
          return !auth && (text.some(t => /^(sign out|log out|my account|candidate home)$/.test(t)) ||
                           !text.some(t => /^(sign in|log in|create account)$/.test(t)));
        }"""))
