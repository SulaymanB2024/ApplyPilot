# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""The shape of an application-submit request, shared by the real-run watcher
and the benchmark ledger. Reads only a GraphQL operationName, never a body."""
from __future__ import annotations

import json
import re
from typing import Any
from urllib.parse import urlsplit

# Known application-submit shapes: a GraphQL operation named for submitting or
# applying, or a POST to an ATS's own apply/applications endpoint.
_OPERATION = re.compile(r"submit|apply|createapplication|applicationform(?:action|submission)", re.I)
_PATH = re.compile(r"/(?:apply|applications?)(?:/|$)", re.I)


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
        return bool(_OPERATION.search(operation))
    return bool(_PATH.search(urlsplit(url).path))
