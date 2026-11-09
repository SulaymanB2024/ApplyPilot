# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Bound employer DOM adapters. No network or submission actions.

Public captures qualify SmartRecruiters' first page and Workday's account gate.
Later-page support is qualified separately by synthetic offline flow fixtures.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from typing import Any, Mapping
from urllib.parse import urlsplit

from applypilot.platforms import PlatformMatch, ReviewedSourceBinding, resolve_platform

from .challenge import CHALLENGE_SELECTOR, SHOWN_JS
from .models import FieldAction, FieldState, FieldStatus


_DISCOVER = r"""
({ats, fields}) => {
  const text = el => (el?.innerText || el?.textContent || '').trim();
  const visible = el => el && el.getClientRects().length && getComputedStyle(el).visibility !== 'hidden';
  const deep = (selector) => {
    let root = document, el;
    for (const part of selector.split(/\s*>>>\s*/)) {
      el = root.querySelector(part); if (!el) return null; root = el.shadowRoot || el;
    }
    return el;
  };
  const roots = [document], all = [];
  for (let i = 0; i < roots.length; i++) {
    for (const el of roots[i].querySelectorAll('*')) {
      all.push(el); if (el.shadowRoot) roots.push(el.shadowRoot);
    }
  }
  const selector = el => {
    const path = [];
    let node = el;
    while (node?.nodeType === 1) {
      const root = node.getRootNode();
      let part;
      if (node.id && root.querySelectorAll('#' + CSS.escape(node.id)).length === 1) part = '#' + CSS.escape(node.id);
      else {
        const pieces = [];
        for (let n = node; n?.nodeType === 1; n = n.parentElement) {
          pieces.unshift(n.tagName.toLowerCase() + (n.parentElement ? ':nth-child(' + (Array.from(n.parentElement.children).indexOf(n)+1) + ')' : ''));
        }
        part = pieces.join(' > ');
      }
      path.unshift(part);
      node = root.host;
    }
    return path.join(' >>> ');
  };
  const found = new Set(fields.map(f => deep(f.selector)));
  // Workday's buttons do not consistently expose role=combobox. The existing
  // engine already discovers native controls and open SmartRecruiters shadows.
  for (const el of all) {
    if (found.has(el) || !visible(el) || el.disabled || el.getAttribute('aria-disabled') === 'true') continue;
    if (ats === 'workday' && el.matches('button[aria-haspopup="listbox"], button[data-automation-id="selectWidget"], [role="checkbox"], [role="radio"]')) {
      const kind = el.getAttribute('role');
      const css = selector(el);
      fields.push({selector: css, field_id: [location.href, css].join('|'),
        tag: el.tagName.toLowerCase(), control_type: ['checkbox','radio'].includes(kind) ? 'ats-' + kind : 'ats-dropdown',
        label: '', control_id: el.id || '', name: el.getAttribute('name') || '', required: false, options: []});
      found.add(el);
    }
  }
  return fields.map(f => {
    const el = deep(f.selector);
    if (!el) return f;
    const parents = [];
    for (let n = el; n; n = n.parentElement || n.getRootNode()?.host) parents.push(n);
    const owner = parents.find(n => n.matches?.('spl-form-field, [data-automation-id^="formField-"]'));
    const root = el.getRootNode();
    const labelled = (el.getAttribute('aria-labelledby') || '').split(/\s+/).map(id => text(root.getElementById?.(id) || document.getElementById(id))).filter(Boolean).join(' ');
    const nativeLabel = Array.from(el.labels || []).map(label => { const copy=label.cloneNode(true); copy.querySelectorAll('input,textarea,select,button').forEach(node=>node.remove()); return text(copy); }).filter(Boolean).join(' ');
    const label = labelled || el.getAttribute('aria-label') || nativeLabel || text(owner?.querySelector('label, [slot="label"], spl-text')) || f.label;
    const group = parents.find(n => n.matches?.('fieldset, [role="group"], [data-automation-id="workExperienceSection"], [data-automation-id="educationSection"]'));
    const groupLabel = text(group?.querySelector('legend, h2, h3, [data-automation-id="sectionTitle"]'));
    const ids = (el.getAttribute('aria-controls') || el.getAttribute('aria-owns') || '').split(/\s+/).filter(Boolean);
    const lists = ids.map(id => root.getElementById?.(id) || document.getElementById(id)).filter(Boolean);
    const options = lists.flatMap(list => Array.from(list.querySelectorAll('[role="option"]')).filter(o => o.getAttribute('aria-disabled') !== 'true').map(text));
    const button = el.tagName === 'BUTTON';
    const kind = f.control_type === 'custom-dropdown' || f.control_type === 'ats-dropdown';
    const autocomplete = kind && el.tagName === 'INPUT' && (el.getAttribute('aria-autocomplete') === 'list' || /city|location/i.test(label));
    return {...f, label, section_heading: f.section_heading || groupLabel,
      required: f.required || el.getAttribute('aria-required') === 'true' || owner?.hasAttribute('required') || /[*✱]\s*$/.test(label),
      control_type: kind ? (autocomplete ? 'ats-autocomplete' : 'ats-dropdown') : f.control_type,
      options: kind ? options : f.options,
      stable_key: selector(el),
      nearby_text: f.nearby_text || '',
      // A button's placeholder text is not an answer.
      placeholder: f.placeholder || (button ? '' : el.getAttribute('placeholder') || '')};
  });
}
"""

_GATE = r"""
() => {
  const visible = el => el.getClientRects().length && getComputedStyle(el).visibility !== 'hidden';
  // A challenge the applicant would have to solve, shown on the page: not a
  // passive or invisible widget (applypilot.autofill.challenge, shared with Submit).
  const CHALLENGE = __CHALLENGE_SELECTOR__;
  const shown = __SHOWN__;
  const roots=[document], frame_urls=[];
  let account_required=false, visible_challenge=false, application_controls=0, custom_elements=0;
  for (let i=0;i<roots.length;i++) {
    for(const el of roots[i].querySelectorAll('*')) {
      if(el.shadowRoot) roots.push(el.shadowRoot);
      if(/^(spl|oc)-/.test(el.localName)) custom_elements++;
      if(el.matches('iframe[src]')) frame_urls.push(el.src);
      if(el.matches('input:not([type=password]):not([type=hidden]):not([type=submit]):not([type=button]),textarea,select,[role=combobox]') && (el.type==='file'||visible(el))) application_controls++;
    }
    account_required ||= Array.from(roots[i].querySelectorAll('input[type="password"], [data-automation-id="signInPage"], [data-automation-id="createAccountPage"]')).some(visible);
    account_required ||= Array.from(roots[i].querySelectorAll('h1,h2,h3,[role="heading"]')).some(el => visible(el) && /^(sign in|create (an? )?account)$/i.test(el.textContent.trim()));
    visible_challenge ||= Array.from(roots[i].querySelectorAll(CHALLENGE)).some(shown);
  }
  return {account_required, visible_challenge, application_controls, frame_urls, custom_elements, open_shadow_roots:roots.length-1};
}
""".replace("__CHALLENGE_SELECTOR__", json.dumps(CHALLENGE_SELECTOR)).replace("__SHOWN__", SHOWN_JS)

_WIDGET_READ = r"""
el => ({value: el.matches('[role="checkbox"], [role="radio"]') ? el.getAttribute('aria-checked') === 'true' :
  el.tagName === 'INPUT' ? el.value : el.textContent.trim(),
  token: el.getAttribute('data-value') || el.getAttribute('data-selected-id') || '',
  invalid: el.getAttribute('aria-invalid') === 'true'})
"""


@dataclass(frozen=True)
class PlanGate:
    code: str
    tenant: str
    url: str
    message: str


class AtsAdapter:
    """Adapter for one trusted application origin, with bounded page traversal."""

    def __init__(self, name: str, match: PlatformMatch | None = None) -> None:
        self.name = name
        self.match = match

    def discover(self, frame: Any, fields: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if self.gate(frame) or (self.match is not None and not self.match.same_application(frame.url)):
            return []
        return frame.evaluate(_DISCOVER, {"ats": self.name, "fields": fields})

    def gate(self, frame: Any) -> str | None:
        result = self.plan_gate(frame)
        return result.code if result else None

    def plan_gate(self, frame: Any) -> PlanGate | None:
        if self.match is not None and not self.match.permits(frame.url, phase="auth"):
            return self.describe_gate(frame.url, "application_scope_changed_requires_review")
        return self.classify_surface(frame.url, frame.evaluate(_GATE))

    def describe_gate(self, url: str, code: str) -> PlanGate:
        host = urlsplit(url).hostname or "unknown tenant"
        tenant = host.split(".")[0] if self.name == "workday" else host
        if code == "application_scope_changed_requires_review":
            message = "application_scope_changed_requires_review"
        else:
            message = (
                f"account required at {tenant}"
                if code == "account_required"
                else f"challenge requires user action at {tenant}"
            )
        return PlanGate(code, tenant, url, message)

    def classify_surface(self, url: str, snapshot: Mapping[str, Any]) -> PlanGate | None:
        """Classify observations without equating a provider challenge to a blank form.

        The hosted receipts retain child-frame origins even when visibility was
        not captured. With zero application controls, the exact provider frame
        is sufficient to hold the plan; no CAPTCHA is inspected or solved.
        """
        if snapshot.get("account_required"):
            return self.describe_gate(url, "account_required")
        provider_challenge = False
        for source in snapshot.get("frame_urls", ()):
            try:
                parsed = urlsplit(source)
            except ValueError:
                continue
            if (
                parsed.scheme == "https"
                and parsed.hostname == "geo.captcha-delivery.com"
                and parsed.path.startswith("/captcha/")
            ):
                provider_challenge = True
        if snapshot.get("visible_challenge") or (
            self.name == "smartrecruiters" and not snapshot.get("application_controls") and provider_challenge
        ):
            return self.describe_gate(url, "challenge_requires_user_action")
        return None

    @staticmethod
    def compatible(control_name: str, field: FieldState) -> bool:
        labels = {
            "first_name": r"(?:legal )?(?:first|given) name",
            "last_name": r"(?:legal )?(?:last|family) name|surname",
            "email": r"(?:email|e-mail)(?: address)?",
            "confirm_email": r"confirm (?:your )?(?:email|e-mail)(?: address)?",
            "phone": r"(?:phone|telephone|mobile)(?: (?:phone|telephone))?(?: number)?",
        }
        pattern = labels.get(control_name)
        return pattern is None or bool(re.fullmatch(pattern, field.label.strip(" *:"), re.I))

    def write(self, engine: Any, field: FieldState, value: Any) -> FieldAction | None:
        if not field.control_type.startswith("ats-") and field.control_type != "select-multiple":
            return None
        try:
            frame = engine._frame(field)
            if self.gate(frame):
                return FieldAction(field, FieldStatus.NEEDS_REVIEW, "account_or_challenge_gate", value)
            control = engine._locator(frame, field.selector)
            engine._scroll_to_field(frame, field.selector)
            if field.control_type == "select-multiple":
                if (
                    not isinstance(value, list)
                    or not all(isinstance(v, str) for v in value)
                    or len(set(value)) != len(value)
                    or any(field.options.count(v) != 1 for v in value)
                ):
                    return FieldAction(
                        field, FieldStatus.NEEDS_REVIEW, "explicit_unique_offered_choices_required", value
                    )
                control.select_option(label=value)
            elif field.control_type in {"ats-checkbox", "ats-radio"}:
                if not isinstance(value, bool):
                    return FieldAction(field, FieldStatus.NEEDS_REVIEW, "explicit_boolean_required", value)
                if control.get_attribute("aria-checked") != str(value).lower():
                    if not self._safe(control):
                        return FieldAction(field, FieldStatus.NEEDS_REVIEW, "choice_could_submit", value)
                    control.click()
            else:
                if not isinstance(value, str) or not value.strip() or not self._safe(control):
                    return FieldAction(
                        field, FieldStatus.NEEDS_REVIEW, "explicit_scalar_and_safe_widget_required", value
                    )
                # Do not type city text and mistake it for a selected location.
                # Only already offered, owner-bound options may be selected.
                if field.control_type == "ats-dropdown":
                    control.click()
                ids = (control.get_attribute("aria-controls") or control.get_attribute("aria-owns") or "").split()
                if len(ids) != 1:
                    return FieldAction(field, FieldStatus.NEEDS_REVIEW, "dropdown_requires_one_owned_listbox", value)
                root = control.evaluate_handle("el => el.getRootNode()")
                # Playwright's locator pierces open shadows. Root identity is
                # checked explicitly so an unrelated duplicate id cannot win.
                choices = frame.get_by_role("option", name=value, exact=True)
                owned = []
                for option in choices.all():
                    if (
                        option.is_visible()
                        and option.evaluate(
                            "(el, args) => { const list=el.closest('[role=listbox]'); return list?.id === args.id && (list.getRootNode() === args.root || list.getRootNode() === document); }",
                            {"id": ids[0], "root": root},
                        )
                        and option.get_attribute("aria-disabled") != "true"
                    ):
                        owned.append(option)
                root.dispose()
                if len(owned) != 1 or not self._safe(owned[0]):
                    return FieldAction(field, FieldStatus.NEEDS_REVIEW, "requires_one_exact_owned_option", value)
                token = owned[0].get_attribute("data-value") or owned[0].get_attribute("data-id") or ""
                previous = control.evaluate(_WIDGET_READ)
                owned[0].click()
                engine._await_native_render(frame)
                read = control.evaluate(_WIDGET_READ)
                bindings = engine.__dict__.setdefault("_ats_selections", {})
                key = (field.frame_url, field.stable_key or field.selector)
                committed = previous["token"] != read["token"] or bindings.get(key) == (value, read["token"])
                if field.control_type == "ats-autocomplete" and (not token or read["token"] != token or not committed):
                    return FieldAction(
                        field, FieldStatus.NEEDS_REVIEW, "location_selection_not_committed", value, read["value"]
                    )
                if read["value"] != value or read["invalid"]:
                    return FieldAction(field, FieldStatus.FAILED, "readback_mismatch", value, read["value"])
                bindings[key] = (value, read["token"])
            return self.verify(engine, field, value)
        except Exception as exc:
            return FieldAction(field, FieldStatus.FAILED, f"browser_error:{type(exc).__name__}", value)

    @staticmethod
    def _safe(control: Any) -> bool:
        return control.evaluate(
            "el => { const button=el.closest('button'); return !el.closest('a[href], [aria-disabled=true]') && !(el.tagName === 'INPUT' && ['submit','image'].includes(el.type)) && !(button?.form && button.getAttribute('type') !== 'button'); }"
        )

    def verify(self, engine: Any, field: FieldState, expected: Any) -> FieldAction:
        try:
            frame = engine._frame(field)
            engine._await_native_render(frame)
            if self.match is not None and not self.match.same_application(frame.url):
                return FieldAction(field, FieldStatus.FAILED, "application_scope_changed_requires_review", expected)
            if self.gate(frame):
                return FieldAction(field, FieldStatus.FAILED, "account_or_challenge_gate", expected)
            control = engine._locator(frame, field.selector)
            if field.control_type == "select-multiple":
                observed = control.evaluate("el => Array.from(el.selectedOptions).map(o => o.textContent.trim())")
                ok = isinstance(expected, list) and sorted(observed) == sorted(expected)
                return FieldAction(
                    field,
                    FieldStatus.FILLED if ok else FieldStatus.FAILED,
                    "verified_current_readback" if ok else "readback_changed_after_other_writes",
                    expected,
                    observed,
                )
            read = control.evaluate(_WIDGET_READ)
            ok = read["value"] == expected and not read["invalid"]
            if field.control_type in {"ats-dropdown", "ats-autocomplete"}:
                binding = engine.__dict__.get("_ats_selections", {}).get(
                    (field.frame_url, field.stable_key or field.selector)
                )
                ok = ok and binding == (expected, read["token"])
            return FieldAction(
                field,
                FieldStatus.FILLED if ok else FieldStatus.FAILED,
                "verified_current_readback" if ok else "readback_changed_after_other_writes",
                expected,
                read["value"],
            )
        except Exception as exc:
            return FieldAction(field, FieldStatus.FAILED, f"browser_error:{type(exc).__name__}", expected)

    def advance(self, engine: Any) -> bool:
        if (engine.settings.dry_run or self.gate(engine.page.main_frame)
                or (self.match is not None and not self.match.same_application(engine.page.url))):
            return False
        names = r"^(?:save and continue|continue|next)$" if self.name == "workday" else r"^(?:continue|next)$"
        controls = engine.page.get_by_role("button", name=re.compile(names, re.I))
        candidates = [control for control in controls.all() if control.is_visible()]
        if (len(candidates) != 1 or candidates[0].get_attribute("type") != "button"
                or not self._safe(candidates[0])):
            return False
        candidates[0].click()
        return True

    def repeated_sections(self, page: Any, group: str) -> Any:
        if self.name == "workday":
            section_id, prefix = (
                ("educationSection", "education-")
                if group == "education"
                else ("workExperienceSection", "workExperience-")
            )
            owner = page.locator(f'[data-automation-id="{section_id}"]')
            if owner.count() == 1:
                return owner.locator(f'[data-automation-id^="{prefix}"]')
        name = (
            r"^(?:education|education history)(?: \d+)?$"
            if group == "education"
            else r"^(?:experience|work experience|employment history)(?: \d+)?$"
        )
        return page.get_by_role("group", name=re.compile(name, re.I))

    def add_section(self, page: Any, group: str) -> Any:
        if self.name == "workday":
            section_id = "educationSection" if group == "education" else "workExperienceSection"
            owner = page.locator(f'[data-automation-id="{section_id}"]')
            if owner.count() == 1:
                return owner.get_by_role(
                    "button", name=re.compile(r"^add(?: another)?(?: (?:work )?(?:experience|education))?$", re.I)
                )
        label = "education" if group == "education" else "(?:work )?experience"
        return page.get_by_role("button", name=re.compile(r"^add (?:another )?" + label + "$", re.I))

    @staticmethod
    def audit(engine: Any, actions: list[FieldAction]) -> list[FieldAction]:
        current = {(f.frame_index, f.stable_key or f.field_id): f for f in engine.discover()}

        def semantics(f: FieldState) -> tuple:
            return (
                f.label,
                f.control_type,
                f.required,
                f.group_id,
                f.group_required,
                f.options,
                f.section_heading,
                f.nearby_text,
            )

        results = []
        for action in actions:
            old = action.field
            new = current.get((old.frame_index, old.stable_key or old.field_id))
            if new is not None and not engine.same_context(old, new):
                results.append(
                    FieldAction(
                        old, FieldStatus.FAILED, "control_context_changed_after_other_writes", action.expected
                    )
                )
            elif new is None or semantics(old) != semantics(new):
                results.append(
                    FieldAction(
                        old, FieldStatus.FAILED, "control_semantics_changed_after_other_writes", action.expected
                    )
                )
            else:
                results.append(engine.verify(new, action.expected))
        return results

    @staticmethod
    def signature(engine: Any) -> str:
        fields = engine.discover()
        payload = [(f.frame_url, f.stable_key, f.label, f.control_type, f.options, f.required) for f in fields]
        return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()

    @staticmethod
    def scope(url: str) -> tuple[str, str]:
        match = resolve_platform(url)
        if match is not None:
            return f"{match.platform_id}:{match.tenant}", match.posting_id
        parsed = urlsplit(url)
        return parsed.netloc.lower(), parsed.path.split("/apply", 1)[0].rstrip("/")

    def run(self, engine: Any, values: Mapping[str, Any]) -> list[FieldAction]:
        # Imported here because the shared controller selects adapters lazily.
        from .navigation import ApplicationNavigation

        job_url = self.match.canonical_job_url if self.match is not None else engine.page.url
        navigation = ApplicationNavigation(engine.page, job_url, source_binding=self.match)
        for number in range(engine.settings.max_pages):
            reason = navigation.check()
            if reason:
                engine.discovery_errors.append(reason)
                break
            gate = self.gate(engine.page.main_frame)
            if gate:
                engine.discovery_errors.append(self.describe_gate(engine.page.url, gate).message)
                break
            fields = engine.discover()
            if not fields and navigation.surface(allow_submit_only=True) == "review":
                break
            reason = navigation.enter_step(fields)
            if reason:
                engine.discovery_errors.append(reason)
                break
            offset = len(engine.actions)
            engine.fill(values)
            actions = engine.actions[offset:]
            # Audit every claimed value again before discarding a page's DOM.
            audits = self.audit(engine, [a for a in actions if a.status == FieldStatus.FILLED])
            engine.actions.extend(a for a in audits if a.status != FieldStatus.FILLED)
            if not engine.settings.fill_all_pages or not engine.settings.auto_continue or engine.settings.dry_run:
                break
            if any(
                a.status in {FieldStatus.FAILED, FieldStatus.NEEDS_REVIEW}
                or (
                    a.field.required
                    and (
                        a.status != FieldStatus.FILLED
                        or (
                            a.field.control_type in {"checkbox", "radio", "ats-checkbox", "ats-radio"}
                            and a.expected is not True
                        )
                    )
                )
                or (
                    a.field.group_required
                    and not any(
                        other.field.group_id == a.field.group_id
                        and other.status == FieldStatus.FILLED
                        and other.expected is True
                        for other in actions
                    )
                )
                for a in actions + audits
            ):
                engine.discovery_errors.append("required_or_unverified_fields_need_review")
                break
            if number + 1 == engine.settings.max_pages:
                engine.discovery_errors.append("page_limit_requires_review")
                break
            advanced, reason = navigation.advance(engine)
            if reason:
                engine.discovery_errors.append(reason)
                break
            if not advanced:
                break
        return list(engine.actions)

    def wait_for_change(self, engine: Any, before: str, dom_before: str) -> bool:
        try:
            if self.signature(engine) == before:
                engine.page.wait_for_function(
                    r"before => { const roots=[document]; const fields=[]; for(let i=0;i<roots.length;i++) for(const el of roots[i].querySelectorAll('*')) { if(el.shadowRoot) roots.push(el.shadowRoot); if(el.matches('input,textarea,select,[role=combobox],button[aria-haspopup=listbox]') && (el.type==='file'||el.getClientRects().length)) fields.push(el.outerHTML); } return JSON.stringify(fields)!==before; }",
                    arg=dom_before,
                    timeout=engine.settings.page_change_timeout_ms,
                )
            return self.signature(engine) != before
        except Exception:
            return False

    @staticmethod
    def _dom_signature(engine: Any) -> str:
        return engine.page.evaluate(
            r"() => { const roots=[document], fields=[]; for(let i=0;i<roots.length;i++) for(const el of roots[i].querySelectorAll('*')) { if(el.shadowRoot) roots.push(el.shadowRoot); if(el.matches('input,textarea,select,[role=combobox],button[aria-haspopup=listbox]') && (el.type==='file'||el.getClientRects().length)) fields.push(el.outerHTML); } return JSON.stringify(fields); }"
        )


class NativeSemanticAdapter(AtsAdapter):
    """Reuse verified native controls without guessing a vendor's widget API.

    The engine retains its existing labels, option ownership and native write
    verification. Only Workday/SmartRecruiters opt into the specialized widget
    discovery above; other families gain bound traversal and account/challenge
    holds without changing their existing parser output.
    """

    def discover(self, frame: Any, fields: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if self.gate(frame) or (self.match is not None and not self.match.same_application(frame.url)):
            return []
        return fields

    def compatible(self, control_name: str, field: FieldState) -> bool:
        if self.name in {"greenhouse", "lever", "ashby"}:
            return True  # Preserve their existing recipe/parser behavior.
        return super().compatible(control_name, field)


def adapter_for_url(
    url: str, source_binding: PlatformMatch | ReviewedSourceBinding | Mapping[str, object] | None = None,
) -> AtsAdapter | None:
    """Bind a public job or an explicitly reviewed employer application route."""
    match = resolve_platform(url, source_binding=source_binding)
    if match is None:
        return None
    adapter = AtsAdapter if match.platform_id in {"workday", "smartrecruiters"} else NativeSemanticAdapter
    return adapter(match.platform_id, match)
