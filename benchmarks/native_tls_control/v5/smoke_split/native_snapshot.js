(nativeDocument) => {
  if (nativeDocument !== document) throw new Error('native Document changed');
  const controls = [], roots = [], allElements = [];
  const visit = root => {
    roots.push(root);
    for (const element of root.querySelectorAll('*')) {
      allElements.push(element);
      if (element.shadowRoot) visit(element.shadowRoot);
    }
  };
  visit(document);
  const ids = new Map(allElements.map((element, index) => [element, `E${index + 1}`]));
  const text = element => element?.textContent ?? '';
  const rect = element => {
    const r = element.getBoundingClientRect();
    return {x: r.x, y: r.y, width: r.width, height: r.height};
  };
  const refs = (element, attr) => (element.getAttribute(attr) ?? '').split(/\s+/).filter(Boolean).map(id => {
    const root = element.getRootNode();
    const target = root.getElementById?.(id) ?? document.getElementById(id);
    return {id, found: Boolean(target), text: text(target)};
  });
  for (const element of allElements) {
    if (!element.matches('input,select,textarea,button,[role="combobox"],[role="listbox"],[role="radio"],[role="checkbox"],[contenteditable]:not([contenteditable="false"])')) continue;
    const tag = element.tagName.toLowerCase();
    const role = element.getAttribute('role');
    const attributes = {};
    for (const name of ['id','name','type','role','placeholder','autocomplete','required','disabled','multiple','accept','aria-label','aria-labelledby','aria-describedby','aria-required','aria-expanded','aria-controls','aria-owns','aria-autocomplete','contenteditable']) {
      if (element.hasAttribute(name)) attributes[name] = element.getAttribute(name);
    }
    const nativeSelect = tag === 'select';
    const datalist = tag === 'input' ? element.list : null;
    const options = nativeSelect ? Array.from(element.options) : datalist ? Array.from(datalist.options) : Array.from(element.querySelectorAll('[role="option"]'));
    const customOptions = role === 'combobox' || role === 'listbox';
    const style = getComputedStyle(element);
    controls.push({
      element_id: ids.get(element), tag, attributes,
      label_texts: element.labels ? Array.from(element.labels, label => text(label)) : [],
      aria_labelledby: refs(element, 'aria-labelledby'), aria_describedby: refs(element, 'aria-describedby'),
      fieldset_legend: text(element.closest('fieldset')?.querySelector(':scope > legend')),
      initial_public_value: 'value' in element ? element.value : null,
      initial_public_checked: 'checked' in element ? element.checked : null,
      initial_public_selected_index: nativeSelect ? element.selectedIndex : null,
      disabled: 'disabled' in element ? element.disabled : null,
      required: 'required' in element ? element.required : null,
      rect: rect(element), rendered: style.display !== 'none' && style.visibility !== 'hidden' && element.getClientRects().length > 0,
      form_element_id: element.form ? ids.get(element.form) ?? null : null,
      options: options.map(option => ({
        text: text(option), label: option.label ?? null, value: option.value ?? option.getAttribute('data-value'),
        disabled: option.disabled ?? null, selected: option.selected ?? option.getAttribute('aria-selected'),
        outer_html: option.outerHTML
      })),
      option_completeness: nativeSelect || datalist ? 'all_native_options_present_in_current_DOM' : customOptions ? 'unknown_unopened_or_virtualized_custom_options' : 'not_an_option_control',
      remote_or_conditional_options_unknown: customOptions,
      outer_html: element.outerHTML
    });
  }
  return {
    native_document_equal: nativeDocument === document,
    document_url: document.URL, base_uri: document.baseURI, title: document.title,
    ready_state: document.readyState, time_origin: performance.timeOrigin,
    viewport: {width: innerWidth, height: innerHeight, scroll_x: scrollX, scroll_y: scrollY},
    document_size: {width: document.documentElement?.scrollWidth, height: document.documentElement?.scrollHeight},
    body_text: document.body?.innerText ?? '', html: document.documentElement?.outerHTML ?? '',
    open_shadow_root_html: roots.slice(1).map(root => ({host_element_id: ids.get(root.host), html: root.innerHTML})),
    closed_shadow_roots_unknown: true,
    controls,
    forms: allElements.filter(element => element.tagName === 'FORM').map(element => ({
      element_id: ids.get(element), action: element.getAttribute('action'), method: element.getAttribute('method'),
      outer_html: element.outerHTML
    })),
    iframe_elements: allElements.filter(element => element.tagName === 'IFRAME').map(element => ({
      element_id: ids.get(element), src: element.getAttribute('src'), title: element.getAttribute('title'),
      sandbox: element.getAttribute('sandbox'), rect: rect(element)
    })),
    guard_counts: window.__unseen97GuardSnapshot?.() ?? null,
    dom_revision_at_snapshot: window.__unseen97DOMRevision?.() ?? null,
    dom_snapshot_complete: true,
    application_evidence_complete: false,
    unresolved: ['conditional_controls_not_revealed', 'closed_shadow_roots_not_observable', ...(controls.some(control => control.remote_or_conditional_options_unknown) ? ['custom_options_not_exhausted'] : [])]
  };
}
