"""Live-DOM form discovery and verified Playwright writes.

This module is clean-room code based only on browser platform behavior. It does
not contain third-party form recipes or application data.

Copyright (C) 2026 ApplyPilot contributors
SPDX-License-Identifier: AGPL-3.0-only
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

from .models import AutofillSettings, FieldAction, FieldState, FieldStatus

_DISCOVER_SCRIPT = r"""
() => {
  const results = [];
  const roots = [{root: document, prefix: ''}];
  const seen = new Set();
  const cssEscape = (window.CSS && CSS.escape) ? CSS.escape : (s) => String(s).replace(/[^a-zA-Z0-9_-]/g, '\\$&');
  const text = (node) => node ? (node.innerText || node.textContent || '').trim() : '';
  const selectorFor = (el, prefix) => {
    if (el.id) return '#' + cssEscape(el.id);
    const path = [];
    for (let node = el; node && node.nodeType === 1; node = node.parentElement) {
      let part = node.tagName.toLowerCase();
      if (node.getAttribute('name')) part += '[name="' + cssEscape(node.getAttribute('name')) + '"]';
      else if (node.parentElement) part += ':nth-child(' + (Array.from(node.parentElement.children).indexOf(node) + 1) + ')';
      path.unshift(part);
      if (node.parentElement && node.parentElement.shadowRoot) {
        path.unshift('>>>');
        node = node.parentElement;
      }
    }
    const local = path.join(' > ');
    return prefix ? prefix + ' >>> ' + local : local;
  };
  const labelFor = (el, root) => {
    const labelled = (el.getAttribute('aria-labelledby') || '').split(/\s+/).filter(Boolean)
      .map(id => text(root.getElementById ? root.getElementById(id) : document.getElementById(id))).join(' ');
    const explicit = el.id && root.querySelector ? root.querySelector('label[for="' + cssEscape(el.id) + '"]') : null;
    return labelled || text(explicit) || text(el.closest && el.closest('label')) ||
      el.getAttribute('aria-label') || el.getAttribute('placeholder') || el.getAttribute('name') || '';
  };
  while (roots.length) {
    const entry = roots.shift();
    const root = entry.root;
    if (!root || seen.has(root)) continue;
    seen.add(root);
    root.querySelectorAll('*').forEach(el => {
      if (el.shadowRoot) roots.push({root: el.shadowRoot, prefix: selectorFor(el, entry.prefix)});
    });
    root.querySelectorAll('input, textarea, select, [role="combobox"], [contenteditable="true"]').forEach((el, index) => {
      if (el.disabled || el.type === 'hidden' || el.getAttribute('aria-hidden') === 'true') return;
      const selector = selectorFor(el, entry.prefix);
      const label = labelFor(el, root);
      const type = el.getAttribute('role') === 'combobox' && !['INPUT', 'SELECT'].includes(el.tagName)
        ? 'custom-dropdown' : (el.type || el.tagName.toLowerCase());
      results.push({
        field_id: [location.href, selector, label, index].join('|'), selector,
        tag: el.tagName.toLowerCase(), control_type: type, label,
        required: Boolean(el.required || el.getAttribute('aria-required') === 'true'),
        options: el.tagName === 'SELECT' ? Array.from(el.options).map(o => o.text.trim()) : []
      });
    });
  }
  return results;
}
"""

_WRITE_SCRIPT = r"""
([selector, kind, value]) => {
  const deepQuery = (root, parts) => {
    let current = root;
    for (const part of parts) {
      const found = current.querySelector(part.trim());
      if (!found) return null;
      current = found.shadowRoot || found;
    }
    return current instanceof ShadowRoot ? null : current;
  };
  const el = deepQuery(document, selector.split(/\s*>>>\s*/));
  if (!el) return {ok: false, reason: 'field_disappeared'};
  const emit = () => ['input', 'change', 'blur'].forEach(name =>
    el.dispatchEvent(new Event(name, {bubbles: true, composed: true})));
  if (kind === 'checkbox' || kind === 'radio') {
    const wanted = Boolean(value);
    const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'checked').set;
    setter.call(el, wanted); emit();
    return {ok: el.checked === wanted, observed: el.checked};
  }
  if (el.tagName === 'SELECT') {
    const option = Array.from(el.options).find(o => o.value === String(value) || o.text.trim() === String(value));
    if (!option) return {ok: false, reason: 'option_not_found'};
    Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, 'value').set.call(el, option.value); emit();
    return {ok: el.value === option.value, observed: el.value};
  }
  if (kind === 'custom-dropdown') return {ok: false, reason: 'requires_pointer_selection'};
  const proto = el.tagName === 'TEXTAREA' ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
  const descriptor = Object.getOwnPropertyDescriptor(proto, 'value');
  if (descriptor && descriptor.set) descriptor.set.call(el, String(value)); else el.textContent = String(value);
  // Native prototype setters plus composed events update React, Vue, and Angular controlled inputs.
  emit();
  return {ok: String(el.value ?? el.textContent ?? '') === String(value), observed: el.value ?? el.textContent};
}
"""

_READ_SCRIPT = r"""
([selector]) => {
  let current = document;
  for (const part of selector.split(/\s*>>>\s*/)) {
    const found = current.querySelector(part.trim());
    if (!found) return {found: false};
    current = found.shadowRoot || found;
  }
  const el = current;
  return {found: true, value: (el.type === 'checkbox' || el.type === 'radio') ? el.checked : (el.value ?? el.textContent ?? '')};
}
"""

_REVIEW_TERMS = frozenset({
    "sponsorship", "authorized to work", "work authorization", "veteran", "disability",
    "gender", "race", "ethnicity", "sexual orientation", "citizenship", "visa",
})


class AutofillEngine:
    """Discover fields on every accessible frame and perform verified writes."""

    def __init__(self, page: Any, settings: AutofillSettings | None = None) -> None:
        self.page = page
        self.settings = settings or AutofillSettings()
        self.actions: list[FieldAction] = []

    def discover(self) -> list[FieldState]:
        """Read the current DOM anew, including same-origin shadow roots and frames."""
        fields: list[FieldState] = []
        for frame in self.page.frames:
            try:
                raw_fields = frame.evaluate(_DISCOVER_SCRIPT)
            except Exception:  # inaccessible or detached cross-origin frame
                continue
            fields.extend(FieldState.from_dict(item, frame_url=frame.url) for item in raw_fields)
        return fields

    def fill(self, values: Mapping[str, Any]) -> list[FieldAction]:
        """Fill the current page by field id or normalized label, recording every outcome."""
        for field in self.discover():
            value = values.get(field.field_id, values.get(field.label.casefold()))
            if value is None:
                status = FieldStatus.NEEDS_REVIEW if self._requires_review(field) else FieldStatus.SKIPPED
                reason = "unknown_sensitive_or_authorization_answer" if status == FieldStatus.NEEDS_REVIEW else "no_matching_value"
                self.actions.append(FieldAction(field, status, reason, dry_run=self.settings.dry_run))
                continue
            if self.settings.dry_run:
                self.actions.append(FieldAction(field, FieldStatus.SKIPPED, "dry_run_would_fill", expected=value, dry_run=True))
                continue
            self.actions.append(self._write(field, value))
        return list(self.actions)

    def run(self, values: Mapping[str, Any]) -> list[FieldAction]:
        """Fill one or more pages without conflating navigation with submission."""
        for _page_number in range(self.settings.max_pages):
            self.fill(values)
            if not self.settings.fill_all_pages or not self.settings.auto_continue:
                break
            if not self._click_named_button(("continue", "next")):
                break
            self.page.wait_for_timeout(min(self.settings.page_change_timeout_ms, 1_000))
        if self.settings.auto_submit:
            self._click_named_button(("submit application", "submit"))
        return list(self.actions)

    def _frame(self, url: str) -> Any:
        return next(frame for frame in self.page.frames if frame.url == url)

    def _write(self, field: FieldState, value: Any) -> FieldAction:
        frame = self._frame(field.frame_url)
        try:
            if field.control_type == "file":
                path = Path(str(value)).expanduser()
                if not path.is_file():
                    return FieldAction(field, FieldStatus.FAILED, "file_not_found", expected=str(path))
                frame.locator(field.selector).set_input_files(str(path))
                observed = frame.locator(field.selector).evaluate("el => el.files ? el.files.length : 0")
                ok = observed == 1
            elif field.control_type == "custom-dropdown":
                control = frame.locator(field.selector)
                control.click()
                frame.get_by_role("option", name=str(value), exact=True).click()
                result = frame.evaluate(_READ_SCRIPT, [field.selector])
                observed, ok = result.get("value"), result.get("found") and str(value) in str(result.get("value", ""))
            else:
                result = frame.evaluate(_WRITE_SCRIPT, [field.selector, field.control_type, value])
                if not result.get("ok"):
                    return FieldAction(field, FieldStatus.FAILED, result.get("reason", "write_rejected"), value, result.get("observed"))
                readback = frame.evaluate(_READ_SCRIPT, [field.selector])
                observed = readback.get("value")
                ok = readback.get("found") and self._equal(value, observed)
            status = FieldStatus.FILLED if ok else FieldStatus.FAILED
            reason = "verified_readback" if ok else "readback_mismatch"
            return FieldAction(field, status, reason, value, observed)
        except Exception as exc:
            return FieldAction(field, FieldStatus.FAILED, f"browser_error:{type(exc).__name__}", value)

    def _click_named_button(self, names: tuple[str, ...]) -> bool:
        if self.settings.dry_run:
            return False
        for name in names:
            locator = self.page.get_by_role("button", name=name, exact=False)
            if locator.count():
                locator.first.click()
                return True
        return False

    @staticmethod
    def _requires_review(field: FieldState) -> bool:
        label = field.label.casefold()
        return any(term in label for term in _REVIEW_TERMS)

    @staticmethod
    def _equal(expected: Any, observed: Any) -> bool:
        if isinstance(expected, bool):
            return observed is expected
        return str(expected) == str(observed)
