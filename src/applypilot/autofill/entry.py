# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Conservative entry into Greenhouse forms embedded by employer pages."""
from __future__ import annotations

import re
import time
from typing import Any
from urllib.parse import urljoin, urlsplit


_ENTRY_TEXT = re.compile(r"^apply(?:\s+now|\s+for\s+this\s+job)?$", re.IGNORECASE)
_GREENHOUSE_HOSTS = frozenset({"job-boards.greenhouse.io", "boards.greenhouse.io"})
_ACCOUNT_PATH = re.compile(r"(?:^|[-_/])(sign[-_]?in|log[-_]?in|account|register)(?:$|[-_/?#])", re.IGNORECASE)


def _host(url: str) -> str:
    return (urlsplit(url).hostname or "").lower().rstrip(".")


def _safe_anchor(page_url: str, href: str) -> bool:
    """Accept only an employer-local link that is plainly not an account gate."""
    target = urljoin(page_url, href)
    parsed = urlsplit(target)
    return (
        parsed.scheme in {"http", "https"}
        and _host(target) == _host(page_url)
        and not _ACCOUNT_PATH.search(parsed.path + ("?" + parsed.query if parsed.query else ""))
    )


def _greenhouse_frame(page: Any) -> Any | None:
    for element in page.locator("iframe").all():
        try:
            src = element.get_attribute("src") or ""
            if _host(urljoin(page.url, src)) not in _GREENHOUSE_HOSTS:
                continue
            handle = element.element_handle()
            frame = handle.content_frame() if handle is not None else None
            if frame is not None and element.is_visible():
                return frame
        except Exception:
            # Frames may be replaced while an employer's embed script initializes.
            continue
    return None


def open_embedded_entry(page: Any, timeout_ms: int = 5_000) -> Any | None:
    """Open one unambiguous Apply entry and return its verified Greenhouse frame.

    The caller invokes this only after discovering zero application controls.
    Ambiguous, submitting, account-bound, and off-site entries are left alone.
    """
    candidates: list[tuple[Any, str]] = []
    for element in page.locator("a, button, #grnhse_app").all():
        try:
            if not element.is_visible():
                continue
            tag = element.evaluate("el => el.tagName.toLowerCase()")
            if tag == "div" and element.get_attribute("id") == "grnhse_app":
                candidates.append((element, "placeholder"))
                continue
            if not _ENTRY_TEXT.fullmatch(element.inner_text().strip()):
                continue
            if tag == "a" and _safe_anchor(page.url, element.get_attribute("href") or ""):
                candidates.append((element, "activate"))
            elif (
                tag == "button"
                and (element.get_attribute("type") or "submit").lower() == "button"
                and element.evaluate("el => el.form === null")
            ):
                candidates.append((element, "activate"))
        except Exception:
            continue

    if len(candidates) != 1:
        return None

    element, action = candidates[0]
    if action == "activate":
        element.click(timeout=min(timeout_ms, 5_000))

    deadline = time.monotonic() + timeout_ms / 1_000
    while time.monotonic() < deadline:
        frame = _greenhouse_frame(page)
        if frame is not None:
            return frame
        page.wait_for_timeout(50)
    return None


__all__ = ["open_embedded_entry"]
