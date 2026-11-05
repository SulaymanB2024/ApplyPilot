# SPDX-License-Identifier: AGPL-3.0-only
"""Keep a dependent authorization button bound to its selected work country."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .models import FieldState
from .verified_choice import _WIDGET

_NATIVE = _WIDGET + r"""
const entryFor = el => el.closest('[data-application-question], .application-question, .ashby-application-form-field-entry')
  || el.closest('[data-field-path]');
const live = el => visible(el) && !el.matches(':disabled, [aria-disabled="true"]') &&
  !el.closest('[inert], [aria-hidden="true"]');
const buttonsFor = group => [...group.querySelectorAll('button')].filter(visible);
const nameOf = button => norm(button.getAttribute('aria-label') || text(button));
function sameQuestions(doc, proof) {
  if (doc !== document || !proof || location.href !== proof.url) return false;
  const {parent, child, intermediate, selectors, labels, entries, buttons, form} = proof;
  const controls = intermediate ? [parent, intermediate, child] : [parent, child];
  if (!form.isConnected || controls.some((el, i) => el !== exact(doc, selectors[i]) ||
      el.closest('form') !== form || entryFor(el) !== entries[i] ||
      resolveNativeLabel(el, doc).label !== labels[i] || !live(el))) return false;
  if (entries.some((entry, i) => i && entries[i - 1].nextElementSibling !== entry)) return false;
  if (parent.form !== form || (intermediate && intermediate.form !== form)) return false;
  const actual = buttonsFor(child);
  return actual.length === 2 && actual.every((button, i) => button === buttons[i] &&
    button.form === form && button.getAttribute('type') === 'button' && live(button) &&
    !button.closest('a[href], label') && nameOf(button) === proof.options[i]);
}
function selectedCountry(proof, expected) {
  const {parent, owner} = proof;
  if (parent instanceof HTMLSelectElement) {
    const option = parent.selectedOptions[0];
    return !parent.multiple && parent.selectedOptions.length === 1 && option === proof.option &&
      option.value === proof.optionValue && !option.matches(':disabled') && norm(option.label) === expected &&
      [...parent.options].filter(candidate => candidate.value === proof.optionValue).length === 1;
  }
  if (owner !== ownerFor(parent) || !owner || parent.getAttribute('aria-expanded') === 'true' ||
      owner.querySelectorAll('[role="combobox"]').length !== 1) return false;
  const displayed = [...owner.querySelectorAll('[class*="singleValue"], [data-single-value]')].filter(visible);
  return displayed.length === 1 && text(displayed[0]) === expected;
}
"""

_CAPTURE = r"""([doc, selectors, labels, offered, expected]) => {
  __NATIVE__
  if (doc !== document) return null;
  const controls = selectors.map(selector => exact(doc, selector));
  if (controls.some(el => !el)) return null;
  const [parent, child] = [controls[0], controls.at(-1)];
  const intermediate = controls.length === 3 ? controls[1] : null;
  if (!parent.matches('select, input[role="combobox"]') ||
      !child.matches('.ashby-application-form-input-yesno, [role="group"]') ||
      (intermediate && !intermediate.matches('textarea, input[type="text"]'))) return null;
  const form = parent.form;
  const entries = controls.map(entryFor);
  const buttons = buttonsFor(child);
  const options = buttons.map(nameOf);
  if (!form || entries.some(entry => !entry) || new Set(entries).size !== controls.length ||
      options.length !== 2 || new Set(options).size !== 2 ||
      !options.every(option => offered.includes(option))) return null;
  let option = null;
  if (parent instanceof HTMLSelectElement) {
    const matches = [...parent.options].filter(item => norm(item.label) === expected);
    if (parent.multiple || matches.length !== 1 || !matches[0].value || matches[0].matches(':disabled') ||
        [...parent.options].filter(item => item.value === matches[0].value).length !== 1) return null;
    option = matches[0];
  }
  const proof = {parent, child, intermediate, selectors, labels, entries, buttons, form,
                 options, option, optionValue: option?.value, owner: ownerFor(parent), url: location.href};
  return sameQuestions(doc, proof) ? proof : null;
}""".replace("__NATIVE__", _NATIVE)

_CHECK = r"""([doc, proof, expected, answer]) => {
  __NATIVE__
  if (!sameQuestions(doc, proof) || !selectedCountry(proof, expected)) return false;
  if (answer === null) return true;
  const button = proof.buttons[proof.options.indexOf(answer)];
  if (!button) return false;
  HTMLElement.prototype.click.call(button);
  return true;
}""".replace("__NATIVE__", _NATIVE)


@dataclass(frozen=True)
class CountryAuthorization:
    parent: FieldState
    child: FieldState
    country: str
    frame: Any
    document: Any
    native: Any

    @classmethod
    def observe(cls, engine: Any, parent: FieldState, child: FieldState,
                intermediate: FieldState | None, country: str) -> CountryAuthorization | None:
        controls = (parent, intermediate, child) if intermediate is not None else (parent, child)
        if (parent.options.count(country) != 1 or child.control_type != "button-choice"
                or len(child.options) != 2 or {item.casefold() for item in child.options} != {"yes", "no"}
                or any(">>>" in field.selector for field in controls)):
            return None
        native = None
        try:
            if not all(engine.same_context(child, field) for field in controls):
                return None
            frame = engine._frame(child)
            document = engine._frame_bindings._binding(child).document
            native = frame.evaluate_handle(_CAPTURE, [
                document, [field.selector for field in controls], [field.label for field in controls],
                list(child.options), country,
            ])
            if not frame.evaluate("proof => proof !== null", native):
                return None
            result = cls(parent, child, country, frame, document, native)
            native = None
            return result
        except Exception:
            return None
        finally:
            if native is not None:
                engine._frame_bindings._discard(native)

    def current(self, engine: Any, child: FieldState) -> bool:
        try:
            return (child == self.child and engine.same_context(self.child, child)
                    and engine._frame(child) is self.frame
                    and self.frame.evaluate(_CHECK, [self.document, self.native, self.country, None]) is True)
        except Exception:
            return False

    def select(self, frame: Any, child: FieldState, value: Any) -> bool:
        return (frame is self.frame and child == self.child and value in child.options
                and frame.evaluate(_CHECK, [self.document, self.native, self.country, value]) is True)

    def close(self) -> None:
        try:
            self.native.dispose()
        except Exception:
            pass  # The frame may already have navigated.
