"""Live-DOM form discovery and verified Playwright writes.

This module is clean-room code based only on browser platform behavior. It does
not contain third-party form recipes or application data.

Copyright (C) 2026 ApplyPilot contributors
SPDX-License-Identifier: AGPL-3.0-only
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from pathlib import Path
import re
import time
from typing import TYPE_CHECKING, Any

from .labels import LABEL_RESOLVER_JS
from .models import AutofillSettings, FieldAction, FieldState, FieldStatus
from .adapters import adapter_for_url
from .bindings import FrameBindings
from .application_scope import embedded_application_scope
from .combobox import AshbyInputSelection
from .combobox import committed_value as committed_combobox_value
from .combobox import committed_values as committed_combobox_values
from .equivalents import one_offered
from .combobox import enumerate_options as enumerate_combobox_options, select_option
from applypilot.us_states import US_STATES as _US_STATES

if TYPE_CHECKING:
    from .conditional_explanation import ConditionalExplanation
    from .country_authorization import CountryAuthorization
    from .verified_choice import VerifiedChoice

# The only buttons navigation may press: a step's own non-submitting Next (type=button only).
NAVIGATION_BUTTONS = ("continue", "next", "save and continue")
_STATIC_CHOICES_MAX = 20  # options listed before any typing that make a typeahead-shaped control a plain choice
_SCHOOL_STOPWORDS = {"the", "of", "at", "and", "in", "for"}


def _school_words(name: str) -> frozenset[str]:
    return frozenset(re.sub(r"[^a-z0-9]+", " ", name.casefold()).split()) - _SCHOOL_STOPWORDS


def _school_searches(name: str) -> list[tuple[str, str]]:
    """(text to type, name to match) for a school search, most specific first.

    School lists often hold the university under a shorter wording than the
    applicant's ("The University of X, Y School of Business"), and providers
    match from the start of the name: each comma part without a leading "The",
    then its shorter word prefixes. The match target stays the whole part.
    """
    searches = [(name, name)]
    for part in (piece.strip() for piece in name.split(",")):
        words = part.split()
        if words and words[0].casefold() == "the":
            words = words[1:]
        target = " ".join(words)
        for size in range(len(words), 1, -1):
            searches.append((" ".join(words[:size]), target))
    seen: set[str] = set()
    return [item for item in searches if not (item[0] in seen or seen.add(item[0]))][:10]

_OWNED_CHOICE_BUTTONS = r"""
const ashbyChoiceGroup = '.ashby-application-form-input-yesno';
const pressedChoiceGroup = 'form [role="group"]:has(> button[aria-pressed][type="button"] ~ button[aria-pressed][type="button"])';
const choiceGroup = ashbyChoiceGroup + ', ' + pressedChoiceGroup;
const choiceText = button => (button.innerText || button.textContent || '').trim();
const ownedChoiceButtons = group => Array.from(group.querySelectorAll(
  group.matches(ashbyChoiceGroup) ? 'button[data-option]' : ':scope > button[aria-pressed]'
)).filter(button => button.closest(choiceGroup) === group && button.isConnected &&
  button.getClientRects().length > 0 && getComputedStyle(button).visibility === 'visible' &&
  !button.closest('[hidden], [aria-hidden="true"], [inert]'));
"""

_DISCOVER_SCRIPT = r"""
() => {
  __OWNED_CHOICE_BUTTONS__
  const results = [];
  const roots = [{root: document, prefix: ''}];
  const seen = new Set();
  const cssEscape = (window.CSS && CSS.escape) ? CSS.escape : (s) => String(s).replace(/[^a-zA-Z0-9_-]/g, '\\$&');
  const text = (node) => node ? (node.innerText || node.textContent || '').trim() : '';
  const selectorFor = (el, prefix) => {
    if (el.id) return (prefix ? prefix + ' >>> ' : '') + '#' + cssEscape(el.id);
    const root = el.getRootNode();
    if (el.name) {
      let named = '[name=' + JSON.stringify(el.name) + ']';
      if (root.querySelectorAll(named).length !== 1 && el.hasAttribute('value')) named += '[value=' + JSON.stringify(el.getAttribute('value')) + ']';
      if (root.querySelectorAll(named).length === 1) return (prefix ? prefix + ' >>> ' : '') + named;
    }
    const path = [];
    for (let node = el; node && node.nodeType === 1; node = node.parentElement) {
      let part = node.tagName.toLowerCase();
      if (node.parentElement) part += ':nth-child(' + (Array.from(node.parentElement.children).indexOf(node) + 1) + ')';
      path.unshift(part);
      if (node.parentElement && node.parentElement.shadowRoot) {
        path.unshift('>>>');
        node = node.parentElement;
      }
    }
    const local = path.join(' > ');
    return prefix ? prefix + ' >>> ' + local : local;
  };
  const resolveLabel = __LABEL_RESOLVER__;
  const labelFor = (el, root) => resolveLabel(el, root).label;
  const historyFor = (el) => {
    let row = el.parentElement;
    while (row) {
      const marker = row.getAttribute('data-automation-id') || '';
      const kind = /^(education|workExperience)-\d+$/.exec(marker);
      const explicit = row.getAttribute('data-history-group') || row.getAttribute('data-repeat-group');
      if (kind || ['education', 'experience'].includes(explicit)) {
        const group = kind ? (kind[1] === 'education' ? 'education' : 'experience') : explicit;
        const peers = [...row.parentElement.children].filter(candidate => {
          if (kind) return new RegExp('^' + kind[1] + '-\\d+$').test(candidate.getAttribute('data-automation-id') || '');
          return (candidate.getAttribute('data-history-group') || candidate.getAttribute('data-repeat-group')) === group;
        });
        return {history_group: group, history_index: peers.indexOf(row)};
      }
      if (row.tagName === 'FIELDSET' || row.getAttribute('role') === 'group') {
        const heading = node => node.getAttribute('aria-label') || node.querySelector(':scope > legend')?.textContent || '';
        const family = heading(row).trim().match(/^(education(?: history)?|(?:work )?experience|employment history)(?:\s+\d+)?$/i);
        if (family && row.parentElement) {
          const group = /^education/i.test(family[1]) ? 'education' : 'experience';
          const peers = [...row.parentElement.children].filter(candidate => {
            const value = heading(candidate).trim();
            return group === 'education' ? /^education(?: history)?(?:\s+\d+)?$/i.test(value) :
              /^(?:(?:work )?experience|employment history)(?:\s+\d+)?$/i.test(value);
          });
          return {history_group: group, history_index: peers.indexOf(row)};
        }
      }
      row = row.parentElement;
    }
    return {};
  };
  while (roots.length) {
    const entry = roots.shift();
    const root = entry.root;
    if (!root || seen.has(root)) continue;
    seen.add(root);
    root.querySelectorAll('*').forEach(el => {
      if (el.shadowRoot) roots.push({root: el.shadowRoot, prefix: selectorFor(el, entry.prefix)});
    });
    // A choice made by pressing one of a group's buttons: Ashby's yes/no, or any form group of
    // aria-pressed buttons (a Workday-style Yes/No).
    root.querySelectorAll('input, textarea, select, [role="combobox"], [contenteditable="true"], ' + choiceGroup).forEach((el, index) => {
      if (el.disabled || el.readOnly || (['password', 'hidden', 'submit', 'reset', 'button', 'image'].includes(el.type) && el.getAttribute('role') !== 'combobox') || el.getAttribute('aria-hidden') === 'true') return;
      if (el.type !== 'file' && (!el.getClientRects().length || getComputedStyle(el).visibility === 'hidden')) return;
      const selector = selectorFor(el, entry.prefix);
      const resolvedLabel = resolveLabel(el, root);
      const label = resolvedLabel.label;
      const group = el.closest('fieldset, [role="group"], .application-question, .ashby-application-form-field-entry');
      const groupLabel = text(group && group.querySelector('legend, .application-label, .ashby-application-form-question-title'));
      const peers = group && ['radio', 'checkbox'].includes(el.type)
        ? Array.from(group.querySelectorAll('input')).filter(peer => peer.type === el.type && (peer.name === el.name || (el.type === 'checkbox' && group.matches('.ashby-application-form-input-checkbox-group')))) : ['radio','checkbox'].includes(el.type) ? [el] : [];
      // Lever marks every input required while its multiple-select question
      // requires a selection from the group, rather than every offered language.
      const logicalMultiple = el.type === 'checkbox' && peers.length > 1 && (group?.querySelector('.application-label.multiple-select') || group?.matches('.ashby-application-form-input-checkbox-group'));
      const yesno = el.matches(choiceGroup);
      const locationBinding = el.matches('input[data-qa="location-input"]') &&
        el.parentElement?.querySelector(':scope > input[type="hidden"][name="selectedLocation"]');
      const locationChoices = locationBinding && el.parentElement?.querySelector(
        ':scope > .dropdown-results, :scope > .dropdown-container .dropdown-results');
      const ashbyOwner = el.closest('[data-field-path]');
      const ashbyLabel = ashbyOwner?.querySelector('label.ashby-application-form-question-title') ||
        (yesno ? group?.querySelector('label.ashby-application-form-question-title') : null);
      const help = (el.getAttribute('aria-describedby') || '').split(/\s+/).filter(Boolean).map(id => text(root.getElementById ? root.getElementById(id) : null)).join(' ');
      const ashbyPath = ashbyOwner?.getAttribute('data-field-path');
      const namedKey = ashbyPath && el.name?.endsWith('_' + ashbyPath) ? ashbyPath : el.name || '';
      const primary = yesno || logicalMultiple || !el.name || namedKey === ashbyPath || el.id === ashbyPath;
      const ashbyRequired = primary && ashbyLabel && /_required_/.test(ashbyLabel.className);
      const groupKey = ashbyPath ? 'ashby:' + ashbyPath + '|' + (logicalMultiple ? 'multiple' : namedKey) : group ? selectorFor(group, entry.prefix) + '|' + el.name : '';
      const stableKey = ashbyPath ? groupKey + '|' + el.type + '|' + (['radio','checkbox'].includes(el.type) ? label : '') : selector;
      const providerQuestion = label + ' ' + groupLabel;
      // A Greenhouse yes/no question can happen to contain the words
      // "remote location" while using the same combobox-shaped markup.  It
      // is a choice question, not a provider-backed place lookup.
      const remoteWorkQuestion = /\b(?:do you plan|would you|will you|are you)\b[^?]*\bwork remotely\b/i.test(providerQuestion);
      // The label only breaks ties: sponsorship, authorization and visa questions that mention a
      // place are never place lookups. Static choices are told apart by their options
      // (AutofillEngine.enumerate_options), not by the wording.
      const placeVeto = /\b(?:sponsor\w*|authori[sz]\w*|visa)\b/i.test(label);
      const providerTypeahead = el.tagName === 'INPUT' && el.getAttribute('aria-autocomplete') === 'list' &&
        !remoteWorkQuestion && !placeVeto && /\b(location|located|city|school)\b/i.test(providerQuestion);
      const multiCombobox = el.getAttribute('role') === 'combobox' && el.tagName !== 'SELECT' &&
        (el.getAttribute('aria-multiselectable') === 'true' || /\[\]$/.test(el.id || el.name || '') ||
         el.closest('[aria-multiselectable="true"]') ||
         el.closest('[class*="control"], [class*="Control"], [data-combobox]')?.querySelector('[class*="multiValue"], [data-multi-value]'));
      const type = yesno ? 'button-choice' : (locationBinding || providerTypeahead) ? 'location-autocomplete' : el.getAttribute('role') === 'combobox' && el.tagName !== 'SELECT'
        ? (multiCombobox ? 'multi-select' : 'custom-dropdown') : (el.type || el.tagName.toLowerCase());
      results.push({
        field_id: [location.href, selector, label].join('|'), selector,
        tag: el.tagName.toLowerCase(), control_type: type, label,
        required: Boolean(!logicalMultiple && !(el.type === 'radio' && peers.length > 1 && group) && (el.required || el.getAttribute('aria-required') === 'true' || /[*✱]/.test(label) ||
          ashbyRequired)),
        stable_key: stableKey,
        ...historyFor(el), maxlength: el.maxLength > 0 ? el.maxLength : null,
        date_format: [el.getAttribute('data-date-format'), el.getAttribute('data-format'), el.placeholder]
          .find(value => /^(?:mm\s*\/\s*dd\s*\/\s*yyyy|dd\s*\/\s*mm\s*\/\s*yyyy|yyyy-mm-dd)$/i.test(value || '')) || '',
        group_id: peers.length > 1 && group ? groupKey + '|' + el.type : '',
        group_required: Boolean(peers.length > 1 && (el.closest('.required-field') ||
          /[*✱]\s*$/.test(groupLabel) || ashbyRequired || (el.type === 'radio' && peers.some(peer => peer.required)))),
        options: locationChoices ? Array.from(new Set(Array.from(locationChoices.children).filter(o => o.getClientRects().length).map(text).filter(Boolean))) : yesno ? ownedChoiceButtons(el).map(choiceText) : el.tagName === 'SELECT' ? Array.from(el.options).filter(o => !o.disabled && o.value !== '').map(o => o.text.trim()) : peers.map(peer => labelFor(peer, root)),
        name: el.name || '', control_id: el.id || '', placeholder: el.getAttribute('placeholder') || '',
        option_value: ['radio', 'checkbox'].includes(el.type) ? el.value : '',
        section_heading: groupLabel,
        nearby_text: (help || text(ashbyOwner)) + (el.type === 'file' && el.getAttribute('accept') ? ' [accept: ' + el.getAttribute('accept') + ']' : ''),
        field_role: resolvedLabel.role
      });
    });
  }
  return results;
}
""".replace("__LABEL_RESOLVER__", LABEL_RESOLVER_JS).replace("__OWNED_CHOICE_BUTTONS__", _OWNED_CHOICE_BUTTONS)

_WRITE_SCRIPT = r"""
([selector, kind, value]) => {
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
}
"""

_NATIVE_RENDER_SCRIPT = r"""
timeout => new Promise((resolve, reject) => {
  // The hosted guard captures Chromium's primitive before application code can
  // replace requestAnimationFrame with an application scheduler.
  const animationFrame = window.__applypilotNativeRequestAnimationFrame || requestAnimationFrame.bind(window);
  let count = 0;
  const timer = setTimeout(() => reject(new Error('native_render_timeout')), timeout);
  const rendered = () => {
    count += 1;
    if (count === 2) { clearTimeout(timer); resolve(true); }
    else animationFrame(rendered);
  };
  animationFrame(rendered);
})
"""

_TYPEAHEAD_OPTIONS_SCRIPT = r"""
el => {
  const visible = node => node.getClientRects().length && getComputedStyle(node).visibility === 'visible';
  const parent = el.parentElement;
  if (el.dataset.qa === 'location-input' &&
      parent?.querySelector(':scope > input[type="hidden"][name="selectedLocation"]')) {
    const menus = Array.from(parent.querySelectorAll(
      ':scope > .dropdown-results, :scope > .dropdown-container .dropdown-results')).filter(visible);
    return menus.length === 1 ? Array.from(menus[0].children).filter(visible) : [];
  }
  const ids = new Set(['aria-controls', 'aria-owns'].flatMap(name =>
    (el.getAttribute(name) || '').split(/\s+/).filter(Boolean)));
  let menu;
  if (ids.size) {
    if (ids.size !== 1) return [];
    const root = el.getRootNode();
    const shared = [...root.querySelectorAll('[aria-controls],[aria-owns]')].some(other =>
      other !== el && visible(other) && ['aria-controls','aria-owns'].some(name =>
        (other.getAttribute(name) || '').split(/\s+/).some(id => ids.has(id))));
    if (shared) return [];
    const nodes = Array.from(ids, id => Array.from(root.querySelectorAll(`#${CSS.escape(id)}`)));
    if (nodes.some(matches => matches.length > 1)) return [];
    const menus = nodes.flat().filter(node => node.matches('[role="listbox"]'));
    if (menus.length === 1) menu = menus[0];
  } else {
    // Older widgets place their menu beside the control in a single-field wrapper.
    for (let owner = parent, depth = 0; owner && depth < 3; owner = owner.parentElement, depth++) {
      if (owner.matches('form, [role="form"], body, html')) break;
      const controls = owner.querySelectorAll('input:not([type="hidden"]), select, textarea, [role="combobox"]');
      if (controls.length !== 1 || controls[0] !== el) break;
      const menus = Array.from(owner.querySelectorAll('[role="listbox"]')).filter(visible);
      if (menus.length > 1) return [];
      if (menus.length === 1) { menu = menus[0]; break; }
    }
  }
  if (!menu || !visible(menu)) return [];
  return Array.from(menu.querySelectorAll('[role="option"]'))
    .filter(option => option.closest('[role="listbox"]') === menu && visible(option) &&
      option.getAttribute('aria-disabled') !== 'true' && !option.matches(':disabled'));
}
"""


_READ_SCRIPT = r"""
([selector]) => {
  __OWNED_CHOICE_BUTTONS__
  let current = document;
  for (const part of selector.split(/\s*>>>\s*/)) {
    const found = current.querySelector(part.trim());
    if (!found) return {found: false};
    current = found.shadowRoot || found;
  }
  const el = current;
  if (el.type === 'file') {
    const visible = node => Boolean(node && !node.closest('[hidden],[aria-hidden="true"]') &&
      node.getClientRects().length && getComputedStyle(node).visibility === 'visible');
    // Greenhouse places the accepted name beside the inner .upload picker.
    // Prefer the enclosing question so that name and upload errors stay local.
    const scope = el.parentElement?.closest('.field,.application-field,.application-question,[data-upload-field],[data-field-path]')
      || el.parentElement?.closest('.file-upload,.upload');
    const busySelector = '[role="progressbar"],[aria-busy="true"],.uploading,[data-upload-status="uploading"]';
    const errorSelector = '[data-upload-error],.upload-error,.error-message,.field-error,.error,[role="alert"]';
    const busy = el.getAttribute('aria-busy') === 'true' || Boolean(scope && [scope, ...scope.querySelectorAll(busySelector)]
      .some(node => node.matches(busySelector) && visible(node)));
    const error = el.getAttribute('aria-invalid') === 'true' || Boolean(scope && Array.from(scope.querySelectorAll(errorSelector)).some(node =>
      visible(node) && (node.textContent || '').trim() &&
      (node.matches('[data-upload-error],.upload-error,.error-message,.field-error,.error') ||
       /\b(error|fail(?:ed|ure)?|reject(?:ed)?|unsupported|invalid|too large|exceed|unable)\b/i.test(node.textContent))));
    const native = Array.from(el.files || []).map(file => file.name);
    if (busy || error) return {found: true, files: [], uploading: busy, upload_error: error};
    // A nonempty picker is authoritative; a stale displayed name must never
    // mask a different file selected in that picker.
    if (native.length) return {found: true, files: native};
    const candidates = new Set();
    const root = el.getRootNode();
    for (const name of new Set([el.id, el.name])) {
      if (!name) continue;
      for (const suffix of ['_filename', '-filename', '-file-name']) {
        const node = root.getElementById?.(name + suffix);
        if (node && (!scope || scope.contains(node))) candidates.add(node);
      }
    }
    // Generic filename nodes are valid only inside this upload's own widget.
    // Never search the form/body or borrow another document's acknowledgement.
    if (scope && scope.querySelectorAll('input[type="file"]').length === 1) {
      scope.querySelectorAll('[data-file-name],[data-uploaded-file-name],.filename,.file-name,.uploaded-file-name,.file-upload__file-name')
        .forEach(node => candidates.add(node));
    }
    const names = new Set();
    for (const node of candidates) {
      if (!visible(node)) continue;
      const copy = node.cloneNode(true);
      copy.querySelectorAll('button,[role="button"],a').forEach(action => {
        if (action.matches('button,[role="button"]') || /^(remove|delete|replace|change|clear)\b/i.test((action.textContent || '').trim())) action.remove();
      });
      const name = (copy.textContent || '').trim();
      if (name) names.add(name);
    }
    return {found: true, files: Array.from(names)};
  }
  const hiddenSiblings = el.parentElement ? el.parentElement.querySelectorAll(':scope > input[type="hidden"]') : [];
  // A named binding, or a typeahead's single hidden sibling that holds the chosen suggestion.
  const locationBinding = el.parentElement?.querySelector(':scope > input[type="hidden"][name="selectedLocation"], :scope > input[type="hidden"][data-typeahead-selection]')
    || (el.getAttribute('role') === 'combobox' && el.getAttribute('aria-autocomplete') === 'list' && hiddenSiblings.length === 1 ? hiddenSiblings[0] : null);
  if (locationBinding || el.getAttribute('aria-autocomplete') === 'list') {
    let token = locationBinding?.value || el.dataset.selectedValue || '';
    let value = el.value;
    // A react-select search (Greenhouse school, city) empties its input on a
    // choice and shows the committed option beside it.
    const owner = !token && el.closest('[class*="select__control"], [class*="-control"]');
    const single = owner && owner.querySelector('[class*="single-value"], [class*="singleValue"]');
    if (single && (single.innerText || '').trim()) {
      value = single.innerText.trim();
      token = value;
    }
    return {found: true, value, selection_confirmed: Boolean(token.trim()), selection_token: token};
  }
  if (el.matches(choiceGroup)) {
    const selected = ownedChoiceButtons(el).filter(button => button.getAttribute('aria-pressed') === 'true');
    return {found: true, value: selected.length === 1 ? choiceText(selected[0]) : null};
  }
  return {found: true, value: (el.type === 'checkbox' || el.type === 'radio') ? el.checked : (el.value ?? el.textContent ?? ''),
    // Read validity without checkValidity(): that method fires invalid events.
    native_invalid: el.willValidate === true && el.validity?.valid === false,
    selected_label: el.tagName === 'SELECT' ? Array.from(el.selectedOptions).map(o => o.text.trim()).join(', ') : null};
}
""".replace("__OWNED_CHOICE_BUTTONS__", _OWNED_CHOICE_BUTTONS)

_BUTTON_CHOICE_PROOF = r"""
([doc, selector, label, offered, expected, phase, proof]) => {
  __OWNED_CHOICE_BUTTONS__
  if (doc !== document) return null;
  let root = doc;
  let group;
  for (const part of selector.split(/\s*>>>\s*/)) {
    const matches = root?.querySelectorAll(part);
    if (matches?.length !== 1) return null;
    group = matches[0];
    root = group.shadowRoot;
  }
  if (!group.matches(choiceGroup)) return null;
  const resolveLabel = __LABEL_RESOLVER__;
  if (resolveLabel(group, group.getRootNode()).label !== label) return null;
  const buttons = ownedChoiceButtons(group);
  if (buttons.length !== offered.length || buttons.some((button, i) => choiceText(button) !== offered[i])) return null;
  const matches = buttons.filter(button => choiceText(button) === expected);
  if (matches.length !== 1) return null;
  const option = matches[0];
  const form = group.closest('form');
  if (!(option instanceof HTMLButtonElement) || option.matches(':disabled') || option.form !== form ||
      option.closest('[aria-disabled="true"], [inert], a[href], label') ||
      (option.hasAttribute('role') && option.getAttribute('role') !== 'button') ||
      (option.type !== 'button' && (form || option.hasAttribute('type')))) return null;
  if (option.matches('[aria-label], [aria-labelledby]') &&
      resolveLabel(option, option.getRootNode()).label !== expected) return null;
  const tokens = buttons.map(button => button.getAttribute('data-option'));
  if (phase === 'capture') return {group, option, form, buttons, tokens, label, offered, expected, url: location.href};
  if (!proof || group !== proof.group || option !== proof.option || form !== proof.form ||
      label !== proof.label || expected !== proof.expected || location.href !== proof.url ||
      offered.length !== proof.offered.length || offered.some((name, i) => name !== proof.offered[i]) ||
      buttons.length !== proof.buttons.length ||
      buttons.some((button, i) => button !== proof.buttons[i] || tokens[i] !== proof.tokens[i])) return null;
  if (phase === 'click') {
    // Validate and activate the retained native node in one DOM operation.
    HTMLElement.prototype.click.call(proof.option);
    return true;
  }
  const pressed = buttons.filter(button => button.getAttribute('aria-pressed') === 'true');
  return {found: true, value: pressed.length === 1 ? choiceText(pressed[0]) : null};
}
""".replace("__LABEL_RESOLVER__", LABEL_RESOLVER_JS).replace("__OWNED_CHOICE_BUTTONS__", _OWNED_CHOICE_BUTTONS)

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
        self.discovery_errors: list[str] = []
        self.discovery_gates: list[str] = []  # gate codes behind skipped frames
        self._location_bindings: dict[tuple[int, str], tuple[str, str]] = {}
        self._button_choice_proofs: dict[tuple[int, str], Any] = {}
        self._combobox_options: dict[tuple[int, str, str], tuple[str, ...]] = {}
        self._ashby_input_selections: dict[tuple[int, str, str], AshbyInputSelection] = {}
        # Typeahead-shaped controls that showed a short static list before any typing.
        self._static_choices: set[tuple[int, str]] = set()
        self._frame_bindings = FrameBindings(page)
        self._frame_contexts: dict[int, Any] = {}
        self._application_scope: frozenset[tuple[int, str]] | None = None
        from applypilot.autofill.upload_controls import NativeUploadControls
        from applypilot.autofill.native_dates import NativeDates

        self._upload_controls = NativeUploadControls()
        self._native_dates = NativeDates(self)

    def discover(self) -> list[FieldState]:
        """Read the current DOM anew, including same-origin shadow roots and frames."""
        fields: list[FieldState] = []
        self.discovery_errors = []
        self.discovery_gates = []
        for index, frame in enumerate(self.page.frames):
            context = self._frame_bindings.capture_frame(frame)
            if self._frame_contexts.get(index) is not context:
                if index == 0:
                    self._application_scope = None
                # Provider choices and committed location tokens belong to the
                # document that supplied them, even when its URL is reused.
                self._combobox_options = {key: value for key, value in self._combobox_options.items() if key[0] != index}
                for key in list(self._ashby_input_selections):
                    if key[0] == index:
                        self._ashby_input_selections.pop(key).dispose()
                self._static_choices = {key for key in self._static_choices if key[0] != index}
                self._location_bindings = {key: value for key, value in self._location_bindings.items() if key[0] != index}
                for key in list(self._button_choice_proofs):
                    if key[0] == index:
                        self._frame_bindings._discard(self._button_choice_proofs.pop(key))
                self._frame_contexts[index] = context
            try:
                if not self._frame_chain_visible(frame):
                    continue
                raw_fields = frame.evaluate(_DISCOVER_SCRIPT)
                adapter = adapter_for_url(frame.url)
                if adapter is not None:
                    gate = adapter.gate(frame)
                    if gate:
                        self.discovery_errors.append(adapter.describe_gate(frame.url, gate).message)
                        self.discovery_gates.append(gate)
                        continue
                    raw_fields = adapter.discover(frame, raw_fields)
            except Exception:  # inaccessible or detached cross-origin frame
                self.discovery_errors.append(f"frame_{index}_unavailable")
                continue
            discovered = [FieldState.from_dict(item, frame_url=frame.url, frame_index=index) for item in raw_fields]
            if hasattr(frame, "evaluate_handle"):
                try:
                    discovered = self._upload_controls.discover(frame, index, discovered)
                except Exception:  # noqa: BLE001 - an unverified upload surface cannot be called complete
                    self.discovery_errors.append(f"frame_{index}_native_upload_controls_unavailable")
                try:
                    self._native_dates.discover(frame, discovered)
                except Exception:
                    self.discovery_errors.append(f"frame_{index}_native_date_controls_unavailable")
            for field in discovered:
                self._frame_bindings.bind(field, context)
                # This widget display disappears when a chip commits; actual
                # question/help text must still survive the final audit.
                if field.control_type == "multi-select" and field.nearby_text.strip() in {"Select...", "Select…"}:
                    field = self._copy_field(field, nearby_text="")
                fields.append(field)
        discovered = [self._copy_field(field, control_type="custom-dropdown")
                if field.control_type == "location-autocomplete"
                and (field.frame_index, field.stable_key or field.field_id) in self._static_choices else field
                for field in fields]
        scope = embedded_application_scope(discovered)
        if scope is not None:
            self._application_scope = scope
        return discovered

    def enumerate_options(self, fields: Sequence[FieldState]) -> list[FieldState]:
        """Actively expose options for custom dropdowns after passive discovery."""
        enriched = []
        application_scope = embedded_application_scope(fields)
        if application_scope is None:
            application_scope = self._application_scope
        for field in fields:
            if application_scope is not None and (field.frame_index, field.frame_url) not in application_scope:
                # Host navigation can unmount an embedded application. Keep
                # its descriptor, but never open it to collect answer choices.
                enriched.append(field)
                continue
            if field.control_type == "location-autocomplete" and not field.options:
                # Options decide first: a short list present before any typing (Yes/No, a few office
                # cities) is an ordinary combobox whatever the label says; a provider lookup shows
                # its options only after typing.
                key = (field.frame_index, field.stable_key or field.field_id, field.label)
                if key not in self._combobox_options:
                    try:
                        self._combobox_options[key] = enumerate_combobox_options(self._frame(field), field)
                    except Exception:
                        self._combobox_options[key] = ()
                options = self._combobox_options[key]
                if 0 < len(options) <= _STATIC_CHOICES_MAX:
                    self._static_choices.add((field.frame_index, field.stable_key or field.field_id))
                    field = self._copy_field(field, control_type="custom-dropdown", options=options)
                enriched.append(field)
                continue
            if field.control_type not in ("custom-dropdown", "multi-select") or field.options:
                enriched.append(field)
                continue
            # Labels disambiguate controls on hosts that reuse generated ids.
            # This cache lives for the page run, so rediscovery after a write
            # opens only genuinely new comboboxes.
            key = (field.frame_index, field.stable_key or field.field_id, field.label)
            if key not in self._combobox_options:
                try:
                    self._combobox_options[key] = enumerate_combobox_options(self._frame(field), field)
                except Exception:
                    self._combobox_options[key] = ()
            options = self._combobox_options[key]
            enriched.append(self._copy_field(field, options=options))
        return enriched

    def _copy_field(self, field: FieldState, **changes: Any) -> FieldState:
        copied = replace(field, **changes)
        self._frame_bindings.inherit(field, copied)
        self._native_dates.inherit(field, copied)
        return copied

    def same_context(self, original: FieldState, current: FieldState) -> bool:
        """Require both observations to belong to the same retained document."""
        return self._frame_bindings.same_context(original, current)

    @staticmethod
    def _frame_chain_visible(frame: Any) -> bool:
        current = frame
        while current.parent_frame is not None:
            element = current.frame_element()
            if not element.is_visible():
                return False
            current = current.parent_frame
        return True

    @staticmethod
    def _locator(frame: Any, selector: str) -> Any:
        """Resolve the discovery protocol's open-shadow boundary segments."""
        parts = re.split(r"\s*>>>\s*", selector)
        # The first segment is explicitly light DOM so a duplicate id in an
        # open shadow root cannot make an ordinary document selector ambiguous.
        locator = frame.locator("css:light=" + parts[0])
        for part in parts[1:]:
            locator = locator.locator(part)
        return locator

    def _scroll_to_field(self, frame: Any, selector: str) -> None:
        chain = []
        current = frame
        while current.parent_frame is not None:
            chain.append(current.frame_element())
            current = current.parent_frame
        for element in reversed(chain):
            element.scroll_into_view_if_needed(timeout=self.settings.render_timeout_ms)
        self._locator(frame, selector).scroll_into_view_if_needed(timeout=self.settings.render_timeout_ms)

    def _await_native_render(self, frame: Any) -> None:
        # A host deadline still applies if page timers themselves are frozen.
        frame.wait_for_function(_NATIVE_RENDER_SCRIPT, arg=self.settings.render_timeout_ms,
                                polling=50, timeout=self.settings.render_timeout_ms + 250)

    def fill(self, values: Mapping[str, Any]) -> list[FieldAction]:
        """Fill the current page by field id or normalized label, recording every outcome."""
        attempted: set[str] = set()
        # Writes may reveal dependent fields. Re-enumerate after every action;
        # a bounded ceiling also stops a broken form from creating an infinite loop.
        for _ in range(500):
            field = next((item for item in self.discover() if item.field_id not in attempted), None)
            if field is None:
                break
            attempted.add(field.field_id)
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
        from applypilot.autofill.navigation import ApplicationNavigation

        adapter = adapter_for_url(self.page.url)
        if adapter is not None:
            return adapter.run(self, values)
        navigation = ApplicationNavigation(self.page, self.page.url)
        for _page_number in range(self.settings.max_pages):
            problem = navigation.enter_step(self.discover())
            if problem:
                self.discovery_errors.append(problem)
                break
            self.fill(values)
            if not self.settings.fill_all_pages or not self.settings.auto_continue:
                break
            advanced, problem = navigation.advance(self)
            if problem:
                self.discovery_errors.append(problem)
            if problem or not advanced:
                break
        return list(self.actions)

    _OBSERVED_PAGE = r"""() => {
      const roots = [document], controls = [];
      for (let i = 0; i < roots.length; i++) for (const el of roots[i].querySelectorAll('*')) {
        if (el.shadowRoot) roots.push(el.shadowRoot);
        if (el.matches('input,textarea,select,[role=combobox],button[aria-haspopup=listbox]') &&
            (el.type === 'file' || el.getClientRects().length)) controls.push(el.outerHTML);
      }
      return location.href + document.body.innerText + JSON.stringify(controls);
    }"""

    def _observed_page(self) -> str:
        return self.page.evaluate(self._OBSERVED_PAGE)

    def _await_page_change(self, before: str, timeout_ms: int) -> bool:
        """Whether the step changed: in place, or by loading a new document (a Workday step URL)."""
        try:
            self.page.wait_for_function(f"before => ({self._OBSERVED_PAGE})() !== before", arg=before, timeout=timeout_ms)
            return True
        except Exception:
            # A full navigation destroys the waiting context; judge the document that replaced it.
            try:
                self.page.wait_for_load_state("domcontentloaded", timeout=timeout_ms)
                return self._observed_page() != before
            except Exception:
                return False

    def _frame(self, field: FieldState) -> Any:
        frame = self.page.frames[field.frame_index]
        if frame.url != field.frame_url:
            raise ValueError("frame navigated after discovery")
        return self._frame_bindings.validate_resolution(field, frame)

    def _button_choice_args(self, field: FieldState, value: str) -> list[Any]:
        document = self._frame_bindings._binding(field).document
        return [document, field.selector, field.label, list(field.options), value]

    def _write_button_choice(self, frame: Any, field: FieldState, value: Any) -> dict[str, Any] | None:
        from playwright.sync_api import Error

        if not isinstance(value, str):
            return None
        args = self._button_choice_args(field, value)
        proof = frame.evaluate_handle(_BUTTON_CHOICE_PROOF, [*args, "capture", None])
        key = (field.frame_index, field.stable_key or field.selector)
        try:
            if not proof.evaluate("proof => proof !== null"):
                return None
            self._scroll_to_field(frame, field.selector)
            button = proof.get_property("option")
            try:
                element = button.as_element()
                if element is None:
                    return None
                element.click(trial=True, timeout=self.settings.render_timeout_ms)
            except Error:
                return None
            finally:
                self._frame_bindings._discard(button)
            if self._frame(field) is not frame or frame.evaluate(_BUTTON_CHOICE_PROOF, [*args, "click", proof]) is not True:
                return None
            previous = self._button_choice_proofs.get(key)
            if previous is not None:
                self._frame_bindings._discard(previous)
            self._button_choice_proofs[key] = proof
            self._await_native_render(frame)
            return frame.evaluate(_BUTTON_CHOICE_PROOF, [*args, "read", proof]) or {"found": False}
        finally:
            if self._button_choice_proofs.get(key) is not proof:
                self._frame_bindings._discard(proof)

    def _write(self, field: FieldState, value: Any, *, conditional: ConditionalExplanation | None = None,
               choice: VerifiedChoice | None = None,
               country_authorization: CountryAuthorization | None = None) -> FieldAction:
        location_control = None
        location_started = False
        try:
            from applypilot.decide.forms.screening_facts import references_selected_country

            if country_authorization is not None and field.control_type != "button-choice":
                return FieldAction(field, FieldStatus.NEEDS_REVIEW, "unsupported_country_authorization_control", value)
            if country_authorization is None and (
                references_selected_country(field.label) or references_selected_country(field.section_heading)
            ):
                return FieldAction(field, FieldStatus.NEEDS_REVIEW, "selected_work_country_not_verified", value)
            if conditional is not None and field.control_type not in {"text", "textarea"}:
                return FieldAction(field, FieldStatus.NEEDS_REVIEW, "unsupported_conditional_control", value)
            if choice is not None and field.control_type != "custom-dropdown":
                return FieldAction(field, FieldStatus.NEEDS_REVIEW, "unsupported_verified_choice_control", value)
            frame = self._frame(field)
            if self._application_scope is not None and (field.frame_index, field.frame_url) not in self._application_scope:
                return FieldAction(field, FieldStatus.NEEDS_REVIEW,
                                   "ambiguous_application_surfaces" if not self._application_scope else "outside_application_surface",
                                   expected=value)
            adapter = adapter_for_url(frame.url)
            if adapter is not None and adapter.gate(frame):
                return FieldAction(field, FieldStatus.NEEDS_REVIEW, "account_or_challenge_gate", value)
            native_date = self._native_dates.write(self, field, value)
            if native_date is not None:
                return native_date
            if adapter is not None:
                action = adapter.write(self, field, value) if conditional is None and country_authorization is None else None
                if action is not None:
                    return action
                # A gate can yield to navigation even when this control falls
                # back to the generic writer instead of an adapter write.
                frame = self._frame(field)
            if field.control_type == "file" and self._is_resume_parse_input(field):
                return FieldAction(field, FieldStatus.SKIPPED, "resume_parse_input", expected=value)
            upload = self._upload_controls.write(self, field, value)
            if upload is not None:
                return upload
            if field.control_type == "file":
                if not self.settings.allow_file_uploads:
                    return FieldAction(field, FieldStatus.NEEDS_REVIEW, "file_upload_requires_explicit_job_permission")
                path = Path(str(value)).expanduser()
                if not path.is_file():
                    return FieldAction(field, FieldStatus.FAILED, "file_not_found", expected=str(path))
                self._locator(frame, field.selector).set_input_files(str(path), timeout=self.settings.upload_timeout_ms)
                self._await_native_render(frame)
                deadline = time.monotonic() + self.settings.upload_timeout_ms / 1000
                while True:
                    readback = frame.evaluate(_READ_SCRIPT, [field.selector])
                    observed = readback.get("files", [])
                    ok = bool(readback.get("found")) and observed == [path.name]
                    if ok or readback.get("upload_error") or time.monotonic() >= deadline:
                        break
                    frame.wait_for_timeout(100)
            elif field.control_type == "location-autocomplete":
                self._scroll_to_field(frame, field.selector)
                frame = self._frame(field)
                location_control = self._locator(frame, field.selector).element_handle(
                    timeout=self.settings.render_timeout_ms,
                )
                if location_control is None:
                    return FieldAction(field, FieldStatus.NEEDS_REVIEW, "location_control_unavailable", value)
                control = location_control
                expected = str(value).strip()
                is_school = "school" in (field.label + " " + field.section_heading).casefold()
                choice = None
                for search_text, target in (_school_searches(expected) if is_school
                                            else [(expected.split(",", 1)[0].strip(), expected)]):
                    # Typed key by key: a react-select search (Greenhouse school and
                    # city) opens its menu on key input, not on a pasted value.
                    control.fill("")
                    location_started = True
                    control.type(search_text, delay=25)
                    choice, matched = self._await_typeahead_option(frame, control, target, is_school)
                    if matched:
                        expected = target
                        break
                if choice is None:
                    return self._hold_location(field, value, control, "location_requires_one_observed_provider_option")
                location_key = (field.frame_index, field.stable_key or field.selector)
                proof_key = (field.frame_index, field.stable_key or field.field_id, field.label)
                previous_proof = self._ashby_input_selections.pop(proof_key, None)
                if previous_proof is not None:
                    previous_proof.dispose()
                selection = None
                try:
                    self._frame(field)
                    if not control.evaluate(f"(el, choice) => ({_TYPEAHEAD_OPTIONS_SCRIPT})(el).includes(choice)", choice):
                        return self._hold_location(field, value, control, "location_requires_one_observed_provider_option")
                    if not choice.evaluate("el => { const button = el.closest('button'); return !el.closest('a[href]') && (!button || !button.form || button.getAttribute('type') === 'button'); }"):
                        return self._hold_location(field, value, control, "location_choice_could_navigate_or_submit")
                    before = frame.evaluate(_READ_SCRIPT, [field.selector])
                    if adapter is not None and adapter.name == "ashby":
                        # Ashby's native autocomplete commits the full offered
                        # label into its input without exposing a hidden token.
                        # Retain the same open input before the owned click.
                        selection = AshbyInputSelection(" ".join(choice.inner_text().split()))
                        selection.capture(self._locator(frame, field.selector), field)
                        if selection.input is not None and not control.evaluate(
                            "(el, original) => el === original", selection.input,
                        ):
                            selection.dispose()
                    choice.click(timeout=self.settings.render_timeout_ms)
                except Exception:
                    if selection is not None:
                        selection.dispose()
                    raise
                finally:
                    choice.dispose()
                try:
                    self._await_native_render(frame)
                    result = frame.evaluate(_READ_SCRIPT, [field.selector])
                    observed = result.get("value")
                    binding = (str(value), result.get("selection_token", ""))
                    committed = result.get("selection_token") != before.get("selection_token") or self._location_bindings.get(location_key) == binding
                    matches_location = bool(self._matching_typeahead_indexes([str(observed or "")], expected, is_school))
                    ok = result.get("found") and result.get("selection_confirmed") and matches_location and committed
                    if ok:
                        self._location_bindings[location_key] = binding
                    elif (selection is not None and selection.read(frame, field)
                          and matches_location):
                        self._ashby_input_selections[proof_key] = selection
                        selection = None
                        ok = True
                    else:
                        return self._hold_location(field, value, control, "location_selection_not_committed", observed)
                finally:
                    if selection is not None:
                        selection.dispose()
            elif field.control_type == "button-choice":
                if country_authorization is not None:
                    self._scroll_to_field(frame, field.selector)
                    if not country_authorization.select(self._frame(field), field, value):
                        return FieldAction(field, FieldStatus.NEEDS_REVIEW, "selected_work_country_not_verified", value)
                    self._await_native_render(frame)
                    result = frame.evaluate(_READ_SCRIPT, [field.selector])
                else:
                    result = self._write_button_choice(frame, field, value)
                    if result is None:
                        return FieldAction(field, FieldStatus.NEEDS_REVIEW, "choice_button_could_submit_or_is_ambiguous")
                observed, ok = result.get("value"), result.get("found") and self._equal(field, value, result.get("value"))
                if country_authorization is not None and not country_authorization.current(self, field):
                    return FieldAction(field, FieldStatus.FAILED, "selected_work_country_changed_after_write", value, observed)
            elif field.control_type == "custom-dropdown":
                if isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
                    return FieldAction(field, FieldStatus.NEEDS_REVIEW, "single_select_requires_scalar", expected=value)
                self._scroll_to_field(frame, field.selector)
                # A preceding write can populate a previously empty menu.
                # Refresh it once at write time and still require an exact choice.
                key = (field.frame_index, field.stable_key or field.field_id, field.label)
                options = self._combobox_options.get(key)
                if not options:
                    from playwright.sync_api import Error

                    frame = self._frame(field)
                    try:
                        options = enumerate_combobox_options(frame, field)
                    except (Error, ValueError):
                        options = ()
                    self._combobox_options[key] = options
                offered = one_offered(value, options)
                matches = [offered] if offered else []
                if len(matches) != 1:
                    return FieldAction(field, FieldStatus.NEEDS_REVIEW,
                                       "combobox_requires_one_exact_observed_option", expected=value)
                previous = self._ashby_input_selections.pop(key, None)
                if previous is not None:
                    previous.dispose()
                selection = (AshbyInputSelection(matches[0])
                             if choice is None and adapter is not None and adapter.name == "ashby" else None)
                try:
                    if choice is not None:
                        if not choice.select(self._frame(field), field, matches[0]):
                            return FieldAction(field, FieldStatus.NEEDS_REVIEW,
                                               "combobox_owned_options_changed_or_ambiguous", expected=value)
                    else:
                        frame = self._frame(field)
                        try:
                            select_option(frame, field, matches[0], ashby_input=selection)
                        except ValueError:
                            return FieldAction(field, FieldStatus.NEEDS_REVIEW,
                                               "combobox_requires_one_exact_observed_option", expected=value)
                    self._await_native_render(frame)
                    frame = self._frame(field)
                    observed = committed_combobox_value(frame, field)
                    if not observed and selection is not None and (observed := selection.read(frame, field)):
                        self._ashby_input_selections[key] = selection
                        selection = None
                finally:
                    if selection is not None:
                        selection.dispose()
                if choice is not None and not choice.current(self, field):
                    return FieldAction(field, FieldStatus.FAILED,
                                       "verified_choice_context_changed_after_write", value, observed)
                value = matches[0]
                ok = self._equal(field, value, observed)
            elif field.control_type == "multi-select":
                if not isinstance(value, Sequence) or isinstance(value, (str, bytes)):
                    return FieldAction(field, FieldStatus.NEEDS_REVIEW, "multi_select_requires_values", expected=value)
                self._scroll_to_field(frame, field.selector)
                for option in value:
                    select_option(frame, field, str(option))
                    self._await_native_render(frame)
                # G7: the control can re-render after a selection. Poll the committed chips until they
                # match, and re-locate the control by its stable key if the old element is gone. The
                # wrapper is searched from the input's parent: an input that is itself
                # aria-multiselectable would otherwise match closest() and hide its own chips.
                deadline = time.monotonic() + self.settings.render_timeout_ms / 1000
                current, observed, ok = field, [], False
                while True:
                    try:
                        observed = committed_combobox_values(frame, current)
                    except Exception:
                        moved = next((item for item in self.discover() if item.frame_index == field.frame_index
                                      and field.stable_key and item.stable_key == field.stable_key), None)
                        current, observed = moved or current, []
                    ok = sorted(observed) == sorted(str(option) for option in value)
                    if ok or time.monotonic() >= deadline:
                        break
                    frame.wait_for_timeout(100)
            else:
                self._scroll_to_field(frame, field.selector)
                if field.control_type in {"checkbox", "radio"} and not isinstance(value, bool):
                    return FieldAction(field, FieldStatus.NEEDS_REVIEW, "explicit_boolean_required")
                if field.control_type in {"checkbox", "radio"}:
                    control = self._locator(frame, field.selector)
                    if (field.control_type == "checkbox" and value is False and control.evaluate(
                        "el => el.matches('input[type=checkbox][required]') && el.willValidate",
                    ) is True):
                        # A grouped label does not change an individual native
                        # checkbox constraint. Do not assert the opposite fact
                        # or claim the invalid unchecked state as a fill.
                        return FieldAction(field, FieldStatus.NEEDS_REVIEW, "native_required_checkbox_needs_review", value)
                    control.set_checked(value)
                    result = {"ok": True}
                else:
                    result = (conditional.write(self._frame(field), field, value, _WRITE_SCRIPT)
                              if conditional is not None else
                              frame.evaluate(_WRITE_SCRIPT, [field.selector, field.control_type, value]))
                from applypilot.autofill.date_equivalence import equivalent_calendar_dates

                reformatted_date = (not result.get("reason")
                                    and equivalent_calendar_dates(field, value, result.get("observed")))
                if not result.get("ok") and not reformatted_date:
                    return FieldAction(field, FieldStatus.FAILED, result.get("reason", "write_rejected"), value, result.get("observed"))
                # Let controlled frameworks commit a render before read-back.
                self._await_native_render(frame)
                readback = frame.evaluate(_READ_SCRIPT, [field.selector])
                observed = readback.get("value")
                # A false group-member write can precede a true selection.
                # Final verify() still enforces the group's native validity.
                if field.control_type not in {"checkbox", "radio"} and readback.get("native_invalid"):
                    return FieldAction(field, FieldStatus.FAILED, "native_constraint_invalid", value, observed)
                ok = readback.get("found") and (
                    self._equal(field, value, observed) or self._equal(field, value, readback.get("selected_label"))
                )
            status = FieldStatus.FILLED if ok else FieldStatus.FAILED
            reason = "verified_readback" if ok else "readback_mismatch"
            return FieldAction(field, status, reason, value, observed)
        except Exception as exc:
            if location_started and location_control is not None:
                self._clear_location(field, location_control)
            return FieldAction(field, FieldStatus.FAILED, f"browser_error:{type(exc).__name__}", value)
        finally:
            if location_control is not None:
                self._frame_bindings._discard(location_control)

    def verify(self, field: FieldState, expected: Any, *, await_render: bool = True) -> FieldAction:
        """Recheck a current control after other fields or frameworks changed it."""
        try:
            frame = self._frame(field)
            adapter = adapter_for_url(frame.url)
            if adapter is not None and adapter.gate(frame):
                return FieldAction(field, FieldStatus.FAILED, "account_or_challenge_gate", expected)
            native_date = self._native_dates.verify(self, field, expected)
            if native_date is not None:
                return native_date
            if adapter is not None:
                if field.control_type.startswith("ats-") or field.control_type == "select-multiple":
                    return adapter.verify(self, field, expected)
            upload = self._upload_controls.verify(self, field, expected)
            if upload is not None:
                return upload
            if field.control_type != "file":
                self._scroll_to_field(frame, field.selector)
                if await_render:
                    self._await_native_render(frame)
            frame = self._frame(field)
            proof = self._button_choice_proofs.get((field.frame_index, field.stable_key or field.selector))
            if field.control_type == "button-choice" and proof is not None:
                args = self._button_choice_args(field, str(expected))
                result = frame.evaluate(_BUTTON_CHOICE_PROOF, [*args, "read", proof]) or {"found": False}
            else:
                result = frame.evaluate(_READ_SCRIPT, [field.selector])
            if field.control_type == "file":
                observed = result.get("files", [])
                ok = observed == [Path(str(expected)).name]
            else:
                observed = result.get("value")
                ok = result.get("found") and (self._equal(field, expected, observed) or self._equal(field, expected, result.get("selected_label")))
                if field.control_type == "custom-dropdown":
                    observed = committed_combobox_value(frame, field)
                    if not observed:
                        key = (field.frame_index, field.stable_key or field.field_id, field.label)
                        selection = self._ashby_input_selections.get(key)
                        if selection is not None:
                            observed = selection.read(frame, field)
                            if not observed:
                                self._ashby_input_selections.pop(key).dispose()
                    ok = self._equal(field, expected, observed)
                elif field.control_type == "multi-select":
                    observed = committed_combobox_values(frame, field)
                    ok = (result.get("found") and isinstance(expected, Sequence)
                          and not isinstance(expected, (str, bytes))
                          and sorted(observed) == sorted(str(option) for option in expected))
                elif field.control_type == "location-autocomplete":
                    binding = self._location_bindings.get((field.frame_index, field.stable_key or field.selector))
                    is_school = "school" in (field.label + " " + field.section_heading).casefold()
                    targets = {target for _text, target in _school_searches(str(expected))} if is_school else {str(expected)}
                    matches = any(self._matching_typeahead_indexes([str(observed or "")], target, is_school)
                                  for target in targets)
                    ok = matches and result.get("selection_confirmed") is True and binding == (str(expected), result.get("selection_token"))
                    if not ok:
                        key = (field.frame_index, field.stable_key or field.field_id, field.label)
                        selection = self._ashby_input_selections.get(key)
                        if selection is not None:
                            committed = selection.read(frame, field)
                            ok = bool(committed) and any(self._matching_typeahead_indexes(
                                [committed], target, is_school,
                            ) for target in targets)
                            if not ok:
                                self._ashby_input_selections.pop(key).dispose()
                elif field.control_type != "multi-select" and result.get("native_invalid"):
                    return FieldAction(field, FieldStatus.FAILED, "native_constraint_invalid", expected, observed)
            return FieldAction(field, FieldStatus.FILLED if ok else FieldStatus.FAILED,
                               "verified_current_readback" if ok else "readback_changed_after_other_writes", expected, observed)
        except Exception as exc:
            return FieldAction(field, FieldStatus.FAILED, f"browser_error:{type(exc).__name__}", expected)

    def _click_named_button(self, names: tuple[str, ...]) -> bool:
        if any(name not in NAVIGATION_BUTTONS for name in names):
            raise ValueError("autofill navigation cannot invoke a submission control")
        if self.settings.dry_run:
            return False
        adapter = adapter_for_url(self.page.url)
        if adapter is not None:
            return adapter.advance(self)
        for name in names:
            if name not in NAVIGATION_BUTTONS:
                raise ValueError("autofill navigation cannot invoke a submission control")
            locator = self.page.get_by_role("button", name=re.compile(f"^{name}$", re.IGNORECASE))
            # The default HTML button type submits a form. Only an explicit
            # non-submitting navigation control can be used by this engine.
            if locator.count() == 1 and locator.first.get_attribute("type") == "button":
                locator.first.click()
                return True
        return False

    def _open_next_tab(self, visited: set[str]) -> bool:
        """Open only a forward tab whose panel shares the application owner."""
        from .navigation import APPLICATION_TAB

        if self.settings.dry_run:
            return False
        tabs = self.page.get_by_role("tab")
        for index in range(tabs.count()):
            tab = tabs.nth(index)
            try:
                if not tab.is_visible():
                    continue
                key = tab.evaluate(APPLICATION_TAB, list(visited))
                if not key:
                    continue
                visited.add(key)
                tab.click()
                self.page.wait_for_timeout(200)
                return True
            except Exception:
                continue
        return False

    @staticmethod
    def _is_resume_parse_input(field: FieldState) -> bool:
        """Recognize résumé-to-form import controls, which are never document uploads."""
        identity = " ".join((field.label, field.name, field.control_id, field.placeholder, field.nearby_text)).casefold()
        explicit = re.search(r"\b(?:autofill|auto[ -]?fill|import|parse|populate)\b.*\b(?:resume|résumé|cv)\b|\b(?:resume|résumé|cv)\b.*\b(?:autofill|auto[ -]?fill|import|parse|populate)\b", identity)
        fallback_label = " ".join((field.label, field.name, field.control_id, field.placeholder)).strip()
        resume_accept = "[accept:" in field.nearby_text.casefold() and bool(re.search(r"\.(?:pdf|docx?|rtf|txt)\b|application/pdf", identity))
        return bool(explicit or (not fallback_label and resume_accept))

    @staticmethod
    def _requires_review(field: FieldState) -> bool:
        label = (field.section_heading + " " + field.label).casefold()
        return any(term in label for term in _REVIEW_TERMS)

    def _await_typeahead_option(self, frame: Any, control: Any, expected: str, is_school: bool) -> tuple[Any, bool]:
        """Retain the matching native option so a menu reorder cannot change the click target."""
        deadline = time.monotonic() + self.settings.render_timeout_ms / 1000
        while True:
            options = control.evaluate_handle(_TYPEAHEAD_OPTIONS_SCRIPT)
            try:
                labels = options.evaluate("options => options.map(option => option.textContent || '')")
                matches = self._matching_typeahead_indexes(labels, expected, is_school)
                if matches:
                    choice = options.get_property(str(matches[0])).as_element() if len(matches) == 1 else None
                    return choice, True
            finally:
                options.dispose()
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return None, False
            frame.wait_for_timeout(min(50, remaining * 1000))

    @staticmethod
    def _matching_typeahead_indexes(options: list[str], expected: str, is_school: bool) -> list[int]:
        """Return exact schools or geographically consistent location options."""
        def normalize(text: str) -> str:
            return re.sub(r"[^a-z0-9]+", " ", text.casefold()).strip()
        target = normalize(expected)
        if is_school:
            exact = [index for index, option in enumerate(options) if normalize(option) == target]
            if exact:
                return exact
            # The same school worded differently ("The University of X at Y" listed
            # as "University of X - Y"): every significant word, and no other.
            words = _school_words(expected)
            return [index for index, option in enumerate(options) if words and _school_words(option) == words]
        country = {"united states", "united states of america", "usa", "us"}
        aliases = {"united states": country, "united states of america": country, "usa": country, "us": country}
        for name, code in _US_STATES.items():
            aliases[name] = aliases[code] = {name, code}
        wanted = [normalize(part) for part in expected.split(",") if normalize(part)]
        if not wanted:
            return []

        def matches(option: str) -> bool:
            offered = [normalize(part) for part in option.split(",") if normalize(part)]
            if not offered or offered[0] != wanted[0]:
                return False
            # Location selection requires all reviewed geographic components;
            # a city-only or city/region result is not enough to distinguish
            # identically named places in different countries.
            if len(offered) < len(wanted):
                return False
            for position in range(1, len(wanted)):
                if offered[position] not in aliases.get(wanted[position], {wanted[position]}):
                    return False
            return True

        return [index for index, option in enumerate(options) if matches(option)]

    def _hold_location(self, field: FieldState, value: Any, control: Any, reason: str,
                       observed: Any = None) -> FieldAction:
        if not self._clear_location(field, control):
            return FieldAction(field, FieldStatus.FAILED, "location_cleanup_unverified", value, observed)
        return FieldAction(field, FieldStatus.NEEDS_REVIEW, reason, value, observed)

    def _clear_location(self, field: FieldState, control: Any) -> bool:
        """Roll back the exact typed input, even while the provider locks it."""
        self._location_bindings.pop((field.frame_index, field.stable_key or field.selector), None)
        key = (field.frame_index, field.stable_key or field.field_id, field.label)
        selection = self._ashby_input_selections.pop(key, None)
        if selection is not None:
            selection.dispose()
        try:
            self._frame(field)
            script = r"""(el, [selector, label]) => {
              if (!(el instanceof HTMLInputElement) || !el.isConnected || el.ownerDocument !== document ||
                  !['text', 'search'].includes(el.type)) return false;
              let root = document;
              let target;
              for (const part of selector.split(/\s*>>>\s*/)) {
                const matches = root?.querySelectorAll(part);
                if (matches?.length !== 1) return false;
                target = matches[0];
                root = target.shadowRoot;
              }
              const resolveLabel = __LABEL_RESOLVER__;
              if (target !== el || resolveLabel(el, el.getRootNode()).label !== label) return false;
              const bindings = el.parentElement?.querySelectorAll(
                ':scope > input[type="hidden"][name="selectedLocation"], ' +
                ':scope > input[type="hidden"][data-typeahead-selection]'
              ) || [];
              const binding = bindings[0];
              if (bindings.length > 1 || (binding && binding.form !== el.form)) return false;
              const setValue = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
              setValue.call(el, '');
              if (binding) setValue.call(binding, '');
              delete el.dataset.selectedValue;
              for (const name of ['input', 'change', 'blur']) {
                el.dispatchEvent(new Event(name, {bubbles: true, composed: true}));
              }
              return el.isConnected && el.value === '' && !el.dataset.selectedValue &&
                (!binding || (binding.isConnected && binding.value === ''));
            }""".replace("__LABEL_RESOLVER__", LABEL_RESOLVER_JS)
            return control.evaluate(script, [field.selector, field.label]) is True
        except Exception:  # noqa: BLE001 - A lost native input cannot prove rollback.
            return False

    @staticmethod
    def _equal(field: FieldState, expected: Any, observed: Any) -> bool:
        if isinstance(expected, bool):
            return observed is expected
        if str(expected) == str(observed):
            return True
        from applypilot.autofill.date_equivalence import equivalent_calendar_dates

        if equivalent_calendar_dates(field, expected, observed):
            return True
        if field.tag == "input" and field.control_type == "tel":
            expected_text, observed_text = str(expected), str(observed)
            allowed = re.compile(r"^\+[0-9 ()\-.]+$")
            return bool(allowed.fullmatch(expected_text) and allowed.fullmatch(observed_text) and
                        re.sub(r"[ ()\-.]", "", expected_text) == re.sub(r"[ ()\-.]", "", observed_text))
        return str(expected) == str(observed)
