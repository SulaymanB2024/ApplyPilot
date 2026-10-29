# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Read-only deadline queue tests."""
from datetime import datetime, timezone

from applypilot.copilot.review_queue import build_review_queue, render_html


NOW = datetime(2026, 10, 28, 12, tzinfo=timezone.utc)


def _plan(candidate: str, deadline: str | None, employer: str = "Example") -> dict:
    return {
        "job": {"url": f"https://jobs.lever.co/example/{candidate}", "employer": employer, "title": f"Role {candidate}"},
        "recipe": "lever", "deadline": {"kind": "DATE", "value": deadline, "certainty": "confirmed"} if deadline else None, "sha256": f"digest-{candidate}",
        "required_unresolved": ["required"],
        "fields": [
            {"field_id": "name", "label": "Name", "state": "ready"},
            {"field_id": "required", "label": "Why <now>?", "state": "needs_review"},
            {"field_id": "consent", "label": "I agree & certify", "slot": "consent", "state": "held_for_approval"},
            {"field_id": "draft", "label": "Why us?", "state": "drafted", "drafted_value": "A thoughtful draft"},
        ],
    }


def test_orders_deadlines_first_and_drops_expired_jobs() -> None:
    rows = [{"candidate_id": item} for item in ("later", "none", "expired", "soon")]
    plans = {
        "later": _plan("later", "2026-11-10"), "none": _plan("none", None),
        "expired": _plan("expired", "2026-10-27"), "soon": _plan("soon", "2026-10-30"),
    }
    queue = build_review_queue(rows, plans, run_id="run-1", now=NOW)
    assert [job["candidate_id"] for job in queue["jobs"]] == ["soon", "later", "none"]
    assert queue["jobs"][0]["closes"] == "Deadline: 2026-10-30 (date only)"
    assert queue["jobs"][-1]["closes"] == "Deadline unknown"


def test_digest_counts_and_exact_approval_command_are_shown() -> None:
    queue = build_review_queue([{"candidate_id": "soon"}], {"soon": _plan("soon", "2026-10-30")}, run_id="run-1", now=NOW)
    job = queue["jobs"][0]
    assert job["plan_digest"] == "digest-soon"
    assert job["counts"] == {"ready": 1, "filled": 0, "needs_review": 1, "held": 1, "drafted": 1}
    assert job["approve_command"] == "applypilot copilot approve --run-id run-1 --candidate soon --plan-digest digest-soon"


def test_html_escapes_untrusted_text_and_has_no_action_surface() -> None:
    plan = _plan("soon", "2026-10-30", '<img src=x onerror="bad">')
    queue = build_review_queue([{"candidate_id": "soon"}], {"soon": plan}, run_id="run-1", now=NOW)
    page = render_html(queue)
    assert '<img src=x onerror="bad">' not in page
    assert "&lt;img src=x onerror=&quot;bad&quot;&gt;" in page
    assert "Why &lt;now&gt;?" in page
    assert "digest-soon" in page
    assert "<form" not in page.casefold()
    assert "<button" not in page.casefold()
    assert "submit" not in page.casefold()
    assert "approve endpoint" not in page.casefold()


def test_typed_timing_and_canonical_attempt_stages_override_legacy_draft_status():
    row = {"candidate_id": "one", "posting_id": "posting-one", "stage": "unconfirmed",
           "deadline": {"kind": "DATE", "value": "2020-01-01", "certainty": "estimated"},
           "attempts": [{"attempt_id": "attempt-one", "status": "submitted_unconfirmed"}]}
    plan = _plan("one", None)
    records = [{"posting_id": "posting-one", "canonical_url": plan["job"]["url"], "current_status": "drafted", "stage": "unconfirmed"}]
    queue = build_review_queue([row], {"one": plan}, records, run_id="run-1", now=NOW)
    assert len(queue["jobs"]) == 1
    job = queue["jobs"][0]
    assert job["deadline"]["value"] == "2020-01-01" and "Estimated" in job["closes"]
    assert "reconcile_existing_attempt" in job["gates"] and job["attempts"][0]["attempt_id"] == "attempt-one"
    records[0]["stage"], row["stage"] = "ats_confirmed", "ats_confirmed"
    assert not build_review_queue([row], {"one": plan}, records, run_id="run-1", now=NOW)["jobs"]


def test_untyped_legacy_dates_are_not_promoted_to_confirmed_expiry():
    plan = _plan("legacy", None)
    plan["deadline"] = "2020-01-01"
    queue = build_review_queue([{"candidate_id": "legacy"}], {"legacy": plan}, run_id="run-1", now=NOW)
    assert len(queue["jobs"]) == 1 and queue["jobs"][0]["deadline"]["certainty"] == "unknown"


def test_canonical_unknown_or_invalid_deadline_does_not_revive_an_expired_plan_date():
    plan = _plan("corrected", "2020-01-01")
    for timing in ({"kind": "UNKNOWN", "certainty": "unknown"}, {"kind": "invalid"}, None):
        row = {"candidate_id": "corrected", "deadline": timing}
        queue = build_review_queue([row], {"corrected": plan}, run_id="run-1", now=NOW)
        assert len(queue["jobs"]) == 1
        assert queue["jobs"][0]["closes"] == "Deadline unknown"


def test_nested_suggested_draft_is_listed_while_field_stays_pending_review() -> None:
    plan = _plan("soon", "2026-10-30")
    plan["fields"][-1] = {
        "field_id": "draft", "label": "Why us?", "state": "needs_review",
        "suggested_value": {"state": "drafted", "value": "A thoughtful draft"},
    }
    queue = build_review_queue(
        [{"candidate_id": "soon"}], {"soon": plan}, run_id="run-1", now=NOW,
    )
    job = queue["jobs"][0]
    assert job["counts"]["drafted"] == 1
    assert job["counts"]["needs_review"] == 2
    assert job["drafted_answers"] == [{"question": "Why us?", "answer": "A thoughtful draft"}]
