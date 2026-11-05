# SPDX-License-Identifier: AGPL-3.0-only
"""Browser-local proof for a required explanation after one or two No answers."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from applypilot.answers.conditionals import OrderedQuestion, preceding_parent_references, yes_followup_parent_count

from .models import FieldState
from .verified_choice import _WIDGET

_NATIVE = r"""
__WIDGET__
const label = resolveNativeLabel;
const live = el => visible(el) && !el.matches(':disabled') && !el.readOnly &&
  !el.closest('[inert], [aria-hidden="true"]');
const textChild = el => el.matches('textarea, input[type="text"], input:not([type])') &&
  !el.matches('[role="combobox"], [contenteditable="true"]') && (el.maxLength < 0 || el.maxLength >= 3);
const parentOwner = el => el.tagName === 'SELECT' ? el.parentElement : ownerFor(el);
const scopeFor = el => el.closest('fieldset, [role="group"], [role="radiogroup"], [data-application-section]') || el.form;
const editor = 'textarea, input:not([type="hidden"],[type="submit"],[type="reset"],[type="image"],[type="button"]), ' +
  'select, iframe, [role="combobox"], [role="radio"], [role="textbox"], [role="checkbox"], ' +
  '[contenteditable="true"], button[aria-pressed], button[data-option], h1, h2, h3, legend, ' +
  '[data-file-upload], [data-upload-control], [data-upload-field], .file-upload';
function preceding(scope, child, count, uploads) {
  const nodes = scope.querySelectorAll('*');
  if (nodes.length > 6000) return [];
  const before = [];
  for (const el of nodes) {
    if (el === child) return before.slice(-count);
    const newUpload = el.matches('button, [role="button"], input[type="button"]') &&
      /^(?:attach|upload|choose(?: a)? file|browse)\b/i.test(norm(el.getAttribute('aria-label') || text(el) || el.value));
    if (el.matches(editor) || el.shadowRoot || uploads.includes(el) || newUpload) before.push(el);
  }
  return [];
}
function description(el, owner, oldHint) {
  const references = ids(el, 'aria-describedby');
  if (!references.length) return {node: null};
  if (!owner || references.length !== 1 || !/(?:^|[-_])placeholder$/i.test(references[0])) return null;
  const id = references[0];
  const matches = [...document.querySelectorAll('#' + CSS.escape(id))];
  if (!matches.length && id === oldHint?.id && !oldHint.node.isConnected) return {node: null};
  return matches.length === 1 && owner.contains(matches[0]) &&
    /^(?:select|choose)(?:\.\.\.|…)?$/i.test(text(matches[0])) ?
      {node: matches[0], id, value: text(matches[0])} : null;
}
const nativeOptions = select => [...select.options].filter(option => !option.matches(':disabled') && option.value !== '')
  .map(option => [norm(option.label), option.value]);
function parentMatches(parent, form, scope) {
  const {el, owner, authored, selector, options, hint, nativeMapping} = parent;
  if (exact(document, selector) !== el || !live(el) || el.form !== form || scopeFor(el) !== scope || parentOwner(el) !== owner ||
      label(el, document).label !== authored || owner?.closest('[inert]')) return false;
  const described = description(el, el.tagName === 'SELECT' ? null : owner, hint);
  if (described === null || (described.node && described.node !== hint.node) ||
      (hint.node?.isConnected && (!owner.contains(hint.node) || hint.node.id !== hint.id || text(hint.node) !== hint.value))) return false;
  if (el.tagName === 'SELECT') {
    const actual = nativeOptions(el);
    return !el.multiple && JSON.stringify(actual) === JSON.stringify(nativeMapping) &&
      JSON.stringify(actual.map(([label]) => label)) === JSON.stringify(options) &&
      new Set(actual.map(([,value]) => value)).size === actual.length;
  }
  return el.matches('input[role="combobox"]') && owner?.querySelectorAll('[role="combobox"]').length === 1;
}
function committedNo(parent) {
  const {el, owner, options} = parent;
  const no = options.find(option => option.toLowerCase() === 'no');
  if (el.tagName === 'SELECT') {
    const outgoing = parent.nativeMapping.find(([label]) => label === no)?.[1];
    return Boolean(outgoing) && el.selectedOptions.length === 1 && !el.selectedOptions[0].matches(':disabled') &&
      norm(el.selectedOptions[0].label) === no && el.value === outgoing && (!el.willValidate || el.validity.valid);
  }
  if (el.getAttribute('aria-expanded') === 'true') return false;
  const displays = [...owner.querySelectorAll('[class*="singleValue"], [data-single-value]')].filter(visible);
  return displays.length === 1 && text(displays[0]) === no;
}
""".replace("__WIDGET__", _WIDGET)

_CAPTURE = r"""([doc, childInfo, count, candidates, uploads]) => {
  __NATIVE__
  if (doc !== document) return null;
  const child = exact(doc, childInfo.selector);
  if (!child || !textChild(child) || !live(child) ||
      label(child, doc).label !== childInfo.authored || description(child, null) === null) return null;
  const form = child.form;
  if (!form?.contains(child) || !form.isConnected || form.getRootNode() !== doc) return null;
  const scope = scopeFor(child);
  if (!scope || !form.contains(scope)) return null;
  const before = preceding(scope, child, count, uploads);
  if (before.length !== count) return null;
  const parents = [];
  for (const el of before) {
    const found = candidates.filter(item => exact(doc, item.selector) === el);
    if (found.length !== 1) return null;
    const owner = parentOwner(el);
    const hint = description(el, el.tagName === 'SELECT' ? null : owner);
    if (hint === null) return null;
    const parent = {...found[0], el, owner, hint, nativeMapping: el.tagName === 'SELECT' ? nativeOptions(el) : null};
    if (!parentMatches(parent, form, scope)) return null;
    parents.push(parent);
  }
  return {child, childInfo, form, scope, parents, uploads, childAttrs: attrs(child), url: location.href,
    parentIds: parents.map(item => item.id)};
}""".replace("__NATIVE__", _NATIVE)

_CURRENT = r"""([doc, proof, expected]) => {
  __NATIVE__
  if (doc !== document || !proof || location.href !== proof.url) return false;
  const {child, childInfo, form, scope, parents, uploads} = proof;
  if (exact(doc, childInfo.selector) !== child || !textChild(child) || !live(child) ||
      child.form !== form || !form.contains(scope) || scopeFor(child) !== scope ||
      label(child, doc).label !== childInfo.authored ||
      description(child, null) === null || !attrs(child).every((attr, index) => attr === proof.childAttrs[index]) ||
      (expected != null && (child.value !== expected || (child.willValidate && !child.validity.valid)))) return false;
  const before = preceding(scope, child, parents.length, uploads);
  return before.length === parents.length && parents.every((parent, index) =>
    before[index] === parent.el && parentMatches(parent, form, scope) && committedNo(parent));
}""".replace("__NATIVE__", _NATIVE)


@dataclass(frozen=True)
class ConditionalExplanation:
    child: FieldState
    parents: tuple[FieldState, ...]
    frame: Any
    document: Any
    native: Any

    @classmethod
    def observe(cls, engine: Any, child: FieldState, fields: list[FieldState],
                attempted: set[tuple[int, str]]) -> ConditionalExplanation | None:
        count = yes_followup_parent_count(child.label)
        if (count is None or not child.required or child.control_type not in {"text", "textarea"}
                or child.nearby_text.strip() or ">>>" in child.selector):
            return None
        native = None
        try:
            frame = engine._frame(child)
            document = engine._frame_bindings._binding(child).document
            local = [field for field in fields if (field.frame_index, field.frame_url) == (child.frame_index, child.frame_url)]
            choices = [field for field in local if field.control_type in {"select", "select-one", "custom-dropdown"}
                       and field.section_heading == child.section_heading and ">>>" not in field.selector
                       and len(field.options) == 2 and {value.casefold() for value in field.options} == {"yes", "no"}]
            if len(choices) < count:
                return None
            by_id = {field.field_id: field for field in choices}
            if len(by_id) != len(choices):
                return None
            uploads = [engine._upload_controls._resolve(engine, field)[1].container for field in local
                       if engine._upload_controls.identifies(field)]
            native = frame.evaluate_handle(_CAPTURE, [document, {"selector": child.selector, "authored": child.label},
                count, [{"id": field.field_id, "selector": field.selector, "authored": field.label,
                         "options": list(field.options)} for field in choices], uploads])
            if not frame.evaluate("proof => proof !== null", native):
                return None
            identifiers = native.get_property("parentIds")
            try:
                parents = tuple(by_id[identifier] for identifier in identifiers.json_value())
            finally:
                engine._frame_bindings._discard(identifiers)
            if (len(parents) != count or len({item.label for item in parents}) != count
                    or any((item.frame_index, item.stable_key or item.field_id) in attempted
                           or not engine.same_context(item, child) for item in parents)):
                return None
            ordered = tuple(OrderedQuestion((item.field_id,), item.label, item.control_type, item.frame_index,
                                            item.frame_url, "native-form") for item in (*parents, child))
            ref = preceding_parent_references(ordered).get(child.field_id)
            if ref is None or ref.parent_groups != tuple((item.field_id,) for item in parents):
                return None
            proof = cls(child, parents, frame, document, native)
            native = None
            return proof
        except Exception:  # Missing or detached controls leave the child unresolved.
            return None
        finally:
            if native is not None:
                engine._frame_bindings._discard(native)

    def current(self, engine: Any, child: FieldState, *, expected: str | None = None) -> bool:
        try:
            return (child == self.child and engine.same_context(self.child, child) and engine._frame(child) is self.frame
                    and self.frame.evaluate(_CURRENT, [self.document, self.native, expected]) is True)
        except Exception:
            return False

    def verified_parent_ids(self, engine: Any, child: FieldState,
                            claims: list[tuple[FieldState, Any]]) -> tuple[str, ...]:
        if any(not any(field == parent and engine.same_context(parent, field) and
                       isinstance(value, str) and value.casefold() == "no" for field, value in claims)
               for parent in self.parents):
            return ()
        return tuple(parent.field_id for parent in self.parents) if self.current(engine, child) else ()

    def write(self, frame: Any, field: FieldState, value: Any, script: str) -> dict[str, Any]:
        failure = {"ok": False, "reason": "conditional_parents_changed_before_write"}
        if frame is not self.frame or field != self.child or value != "N/A":
            return failure
        # A scroll/render between planning and mutation can change a parent.
        # Check the retained nodes and call the regular writer in one evaluation.
        return frame.evaluate("([doc, proof, args, failure]) => (" + _CURRENT + ")([doc, proof])"
                              " ? (" + script + ")(args) : failure",
                              [self.document, self.native, [field.selector, field.control_type, value], failure])

    def close(self) -> None:
        try:
            self.native.dispose()
        except Exception:
            pass  # Navigation may have already destroyed the handles.
