"""Offline tests for clean-room form understanding and screening answers."""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from applypilot.decide.forms import (
    AnswerState,
    FieldClassifier,
    FieldControl,
    answer_screening_question,
    rules_baseline,
)

FIXTURE = Path(__file__).parent / "fixtures" / "public_ats_forms_30.json"


def _control(data: dict[str, object]) -> FieldControl:
    return FieldControl(
        label=str(data.get("label", "")),
        name=str(data.get("name", "")),
        control_type=str(data.get("control_type", "text")),
        options=tuple(str(item) for item in data.get("options", [])),
    )


def test_public_fixture_has_30_distinct_read_only_forms() -> None:
    rows = json.loads(FIXTURE.read_text())
    assert len(rows) == 30
    assert len({(row["board"], row["job_id"]) for row in rows}) == 30
    assert all(row["source_url"].startswith("https://boards-api.greenhouse.io/") for row in rows)


def test_model_and_rules_baseline_on_public_fixture() -> None:
    rows = json.loads(FIXTURE.read_text())
    model = FieldClassifier()
    model_correct = defaultdict(int)
    baseline_correct = defaultdict(int)
    totals = defaultdict(int)
    for row in rows:
        expected = row["expected_slot"]
        control = _control(row["control"])
        totals[expected] += 1
        model_correct[expected] += model.classify(control).slot == expected
        baseline_correct[expected] += rules_baseline(control).slot == expected
    assert sum(model_correct.values()) / len(rows) == 1.0
    assert sum(baseline_correct.values()) / len(rows) == 1.0
    assert set(totals) == {
        "contact.first_name",
        "contact.last_name",
        "contact.email",
        "contact.phone",
    }


def test_classifier_uses_context_and_abstains_on_new_question() -> None:
    model = FieldClassifier()
    contextual = FieldControl(label="End", section_heading="Education", nearby_text="Expected graduation date")
    assert model.classify(contextual).slot == "education.graduation_date"
    assert model.classify(FieldControl(label="Tell us something delightful")).slot == "unknown"


def test_common_screening_answers_require_explicit_profile_facts() -> None:
    from applypilot.profile_v2 import ProfileV2
    profile = ProfileV2.model_validate({
        "work_authorization": {"authorized": True},
        "sponsorship": {"requires_now": False, "requires_future": False},
        "relocation": {"willing": True},
        "start_date": {"earliest": "2027-06-01"},
        "salary": {"disclosure": "applicant_provided", "expectation": "90000–110000"},
        "education": [{"institution": "Example University", "end_date": "2027-05-31"}],
    }).model_dump(mode="json")
    cases = [
        ("Are you legally authorized to work?", "Yes"),
        ("Will you now or in the future require visa sponsorship?", "No"),
        ("Are you willing to relocate?", "Yes"),
        ("What is your earliest start date?", "June 1, 2027"),  # keying rules v4, section 3
        ("What are your salary expectations?", "90000–110000"),
        # Asked as text, a graduation date is month and year; a date input keeps ISO.
        ("What is your expected graduation date?", "May 2027"),
    ]
    for label, expected in cases:
        decision = answer_screening_question(FieldControl(label=label), profile)
        assert decision.state is AnswerState.FILLED
        assert decision.value == expected


def test_missing_sensitive_or_novel_answer_needs_review() -> None:
    missing = answer_screening_question(FieldControl(label="Are you authorized to work?"), {})
    novel = answer_screening_question(FieldControl(label="What is your race?"), {})
    assert missing.state is AnswerState.NEEDS_REVIEW and missing.value is None
    assert novel.state is AnswerState.NEEDS_REVIEW and novel.value is None


def test_start_date_keeps_iso_for_a_date_input_and_follows_a_stated_format() -> None:
    from applypilot.decide.forms.answers import _as_asked
    assert _as_asked("2027-06-01", FieldControl(label="Start date", control_type="date"), day=True) == "2027-06-01"
    assert _as_asked("2027-06-01", FieldControl(label="Start date (mm/dd/yyyy)"), day=True) == "06/01/2027"
    assert _as_asked("2027-06-01", FieldControl(label="When can you start?"), day=True) == "June 1, 2027"
