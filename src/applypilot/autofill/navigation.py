# SPDX-License-Identifier: AGPL-3.0-only
"""Posting identity and progress checks shared by every form executor."""
from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Iterable
from typing import Any
from urllib.parse import parse_qs, urldefrag, urlsplit

from applypilot.platforms import https_origin, is_excluded_application, resolve_platform


def greenhouse_wrapper_posting(url: str) -> str | None:
    """Read the declared Greenhouse requisition from an employer wrapper URL."""
    if not https_origin(url) or resolve_platform(url) is not None:
        return None
    ids = parse_qs(urlsplit(url).query, keep_blank_values=True).get("gh_jid", [])
    return ids[0] if len(ids) == 1 and re.fullmatch(r"[0-9]+", ids[0]) else None


class ApplicationNavigation:
    """Keep native writes and bounded Next actions inside one application.

    This object constrains navigation; it does not establish employer trust or
    grant account/submission authority. Unknown URLs remain pinned exactly
    unless the caller supplies a reviewed platform/source binding.
    """

    def __init__(self, page: Any, job_url: str, source_binding: Any = None) -> None:
        self.page = page
        self.job_url = urldefrag(job_url)[0]
        self.source_binding = source_binding
        self.match = resolve_platform(job_url, source_binding=source_binding)
        self.greenhouse_posting = greenhouse_wrapper_posting(job_url) if source_binding is None else None
        self._binding_rejected = source_binding is not None and self.match is None
        self._job_invalid = urlsplit(job_url).scheme == "https" and not https_origin(job_url)
        self.initial_url = urldefrag(str(page.url))[0]
        self._steps: set[str] = set()
        self._frame_urls: dict[int, str] = {}
        self._embedded_identity: tuple[str, ...] | None = None

    def check(self, fields: Iterable[Any] = (), *, allow_auth: bool = False) -> str | None:
        current_raw = str(self.page.url)
        current = urldefrag(current_raw)[0]
        if self._job_invalid or (urlsplit(current_raw).scheme == "https" and not https_origin(current_raw)):
            return "invalid_application_url_requires_review"
        if self._binding_rejected:
            return "invalid_application_source_binding"
        if is_excluded_application(self.job_url) or is_excluded_application(current):
            return "job_board_native_application_excluded"
        # In-memory HTML documents are useful for offline native fixtures; they
        # may not navigate elsewhere or establish a new trusted application.
        in_memory = self.initial_url == current and current in {"about:blank", ""}
        if not in_memory:
            if self.match is not None:
                if not (self.match.same_application(current_raw)
                        or (allow_auth and self.match.permits(current_raw, phase="auth"))):
                    return "application_scope_changed_requires_review"
            elif current != self.job_url:
                return "application_scope_changed_requires_review"
        current_origin = self._origin(current)
        for field in fields:
            raw_url = str(field.frame_url)
            url = urldefrag(raw_url)[0]
            if urlsplit(raw_url).scheme == "https" and not https_origin(raw_url):
                return "invalid_application_frame_requires_review"
            if url in {current, "about:blank", ""}:
                continue
            observed = resolve_platform(raw_url)
            if self.match is not None:
                if not (self.match.same_application(raw_url)
                        or (allow_auth and self.match.permits(raw_url, phase="auth"))):
                    return "application_frame_scope_changed_requires_review"
            elif observed is not None:
                if self.greenhouse_posting and (
                    observed.platform_id != "greenhouse" or observed.posting_id != self.greenhouse_posting
                    or not observed.same_application(raw_url)
                ):
                    return "application_frame_scope_changed_requires_review"
                identity = tuple(observed.identity)
                if self._embedded_identity is None:
                    self._embedded_identity = identity
                elif self._embedded_identity != identity:
                    return "application_frame_scope_changed_requires_review"
            elif self._origin(url) != current_origin:
                return "unbound_application_frame_requires_review"
            key = int(field.frame_index)
            previous = self._frame_urls.get(key)
            if previous is not None and previous != url:
                old = resolve_platform(previous)
                if old is None or not old.same_application(url):
                    return "application_frame_scope_changed_requires_review"
            self._frame_urls[key] = url
        return None

    def enter_step(self, fields: Iterable[Any]) -> str | None:
        observed = tuple(fields)
        problem = self.check(observed)
        if problem:
            return problem
        if not observed:
            return "no_application_fields_observed"
        payload = [str(self.page.url), sorted((
            field.frame_index, field.frame_url, field.stable_key or field.field_id,
            field.label, field.control_type, field.section_heading, field.required,
        ) for field in observed)]
        signature = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
        if signature in self._steps:
            return "repeated_page_requires_review"
        self._steps.add(signature)
        return None

    def advance(self, engine: Any) -> tuple[bool, str | None]:
        """Click an unambiguous non-submit Next, await change, then rebind."""
        from applypilot.autofill.adapters import adapter_for_url
        from applypilot.autofill.engine import NAVIGATION_BUTTONS

        problem = self.check()
        if problem:
            return False, problem
        before = engine._observed_page()
        adapter = adapter_for_url(str(self.page.url), source_binding=self.match or self.source_binding)
        clicked = adapter.advance(engine) if adapter is not None else engine._click_named_button(NAVIGATION_BUTTONS)
        if not clicked:
            try:
                candidates = self.page.get_by_role("button", name=re.compile(r"^(?:next|continue|save and continue)$", re.IGNORECASE))
                if any(control.is_visible() for control in candidates.all()):
                    return False, "navigation_control_requires_review"
            except AttributeError:  # lightweight offline engine doubles
                pass
            return False, None
        if not engine._await_page_change(before, engine.settings.page_change_timeout_ms):
            return False, "navigation_did_not_change_the_observed_page"
        return True, self.check()

    @staticmethod
    def _origin(url: str) -> tuple[str, str]:
        parsed = urlsplit(url)
        return parsed.scheme, parsed.netloc.lower()
