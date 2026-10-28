# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Shared, versioned identities without workflow or database dependencies.

Producer IDs, legacy tracker IDs, posting IDs and approved attempt IDs are
different identifiers. URL corrections require an explicit alias mapping in
the owning store; a matching employer and title alone never joins postings.
"""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


def _text(value: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def _digest(kind: str, material: list[str]) -> str:
    encoded = json.dumps([kind, 1, *material], ensure_ascii=False, separators=(",", ":"))
    return f"{kind}-v1-" + hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def canonical_posting_url(url: str) -> str:
    """Normalize a web URL, retaining provider identity and application query keys.

    This is identity normalization, not permission to navigate. Callers retain
    their existing public-host validation and reviewed-navigation boundaries.
    """
    parts = urlsplit(url.strip())
    if (
        parts.scheme.lower() not in {"http", "https"}
        or not parts.hostname
        or parts.username is not None
        or parts.password is not None
    ):
        raise ValueError("canonical URL must be an absolute HTTP(S) URL without credentials")
    hostname = parts.hostname.lower().rstrip(".")
    if not hostname:
        raise ValueError("canonical URL must have a hostname")
    host = f"[{hostname}]" if ":" in hostname else hostname
    port = parts.port  # Invalid ports fail rather than silently changing identity.
    if port is not None and (parts.scheme.lower(), port) not in {("http", 80), ("https", 443)}:
        host += f":{port}"
    query = urlencode(sorted(
        (key, value)
        for key, value in parse_qsl(parts.query, keep_blank_values=True)
        if not key.lower().startswith("utm_")
        and key.lower() not in {"gh_src", "source", "ref", "referrer", "trackingid"}
    ))
    path = re.sub(r"/{2,}", "/", parts.path).rstrip("/") or "/"
    return urlunsplit((parts.scheme.lower(), host, path, query, ""))


def posting_id(*, employer: str, role: str, canonical_url: str, requisition_id: str = "") -> str:
    """Identify one posting revision's explicit identity, never a same-title guess."""
    if not _text(employer) or not _text(role):
        raise ValueError("posting identity requires employer and role")
    return _digest("posting", [
        _text(employer), _text(role), _text(requisition_id), canonical_posting_url(canonical_url),
    ])


def attempt_id(*, run_id: str, candidate_id: str, approval_id: str) -> str:
    """Identify one exact candidate in one approval, separately from its posting."""
    material = [run_id, candidate_id, approval_id]
    if any(not value.strip() for value in material):
        raise ValueError("attempt identity requires run, candidate and approval IDs")
    return _digest("attempt", material)
