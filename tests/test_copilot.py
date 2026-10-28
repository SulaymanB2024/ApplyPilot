# SPDX-License-Identifier: AGPL-3.0-only
"""Integration and negative cases for the assembled form-assistance boundary."""
import pytest

from applypilot.answers import Answer, AnswerBank, AnswerSource, AnswerStatus, AnswerService, Question, QuestionKind
from applypilot.answers.bank import normalize_question
from applypilot.autofill import AutofillSettings, FieldState
from applypilot.copilot import FormAssistant, JobContext
from applypilot.copilot.service import checked_plan, confirmed_profile, write_private_json
from applypilot.decide import decide
from applypilot.decide.forms import FieldControl, answer_screening_question
from applypilot.profile_v2 import ProfileV2
from applypilot.tracker import ApplicationRecord, ApplicationTracker, DocumentVersion


def test_saved_answers_bind_job_choices_and_length(tmp_path):
    bank = AnswerBank(tmp_path / "answers.json")
    bank.approve(Answer("a", "Preferred city?", "London", AnswerSource.SAVED, AnswerStatus.APPROVED,
                        context_key="job-a", choices=("London", "Paris")))
    assert bank.lookup("b", "Preferred city?", context_key="job-a", choices=("London", "Paris"))
    assert bank.lookup("b", "Preferred city?", context_key="job-b", choices=("London", "Paris")) is None
    assert bank.lookup("b", "Preferred city?", context_key="job-a", choices=("Paris",)) is None
    assert bank.lookup("b", "Preferred city?", context_key="job-a", choices=("London", "Paris"), max_characters=2) is None
    assert normalize_question("C++ experience?") != normalize_question("C# experience?")


def test_screening_never_infers_polarity_country_future_or_options():
    profile = {"work_authorization": {"authorized": True, "countries": ["US"]}, "sponsorship": {"requires_now": False}}
    cases = [
        "Are you not authorized to work?", "Are you authorized to work in Canada?",
        "Will you now or in the future require sponsorship?", "Can you work without sponsorship?",
    ]
    for question in cases:
        assert answer_screening_question(FieldControl(label=question), profile).state == "needs_review"
    assert answer_screening_question(FieldControl(label="Are you authorized to work?", options=("Indeed", "Never")), profile).state == "needs_review"
    assert answer_screening_question(FieldControl(label="Are you authorized to work in the United States?", options=("Yes", "No")), profile).value == "Yes"


def test_typed_profile_screening_and_pending_facts():
    profile = ProfileV2.model_validate({
        "sponsorship": {"requires_now": False, "requires_future": True},
        "relocation": {"willing": True}, "start_date": {"earliest": "2027-06-01"},
    })
    data = profile.model_dump(mode="json")
    assert answer_screening_question(FieldControl(label="Will you now or in the future require sponsorship?"), data).value == "Yes"
    assert answer_screening_question(FieldControl(label="Are you willing to relocate?"), data).value == "Yes"
    assert answer_screening_question(FieldControl(label="Earliest start date?"), data).value == "2027-06-01"
    data["review_required"] = ["relocation"]
    assert answer_screening_question(FieldControl(label="Are you willing to relocate?"), data).state == "needs_review"


def test_sponsorship_and_citizenship_without_visa_never_choose_a_fact():
    for text in ["Will you require sponsorship?", "What is your citizenship?"]:
        with pytest.raises(ValueError, match="needs_review"):
            decide("option", text, ["yes", "no"])


def test_option_definitions_are_not_applicant_evidence():
    for preference in ["Office", "Remote"]:
        result = decide("option", {"profile": preference, "label_descriptions": {
            "Remote": "remote work from home", "Office": "in person office",
        }}, ["Office", "Remote"])
        assert result["label"] == preference


def test_multiple_choice_llm_shape_and_sensitive_question_filter():
    q = Question("skills", "Which skills?", QuestionKind.MULTIPLE_CHOICE, ("Python", "SQL"))
    answers = AnswerService._parse_llm_answers('{"answers":[{"id":"skills","value":["Python","SQL"]}]}', [q])
    assert answers[0].value == ("Python", "SQL")
    assert answers[0].status == AnswerStatus.NEEDS_REVIEW
    assert Question("s", "Will you require sponsorship?").needs_explicit_fact


def test_distinct_same_title_jobs_and_sent_snapshots_survive_draft_refresh(tmp_path):
    tracker = ApplicationTracker(tmp_path / "tracker.sqlite3")
    a = ApplicationRecord("Example", "Engineer", "", "https://jobs.lever.co/example/a")
    b = ApplicationRecord("Example", "Engineer", "", "https://jobs.lever.co/example/b")
    first, second = tracker.record(a), tracker.record(b)
    assert first != second
    tracker.record(ApplicationRecord("Example", "Engineer", "", a.canonical_url,
                   documents=(DocumentVersion("resume", "v1", "d" * 64),), status="submitted"))
    tracker.record(a)
    kept = tracker.get(first)
    assert kept["current_status"] == "submitted"
    assert kept["documents"][0]["version"] == "v1"
    assert len(kept["submission_snapshots"]) >= 1
    with pytest.raises(ValueError, match="draft"):
        tracker.add_status(first, "drafted")


def test_plan_binds_facts_tracks_only_drafts_and_requires_review(tmp_path):
    profile = ProfileV2.model_validate({"contact": {"full_name": "Example Candidate", "email": "example@example.test"}})
    fields = [
        FieldState("name", "https://jobs.lever.co/example/a/apply", "#name", "input", "text", "Full name", True),
        FieldState("email", "https://jobs.lever.co/example/a/apply", "#email", "input", "email", "Email", True),
        FieldState("sponsor", "https://jobs.lever.co/example/a/apply", "#sponsor", "select", "select-one", "Will you require sponsorship?", True, ("Yes", "No")),
    ]
    job = JobContext("https://jobs.lever.co/example/a/apply", "Example", "Engineer")
    assistant = FormAssistant()
    plan = assistant.plan(fields, profile, job, source_fact_digest="f" * 64)
    assert [p.state for p in plan.fields] == ["ready", "ready", "needs_review"]
    tracker = ApplicationTracker(tmp_path / "tracker.sqlite3")
    record_id = assistant.track(plan, tracker)
    assert tracker.get(record_id)["current_status"] == "drafted"
    assert all(f["state"] != "filled" for f in tracker.get(record_id)["field_states"])
    path = tmp_path / "plan.json"
    write_private_json(path, plan.to_dict())
    assert path.stat().st_mode & 0o777 == 0o600
    with pytest.raises(ValueError, match="still need review"):
        checked_plan(path, official_url=job.url, fact_digest="f" * 64)
    ready = assistant.plan(fields[:2], profile, job, source_fact_digest="f" * 64)
    write_private_json(path, ready.to_dict())
    assert checked_plan(path, official_url=job.url, fact_digest="f" * 64)["sha256"]
    with pytest.raises(ValueError, match="facts changed"):
        checked_plan(path, official_url=job.url, fact_digest="e" * 64)


def test_confirmation_adapter_excludes_rejected_values():
    raw = {"personal": {"email": "example@example.test", "phone": "555-0100"}}
    ledger = {"records": [{"fact_id": "profile.personal.email", "state": "confirmed"}, {"fact_id": "profile.personal.phone", "state": "rejected"}]}
    assert confirmed_profile(raw, ledger)["personal"] == {"email": "example@example.test", "phone": None}


def test_engine_has_no_automatic_submission_switch():
    with pytest.raises(ValueError, match="cannot submit"):
        AutofillSettings(auto_submit=True, dry_run=False)
