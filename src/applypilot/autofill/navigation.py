# SPDX-License-Identifier: AGPL-3.0-only
"""Posting identity and progress checks shared by every form executor."""
from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Iterable
from typing import Any
from urllib.parse import parse_qs, urldefrag, urljoin, urlsplit

from applypilot.platforms import https_origin, is_excluded_application, resolve_platform


_SURFACE = r"""() => {
  const visible = el => Boolean(el && !el.closest('[hidden],[aria-hidden="true"],[inert]') &&
    el.getClientRects().length && getComputedStyle(el).visibility !== 'hidden');
  const text = el => (el.innerText || el.textContent || '').replace(/\s+/g, ' ').trim();
  const roots = [document];
  for (let i = 0; i < roots.length; i++) {
    for (const el of roots[i].querySelectorAll('*')) if (el.shadowRoot) roots.push(el.shadowRoot);
  }
  const query = selector => roots.flatMap(root => [...root.querySelectorAll(selector)]).filter(visible);
  const headings = query('h1,h2,h3,[role="heading"],[role="status"]').map(text);
  const buttons = query('button,input[type="submit"],[role="button"]');
  const name = el => text(el) || el.value || el.getAttribute('aria-label') || '';
  const submit = buttons.filter(el => /^(?:submit(?: application)?|send application)$/i.test(name(el)));
  const owned = el => {
    for (let node = el; node; node = node.parentElement || node.getRootNode().host) {
      if (node.matches('form,[role="form"],[data-application-form]')) return true;
    }
    return false;
  };
  return {
    account_home: headings.some(value => /^(?:candidate home|candidate profile|my applications)$/i.test(value)),
    confirmation: headings.some(value => /^(?:thank you for (?:applying|your application)|application (?:submitted|received)|we (?:have )?received your application|your application (?:has been |was )?(?:submitted|received))(?:[.!]|$)/i.test(value)),
    review: headings.some(value => /^review(?: (?:your )?application| and submit)?(?:[.!:]|$)/i.test(value)),
    submit: submit.length === 1,
    terminal_submit: submit.length === 1 && submit[0].type === 'submit' && owned(submit[0]) &&
      !buttons.some(el => /^(?:next|continue|save and continue)$/i.test(name(el))),
    overview: query('[role="tab"][aria-selected="true"]')
      .some(el => /^(?:overview|job details|job description)$/i.test(text(el))),
  };
}"""


# A tab is a form section only when both panels belong to the same application
# owner. Header tabs such as Ashby's Overview/Application are not form steps.
APPLICATION_TAB = r"""(tab, visited) => {
  const visible = el => Boolean(el && !el.closest('[hidden],[aria-hidden="true"],[inert]') &&
    el.getClientRects().length && getComputedStyle(el).visibility !== 'hidden');
  const list = tab.closest('[role="tablist"]');
  const button = tab.closest('button');
  if (!list || !visible(tab) || tab.getAttribute('aria-disabled') === 'true' || tab.disabled ||
      tab.closest('a[href]') || tab.matches('input[type="submit"],input[type="image"]') ||
      (button && button.getAttribute('type') !== 'button')) return null;
  const tabs = [...list.querySelectorAll('[role="tab"]')].filter(el => el.closest('[role="tablist"]') === list);
  const selected = tabs.filter(el => visible(el) && el.getAttribute('aria-selected') === 'true');
  if (selected.length !== 1) return null;
  const current = selected[0];
  // Only move forward. In particular, never return from Application to Overview.
  if (tabs.indexOf(tab) <= tabs.indexOf(current)) return null;
  const panel = control => {
    const ids = (control.getAttribute('aria-controls') || '').split(/\s+/).filter(Boolean);
    if (ids.length !== 1) return null;
    const nodes = control.getRootNode().querySelectorAll('#' + CSS.escape(ids[0]));
    return nodes.length === 1 && nodes[0].getAttribute('role') === 'tabpanel' ? nodes[0] : null;
  };
  const currentPanel = panel(current), target = panel(tab);
  const owner = el => el?.closest('form,[role="form"],[data-application-form],.ashby-application-form-container');
  if (!currentPanel || !target || !owner(currentPanel) || owner(currentPanel) !== owner(target) ||
      !target.querySelector('input:not([type="hidden"]):not([type="submit"]):not([type="button"]),textarea,select,[role="combobox"]')) return null;
  const key = tab.getAttribute('aria-controls');
  return visited.includes(key) ? null : key;
}"""


def greenhouse_wrapper_posting(url: str) -> str | None:
    """Read the declared Greenhouse requisition from an employer wrapper URL."""
    if not https_origin(url) or resolve_platform(url) is not None:
        return None
    ids = parse_qs(urlsplit(url).query, keep_blank_values=True).get("gh_jid", [])
    return ids[0] if len(ids) == 1 and re.fullmatch(r"[0-9]+", ids[0]) else None


class ApplicationNavigation:
    """Keep native writes and bounded Next actions inside one application.

    This object constrains navigation; it does not establish employer trust or
    grant account/submission authority. Unknown URLs remain pinned exactly
    unless the caller supplies a reviewed platform/source binding.
    """

    def __init__(self, page: Any, job_url: str, source_binding: Any = None) -> None:
        self.page = page
        self.job_url = urldefrag(job_url)[0]
        self.source_binding = source_binding
        self.match = resolve_platform(job_url, source_binding=source_binding)
        self.greenhouse_posting = greenhouse_wrapper_posting(job_url) if source_binding is None else None
        self._binding_rejected = source_binding is not None and self.match is None
        self._job_invalid = urlsplit(job_url).scheme == "https" and not https_origin(job_url)
        self.initial_url = urldefrag(str(page.url))[0]
        self._steps: set[str] = set()
        self._advanced = False
        self._frame_urls: dict[int, str] = {}
        self._embedded_identity: tuple[str, ...] | None = None
        self._entry_pages: set[str] = set()

    def open_entry(self, engine: Any) -> tuple[bool, str | None]:
        """Enter a known provider application from its exact posting page."""
        if not self.match or engine.settings.dry_run:
            return False, None
        platform = self.match.platform_id
        if platform not in {'ashby', 'lever', 'workday'} or self.check():
            return False, None
        current = self.page.url
        if current in self._entry_pages or len(self._entry_pages) >= 2:
            return False, None
        base = urlsplit(self.match.canonical_job_url).path.rstrip('/')
        path = urlsplit(current).path.rstrip('/')
        if path == base:
            suffix = '/application' if platform == 'ashby' else '/apply'
            names = re.compile(r'^(?:apply|apply now|apply for this job|application)$', re.I)
        elif platform == 'workday' and path == base + '/apply':
            suffix, names = '/apply/applyManually', re.compile(r'^apply manually$', re.I)
        else:
            return False, None
        expected = base + suffix
        links = []
        for link in self.page.get_by_role('link', name=names).all():
            href = link.get_attribute('href') if link.is_visible() else None
            if href:
                destination = urljoin(current, href)
                if urlsplit(destination).path.rstrip('/') == expected and self.match.same_application(destination):
                    links.append(destination)
        unique = set(links)
        if len(unique) == 1:
            self._entry_pages.add(current)
            self.page.goto(unique.pop(), wait_until='domcontentloaded', timeout=engine.settings.page_change_timeout_ms)
        elif not unique and platform in {'ashby', 'workday'}:
            # Workday's published entry buttons and Ashby's application tab
            # can use same-document navigation instead of an href.
            role = 'tab' if platform == 'ashby' else 'button'
            selector = ('[role="tab"]' if platform == 'ashby' else
                        ('[data-automation-id="applyManually"]' if path.endswith('/apply') else
                         '[data-automation-id="applyButton"]'))
            controls = [control for control in self.page.get_by_role(role, name=names).all()
                        if control.is_visible() and control.evaluate("""(el, selector) =>
                          el.matches(selector) && !el.closest('a[href]') && !el.form &&
                          el.getAttribute('aria-selected') !== 'true'""", selector)]
            if len(controls) != 1:
                return False, None
            before = engine._observed_page()
            self._entry_pages.add(current)
            controls[0].click(timeout=engine.settings.page_change_timeout_ms)
            if not engine._await_page_change(before, engine.settings.page_change_timeout_ms):
                return False, 'application_entry_did_not_change'
        else:
            return False, 'application_entry_ambiguous'
        return True, self.check(allow_auth=True)

    def surface(self, fields: Iterable[Any] = (), *, account_gate: Any = None,
                allow_submit_only: bool = False) -> str:
        """Describe observed workflow state without granting submission authority."""
        if account_gate is not None:
            return "account"
        observed = tuple(fields)
        snapshots = []
        frames = getattr(self.page, "frames", (self.page,))
        for frame in frames:
            url = str(getattr(frame, "url", self.page.url))
            if self.match is not None and not self.match.permits(url, phase="auth"):
                continue
            try:
                snapshot = frame.evaluate(_SURFACE)
                if isinstance(snapshot, dict):
                    snapshots.append(snapshot)
            except (AttributeError, TypeError):  # lightweight offline engine doubles
                continue
            except Exception:
                continue
        if not observed and any(snapshot.get("confirmation") for snapshot in snapshots):
            return "confirmation"
        if any(snapshot.get("review") and snapshot.get("submit") for snapshot in snapshots):
            return "review"
        if (not observed and allow_submit_only and self._advanced and self.match is not None
                and sum(bool(snapshot.get("submit")) for snapshot in snapshots) == 1
                and any(snapshot.get("terminal_submit") for snapshot in snapshots)):
            return "review"
        if observed:
            return "application"
        if any(snapshot.get("account_home") for snapshot in snapshots):
            return "account_home"
        if any(snapshot.get("overview") for snapshot in snapshots):
            return "overview"
        return "unknown"

    def resume_after_auth(self, *, timeout_ms: int) -> str | None:
        """Return from a bound account destination to this exact selected job."""
        problem = self.check(allow_auth=True)
        if problem:
            return problem
        current = str(self.page.url)
        if self.match is None or self.match.same_application(current):
            return None
        if not self.match.permits(current, phase="auth") or not self.match.same_application(self.job_url):
            return "account_resume_application_scope_requires_review"
        try:
            self.page.goto(self.job_url, wait_until="domcontentloaded", timeout=max(1, timeout_ms))
        except Exception:
            return "account_resume_navigation_failed"
        problem = self.check()
        if problem:
            return problem
        # Authentication documents do not own application-frame observations.
        self._frame_urls.clear()
        self._entry_pages.clear()
        return None

    def check(self, fields: Iterable[Any] = (), *, allow_auth: bool = False) -> str | None:
        current_raw = str(self.page.url)
        current = urldefrag(current_raw)[0]
        if self._job_invalid or (urlsplit(current_raw).scheme == "https" and not https_origin(current_raw)):
            return "invalid_application_url_requires_review"
        if self._binding_rejected:
            return "invalid_application_source_binding"
        if is_excluded_application(self.job_url) or is_excluded_application(current):
            return "job_board_native_application_excluded"
        # In-memory HTML documents are useful for offline native fixtures; they
        # may not navigate elsewhere or establish a new trusted application.
        in_memory = self.initial_url == current and current in {"about:blank", ""}
        if not in_memory:
            if self.match is not None:
                if not (self.match.same_application(current_raw)
                        or (allow_auth and self.match.permits(current_raw, phase="auth"))):
                    return "application_scope_changed_requires_review"
            elif current != self.job_url:
                return "application_scope_changed_requires_review"
        current_origin = self._origin(current)
        for field in fields:
            raw_url = str(field.frame_url)
            url = urldefrag(raw_url)[0]
            if urlsplit(raw_url).scheme == "https" and not https_origin(raw_url):
                return "invalid_application_frame_requires_review"
            if url in {current, "about:blank", ""}:
                continue
            observed = resolve_platform(raw_url)
            if self.match is not None:
                if not (self.match.same_application(raw_url)
                        or (allow_auth and self.match.permits(raw_url, phase="auth"))):
                    return "application_frame_scope_changed_requires_review"
            elif observed is not None:
                if self.greenhouse_posting and (
                    observed.platform_id != "greenhouse" or observed.posting_id != self.greenhouse_posting
                    or not observed.same_application(raw_url)
                ):
                    return "application_frame_scope_changed_requires_review"
                identity = tuple(observed.identity)
                if self._embedded_identity is None:
                    self._embedded_identity = identity
                elif self._embedded_identity != identity:
                    return "application_frame_scope_changed_requires_review"
            elif self._origin(url) != current_origin:
                return "unbound_application_frame_requires_review"
            key = int(field.frame_index)
            previous = self._frame_urls.get(key)
            if previous is not None and previous != url:
                old = resolve_platform(previous)
                if old is None or not old.same_application(url):
                    return "application_frame_scope_changed_requires_review"
            self._frame_urls[key] = url
        return None

    def enter_step(self, fields: Iterable[Any]) -> str | None:
        observed = tuple(fields)
        problem = self.check(observed)
        if problem:
            return problem
        if not observed:
            return "no_application_fields_observed"
        payload = [str(self.page.url), sorted((
            field.frame_index, field.frame_url, field.stable_key or field.field_id,
            field.label, field.control_type, field.section_heading, field.required,
        ) for field in observed)]
        signature = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
        if signature in self._steps:
            return "repeated_page_requires_review"
        self._steps.add(signature)
        return None

    def advance(self, engine: Any) -> tuple[bool, str | None]:
        """Click an unambiguous non-submit Next, await change, then rebind."""
        from applypilot.autofill.adapters import adapter_for_url
        from applypilot.autofill.engine import NAVIGATION_BUTTONS

        problem = self.check()
        if problem:
            return False, problem
        surface = self.surface()
        if surface == "review":
            return False, None
        if surface in {"account", "account_home", "confirmation", "overview"}:
            return False, f"application_{surface}_requires_review"
        before = engine._observed_page()
        adapter = adapter_for_url(str(self.page.url), source_binding=self.match or self.source_binding)
        clicked = adapter.advance(engine) if adapter is not None else engine._click_named_button(NAVIGATION_BUTTONS)
        if not clicked:
            try:
                candidates = self.page.get_by_role("button", name=re.compile(r"^(?:next|continue|save and continue)$", re.IGNORECASE))
                if any(control.is_visible() for control in candidates.all()):
                    return False, "navigation_control_requires_review"
            except AttributeError:  # lightweight offline engine doubles
                pass
            return False, None
        if not engine._await_page_change(before, engine.settings.page_change_timeout_ms):
            return False, "navigation_did_not_change_the_observed_page"
        problem = self.check()
        self._advanced = problem is None
        return True, problem

    @staticmethod
    def _origin(url: str) -> tuple[str, str]:
        parsed = urlsplit(url)
        return parsed.scheme, parsed.netloc.lower()
