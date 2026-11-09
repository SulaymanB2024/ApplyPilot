# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Fail-closed final application submission.

This is the only ApplyPilot module that activates a final submit control. It
submits a job only when the applicant's criteria matched it, at most
``daily_submit_cap`` times per local day unless set to unlimited, never twice,
and only when every
required field was filled from verified profile facts, standing answers,
approved templates or the current applicant response policy and read back,
only on an ATS permitted by the current readiness policy, and only when the
values the form will actually send match the plan. Anything else waits in the
applicant's queue with its reason.
It never sends an employer message.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
import time
import uuid
from dataclasses import asdict, dataclass, replace
from contextlib import nullcontext
from datetime import datetime
from pathlib import Path
from typing import Any, Mapping

from applypilot.answers.narrative_controls import is_structured_choice_control
from applypilot.answers.response_policy import load_response_policy
from applypilot.autofill.challenge import challenge_shown
from applypilot.autofill.native_dates import PAYLOAD_DATE_GUARD, prepare_payload_date
from applypilot.autopilot import fill_guard, readiness
from applypilot.autopilot.eligibility import confirmed_availability_reason, internship_window_applies
from applypilot.autopilot.submission_state import daily_cap_reached
from applypilot.autopilot.submit_window import finite_submit_hold
from applypilot.autopilot.submission_context import (
    DEEP_QUERY, SubmissionRequestGuard, application_binding, bind_context, native_payload, oneclick_prior_fields,
    staged_evidence,
)
from applypilot.identity import canonical_posting_url
from applypilot.platforms import resolve_platform

_CONFIRMATION = re.compile(
    r"(thank you for (?:your )?(?:applying|application|interest)|application (?:has been |was )?(?:submitted|received)|"
    r"we(?: have|'ve) received your application|successfully (?:submitted|applied))", re.I,
)
_CONFIRMATION_URL = re.compile(r"/(?:confirmation|thank[-_]?you|thanks|submitted|success)(?:[/?#]|$)", re.I)
_CONTROLS = "button, input[type=submit], [role=button]"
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
        self.refresh()

    def refresh(self) -> None:
        """Reload after acquiring the cycle lease, before any append."""
        try:
            self.records: list[dict[str, Any]] = json.loads(self.path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            self.records = []

    def statuses_for(self, job: Any, *, binding=None) -> set[str]:
        identity, raw_url = _identity(job), _value(job, "url", "")
        url = _canonical_url(raw_url)
        bound = binding or resolve_platform(raw_url)
        return {str(row["status"]) for row in self.records
                if row.get("job_id") == identity or (url and _canonical_url(row.get("url")) == url)
                or (bound and bound.platform_id in readiness.KNOWN_ATS
                    and any(bound.same_application(str(row.get(key) or ""))
                            for key in ('url', 'provider_application_url')))}

    def attempts_on(self, day: str) -> int:
        return sum(row.get("status") == "submit_attempted" and str(row.get("occurred_at", ""))[:10] == day
                   for row in self.records)

    def record(self, job: Any, *, status: str, reason: str, receipt: Mapping[str, Any] | None = None,
               attempt_id: str | None = None, unconfirmed_submission_policy: str | None = None,
               provider_application_url: str | None = None) -> None:
        row = {"job_id": _identity(job), "url": canonical_posting_url(_value(job, "url", "")),
               "status": status, "reason": reason,
               "occurred_at": datetime.now().astimezone().isoformat(), "receipt": receipt}
        if attempt_id is not None:
            if not re.fullmatch(r"[0-9a-f]{32}", attempt_id):
                raise ValueError("invalid submission attempt identity")
            row["attempt_id"] = attempt_id
        if unconfirmed_submission_policy is not None:
            if status != "submit_attempted" or unconfirmed_submission_policy not in {"stop", "quarantine_and_continue"}:
                raise ValueError("invalid submission uncertainty policy")
            row["unconfirmed_submission_policy"] = unconfirmed_submission_policy
        if provider_application_url:
            row['provider_application_url'] = canonical_posting_url(provider_application_url)
        self._append(row)

    def _append(self, row: Mapping[str, Any]) -> None:
        records = [*self.records, dict(row)]
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        descriptor, temporary = tempfile.mkstemp(dir=self.path.parent, prefix=".submission-ledger-")
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
                json.dump(records, stream, indent=2, sort_keys=True)
                stream.write("\n")
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, self.path)
            self.records = records
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)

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


def _grounded_job_matches(plan_job: Any, job: Any) -> bool:
    """The saved context must match the independently supplied current job."""
    from applypilot.copilot.service import JobContext

    if not isinstance(plan_job, Mapping) or job is None:
        return False
    try:
        context = JobContext(**{name: _value(job, name, item.default)
                               for name, item in JobContext.__dataclass_fields__.items()})
        saved = dict(plan_job)
        if context.location is None or (isinstance(context.location, str) and not context.location.strip()):
            # Filling may observe native location text absent from the current
            # posting. Grounded prose is still rederived from current context;
            # the saved location never supplies applicant or narrative facts.
            if "location" not in saved or (saved["location"] is not None and not isinstance(saved["location"], str)):
                return False
            saved["location"] = context.location
        return (json.dumps(saved, sort_keys=True, separators=(",", ":"))
                == json.dumps(asdict(context), sort_keys=True, separators=(",", ":")))
    except (AttributeError, TypeError, ValueError):
        return False


def _grounded_audit_matches(field: Mapping[str, Any], audit: Mapping[str, Any]) -> bool:
    """Require the complete native descriptor and its actual text read-back."""
    from applypilot.autofill import FieldAction, FieldState

    raw = audit.get("field")
    sources = field.get("source_fact_ids")
    if (not isinstance(raw, dict) or FieldState.__dataclass_fields__.keys() != raw.keys()
            or FieldAction.__dataclass_fields__.keys() != audit.keys()
            or not isinstance(sources, (list, tuple)) or not sources
            or any(not isinstance(source, str) or not source for source in sources)
            or audit.get("dry_run") is not False or audit.get("observed") != field.get("value")):
        return False
    text_keys = ("field_id", "frame_url", "selector", "tag", "control_type", "label", "name", "control_id",
                 "placeholder", "section_heading", "option_value", "group_id", "nearby_text", "stable_key",
                 "field_role", "history_group", "date_format")
    if (any(not isinstance(raw[key], str) for key in text_keys)
            or any(type(raw[key]) is not bool for key in ("required", "group_required"))
            or type(raw["frame_index"]) is not int or raw["frame_index"] < 0
            or any(raw[key] is not None and (type(raw[key]) is not int or raw[key] < minimum)
                   for key, minimum in (("history_index", 0), ("maxlength", 1)))
            or not isinstance(raw["options"], (list, tuple))
            or any(not isinstance(option, str) for option in raw["options"])):
        return False
    keys = ("field_id", "frame_url", "selector", "control_type", "required", "group_id", "group_required", "option_value")
    if any(raw.get(key) != field.get(key) for key in keys):
        return False
    label, section = raw.get("label"), raw.get("section_heading")
    if not isinstance(label, str) or not isinstance(section, str):
        return False
    if section and section.casefold() not in label.casefold():
        label = section + ": " + label
    return (field.get("label") == label and field.get("option_label") == raw["label"]
            and field.get("context_text") == raw["nearby_text"]
            and isinstance(field.get("options"), (list, tuple)) and tuple(field["options"]) == tuple(raw["options"]))


def _plan_reason(
    plan: Mapping[str, Any], final_audits: Any, *, profile: Any = None, job: Any = None,
    allow_grounded_narratives: bool = False, response_policy: Any = None,
) -> str | None:
    """Why this plan cannot be submitted unattended, or None when it can."""
    fields = list(plan.get("fields") or ())
    if not fields:
        return "no_plan"
    authorized: set[int] = set()
    if response_policy is not None:
        from applypilot.answers.response_policy import is_authorized_response

        authorized = {id(field) for field in fields
                      if field.get("state") == "ready" and field.get("autonomous_response") is not None
                      and is_authorized_response(field, policy=response_policy, profile=profile, job=job) is True}
    if (any(field.get("autonomous_response") is not None and id(field) not in authorized for field in fields)
            or any(int(field.get("tier") or 0) in {2, 3, 4} and id(field) not in authorized for field in fields)):
        return "assisted_plan_needs_applicant_review"
    if plan.get("holds") or any(field.get("state") == "held_for_approval" for field in fields):
        return "held_for_approval"
    if plan.get("required_unresolved"):
        return "required_field_unresolved"
    audited: dict[str, list[Mapping[str, Any]]] = {}
    if final_audits is not None and not isinstance(final_audits, (list, tuple)):
        return "field_not_verified"
    for audit in final_audits or ():
        if not isinstance(audit, Mapping) or not isinstance(audit.get("field"), Mapping):
            return "field_not_verified"
        field_id = audit["field"].get("field_id")
        if not isinstance(field_id, str) or not field_id:
            return "field_not_verified"
        audited.setdefault(field_id, []).append(audit)
    field_ids = [field.get("field_id") for field in fields]
    if any(not isinstance(field_id, str) or not field_id for field_id in field_ids) or len(set(field_ids)) != len(field_ids):
        return "field_not_verified"
    for field in fields:
        state, reason = str(field.get("state", "")), str(field.get("reason", ""))
        permitted_response = id(field) in authorized
        if (state == "drafted" or isinstance(field.get("suggested_value"), Mapping)) and not permitted_response:
            return "new_essay"
        if "best-effort ai" in reason.casefold() and not permitted_response:
            return "best_effort_ai_field"
        control_type = field.get("control_type", "")
        narrative = control_type == "textarea" or "narrative" in reason.casefold()
        if narrative and state == "ready" and reason not in _APPROVED_TEXT and not permitted_response:
            from applypilot.answers.grounded import validate_grounded_narrative

            matches = audited.get(field["field_id"], ())
            if not (len(matches) == 1 and _grounded_job_matches(plan.get("job"), job)
                    and _grounded_audit_matches(field, matches[0])
                    and validate_grounded_narrative(
                        field, matches[0], profile=profile, job=job,
                        facts_digest=plan.get("narrative_fact_digest", ""), enabled=allow_grounded_narratives,
                    )):
                return "new_essay"
        # An unanswered native choice is not a free-text essay. A READY field
        # with a narrative reason still requires all original grounding above.
        if (narrative and state == "needs_review" and not is_structured_choice_control(control_type)
                and not _CONDITIONAL.search(str(field.get("label", "")))):
            # An optional essay with no approved template is the applicant's
            # to write; a conditional follow-up ("If yes, explain") stays empty.
            return "unanswered_essay"
    if not any(field.get("state") == "ready" and field.get("control_type") not in _UTILITY_CONTROLS
               and _norm(field.get("label")) not in {"search", "search jobs", "job search"}
               for field in fields):
        return "no_verified_application_fields"
    for field in fields:
        if field.get("state") == "ready":
            matches = audited.get(field["field_id"], ())
            if len(matches) != 1 or matches[0].get("status") != "filled":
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


def _posting_title(job: Any) -> str:
    return str(_value(job, "title", _value(job, "role", "")) or "")


def pre_submit_reason(job: Any, output: Mapping[str, Any], settings: Any, tracker: SubmissionTracker | None,
                      profile: Any) -> str | None:
    """Every gate that does not need the page. None means the page may be checked."""
    if not _value(settings, "auto_submit", False) or os.environ.get("APPLYPILOT_NO_SUBMIT") is not None:
        return "auto_submit_disabled"
    if hold := finite_submit_hold():
        return hold
    if _fictional(profile):
        return "fictional_identity"
    if _value(job, "matched", False) is not True:
        return "criteria_not_matched"
    fields = (output.get("plan") or {}).get("fields") or ()
    ats = readiness.ats_for([*(field.get("frame_url", "") for field in fields), _value(job, "url", "")])
    if not readiness.state(Path(_value(settings, "app_dir")), ats, settings=settings)["enabled"]:
        return f"ats_held:{ats}"
    if output.get("blocked"):
        return str(output["blocked"])
    if tracker is None:
        return "no_submission_ledger"
    if tracker.statuses_for(job) & _ATTEMPTED:
        return "duplicate"
    if tracker.statuses_for(job) & _HELD:
        return "held_for_review"
    if daily_cap_reached(tracker.attempts_on(_today()), _value(settings, "daily_submit_cap", 0)):
        return "cap_reached"
    from applypilot.autopilot.employer_policy import posting_source_binding
    from applypilot.copilot.service import JobContext

    metadata = _value(job, "metadata", {})
    description = str(_value(job, "description", metadata.get("description") if isinstance(metadata, Mapping) else "") or "")
    policy = load_response_policy(_value(settings, "app_dir"), settings=settings)
    if _value(settings, "ignore_job_fit", False) is not True:
        eligibility = confirmed_availability_reason(title=_posting_title(job), description=description,
                                                    profile=profile, instructions=policy.instructions,
                                                    require_full_coverage=True)
        if eligibility:
            return eligibility
    context = None
    if isinstance(metadata, Mapping):
        try:
            context = JobContext(
                url=_value(job, "url", ""), employer=_value(job, "employer", ""),
                title=_posting_title(job), description=description,
                source_binding=_value(job, "source_binding") or posting_source_binding(job),
            )
        except (AttributeError, TypeError, ValueError):
            pass
    plan_reason = _plan_reason(
        output.get("plan") or {}, output.get("final_audits"), profile=profile, job=context,
        allow_grounded_narratives=_value(settings, "automatic_grounded_narratives", False),
        response_policy=policy,
    )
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


# What the form will send for each written control: its FormData entries (a
# disabled or unnamed control sends nothing), hidden inputs beside a custom
# dropdown, and the committed display a react-select style control shows.
_PAYLOAD = """(form, fields) => {""" + PAYLOAD_DATE_GUARD + DEEP_QUERY + """
  const native = form instanceof HTMLFormElement;
  const contains = el => { for(let n=el;n;n=n.parentNode || n.host) if(n===form || n.form===form) return true; return false; };
  const data = native ? new FormData(form) : new FormData();
  if(!native) for(const el of query('input,select,textarea').filter(contains)) {
    if(!el.name || el.disabled || (['checkbox','radio'].includes(el.type) && !el.checked)) continue;
    if(el.type==='file') for(const file of el.files || []) data.append(el.name,file);
    else if(el.tagName==='SELECT') for(const option of el.selectedOptions) data.append(el.name,option.value);
    else data.append(el.name,el.value);
  }
  return fields.map(({selector, type, dateProof}) => {
    const matches = query(selector);
    const el = matches[0];
    if (!el || !contains(el) || (type === 'custom-dropdown' && matches.length !== 1)) return {found: false};
    const ownedDate = datePayload(form, matches, dateProof);
    if (ownedDate === false) return {found: false};
    const named = el.name && !el.disabled
      ? data.getAll(el.name).map(v => typeof v === 'string' ? v : ownedDate ? null : v.name) : null;
    const out = {found: true, disabled: Boolean(el.disabled), name: el.name || '', sent: named};
    if (ownedDate === true) return {...out, ownedDate, value: el.value, own: el.value};
    if (el.type === 'file') return {...out, files: Array.from(el.files || []).map(f => f.name)};
    if (el.type === 'checkbox' || el.type === 'radio') return {...out, checked: el.checked, own: el.value || 'on'};
    if (el.matches('.ashby-application-form-input-yesno')) {
      const pressed = Array.from(el.querySelectorAll('button[aria-pressed="true"]'));
      return {...out, value: pressed.length === 1 ? pressed[0].textContent.trim() : null};
    }
    if (el.tagName === 'SELECT') {
      return {...out, value: Array.from(el.selectedOptions).map(o => o.text.trim()).join(', '), own: el.value};
    }
    // Greenhouse nests the input in select__input-container, beside the
    // committed display. Read the enclosing control and only its own tokens.
    const ghInput = type === 'custom-dropdown' && el.matches('input.select__input[role="combobox"]');
    const ghControl = ghInput ? el.closest('.select__control') : null;
    const ghOwner = ghControl && ghControl.closest('.select__container');
    if (ghInput && (!ghOwner || !contains(ghOwner) || (native && el.form !== form)
        || ghOwner.querySelectorAll('.select__control').length !== 1
        || ghOwner.querySelectorAll('[role="combobox"]').length !== 1
        || ghControl.classList.contains('select__control--is-disabled')
        || el.getAttribute('aria-disabled') === 'true')) return {found: false};
    const box = ghOwner || el.closest('[class*="container"], [class*="Container"], [data-combobox]') || el.parentElement;
    const hidden = box ? Array.from(box.querySelectorAll('input[type="hidden"]'))
      .filter(h => h.name).map(h => ({name: h.name, value: h.value,
        sent: (!ghOwner || ((!native || h.form === form) && !h.matches(':disabled'))) && data.getAll(h.name).includes(h.value)})) : [];
    if (type === 'custom-dropdown') {
      const id = el.id && el.id.endsWith('-input') ? el.id.slice(0, -6) + '-single-value' : '';
      const ghDisplays = ghControl ? [...ghControl.querySelectorAll('.select__single-value')]
        .filter(node => node.getClientRects().length && getComputedStyle(node).visibility === 'visible'
                       && !node.closest('[hidden], [aria-hidden="true"]')) : [];
      const single = ghControl ? (ghDisplays.length === 1 ? ghDisplays[0] : null)
        : ((id && document.getElementById(id)) || (box && box.querySelector('[class*="singleValue"], [data-single-value]')));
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


def _payload_reason(page: Any, frame: Any, form: Any, ready: list[Mapping[str, Any]]) -> str | None:
    # Opening a calendar can blur or rerender other controls. Finish every
    # live selection check before reading any outgoing field.
    proofs, fields = [], []
    for field in ready:
        proof = prepare_payload_date(page, frame, field)
        if proof is False:
            return "payload_mismatch"
        proofs.append(proof)
        fields.append({"selector": str(field.get("selector", "")), "type": str(field.get("control_type", "")),
                       "dateProof": proof.argument() if proof is not None else None})
    if any(proof is not None for proof in proofs):
        stopped = fill_guard.blocked_attempts(page)
        if stopped is None:
            return "fill_guard_unverified"
        if stopped:
            return "premature_submit_blocked"
        if challenge_shown(page):
            return "captcha_skipped"
    try:
        observed = form.evaluate(_PAYLOAD, fields)
    except Exception:
        return "payload_unreadable"
    if not isinstance(observed, list) or len(observed) != len(ready):
        return "payload_unreadable"
    for field, sent, proof in zip(ready, observed, proofs):
        if not isinstance(sent, Mapping):
            return "payload_unreadable"
        if not (proof.matches(sent) if proof is not None else _payload_matches(field, sent)):
            return "payload_mismatch"
    return None


def _body_text(page: Any) -> str:
    text = page.locator("body").inner_text()
    try:
        shadows = page.evaluate("""() => {
          const text=[];
          const visible=el=>el.getClientRects().length && getComputedStyle(el).visibility==='visible' &&
            !el.closest('[hidden],[aria-hidden="true"]');
          const walk=root=>{
            for(const el of root.querySelectorAll('*')) if(el.shadowRoot && visible(el)) {
              for(const child of el.shadowRoot.children) if(visible(child) && typeof child.innerText==='string')
                text.push(child.innerText);
              walk(el.shadowRoot);
            }
          }; walk(document); return text.join('\\n');
        }""")
        return text + '\n' + shadows if isinstance(shadows, str) else text
    except Exception:
        return text


def _confirmation(page: Any, before_url: str, before_text: str) -> tuple[Any, Any]:
    """A confirmation phrase new since the click, or a confirmation URL; (None, None) while navigating."""
    try:
        text, url = _body_text(page), page.url
    except Exception:
        return None, None
    match = _CONFIRMATION.search(text)
    if match and _CONFIRMATION.search(before_text):
        match = None  # the phrase was already on the form, so it confirms nothing
    return match, (url != before_url and _CONFIRMATION_URL.search(url)) or None


_LIVE_ROLE = """(form, selector) => {""" + DEEP_QUERY + """
  if (!form.isConnected || form.ownerDocument !== document) return null;
  const headings = query(selector).filter(h =>
    h.getClientRects().length && getComputedStyle(h).visibility === 'visible');
  return {url: document.URL, title: headings.length === 1 ? headings[0].innerText.trim() : ''};
}"""


def _live_role_reason(frame: Any, form: Any, job: Any, profile: Any, settings: Any, binding=None) -> str | None:
    """Read the current role heading in the bound form's own document."""
    raw_target = _value(job, "url", "")
    title = _posting_title(job)
    policy = load_response_policy(_value(settings, "app_dir"), settings=settings)
    instructions = policy.instructions
    applicable = internship_window_applies(title, profile, instructions)
    binding = binding or resolve_platform(raw_target)
    supported = {"ashby", "lever", "greenhouse", "workday", "smartrecruiters"}
    bound = binding if binding is not None and binding.platform_id in supported else None
    if applicable and bound is None:
        return "role_context_unverified"
    mismatch = "submit_control_outside_application" if bound else None
    try:
        frame_url = canonical_posting_url(frame.url)
        if not (bound.same_application(frame.url) if bound else frame_url == canonical_posting_url(raw_target)):
            return mismatch
        # These hosted renderers distinguish the job title from step headings.
        selector = {"lever": "h2", "workday": '[data-automation-id="jobTitleHeading"]'}.get(
            bound.platform_id if bound else "", "h1")
        observed = form.evaluate(_LIVE_ROLE, selector)
        if bound and bound.platform_id == 'workday' and observed and not observed['title']:
            observed = form.evaluate(_LIVE_ROLE, 'h1')
        if (not observed or canonical_posting_url(observed["url"]) != frame_url
                or canonical_posting_url(frame.url) != frame_url):
            return mismatch
        live_title = observed["title"]
        if live_title and _norm(live_title) == _norm(title):
            return None
    except Exception:
        return mismatch
    conflict = confirmed_availability_reason(title=live_title, description="", profile=profile,
                                             instructions=instructions)
    if conflict:
        return conflict
    if applicable:
        return "role_context_unverified"
    return None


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
    # Every written control must sit in this same form, in this same frame.
    ready = [field for field in (output.get("plan") or {}).get("fields", ()) if field.get("state") == "ready"]
    binding = application_binding(page, job)
    if binding and binding.publication_id and tracker and tracker.statuses_for(job, binding=binding):
        return SubmissionResult('waiting', 'duplicate')
    staged = staged_evidence(page) if binding and binding.platform_id in {'ashby', 'workday'} else None
    workday = binding and binding.platform_id == 'workday'
    dom_ready = [] if workday and staged else ready
    prior = ()
    if binding and binding.publication_id:
        dom_ready, prior = oneclick_prior_fields(page, frame, ready)
    selectors = [str(field.get("selector", "")) for field in dom_ready]
    frame_url = _canonical_url(getattr(frame, "url", ""))
    if (any(_canonical_url(field.get("frame_url", "")) != frame_url for field in dom_ready)
            or any(not selector for selector in selectors)):
        return SubmissionResult("waiting", "submit_control_outside_application")
    try:
        if frame.evaluate("(selectors) => {" + DEEP_QUERY +
                          "return selectors.some(selector => query(selector).length > 1);}", selectors):
            return SubmissionResult("waiting", "payload_mismatch")
        context = bind_context(frame, control, job, dom_ready, binding=binding)
        if context is None:
            return SubmissionResult("waiting", "submit_control_outside_application")
        if prior:
            context = replace(context, fields=(*context.fields, *prior))
        form = context.root
        if _MESSAGE.search(form.inner_text()):
            return SubmissionResult("waiting", "messaging_form")
    except Exception:
        return SubmissionResult("waiting", "submit_control_outside_application")

    before_url, before_text = page.url, _body_text(page)
    if binding and binding.platform_id in {'ashby', 'workday'} and staged is None:
        return SubmissionResult("waiting", "provider_submission_evidence_missing")
    if workday:
        audits = {row.get('field', {}).get('field_id'): row['field'] for row in output['final_audits']}
        fields = tuple({'ids': [value for key in ('name', 'control_id') if (value := audits[field['field_id']].get(key))],
                        'kind': field['control_type'], 'value': field['value']} for field in ready)
        context = replace(context, fields=fields)
    if staged:
        # The last native write can still be awaiting its provider response.
        deadline = time.monotonic() + 2
        while staged.awaiting_readback and time.monotonic() < deadline:
            page.wait_for_timeout(50)
        if not staged.matches_fields(context.fields):
            return SubmissionResult("waiting", "provider_submission_evidence_missing")
    if binding and binding.platform_id == 'smartrecruiters' and not binding.publication_id:
        return SubmissionResult("waiting", "provider_publication_unverified")
    if context.greenhouse is not None:
        # The hosted renderer revalidates the committed provider data for
        # controls that don't serialize their contents into native FormData.
        renderer_fields = {field['selector'] for field in context.fields
                           if field['kind'] in {'file', 'multi-select'} or field['name'] == 'candidate-location'}
        dom_ready = [field for field in ready if field['selector'] not in renderer_fields]
    reason = _payload_reason(page, frame, form, dom_ready)
    if reason:
        return SubmissionResult("waiting", reason)
    reason = _live_role_reason(frame, form, job, profile, settings, binding)
    if reason:
        return SubmissionResult("waiting", reason)
    if binding and binding.platform_id == 'lever' and context.native_form:
        context = native_payload(context)
        if context.native_payload is None:
            return SubmissionResult("waiting", "provider_submission_evidence_missing")

    if hold := finite_submit_hold():
        return SubmissionResult("waiting", hold)
    assert tracker is not None  # pre_submit_reason refuses a missing ledger
    attempt_id = uuid.uuid4().hex
    provider_application_url = None
    if binding and binding.publication_id:
        from applypilot.autopilot.smartrecruiters_submission import publication_url

        provider_application_url = publication_url(binding, binding.publication_id)
    tracker.record(job, status="submit_attempted", reason="clicking_final_submit", attempt_id=attempt_id,
                   provider_application_url=provider_application_url,
                   unconfirmed_submission_policy=_value(settings, "unconfirmed_submission_policy", "stop"))
    if hold := finite_submit_hold():
        return SubmissionResult("waiting", hold)
    transport = SubmissionRequestGuard(page, context, staged) if context.binding else None
    # From here ApplyPilot only looks. A challenge shown after the click is
    # never touched and the click is never repeated; a confirmation that
    # still appears within the wait is the receipt.
    challenge, match, confirmed_url = False, None, None
    deadline = time.monotonic() + 20
    with transport if transport is not None else nullcontext():
        if hold := finite_submit_hold():
            return SubmissionResult("waiting", hold)
        if context.native_form:
            fill_guard.allow(frame, form=context.root, control=context.control)
        if hold := finite_submit_hold():
            return SubmissionResult("waiting", hold)
        context.control.click()
        while True:
            if not challenge and challenge_shown(page, fail_closed=False):
                challenge = True
                deadline = min(deadline, time.monotonic() + 2.5)
            match, confirmed_url = _confirmation(page, before_url, before_text)
            confirmed = bool(match or confirmed_url) and (transport is None or transport.accepted)
            if (confirmed or time.monotonic() >= deadline
                    or (transport is not None and transport.blocked)):
                break
            page.wait_for_timeout(250)
    if ((transport is not None and (not transport.accepted or transport.blocked))
            or (not context.native_form and transport is None)):
        match, confirmed_url = None, None
    if context.binding:
        from applypilot.platforms import https_origin

        if https_origin(page.url) not in context.binding.application_origins:
            match, confirmed_url = None, None
        if context.greenhouse is not None:
            from urllib.parse import urlsplit

            expected = f'/{context.binding.tenant}/jobs/{context.binding.posting_id}/confirmation'
            if urlsplit(frame.url).path.rstrip('/').casefold() != expected.casefold():
                match, confirmed_url = None, None
        if context.binding.platform_id == 'smartrecruiters':
            from applypilot.autopilot.smartrecruiters_submission import publication_confirmation_matches

            if not publication_confirmation_matches(context.binding, context.binding.publication_id, frame.url):
                match, confirmed_url = None, None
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
              transport.blocked if transport is not None and transport.blocked else
              "submission_request_not_observed" if transport is not None and not transport.released else
              "challenge_at_submit_not_confirmed" if challenge else "confirmation_not_detected")
    tracker.record(job, status=status, reason=reason, receipt=receipt, attempt_id=attempt_id)
    if status == "submit_unconfirmed":
        from applypilot.autopilot.submission_disposition import quarantine_policy_attempts

        quarantine_policy_attempts(Path(_value(settings, "app_dir")))
        tracker.refresh()
    return SubmissionResult(status, reason, receipt)
