# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Retain observed upload slots when native inputs disappear after upload.

No input is manufactured and no upload endpoint is inferred. The engine still
owns document review, exact-job permission, adapter gates and frame bindings.
This helper additionally retains each actual upload container and trigger;
matching selectors or labels cannot transfer an upload to a replacement node.
"""
from __future__ import annotations

import time
from collections.abc import Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, Literal

from .models import FieldAction, FieldState, FieldStatus

_ROLE = "native-file-chooser"
_INPUT_ROLE = "native-file-input"
_MAX_SLOTS = 64

_DOM_HELPERS = r"""
  const clean = value => String(value || '').replace(/\s+/g, ' ').trim();
  const text = node => clean(node?.innerText || node?.textContent);
  const visible = node => Boolean(node?.isConnected && !node.hidden &&
    !node.closest('[hidden],[aria-hidden="true"]') && node.getClientRects().length &&
    getComputedStyle(node).visibility !== 'hidden' && getComputedStyle(node).display !== 'none');
  const resume = /\b(?:resume|résumé|cv)\b/i;
  const parse = /\b(?:autofill|auto[ -]?fill|import|parse|populate)\b/i;
  const explicit = node => node.matches('[data-file-upload],[data-upload-control],[data-upload-field]') ||
    /(?:^|\s)(?:file[-_]upload|upload[-_]field|upload[-_]control)(?:[-_\s]|$)/i.test(node.className || '') ||
    /file[-_]upload|upload[-_](?:control|field)/i.test(
      [node.getAttribute('data-testid'), node.getAttribute('data-automation-id')].join(' '));
  const named = node => {
    const root = node.getRootNode();
    const ids = clean(node.getAttribute('aria-labelledby')).split(' ').filter(Boolean);
    const labelled = ids.map(id => text(root.getElementById?.(id))).filter(Boolean).join(' ');
    return clean(node.getAttribute('aria-label') || labelled || text(node) || node.value || node.title);
  };
  const trigger = node => {
    if (!visible(node) || node.disabled || node.getAttribute('aria-disabled') === 'true') return false;
    if (node.tagName === 'BUTTON' && node.form && node.type !== 'button') return false;
    if (node.tagName === 'INPUT' && node.type !== 'button') return false;
    if (node.tagName === 'A' && node.hasAttribute('href')) return false;
    const label = named(node);
    return !parse.test(label) && /^(?:attach|upload|choose(?: a)? file|browse)(?:\s|$)/i.test(label);
  };
  const buttons = node => [...node.querySelectorAll('button,[role="button"],input[type="button"]')].filter(trigger);
  const filenameSelector = '[data-file-name],[data-uploaded-file-name],.filename,.file-name,.uploaded-file-name,'
    + '.file-upload__file-name,.file-upload__filename,[data-testid*="file-name"],[data-testid*="filename"],a[download]';
  const uploadControl = node => {
    if (!node.matches('button,[role="button"],input[type="button"]')) return false;
    if (node.tagName === 'BUTTON' && node.form && node.type !== 'button') return false;
    if (node.tagName === 'INPUT' && node.type !== 'button') return false;
    if (node.tagName === 'A' && node.hasAttribute('href')) return false;
    const label = named(node);
    return !parse.test(label) && (/^(?:attach|upload|choose(?: a)? file|browse)(?:\s|$)/i.test(label) ||
      /^remove(?: file| attachment)?$/i.test(label));
  };
  const uploadStatus = node => node.matches('progress,[role="progressbar"],[aria-busy="true"],'
      + '[data-uploading="true"],.uploading,.upload-progress,.file-upload--uploading,'
      + '[data-upload-complete="true"],[data-upload-error],.upload-error,.file-upload__error,[role="alert"]') ||
    /^(?:complete|completed|uploaded|success)$/i.test(node.getAttribute('data-upload-state') ||
      node.getAttribute('data-upload-status') || '') ||
    (node.matches('[role="status"]') && /\b(?:uploaded|upload complete|upload successful)\b/i.test(text(node)));
  // Project authored text without changing the DOM or dropping its label node.
  const filteredText = (node, omit, separator = '') => {
    const visit = current => {
      if (current.nodeType === 3) return current.textContent || '';
      if (current.nodeType !== 1 || (current !== node && omit(current))) return '';
      return [...current.childNodes].map(visit).join(separator);
    };
    return node ? clean(visit(node)) : '';
  };
  const authoredText = (node, applicationField = null) => filteredText(node, child =>
    child === applicationField || child.matches(filenameSelector) || uploadControl(child) || uploadStatus(child));
  const filenameText = node => filteredText(node, child => uploadControl(child) || uploadStatus(child));
  const applicationQuestion = node => {
    if (node.tagName !== 'LABEL') return null;
    const cores = [...node.children].filter(child => child.matches('.application-label'));
    const fields = [...node.children].filter(child => child.matches('.application-field'));
    if (!cores.length && !fields.length) return null;
    if (cores.length !== 1 || fields.length !== 1 || !visible(cores[0])) return '';
    // The observed wrapping label owns both children. Its field is dynamic UI;
    // any authored text outside that field remains part of the question.
    return authoredText(node, fields[0]);
  };
  const fileUploadQuestion = (node, control, binding = null) => {
    if (!node.matches('.file-upload[aria-labelledby]')) {
      return binding ? {container: node, label: '', blocked: true} : null;
    }
    if (!binding && !control?.matches('input[type="file"]')) return null;
    // The public widget's authored title and action UI are direct siblings.
    // Only its unique ARIA-linked title supplies purpose, never the nested
    // visually-hidden "Attach" label associated with the native input.
    const children = [...node.children];
    if (!binding && !children.some(child => child.matches('.label.upload-label,.file-upload__wrapper'))) return null;
    const titles = children.filter(child =>
      child.matches('label,legend,.label,.application-label,[data-upload-label],[class*="question-title"]') &&
      !child.matches(filenameSelector) && !uploadControl(child) && !uploadStatus(child));
    const wrappers = children.filter(child => child.matches('.file-upload__wrapper'));
    const ids = clean(node.getAttribute('aria-labelledby')).split(' ').filter(Boolean);
    const labelled = ids.length === 1 ? [...node.getRootNode().querySelectorAll('#' + CSS.escape(ids[0]))] : [];
    const author = titles.length === 1 && titles[0].matches('.label.upload-label') &&
      labelled.length === 1 && titles[0] === labelled[0] ? titles[0] : null;
    const action = binding ? binding[1] : wrappers.length === 1 ? wrappers[0] : null;
    const files = deep(node).filter(child => child.matches('input[type="file"]'));
    const valid = action && author && visible(author) && control?.ownerDocument === document &&
      files.length <= 1 && files.every(input => input === control) &&
      (!control.isConnected || action.contains(control)) &&
      (!binding || (author === binding[0] && author.ownerDocument === document &&
        action.ownerDocument === document)) &&
      (action.isConnected ? wrappers.length === 1 && wrappers[0] === action : wrappers.length === 0);
    if (!valid) return {container: node, label: '', blocked: true};
    // Match the existing label resolver's text-node projection of this actual
    // authored title. The disjoint action branch cannot supply its purpose.
    const label = filteredText(author, child =>
      child.matches(filenameSelector) || uploadControl(child) || uploadStatus(child), ' ');
    if (!label || /^attach(?: file)?$/i.test(label)) return {container: node, label: '', blocked: true};
    return {container: node, author, action, label};
  };
  const ashbyEntry = '.ashby-application-form-field-entry';
  const ashbyTitle = '.ashby-application-form-question-title';
  const ashbyQuestion = (node, input, binding = null, expectedIdentity = null) => {
    const identity = [node.getAttribute('data-field-path'), input?.id, input?.name];
    const files = deep(node).filter(child => child.matches('input[type="file"]'));
    const rejected = {container: node, ashby: true, identity, label: '', blocked: true,
      required: files.some(file => file.required || file.getAttribute('aria-required') === 'true')};
    const titles = [...node.querySelectorAll(ashbyTitle)].filter(title => title.closest(ashbyEntry) === node);
    const author = titles.length === 1 && titles[0].parentElement === node ? titles[0] : null;
    const action = binding ? binding[1] : [...node.children].find(child => child.contains(input));
    const form = node.closest('form');
    if (!node.matches(ashbyEntry) || !visible(node) || !author || !visible(author) || !action || action === author ||
        input?.ownerDocument !== document || !input.matches('input[type="file"]') ||
        (binding && (author !== binding[0] || form !== binding[2] ||
          identity.some((value, index) => value !== expectedIdentity[index]))) ||
        !action.isConnected || action.parentElement !== node ||
        files.some(file => file !== input) ||
        (input.isConnected && (files.length !== 1 || input.closest(ashbyEntry) !== node ||
          !action.contains(input) || input.form !== form || input.matches(':disabled') ||
          input.closest('[inert],[aria-disabled="true"]')))) return rejected;

    const root = node.getRootNode();
    const byId = id => [...root.querySelectorAll('#' + CSS.escape(id))];
    const references = clean(input.getAttribute('aria-labelledby')).split(' ').filter(Boolean);
    const referred = references.length === 1 ? byId(references[0]) : [];
    if ((input.id && (input.isConnected ? byId(input.id).length !== 1 : byId(input.id).length !== 0)) ||
        (author.hasAttribute('for') && (!input.id || author.getAttribute('for') !== input.id)) ||
        (references.length && (referred.length !== 1 || referred[0] !== author)) ||
        [...(input.labels || [])].some(label => label !== author && !(action.contains(label) && label.contains(input)))) {
      return rejected;
    }
    const label = filteredText(author, child =>
      child.matches(filenameSelector) || uploadControl(child) || uploadStatus(child), ' ');
    if (!label || parse.test(label) || /^(?:attach|upload|choose|browse)(?:\s+(?:a\s+)?file)?$/i.test(label)) return rejected;
    return {...rejected, author, action, form, label, blocked: false};
  };
  const question = (node, control = null, binding = null, ashbyIdentity = undefined) => {
    if (ashbyIdentity !== undefined) return ashbyQuestion(node, control, binding, ashbyIdentity).label;
    if (binding) return fileUploadQuestion(node, control, binding).label;
    const application = applicationQuestion(node);
    if (application !== null) return application;
    const field = fileUploadQuestion(node, control, binding);
    if (field !== null) return field.label;
    const own = clean(node.getAttribute('aria-label'));
    const root = node.getRootNode();
    const labelled = clean(node.getAttribute('aria-labelledby')).split(' ').filter(Boolean)
      .map(id => authoredText(root.getElementById?.(id))).filter(Boolean);
    let labels = own ? [own] : labelled;
    if (!labels.length) {
      const candidates = [...node.querySelectorAll('label,legend,.application-label,[data-upload-label],'
        + '[class*="label"],[class*="Label"],[class*="question-title"]')]
        .filter(label => visible(label) && !label.closest('button,[role="button"]') &&
          !label.matches(filenameSelector) &&
          (label.matches('label,legend') || !(uploadControl(label) || uploadStatus(label))));
      const direct = candidates.filter(label => label.parentElement === node);
      labels = (direct.length ? direct : candidates).map(label => authoredText(label)).filter(Boolean);
    }
    labels = [...new Set(labels)];
    return labels.length === 1 ? labels[0] : '';
  };
  const locate = (button, native = false) => {
    if (native && button.matches('input[type="file"]')) {
      const ashby = button.closest(ashbyEntry);
      if (ashby) return ashbyQuestion(ashby, button);
      const associated = [...(button.labels || [])];
      const owned = associated.filter(label => label.contains(button) && applicationQuestion(label) !== null);
      if (owned.length) {
        const container = owned[0];
        const field = [...container.children].filter(child => child.matches('.application-field'));
        const unique = associated.length === 1 && owned.length === 1 && field.length === 1 && field[0].contains(button);
        // An observed native control with ambiguous core labels stays bound
        // and blocked instead of falling through to a less-specific writer.
        return {container, label: unique ? question(container) : ''};
      }
      const field = button.closest('.file-upload[aria-labelledby]');
      if (field) {
        const found = fileUploadQuestion(field, button);
        if (found !== null) return found;
      }
    }
    let node = button.parentElement;
    for (let depth = 0; node && depth < 7; depth++, node = node.parentElement) {
      if (['FORM','BODY','HTML'].includes(node.tagName)) break;
      const label = question(node, button);
      if (label && !parse.test(label) && (native || resume.test(label) || explicit(node))) {
        return {container: node, label};
      }
    }
    return null;
  };
  const selectorFor = (node, prefix = '') => {
    const root = node.getRootNode();
    const escape = value => CSS.escape(value);
    let local;
    if (node.id && root.querySelectorAll('#' + escape(node.id)).length === 1) local = '#' + escape(node.id);
    else {
      const parts = [];
      for (let current = node; current?.nodeType === 1; current = current.parentElement) {
        let part = current.tagName.toLowerCase();
        if (current.parentElement) part += ':nth-child(' + ([...current.parentElement.children].indexOf(current) + 1) + ')';
        parts.unshift(part);
      }
      local = parts.join(' > ');
    }
    return prefix ? prefix + ' >>> ' + local : local;
  };
  const deep = node => {
    const roots = [node], result = [];
    for (let index = 0; index < roots.length && index < 32; index++) {
      for (const child of roots[index].querySelectorAll('*')) {
        result.push(child);
        if (child.shadowRoot) roots.push(child.shadowRoot);
      }
    }
    return result;
  };
"""

_CAPTURE_INPUT_SCRIPT = "selector => {" + _DOM_HELPERS + r"""
  let root = document, input;
  for (const part of selector.split(/\s*>>>\s*/)) {
    const matches = root.querySelectorAll(part);
    if (matches.length !== 1) return {};
    input = matches[0];
    root = input.shadowRoot || input;
  }
  if (!input?.matches('input[type="file"]')) return {};
  if (input.disabled) return {button: input};
  const found = locate(input, true);
  if (!found || (!found.blocked &&
      deep(found.container).filter(node => node.matches('input[type="file"]')).length !== 1)) return {button: input};
  return {container: found.container, button: input, author: found.author || null, action: found.action || null,
    form: found.form || null,
    field: {label: found.label, question_bound: Boolean(found.author && found.action),
      ashby: Boolean(found.ashby), ashby_identity: found.identity ?? null,
      required: Boolean(found.required || (found.author && /[*✱]\s*$/.test(found.label)))}};
}
"""

_DISCOVER_SCRIPT = "() => {" + _DOM_HELPERS + r"""
  const results = [], seen = new Set(), roots = [{root: document, prefix: ''}];
  for (let index = 0; index < roots.length && index < 32 && results.length < 64; index++) {
    const {root, prefix} = roots[index];
    for (const node of root.querySelectorAll('*')) {
      if (node.shadowRoot) roots.push({root: node.shadowRoot, prefix: selectorFor(node, prefix)});
    }
    for (const button of root.querySelectorAll('button,[role="button"],input[type="button"]')) {
      if (!trigger(button)) continue;
      const found = locate(button);
      if (!found || seen.has(found.container)) continue;
      const {container, label} = found;
      seen.add(container);
      // Existing native controls retain their original discovery and writer.
      if (deep(container).some(node => node.matches('input[type="file"]'))) continue;
      const candidates = buttons(container);
      if (candidates.length !== 1 || candidates[0] !== button) continue;
      const selector = selectorFor(container, prefix);
      const required = container.getAttribute('aria-required') === 'true' ||
        container.matches('[required],.required,.required-field') || /[*✱]|\brequired\b/i.test(label) ||
        Boolean(container.querySelector('[aria-required="true"],[required],[class*="required"]'));
      results.push({container, button, field: {selector, tag: container.tagName.toLowerCase(),
        control_type: 'file', label, required, control_id: container.id || '',
        name: container.getAttribute('data-field-name') || container.getAttribute('data-field-path') || '',
        section_heading: label, nearby_text: text(container).slice(0, 2000)}});
      if (results.length >= 64) break;
    }
  }
  return results;
}
"""

_READ_SCRIPT = "([container, button, expectedLabel, requireTrigger, kind, questionBinding = null, ashbyIdentity]) => {" + _DOM_HELPERS + r"""
  if (!container || container.ownerDocument !== document || !visible(container)) return {found: false};
  const label = question(container, button, questionBinding, ashbyIdentity);
  if (!label || label !== expectedLabel || parse.test(label) || !(kind === 'input' || resume.test(label) || explicit(container))) {
    return {found: false, changed_label: true};
  }
  const nativeCurrent = kind === 'input' && button?.isConnected && button.ownerDocument === document &&
    container.contains(button) && button.matches('input[type="file"]') && !button.disabled;
  if (requireTrigger && kind === 'input' && !nativeCurrent) return {found: false, changed_trigger: true};
  if (requireTrigger && kind !== 'input') {
    const current = buttons(container), found = button && locate(button);
    if (!trigger(button) || !container.contains(button) || current.length !== 1 || current[0] !== button ||
      found?.container !== container) return {found: false, changed_trigger: true};
  }
  const nodes = [container, ...deep(container)];
  const shown = nodes.filter(visible);
  const error = shown.some(node => node.getAttribute('aria-invalid') === 'true' ||
    (node.matches('[data-upload-error],.upload-error,.file-upload__error,[role="alert"]') && text(node)));
  const progress = shown.filter(node => node.matches('progress,[role="progressbar"]'));
  const progressDone = node => {
    const current = node.tagName === 'PROGRESS' ? (node.hasAttribute('value') ? Number(node.value) : NaN) :
      Number(node.getAttribute('aria-valuenow') ?? NaN);
    const maximum = node.tagName === 'PROGRESS' ? Number(node.max) : Number(node.getAttribute('aria-valuemax') || 100);
    return Number.isFinite(current) && maximum > 0 && current >= maximum;
  };
  const uploading = shown.some(node => node.matches('[aria-busy="true"],[data-uploading="true"],'
      + '.uploading,.upload-progress,.file-upload--uploading') && !progressDone(node)) ||
    progress.some(node => !progressDone(node));
  const names = new Set();
  for (const node of shown) {
    if (!node.matches(filenameSelector)) continue;
    const name = clean(node.getAttribute('data-uploaded-file-name') || node.getAttribute('data-file-name') ||
      node.getAttribute('download') || filenameText(node));
    if (name) names.add(name);
  }
  const completed = progress.some(progressDone) || shown.some(node =>
    node.matches('[data-uploaded-file-name],[data-upload-complete="true"],.uploaded-file-name') ||
    /^(?:complete|completed|uploaded|success)$/i.test(node.getAttribute('data-upload-state') ||
      node.getAttribute('data-upload-status') || '') ||
    (node.matches('[role="status"]') && /\b(?:uploaded|upload complete|upload successful)\b/i.test(text(node))));
  // Changing filename text under an old "uploaded" CSS class is selection,
  // not a new completion. Only an explicit uploaded-file attribute binds this
  // marker to a file; generic markers require an observed state transition.
  const completedFiles = [...new Set(shown.filter(node =>
    node.matches('[data-uploaded-file-name]')).map(node =>
      clean(node.getAttribute('data-uploaded-file-name'))).filter(Boolean))];
  return {found: true, files: [...names], uploading, upload_error: error, completed, completed_files: completedFiles,
    native_current: Boolean(nativeCurrent), native_files: nativeCurrent ? [...button.files].map(file => file.name) : []};
}
"""

_CHOOSER_OWNERSHIP_SCRIPT = r"""
(input, container) => Boolean(input?.matches('input[type="file"]') && input.isConnected &&
  input.ownerDocument === document && container?.isConnected && container.ownerDocument === document &&
  container.contains(input))
"""

_CONTAINS_SCRIPT = r"""
(container, selector) => {
  let root = document, found;
  for (const part of selector.split(/\s*>>>\s*/)) {
    const matches = root.querySelectorAll(part);
    if (matches.length !== 1) return false;
    found = matches[0];
    root = found.shadowRoot || found;
  }
  return found?.matches('input[type="file"]') && container.contains(found);
}
"""

_FAILURE_SNAPSHOT_SCRIPT = r"""
([container, control, capturedDocument, kind, expectedName]) => {
  const values = {native_document_current: capturedDocument ? capturedDocument === document : null};
  if (!container || !capturedDocument) return values;
  values.container_connected = Boolean(container.isConnected);
  values.container_document_current = container.ownerDocument === capturedDocument && capturedDocument === document;
  if (!values.container_connected || !values.container_document_current) return values;
  const visible = node => Boolean(node?.isConnected && !node.hidden &&
    !node.closest('[hidden],[aria-hidden="true"]') && node.getClientRects().length &&
    getComputedStyle(node).visibility !== 'hidden' && getComputedStyle(node).display !== 'none');
  values.container_visible = visible(container);
  if (control) {
    values.control_connected = Boolean(control.isConnected);
    values.control_owned = Boolean(control.isConnected && control.ownerDocument === capturedDocument &&
      container.contains(control));
    if (kind === 'input' && control.matches('input[type="file"]')) {
      values.control_disabled = Boolean(control.disabled);
      if (values.control_owned) {
        values.native_file_count = control.files.length;
        values.native_files_match_expected = expectedName === null ? null :
          control.files.length === 1 && control.files[0].name === expectedName;
      }
    }
  }
  // These exact visible Lever states are diagnostic only, never completion proof.
  const owner = container.parentElement;
  if (container.tagName === 'LABEL' && owner?.matches('li.application-question.resume') &&
      [...owner.children].filter(node => node.tagName === 'LABEL').length === 1) {
    const fields = [...container.children].filter(node => node.matches('.application-field'));
    const cores = [...container.children].filter(node => node.matches('.application-label'));
    if (fields.length === 1 && cores.length === 1) {
      for (const state of ['working', 'failure', 'success']) {
        const nodes = [...fields[0].children].filter(node => node.matches('.resume-upload-' + state));
        if (nodes.length) values['lever_' + state + '_visible'] = nodes.some(visible);
      }
      const oversize = [...owner.children].filter(node => node.matches('.resume-upload-oversize'));
      if (oversize.length) values.lever_oversize_visible = oversize.some(visible);
    }
  }
  return values;
}
"""


@dataclass(frozen=True)
class UploadFailureDiagnostics:
    """A later failure snapshot, distinct from the already rejected readback."""

    readback_phase: Literal["pre_write", "chooser_readback", "post_write", "verification"]
    readback_stage: Literal["unobserved", "unavailable", "question_changed", "trigger_changed", "read"]
    control_kind: Literal["input", "chooser", "unknown"]
    stage: Literal["failure_snapshot"] = "failure_snapshot"
    snapshot_native_document_current: bool | None = None
    snapshot_container_connected: bool | None = None
    snapshot_container_document_current: bool | None = None
    snapshot_container_visible: bool | None = None
    snapshot_control_connected: bool | None = None
    snapshot_control_owned: bool | None = None
    snapshot_control_disabled: bool | None = None
    snapshot_native_file_count: int | None = None
    snapshot_native_files_match_expected: bool | None = None
    readback_question_changed: bool | None = None
    readback_trigger_changed: bool | None = None
    readback_filename_count: int | None = None
    readback_filename_matches_expected: bool | None = None
    readback_uploading: bool | None = None
    readback_upload_error: bool | None = None
    readback_completed: bool | None = None
    readback_fresh_completion: bool | None = None
    baseline_completed: bool | None = None
    saw_progress: bool | None = None
    saw_completion_reset: bool | None = None
    snapshot_lever_working_visible: bool | None = None
    snapshot_lever_failure_visible: bool | None = None
    snapshot_lever_success_visible: bool | None = None
    snapshot_lever_oversize_visible: bool | None = None


@dataclass(frozen=True, kw_only=True)
class _UploadFailureAction(FieldAction):
    upload_diagnostics: UploadFailureDiagnostics


@dataclass
class _Slot:
    frame: Any
    container: Any
    button: Any
    raw: dict[str, Any]
    kind: str = "chooser"
    prototype: FieldState | None = None
    selected_name: str = ""
    saw_progress: bool = False
    baseline_completed: bool = False
    baseline_completed_files: tuple[str, ...] = ()
    saw_completion_reset: bool = False
    question_binding: tuple[Any, ...] | None = None


class NativeUploadControls:
    """One bounded registry per engine; descriptors refer to real containers."""

    def __init__(self) -> None:
        self._slots: dict[str, _Slot] = {}

    @staticmethod
    def identifies(field: FieldState) -> bool:
        return field.field_role in {_ROLE, _INPUT_ROLE}

    @staticmethod
    def _dispose(handle: Any) -> None:
        try:
            handle.dispose()
        except Exception:  # noqa: BLE001 - Already-destroyed browser handles need no recovery.
            return

    @staticmethod
    def _same(left: Any, right: Any) -> bool:
        if left is None or right is None:
            return left is right
        try:
            return left.evaluate("(previous, current) => previous === current", right) is True
        except Exception:  # noqa: BLE001 - Cross-document or detached handles cannot establish identity.
            return False

    @staticmethod
    def _in_current_document(frame: Any, node: Any) -> bool:
        try:
            return frame.evaluate("node => node.ownerDocument === document", node) is True
        except Exception:  # noqa: BLE001 - A replaced browser realm is a new observation.
            return False

    def _retained_ashby_slot(self, frame: Any, field: FieldState, container: Any = None,
                             button: Any = None) -> str | None:
        for key, slot in self._slots.items():
            if slot.frame is not frame or not slot.raw.get("ashby") or slot.prototype is None:
                continue
            if self._same(slot.button, button):
                return key
            if self._same(slot.container, container):
                try:
                    if slot.button.evaluate("input => input.isConnected") is True:
                        continue  # Two live inputs must remain separate held observations.
                except Exception:  # noqa: BLE001 - An unreadable old input cannot authorize a replacement.
                    pass
                return key
            # A repeated selector can retain a hold. It cannot refresh any native handle.
            if slot.prototype.selector == field.selector and self._in_current_document(frame, slot.container):
                return key
        return None

    def discover(
        self, frame: Any, frame_index: int, existing: Sequence[FieldState] = (),
    ) -> list[FieldState]:
        """Capture real file controls and add observed chooser-only slots.

        Pass the normal discovery list in ``existing``. A chooser that mounts a
        native input later keeps its original slot. Likewise, a provider that
        removes a real file input keeps the same observed slot, provided its
        container and native document survive. Open shadow roots use the
        engine's ``>>>`` protocol; closed roots and unlabeled widgets are held.
        """
        discovered: dict[str, FieldState] = {}
        captured: set[int] = set()
        unregistered: list[FieldState] = []
        for field in existing:
            if field.control_type != "file" or self.identifies(field) or field.field_role == "resume_parse":
                continue
            result = frame.evaluate_handle(_CAPTURE_INPUT_SCRIPT, field.selector)
            try:
                metadata = result.get_property("field")
                try:
                    raw = metadata.json_value()
                finally:
                    self._dispose(metadata)
                if not raw:
                    handle = result.get_property("button")
                    try:
                        retained = self._retained_ashby_slot(frame, field, button=handle.as_element())
                    finally:
                        self._dispose(handle)
                    if retained is not None:
                        discovered[retained] = self._field(self._slots[retained], frame, frame_index)
                        captured.add(id(field))
                    continue
                container = result.get_property("container").as_element()
                button = result.get_property("button").as_element()
                question_binding = None
                if raw.get("question_bound"):
                    author = result.get_property("author").as_element()
                    action = result.get_property("action").as_element()
                    if author is not None and action is not None:
                        question_binding = (author, action)
                        if raw.get("ashby"):
                            handle = result.get_property("form")
                            form = handle.as_element()
                            if form is None:
                                self._dispose(handle)
                            question_binding += (form,)
                    else:
                        self._dispose(author)
                        self._dispose(action)
                        raw["label"] = ""
                if container is None or button is None:
                    self._dispose(container)
                    self._dispose(button)
                    for handle in question_binding or ():
                        self._dispose(handle)
                    continue
                match = next((key for key, slot in self._slots.items()
                              if slot.frame is frame and slot.raw["label"] == raw["label"]
                              and bool(slot.raw.get("ashby")) == bool(raw.get("ashby"))
                              and slot.raw.get("ashby_identity") == raw.get("ashby_identity")
                              and self._same(slot.container, container)
                              and ((slot.question_binding is None and question_binding is None)
                                   or (slot.question_binding is not None and question_binding is not None
                                       and all(self._same(old, new) for old, new in zip(
                                           slot.question_binding, question_binding, strict=True))))
                              and ((not raw.get("ashby") and slot.selected_name) or self._same(slot.button, button))), None)
                if match is None:
                    match = self._retained_ashby_slot(frame, field, container, button)
                if match is not None:
                    self._dispose(container)
                    self._dispose(button)
                    for handle in question_binding or ():
                        self._dispose(handle)
                    slot = self._slots[match]
                elif len(self._slots) < _MAX_SLOTS:
                    match = f"native-upload:{len(self._slots) + 1}"
                    raw.update(field_id=match, stable_key=match, field_role=_INPUT_ROLE)
                    label = raw["label"] or field.label
                    if (raw["label"].endswith("*") and field.label.endswith("*")
                            and raw["label"][:-1].rstrip() == field.label[:-1].rstrip()):
                        # Required-star spacing does not create a new question
                        # or discard an existing meaningful answer binding.
                        label = field.label
                    slot = _Slot(frame, container, button, raw, kind="input",
                                 prototype=replace(field, label=label, required=field.required or bool(raw.get("required"))),
                                 question_binding=question_binding)
                    self._slots[match] = slot
                else:
                    self._dispose(container)
                    self._dispose(button)
                    for handle in question_binding or ():
                        self._dispose(handle)
                    if raw.get("ashby"):
                        unregistered.append(replace(field, field_role=_INPUT_ROLE))
                        captured.add(id(field))
                    continue
                discovered[match] = self._field(slot, frame, frame_index)
                captured.add(id(field))
            finally:
                self._dispose(result)
        result = frame.evaluate_handle(_DISCOVER_SCRIPT)
        try:
            properties = result.get_properties()
            rows = sorted((int(key), row) for key, row in properties.items() if key.isdecimal())
            for _, row in rows[:_MAX_SLOTS]:
                metadata = row.get_property("field")
                try:
                    raw = metadata.json_value()
                finally:
                    self._dispose(metadata)
                container = row.get_property("container").as_element()
                button = row.get_property("button").as_element()
                if container is None or button is None:
                    self._dispose(container)
                    self._dispose(button)
                    continue
                match = next((key for key, slot in self._slots.items()
                              if slot.frame is frame and slot.raw["label"] == raw["label"]
                              and self._same(slot.container, container)
                              and (slot.selected_name or self._same(slot.button, button))), None)
                if match is not None:
                    self._dispose(container)
                    self._dispose(button)
                    slot = self._slots[match]
                elif len(self._slots) < _MAX_SLOTS:
                    match = f"native-upload:{len(self._slots) + 1}"
                    raw.update(field_id=match, stable_key=match, field_role=_ROLE)
                    slot = _Slot(frame, container, button, raw)
                    self._slots[match] = slot
                else:
                    self._dispose(container)
                    self._dispose(button)
                    continue
                # Selectors are descriptive; only retained node identity grants access.
                if slot.kind == "chooser":
                    slot.raw["selector"] = raw["selector"]
                discovered[match] = self._field(slot, frame, frame_index)
        finally:
            for row in locals().get("properties", {}).values():
                self._dispose(row)
            self._dispose(result)
        # Successful widgets may replace Attach with Remove. They remain exactly
        # the same observed slot, but a replaced container never joins this path.
        for key, slot in self._slots.items():
            if slot.frame is not frame or key in discovered:
                continue
            if any(self._same(slot.container, self._slots[current].container) for current in discovered):
                # A freshly observed replacement control owns the new claim;
                # never duplicate its old descriptor or refresh the old handle.
                continue
            try:
                state = self._read(frame, slot, require_trigger=False)
            except Exception:  # noqa: BLE001 - Stale native realms must not be rediscovered from cached labels.
                state = {}
            if state.get("found"):
                discovered[key] = self._field(slot, frame, frame_index)
        kept = []
        for field in existing:
            if id(field) in captured:
                continue
            duplicate = False
            if field.control_type == "file":
                for key in discovered:
                    try:
                        duplicate = self._slots[key].container.evaluate(_CONTAINS_SCRIPT, field.selector) is True
                    except Exception:  # noqa: BLE001 - Unproven containment cannot suppress another field.
                        duplicate = False
                    if duplicate:
                        break
            if not duplicate:
                kept.append(field)
        return [*kept, *discovered.values(), *unregistered]

    @staticmethod
    def _field(slot: _Slot, frame: Any, frame_index: int) -> FieldState:
        if slot.prototype is not None:
            return replace(slot.prototype, frame_url=frame.url, frame_index=frame_index,
                           stable_key=slot.raw["stable_key"], field_role=_INPUT_ROLE)
        return FieldState.from_dict(slot.raw, frame_url=frame.url, frame_index=frame_index)

    @staticmethod
    def _read(frame: Any, slot: _Slot, *, require_trigger: bool) -> dict[str, Any]:
        arguments = [slot.container, slot.button, slot.raw["label"], require_trigger, slot.kind]
        if slot.question_binding is not None:
            arguments.append(list(slot.question_binding))
            if slot.raw.get("ashby"):
                arguments.append(slot.raw["ashby_identity"])
        return frame.evaluate(_READ_SCRIPT, arguments)

    def _resolve(self, engine: Any, field: FieldState) -> tuple[Any, _Slot]:
        frame = engine._frame(field)
        slot = self._slots.get(field.stable_key)
        label = "" if slot is None else slot.prototype.label if slot.prototype is not None else slot.raw["label"]
        if slot is None or slot.frame is not frame or label != field.label:
            raise ValueError("native upload slot was not observed in this frame")
        return frame, slot

    def _failure_snapshot(
        self, engine: Any, action: FieldAction, slot: _Slot, state: dict[str, Any], *,
        phase: Literal["pre_write", "chooser_readback", "post_write", "verification"],
        require_trigger: bool = False, baseline_observed: bool = False,
    ) -> FieldAction:
        """Annotate only a terminal failed read; snapshot errors cannot change it."""
        if action.status != FieldStatus.FAILED or action.field.control_type != "file" or not self.identifies(action.field):
            return action
        try:
            return self._failure_snapshot_data(engine, action, slot, state, phase=phase,
                                               require_trigger=require_trigger, baseline_observed=baseline_observed)
        except Exception:  # noqa: BLE001 - Even diagnostic construction failures preserve the original action.
            return action

    def _failure_snapshot_data(
        self, engine: Any, action: FieldAction, slot: _Slot, state: dict[str, Any], *,
        phase: Literal["pre_write", "chooser_readback", "post_write", "verification"],
        require_trigger: bool, baseline_observed: bool,
    ) -> FieldAction:
        expected_name = Path(str(action.expected)).name if action.expected is not None else None
        snapshot: dict[str, Any] = {}
        try:
            binding = engine._frame_bindings._binding(action.field)
            if binding is not None and binding.frame is slot.frame:
                result = slot.frame.evaluate(_FAILURE_SNAPSHOT_SCRIPT,
                    [slot.container, slot.button, binding.document, slot.kind, expected_name])
                if isinstance(result, dict):
                    snapshot = result
        except Exception:  # noqa: BLE001 - Diagnostic reads may never alter the rejected action.
            snapshot = {}

        def boolean(value: Any) -> bool | None:
            return value if type(value) is bool else None

        def count(value: Any) -> int | None:
            return value if type(value) is int and 0 <= value <= 1_000_000 else None

        found = state.get("found") is True
        question_changed = boolean(state.get("changed_label"))
        if found:
            question_changed = False
        trigger_changed = boolean(state.get("changed_trigger"))
        if found and require_trigger:
            trigger_changed = False
        if trigger_changed is True and question_changed is None:
            question_changed = False
        stage = ("question_changed" if question_changed else "trigger_changed" if trigger_changed else
                 "read" if found else "unavailable" if state.get("found") is False else "unobserved")
        names = state.get("files") if found else None
        names_observed = isinstance(names, (list, tuple)) and all(isinstance(name, str) for name in names)
        completed = boolean(state.get("completed")) if found else None
        baseline = boolean(slot.baseline_completed) if baseline_observed else None
        progress = boolean(slot.saw_progress) if baseline_observed else None
        reset = boolean(slot.saw_completion_reset) if baseline_observed else None
        fresh: bool | None = None
        if completed is False:
            fresh = False
        elif completed is True and baseline is not None and reset is not None:
            completed_files = state.get("completed_files")
            new_file = (isinstance(completed_files, (list, tuple)) and slot.selected_name in completed_files
                        and slot.selected_name not in slot.baseline_completed_files)
            fresh = not baseline or reset or new_file
        diagnostics = UploadFailureDiagnostics(
            readback_phase=phase, readback_stage=stage,
            control_kind=slot.kind if slot.kind in {"input", "chooser"} else "unknown",
            snapshot_native_document_current=boolean(snapshot.get("native_document_current")),
            snapshot_container_connected=boolean(snapshot.get("container_connected")),
            snapshot_container_document_current=boolean(snapshot.get("container_document_current")),
            snapshot_container_visible=boolean(snapshot.get("container_visible")),
            snapshot_control_connected=boolean(snapshot.get("control_connected")),
            snapshot_control_owned=boolean(snapshot.get("control_owned")),
            snapshot_control_disabled=boolean(snapshot.get("control_disabled")),
            snapshot_native_file_count=count(snapshot.get("native_file_count")),
            snapshot_native_files_match_expected=boolean(snapshot.get("native_files_match_expected")),
            readback_question_changed=question_changed, readback_trigger_changed=trigger_changed,
            readback_filename_count=count(len(names)) if names_observed else None,
            readback_filename_matches_expected=(list(names) == [expected_name] if names_observed and expected_name else None),
            readback_uploading=boolean(state.get("uploading")) if found else None,
            readback_upload_error=boolean(state.get("upload_error")) if found else None,
            readback_completed=completed, readback_fresh_completion=fresh,
            baseline_completed=baseline, saw_progress=progress, saw_completion_reset=reset,
            snapshot_lever_working_visible=boolean(snapshot.get("lever_working_visible")),
            snapshot_lever_failure_visible=boolean(snapshot.get("lever_failure_visible")),
            snapshot_lever_success_visible=boolean(snapshot.get("lever_success_visible")),
            snapshot_lever_oversize_visible=boolean(snapshot.get("lever_oversize_visible")),
        )
        return _UploadFailureAction(field=action.field, status=action.status, reason=action.reason,
                                    expected=action.expected, observed=action.observed, dry_run=action.dry_run,
                                    upload_diagnostics=diagnostics)

    def write(self, engine: Any, field: FieldState, value: Any) -> FieldAction | None:
        """Write a real native control after reviewed-document and job gates."""
        if not self.identifies(field):
            return None
        if engine.settings.dry_run:
            return FieldAction(field, FieldStatus.SKIPPED, "dry_run_would_fill", value, dry_run=True)
        if not engine.settings.allow_file_uploads:
            return FieldAction(field, FieldStatus.NEEDS_REVIEW, "file_upload_requires_explicit_job_permission", value)
        path = Path(str(value)).expanduser()
        if not path.is_file():
            return FieldAction(field, FieldStatus.FAILED, "file_not_found", str(path))
        try:
            frame, slot = self._resolve(engine, field)
            scope = getattr(engine, "_application_scope", None)
            if scope is not None and (field.frame_index, field.frame_url) not in scope:
                return FieldAction(field, FieldStatus.NEEDS_REVIEW, "outside_application_surface", value)
            before = self._read(frame, slot, require_trigger=True)
            if not before.get("found"):
                action = FieldAction(field, FieldStatus.FAILED, "native_upload_control_changed", value)
                return self._failure_snapshot(engine, action, slot, before, phase="pre_write", require_trigger=True)
            deadline = time.monotonic() + engine.settings.upload_timeout_ms / 1000

            def remaining() -> int:
                return max(1, int((deadline - time.monotonic()) * 1000))

            slot.selected_name, slot.saw_progress = "", False
            slot.baseline_completed = bool(before.get("completed"))
            slot.baseline_completed_files = tuple(before.get("completed_files", ()))
            slot.saw_completion_reset = False
            if slot.kind == "input":
                slot.button.set_input_files(str(path), timeout=remaining())
            else:
                with engine.page.expect_file_chooser(timeout=remaining()) as pending:
                    slot.button.click(timeout=remaining())
                chooser = pending.value
                if chooser.page is not engine.page or chooser.element.owner_frame() is not frame:
                    return FieldAction(field, FieldStatus.FAILED, "native_upload_chooser_context_changed", value)
                self._resolve(engine, field)
                readback = self._read(frame, slot, require_trigger=True)
                if not readback.get("found"):
                    action = FieldAction(field, FieldStatus.FAILED, "native_upload_control_changed", value)
                    return self._failure_snapshot(engine, action, slot, readback, phase="chooser_readback",
                                                  require_trigger=True, baseline_observed=True)
                # Page/frame identity cannot establish which question owns a
                # chooser. An unbound detached picker is deliberately held.
                if chooser.element.evaluate(_CHOOSER_OWNERSHIP_SCRIPT, slot.container) is not True:
                    return FieldAction(field, FieldStatus.FAILED, "native_upload_chooser_slot_unproven", value)
                chooser.set_files(str(path), timeout=remaining())
            slot.selected_name = path.name
            while True:
                self._resolve(engine, field)
                state = self._read(frame, slot, require_trigger=False)
                slot.saw_progress = slot.saw_progress or bool(state.get("uploading"))
                slot.saw_completion_reset = slot.saw_completion_reset or not bool(state.get("completed"))
                action = self._result(field, value, slot, state)
                if (action.status == FieldStatus.FILLED or not state.get("found") or state.get("upload_error")
                        or time.monotonic() >= deadline):
                    return self._failure_snapshot(engine, action, slot, state, phase="post_write", baseline_observed=True)
                frame.wait_for_timeout(min(100, remaining()))
        except Exception as exc:  # noqa: BLE001 - Failed chooser/readback never grants an upload claim.
            return FieldAction(field, FieldStatus.FAILED, f"native_upload_browser_error:{type(exc).__name__}", value)

    @staticmethod
    def _result(field: FieldState, expected: Any, slot: _Slot, state: dict[str, Any]) -> FieldAction:
        observed = state.get("files", [])
        native_selected = (slot.kind == "input" and state.get("native_current")
                           and state.get("native_files") == [slot.selected_name])
        native_conflict = (state.get("native_current")
                           and state.get("native_files", []) not in ([], [slot.selected_name]))
        new_file_completion = (slot.selected_name in state.get("completed_files", ())
                               and slot.selected_name not in slot.baseline_completed_files)
        fresh_completion = (state.get("completed")
                            and (not slot.baseline_completed or slot.saw_completion_reset or new_file_completion))
        acknowledged = observed == [slot.selected_name] and (fresh_completion or slot.saw_progress)
        ok = (state.get("found") and slot.selected_name == Path(str(expected)).name
              and not state.get("uploading") and not state.get("upload_error") and not native_conflict
              and (native_selected or acknowledged))
        if native_selected:
            observed = state["native_files"]
        return FieldAction(field, FieldStatus.FILLED if ok else FieldStatus.FAILED,
                           "native_upload_verified" if ok else "native_upload_not_confirmed", expected, observed)

    def verify(self, engine: Any, field: FieldState, expected: Any) -> FieldAction | None:
        """Recheck this slot, preserving standard readback for an intact input."""
        if not self.identifies(field):
            return None
        try:
            frame, slot = self._resolve(engine, field)
            state = self._read(frame, slot, require_trigger=False)
            action = self._result(field, expected, slot, state)
            return self._failure_snapshot(engine, action, slot, state, phase="verification",
                                          baseline_observed=bool(slot.selected_name))
        except Exception as exc:  # noqa: BLE001 - Final audit rejects detached nodes and replaced documents.
            return FieldAction(field, FieldStatus.FAILED, f"native_upload_browser_error:{type(exc).__name__}", expected)
