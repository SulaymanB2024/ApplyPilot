# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Read-only, digest-bound review queue rendering.

This module deliberately has no mutation or approval API.  It only combines
the current saved plans with drafted tracker records and renders review data.
"""
from __future__ import annotations

import html
import json
import os
import shlex
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Mapping
from urllib.parse import urlsplit

from applypilot.aggregation.timing import Deadline, DeadlineKind
from applypilot.identity import canonical_posting_url


def _deadline(value: object) -> Deadline:
    if isinstance(value, Mapping):
        try:
            return Deadline.from_dict(value)
        except (ValueError, TypeError, KeyError):
            return Deadline()
    if isinstance(value, str) and value.strip():
        # Legacy strings retain unknown certainty; they never create a midnight
        # cutoff or silently expire a job.
        try:
            return Deadline.from_metadata({"deadline_kind": "DATE" if len(value) == 10 else "INSTANT", "deadline_value": value})
        except (ValueError, KeyError):
            pass
    return Deadline()


def _first_deadline(row: Mapping[str, Any], plan: Mapping[str, Any]) -> Deadline:
    metadata = row.get("metadata") if isinstance(row.get("metadata"), Mapping) else {}
    job = plan.get("job") if isinstance(plan.get("job"), Mapping) else {}
    # A corrected canonical unknown deadline must not resurrect an old date
    # from a saved proposal. Presence, including UNKNOWN, is authoritative.
    for source in (row, metadata):
        if "deadline" in source:
            return _deadline(source["deadline"])
    for source in (row, metadata, plan, job):
        for key in ("deadline", "application_deadline", "closes_at", "close_date"):
            parsed = _deadline(source.get(key))
            if parsed.kind is not DeadlineKind.UNKNOWN:
                return parsed
    return Deadline()


def _ats(plan: Mapping[str, Any], url: str) -> str:
    recipe = str(plan.get("recipe") or "").strip()
    if recipe:
        return recipe.replace("_", " ").replace("-", " ").title()
    host = urlsplit(url).hostname or ""
    for needle, name in (
        ("greenhouse", "Greenhouse"), ("lever.co", "Lever"),
        ("ashbyhq", "Ashby"), ("myworkdayjobs", "Workday"),
        ("smartrecruiters", "SmartRecruiters"),
    ):
        if needle in host.casefold():
            return name
    return "Unknown"


def _labels(fields: list[Mapping[str, Any]], identifiers: Iterable[object]) -> list[str]:
    by_id = {str(field.get("field_id") or ""): str(field.get("label") or field.get("field_id") or "") for field in fields}
    return [by_id.get(str(item), str(item)) for item in identifiers]


def build_review_queue(
    rows: Iterable[Mapping[str, Any]],
    plans: Mapping[str, Mapping[str, Any]],
    tracker_records: Iterable[Mapping[str, Any]] = (),
    *,
    run_id: str,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Build deterministic pending-job data from workflow, plan, and tracker rows."""
    current = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    records = list(tracker_records)
    tracked = {canonical_posting_url(str(item["canonical_url"])): item for item in records if item.get("canonical_url")}
    by_posting = {str(item["posting_id"]): item for item in records if item.get("posting_id")}
    jobs: list[dict[str, Any]] = []
    for row in rows:
        candidate = str(row.get("candidate_id") or "")
        plan = plans.get(candidate)
        if not candidate or not plan:
            continue
        job = plan.get("job") if isinstance(plan.get("job"), Mapping) else {}
        url = str(job.get("url") or row.get("official_url") or row.get("canonical_url") or "")
        record = by_posting.get(str(row.get("posting_id") or ""), tracked.get(canonical_posting_url(url), {}))
        stage = str(row.get("stage") or record.get("stage") or record.get("workflow_stage") or "saved")
        if stage == "ats_confirmed" or record.get("has_ats_receipt"):
            continue
        if record.get("manual_status") or (record.get("current_status") not in {None, "", "drafted"} and stage == "saved"):
            continue
        closes = _first_deadline(row, plan)
        metadata = row.get("metadata") if isinstance(row.get("metadata"), Mapping) else {}
        if closes.expired(current) or metadata.get("availability") in {"closed", "withdrawn"}:
            continue
        fields = [field for field in plan.get("fields", []) if isinstance(field, Mapping)]
        states = [str(field.get("state") or "") for field in fields]
        drafted = [field for field in fields if (
            str(field.get("state")) == "drafted" or field.get("drafted_value") is not None or
            (isinstance(field.get("suggested_value"), Mapping) and
             field["suggested_value"].get("state") == "drafted")
        )]
        counts = {
            "ready": sum(state == "ready" for state in states),
            "filled": sum(state in {"filled", "correct", "correct_unselected"} for state in states),
            "needs_review": sum(state in {"needs_review", "skipped", "failed"} for state in states),
            "held": sum(state in {"held", "held_for_approval"} for state in states),
            "drafted": len(drafted),
        }
        consent_fields = [field for field in fields if str(field.get("state")) in {"held", "held_for_approval"} and (
            str(field.get("slot") or "").casefold() == "consent" or
            any(word in (str(field.get("label") or "") + " " + str(field.get("reason") or "")).casefold()
                for word in ("consent", "agree", "certify", "privacy", "attest"))
        )]
        gates = list(plan.get("gates") or [])
        account_gate = plan.get("account_gate")
        if not isinstance(account_gate, Mapping) and isinstance(plan.get("gate"), Mapping):
            account_gate = plan.get("gate")
        if not isinstance(account_gate, Mapping) and plan.get("gate") in {"sign_in", "create_account", "verify_email", "mfa"}:
            account_gate = {"gate": plan["gate"], "host": plan.get("host"),
                            "guest_option": plan.get("guest_option", False),
                            "resume_hint": plan.get("resume_hint", "")}
        if isinstance(account_gate, Mapping):
            host = str(account_gate.get("host") or "unknown host")
            guest = bool(account_gate.get("guest_option"))
            gates.append(f"account required at {host}" + ("; guest option available (open it yourself)" if guest else ""))
        elif plan.get("gate"):
            gates.append(plan["gate"])
        gates.extend(field.get("reason") for field in fields if any(
            word in str(field.get("reason") or "").casefold() for word in ("account required", "account_gate", "challenge")
        ))
        digest = str(plan.get("sha256") or "")
        command = "applypilot copilot approve " + " ".join((
            "--run-id", shlex.quote(run_id), "--candidate", shlex.quote(candidate),
            "--plan-digest", shlex.quote(digest),
        ))
        if stage in {"attempted", "unconfirmed"}:
            gates.append("reconcile_existing_attempt")
            command = "Reconcile the existing exact attempt before approval."
        jobs.append({
            "candidate_id": candidate,
            "employer": str(job.get("employer") or row.get("company") or ""),
            "role": str(job.get("title") or row.get("title") or ""),
            "ats": _ats(plan, url), "url": url,
            "deadline": asdict(closes),
            "closes": closes.label(), "stage": stage,
            "attempts": row.get("attempts") or record.get("attempts") or [],
            "plan_digest": digest, "counts": counts,
            "unresolved_required_fields": _labels(fields, plan.get("required_unresolved") or []),
            "consents": [str(field.get("label") or field.get("field_id") or "") for field in consent_fields],
            "drafted_answers": [{
                "question": str(field.get("label") or field.get("field_id") or ""),
                "answer": (field.get("suggested_value") or {}).get("value")
                if isinstance(field.get("suggested_value"), Mapping)
                else field.get("drafted_value"),
            } for field in drafted],
            "gates": list(dict.fromkeys(str(gate) for gate in gates if gate)),
            "account_gate": dict(account_gate) if isinstance(account_gate, Mapping) else None,
            "approve_command": command,
        })
    jobs.sort(key=lambda item: (Deadline.from_dict(item["deadline"]).sort_key(), item["employer"].casefold(), item["candidate_id"]))
    return {"schema_version": "applypilot.review-queue.v1", "run_id": run_id, "approval_is_per_job": True,
            "read_only": True, "jobs": jobs}


def load_review_queue(run_id: str, store: Any, tracker: Any, *, now: datetime | None = None) -> dict[str, Any]:
    """Read the current run's saved plans and drafted application records."""
    rows = store.queue(run_id) if hasattr(store, "queue") else store.shortlist(run_id, limit=100)
    plans: dict[str, Mapping[str, Any]] = {}
    root = store.source_run_dir(run_id) / "copilot"
    for row in rows:
        candidate = str(row.get("candidate_id") or "")
        path = root / f"{candidate}.plan.json"
        if path.is_file():
            plans[candidate] = json.loads(path.read_text(encoding="utf-8"))
    return build_review_queue(rows, plans, tracker.list(), run_id=run_id, now=now)


def render_html(queue: Mapping[str, Any]) -> str:
    """Render a standalone, script-free document with no actionable controls."""
    def esc(value: object) -> str:
        return html.escape(str(value), quote=True)
    cards = []
    for job in queue.get("jobs", []):
        url = str(job["url"])
        link = f'<a href="{esc(url)}">{esc(url)}</a>' if urlsplit(url).scheme in {"http", "https"} else esc(url)
        counts = job["counts"]
        def items(values: Iterable[object]) -> str:
            rendered = "".join(f"<li>{esc(value)}</li>" for value in values)
            return rendered or "<li>None</li>"
        drafts = [f'{item["question"]}: {item.get("answer") or ""}' for item in job["drafted_answers"]]
        cards.append(f'''<article><h2>{esc(job["employer"])} — {esc(job["role"])}</h2>
<p><strong>ATS:</strong> {esc(job["ats"])} · <strong>{esc(job["closes"])}</strong></p>
<p><strong>URL:</strong> {link}</p><p><strong>Plan digest:</strong> <code>{esc(job["plan_digest"])}</code></p>
<p class="counts">Planned ready {counts["ready"]} · Verified filled {counts["filled"]} · Needs review {counts["needs_review"]} · Held {counts["held"]} · Drafted {counts["drafted"]}</p>
<h3>Unresolved required fields</h3><ul>{items(job["unresolved_required_fields"])}</ul>
<h3>Held consent choices requiring explicit approval</h3><ul>{items(job["consents"])}</ul>
<h3>Drafted answers awaiting approval</h3><ul>{items(drafts)}</ul>
<h3>Gates</h3><ul>{items(job["gates"])}</ul>
<h3>Exact approval command</h3><pre><code>{esc(job["approve_command"])}</code></pre></article>''')
    empty = "<p>No pending jobs with current saved plans.</p>" if not cards else ""
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ApplyPilot review queue</title><style>body{{font:16px/1.5 system-ui,sans-serif;max-width:960px;margin:auto;padding:2rem;color:#18202a;background:#f5f7fa}}article{{background:white;border:1px solid #ccd4dd;border-radius:8px;padding:1.25rem;margin:1rem 0}}code,pre{{white-space:pre-wrap;overflow-wrap:anywhere}}.counts{{font-weight:600}}a{{color:#0645ad}}</style></head>
<body><h1>ApplyPilot review queue</h1><p>Read-only review artifact. Approval remains bound to each job and plan digest.</p>{empty}{''.join(cards)}</body></html>'''


def write_html(queue: Mapping[str, Any], destination: Path) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if destination.is_symlink():
        raise ValueError("review output must not be a symlink")
    descriptor = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    os.fchmod(descriptor, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
        handle.write(render_html(queue))
    return destination
