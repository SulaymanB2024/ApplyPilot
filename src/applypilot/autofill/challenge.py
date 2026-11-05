# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""One rule for "a CAPTCHA blocks this posting", at fill and at Submit.

A posting is blocked by a challenge the applicant would have to solve, shown
on the page: an hCaptcha challenge frame, a reCAPTCHA image challenge, a
DataDome or Arkose challenge, or Workday's captcha step, visible and sized.
A passive or invisible widget (a sitekey, a checkbox or badge frame) is not
one. ApplyPilot only looks; it never touches any widget.
"""
from __future__ import annotations

import json
from typing import Any

# By URL, or by the providers' own challenge-frame titles (a URL's fragment is
# not always kept). The checkbox and badge frames ("Widget containing checkbox
# for hCaptcha security challenge", "reCAPTCHA") match neither.
CHALLENGE_SELECTOR = (
    'iframe[src*="hcaptcha"][src*="frame=challenge"], iframe[title^="Main content of the hCaptcha challenge" i], '
    'iframe[src*="/recaptcha/"][src*="/bframe"], iframe[title^="recaptcha challenge" i], '
    'iframe[src*="geo.captcha-delivery.com/captcha"], iframe[src*="arkoselabs"], iframe[src*="funcaptcha"], '
    '[data-automation-id="captcha"]'
)

# A JavaScript function: whether one element is shown (visible, sized, not transparent).
SHOWN_JS = """el => {
  const rect = el.getBoundingClientRect();
  if (!el.getClientRects().length || getComputedStyle(el).visibility === 'hidden'
      || rect.width < 10 || rect.height < 10) return false;
  for (let node = el; node && node.nodeType === 1; node = node.parentElement) {
    if (Number(getComputedStyle(node).opacity) === 0) return false;
  }
  return true;
}"""

# Whether a document (and its open shadow roots) shows a challenge.
CHALLENGE_JS = """() => {
  const shown = %s;
  const roots = [document];
  for (let i = 0; i < roots.length; i++) {
    if (Array.from(roots[i].querySelectorAll(%s)).some(shown)) return true;
    for (const el of roots[i].querySelectorAll('*')) if (el.shadowRoot) roots.push(el.shadowRoot);
  }
  return false;
}""" % (SHOWN_JS, json.dumps(CHALLENGE_SELECTOR))


def challenge_shown(page: Any, *, fail_closed: bool = True) -> bool:
    """Whether any frame of the page shows a challenge.

    Before a click an unreadable frame counts as a challenge (fail closed);
    while a submitted page navigates, a frame that is going away does not.
    """
    for frame in page.frames:
        try:
            if frame.evaluate(CHALLENGE_JS):
                return True
        except Exception:
            if fail_closed:
                return True
    return False
