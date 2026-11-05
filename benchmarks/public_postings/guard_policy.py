# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Fail-closed network policy for guarded ATS typeahead lookups.

The allowlist contains only provider-owned, read-only suggestion URLs observed
on public application pages:

* ``jobs.lever.co/searchLocations`` returns Lever's location suggestions.
* ``api-geocode-earth-proxy.greenhouse.io/v1/autocomplete`` is Greenhouse's
  read-only Pelias proxy for candidate-city suggestions.
* ``boards-api.greenhouse.io/v1/boards/<board>/education/schools`` is the
  documented public, read-only school catalogue search.
* ``jobs.ashbyhq.com/api/non-user-graphql?op=ApiAutocompleteGeoLocation`` is
  Ashby's location suggestion operation.  Current pages invoke it with POST,
  which this policy deliberately rejects; it is listed so a GET-only variant
  can never broaden access beyond this one operation.

The policy is disabled by default.  Even when enabled it rejects navigation,
request bodies, every non-GET method, and all URLs not matched below.
"""
from __future__ import annotations

import hashlib
import re
from collections.abc import Callable
from typing import Any
from urllib.parse import parse_qs, urlsplit, urlunsplit

_PATHS = (
    ("jobs.lever.co", re.compile(r"^/searchLocations$"), None),
    ("api-geocode-earth-proxy.greenhouse.io", re.compile(r"^/v1/autocomplete$"), None),
    ("boards-api.greenhouse.io", re.compile(r"^/v1/boards/[^/]+/education/schools$"), None),
    ("jobs.ashbyhq.com", re.compile(r"^/api/non-user-graphql$"), "ApiAutocompleteGeoLocation"),
)


def origin_path(url: str) -> str:
    parts = urlsplit(url)
    return urlunsplit((parts.scheme, parts.netloc, parts.path, "", ""))


class TypeaheadGuardPolicy:
    """Playwright route handler with an auditable, narrow GET allowlist."""

    def __init__(self, *, enabled: bool = False,
                 on_fulfilled_no_content: Callable[[Any], None] | None = None) -> None:
        self.enabled = enabled
        self.ledger: list[dict[str, str]] = []
        self.on_fulfilled_no_content = on_fulfilled_no_content

    def allows(self, request: Any) -> bool:
        if not self.enabled or request.method.upper() != "GET" or request.is_navigation_request():
            return False
        if request.post_data is not None:
            return False
        parts = urlsplit(request.url)
        if parts.scheme != "https":
            return False
        query = parse_qs(parts.query, keep_blank_values=True)
        for host, path, operation in _PATHS:
            if parts.hostname == host and path.fullmatch(parts.path):
                return operation is None or query.get("op") == [operation]
        return False

    def handle(self, route: Any) -> None:
        request = route.request
        if not self.allows(request):
            # Aborting a child-frame navigation replaces its instrumented
            # document with chrome-error://chromewebdata/ before detaching it.
            # A local 204 is transport-free and Chromium leaves that document
            # in place. Main-frame and non-navigation requests remain aborted.
            if request.is_navigation_request() and request.frame != request.frame.page.main_frame:
                route.fulfill(status=204, body="")
                if self.on_fulfilled_no_content is not None:
                    self.on_fulfilled_no_content(request)
                return
            route.abort()
            return
        parts = urlsplit(request.url)
        self.ledger.append({
            "method": request.method.upper(),
            "origin_path": origin_path(request.url),
            "query_sha256": hashlib.sha256(parts.query.encode()).hexdigest(),
        })
        route.continue_()
