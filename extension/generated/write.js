// Copyright (C) 2026 ApplyPilot contributors
// SPDX-License-Identifier: AGPL-3.0-only
globalThis.ApplyPilotWrite = ([selector, kind, value]) => {
  const phoneEqual = (expected, observed) => {
    const allowed = /^\+[0-9 ()\-.]+$/;
    return allowed.test(String(expected)) && allowed.test(String(observed)) &&
      String(expected).replace(/[ ()\-.]/g, '') === String(observed).replace(/[ ()\-.]/g, '');
  };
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
  if (el.isContentEditable) {
    el.textContent = String(value); emit();
    return {ok: el.textContent === String(value), observed: el.textContent};
  }
  const proto = el.tagName === 'TEXTAREA' ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
  const descriptor = Object.getOwnPropertyDescriptor(proto, 'value');
  if (descriptor && descriptor.set) descriptor.set.call(el, String(value)); else el.textContent = String(value);
  // Native prototype setters plus composed events update React, Vue, and Angular controlled inputs.
  emit();
  const observed = el.value ?? el.textContent ?? '';
  return {ok: String(observed) === String(value) || (el instanceof HTMLInputElement && el.type === 'tel' && phoneEqual(value, observed)), observed};
};
