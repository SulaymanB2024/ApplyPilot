# SPDX-License-Identifier: AGPL-3.0-only
"""Keep an exact approval bound to one native single-choice widget."""
from __future__ import annotations

import re
from dataclasses import dataclass, replace
from typing import Any

from .combobox import _open
from .models import FieldState

_PLACEHOLDER = re.compile(r"(?:select|choose)(?:\.\.\.|…)?", re.I)
_WIDGET = r"""
const norm = value => (value || '').replace(/\s+/g, ' ').trim();
const text = el => norm(el?.innerText || el?.textContent);
const visible = el => el.isConnected && el.getClientRects().length > 0 &&
  getComputedStyle(el).visibility !== 'hidden';
const exact = (root, selector) => {
  const nodes = root.querySelectorAll(selector);
  return nodes.length === 1 ? nodes[0] : null;
};
const ownerFor = input => input.closest('[class*="control"], [class*="Control"], [data-combobox]');
const ids = (el, attr) => norm(el.getAttribute(attr)).split(' ').filter(Boolean);
const attrs = el => ['aria-label', 'aria-labelledby', 'title', 'name', 'id', 'role', 'placeholder', 'aria-required']
  .map(attr => el.getAttribute(attr));
function sameWidget(doc, proof, selector) {
  if (doc !== document || !proof) return false;
  const {input, owner, form, attributes} = proof;
  return input === exact(doc, selector) && owner === ownerFor(input) && input.form === form &&
    owner.contains(input) && visible(input) && !input.disabled && !input.readOnly &&
    attrs(input).every((value, index) => value === attributes[index]);
}
"""
_CAPTURE = r"""([doc, selector, placeholder]) => {
  __WIDGET__
  if (doc !== document) return null;
  const input = exact(doc, selector);
  if (!input?.matches('input[role="combobox"]') || input.getRootNode() !== doc) return null;
  const owner = ownerFor(input);
  const references = ids(input, 'aria-describedby');
  if (!owner || references.length !== 1 || owner.querySelectorAll('[role="combobox"]').length !== 1) return null;
  const id = references[0];
  const hint = exact(doc, '#' + CSS.escape(id));
  if (!hint || !owner.contains(hint) || !/(?:^|[-_])placeholder$/i.test(id) || text(hint) !== placeholder) return null;
  return {input, owner, form: input.form, hint, id, placeholder, attributes: attrs(input)};
}""".replace("__WIDGET__", _WIDGET)
_OPTIONS = r"""([doc, proof, selector]) => {
  __WIDGET__
  if (!sameWidget(doc, proof, selector)) return null;
  const {input, owner} = proof;
  const references = [...new Set([...ids(input, 'aria-controls'), ...ids(input, 'aria-owns')])];
  const menu = references.length === 1 ? exact(doc, '#' + CSS.escape(references[0])) :
    !references.length ? exact(owner, '[role="listbox"]') : null;
  if (!menu?.matches('[role="listbox"]') || !visible(menu)) return null;
  const nodes = [...menu.querySelectorAll('[role="option"]')];
  if (!nodes.length || nodes.length > 300 || nodes.some(el => !visible(el) || el.hasAttribute('aria-setsize'))) return null;
  const labels = nodes.map(text);
  return labels.every(Boolean) && new Set(labels).size === labels.length ? labels : null;
}""".replace("__WIDGET__", _WIDGET)
_CLOSED = r"""([doc, proof, selector, expected]) => {
  __WIDGET__
  if (!sameWidget(doc, proof, selector)) return false;
  const {input, owner, hint, id, placeholder} = proof;
  if (input.getAttribute('aria-expanded') === 'true' ||
      owner.querySelectorAll('[role="combobox"]').length !== 1) return false;
  const references = ids(input, 'aria-describedby');
  if (references.some(ref => ref !== id) || references.length > 1) return false;
  const priorHint = [...doc.querySelectorAll('#' + CSS.escape(id))];
  if (priorHint.some(el => el !== hint || !owner.contains(el) || text(el) !== placeholder)) return false;
  const committed = [...owner.querySelectorAll('[class*="singleValue"], [data-single-value]')].filter(visible);
  return committed.length === 1 && text(committed[0]) === expected;
}""".replace("__WIDGET__", _WIDGET)


@dataclass(frozen=True)
class VerifiedChoice:
    original: FieldState
    value: str
    frame: Any
    document: Any
    widget: Any

    @classmethod
    def observe(cls, engine: Any, field: FieldState, value: Any) -> VerifiedChoice | None:
        """Observe all exact choices from this input's own menu before the write."""
        placeholder = " ".join(field.nearby_text.split())
        if (field.control_type != "custom-dropdown" or field.tag != "input" or ">>>" in field.selector
                or not _PLACEHOLDER.fullmatch(placeholder) or not isinstance(value, str)
                or field.options.count(value) != 1):
            return None
        widget = None
        try:
            frame = engine._frame(field)
            document = engine._frame_bindings._binding(field).document
            widget = frame.evaluate_handle(_CAPTURE, [document, field.selector, placeholder])
            if not frame.evaluate("proof => proof !== null", widget):
                return None
            input_handle = widget.get_property("input").as_element()
            if input_handle is None:
                return None
            try:
                _open(frame, field)
                options = frame.evaluate(_OPTIONS, [document, widget, field.selector])
            finally:
                # Close the menu through the original native input only.
                try:
                    if input_handle.evaluate("input => input.isConnected"):
                        input_handle.press("Escape", timeout=750)
                finally:
                    engine._frame_bindings._discard(input_handle)
            if options == list(field.options):
                result = cls(field, value, frame, document, widget)
                widget = None
                return result
        except Exception:  # An unprovable widget cannot retain an approval.
            return None
        finally:
            if widget is not None:
                engine._frame_bindings._discard(widget)
        return None

    def current(self, engine: Any, field: FieldState) -> bool:
        """Allow only the original placeholder to disappear after an exact commit."""
        original = self.original
        if (replace(original, options=(), nearby_text="") != replace(field, options=(), nearby_text="")
                or (field.options and field.options != original.options)
                or " ".join(field.nearby_text.split()) not in {"", " ".join(original.nearby_text.split())}):
            return False
        try:
            return (engine.same_context(original, field) and engine._frame(field) is self.frame
                    and self.frame.evaluate(_CLOSED, [self.document, self.widget, field.selector, self.value]) is True)
        except Exception:
            return False

    def close(self) -> None:
        try:
            self.widget.dispose()
        except Exception:
            pass  # A replaced Document may already have discarded it.
