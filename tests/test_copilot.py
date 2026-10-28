# SPDX-License-Identifier: AGPL-3.0-only
"""Integration and negative cases for the assembled form-assistance boundary."""
from pathlib import Path

import pytest

from applypilot.answers import Answer, AnswerBank, AnswerSource, AnswerStatus, AnswerService, Question, QuestionKind
from applypilot.answers.bank import normalize_question
from applypilot.autofill import AutofillSettings, FieldState
from applypilot.copilot import FormAssistant, JobContext
from applypilot.copilot.service import answer_context, checked_plan, confirmed_profile, write_private_json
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


def test_copilot_run_connects_mock_discovery_to_canonical_snapshot_and_run(tmp_path, monkeypatch):
    import json
    from datetime import datetime, timezone
    from applypilot import config
    from applypilot import cli
    from applypilot.aggregation.models import RawJob, SourceKind, SourceCapability
    from applypilot.copilot.runner import start_or_resume
    from applypilot.workflow import WorkflowStore

    class Source:
        kind = SourceKind.DIRECT_ATS
        capability = SourceCapability.AUTOMATIC_PUBLIC
        async def search(self, request):
            assert request.query_terms == ('product intern',)
            yield RawJob(source=self.kind, source_job_id='fixture-1', title='Product Intern', company='Example',
                         location='Austin, TX', official_url='https://jobs.lever.co/example/fixture-1',
                         discovery_url='https://jobs.lever.co/example/fixture-1', description='Paid Summer 2027 product internship.',
                         observed_at=datetime.now(timezone.utc))

    app_dir = tmp_path / 'app'
    monkeypatch.setattr(config, 'APP_DIR', app_dir)
    resume = tmp_path / 'resume.txt'
    resume.write_text('Example Candidate\nReviewed Python and SQL experience.\n')
    monkeypatch.setattr(config, 'RESUME_PATH', resume)
    monkeypatch.setattr(config, 'load_profile', lambda: {'personal': {'full_name':'Example Candidate', 'email':'example@example.test'}})
    monkeypatch.setattr(cli, '_aggregation_data_paths', lambda: (app_dir/'aggregation.sqlite3', app_dir/'aggregation-runs', app_dir/'cache.sqlite3'))
    monkeypatch.setattr(cli, '_build_aggregation_sources', lambda **kwargs: [Source()])
    result = start_or_resume(query='product internships in Austin', terms=['product intern'], locations=['Austin, TX'],
                             run_id=None, response=None, snapshot=None)
    assert result['submission_authorized'] is False
    assert result['snapshot'].endswith('@1')
    run_dir = Path(result['run_dir'])
    payload = json.loads((run_dir/'aggregation_snapshot.json').read_text())
    assert payload['candidate_count'] == 1
    with WorkflowStore(app_dir/'workflow.sqlite3') as store:
        assert store.run_query(result['run_id']) == 'product internships in Austin'
        assert store.connection.execute('SELECT COUNT(*) FROM workflow_approvals').fetchone()[0] == 0
    assert not list(run_dir.rglob('submit.*.request.json'))


def test_hosted_greenhouse_preferred_name_and_permanent_authorization_are_distinct():
    from applypilot.decide.forms import rules_baseline
    assert rules_baseline(FieldControl(label='Preferred First Name*', control_id='preferred_name')).slot == 'contact.preferred_name'
    profile = {'work_authorization': {'authorized': True, 'countries': ['US']}}
    assert answer_screening_question(FieldControl(label='Are you permanently authorized to work in the U.S.?'), profile).state == 'needs_review'
    assert answer_screening_question(FieldControl(label='Do you have permanent authorization to work in the U.S.?'), profile).state == 'needs_review'
    assert Question('eeo', 'Are you Hispanic/Latino?').needs_explicit_fact


def test_human_answer_can_resolve_exact_job_review_without_becoming_a_global_fact():
    bank = AnswerBank()
    job = JobContext('https://jobs.lever.co/example/a/apply', 'Example', 'Intern')
    question = 'Are you Hispanic/Latino?'
    field = FieldState('eeo', job.url, '#eeo', 'input', 'text', question)
    bank.approve(Answer('eeo', question, 'Decline to self-identify', AnswerSource.SAVED, AnswerStatus.APPROVED,
                        context_key=answer_context(job.url, field)))
    assistant = FormAssistant(answer_bank=bank)
    assert assistant.plan([field], ProfileV2(), job).fields[0].state == 'ready'
    other = JobContext('https://jobs.lever.co/example/b/apply', 'Example', 'Intern')
    assert assistant.plan([field], ProfileV2(), other).fields[0].state == 'needs_review'


def test_explicit_checkbox_selection_resolves_the_group_and_empty_required_group_stays_blocked():
    job = JobContext('https://jobs.lever.co/example/languages/apply', 'Example', 'Engineer')
    bank = AnswerBank()
    question = 'Language skills (check all that apply)'
    options = ('English', 'French')
    fields = [FieldState(label, job.url, '#'+label, 'input', 'checkbox', label, False, options,
                         section_heading=question, option_value=label, group_id='languages', group_required=True) for label in options]
    context = answer_context(job.url, fields[0])
    bank.approve(Answer('languages', question, ('English',), AnswerSource.SAVED, AnswerStatus.APPROVED,
                        context_key=context, choices=options))
    assistant = FormAssistant(answer_bank=bank)
    plan = assistant.plan(fields, ProfileV2(), job)
    assert [(f.state, f.value) for f in plan.fields] == [('ready', True), ('ready', False)]
    assert plan.to_dict()['required_unresolved'] == []
    bank.approve(Answer('languages', question, (), AnswerSource.SAVED, AnswerStatus.APPROVED,
                        context_key=context, choices=options))
    assert assistant.plan(fields, ProfileV2(), job).to_dict()['required_unresolved']
    assert Question('languages', question).needs_explicit_fact


def test_individual_required_checkboxes_do_not_share_obligations_or_approvals():
    job = JobContext('https://jobs.lever.co/example/legal/apply', 'Example', 'Engineer')
    fields = [FieldState(str(i), job.url, '#c'+str(i), 'input', 'checkbox', 'I certify this statement', True,
                         section_heading='Certifications') for i in range(2)]
    bank = AnswerBank()
    plan = FormAssistant(answer_bank=bank).plan(fields, ProfileV2(), job)
    first = plan.fields[0]
    bank.approve(Answer(first.field_id, first.label, (fields[0].label,), AnswerSource.SAVED, AnswerStatus.APPROVED,
                        context_key=first.answer_context_key, choices=first.options))
    updated = FormAssistant(answer_bank=bank).plan(fields, ProfileV2(), job)
    assert updated.fields[0].state == 'ready' and updated.fields[0].value is True
    assert updated.fields[1].state == 'needs_review'
    assert updated.to_dict()['required_unresolved'] == ['1']


def test_duplicate_text_prompts_keep_section_and_field_identity():
    job = JobContext('https://jobs.lever.co/example/scope/apply', 'Example', 'Engineer')
    fields = [FieldState('a', job.url, '#a', 'textarea', 'textarea', 'Please explain', section_heading='Authorization'),
              FieldState('b', job.url, '#b', 'textarea', 'textarea', 'Please explain', section_heading='Relocation')]
    bank = AnswerBank()
    original = FormAssistant(answer_bank=bank).plan(fields, ProfileV2(), job)
    first = original.fields[0]
    bank.approve(Answer(first.field_id, first.label, 'Explicitly reviewed explanation', AnswerSource.SAVED,
                        AnswerStatus.APPROVED, context_key=first.answer_context_key))
    updated = FormAssistant(answer_bank=bank).plan(fields, ProfileV2(), job)
    assert updated.fields[0].state == 'ready'
    assert updated.fields[1].state == 'needs_review'


def test_hosted_username_phone_country_and_narrative_context_are_not_flat_profile_values():
    from applypilot.decide.forms import rules_baseline
    assert rules_baseline(FieldControl(label='Github — Please provide your username, NOT a link.')).slot == 'links.github_username'
    assert rules_baseline(FieldControl(label='Country', control_id='country', control_type='custom-dropdown')).slot == 'contact.phone_country_code'
    profile = ProfileV2.model_validate({'links':[{'label':'github','url':'https://github.com/example-candidate'}],
        'contact':{'country':'Canada'}, 'experience':[{'organization':'Example Co','title':'Engineer','current':True}]})
    job = JobContext('https://jobs.ashbyhq.com/example/a/application','Example','Engineer')
    fields = [FieldState('github',job.url,'#github','input','text','Github — Please provide your username, NOT a link.'),
        FieldState('country',job.url,'#country','input','custom-dropdown','Country',control_id='country'),
        FieldState('why',job.url,'#why','textarea','textarea','Why do you want to work for our company?')]
    plan = FormAssistant().plan(fields,profile,job)
    assert plan.fields[0].value == 'example-candidate'
    assert plan.fields[1].state == plan.fields[2].state == 'needs_review'
