"""Safe enumeration and selection for ARIA single-value comboboxes.

Copyright (C) 2026 ApplyPilot contributors
SPDX-License-Identifier: AGPL-3.0-only
"""

from __future__ import annotations

from typing import Any

from .models import FieldState

_MAX_OPTIONS = 300


def _control(frame: Any, field: FieldState) -> Any:
    # Playwright pierces open shadow roots for ordinary CSS locators.  The
    # discovery selector uses explicit boundaries, which can safely be reduced
    # here because each segment was unique in its own root when discovered.
    parts = [part.strip() for part in field.selector.split(">>>")]
    locator = frame.locator("css:light=" + parts[0])
    for part in parts[1:]:
        locator = locator.locator(part)
    return locator


def _open(frame: Any, field: FieldState) -> tuple[Any, Any]:
    control = _control(frame, field)
    safe = control.evaluate(
        "el => el.tagName !== 'BUTTON' && el.type !== 'submit' && "
        "(!el.closest('button') || el.closest('button').type !== 'submit')"
    )
    if not safe:
        raise ValueError("combobox interaction could submit")
    control.focus()
    control.press("ArrowDown")
    listbox_id = control.get_attribute("aria-controls")
    listbox = frame.locator("[role='listbox']" + (f"#{listbox_id}" if listbox_id else ""))
    if not _shown(frame, listbox):
        control.click()
        _shown(frame, listbox)
    return control, listbox


def _shown(frame: Any, listbox: Any, wait_ms: int = 600, step_ms: int = 150) -> bool:
    """Whether the menu is visible, allowing a menu that renders a moment after opening."""
    for _ in range(wait_ms // step_ms + 1):
        if listbox.count() and listbox.first.is_visible():
            return True
        frame.wait_for_timeout(step_ms)
    return False


def enumerate_options(frame: Any, field: FieldState) -> tuple[str, ...]:
    """Open *field*, collect at most 300 exact option labels, then close it."""
    control, listbox = _open(frame, field)
    labels: list[str] = []
    try:
        if listbox.count() == 0:
            return ()
        previous_height = -1
        for _ in range(_MAX_OPTIONS):
            options = listbox.first.get_by_role("option")
            for index in range(options.count()):
                label = " ".join(options.nth(index).inner_text().split())
                if label and label not in labels:
                    labels.append(label)
                    if len(labels) == _MAX_OPTIONS:
                        return tuple(labels)
            height = listbox.first.evaluate("el => el.scrollHeight")
            position = listbox.first.evaluate("el => { el.scrollTop += el.clientHeight; return el.scrollTop; }")
            if height == previous_height and position >= height - listbox.first.evaluate("el => el.clientHeight"):
                break
            previous_height = height
        return tuple(labels)
    finally:
        control.press("Escape")


def select_option(frame: Any, field: FieldState, label: str) -> str:
    """Select one exact observed option and return its committed display text."""
    control, listbox = _open(frame, field)
    if listbox.count() != 1:
        control.press("Escape")
        raise ValueError("combobox listbox is unavailable or ambiguous")
    option = listbox.get_by_role("option", name=label, exact=True)
    if option.count() != 1:
        control.press("Escape")
        raise ValueError("combobox option is unavailable or ambiguous")
    if not option.evaluate(
        "el => !el.closest('a[href]') && (!el.closest('button') || el.closest('button').type !== 'submit')"
    ):
        control.press("Escape")
        raise ValueError("combobox option could navigate or submit")
    option.click()
    committed = committed_value(frame, field)
    if committed:
        control.evaluate(
            "(el, [label, display]) => { "
            "el.dataset.applypilotSelectedLabel = label; "
            "el.dataset.applypilotCommittedDisplay = display; }",
            [label, committed],
        )
    return committed_value(frame, field)


def committed_value(frame: Any, field: FieldState) -> str:
    """Return only the committed, single-value display for a combobox."""
    control = _control(frame, field)
    return control.evaluate(
        """el => {
          // react-select portals its menu under document.body, while the
          // committed value remains beside the input in the control.  Its
          // generated ids are the most precise relationship available.
          const id = el.id && el.id.endsWith('-input') ? el.id.slice(0, -6) + '-single-value' : '';
          const byId = id && document.getElementById(id);
          const displayed = byId && (byId.innerText || byId.textContent || '').trim();
          const owner = el.closest('[class*="control"], [class*="Control"], [data-combobox]') || el.parentElement;
          const single = owner && owner.querySelector('[class*="singleValue"], [data-single-value]');
          const value = displayed || (single ? (single.innerText || single.textContent || '').trim() : '');
          const selected = el.dataset.applypilotSelectedLabel || '';
          const selectedDisplay = el.dataset.applypilotCommittedDisplay || '';
          // Some react-select renderers shorten the committed display (for
          // example to just a flag and calling code). Preserve the exact
          // observed option only while that same committed display remains.
          // This provenance comes from clicking one exact enumerated option,
          // rather than treating a shared calling code as a country match.
          const norm = text => text.toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
          return value && selected && (value === selectedDisplay ||
            norm(selected).startsWith(norm(value)) || norm(value).startsWith(norm(selected)))
            ? selected : value;
        }"""
    )
