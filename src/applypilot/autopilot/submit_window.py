# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""A controller can veto final actions outside its existing finite window."""
from __future__ import annotations

import time
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from pathlib import Path

_WINDOW: ContextVar[tuple[float, float, Path] | None] = ContextVar("submit_window", default=None)


@contextmanager
def finite_submit_window(deadline: float, stop: Path) -> Iterator[None]:
    cutoff = time.monotonic() + max(0.0, deadline - time.time())
    token = _WINDOW.set((deadline, cutoff, stop))
    try:
        yield
    finally:
        _WINDOW.reset(token)


def finite_submit_hold() -> str:
    window = _WINDOW.get()
    if window is None:
        return ""
    deadline, cutoff, stop = window
    if time.time() >= deadline or time.monotonic() >= cutoff:
        return "submit_deadline_reached"
    try:
        stop.lstat()
    except FileNotFoundError:
        return ""
    except OSError:
        return "submit_stop_unavailable"
    return "submit_stop_requested"
