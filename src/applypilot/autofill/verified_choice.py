# SPDX-License-Identifier: AGPL-3.0-only
"""Keep an exact approval bound to one native single-choice widget."""
from __future__ import annotations

import re
from dataclasses import dataclass, replace
from typing import Any

from .combobox import _open
from .labels import LABEL_RESOLVER_JS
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
const attrs = el => ['aria-label', 'aria-labelledby', 'title', 'name', 'id', 'role', 'placeholder', 'aria-required', 'type', 'required']
  .map(attr => el.getAttribute(attr));
const resolveNativeLabel = __LABEL__;
const authoredHeading = input => text(input.closest('fieldset, [role="group"], .application-question, .ashby-application-form-field-entry')
  ?.querySelector('legend, .application-label, .ashby-application-form-question-title'));
function sameWidget(doc, proof, selector) {
  if (doc !== document || !proof || location.href !== proof.url) return false;
  const {input, owner, form, attributes} = proof;
  return input === exact(doc, selector) && owner === ownerFor(input) && input.form === form &&
    owner.contains(input) && visible(input) && !input.matches(':disabled') && !input.readOnly &&
    !input.closest('[inert], [aria-hidden="true"]') && resolveNativeLabel(input, doc).label === proof.label &&
    authoredHeading(input) === proof.heading &&
    attrs(input).every((value, index) => value === attributes[index]);
}
const popupIds = el => [...new Set([...ids(el, 'aria-controls'), ...ids(el, 'aria-owns')])];
const competingOwner = (doc, input, id) => id && [...doc.querySelectorAll('[aria-controls], [aria-owns]')]
  .some(el => el !== input && popupIds(el).includes(id));
function sameHint(doc, proof) {
  const {input, owner, hint, id, placeholder} = proof;
  const references = ids(input, 'aria-describedby');
  return references.length === 1 && references[0] === id && exact(doc, '#' + CSS.escape(id)) === hint &&
    owner.contains(hint) && text(hint) === placeholder;
}
""".replace("__LABEL__", LABEL_RESOLVER_JS)
_CAPTURE = r"""([doc, selector, placeholder, label, heading]) => {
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
  return {input, owner, form: input.form, hint, id, placeholder, label, heading, attributes: attrs(input), url: location.href};
}""".replace("__WIDGET__", _WIDGET)
_READY_TO_OPEN = r"""([doc, proof, selector]) => {
  __WIDGET__
  if (!sameWidget(doc, proof, selector) || !sameHint(doc, proof)) return false;
  const {input} = proof;
  const references = popupIds(input);
  return input.getAttribute('aria-expanded') !== 'true' && references.length <= 1 &&
    !competingOwner(doc, input, references[0]) && ![...doc.querySelectorAll('[role="listbox"]')].some(visible);
}""".replace("__WIDGET__", _WIDGET)
_SELECT = r"""([doc, proof, selector, offered, expected]) => {
  __WIDGET__
  if (!sameWidget(doc, proof, selector) || !sameHint(doc, proof)) return false;
  const {input, owner} = proof;
  const references = popupIds(input);
  const menu = references.length === 1 ? exact(doc, '#' + CSS.escape(references[0])) :
    !references.length ? exact(owner, '[role="listbox"]') : null;
  if (!menu?.matches('[role="listbox"]') || !visible(menu) || competingOwner(doc, input, menu.id)) return false;
  const nodes = [...menu.querySelectorAll('[role="option"]')];
  if (nodes.length !== offered.length || nodes.length > 300 || nodes.some(el => !visible(el) ||
      el.hasAttribute('aria-setsize') || el.closest('[role="listbox"]') !== menu)) return false;
  const labels = nodes.map(text);
  if (new Set(labels).size !== labels.length || !labels.every((label, index) => label === offered[index])) return false;
  const option = nodes[labels.indexOf(expected)];
  if (!(option instanceof HTMLElement) || option.closest('a[href], label, [inert], [aria-disabled="true"]') ||
      option.matches(':disabled, input, select, textarea') ||
      (option.closest('button') && option.closest('button').getAttribute('type') !== 'button')) return false;
  // Validate and select from the same live popup in one native task.
  HTMLElement.prototype.click.call(option);
  return true;
}""".replace("__WIDGET__", _WIDGET)
_CLOSED = r"""([doc, proof, selector, expected]) => {
  __WIDGET__
  if (!sameWidget(doc, proof, selector)) return false;
  const {input, owner, hint, id, placeholder} = proof;
  if (input.getAttribute('aria-expanded') === 'true' ||
      owner.querySelectorAll('[role="combobox"]').length !== 1) return false;
  const references = ids(input, 'aria-describedby');
  if (references.some(ref => ref !== id) || references.length > 1) return false;
  if (hint.isConnected && (hint.id !== id || !owner.contains(hint) || text(hint) !== placeholder)) return false;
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

    @staticmethod
    def requires_proof(field: FieldState, value: Any) -> bool:
        """Identify the widget family before resolving any native handles."""
        return (field.control_type == "custom-dropdown" and field.tag == "input" and ">>>" not in field.selector
                and _PLACEHOLDER.fullmatch(" ".join(field.nearby_text.split())) is not None
                and isinstance(value, str) and field.options.count(value) == 1)

    @classmethod
    def observe(cls, engine: Any, field: FieldState, value: Any) -> VerifiedChoice | None:
        """Capture only an input with one provably owned placeholder description."""
        placeholder = " ".join(field.nearby_text.split())
        if not cls.requires_proof(field, value):
            return None
        widget = None
        try:
            frame = engine._frame(field)
            document = engine._frame_bindings._binding(field).document
            widget = frame.evaluate_handle(_CAPTURE, [document, field.selector, placeholder, field.label, field.section_heading])
            if not frame.evaluate("proof => proof !== null", widget):
                return None
            result = cls(field, value, frame, document, widget)
            widget = None
            return result
        except Exception:  # An unprovable widget cannot retain an approval.
            return None
        finally:
            if widget is not None:
                engine._frame_bindings._discard(widget)

    def select(self, frame: Any, field: FieldState, value: str) -> bool:
        if frame is not self.frame or field is not self.original or value != self.value:
            return False
        arguments = [self.document, self.widget, field.selector]
        if frame.evaluate(_READY_TO_OPEN, arguments) is not True:
            return False
        selected = False
        try:
            _open(frame, field)
            selected = frame.evaluate(_SELECT, [*arguments, list(field.options), value]) is True
            return selected
        finally:
            if not selected:
                # Close a rejected popup through its original input, never a replacement.
                input_handle = self.widget.get_property("input").as_element()
                if input_handle is not None:
                    try:
                        if input_handle.evaluate("input => input.isConnected"):
                            input_handle.press("Escape", timeout=750)
                    finally:
                        input_handle.dispose()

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
