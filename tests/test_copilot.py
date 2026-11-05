# SPDX-License-Identifier: AGPL-3.0-only
"""Integration and negative cases for the assembled form-assistance boundary."""
from pathlib import Path

import pytest

from applypilot.answers import Answer, AnswerBank, AnswerSource, AnswerStatus, AnswerService, Question, QuestionKind
from applypilot.answers.bank import normalize_question
from applypilot.autofill import AutofillSettings, FieldState
from applypilot.copilot import CopilotSettings, FormAssistant, JobContext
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
        "Are you not authorized to work?",
        "Will you now or in the future require sponsorship?", "Can you work without sponsorship?",
    ]
    for question in cases:
        assert answer_screening_question(FieldControl(label=question), profile).state == "needs_review"
    # Section 3: a question naming a country outside his authorized ones answers "No" for it.
    canada = answer_screening_question(FieldControl(label="Are you authorized to work in Canada?", options=("Yes", "No")), profile)
    assert (canada.state, canada.value) == ("filled", "No")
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
    assert answer_screening_question(FieldControl(label="Earliest start date?"), data).value == "June 1, 2027"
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


def test_tracking_preserves_unlabelled_control_identity(tmp_path):
    profile = ProfileV2.model_validate({})
    field = FieldState(
        "resume-upload", "https://jobs.example.test/apply", "#resume", "input", "file", "", True,
    )
    plan = FormAssistant().plan(
        [field], profile, JobContext("https://jobs.example.test/apply", "Example", "Engineer"),
    )

    tracker = ApplicationTracker(tmp_path / "tracker.sqlite3")
    record = tracker.get(FormAssistant.track(plan, tracker))

    assert record["questions"][0]["question"] == "Unlabeled file field (resume-upload)"
    assert record["questions"][0]["needs_review"] is True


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


def test_hosted_ambiguous_metadata_never_authorizes_unrelated_profile_values():
    profile = ProfileV2.model_validate({
        'contact': {'preferred_name': 'Mo', 'country': 'United States'},
        'experience': [{'organization': 'Example Labs', 'title': 'Engineer', 'current': True}],
        'start_date': {'earliest': '2027-06-01'},
        'salary': {'disclosure': 'applicant_provided', 'expectation': '$90,000'},
    })
    labels = [
        'Type your response',
        'Are you bound by an agreement with a former employer?',
        'Where do you plan on working from (for payroll tax purposes)?',
        'Exercise Submission (Shared URL)',
    ]
    fields = [FieldState(str(index), 'https://jobs.example.test/apply', f'#f{index}', 'input', 'text', label)
              for index, label in enumerate(labels)]

    plan = FormAssistant().plan(fields, profile, JobContext('https://jobs.example.test/apply', 'Example', 'Engineer'))

    assert all(field.state == 'needs_review' for field in plan.fields)


def test_hosted_semantic_link_prompts_use_explicit_profile_links():
    profile = ProfileV2.model_validate({'links': [
        {'label': 'github', 'url': 'https://github.com/example-candidate'},
        {'label': 'website', 'url': 'https://example.test/'},
    ]})
    labels = ['Where can we find samples of your code?', 'Where can we learn more about you?']
    fields = [FieldState(str(index), 'https://jobs.example.test/apply', f'#f{index}', 'input', 'url', label)
              for index, label in enumerate(labels)]

    plan = FormAssistant().plan(fields, profile, JobContext('https://jobs.example.test/apply', 'Example', 'Engineer'))

    # A code example and an optional extra link each need the applicant's choice.
    assert [field.value for field in plan.fields] == [None, None]
    assert all(field.state == 'needs_review' for field in plan.fields)


@pytest.mark.parametrize(("dedicated_label", "expected"), [
    ("portfolio", "https://portfolio.example.test/"),
    ("project showcase", "https://portfolio.example.test/"),
    (None, "https://github.com/example-candidate"),
])
def test_explicit_project_showcase_alternative_prefers_confirmed_links(dedicated_label, expected):
    profile_links = [
        {"label": "website", "url": "https://example.test/"},
        {"label": "github", "url": "https://github.com/example-candidate"},
    ]
    if dedicated_label is not None:
        profile_links.append({"label": dedicated_label, "url": "https://portfolio.example.test/"})
    profile = ProfileV2.model_validate({"links": profile_links})
    job = JobContext("https://jobs.ashbyhq.com/example/123/application", "Example", "Engineer")
    label = "If you have a portfolio, GitHub, or other project showcases, please share a link below."
    field = FieldState("showcase", job.url, "#showcase", "input", "text", label, nearby_text=label)

    proposal, = FormAssistant().plan([field], profile, job).fields

    assert (proposal.state, proposal.value) == ("ready", expected)


@pytest.mark.parametrize(("label", "context", "review_required"), [
    ("Portfolio URL", "", []),  # This label does not offer GitHub.
    ("Portfolio or GitHub link", "", ["profile.links.1.url"]),
    ("Portfolio or GitHub link", "Use this only for your take-home assignment.", []),
    ("Portfolio or GitHub link", "Please provide samples of your code.", []),
    ("Portfolio or GitHub link", "If you selected Other above, provide the link here.", []),
])
def test_project_showcase_never_uses_a_generic_site_or_bypasses_a_hold(label, context, review_required):
    profile = ProfileV2.model_validate({
        "links": [
            {"label": "website", "url": "https://example.test/"},
            {"label": "github", "url": "https://github.com/example-candidate"},
        ],
        "review_required": review_required,
    })
    job = JobContext("https://jobs.ashbyhq.com/example/123/application", "Example", "Engineer")
    field = FieldState("showcase", job.url, "#showcase", "input", "url", label, nearby_text=context)

    proposal, = FormAssistant().plan([field], profile, job).fields

    assert (proposal.state, proposal.value) == ("needs_review", None)


def test_project_showcase_does_not_become_an_automatic_narrative_without_a_link():
    from applypilot.answers.response_policy import ResponsePolicy

    profile = ProfileV2.model_validate({
        "experience": [{
            "organization": "Example Lab", "title": "Intern",
            "bullets": [{"source": "Published project showcases describing the lab's reporting tools."}],
        }],
    })
    bank = AnswerBank()
    settings = CopilotSettings(automatic_application_answers=True)
    policy = ResponsePolicy(True, "a" * 64, "b" * 64, bank.fingerprint())
    assistant = FormAssistant(answer_bank=bank, settings=settings, response_policy=policy)
    job = JobContext("https://jobs.ashbyhq.com/example/123/application", "Example", "Engineer")
    label = "If you have a portfolio, GitHub, or other project showcases, please share a link below."
    field = FieldState("showcase", job.url, "#showcase", "input", "text", label, required=True)

    proposal, = assistant.plan([field], profile, job).fields

    assert (proposal.state, proposal.value) == ("needs_review", None)


def test_job_specific_submission_never_uses_a_profile_link():
    profile = ProfileV2.model_validate({'links': [
        {'label': 'website', 'url': 'https://example.test/'},
    ]})
    labels = ['Exercise Submission (Shared URL)', 'Writing sample', 'Portfolio website']
    fields = [FieldState(str(index), 'https://jobs.example.test/apply', f'#f{index}', 'input', 'url', label)
              for index, label in enumerate(labels)]

    plan = FormAssistant().plan(fields, profile, JobContext('https://jobs.example.test/apply', 'Example', 'Engineer'))

    assert [field.state for field in plan.fields] == ['needs_review', 'needs_review', 'ready']
    assert [field.value for field in plan.fields] == [None, None, 'https://example.test/']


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
    assert updated.fields[0].state == 'held_for_approval' and updated.fields[0].value is None
    assert updated.fields[1].state == 'held_for_approval'
    assert updated.to_dict()['required_unresolved'] == []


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


def test_complete_consent_statement_is_visible_and_bound_to_saved_approval():
    from dataclasses import replace
    job = JobContext('https://jobs.ashbyhq.com/example/consent/application','Example','Engineer')
    fields = [FieldState(label,job.url,'#'+label,'input','radio',label,False,('Yes','No'),
        section_heading='Phone',group_id='smsConsent',group_required=True,
        nearby_text='Phone. I consent to receive messages about this application only.') for label in ('Yes','No')]
    bank = AnswerBank()
    first = FormAssistant(answer_bank=bank).plan(fields,ProfileV2(),job)
    assert 'about this application only' in first.fields[0].context_text
    bank.approve(Answer('yes',first.fields[0].label,'Yes',AnswerSource.SAVED,AnswerStatus.APPROVED,
                        context_key=first.fields[0].answer_context_key,choices=('Yes','No')))
    assert FormAssistant(answer_bank=bank).plan(fields,ProfileV2(),job).fields[0].state == 'held_for_approval'
    changed = [replace(f,nearby_text='Phone. I consent to promotional messages for all future jobs.') for f in fields]
    updated = FormAssistant(answer_bank=bank).plan(changed,ProfileV2(),job)
    assert all(f.state=='held_for_approval' for f in updated.fields)
    assert updated.to_dict()['required_unresolved'] == []


def test_reviewed_apply_navigation_preserves_posting_identity_and_rejects_drift(tmp_path):
    from dataclasses import replace
    from applypilot.copilot.service import reviewed_navigation, checked_plan, write_private_json
    import pytest
    official='https://jobs.lever.co/example/real-job'
    application=official+'/apply'
    evidence=tmp_path/'navigation.txt'
    evidence.write_text('Observed official Apply link: '+application)
    with pytest.raises(ValueError,match='requires --reviewed-application-url'):
        reviewed_navigation(official,application,None,None)
    with pytest.raises(ValueError,match='requires --reviewed-application-url'):
        reviewed_navigation(official,application,official+'/other/apply',evidence)
    binding=reviewed_navigation(official,application,application,evidence)
    plan=replace(FormAssistant().plan([],ProfileV2(),JobContext(official,'Example','Engineer'),source_fact_digest='f'*64),application_binding=binding)
    path=tmp_path/'plan.json'
    write_private_json(path,plan.to_dict())
    assert checked_plan(path,official_url=official,fact_digest='f'*64)['job']['url']==official
    evidence.write_text('Changed or substituted evidence')
    with pytest.raises(ValueError,match='navigation changed'):
        checked_plan(path,official_url=official,fact_digest='f'*64)
    with pytest.raises(ValueError):
        reviewed_navigation(official,'https://user:password@jobs.example.com/apply','https://user:password@jobs.example.com/apply',evidence)


def test_residence_authorization_uses_confirmed_country_scope():
    question=FieldControl(label='Are you authorized to work in the country you currently reside in?')
    profile={'contact':{'country':'United States'},'work_authorization':{'authorized':True,'countries':['US']}}
    assert answer_screening_question(question,profile).value=='Yes'
    profile['contact']['country']='Canada'
    assert answer_screening_question(question,profile).state=='needs_review'
    profile['contact']['country']=None
    assert answer_screening_question(question,profile).state=='needs_review'


def test_complete_labels_do_not_match_city_inside_capacity_or_discard_github_instructions():
    from applypilot.decide.forms import rules_baseline
    assert rules_baseline(FieldControl(label='Have you worked for this employer in any capacity?')).slot=='unknown'
    control=FieldControl(label='Github',nearby_text='Please provide your GitHub username, not a link.')
    assert rules_baseline(control).slot=='links.github_username'


def test_the_city_an_applicant_will_work_from_is_not_their_home_city():
    from applypilot.decide.forms import rules_baseline
    label='If you are accepted for this in-person position, what city will you be working from?\n✱: '
    assert rules_baseline(FieldControl(label=label)).slot=='unknown'
    assert rules_baseline(FieldControl(label='Which office would you work out of?')).slot=='unknown'
    assert rules_baseline(FieldControl(label='Current city')).slot=='contact.city'
    assert rules_baseline(FieldControl(label='From where do you intend to work?')).slot=='contact.location'


def test_document_classifier_cannot_choose_an_unlabeled_or_photo_upload(tmp_path):
    from applypilot.profile_v2 import DocumentVariant,DocumentKind
    document=tmp_path/'resume.pdf'
    document.write_bytes(b'explicit synthetic reviewed document')
    variant=DocumentVariant(document_id='resume',kind=DocumentKind.RESUME,path=str(document),applicant_reviewed=True)
    job=JobContext('https://jobs.example.test/documents','Example','Engineer')
    fields=[FieldState('photo',job.url,'#photo','input','file','Upload profile image'),
            FieldState('resume',job.url,'#resume','input','file','Resume')]
    plan=FormAssistant().plan(fields,ProfileV2(),job,documents=[variant])
    assert plan.fields[0].state=='needs_review' and plan.fields[0].value is None
    assert plan.fields[1].state=='ready' and plan.fields[1].value==str(document)


@pytest.mark.parametrize("label", ["Résumé", "Re\u0301sume\u0301", "Resumé", "CV", "Currículum vitae"])
@pytest.mark.parametrize("reviewed", [True, False])
def test_resume_upload_spelling_keeps_the_reviewed_document_requirement(tmp_path, label, reviewed):
    from applypilot.profile_v2 import DocumentKind, DocumentVariant

    document = tmp_path / "resume.pdf"
    document.write_bytes(b"synthetic applicant document")
    variant = DocumentVariant(
        document_id="resume", kind=DocumentKind.RESUME, path=str(document), applicant_reviewed=reviewed,
    )
    job = JobContext("https://jobs.example.test/documents", "Example", "Engineer")
    field = FieldState("resume", job.url, "#resume", "input", "file", label, required=True)

    plan = FormAssistant(settings=CopilotSettings(tailor_resume=False)).plan(
        [field], ProfileV2(), job, documents=[variant],
    )

    assert plan.fields[0].state == ("ready" if reviewed else "needs_review")
    assert plan.fields[0].value == (str(document) if reviewed else None)


def test_relocation_to_a_named_place_follows_his_stated_willingness_and_destinations():
    def ask(label, data):
        return answer_screening_question(FieldControl(label=label), data)

    anywhere = {"relocation": {"willing": True}}
    assert ask("Are you willing to relocate to New York?", anywhere).value == "Yes"  # willing, no destinations listed
    listed = {"relocation": {"willing": True, "destinations": ["Chicago"]}}
    assert ask("Are you willing to relocate to New York?", listed).value is None  # a place he hasn't named: his call
    assert ask("Are you willing to relocate to Chicago, IL?", listed).value == "Yes"
    assert ask("Are you willing to relocate to New York?", {"relocation": {"willing": False}}).value == "No"
