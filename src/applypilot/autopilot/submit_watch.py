# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Notice an application-submit request sent while ApplyPilot is still filling.

The fill guard stops form submissions, but a site can send its submit request
from a click handler without any submit event (an Ashby GraphQL mutation, for
example). This watcher only observes requests; it never intercepts, blocks or
answers one. When it sees a submit-shaped request before the submit gate's own
click, the runner treats the posting as possibly submitted.
"""
from __future__ import annotations

from typing import Any
from urllib.parse import urlsplit

from applypilot.autofill.submit_signature import graphql_operation, looks_like_submit


class SubmitWatch:
    """Record submit-shaped requests from every frame of a page, observe-only."""

    def __init__(self) -> None:
        self.detections: list[dict[str, str]] = []

    def attach(self, page: Any) -> "SubmitWatch":
        page.on("request", self._seen)
        return self

    def _seen(self, request: Any) -> None:
        operation = graphql_operation(request)
        if looks_like_submit(request.method, request.url, operation):
            parts = urlsplit(request.url)
            self.detections.append({"method": str(request.method).upper(),
                                    "origin_path": f"{parts.scheme}://{parts.netloc}{parts.path}",
                                    "operation": operation})
