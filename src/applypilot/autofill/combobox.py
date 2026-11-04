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
    # A button combobox is safe only as an explicit type="button" (the default type submits).
    safe = control.evaluate(
        "el => (el.tagName !== 'BUTTON' || el.getAttribute('type') === 'button') && el.type !== 'submit' && "
        "(!el.closest('button') || el.closest('button').type !== 'submit')"
    )
    if not safe:
        raise ValueError("combobox interaction could submit")
    control.focus()
    control.press("ArrowDown")
    listbox = _listbox(frame, control)
    if not _shown(frame, listbox):
        control.click()
        _shown(frame, listbox)
    return control, listbox


def _listbox(frame: Any, control: Any) -> Any:
    """The control's own menu: named by aria-controls or aria-owns, else the one menu in a wrapper
    within three levels of it, else the menu shown on the page once it is open."""
    listbox_id = control.get_attribute("aria-controls") or control.get_attribute("aria-owns")
    if listbox_id:
        return frame.locator(f"[role='listbox'][id='{listbox_id}']")
    wrapper = control.locator("xpath=ancestor::*[position()<=3][.//*[@role='listbox']][1]").locator("[role='listbox']")
    if wrapper.count() == 1:
        return wrapper
    return frame.locator("[role='listbox']:visible")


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
          let value = displayed || (single ? (single.innerText || single.textContent || '').trim() : '');
          // A button combobox shows its committed choice as its own text; a single hidden
          // binding beside it that is still empty means nothing is committed yet.
          if (!value && el.tagName === 'BUTTON') {
            const bindings = el.parentElement ? el.parentElement.querySelectorAll(':scope > input[type="hidden"]') : [];
            value = bindings.length === 1 && !bindings[0].value ? '' : (el.innerText || el.textContent || '').trim();
          }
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


def committed_values(frame: Any, field: FieldState) -> list[str]:
    """Read visible committed chips from this control, never its search text/menu."""
    return _control(frame, field).evaluate(
        """el => {
          const owner = el.parentElement?.closest(
            '[class*="control"], [class*="Control"], [data-combobox], [aria-multiselectable="true"]'
          ) || el.parentElement;
          if (!owner) return [];
          return Array.from(owner.querySelectorAll('[class*="multiValue"], [data-multi-value]'))
            .filter(node => node.getClientRects().length &&
              !node.matches('[class*="multiValueLabel"], [class*="multiValueRemove"]') &&
              !node.closest('[role="listbox"]'))
            .map(node => {
              const label = node.querySelector('[class*="multiValueLabel"], [data-multi-value-label]');
              const copy = (label || node).cloneNode(true);
              copy.querySelectorAll('button, [role="button"]').forEach(button => button.remove());
              return (copy.textContent || '').replace(/\\s+/g, ' ').trim();
            });
        }"""
    )
