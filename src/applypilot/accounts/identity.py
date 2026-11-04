# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""The effective applicant identity used by account and session boundaries."""
from __future__ import annotations

import re
from collections.abc import Mapping
from typing import Any

_LOCAL = r"[a-z0-9!#$%&'*+/=?^_`{|}~-]+(?:\.[a-z0-9!#$%&'*+/=?^_`{|}~-]+)*"
_LABEL = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
_EMAIL = re.compile(rf"{_LOCAL}@{_LABEL}(?:\.{_LABEL})+")


def normalize_account_email(value: object) -> str:
    """Normalize only case/outer whitespace; preserve plus aliases and dots.

    Public account addresses use an unquoted ASCII mailbox and DNS domain.
    Unsupported or malformed forms are held rather than rewritten or guessed.
    Errors never include the supplied address.
    """
    if not isinstance(value, str):
        raise ValueError("account_email_invalid")
    normalized = value.strip().casefold()
    if (len(normalized) > 254 or _EMAIL.fullmatch(normalized) is None
            or len(normalized.partition("@")[0]) > 64):
        raise ValueError("account_email_invalid")
    return normalized


def _get(value: Any, key: str, default: Any = None) -> Any:
    return value.get(key, default) if isinstance(value, Mapping) else getattr(value, key, default)


def effective_account_email(profile: Any, settings: Any = None) -> str | None:
    """Apply the service's nonblank application-email override, then normalize."""
    email = _get(_get(profile, "contact"), "email")
    override = _get(settings, "application_email", "")
    if _get(settings, "use_application_email", False) and isinstance(override, str) and override.strip():
        email = override
    if email is None or isinstance(email, str) and not email.strip():
        return None
    return normalize_account_email(email)
