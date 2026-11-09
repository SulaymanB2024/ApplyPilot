# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Shared passive account inspection across the document and open shadow roots."""

SHADOW_ELEMENTS = r"""
  const visible = el => el && el.getClientRects().length &&
    getComputedStyle(el).visibility !== 'hidden' && getComputedStyle(el).display !== 'none';
  const roots = [document], elements = [];
  for (let index = 0; index < roots.length; index++) {
    for (const el of roots[index].querySelectorAll('*')) {
      elements.push(el);
      if (el.shadowRoot) roots.push(el.shadowRoot);
    }
  }
"""

SIGNED_IN = "() => {" + SHADOW_ELEMENTS + r"""
  const auth = elements.some(el => el.matches('input[type=password]') && visible(el));
  const text = elements.filter(el => el.matches('button,a,[role=button]') && visible(el))
    .map(el => (el.innerText || el.textContent || '').trim().toLowerCase());
  const headings = elements.filter(el => el.matches('h1,h2,h3,[role=heading]') && visible(el))
    .map(el => (el.innerText || el.textContent || '').trim().toLowerCase());
  const application = elements.some(el => visible(el) && el.matches('input[type=file], ' +
    '[data-automation-id="jobApplication"],form[data-application],[data-qa="application-form"]'));
  return !auth && (text.some(value => /^(sign out|log out|my account|candidate home)$/.test(value)) ||
    application && headings.some(value => /application|my experience|my information|review/.test(value)));
}
"""
