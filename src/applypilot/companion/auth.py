# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Private token and extension-origin handling for the companion service."""

from __future__ import annotations

import hmac
import json
import os
import re
import secrets
from pathlib import Path

_EXTENSION_ORIGIN = re.compile(r"chrome-extension://[a-p]{32}\Z")


def load_or_create_token(app_dir: Path) -> str:
    """Return the owner-only companion token, creating it atomically if absent."""
    app_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    path = app_dir / "companion-token"
    try:
        token = path.read_text(encoding="ascii").strip()
    except FileNotFoundError:
        token = secrets.token_urlsafe(32)
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
        try:
            descriptor = os.open(path, flags, 0o600)
        except FileExistsError:
            token = path.read_text(encoding="ascii").strip()
        else:
            with os.fdopen(descriptor, "w", encoding="ascii") as stream:
                stream.write(token + "\n")
    if not token:
        raise ValueError("companion token is empty")
    os.chmod(path, 0o600)
    return token


def token_matches(expected: str, supplied: str | None) -> bool:
    """Compare authentication material without content-dependent timing."""
    return hmac.compare_digest(expected.encode("utf-8"), (supplied or "").encode("utf-8"))


def load_origins(app_dir: Path) -> frozenset[str]:
    """Load the explicit Chrome-extension origin allowlist."""
    path = app_dir / "companion-origins.json"
    if not path.exists():
        return frozenset()
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, list) or any(not isinstance(item, str) or not _EXTENSION_ORIGIN.fullmatch(item) for item in value):
        raise ValueError("companion-origins.json must be a list of chrome-extension://<id> origins")
    return frozenset(value)
