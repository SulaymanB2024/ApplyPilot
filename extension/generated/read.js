// Copyright (C) 2026 ApplyPilot contributors
// SPDX-License-Identifier: AGPL-3.0-only
globalThis.ApplyPilotRead = ([selector]) => {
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
  if (el.matches('.ashby-application-form-input-yesno, [role="group"]')) {
    const selected = Array.from(el.querySelectorAll('button[aria-pressed="true"]'));
    return {found: true, value: selected.length === 1 ? selected[0].textContent.trim() : null};
  }
  return {found: true, value: (el.type === 'checkbox' || el.type === 'radio') ? el.checked : (el.value ?? el.textContent ?? ''),
    // Read validity without checkValidity(): that method fires invalid events.
    // Unchecked radio/checkbox writes may precede another group selection.
    native_invalid: !['checkbox', 'radio'].includes(el.type) && el.willValidate === true && el.validity?.valid === false,
    selected_label: el.tagName === 'SELECT' ? Array.from(el.selectedOptions).map(o => o.text.trim()).join(', ') : null};
};
