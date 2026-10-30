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
  if (el.type === 'file') return {found: true, files: Array.from(el.files || []).map(file => file.name)};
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
    selected_label: el.tagName === 'SELECT' ? Array.from(el.selectedOptions).map(o => o.text.trim()).join(', ') : null};
};
