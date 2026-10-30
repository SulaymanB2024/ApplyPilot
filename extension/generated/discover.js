// Copyright (C) 2026 ApplyPilot contributors
// SPDX-License-Identifier: AGPL-3.0-only
globalThis.ApplyPilotDiscover = () => {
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
  const resolveLabel = (el, root) => {
  const clean = (value) => String(value || '').replace(/\s+/g, ' ').trim();
  const text = (node) => clean(node && (node.innerText || node.textContent));
  // A wrapping label's innerText includes the select's option text.  Walk its
  // text nodes instead so the control cannot accidentally become its label.
  const textWithoutControl = (node, control) => {
    if (!node) return '';
    const walker = document.createTreeWalker(node, NodeFilter.SHOW_TEXT);
    const parts = [];
    for (let item = walker.nextNode(); item; item = walker.nextNode()) {
      if (!control.contains(item.parentNode)) parts.push(item.nodeValue);
    }
    return clean(parts.join(' '));
  };
  const identifier = /cards\s*\[|sha256\s*:|\b[0-9a-f]{8}-[0-9a-f-]{27,}\b/i;
  const usable = (value) => {
    value = clean(value);
    return value && !identifier.test(value) ? value : '';
  };
  const byId = (id) => root.getElementById ? root.getElementById(id) : document.getElementById(id);
  const explicit = el.id && root.querySelector
    ? root.querySelector('label[for="' + CSS.escape(el.id) + '"]') : null;
  const labelled = (el.getAttribute('aria-labelledby') || '').split(/\s+/).filter(Boolean)
    .map(id => text(byId(id))).filter(Boolean).join(' ');
  const wrapping = el.closest && el.closest('label');
  const container = el.closest && el.closest(
    '.application-question, .application-field, [data-field-path], [role="group"], fieldset, [class*="card"], .field'
  );
  let preceding = '';
  if (container) {
    const candidates = Array.from(container.querySelectorAll(
      'legend, .application-label, .ashby-application-form-question-title, [data-qa*="question"], [class*="question-title"], [class*="questionTitle"], h1, h2, h3, h4, p'
    ));
    for (const candidate of candidates) {
      if (candidate === el) continue;
      if (candidate.compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING) {
        const value = usable(textWithoutControl(candidate, el));
        if (value) preceding = value;
      }
    }
  }
  // Greenhouse and Lever put a visually styled "Attach" label around (or
  // explicitly associate it with) the native file input.  That is a button
  // caption, not the question.  Prefer the enclosing field's title for files.
  const direct = usable(textWithoutControl(explicit, el));
  let fileGroupLabel = '';
  if (el.type === 'file' && container && /^attach(?: file)?$/i.test(direct)) {
    const title = container.querySelector(
      ':scope > label, :scope > legend, :scope > .label, :scope > .application-label, :scope > [class*="question-title"], :scope > [class*="questionTitle"]'
    );
    fileGroupLabel = usable(textWithoutControl(title, el));
    if (/^attach(?: file)?$/i.test(fileGroupLabel)) fileGroupLabel = '';
  }
  const label = [fileGroupLabel, /^attach(?: file)?$/i.test(direct) ? '' : direct, labelled, el.getAttribute('aria-label'),
    textWithoutControl(wrapping, el), preceding]
    .map(usable).find(Boolean) || '';
  const context = clean([
    el.getAttribute('data-testid'), el.getAttribute('data-qa'), el.getAttribute('name'),
    el.getAttribute('id'), el.getAttribute('aria-label'), text(container)
  ].join(' '));
  const resumeParse = el.type === 'file' &&
    (/(?:autofill|auto.?fill).{0,30}(?:resume|résumé)|(?:resume|résumé).{0,30}(?:parse|autofill|auto.?fill)/i.test(context));
  return {label, role: resumeParse ? 'resume_parse' : ''};
};
  const labelFor = (el, root) => resolveLabel(el, root).label;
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
    const CHOICE_GROUP = '.ashby-application-form-input-yesno, form [role="group"]:has(> button[aria-pressed][type="button"] ~ button[aria-pressed][type="button"])';
    root.querySelectorAll('input, textarea, select, [role="combobox"], [contenteditable="true"], ' + CHOICE_GROUP).forEach((el, index) => {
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
      const yesno = el.matches(CHOICE_GROUP);
      const ashbyYesno = el.matches('.ashby-application-form-input-yesno');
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
        group_id: peers.length > 1 && group ? groupKey + '|' + el.type : '',
        group_required: Boolean(peers.length > 1 && (el.closest('.required-field') ||
          /[*✱]\s*$/.test(groupLabel) || ashbyRequired || (el.type === 'radio' && peers.some(peer => peer.required)))),
        options: locationChoices ? Array.from(new Set(Array.from(locationChoices.children).filter(o => o.getClientRects().length).map(text).filter(Boolean))) : yesno ? Array.from(el.querySelectorAll(ashbyYesno ? 'button[data-option]' : ':scope > button[aria-pressed]')).map(text) : el.tagName === 'SELECT' ? Array.from(el.options).filter(o => !o.disabled && o.value !== '').map(o => o.text.trim()) : peers.map(peer => labelFor(peer, root)),
        name: el.name || '', control_id: el.id || '', placeholder: el.getAttribute('placeholder') || '',
        option_value: ['radio', 'checkbox'].includes(el.type) ? el.value : '',
        section_heading: groupLabel,
        nearby_text: (help || text(ashbyOwner)) + (el.type === 'file' && el.getAttribute('accept') ? ' [accept: ' + el.getAttribute('accept') + ']' : ''),
        field_role: resolvedLabel.role
      });
    });
  }
  return results;
};
