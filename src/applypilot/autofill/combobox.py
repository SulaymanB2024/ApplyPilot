"""Safe enumeration and selection for ARIA single-value comboboxes.

Copyright (C) 2026 ApplyPilot contributors
SPDX-License-Identifier: AGPL-3.0-only
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .bindings import FrameBindings
from .labels import LABEL_RESOLVER_JS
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
        "el => !el.closest('a[href]') && (el.tagName !== 'BUTTON' || el.getAttribute('type') === 'button') && "
        "el.type !== 'submit' && (!el.closest('button') || el.closest('button').type !== 'submit')"
    )
    if not safe:
        raise ValueError("combobox interaction could submit")
    control.focus()
    control.press("ArrowDown")
    listbox = _wait_for_listbox(frame, control)
    if listbox is None:
        control.click()
        listbox = _wait_for_listbox(frame, control)
    return control, listbox


def _listbox(frame: Any, control: Any, *, exclusive: bool = False) -> Any:
    """Find the explicitly linked menu or a listbox in the control's own wrapper."""
    reference = control.evaluate(r"""(el, exclusive) => {
      const popupIds = node => [...new Set(['aria-controls', 'aria-owns'].flatMap(name =>
        (node.getAttribute(name) || '').split(/\s+/).filter(Boolean)))];
      const ids = popupIds(el);
      if (!ids.length) return null;
      if (ids.length !== 1) return false;
      const root = el.getRootNode();
      const escaped = CSS.escape(ids[0]);
      const nodes = root.querySelectorAll(`#${escaped}`);
      // Hidden aliases can share labels for review. Selection still requires one owner.
      const shared = [...root.querySelectorAll('[aria-controls], [aria-owns]')]
        .some(other => other !== el && popupIds(other).includes(ids[0]) &&
          (exclusive || !other.closest('[aria-hidden="true"], [hidden], [inert]')));
      return !shared && nodes.length === 1 && nodes[0].matches('[role="listbox"]') ? escaped : false;
    }""", exclusive)
    if reference is False:
        return None
    if reference:
        return frame.locator(f"#{reference}[role='listbox']")
    if control.get_attribute("role") != "combobox":
        return None
    wrapper = control.locator(
        "xpath=ancestor::*[position()<=3][not(self::form or self::body or self::html or @role='form')]"
        "[count(.//*[@role='combobox'])=1][.//*[@role='listbox']][1]"
    )
    return wrapper.locator("[role='listbox']:visible")


def _wait_for_listbox(frame: Any, control: Any, wait_ms: int = 600, step_ms: int = 150) -> Any:
    """Wait for the control's menu and any late aria-controls binding."""
    for _ in range(wait_ms // step_ms + 1):
        listbox = _listbox(frame, control)
        if listbox is not None and listbox.count() == 1 and listbox.is_visible():
            return listbox
        frame.wait_for_timeout(step_ms)
    return None


def enumerate_options(frame: Any, field: FieldState) -> tuple[str, ...]:
    """Open *field*, collect at most 300 exact option labels, then close it."""
    control, listbox = _open(frame, field)
    labels: list[str] = []
    try:
        if listbox is None:
            return ()
        previous_height = -1
        for _ in range(_MAX_OPTIONS):
            options = listbox.get_by_role("option")
            for index in range(options.count()):
                label = " ".join(options.nth(index).inner_text().split())
                if label and label not in labels:
                    labels.append(label)
                    if len(labels) == _MAX_OPTIONS:
                        return tuple(labels)
            height = listbox.evaluate("el => el.scrollHeight")
            position = listbox.evaluate("el => { el.scrollTop += el.clientHeight; return el.scrollTop; }")
            if height == previous_height and position >= height - listbox.evaluate("el => el.clientHeight"):
                break
            previous_height = height
        return tuple(labels)
    finally:
        control.press("Escape")


_ASHBY_INPUT_STATE = r"""
(el, [original, question, value, open]) => {
  if (el !== original || !el.isConnected || el.type !== 'text' ||
      !el.matches('input.ashby-application-form-input-autocomplete[role="combobox"][aria-autocomplete="list"]') ||
      el.matches(':disabled') || el.readOnly || el.closest('[hidden],[aria-hidden="true"],[inert]') ||
      !el.getClientRects().length || getComputedStyle(el).visibility !== 'visible') return false;
  const resolve = __LABEL_RESOLVER__;
  if (resolve(el, el.getRootNode()).label !== question) return false;
  return open ? el.getAttribute('aria-expanded') === 'true' && el.value !== value
              : el.getAttribute('aria-expanded') === 'false' && el.value === value && el.validity.valid;
}
""".replace("__LABEL_RESOLVER__", LABEL_RESOLVER_JS)


@dataclass
class AshbyInputSelection:
    """Retain the same native input from the owned option click to readback."""
    value: str
    input: Any = None
    state: Any = None

    def capture(self, control: Any, field: FieldState) -> None:
        node = control.element_handle()
        try:
            if node is not None and control.evaluate(_ASHBY_INPUT_STATE, [node, field.label, self.value, True]):
                self.input = node
        finally:
            if node is not None and self.input is not node:
                FrameBindings._discard(node)

    def read(self, frame: Any, field: FieldState) -> str:
        if self.input is None:
            return ""
        if not _control(frame, field).evaluate(
            _ASHBY_INPUT_STATE, [self.input, field.label, self.value, False],
        ):
            return ""
        if self.state is None:
            # Once the provider has closed the owned option's menu, subsequent
            # edits/reopening revoke this proof even if the same text returns.
            self.state = self.input.evaluate_handle(r"""el => {
              const state = {revoked: false};
              const edit = () => {state.revoked = true;};
              for (const name of ['input', 'change']) el.addEventListener(name, edit);
              const observer = new MutationObserver(records => {
                if (el.getAttribute('aria-expanded') !== 'false' ||
                    records.some(record => record.oldValue !== 'false')) state.revoked = true;
              });
              observer.observe(el, {attributes: true, attributeFilter: ['aria-expanded'], attributeOldValue: true});
              state.close = () => {
                observer.disconnect();
                for (const name of ['input', 'change']) el.removeEventListener(name, edit);
              };
              return state;
            }""")
        return self.value if self.state.evaluate("state => !state.revoked") else ""

    def dispose(self) -> None:
        if self.state is not None:
            try:
                self.state.evaluate("state => state.close()")
            except Exception:
                pass
            FrameBindings._discard(self.state)
            self.state = None
        if self.input is not None:
            FrameBindings._discard(self.input)
            self.input = None


def select_option(frame: Any, field: FieldState, label: str, *,
                  ashby_input: AshbyInputSelection | None = None) -> str:
    """Select one exact observed option and return its committed display text."""
    control, listbox = _open(frame, field)
    if listbox is None or listbox.count() != 1:
        control.press("Escape")
        raise ValueError("combobox listbox is unavailable or ambiguous")
    option = listbox.get_by_role("option", name=label, exact=True)
    if option.count() != 1:
        control.press("Escape")
        raise ValueError("combobox option is unavailable or ambiguous")
    selected = option.element_handle()
    try:
        current = _listbox(frame, control, exclusive=True)
        if current is None or current.count() != 1 or not current.evaluate(
            "(menu, node) => node.closest('[role=listbox]') === menu", selected,
        ):
            control.press("Escape")
            raise ValueError("combobox option left its own listbox")
        if not selected.evaluate(
            "el => !el.closest('a[href]') && (!el.closest('button') || el.closest('button').type !== 'submit')"
        ):
            control.press("Escape")
            raise ValueError("combobox option could navigate or submit")
        if ashby_input is not None:
            ashby_input.capture(control, field)
        selected.click()
    finally:
        selected.dispose()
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
