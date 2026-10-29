# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""The shape of an application-submit request, shared by the real-run watcher
and the benchmark ledger. Reads only a GraphQL operationName, never a body."""
from __future__ import annotations

import json
import re
from typing import Any
from urllib.parse import urlsplit

# Exact application-submit shapes, never substrings: a field save such as
# Ashby's ApiSubmitCandidateTextingConsent (the applicant's SMS-consent choice,
# sent while filling) must not read as an application being sent. Only the
# shapes below are recognised; another ATS's submit request is not, and those
# ATSs stay held (the fill guard still stops every form submission).
SUBMIT_OPERATIONS = frozenset({"ApiSubmitSingleApplicationFormAction"})  # Ashby
# Lever posts the application form to its own page: /<company>/<posting id>/apply.
_LEVER_HOSTS = frozenset({"jobs.lever.co", "jobs.eu.lever.co"})
_LEVER_APPLY = re.compile(r"/[^/]+/[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}/apply/?", re.I)


def graphql_operation(request: Any) -> str:
    """The operationName of a JSON GraphQL POST, and nothing else from its body."""
    if str(getattr(request, "method", "")).upper() != "POST":
        return ""
    try:
        body = request.post_data_json
    except (ValueError, TypeError, json.JSONDecodeError):
        return ""
    if isinstance(body, dict) and isinstance(body.get("operationName"), str):
        return body["operationName"][:80]
    return ""


def looks_like_submit(method: str, url: str, operation: str = "") -> bool:
    """Whether a request has the shape of an application submission."""
    if str(method).upper() != "POST":
        return False
    if operation:
        return operation in SUBMIT_OPERATIONS
    parts = urlsplit(url)
    return parts.hostname in _LEVER_HOSTS and bool(_LEVER_APPLY.fullmatch(parts.path))
