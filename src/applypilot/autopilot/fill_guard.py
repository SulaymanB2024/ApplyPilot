# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Block form submission while an unattended run fills an application.

A write that presses Enter in a field or clicks a button whose type defaults
to submit would send an incomplete application before any submit gate runs.
While filling, every form ``submit()``/``requestSubmit()`` call and submit
event is stopped and counted in each frame. The submit gate refuses a job when
anything was stopped or a frame lacks the guard, and lifts the guard only for
its own single click.
"""
from __future__ import annotations

from typing import Any

_GUARD = r"""
(() => {
  if (window.__applypilotFillGuard) return true;
  const state = {blocked: 0, allowed: false};
  Object.defineProperty(window, '__applypilotFillGuard', {value: state, configurable: false, writable: false});
  const nativeSubmit = HTMLFormElement.prototype.submit;
  const nativeRequest = HTMLFormElement.prototype.requestSubmit;
  HTMLFormElement.prototype.submit = function () {
    if (state.allowed) return nativeSubmit.call(this);
    state.blocked += 1;
  };
  if (nativeRequest) {
    HTMLFormElement.prototype.requestSubmit = function (...values) {
      if (state.allowed) return nativeRequest.apply(this, values);
      state.blocked += 1;
    };
  }
  window.addEventListener('submit', event => {
    if (state.allowed) return;
    state.blocked += 1;
    event.preventDefault();
    event.stopImmediatePropagation();
  }, true);
  return true;
})()
"""


def install(page: Any) -> None:
    """Guard every current frame and every document the page loads later."""
    page.add_init_script(_GUARD)
    for frame in page.frames:
        try:
            frame.evaluate(_GUARD)
        except Exception:  # noqa: BLE001 - a frame without the guard fails blocked_attempts
            continue


def blocked_attempts(page: Any) -> int | None:
    """Submissions stopped so far, or None when a frame holding a form is unguarded.

    A frame without any form (a captcha widget, an analytics proxy) cannot
    submit an application, so it does not need the guard.
    """
    total = 0
    for frame in page.frames:
        try:
            state = frame.evaluate("() => ({forms: document.forms.length, blocked: "
                                   "window.__applypilotFillGuard ? window.__applypilotFillGuard.blocked : null})")
        except Exception:  # noqa: BLE001
            return None
        if not state.get("forms") and state.get("blocked") is None:
            continue
        if not isinstance(state.get("blocked"), int):
            return None
        total += state["blocked"]
    return total


def allow(frame: Any) -> None:
    """Let the submit gate's own click through in this frame only."""
    frame.evaluate("() => { window.__applypilotFillGuard.allowed = true; }")
