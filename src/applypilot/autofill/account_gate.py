# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Detect applicant-controlled authentication boundaries without reading secrets."""
from __future__ import annotations

import re
from collections.abc import Iterable
from typing import Any
from urllib.parse import urlsplit


_GATE_SCRIPT = r"""
() => {
  const visible = el => Boolean(el && el.getClientRects().length && getComputedStyle(el).visibility !== 'hidden');
  const text = el => (el.innerText || el.textContent || '').trim();
  const headings = Array.from(document.querySelectorAll('h1,h2,h3,[role="heading"]')).filter(visible).map(text);
  const controls = Array.from(document.querySelectorAll('button,a,[role="button"]')).filter(visible).map(text);
  const inputs = Array.from(document.querySelectorAll('input')).filter(visible).map(el => ({
    type: (el.type || '').toLowerCase(),
    words: [el.name, el.id, el.placeholder, el.getAttribute('aria-label'), el.autocomplete].filter(Boolean).join(' ')
  }));
  return {headings, controls, inputs};
}
"""

_GUEST = re.compile(r"\b(?:apply without (?:an )?account|apply manually|continue as guest)\b", re.I)
_VERIFY = re.compile(r"\b(?:verify (?:your )?email|email verification|verification code|confirm (?:your )?email)\b", re.I)
_MFA = re.compile(r"\b(?:multi[ -]?factor|two[ -]?factor|2fa|mfa|authenticator|one[ -]?time (?:code|passcode)|security code)\b", re.I)
_CREATE = re.compile(r"\b(?:create|register|set up|sign up)(?:\s+(?:an?|your))?\s+account\b", re.I)
_SIGN_IN = re.compile(r"\b(?:sign in|log in|login)\b", re.I)
_SECRET_FIELD = re.compile(r"\b(?:password|passcode|verification(?:\s+code)?|one[ -]?time|otp|mfa|authenticator|security code)\b", re.I)


def is_secret_field(field: Any) -> bool:
    """Return whether a descriptor represents a credential or challenge response."""
    control_type = str(getattr(field, "control_type", "")).casefold()
    words = " ".join(str(getattr(field, name, "")) for name in (
        "label", "name", "control_id", "placeholder", "section_heading", "nearby_text",
    ))
    return control_type == "password" or bool(_SECRET_FIELD.search(words))


def _classify(headings: Iterable[str], controls: Iterable[str], inputs: Iterable[dict[str, str]]) -> tuple[str | None, bool]:
    heading_text = " ".join(headings)
    all_text = " ".join((heading_text, *controls))
    input_rows = tuple(inputs)
    input_text = " ".join(row.get("words", "") for row in input_rows)
    guest = bool(_GUEST.search(" ".join(controls)))
    if _MFA.search(all_text) or _MFA.search(input_text):
        return "mfa", guest
    if _VERIFY.search(all_text) or _VERIFY.search(input_text):
        return "verify_email", guest
    if _CREATE.search(all_text):
        return "create_account", guest
    has_password = any(row.get("type", "").casefold() == "password" for row in input_rows)
    if has_password or _SIGN_IN.search(heading_text):
        return "sign_in", guest
    return None, guest


def detect_account_gate(page_or_fields: Any) -> dict[str, Any] | None:
    """Classify a visible auth gate from a Playwright page or field descriptors.

    Only labels and input metadata are inspected; values are never read or returned.
    """
    if hasattr(page_or_fields, "frames"):
        page = page_or_fields
        headings: list[str] = []
        controls: list[str] = []
        inputs: list[dict[str, str]] = []
        for frame in page.frames:
            try:
                observed = frame.evaluate(_GATE_SCRIPT)
            except Exception:
                continue
            headings.extend(str(item) for item in observed.get("headings", ()))
            controls.extend(str(item) for item in observed.get("controls", ()))
            inputs.extend(observed.get("inputs", ()))
        kind, guest = _classify(headings, controls, inputs)
        host = urlsplit(str(getattr(page, "url", ""))).hostname or ""
    else:
        fields = tuple(page_or_fields)
        headings = [str(getattr(field, "section_heading", "")) for field in fields]
        controls = [str(getattr(field, "label", "")) for field in fields]
        inputs = [{"type": str(getattr(field, "control_type", "")), "words": " ".join((
            str(getattr(field, "name", "")), str(getattr(field, "control_id", "")),
            str(getattr(field, "placeholder", "")),
        ))} for field in fields]
        kind, guest = _classify(headings, controls, inputs)
        host = urlsplit(str(getattr(fields[0], "frame_url", ""))).hostname if fields else ""
    if kind is None:
        return None
    return {"gate": kind, "host": host or "unknown host", "guest_option": guest,
            "resume_hint": "sign in yourself, then re-scan"}
