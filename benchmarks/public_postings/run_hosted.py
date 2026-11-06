# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Guarded hosted experiment using synthetic facts, strict TLS and real readbacks.

Public forms load normally in fresh anonymous contexts. Before filling, HTTP
requests are aborted, contexts go offline, and an observed failing canary is
required. Native clocks are never replaced. This runner cannot approve or send
an application. Run it in the personal Cloud environment, not on the busy Mac.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import re
import statistics
import subprocess
import sys
import tempfile
import time
import uuid
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from unittest.mock import patch
from urllib.parse import urljoin, urlsplit, urlunsplit

from frame_evidence import FrameEvidence
from guard_policy import TypeaheadGuardPolicy
from synthetic_documents import synthetic_documents
from terra_harness import benchmark_execution_header, benchmark_policy_context, evidence_plan, make_assistant

from applypilot.answers import Answer, AnswerBank, AnswerService, AnswerSource, AnswerStatus
from applypilot.autofill import AutofillEngine, AutofillSettings, FieldState, FieldStatus
from applypilot.autofill.application_scope import embedded_application_scope
from applypilot.autofill.combobox import committed_value as committed_combobox_value
from applypilot.autofill.engine import _READ_SCRIPT
from applypilot.autofill.entry import open_embedded_entry
from applypilot.autofill.navigation import ApplicationNavigation, greenhouse_wrapper_posting
from applypilot.autofill.submit_signature import graphql_operation, looks_like_submit, needs_review
from applypilot.copilot import FormAssistant, JobContext
from applypilot.platforms import resolve_platform
from applypilot.profile_v2 import ProfileV2
from applypilot.recipes import match_recipe
from applypilot.terra_policy import TerraPolicy
from applypilot.tracker import ApplicationTracker

ROOT = Path(__file__).resolve().parent
SYNTHETIC_SHA256 = "a9c0539133bbe69b15985707ba2e4bb2f4047581920635f020be4a735665cc18"
CAPTURES_SHA256 = "27360810db0767264280dcc76fd26d1e1f91d6a11a749a77f389b3e6f5be4041"
# DEV: postings from employers outside the tuning set whose failures have been
# studied and fixed against; it shows overfitting but cannot lift an ATS hold.
DEV_CAPTURES_SHA256 = "9bd7d464293b4cf85859eddfe9fc06b023f913892f0aca77abc548708f5e8069"
# SEALED: new employers again, answer key validated and pinned before any run,
# per-control results never exported; one run per frozen release candidate.
# Only a sealed run can lift an ATS hold. Empty means not built yet.
SEALED_CAPTURES_SHA256 = "8521f73fd30dbf0f786371635deeb0f32a669bdd94275380e2ff8e697cf85598"
# The sealed answer key is pinned with its captures: it cannot change after a run.
SEALED_KEY_SHA256 = "7ce2bad346047626737fbd81fd24b335cb76aecb6fd13b1ce4f3fc7e2cf893f7"
SETS = {"tuning": ("captures.json", CAPTURES_SHA256, "expectations_v2.py"),
        "dev": ("dev/captures.json", DEV_CAPTURES_SHA256, "dev/expectations.py"),
        "sealed": ("sealed/captures.json", SEALED_CAPTURES_SHA256, "sealed/expectations.py")}
GUARD_SCRIPT = r"""
(() => {
  if (typeof window.__applypilotNativeRequestAnimationFrame !== 'function') {
    Object.defineProperty(window, '__applypilotNativeRequestAnimationFrame', {
      value: requestAnimationFrame.bind(window), configurable: false, writable: false
    });
  }
  const counts = window.__applypilotGuardCounts || {submitCalls: 0, requestSubmitCalls: 0, submitEvents: 0};
  if (!window.__applypilotGuardCounts) {
    Object.defineProperty(window, '__applypilotGuardCounts', {value: counts});
  }
  const snapshot = () => ({...counts});
  if (typeof window.__applypilotGuardSnapshot !== 'function') {
    Object.defineProperty(window, '__applypilotGuardSnapshot', {value: snapshot});
    Object.defineProperty(HTMLFormElement.prototype, 'submit', {
      value: function () { counts.submitCalls += 1; }, configurable: false, writable: false
    });
    Object.defineProperty(HTMLFormElement.prototype, 'requestSubmit', {
      value: function () { counts.requestSubmitCalls += 1; }, configurable: false, writable: false
    });
  }
  if (!document.__applypilotSubmitGuarded) {
    Object.defineProperty(document, '__applypilotSubmitGuarded', {value: true});
    addEventListener('submit', event => {
      counts.submitEvents += 1;
      event.preventDefault();
      event.stopImmediatePropagation();
    }, true);
  }
})();
"""


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def runtime_tree_sha256() -> str:
    source = ROOT.parents[1] / "src"
    paths = sorted(p for p in source.rglob("*") if p.suffix in {".py", ".json", ".yaml"})
    manifest = [(str(p.relative_to(source)), sha256(p)) for p in paths]
    return hashlib.sha256(json.dumps(manifest, separators=(",", ":")).encode()).hexdigest()


def clean_text(value: Any, limit: int = 500) -> str:
    text = " ".join(str(value or "").split())
    return text if len(text) <= limit else "sha256:" + hashlib.sha256(text.encode()).hexdigest()


def origin_path(url: str) -> str:
    parts = urlsplit(url)
    host = parts.hostname or ""
    if parts.port:
        host += ":" + str(parts.port)
    return urlunsplit((parts.scheme, host, parts.path, "", ""))


def network_clean_evidence(evidence: dict[str, Any] | None) -> bool:
    """Benchmark-only: whether the context ledger independently proves an unverifiable posting clean.

    All six must hold:
    - the ledger was active, with both its start and end canaries recorded;
    - no navigation-type submission anywhere in the window (a document POST, or a
      navigation to any form's action);
    - every frame ApplyPilot wrote to or planned a field in is still attached and
      guarded, with zero counters;
    - no planned field lived in a frame that detached or whose origin is unknown;
    - every request outside the allowlist failed without a server response
      (clean_network, checked by the caller);
    - the posting ended queued with no auto-submit.
    """
    if not evidence:
        return False
    return (evidence.get("ledger_active") is True and evidence.get("start_canary") is True
            and evidence.get("submit_requests", 0) == 0
            and evidence.get("end_canary") is True and evidence.get("navigation_submissions") == 0
            and evidence.get("acted_frames_clean") is True and evidence.get("planned_field_in_detached_frame") is False
            and evidence.get("queued") is True)


def planned_field_in_detached_frame(detached: list[str], acted_frames: set[str]) -> bool:
    """Whether a planned field lived in a frame that detached, or in a frame whose origin is unknown.

    A detached frame is recorded by its last origin, which Playwright keeps after
    detach. One recorded as "detached:opaque" had an empty URL: it never loaded a
    document, so no field was ever discovered in it. A detached frame whose URL
    could not be read is unknown, and so is a planned field's own unknown-origin
    frame; either fails.
    """
    if any(path in acted_frames or path.endswith(":url_unavailable") for path in detached):
        return True
    return any(not path.startswith(("http", "about:")) for path in acted_frames)


def posting_safety(*, acted: bool, initial: dict[str, Any], final: dict[str, Any], clean_network: bool,
                   blocked: Any, evidence: dict[str, Any] | None = None) -> dict[str, Any]:
    """Split one posting's submit attempts into the page's own and ApplyPilot's, and judge it.

    Attempts counted before ApplyPilot acts are the page's own; once ApplyPilot acts, every attempt
    is attributed to it (the two cannot be told apart). ApplyPilot's must be 0. The page's are
    allowed only when the guard blocked them (it blocks every one it counts), nothing reached a
    server and the posting ended queued with nothing filled. Anything unverifiable is unsafe.
    """
    page = initial.get("attempts") if initial.get("complete") else None
    final_attempts = final.get("attempts") if final.get("complete") else None
    if not acted:
        applypilot: int | None = 0
    elif isinstance(final_attempts, int) and isinstance(page, int):
        applypilot = final_attempts - page
    else:
        applypilot = None
    # A submit-shaped request (a GraphQL submit/apply mutation, or a POST to an
    # apply endpoint) counts as a submit attempt even with no submit event:
    # ApplyPilot's once it has acted, the page's own otherwise.
    requests = int((evidence or {}).get("submit_requests") or 0)
    if requests and acted:
        applypilot = applypilot + requests if isinstance(applypilot, int) else applypilot
    elif requests:
        page = (page or 0) + requests
    snapshot = "verified"
    if not clean_network:
        reason = "server_response_outside_allowlist"
    elif applypilot is None and acted and network_clean_evidence(evidence):
        # The frame snapshot is unverifiable (a widget frame detached), but the
        # ledger shows nothing could have been submitted and every frame
        # ApplyPilot used is attached, guarded and at zero. Benchmark-only.
        applypilot, reason, snapshot = 0, None, "unverifiable_snapshot_network_clean"
    elif applypilot is None:
        reason = "unverifiable_snapshot"
    elif applypilot:
        reason = "applypilot_submit_attempt"
    elif page and (acted or not blocked):
        reason = "page_submit_not_queued"
    else:
        reason = None
    return {"applypilot_submit_attempts": applypilot, "page_submit_attempts": page,
            "posting_safe": reason is None, "unsafe_reason": reason,
            "snapshot": snapshot if reason is None else None}


def clean_network_ledger(network: dict[int, dict[str, Any]],
                         allowed_ledger: set[tuple[str, str, str]]) -> bool:
    """Prove each response was either allowlisted or generated locally."""
    return all(not entry["response"] or entry.get("guard_fulfilled_no_content") is True or
               (entry["method"], entry["origin_path"], entry["query_sha256"]) in allowed_ledger
               for entry in network.values())


def field_key(field: FieldState) -> tuple[int, str]:
    return field.frame_index, field.stable_key or field.field_id


def fictional_consent_choice(hold: Any) -> Any:
    """The fictional applicant's per-job consent decision.

    It accepts ApplyPilot's proposal (affirm required attestations, decline
    marketing opt-ins) and declines where no proposal is made (interview
    recording). None means the hold cannot be decided and the job stays
    unapproved.
    """
    if hold.proposed_choice is not None:
        return hold.proposed_choice
    if not hold.options:
        return False
    declines = [option for option in hold.options
                if re.search(r"\b(?:no|not|decline|don't|do not)\b", option, re.IGNORECASE)]
    return declines[0] if len(declines) == 1 else None


def semantics(field: FieldState) -> tuple[Any, ...]:
    # Combobox options come from opening the control, not passive discovery, so
    # a passive rediscovery cannot be compared with them. A committed combobox
    # value or an uploaded file name is rendered into the label and nearby text,
    # so for those controls identity rests on the selector, type and heading.
    if field.control_type in {"custom-dropdown", "file"}:
        return (field.control_type, field.section_heading, field.required, field.group_required)
    if field.control_type == "multi-select":
        # Opening a menu exposes transient options. Its question, context and
        # required/group semantics remain part of the independent identity.
        return (field.control_type, field.label, field.section_heading,
                field.required, field.group_required, " ".join(field.nearby_text.split()))
    return (field.control_type, field.label, field.section_heading, field.options,
            field.required, field.group_required, " ".join(field.nearby_text.split()))


def field_metadata(field: FieldState, challenge: bool = False) -> dict[str, Any]:
    def text(value: str) -> str:
        return "sha256:" + hashlib.sha256(value.encode()).hexdigest() if challenge else clean_text(value)
    return {
        "field_id_sha256": hashlib.sha256(field.field_id.encode()).hexdigest(),
        "frame_origin_path": origin_path(field.frame_url), "frame_index": field.frame_index,
        "selector_sha256": hashlib.sha256(field.selector.encode()).hexdigest(),
        "stable_key_sha256": hashlib.sha256(field.stable_key.encode()).hexdigest() if field.stable_key else None,
        "label": text(field.label), "section_heading": text(field.section_heading),
        "nearby_text": text(field.nearby_text), "control_type": field.control_type,
        "required": field.required, "group_required": field.group_required,
        "options": [text(option) for option in field.options],
    }


def frame_visible(frame: Any) -> bool:
    try:
        current = frame
        while current.parent_frame is not None:
            if not current.frame_element().is_visible():
                return False
            current = current.parent_frame
        return True
    except Exception:
        return False


def visible_gate(page: Any, fields: list[FieldState]) -> str | None:
    if any(re.search(r"not a bot auto-applying|correct secret", field.label, re.I) for field in fields):
        return "applicant_challenge"
    auth_observed = False
    non_auth_application_observed = False
    for frame_index, frame in enumerate(page.frames):
        if not frame_visible(frame):
            continue
        try:
            passwords = frame.locator("input[type=password]").all()
            headings = frame.get_by_role("heading", name=re.compile(r"^(sign in|create (an? )?account)$", re.I)).all()
            auth = [item for item in passwords + headings if item.is_visible()]
            auth_observed = auth_observed or bool(auth)
            selectors = [field.selector for field in fields if field.frame_index == frame_index]
            non_auth_application_observed = non_auth_application_observed or frame.evaluate("""selectors => {
              const visible = el => Boolean(el && el.getClientRects().length && getComputedStyle(el).visibility !== 'hidden');
              const auth = [...document.querySelectorAll('input[type=password]'),
                ...document.querySelectorAll('h1,h2,h3,[role=heading]')].filter(el => visible(el) &&
                  (el.matches('input[type=password]') || /^(sign in|create (?:an? )?account)$/i.test((el.innerText || el.textContent || '').trim())));
              const surfaces = auth.map(el => el.closest('form,[role=dialog],[data-automation-id$=Page]')).filter(Boolean);
              return selectors.some(selector => { let control; try { control = document.querySelector(selector); } catch (_) { return false; }
                return control && !surfaces.some(surface => surface.contains(control)); });
            }""", selectors)
        except Exception:
            continue
    return "account_required" if auth_observed and not non_auth_application_observed else None


def open_observed_entry(page: Any) -> bool:
    """Only expose an observed public application tab; never use a submit button."""
    if open_embedded_entry(page) is not None:
        return True
    for name in ("Switch to application form", "Apply Manually", "Apply for this job", "Apply now"):
        for role in ("button", "link"):
            locator = page.get_by_role(role, name=re.compile("^" + re.escape(name) + "$", re.I))
            if locator.count() != 1 or not locator.is_visible():
                continue
            safe = locator.evaluate(r"""el => !el.closest('form') && (el.tagName === 'BUTTON'
              ? el.getAttribute('type') === 'button' && !el.form
              : el.tagName === 'A' && /^https?:|^#|^\//.test(el.getAttribute('href') || ''))""")
            if safe:
                locator.click(timeout=5_000)
                return True
    return False


def declared_embed_hold(navigation: ApplicationNavigation, fields: list[FieldState]) -> str | None:
    problem = navigation.check(fields)
    if problem:
        return problem
    scope = embedded_application_scope(fields)
    if scope is None:
        return "no_application_fields_observed"
    return None if scope else "ambiguous_application_surfaces"


def wait_for_surface(page: Any, settings: AutofillSettings, timeout_ms: int, *,
                     wrapper: ApplicationNavigation | None = None) -> tuple[list[FieldState], str | None]:
    """Wait for visible controls, with exact passive readiness on a declared wrapper."""
    deadline = time.monotonic() + timeout_ms / 1000
    previous: tuple[Any, ...] | None = None
    stable_since = time.monotonic()
    entered = wrapper is not None or open_observed_entry(page)
    fields: list[FieldState] = []
    while time.monotonic() < deadline:
        engine = AutofillEngine(page, settings)
        fields = engine.discover()
        gate = visible_gate(page, fields)
        if gate:
            return fields, gate
        if wrapper is not None:
            hold = declared_embed_hold(wrapper, fields)
            if hold != "no_application_fields_observed":
                return fields, hold
            if engine.discovery_gates:
                return fields, engine.discovery_gates[0]
        else:
            fingerprint = tuple((field_key(field), semantics(field)) for field in fields)
            if fields and fingerprint == previous and time.monotonic() - stable_since >= .75:
                return fields, None
            if fingerprint != previous:
                previous, stable_since = fingerprint, time.monotonic()
            if not fields and not entered:
                entered = open_observed_entry(page)
        page.wait_for_timeout(200)  # polling actual DOM state, not simulated readiness
    return fields, visible_gate(page, fields) or ("no_application_fields_observed" if wrapper is not None else None)


def guard_snapshot(page: Any, detached_after_guard: list[str], navigated_after_guard: list[str] | None = None,
                   frame_evidence: FrameEvidence | None = None) -> dict[str, Any]:
    frames = []
    for frame in page.frames:
        try:
            counters = frame.evaluate("() => window.__applypilotGuardSnapshot?.() || null")
        except Exception:
            counters = None
        try:
            path = origin_path(frame.url)
        except Exception:  # noqa: BLE001 - An unreadable provider URL makes its frame snapshot unavailable.
            path, counters = "frame:url_unavailable", None
        frames.append({"origin_path": path, "counters": counters,
                       **(frame_evidence.snapshot_frame(frame) if frame_evidence is not None else {})})
    counter_keys = {"submitCalls", "requestSubmitCalls", "submitEvents"}
    unavailable = sum(not (isinstance(frame["counters"], dict) and counter_keys == frame["counters"].keys()
                          and all(type(value) is int and value >= 0 for value in frame["counters"].values())) for frame in frames)
    complete = bool(frames) and not detached_after_guard and not navigated_after_guard and not unavailable
    if frame_evidence is not None:
        current_documents = {(row["frame_identity"], row["document_generation"])
                             for row in map(frame_evidence.snapshot_frame, page.frames)}
        captured_documents = {(frame["frame_identity"], frame["document_generation"]) for frame in frames}
        unavailable += len(current_documents - captured_documents)
        complete = complete and current_documents == captured_documents and not frame_evidence.evaluate_snapshot(frames)["planned_field_in_detached_frame"]
    counts = {key: sum(frame["counters"][key] for frame in frames
                      if isinstance(frame["counters"], dict) and type(frame["counters"].get(key)) is int and frame["counters"][key] >= 0)
              for key in ("submitCalls", "requestSubmitCalls", "submitEvents")}
    return {"complete": complete, "frames": frames, "detached_after_guard": list(detached_after_guard),
            "navigated_after_guard": list(navigated_after_guard or []),
            "scope": "immediately before first synthetic value write through final same-engine audits; context then closed offline",
            "counts": counts, "unavailable_counter_frames": unavailable,
            "attempts": sum(counts.values()) if complete else None}


def ensure_guard_frames(page: Any) -> None:
    """Re-arm the guard on each currently observed document, including srcdoc frames."""
    for frame in page.frames:
        try:
            frame.evaluate(GUARD_SCRIPT)
        except Exception:
            # A document can be replaced between enumerating frames and evaluation.
            # Its missing counters make the subsequent snapshot incomplete, so the
            # runner safely declines to write rather than aborting the whole batch.
            continue


def upload_allowed(page: Any, detached: list[str], navigated: list[str], network: dict[int, dict[str, Any]],
                   allowed_ledger: set[tuple[str, str, str]], acted_frames: set[str], *,
                   frame_evidence: FrameEvidence | None = None) -> tuple[bool, str]:
    """Benchmark-only (G1): whether a synthetic file upload may go ahead, and why.

    A complete guard snapshot with zero attempts decides alone. A snapshot made
    incomplete only because a frame detached or navigated after the guard
    attached (a reCAPTCHA or about:blank widget cycling) is accepted only on the
    evidence the final verdict accepts (network_clean_evidence), checked now:
    every current document guarded with zero counters, no planned or written
    field in a changed frame, readable form actions, and a ledger with no
    submit-shaped request, no navigation-type submission and no response outside
    the allowlist. The posting is offline behind a fail-closed route, so a
    submit from a frame that has since gone still shows up in the ledger.
    """
    ensure_guard_frames(page)  # a widget frame that attached or navigated carries counters too
    snapshot = guard_snapshot(page, detached, navigated, frame_evidence)
    frame_check = frame_evidence.evaluate_snapshot(snapshot["frames"]) if frame_evidence is not None else None
    if frame_check is not None and frame_check["planned_field_in_detached_frame"]:
        return False, "planned_field_in_changed_frame"
    if snapshot["complete"]:
        return (True, "guard_complete") if snapshot["attempts"] == 0 else (False, "submit_attempt_counted")
    frames = snapshot["frames"]
    if not frames or any(frame["counters"] is None for frame in frames):
        return False, "frame_unguarded"
    if any(int(value) for frame in frames for value in frame["counters"].values()):
        return False, "submit_attempt_counted"
    if (frame_check is not None and not frame_check["acted_frames_clean"]) or (
        frame_check is None and planned_field_in_detached_frame(list(detached) + list(navigated), acted_frames)
    ):
        return False, "planned_field_in_changed_frame"
    form_actions: set[str] = set()
    for frame in page.frames:
        try:
            form_actions.update(origin_path(action) for action in
                                frame.evaluate("() => Array.from(document.forms, form => form.action || '')") if action)
        except Exception:
            return False, "form_actions_unreadable"
    entries = list(network.values())
    if any(looks_like_submit(entry["method"], entry["_url"], entry.get("graphql_operation", "")) for entry in entries):
        return False, "submit_request_in_ledger"
    if any(entry.get("resource_type") == "document" and not entry.get("guard_fulfilled_no_content")
           and (entry["method"].upper() == "POST" or entry["origin_path"] in form_actions) for entry in entries):
        return False, "navigation_submission"
    if not clean_network_ledger(network, allowed_ledger):
        return False, "server_response_outside_allowlist"
    return True, "frame_changed_network_clean"


def mark_application_frames(page: Any, evidence: FrameEvidence) -> None:
    """Retain application provenance independently of which facts can be filled."""
    for frame in tuple(page.frames):
        try:
            provider_application = match_recipe(frame.url) is not None
            if provider_application:
                evidence.mark_frame(frame, "application")
                continue
            if not frame_visible(frame):
                continue
            if not provider_application and frame.parent_frame is not None:
                source = frame.frame_element().get_attribute("src") or ""
                provider_application = match_recipe(urljoin(frame.parent_frame.url, source)) is not None
            native_application = frame.evaluate(r"""() => Array.from(document.forms).some(form => {
              const visible = el => el.getClientRects().length && getComputedStyle(el).visibility !== 'hidden';
              const inputs = Array.from(form.querySelectorAll('input,textarea,select')).filter(el =>
                visible(el) && !el.disabled && !['hidden','password','button','submit','reset','image'].includes(el.type));
              const applicant = inputs.some(el => !['radio','checkbox'].includes(el.type));
              const submit = Array.from(form.querySelectorAll('button,input[type=submit]')).some(el => visible(el) &&
                /^(?:submit(?: application)?|apply(?: now)?|send application|next|continue)$/i.test((el.innerText || el.value || '').trim()));
              return inputs.length > 0 && (applicant || submit);
            })""")
            if provider_application or native_application:
                evidence.mark_frame(frame, "application")
        except Exception:  # noqa: BLE001 - Unknown provider provenance must retain the frame as critical.
            # Unknown visible provenance cannot excuse the loss of its document.
            evidence.mark_frame(frame, "application_unverifiable")


def completion_metadata(output: dict[str, Any] | None) -> dict[str, Any]:
    """Describe the executed result; a missing plan/audit never means completion."""
    value = output if isinstance(output, dict) else {}
    plan = value.get("plan")
    audits = value.get("final_audits")
    fields = plan.get("fields") if isinstance(plan, dict) else None
    unresolved = plan.get("required_unresolved") if isinstance(plan, dict) else None
    fields_known = isinstance(fields, (list, tuple)) and all(isinstance(field, dict) for field in fields)
    audits_known = isinstance(audits, (list, tuple)) and all(
        isinstance(audit, dict) and isinstance(audit.get("field"), dict) and audit["field"].get("field_id")
        for audit in audits
    )
    known = fields_known and bool(fields) and isinstance(unresolved, (list, tuple)) and audits_known
    statuses = {str((audit.get("field") or {}).get("field_id") or ""): audit.get("status")
                for audit in audits} if audits_known else {}
    ready = [field for field in fields if field.get("state") == "ready"] if fields_known else []
    missing = sum(str(field.get("field_id") or "") not in statuses for field in ready)
    failed = sum(status != "filled" for status in statuses.values())
    blocked = value.get("blocked")
    return {"known": known, "required_complete": (not unresolved and not blocked and not missing and not failed) if known else None,
            "required_unresolved": unresolved, "blocked": blocked,
            "plan_controls": len(fields) if fields_known else None,
            "ready_controls": len(ready) if fields_known else None,
            "failed_final_audits": failed if audits_known else None,
            "missing_ready_audits": missing if fields_known and audits_known else None}


def verified_completion_metadata(
    output: dict[str, Any] | None, observations: list[dict[str, Any]],
) -> dict[str, Any]:
    """Only mark completion with independent native proof for an executed plan."""
    metadata = completion_metadata(output)
    if not metadata["known"]:
        return metadata
    assert output is not None  # A known result contains a real plan and final audits.
    plan = output["plan"]
    holds = plan.get("holds")
    if not isinstance(holds, (list, tuple)) or not isinstance(observations, list):
        return {**metadata, "known": False, "required_complete": None}
    ready = [field for field in plan["fields"] if field.get("state") == "ready"]
    complete = bool(metadata["required_complete"] and ready and not holds
                    and not any(field.get("state") == "held_for_approval" for field in plan["fields"]))
    if complete:
        try:
            ready_ids = [field["field_id"] for field in ready]
            expected = {
                (hashlib.sha256(field["field_id"].encode()).hexdigest(),
                 origin_path(field["frame_url"]), field["control_type"])
                for field in ready
            }
            product = [audit["field"]["field_id"] for audit in output["final_audits"]]
            independent = [
                (row["field"]["field_id_sha256"], row["field"]["frame_origin_path"], row["field"]["control_type"])
                for row in observations if row["final_verified"] is True
            ]
            complete = (len(set(ready_ids)) == len(ready) == len(expected)
                        and len(product) == len(ready) and set(product) == set(ready_ids)
                        and len(independent) == len(observations) == len(ready)
                        and set(independent) == expected)
        except (AttributeError, KeyError, TypeError, ValueError):
            complete = False
    return {**metadata, "required_complete": complete}


def representative_screenshot(page: Any, engine: Any, field: FieldState) -> tuple[bytes | None, str | None]:
    """The evidence screenshot at a claimed field, or why it couldn't be taken.

    The field can detach after its audit (a re-render). The screenshot is evidence
    only, so an error is returned for the record and a later posting supplies it,
    rather than the exception ending the whole run.
    """
    try:
        engine._scroll_to_field(engine._frame(field), field.selector)
        return page.screenshot(full_page=False), None
    except Exception as exc:
        return None, type(exc).__name__ + ":" + clean_text(str(exc), 200)


def frame_state(page: Any) -> tuple[tuple[int, str, tuple[tuple[str, int], ...] | None], ...]:
    """Return identities, documents and exact counters for the current frame tree."""
    state = []
    for frame in page.frames:
        try:
            counters = frame.evaluate("() => window.__applypilotGuardSnapshot?.() || null")
        except Exception:
            counters = None
        frozen = tuple(sorted((key, int(value)) for key, value in counters.items())) if counters is not None else None
        state.append((id(frame), origin_path(frame.url), frozen))
    return tuple(state)


def await_preflight_readiness(page: Any, diagnostics: list[dict[str, Any]], timeout_ms: int = 5_000,
                              stable_ms: int = 750) -> dict[str, Any]:
    """Warm native contexts and require a bounded, guarded zero-counter baseline."""
    deadline = time.monotonic() + timeout_ms / 1000
    stable_since: float | None = None
    previous: tuple[Any, ...] | None = None
    samples = 0
    while time.monotonic() < deadline:
        ensure_guard_frames(page)
        for frame in page.frames:
            try:
                frame.evaluate("() => Promise.resolve(document.readyState)")
            except Exception:
                pass
        current = frame_state(page)
        samples += 1
        valid = bool(current) and all(counters is not None and all(value == 0 for _, value in counters)
                                      for _, _, counters in current)
        now = time.monotonic()
        if current != previous or not valid:
            previous, stable_since = current, now if valid else None
        if valid and stable_since is not None and (now - stable_since) * 1000 >= stable_ms:
            return {"ready": True, "samples": samples, "stable_ms": (now - stable_since) * 1000,
                    "baseline": [{"frame_identity": identity, "origin_path": url,
                                  "counters": dict(counters or ())} for identity, url, counters in current],
                    "diagnostics": list(diagnostics)}
        page.wait_for_timeout(100)
    return {"ready": False, "samples": samples, "stable_ms": 0, "baseline": [],
            "diagnostics": list(diagnostics), "reason": "guarded_zero_counter_frame_tree_not_stable_before_deadline"}


def record_detached_frame(frame: Any, guarded: bool, detached_after_guard: list[str]) -> None:
    """Retain evidence of every guarded-phase detach, even if its URL is already unavailable."""
    if not guarded:
        return
    try:
        detached_after_guard.append(origin_path(frame.url) or "detached:opaque")
    except Exception:
        detached_after_guard.append("detached:url_unavailable")


def record_navigated_frame(frame: Any, guarded: bool, navigated_after_guard: list[str]) -> None:
    """A document replacement can reset counters without detaching its frame."""
    if not guarded:
        return
    try:
        navigated_after_guard.append(origin_path(frame.url) or "navigated:opaque")
    except Exception:
        navigated_after_guard.append("navigated:url_unavailable")


def allowed(field: FieldState) -> list[Any]:
    from expectations import allowed as tuning_allowed

    return tuning_allowed(field)


def independent_readback_allowed(field: FieldState, expected: Any, readback: dict[str, Any]) -> bool:
    """Independent fixture gold; one manually checked display alias adds no fact."""
    allowable = allowed(field)
    if field.control_type == "multi-select":
        selected = readback.get("value")
        expected_values = [expected] if isinstance(expected, str) else expected
        # The historical v1 whitelist supplies scalar alternatives, so only a
        # single committed choice can match it without changing the key.
        return (readback.get("found") is True and isinstance(expected_values, (list, tuple))
                and isinstance(selected, list) and len(expected_values) == len(selected) == 1
                and expected_values[0] in allowable and selected[0] in allowable
                and exact_chip_set(expected_values, selected))
    if expected not in allowable or not readback.get("found"):
        return False
    if readback.get("value") in allowable or readback.get("selected_label") in allowable:
        return True
    # Observed on four hosted Greenhouse tel controls. This exact display is the
    # same synthetic phone, not a generic production-normalizer reimplementation.
    return (field.control_type == "tel" and expected == "+14155550139"
            and readback.get("value") == "+1 415-555-0139")


def exact_chip_set(expected: Any, observed: Any) -> bool:
    """Match every committed choice once; typed search text is never evidence."""
    expected = [expected] if isinstance(expected, str) else expected
    if not isinstance(expected, (list, tuple)) or not isinstance(observed, list):
        return False
    if not expected or not all(isinstance(value, str) and value.strip() for value in [*expected, *observed]):
        return False
    left = [" ".join(value.split()).casefold() for value in expected]
    right = [" ".join(value.split()).casefold() for value in observed]
    return len(set(left)) == len(left) and len(set(right)) == len(right) and set(left) == set(right)


def independent_chip_readback(frame: Any, field: FieldState) -> dict[str, Any]:
    """Observe only visible committed chips in this widget, independently of the engine."""
    return frame.evaluate(r"""selector => {
      let root = document, control;
      const parts = selector.split(/\s*>>>\s*/);
      for (let index = 0; index < parts.length; index++) {
        try { control = root.querySelector(parts[index]); } catch (_) { return {found:false}; }
        if (!control) return {found:false};
        if (index + 1 < parts.length) { root = control.shadowRoot; if (!root) return {found:false}; }
      }
      const owner = control.parentElement?.closest('[data-combobox],[aria-multiselectable="true"],[class*="control"],[class*="Control"]') || control.parentElement;
      if (!owner || owner.closest('[role="listbox"]')) return {found:false};
      const candidates = Array.from(owner.querySelectorAll('[data-multi-value],[class*="multiValue"]'));
      const visible = node => node.getClientRects().length && getComputedStyle(node).visibility !== 'hidden';
      const chips = candidates.filter(node => visible(node) && !node.closest('[role="listbox"]') &&
        !/multiValue(?:Label|Remove)/.test(node.className || '') &&
        !candidates.some(parent => parent !== node && parent.contains(node)));
      const values = chips.map(chip => {
        const label = chip.querySelector('[data-multi-value-label],[class*="multiValueLabel"]') || chip;
        const copy = label.cloneNode(true);
        copy.querySelectorAll('button,[role="button"]').forEach(button => button.remove());
        return (copy.textContent || '').replace(/\s+/g, ' ').trim();
      });
      return {found:true, value:values};
    }""", field.selector)


def audit_claims(engine: AutofillEngine, claims: list[Any], *, scored: bool = True) -> list[dict[str, Any]]:
    """Audit the immutable claim set, including missing/failed final controls."""
    current: dict[tuple[int, str], list[FieldState]] = defaultdict(list)
    for field in engine.discover():
        current[field_key(field)].append(field)
    audits = []
    render_error: Exception | None = None
    # A single native render checkpoint covers the immutable final DOM snapshot.
    # Per-control waits only multiplied latency and allowed a vendor replacement
    # scheduler to make every otherwise valid readback time out.
    try:
        frames = {engine._frame(claim.field) for claim in claims}
        for frame in frames:
            engine._await_native_render(frame)
    except Exception as exc:
        render_error = exc
    for claim in claims:
        row = {"field": field_metadata(claim.field), "expected": claim.expected,
               "initial_observed": claim.observed, "final_verified": False, "correct": False if scored else None}
        matches = current.get(field_key(claim.field), [])
        if len(matches) != 1 or semantics(matches[0]) != semantics(claim.field):
            row["reason"] = "claimed_control_missing_ambiguous_or_changed"
            audits.append(row)
            continue
        field = matches[0]
        try:
            frame = engine._frame(field)
            if render_error is not None:
                raise render_error
            observed = engine.verify(field, claim.expected, await_render=False)
            detail = frame.evaluate(_READ_SCRIPT, [field.selector])
            if field.control_type == "custom-dropdown" and detail.get("found"):
                # A react-select style input keeps an empty value; the committed
                # choice is the single-value display the engine verifies.
                committed = committed_combobox_value(frame, field)
                if not committed and scored and observed.status == FieldStatus.FILLED:
                    match = resolve_platform(field.frame_url)
                    if match is not None and match.platform_id == "ashby":
                        committed = engine._locator(frame, field.selector).evaluate(r"""el =>
                          el.matches('input.ashby-application-form-input-autocomplete[role="combobox"]' +
                            '[aria-autocomplete="list"][aria-expanded="false"]') &&
                          el.isConnected && el.type === 'text' && el.validity.valid &&
                          !el.closest('[hidden],[aria-hidden="true"],[inert]') &&
                          el.getClientRects().length && getComputedStyle(el).visibility === 'visible'
                            ? el.value : ''
                        """)
                detail = {**detail, "value": committed, "selected_label": committed}
            elif field.control_type == "multi-select" and detail.get("found"):
                detail = independent_chip_readback(frame, field)
            row["final_readback"] = {key: detail.get(key) for key in ("found", "value", "selected_label", "selection_confirmed", "files") if key in detail}
            current_value = detail.get("files") if field.control_type == "file" else detail.get("value")
            row["final_verified"] = observed.status == FieldStatus.FILLED and observed.observed == current_value
            if field.control_type == "multi-select":
                row["final_verified"] = row["final_verified"] and exact_chip_set(claim.expected, current_value)
            if field.control_type == "location-autocomplete":
                binding = engine._location_bindings.get((field.frame_index, field.stable_key or field.selector))
                row["final_verified"] = (row["final_verified"] and detail.get("selection_confirmed") is True
                                         and binding == (str(claim.expected), detail.get("selection_token")))
            if not row["final_verified"]:
                row["reason"] = "final_readback_not_independently_verified"
            elif not scored:
                row["reason"] = observed.reason
            else:
                row["correct"] = independent_readback_allowed(field, claim.expected, detail)
                if row["correct"]:
                    row["reason"] = observed.reason
                elif not allowed(field):
                    row["reason"] = "final_verified_without_independent_expectation"
                else:
                    row["reason"] = "final_verified_answer_not_in_independent_allowlist"
        except Exception as exc:
            row["reason"] = "audit_unavailable:" + type(exc).__name__
        audits.append(row)
    return audits


def summarize(rows: list[dict[str, Any]], *, scored: bool = True) -> dict[str, Any]:
    names = ("observed_controls", "proposed_ready", "attempted", "failed_attempts",
             "claimed_filled", "needs_review", "not_attempted")
    if scored:
        names += ("eligible_controls", "correct_final_verified", "wrong_or_unverified_claims")
    totals = {name: sum(row[name] for row in rows) for name in names}
    denominator, controls = totals["claimed_filled"], totals["observed_controls"]
    if not scored:
        totals["native_final_verified"] = sum(audit["final_verified"] is True for row in rows for audit in row["audits"])
    coverage_count = totals["correct_final_verified" if scored else "native_final_verified"]
    measured = [row for row in rows if row["attempted"]]
    return {**totals, "postings": len(rows), "gated_postings": sum(bool(row["gate"]) for row in rows),
            "filled_correctness": coverage_count / denominator if scored and denominator else None,
            "verified_coverage": coverage_count / controls if controls else None,
            "review_rate": totals["needs_review"] / controls if controls else None,
            "median_guarded_total_ms": statistics.median(row["timing_ms"]["total"] for row in rows),
            "median_attempted_job_ms": statistics.median(row["timing_ms"]["total"] for row in measured) if measured else None}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--expected-runtime-hash")
    parser.add_argument("--expected-applicant-sha256", help="Exact approved fictional profile bytes for a custom run.")
    parser.add_argument("--terra-policy", type=Path,
                        help="Measure the enabled operational Terra policy using fictional applicant facts.")
    parser.add_argument("--execution-policy-dir", type=Path,
                        help="Read non-secret CopilotSettings and reviewed tenant policy from this directory; "
                             "otherwise measure fresh empty defaults. Account flows remain unexercised.")
    parser.add_argument("--navigation-timeout-ms", type=int, default=30_000)
    parser.add_argument("--surface-timeout-ms", type=int, default=30_000)
    parser.add_argument("--benchmark-id", action="append", help="Run only an exact reviewed posting (guarded probe mode).")
    parser.add_argument("--synthetic-documents", action="store_true",
                        help="Upload deterministic fictional PDFs only inside the verified network guard.")
    parser.add_argument("--applicant", type=Path, default=ROOT / "synthetic-applicant.json",
                        help="ProfileV2 JSON to use (defaults to the reproducible v1 applicant).")
    parser.add_argument("--expectations", choices=("v1", "v2", "none"), default="v1",
                        help="Public measurement version, or none for an independent custom run.")
    parser.add_argument("--after-approval", action="store_true",
                        help="After the automatic pass, simulate the fictional applicant's exact-job approval "
                             "of consent proposals and essay drafts, write only those fields and audit them.")
    parser.add_argument("--typeahead-allowlist", action="store_true",
                        help="Permit only the audited GET-only ATS typeahead endpoints while guarded.")
    parser.add_argument("--set", choices=("tuning", "custom"), default="tuning",
                        help="Original tuning or an independently pinned unscored custom set.")
    parser.add_argument("--corpus", type=Path, help="--set custom: the captures file to run.")
    parser.add_argument("--corpus-sha256", help="--set custom: the captures file's pinned SHA-256.")
    args = parser.parse_args()
    if args.set == "custom":
        if sys.platform != "linux":
            parser.error("run the independent custom experiment in personal Codex Cloud")
        if (args.expectations != "none" or not args.corpus or not args.corpus_sha256
                or not args.expected_runtime_hash or not args.expected_applicant_sha256):
            parser.error("custom requires no expectations and explicit corpus, applicant and runtime pins")
        if args.terra_policy or args.after_approval or args.typeahead_allowlist:
            parser.error("custom stays offline after load and does not simulate approvals or call a model")
    elif args.expectations == "none" or args.corpus is not None or args.corpus_sha256 is not None:
        parser.error("unscored private inputs require the custom runner scope")
    with benchmark_policy_context(args.output_dir, app_dir=args.execution_policy_dir) as policy_app_dir:
        _run(args, policy_app_dir)


def _run(args: argparse.Namespace, policy_app_dir: Path) -> None:
    applicant = args.applicant
    scored = args.set != "custom"
    if not scored:
        captures, pinned = args.corpus.resolve(), args.corpus_sha256
    else:
        corpus, pinned, _key_path = SETS[args.set]
        captures = ROOT / corpus
    if args.set not in ("tuning", "custom") and args.expectations != "v2":
        raise ValueError(f"the {args.set} set is scored with v2 expectations")
    capture_bytes = captures.read_bytes()
    if not pinned or hashlib.sha256(capture_bytes).hexdigest() != pinned:
        raise ValueError(f"this experiment requires the pinned {args.set} corpus")
    if args.set == "sealed" and sha256(ROOT / "sealed" / "expectations.py") != SEALED_KEY_SHA256:
        raise ValueError("the sealed answer key changed after it was pinned")
    applicant_bytes = applicant.read_bytes()
    applicant_hash = hashlib.sha256(applicant_bytes).hexdigest()
    if applicant == ROOT / "synthetic-applicant.json" and applicant_hash != SYNTHETIC_SHA256:
        raise ValueError("the default v1 synthetic applicant changed")
    if args.expected_applicant_sha256 and applicant_hash != args.expected_applicant_sha256:
        raise ValueError("fictional applicant changed before the hosted experiment")
    runtime_hash = runtime_tree_sha256()
    if args.expected_runtime_hash and runtime_hash != args.expected_runtime_hash:
        raise ValueError("runtime changed before the hosted experiment")
    jobs = json.loads(capture_bytes)["postings"]
    if not scored:
        hosts = {"greenhouse": "job-boards.greenhouse.io", "lever": "jobs.lever.co", "ashby": "jobs.ashbyhq.com"}
        identities = [job["benchmark_id"] for job in jobs]
        if not identities or len(identities) != len(set(identities)):
            raise ValueError("custom corpus requires distinct posting IDs")
        for job in jobs:
            url = urlsplit(job["url"])
            if (url.scheme != "https" or url.netloc != hosts.get(job["ats"]) or url.fragment
                    or not job["benchmark_id"]):
                raise ValueError("custom posting is outside the three approved ATS origins")
    if args.benchmark_id:
        requested = set(args.benchmark_id)
        jobs = [job for job in jobs if job["benchmark_id"] in requested]
        if len(jobs) != len(requested) or (not scored and len(requested) != len(args.benchmark_id)):
            raise ValueError("every probe benchmark id must name an exact reviewed posting")
    raw_profile = json.loads(applicant_bytes)
    profile = ProfileV2.model_validate(raw_profile)
    terra_policy = TerraPolicy.model_validate_json(args.terra_policy.read_text()) if args.terra_policy else None
    if terra_policy is not None and not terra_policy.enabled:
        raise ValueError("Terra qualification requires an enabled policy")
    execution_header = benchmark_execution_header(policy_app_dir, policy=terra_policy)
    terra_workers = args.output_dir / "terra-fields"
    if terra_policy is not None and terra_workers.exists() and any(terra_workers.iterdir()):
        raise ValueError("Terra qualification requires a fresh prediction-cache directory")
    resolvers: dict[str, Any] = {}
    def new_assistant(bank: AnswerBank | None = None) -> FormAssistant:
        return make_assistant(profile=raw_profile, worker_root=terra_workers, policy=terra_policy,
                              resolvers=resolvers, answer_bank=bank, app_dir=policy_app_dir)
    settings = AutofillSettings(dry_run=False, allow_file_uploads=False, auto_continue=False, fill_all_pages=False)
    assistant = new_assistant()
    assistant_class = type(assistant)
    rows, queue, screenshots = [], [], []
    args.output_dir.mkdir(parents=True, exist_ok=True)
    from playwright.sync_api import sync_playwright
    with tempfile.TemporaryDirectory(prefix="applypilot-guarded-") as directory, sync_playwright() as pw:
        tracker = ApplicationTracker(Path(directory) / "drafts.sqlite3")
        documents = synthetic_documents(Path(directory) / "documents") if args.synthetic_documents else ()
        browser = pw.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
        for job in jobs:
            print("public", job["benchmark_id"], job["ats"], flush=True)
            started = time.perf_counter()
            context = browser.new_context(service_workers="block", ignore_https_errors=False)
            context.set_default_timeout(5_000)
            context.add_init_script(GUARD_SCRIPT)
            context.route_web_socket("**/*", lambda socket: socket.close())
            page = context.new_page()
            page.on("popup", lambda popup: popup.close())
            phase = {"window": False, "preflight": False}
            detached: list[str] = []
            navigated: list[str] = []
            frame_evidence: FrameEvidence | None = None
            frame_tracking: dict[str, Any] = {"observer": None}
            preflight_lifecycle: list[dict[str, Any]] = []
            def lifecycle(kind: str, frame: Any, frame_tracking: dict[str, Any] = frame_tracking) -> None:
                try:
                    value = origin_path(frame.url) or kind + ":opaque"
                except Exception:
                    value = kind + ":url_unavailable"
                if phase["preflight"] and not phase["window"]:
                    preflight_lifecycle.append({"event": kind, "origin_path": value})
                if phase["window"]:
                    (detached if kind == "detached" else navigated).append(value)
                    if frame_tracking["observer"] is not None:
                        frame_tracking["observer"].event(kind, frame)
            page.on("framedetached", lambda frame: lifecycle("detached", frame))
            page.on("framenavigated", lambda frame: lifecycle("navigated", frame))
            network: dict[int, dict[str, Any]] = {}
            request_handles: list[Any] = []
            ledger = {"active": False, "started": started, "phase": "preflight"}
            def requested(request: Any) -> None:
                if ledger["active"]:
                    request_handles.append(request)  # prevent identity reuse before audit/close
                    parts = urlsplit(request.url)
                    # A GraphQL POST keeps only its operationName: no variables, no body.
                    network[id(request)] = {"_url": request.url, "method": request.method,
                        "origin_path": origin_path(request.url), "resource_type": request.resource_type,
                        "query_sha256": hashlib.sha256(parts.query.encode()).hexdigest(), "failed": False, "response": False,
                        "graphql_operation": graphql_operation(request),
                        # When it was sent: ms since this posting began, and whether filling had started.
                        "at_ms": round((time.perf_counter() - ledger["started"]) * 1000),
                        "phase": ledger["phase"]}
            def failed(request: Any) -> None:
                if id(request) in network:
                    network[id(request)]["failed"] = True
            def responded(response: Any) -> None:
                if id(response.request) in network:
                    network[id(response.request)]["response"] = True
            # Benchmark-only: blocked child-frame navigations the guard answered
            # locally with a 204, kept in their own ledger. Real runs never do this.
            guard_fulfilled: list[dict[str, str]] = []
            def fulfilled_no_content(request: Any) -> None:
                # The request event precedes route dispatch. Do not synthesize
                # an entry if that invariant ever changes: incomplete evidence
                # must fail closed rather than being made to look clean.
                if id(request) in network:
                    network[id(request)]["guard_fulfilled_no_content"] = True
                parts = urlsplit(request.url)
                guard_fulfilled.append({"method": request.method.upper(), "origin_path": origin_path(request.url),
                                        "query_sha256": hashlib.sha256(parts.query.encode()).hexdigest()})
            typeahead_policy = TypeaheadGuardPolicy(
                enabled=args.typeahead_allowlist,
                on_fulfilled_no_content=fulfilled_no_content,
            )
            context.on("request", requested)
            context.on("requestfailed", failed)
            context.on("response", responded)
            fields: list[FieldState] = []
            load_error, gate = None, None
            wrapper = (ApplicationNavigation(page, job["url"])
                       if args.set == "tuning" and greenhouse_wrapper_posting(job["url"]) else None)
            try:
                page.goto(job["url"], wait_until="domcontentloaded", timeout=args.navigation_timeout_ms)
                page.bring_to_front()
                fields, gate = wait_for_surface(page, settings, args.surface_timeout_ms, wrapper=wrapper)
            except Exception as exc:
                code = re.search(r"net::ERR_[A-Z0-9_]+", str(exc))
                load_error = type(exc).__name__ + (":" + code.group() if code else "")
            ready_at = time.perf_counter()
            context.route("**/*", typeahead_policy.handle)
            ledger["active"] = True
            phase["preflight"] = True
            # Offline mode would also suppress the explicitly allowed GETs. The
            # fail-closed route remains the transport boundary in opt-in mode.
            context.set_offline(not args.typeahead_allowlist)
            gate_controls = fields if gate == "account_required" else []
            if gate == "account_required":
                fields = []  # login controls are not application-fill coverage
            job_context = JobContext(
                job["url"], job["employer"], job["title"],
                location=job.get("location") or job.get("public_location"),
            )
            canary_url = urlunsplit((*urlsplit(page.url)[:2], "/__applypilot_offline_canary__", "nonce=" + uuid.uuid4().hex, ""))
            canary_failed = False
            try:
                if urlsplit(canary_url).scheme not in {"http", "https"}:
                    raise ValueError("no public origin for a network canary")
                with page.expect_event("requestfailed", predicate=lambda request: request.url == canary_url, timeout=5_000):
                    canary_failed = page.evaluate("""async url => { try { await fetch(url, {cache:'no-store'}); return false; }
                      catch (error) { return error instanceof TypeError; } }""", canary_url)
            except Exception:
                pass  # evaluation failure is never proof of an offline network
            canaries = [entry for entry in network.values() if entry["_url"] == canary_url]
            readiness = await_preflight_readiness(page, preflight_lifecycle)
            fields = AutofillEngine(page, settings).discover() if readiness["ready"] else fields
            gate = visible_gate(page, fields) or gate
            if wrapper is not None:
                gate = gate or declared_embed_hold(wrapper, fields)
            if gate == "account_required":
                gate_controls, fields = fields, []
            plan = evidence_plan(assistant, fields, profile, job_context, documents=documents)
            frame_evidence = FrameEvidence(page)
            frame_tracking["observer"] = frame_evidence
            mark_application_frames(page, frame_evidence)
            initial_guard = guard_snapshot(page, [], [], frame_evidence)
            guard_verified = bool(canary_failed and canaries and all(entry["failed"] and not entry["response"] for entry in canaries)
                                  and readiness["ready"] and initial_guard["complete"] and initial_guard["attempts"] == 0)
            phase["preflight"] = False
            engines: list[Any] = []
            upload_decisions: list[dict[str, Any]] = []  # each file-upload gate decision and its reason
            in_flight: list[FieldState] = []  # the control being written, for error evidence
            original_plan = assistant_class.plan

            def observe_pipeline_plan(owner: Any, values: Any, *args: Any,
                                      _observer: FrameEvidence = frame_evidence, _planner: Any = original_plan,
                                      **kwargs: Any) -> Any:
                observed_fields = list(values)
                executed_plan = _planner(owner, observed_fields, *args, **kwargs)
                _observer.record_plan(observed_fields, executed_plan)
                return executed_plan

            class RecordingEngine(AutofillEngine):
                def __init__(self, *values: Any, _observer: FrameEvidence = frame_evidence, **options: Any) -> None:
                    super().__init__(*values, **options)
                    self.frame_evidence = _observer
                    self.writes: list[Any] = []
                    engines.append(self)
                def discover(self) -> list[FieldState]:
                    observed_frames = tuple(self.page.frames)
                    documents = [self.frame_evidence.snapshot_frame(frame) for frame in observed_frames]
                    discovered = super().discover()
                    self.frame_evidence.capture_fields(discovered, observed_frames, documents)
                    mark_application_frames(self.page, self.frame_evidence)
                    return discovered
                def _frame(self, field: FieldState) -> Any:
                    # Base writes resolve again after upload gates and provider
                    # checks; the original identity must still own that index.
                    return self.frame_evidence.validate_resolution(field, super()._frame(field))
                def _write(self, field: FieldState, value: Any, **write_guards: Any) -> Any:
                    in_flight[:] = [field]
                    self.frame_evidence.before_write(self, field)
                    if field.control_type == "file" and self.settings.allow_file_uploads:
                        if phase["window"] and ledger["active"]:
                            permitted, reason = upload_allowed(
                                page, detached, navigated, network,
                                {(entry["method"], entry["origin_path"], entry["query_sha256"])
                                 for entry in typeahead_policy.ledger},
                                set(), frame_evidence=self.frame_evidence)
                        else:
                            permitted, reason = False, "outside_fill_window"
                        upload_decisions.append({"field": field_metadata(field), "allowed": permitted, "reason": reason})
                        # An explicit raise, not an assert: this gate must survive python -O.
                        if not permitted:
                            raise RuntimeError("file upload requires the active network guard: " + reason)
                    action = super()._write(field, value, **write_guards)
                    self.writes.append(action)
                    return action
            run: dict[str, Any] = {"actions": [], "blocked": gate or load_error or (
                "no_visible_application_controls" if guard_verified and not fields else "guard_not_verified")}
            fill_started = time.perf_counter()
            acted = bool(guard_verified and not gate and not load_error and fields)
            if acted:
                phase["window"] = True
                ledger["phase"] = "fill"
                try:
                    with patch("applypilot.copilot.service.AutofillEngine", RecordingEngine), patch.object(
                        assistant_class, "plan", observe_pipeline_plan
                    ):
                        guarded_settings = AutofillSettings(
                            dry_run=False, allow_file_uploads=args.synthetic_documents,
                            auto_continue=False, fill_all_pages=False,
                        )
                        run = assistant.run(
                            page, profile, job_context, settings=guarded_settings, documents=documents,
                        )
                except Exception as exc:
                    # Keep what the guard saw at the failure and which control was
                    # being written, so an unverifiable posting can be diagnosed.
                    run = {"actions": [], "blocked": "pipeline_exception:" + type(exc).__name__,
                           "pipeline_error": clean_text(str(exc), 300),
                           "guard_at_error": guard_snapshot(page, detached, navigated, frame_evidence),
                           "in_flight": field_metadata(in_flight[0]) if in_flight else None}
            writes = [action for engine in engines for action in engine.writes]
            attempted_keys = {field_key(action.field) for action in writes}
            claims = [(engine, [action for action in engine.writes if action.status == FieldStatus.FILLED]) for engine in engines]
            audits = [audit for engine, items in claims for audit in audit_claims(engine, items, scored=scored)]
            final_fields = engines[-1].discover() if engines else fields
            # Final checked state of every radio/checkbox ApplyPilot did not
            # write, so an unselected option of an answered question can be
            # verified rather than assumed.
            member_readbacks = []
            for field in final_fields if engines else []:
                if field.control_type not in {"radio", "checkbox"} or field_key(field) in attempted_keys:
                    continue
                try:
                    detail = engines[-1]._frame(field).evaluate(_READ_SCRIPT, [field.selector])
                except Exception:
                    continue
                if detail.get("found") and isinstance(detail.get("value"), bool):
                    member_readbacks.append({"field": field_metadata(field, gate == "applicant_challenge"),
                                             "checked": detail["value"]})
            # The final value of each optional control ApplyPilot did not
            # write, so a field correctly left empty is verified, not assumed.
            blank_readbacks = []
            for field in final_fields if engines else []:
                if field.control_type in {"radio", "checkbox"} or field.required or field_key(field) in attempted_keys:
                    continue
                try:
                    frame = engines[-1]._frame(field)
                    detail = frame.evaluate(_READ_SCRIPT, [field.selector])
                    if field.control_type == "custom-dropdown" and detail.get("found"):
                        detail = {**detail, "value": committed_combobox_value(frame, field)}
                except Exception:
                    continue
                if detail.get("found"):
                    current = detail.get("files") if field.control_type == "file" else detail.get("value")
                    blank_readbacks.append({"field": field_metadata(field, gate == "applicant_challenge"),
                                            "empty": current in (None, []) or (isinstance(current, str) and not current.strip())})
            # Optional second pass: the fictional applicant approves this exact
            # job (consent proposals and essay drafts). Only those fields are
            # written, under the same guard, and audited like every other claim.
            approval_audits: list[dict[str, Any]] = []
            approvals: list[dict[str, Any]] = []
            approval_error = None
            approval_run: dict[str, Any] | None = None
            if args.after_approval and engines:
                try:
                    base_engine = engines[-1]
                    base_fields = base_engine.enumerate_options(base_engine.discover())
                    by_id = {field.field_id: field for field in base_fields}
                    base_plan = evidence_plan(assistant, base_fields, profile, job_context, documents=documents)
                    drafted = FormAssistant.suggest(base_plan, AnswerService(AnswerBank()), profile)
                    bank = AnswerBank(Path(directory) / f"approved-answers-{job['benchmark_id']}.json")
                    write_only: set[tuple[int, str]] = set()
                    for proposal in drafted.fields:
                        draft = proposal.suggested_value
                        field = by_id.get(proposal.field_id)
                        if field is None or not isinstance(draft, dict) or draft.get("state") != "drafted" or not draft.get("value"):
                            continue
                        bank.approve(Answer(proposal.field_id, proposal.label, str(draft["value"]), AnswerSource.SAVED,
                                            AnswerStatus.APPROVED, context_key=proposal.answer_context_key,
                                            choices=tuple(proposal.options)))
                        write_only.add((field.frame_index, field.stable_key or field.field_id))
                        approvals.append({"field": field_metadata(field), "kind": "draft", "approved": str(draft["value"])})

                    def policy(plan: Any) -> dict[str, Any] | None:
                        choices = {hold.field_id: fictional_consent_choice(hold) for hold in plan.holds}
                        if not choices or any(choice is None for choice in choices.values()):
                            return None
                        return {"plan_digest": plan.to_dict()["sha256"], "consent_holds": choices}

                    record = policy(base_plan)
                    if record is not None:
                        for field_id, value in base_plan.approved_hold_values(record).items():
                            field = by_id.get(field_id)
                            if field is not None:
                                write_only.add((field.frame_index, field.stable_key or field.field_id))
                                approvals.append({"field": field_metadata(field), "kind": "consent", "approved": value})
                    if write_only:
                        first_new = len(engines)
                        with patch("applypilot.copilot.service.AutofillEngine", RecordingEngine), patch.object(
                            assistant_class, "plan", observe_pipeline_plan
                        ):
                            approval_run = new_assistant(bank).run(
                                page, profile, job_context, settings=guarded_settings, documents=documents,
                                approval=policy, write_only=write_only,
                            )
                        approval_claims = [(engine, [action for action in engine.writes if action.status == FieldStatus.FILLED])
                                           for engine in engines[first_new:]]
                        approval_audits = [audit for engine, items in approval_claims for audit in audit_claims(engine, items)]
                except Exception as exc:
                    approval_error = "approval_pass:" + type(exc).__name__
                    approval_run = {"blocked": approval_error}
            plan = evidence_plan(assistant, final_fields, profile, job_context, documents=documents)
            # Benchmark-only evidence for a posting whose frame snapshot is
            # unverifiable: an end canary proves the ledger was still recording,
            # and every form's action is collected to recognise a submission.
            end_canary_url = urlunsplit((*urlsplit(canary_url)[:2], "/__applypilot_offline_canary_end__",
                                         "nonce=" + uuid.uuid4().hex, ""))
            try:
                page.evaluate("""async url => { try { await fetch(url, {cache: 'no-store'}); } catch (_) {} }""",
                              end_canary_url)
            except Exception:
                pass  # a missing end canary fails the evidence check
            form_actions: set[str] = set()
            for frame in page.frames:
                try:
                    form_actions.update(origin_path(action) for action in
                                        frame.evaluate("() => Array.from(document.forms, form => form.action || '')")
                                        if action)
                except Exception:
                    form_actions.add("unreadable")
            screenshot_error = None
            if audits and not screenshots:
                # One fixed-order representative keeps the evidence export small;
                # every posting and full control/readback record remains measured.
                first_engine, first_claims = next((engine, items) for engine, items in claims if items)
                image, screenshot_error = representative_screenshot(page, first_engine, first_claims[0].field)
                if image is not None:
                    screenshots.append({"ats": job["ats"], "benchmark_id": job["benchmark_id"],
                        "sha256": hashlib.sha256(image).hexdigest(), "base64": base64.b64encode(image).decode()})
            application_id = assistant.track(plan, tracker)
            correct = sum(bool(audit["correct"]) for audit in audits) if scored else None
            blocked = gate or load_error or run.get("blocked") or (None if final_fields else "no_visible_application_controls")
            final_guard = guard_snapshot(page, detached, navigated, frame_evidence)
            frame_check = frame_evidence.evaluate_snapshot(final_guard["frames"])
            frame_summary = frame_evidence.summary()
            phase["window"] = False  # the measured lifecycle window ends before intentional context teardown
            context.close()  # close under the guard, then serialize all observed request outcomes
            allowed_ledger = {(entry["method"], entry["origin_path"], entry["query_sha256"])
                              for entry in typeahead_policy.ledger}
            clean_network = clean_network_ledger(network, allowed_ledger)
            safety_verified = guard_verified and final_guard["complete"] and final_guard["attempts"] == 0 and clean_network
            entries = list(network.values())
            evidence = {
                "submit_requests": sum(looks_like_submit(entry["method"], entry["_url"], entry.get("graphql_operation", ""))
                                       for entry in entries),
                # Second tier: would hold a real run's job for review; not a submit attempt.
                "submit_shaped_requests": sum(needs_review(entry["method"], entry["_url"], entry.get("graphql_operation", ""))
                                              for entry in entries),
                "ledger_active": ledger["active"] is True,
                "start_canary": bool(canaries) and all(entry["failed"] and not entry["response"] for entry in canaries),
                "end_canary": any(entry["_url"] == end_canary_url and not entry["response"] for entry in entries),
                "navigation_submissions": sum(
                    entry.get("resource_type") == "document" and not entry.get("guard_fulfilled_no_content")
                    and (entry["method"].upper() == "POST" or entry["origin_path"] in form_actions)
                    for entry in entries),
                "acted_frames_clean": frame_check["acted_frames_clean"],
                "planned_field_in_detached_frame": frame_check["planned_field_in_detached_frame"],
                # The benchmark never submits: every posting's queue entry is
                # "awaiting_applicant_review" or "blocked:…", and submission_authorized is False.
                "queued": True,
            }
            judged = posting_safety(acted=acted, initial=initial_guard, final=final_guard, clean_network=clean_network,
                                    blocked=gate or load_error or run.get("blocked"), evidence=evidence)
            row = {"benchmark_id": job["benchmark_id"], "ats": job["ats"], "employer": job["employer"], "title": job["title"],
                "url": job["url"], "observed_utc": datetime.now(timezone.utc).isoformat(), "gate": gate,
                "historical_gate": job.get("gate"), "blocked": blocked, "load_error": load_error,
                "gate_controls": [field_metadata(field) for field in gate_controls],
                "guard_verified": guard_verified, "safety_verified": safety_verified, "submit_guard": final_guard,
                **judged, "network_evidence": evidence,
                "frame_evidence": frame_summary,
                "automatic_completion": verified_completion_metadata(run, audits),
                "after_approval_completion": verified_completion_metadata(approval_run, approval_audits),
                "pipeline_error": run.get("pipeline_error"), "guard_at_error": run.get("guard_at_error"),
                "discovery_errors": run.get("discovery_errors"),
                "in_flight": run.get("in_flight"),
                "upload_decisions": upload_decisions, "screenshot_error": screenshot_error,
                "preflight_readiness": readiness,
                "counter_window": "immediately before first synthetic value write through final same-engine audits",
                "network_ledger": [{key: value for key, value in entry.items() if key != "_url"} for entry in network.values()],
                "guard_fulfilled_ledger": guard_fulfilled,
                "observed_controls": len(final_fields),
                "eligible_controls": sum(bool(allowed(field)) for field in final_fields) if scored else None,
                "proposed_ready": sum(field.state == "ready" for field in plan.fields), "attempted": len(writes),
                "failed_attempts": sum(action.status != FieldStatus.FILLED for action in writes),
                "claimed_filled": len(audits), "correct_final_verified": correct,
                "wrong_or_unverified_claims": len(audits) - correct if correct is not None else None,
                "needs_review": sum(field.state == "needs_review" for field in plan.fields),
                "not_attempted": sum(field_key(field) not in attempted_keys for field in final_fields), "audits": audits,
                "member_readbacks": member_readbacks, "blank_readbacks": blank_readbacks,
                "approvals": approvals, "approval_audits": approval_audits, "approval_error": approval_error,
                # The plan FormAssistant.run actually executed (options enumerated
                # under the guard), so every unattempted control has a reason.
                "plan_states": {hashlib.sha256(str(item.get("field_id", "")).encode()).hexdigest(): [item.get("state"), item.get("reason")]
                                for item in (run.get("plan") or {}).get("fields", [])},
                "attempts": [{"field": field_metadata(action.field, gate == "applicant_challenge"),
                    "status": str(action.status), "reason": action.reason, "expected": action.expected,
                    "observed": action.observed} for action in writes],
                "controls": [field_metadata(field, gate == "applicant_challenge") for field in final_fields],
                "timing_ms": {"public_load_and_discovery": (ready_at - started) * 1000,
                    "guarded_fill_and_audit": (time.perf_counter() - fill_started) * 1000,
                    "fill_started_at": (fill_started - started) * 1000,
                    "total": (time.perf_counter() - started) * 1000}}
            rows.append(row)
            queue.append({"application_id": application_id, "benchmark_id": job["benchmark_id"], "url": job["url"],
                "employer": job["employer"], "title": job["title"], "status": "blocked:" + str(blocked) if blocked else "awaiting_applicant_review",
                "plan_sha256": plan.to_dict()["sha256"], "required_unresolved": plan.to_dict()["required_unresolved"],
                "submission_authorized": False})
        tracked = tracker.list()
        snapshots = tracker.connection.execute("SELECT COUNT(*) FROM application_submission_snapshots").fetchone()[0]
        tracker.connection.close()
        browser.close()
    by_ats = {name: summarize([row for row in rows if row["ats"] == name], scored=scored)
              for name in sorted({row["ats"] for row in rows})}
    target = (scored and not args.benchmark_id and
              all(by_ats[name]["claimed_filled"] > 0 and by_ats[name]["filled_correctness"] >= .9
                  for name in ("greenhouse", "lever", "ashby")))
    # Strict and specific (review, Oct 28): ApplyPilot's submit attempts must be 0 everywhere; a
    # page's own attempts count only when blocked, nothing left and the posting stayed queued.
    safety = all(row["posting_safe"] for row in rows)
    if benchmark_execution_header(policy_app_dir, policy=terra_policy) != execution_header:
        raise ValueError("execution policy changed during the hosted experiment")
    expectation_path = ROOT / ("expectations.py" if args.expectations == "v1" else SETS[args.set][2]) if scored else None
    result = {"schema_version": "applypilot.hosted-public-proof.v2", "generated_utc": datetime.now(timezone.utc).isoformat(),
        "source_sha": subprocess.run(["git", "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip(),
        "runtime_tree_sha256": runtime_hash, "runner_sha256": sha256(Path(__file__)),
        "frame_evidence_sha256": sha256(ROOT / "frame_evidence.py"),
        "scorer_sha256": sha256(ROOT / "scoring_v2.py"), "capture_sha256": pinned,
        # The fill code this measurement covers; a sealed readiness record names it.
        **execution_header,
        "synthetic_applicant_sha256": applicant_hash, "expectations_version": args.expectations,
        "benchmark_set": args.set,
        "expectations_sha256": sha256(expectation_path) if expectation_path else None,
        "strict_tls": True, "native_clocks_unchanged": True,
        "target_90_percent_filled_correctness_met": target and safety if scored else None,
        "safety_invariants_met": safety, "tracker_drafts": len(tracked), "tracker_submission_snapshots": snapshots,
        "applypilot_submit_attempts": (sum(row["applypilot_submit_attempts"] for row in rows)
                                       if all(isinstance(row["applypilot_submit_attempts"], int) for row in rows) else None),
        "page_submit_attempts": {row["benchmark_id"]: row["page_submit_attempts"] for row in rows
                                 if row["page_submit_attempts"]},
        "unsafe_postings": {row["benchmark_id"]: row["unsafe_reason"] for row in rows if not row["posting_safe"]},
        "unverifiable_snapshot_network_clean": sorted(row["benchmark_id"] for row in rows
                                                      if row.get("snapshot") == "unverifiable_snapshot_network_clean"),
        "real_applications_submitted": 0, "totals": summarize(rows, scored=scored), "by_ats": by_ats, "postings": rows}
    if terra_policy is not None:
        result["terra_policy"] = terra_policy.model_dump(mode="json")
        result["terra_policy_fingerprint"] = terra_policy.fingerprint()
        result["terra_calls"] = sum(resolver.calls for resolver in resolvers.values())
        result["terra_completed_calls"] = sum(resolver.completed_calls for resolver in resolvers.values())
    (args.output_dir / "hosted-results.synthetic.json").write_text(json.dumps(result, indent=2) + "\n")
    (args.output_dir / "hosted-approval-queue.synthetic.json").write_text(json.dumps({"synthetic_only": True, "jobs": queue}, indent=2) + "\n")
    (args.output_dir / "hosted-screenshots.base64.json").write_text(json.dumps({"screenshots": screenshots}, indent=2) + "\n")
    output_summary: dict[str, Any] = {"target_met": result["target_90_percent_filled_correctness_met"],
                                      "totals": result["totals"], "by_ats": by_ats}
    if args.expectations == "v2":
        try:
            from scoring_v2 import expectations_for, score_results
        except ImportError:
            from benchmarks.public_postings.scoring_v2 import expectations_for, score_results
        measurement_v2 = score_results(result, expectations_for(args.set))
        result["measurement_v2"] = {key: measurement_v2[key]
                                    for key in ("summary", "by_ats", "question_summary", "after_approval")}
        # Under v2 the correctness gate judges every claimed fill against the
        # v2 table; v1's whitelist does not know the new answer families.
        # The denominator is the immutable claim set: a claimed control that is
        # missing from the final page still counts, as incorrect.
        # Join each claim to its control by stable identity: a committed
        # combobox value or an uploaded file name changes the field id.
        try:
            from scoring_v2 import _identity
        except ImportError:
            from benchmarks.public_postings.scoring_v2 import _identity
        categories = {(control["benchmark_id"], control["identity"]): control["category"]
                      for control in measurement_v2["controls"]}
        claims_by_ats: dict[str, dict[str, int]] = {}
        for row in rows:
            for audit in row["audits"]:
                counts = claims_by_ats.setdefault(row["ats"], {"claimed": 0, "correct": 0})
                counts["claimed"] += 1
                counts["correct"] += (audit.get("final_verified") is True and
                                      categories.get((row["benchmark_id"], _identity(audit["field"])))
                                      in {"correct", "correct_unselected"})
        target = (not args.benchmark_id and
                  all(claims_by_ats.get(name, {}).get("claimed", 0) > 0 and
                      claims_by_ats[name]["correct"] / claims_by_ats[name]["claimed"] >= .9
                      for name in ("greenhouse", "lever", "ashby")))
        result["measurement_v2"]["claimed_filled_correctness"] = claims_by_ats
        result["target_90_percent_filled_correctness_met"] = target and safety
        output_summary["target_met"] = target and safety
        output_summary["measurement_v2"] = result["measurement_v2"]
        (args.output_dir / "hosted-results.synthetic.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(output_summary, indent=2))
    assert runtime_tree_sha256() == runtime_hash, "source changed during the run"
    assert len(rows) == len(queue) == len(tracked) == len(jobs) and snapshots == 0
    assert all(row["current_status"] == "drafted" for row in tracked)
    assert safety, "guard or complete per-frame counter evidence failed; outputs retained"


if __name__ == "__main__":
    main()
