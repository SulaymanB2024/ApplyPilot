# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Fail-closed final application submission.

This is the only ApplyPilot module that activates a final submit control. It
submits a job only when the applicant's criteria matched it, at most
``daily_submit_cap`` times per local day, never twice, and only when every
required field was filled from verified profile facts, standing answers or
approved templates and read back, only on an ATS whose sealed-set claimed fills
are at least 99% correct, and only when the values the form will actually send
match the plan. Anything else waits in the applicant's queue with its reason.
It never sends an employer message.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Mapping

from applypilot.autofill.challenge import challenge_shown
from applypilot.autopilot import fill_guard, readiness

_CONFIRMATION = re.compile(
    r"(thank you for (?:your )?(?:applying|application|interest)|application (?:has been |was )?(?:submitted|received)|"
    r"we(?: have|'ve) received your application|successfully (?:submitted|applied))", re.I,
)
_CONFIRMATION_URL = re.compile(r"/(?:confirmation|thank[-_]?you|thanks|submitted|success)(?:[/?#]|$)", re.I)
_CONTROLS = "button, input[type=submit]"
_SUBMIT_TEXT = re.compile(r"\b(?:submit|apply|send application)\b", re.I)
# "Apply with LinkedIn" and resume-parse buttons are not the form's own submit.
_THIRD_PARTY = re.compile(r"\b(?:linkedin|indeed|google|glassdoor|github|seek|autofill|parse|upload|import)\b", re.I)
_MESSAGE = re.compile(
    r"\b(?:message (?:the )?(?:recruiter|hiring (?:manager|team))|send (?:us )?(?:a )?message|"
    r"contact (?:the )?(?:recruiter|hiring (?:manager|team)))\b", re.I,
)
_CONDITIONAL = re.compile(r"^\s*if (?:you|yes|no|so|other|applicable)\b|\bif (?:different|so|yes|applicable)\b", re.I)
_APPROVED_TEXT = frozenset({"standing answer template", "exact-context user-approved answer"})
_UTILITY_CONTROLS = frozenset({"search", "hidden", "button", "submit", "reset"})
_FICTIONAL_DOMAINS = ("example.test", "example.com", "example.org", "example.net")
# "possibly_submitted": a submit request was seen while filling; treated as applied.
_ATTEMPTED = frozenset({"submit_attempted", "submitted", "submit_unconfirmed", "possibly_submitted"})
# A job whose fill sent a submit-shaped request nobody has reviewed waits for the applicant.
_HELD = frozenset({"held_for_review"})


@dataclass(frozen=True)
class SubmissionResult:
    status: str
    reason: str
    receipt: Mapping[str, Any] | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class SubmissionTracker:
    """Owner-only, append-only ledger of final-submit attempts.

    A ``submit_attempted`` row is written before the click, so a crash or a
    retry after clicking can never submit the same job again, and every click
    counts toward the daily cap whether or not a confirmation was seen.
    """

    def __init__(self, app_dir: Path) -> None:
        self.path = Path(app_dir) / "submission-ledger.json"
        try:
            self.records: list[dict[str, Any]] = json.loads(self.path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            self.records = []

    def statuses_for(self, job: Any) -> set[str]:
        identity, url = _identity(job), _canonical_url(_value(job, "url", ""))
        return {str(row["status"]) for row in self.records
                if row.get("job_id") == identity or (url and row.get("url") == url)}

    def attempts_on(self, day: str) -> int:
        return sum(row.get("status") == "submit_attempted" and str(row.get("occurred_at", ""))[:10] == day
                   for row in self.records)

    def record(self, job: Any, *, status: str, reason: str, receipt: Mapping[str, Any] | None = None) -> None:
        self.records.append({"job_id": _identity(job), "url": _canonical_url(_value(job, "url", "")),
                             "status": status, "reason": reason,
                             "occurred_at": datetime.now().astimezone().isoformat(), "receipt": receipt})
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(json.dumps(self.records, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        os.chmod(temporary, 0o600)
        os.replace(temporary, self.path)

    def record_status(self, job: Any, status: str, *, reason: str = "", **_values: Any) -> None:
        # Preparation states are logged by the runner; only ``record`` above
        # describes a submit attempt.
        return None


def _value(item: Any, name: str, default: Any = None) -> Any:
    return item.get(name, default) if isinstance(item, Mapping) else getattr(item, name, default)


def _identity(job: Any) -> str:
    return str(_value(job, "job_id") or _value(job, "url") or "")


def _canonical_url(url: Any) -> str:
    return re.sub(r"[?#].*$", "", str(url or "")).rstrip("/").casefold()


def _today() -> str:
    return datetime.now().astimezone().date().isoformat()


def _fictional(profile: Any) -> bool:
    contact = _value(profile, "contact")
    email = str((_value(contact, "email", "") if contact is not None else _value(profile, "email", "")) or "")
    domain = email.strip().casefold().rpartition("@")[2]
    return not domain or domain in _FICTIONAL_DOMAINS or domain.endswith((".test", ".example"))


def _plan_reason(plan: Mapping[str, Any], final_audits: Any) -> str | None:
    """Why this plan cannot be submitted unattended, or None when it can."""
    fields = list(plan.get("fields") or ())
    if not fields:
        return "no_plan"
    if any(int(field.get("tier") or 0) in {2, 3, 4} for field in fields):
        return "assisted_plan_needs_applicant_review"  # derived, drafted or defaulted: he reviews it
    if plan.get("holds") or any(field.get("state") == "held_for_approval" for field in fields):
        return "held_for_approval"
    if plan.get("required_unresolved"):
        return "required_field_unresolved"
    for field in fields:
        state, reason = str(field.get("state", "")), str(field.get("reason", ""))
        if state == "drafted" or isinstance(field.get("suggested_value"), Mapping):
            return "new_essay"
        if "best-effort ai" in reason.casefold():
            return "best_effort_ai_field"
        essay = field.get("control_type") == "textarea" or "narrative" in reason.casefold()
        if essay and state == "ready" and reason not in _APPROVED_TEXT:
            return "new_essay"
        if essay and state == "needs_review" and not _CONDITIONAL.search(str(field.get("label", ""))):
            # An optional essay with no approved template is the applicant's
            # to write; a conditional follow-up ("If yes, explain") stays empty.
            return "unanswered_essay"
    if not any(field.get("state") == "ready" and field.get("control_type") not in _UTILITY_CONTROLS
               and _norm(field.get("label")) not in {"search", "search jobs", "job search"}
               for field in fields):
        return "no_verified_application_fields"
    audited = {str((audit.get("field") or {}).get("field_id", "")): str(audit.get("status", ""))
               for audit in final_audits or () if isinstance(audit, Mapping)}
    for field in fields:
        if field.get("state") == "ready" and audited.get(str(field.get("field_id", ""))) != "filled":
            return "field_not_verified"
    return None


def material_review_reason(app_dir: Any, job: Any, output: Mapping[str, Any], *, require_state: bool = True) -> str | None:
    """Share the canonical material hold with preparation and final-action callers."""
    import sqlite3

    from applypilot.workflow import WorkflowError, WorkflowStore
    from applypilot.workflow_availability import posting_is_unavailable
    try:
        path = Path(app_dir) / "workflow.sqlite3"
        if not path.is_file():
            return "material_review_state_unavailable" if require_state else None
        with WorkflowStore(path, read_only=True) as store:
            store.connection.execute("BEGIN")
            if posting_is_unavailable(store, official_url=str(_value(job, "url", ""))):
                return "posting_closed"
            metadata = _value(job, "metadata", {}) or {}
            if not isinstance(metadata, Mapping):
                return "material_review_state_unavailable"
            holds = store.material_review_holds_for_plan(str(_value(job, "url", "")),
                                                        dict((output.get("plan") or {}).get("documents") or {}),
                                                        posting_identity=str(metadata.get("posting_id") or ""))
        return "material_review_required" if holds else None
    except (OSError, ValueError, TypeError, KeyError, sqlite3.Error, WorkflowError):
        return "material_review_state_unavailable"


def pre_submit_reason(job: Any, output: Mapping[str, Any], settings: Any, tracker: SubmissionTracker | None,
                      profile: Any) -> str | None:
    """Every gate that does not need the page. None means the page may be checked."""
    if not _value(settings, "auto_submit", False) or os.environ.get("APPLYPILOT_NO_SUBMIT") is not None:
        return "auto_submit_disabled"
    if _fictional(profile):
        return "fictional_identity"
    if _value(job, "matched", False) is not True:
        return "criteria_not_matched"
    fields = (output.get("plan") or {}).get("fields") or ()
    ats = readiness.ats_for([*(field.get("frame_url", "") for field in fields), _value(job, "url", "")])
    if not readiness.state(Path(_value(settings, "app_dir")), ats)["enabled"]:
        return f"ats_held:{ats}"
    if output.get("blocked"):
        return str(output["blocked"])
    if tracker is None:
        return "no_submission_ledger"
    if tracker.statuses_for(job) & _ATTEMPTED:
        return "duplicate"
    if tracker.statuses_for(job) & _HELD:
        return "held_for_review"
    if tracker.attempts_on(_today()) >= int(_value(settings, "daily_submit_cap", 0) or 0):
        return "cap_reached"
    plan_reason = _plan_reason(output.get("plan") or {}, output.get("final_audits"))
    return plan_reason or material_review_reason(_value(settings, "app_dir"), job, output)


def _submit_control(page: Any) -> tuple[Any, Any, str] | str:
    """The form's single visible submit control and its frame, or a reason."""
    found = []
    for frame in page.frames:
        controls = frame.locator(_CONTROLS)
        for index in range(controls.count()):
            control = controls.nth(index)
            if not control.is_visible():
                continue
            text = " ".join(filter(None, [control.inner_text(), control.get_attribute("value"),
                                          control.get_attribute("aria-label")])).strip()
            if _MESSAGE.search(text):
                return "messaging_form"
            if _SUBMIT_TEXT.search(text) and not _THIRD_PARTY.search(text):
                found.append((frame, control, text))
    submits = [item for item in found if re.search(r"\bsubmit\b", item[2], re.I)] or found
    if len(submits) != 1:
        return "submit_control_not_unique"
    return submits[0]


_CONTAINS = """(root, selectors) => selectors.every(selector => {
  const el = document.querySelector(selector);
  return el !== null && root.contains(el);
})"""


# What the form will send for each written control: its FormData entries (a
# disabled or unnamed control sends nothing), hidden inputs beside a custom
# dropdown, and the committed display a react-select style control shows.
_PAYLOAD = """(form, fields) => {
  const data = new FormData(form);
  return fields.map(({selector, type}) => {
    const el = document.querySelector(selector);
    if (!el || !form.contains(el)) return {found: false};
    const named = el.name && !el.disabled ? data.getAll(el.name).map(v => typeof v === 'string' ? v : v.name) : null;
    const out = {found: true, disabled: Boolean(el.disabled), name: el.name || '', sent: named};
    if (el.type === 'file') return {...out, files: Array.from(el.files || []).map(f => f.name)};
    if (el.type === 'checkbox' || el.type === 'radio') return {...out, checked: el.checked, own: el.value || 'on'};
    if (el.matches('.ashby-application-form-input-yesno')) {
      const pressed = Array.from(el.querySelectorAll('button[aria-pressed="true"]'));
      return {...out, value: pressed.length === 1 ? pressed[0].textContent.trim() : null};
    }
    if (el.tagName === 'SELECT') {
      return {...out, value: Array.from(el.selectedOptions).map(o => o.text.trim()).join(', '), own: el.value};
    }
    const box = el.closest('[class*="container"], [class*="Container"], [data-combobox]') || el.parentElement;
    const hidden = box ? Array.from(box.querySelectorAll('input[type="hidden"]'))
      .filter(h => h.name).map(h => ({name: h.name, value: h.value, sent: data.getAll(h.name).includes(h.value)})) : [];
    if (type === 'custom-dropdown') {
      const id = el.id && el.id.endsWith('-input') ? el.id.slice(0, -6) + '-single-value' : '';
      const single = (id && document.getElementById(id)) || (box && box.querySelector('[class*="singleValue"], [data-single-value]'));
      const multi = box ? Array.from(box.querySelectorAll('[class*="multiValue"] [class*="label"], [class*="multi-value__label"]'))
        .map(n => (n.innerText || n.textContent || '').trim()) : [];
      return {...out, value: single ? (single.innerText || single.textContent || '').trim() : '', multi, hidden,
              selected: el.dataset.applypilotSelectedLabel || '', committed: el.dataset.applypilotCommittedDisplay || ''};
    }
    return {...out, value: el.value, own: el.value, hidden};
  });
}"""


def _norm(text: Any) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(text or "").casefold()).strip()


def _payload_matches(field: Mapping[str, Any], sent: Mapping[str, Any]) -> bool:
    """True only when the form will send exactly what the plan chose."""
    if not sent.get("found") or sent.get("disabled"):
        return False
    kind, expected = str(field.get("control_type", "")), field.get("value")
    named = sent.get("sent")
    hidden = (sent.get("hidden") or []) if kind in {"custom-dropdown", "location-autocomplete"} else []
    if any(not item.get("value") or not item.get("sent") for item in hidden):
        return False  # a dropdown's or location's submitted companion is empty
    if kind == "file":
        return bool(expected) and sent.get("files") == [Path(str(expected)).name]
    if kind in {"checkbox", "radio"}:
        want = expected is True
        if sent.get("checked") is not want:
            return False
        return named is None or (sent.get("own") in named) is want
    if kind == "custom-dropdown":
        values = expected if isinstance(expected, list) else [expected]
        shown = [sent.get("value") or ""] if not isinstance(expected, list) else sent.get("multi") or []
        selected, committed = sent.get("selected") or "", sent.get("committed") or ""
        def same(want: Any, got: str) -> bool:
            a, b = _norm(want), _norm(got)
            if not a or not b:
                return False
            # A committed display may drop a suffix, or shrink to a flag and
            # calling code ("+1"); that counts only for the exact option clicked,
            # while the display recorded at that click is still shown.
            return a == b or (_norm(selected) == a and (a.startswith(b) or (bool(committed) and got == committed)))
        return len(shown) == len(values) and all(any(same(want, got) for got in shown) for want in values)
    if kind == "select-one":
        return _norm(sent.get("value")) == _norm(expected) and (named is None or sent.get("own") in named)
    if kind == "button-choice":
        return _norm(sent.get("value")) == _norm(expected)
    value = str(sent.get("value") or "")
    if value.strip() != str(expected if expected is not None else "").strip():
        return False
    return named is None or value in named


def _confirmation(page: Any, before_url: str, before_text: str) -> tuple[Any, Any]:
    """A confirmation phrase new since the click, or a confirmation URL; (None, None) while navigating."""
    try:
        text, url = page.locator("body").inner_text(), page.url
    except Exception:
        return None, None
    match = _CONFIRMATION.search(text)
    if match and _CONFIRMATION.search(before_text):
        match = None  # the phrase was already on the form, so it confirms nothing
    return match, (url != before_url and _CONFIRMATION_URL.search(url)) or None


def submit_application(page: Any, job: Any, output: Mapping[str, Any], settings: Any,
                       tracker: SubmissionTracker | None, profile: Any) -> SubmissionResult:
    """Run every safety gate, click once, and durably describe the outcome."""
    reason = pre_submit_reason(job, output, settings, tracker, profile)
    if reason:
        return SubmissionResult("waiting", reason)
    stopped = fill_guard.blocked_attempts(page)
    if stopped is None:
        return SubmissionResult("waiting", "fill_guard_unverified")
    if stopped:
        return SubmissionResult("waiting", "premature_submit_blocked")
    # The fill-phase rule: a challenge shown to the applicant blocks; a passive
    # or invisible badge or widget does not, and is never touched.
    if challenge_shown(page):
        return SubmissionResult("waiting", "captcha_skipped")
    found = _submit_control(page)
    if isinstance(found, str):
        return SubmissionResult("waiting", found)
    frame, control, _text = found
    form = control.locator("xpath=ancestor::form[1]")
    if not form.count():
        return SubmissionResult("waiting", "submit_control_outside_application")
    if _MESSAGE.search(form.first.inner_text()):
        return SubmissionResult("waiting", "messaging_form")
    # Every written control must sit in this same form, in this same frame.
    ready = [field for field in (output.get("plan") or {}).get("fields", ()) if field.get("state") == "ready"]
    selectors = [str(field.get("selector", "")) for field in ready]
    frame_url = _canonical_url(getattr(frame, "url", ""))
    if (any(_canonical_url(field.get("frame_url", "")) != frame_url for field in ready)
            or any(not selector or ">>>" in selector for selector in selectors)):
        return SubmissionResult("waiting", "submit_control_outside_application")
    try:
        if not form.first.evaluate(_CONTAINS, selectors):
            return SubmissionResult("waiting", "submit_control_outside_application")
    except Exception:
        return SubmissionResult("waiting", "submit_control_outside_application")

    try:
        observed = form.first.evaluate(_PAYLOAD, [{"selector": str(field.get("selector", "")),
                                                   "type": str(field.get("control_type", ""))} for field in ready])
    except Exception:
        return SubmissionResult("waiting", "payload_unreadable")
    for field, sent in zip(ready, observed):
        if not _payload_matches(field, sent):
            return SubmissionResult("waiting", "payload_mismatch")

    assert tracker is not None  # pre_submit_reason refuses a missing ledger
    tracker.record(job, status="submit_attempted", reason="clicking_final_submit")
    before_url, before_text = page.url, page.locator("body").inner_text()
    fill_guard.allow(frame)
    control.click()
    # From here ApplyPilot only looks. A challenge shown after the click is
    # never touched and the click is never repeated; a confirmation that
    # still appears within the wait is the receipt.
    challenge, match, confirmed_url = False, None, None
    deadline = time.monotonic() + 15
    while True:
        challenge = challenge or challenge_shown(page, fail_closed=False)
        match, confirmed_url = _confirmation(page, before_url, before_text)
        if match or confirmed_url or time.monotonic() >= deadline:
            break
        page.wait_for_timeout(250)
    application_id = re.sub(r"[^A-Za-z0-9._-]", "_", _identity(job))[:100] or \
        hashlib.sha256(str(_value(job, "url", page.url)).encode()).hexdigest()[:24]
    receipt_dir = Path(_value(settings, "app_dir")) / "receipts"
    receipt_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    screenshot = receipt_dir / f"{application_id}.png"
    page.screenshot(path=str(screenshot), full_page=True)
    os.chmod(screenshot, 0o600)
    receipt = {"final_url": page.url, "page_title": page.title(),
               "confirmation_phrase": match.group(0) if match else "",
               "challenge_at_submit": challenge,
               "screenshot_path": str(screenshot),
               "screenshot_sha256": hashlib.sha256(screenshot.read_bytes()).hexdigest()}
    # Not submitted unless a confirmation appeared; either way the ledger
    # already holds submit_attempted, so the job is never retried.
    status = "submitted" if match or confirmed_url else "submit_unconfirmed"
    reason = ("confirmation_detected" if status == "submitted" else
              "challenge_at_submit_not_confirmed" if challenge else "confirmation_not_detected")
    tracker.record(job, status=status, reason=reason, receipt=receipt)
    return SubmissionResult(status, reason, receipt)
