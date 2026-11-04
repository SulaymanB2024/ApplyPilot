# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Separate an embedded ATS application from its host site's navigation.

Discovery retains every control. Only a recognized job-application URL with
native name/email anchors establishes a scope; ordinary pages remain unchanged.
"""
from __future__ import annotations

import re
from collections.abc import Sequence
from urllib.parse import parse_qs, urlsplit

from .models import FieldState


def _application_url(value: str) -> bool:
    try:
        url = urlsplit(value)
        if url.scheme != "https" or url.username or url.password or url.port not in {None, 443}:
            return False
    except ValueError:
        return False
    parts = url.path.strip("/").split("/")
    if url.hostname in {"boards.greenhouse.io", "job-boards.greenhouse.io"}:
        if url.path.rstrip("/") == "/embed/job_app":
            query = parse_qs(url.query)
            return bool(query.get("for") and query.get("token"))
        return len(parts) >= 3 and parts[-2] == "jobs" and bool(parts[-1])
    if url.hostname == "jobs.lever.co":
        return len(parts) == 3 and parts[-1] == "apply" and bool(parts[0] and parts[1])
    if url.hostname == "jobs.ashbyhq.com":
        return len(parts) == 3 and parts[-1] == "application" and bool(parts[0] and parts[1])
    return False


def embedded_application_scope(fields: Sequence[FieldState]) -> frozenset[tuple[int, str]] | None:
    """None means ordinary discovery; an empty set means ambiguous applications."""
    anchors: dict[tuple[int, str], dict[str, set[str]]] = {}
    for field in fields:
        if (field.frame_index <= 0 or not _application_url(field.frame_url)
                or field.tag != "input" or field.control_type not in {"text", "email"}):
            continue
        key = (field.frame_index, field.frame_url)
        words = re.sub(r"[\W_]+", " ", f"{field.label} {field.name} {field.control_id}".casefold())
        observed = anchors.setdefault(key, {"email": set(), "name": set()})
        if re.search(r"\be\s*mail\b", words):
            observed["email"].add(field.selector)
        if re.search(r"\b(?:full|first|last|given)\s*name\b|\bsurname\b", words):
            observed["name"].add(field.selector)
    recognized = [key for key, value in anchors.items()
                  if any(email != name for email in value["email"] for name in value["name"])]
    if not recognized:
        return None
    return frozenset(recognized) if len(recognized) == 1 else frozenset()
