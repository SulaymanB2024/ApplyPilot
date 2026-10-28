"""Conservative, human-readable labels for discovered form controls.

Copyright (C) 2026 ApplyPilot contributors
SPDX-License-Identifier: AGPL-3.0-only
"""

from __future__ import annotations

from collections.abc import Iterable
import re
from typing import NamedTuple


_IDENTIFIER = re.compile(
    r"(?:cards\s*\[|sha256\s*:|\b[0-9a-f]{8}-[0-9a-f-]{27,}\b)", re.IGNORECASE
)


class ResolvedLabel(NamedTuple):
    """The display label and any non-writable semantic role for a control."""

    label: str
    role: str = ""


def resolve_label(*candidate_groups: Iterable[str], resume_parse: bool = False) -> ResolvedLabel:
    """Return the first human label, preserving the caller's precedence order.

    Each iterable represents one source (explicit label, ARIA reference, and so
    on). Identifier-shaped implementation details are deliberately discarded.
    """

    for group in candidate_groups:
        for candidate in group:
            normalized = " ".join(str(candidate).split())
            if normalized and not _IDENTIFIER.search(normalized):
                return ResolvedLabel(normalized, "resume_parse" if resume_parse else "")
    return ResolvedLabel("", "resume_parse" if resume_parse else "")


# This expression is embedded in the discovery program. Keep it standalone so
# browser tests can exercise exactly the resolver used by AutofillEngine.
LABEL_RESOLVER_JS = r"""(el, root) => {
  const clean = (value) => String(value || '').replace(/\s+/g, ' ').trim();
  const text = (node) => {
    if (!node) return '';
    const copy = node.cloneNode(true);
    copy.querySelectorAll('[data-single-value],[class*="singleValue"]').forEach(value => {
      const owner = value.closest('[data-combobox],[class*="control"],[class*="Control"]');
      if (owner && owner.querySelector('[role="combobox"]')) value.remove();
    });
    copy.querySelectorAll('input,select,textarea,[role="combobox"],[role="listbox"],[data-file-name]').forEach(value => value.remove());
    return String(copy.textContent || '').replace(/\s+/g, ' ').trim();
  };
  // A wrapping label's innerText includes the select's option text.  Walk its
  // text nodes instead so the control cannot accidentally become its label.
  const textWithoutControl = (node, control) => text(node);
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
}"""


__all__ = ["LABEL_RESOLVER_JS", "ResolvedLabel", "resolve_label"]
