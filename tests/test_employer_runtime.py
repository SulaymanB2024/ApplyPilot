# SPDX-License-Identifier: AGPL-3.0-only
"""Pure production assembly checks; no browser, real app state or mailbox."""
from __future__ import annotations

import json
from contextlib import closing
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest

from applypilot import config
from applypilot.accounts.signup import AccountError
from applypilot.aggregation.inbox import TrustedInbox
from applypilot.aggregation.models import RawJob, SourceKind
from applypilot.aggregation.store import AggregationStore
from applypilot.autopilot import runtime
from applypilot.autopilot.employer_policy import (
    SCHEMA,
    account_namespace,
    execution_policy_fingerprint,
    load_account_policy,
    posting_source_binding,
)
from applypilot.autopilot.runner import Posting
from applypilot.copilot.settings import CopilotSettings
from applypilot.platforms import resolve_platform

JOB = "https://acme.wd5.myworkdayjobs.com/en-US/External/job/Austin/Engineer_R123"
GENERIC = "https://employer.example/jobs/REQ123"
POLICY_PATH = "/en-US/External/verify"


def _entry(host="acme.wd5.myworkdayjobs.com", path=POLICY_PATH):
    return {"sender_domains": ["mail.employer.example"], "verification_links": [{"host": host, "path_pattern": path}],
            "allowed_terms": []}


def _policies(app_dir, policies):
    path = app_dir / "accounts" / "policies.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps({"schema_version": SCHEMA, "policies": policies}), encoding="utf-8")
    return path


def _configure(app_dir, monkeypatch, **settings):
    for name, path in {"APP_DIR": app_dir, "PROFILE_PATH": app_dir / "profile.json", "RESUME_PATH": app_dir / "resume.txt",
                       "RESUME_PDF_PATH": app_dir / "resume.pdf", "DB_PATH": app_dir / "tracker.sqlite3",
                       "AGGREGATION_DB_PATH": app_dir / "aggregation.sqlite3", "AGGREGATION_RUN_DIR": app_dir / "aggregation-runs"}.items():
        monkeypatch.setattr(config, name, path)
    config.PROFILE_PATH.write_text(json.dumps({"schema_version": "2.0", "contact": {
        "full_name": "Morgan Example", "email": "synthetic@example.test"}}))
    CopilotSettings(**settings).save(app_dir)


def _posting(url=JOB, **kwargs):
    return Posting("posting-fixture", "Acme", "Engineer", url, **kwargs)


def _reviewed_generic(*, source="reviewed_capture", expired=False):
    now = datetime.now(UTC)
    evidence = {"capture_reviewed": True, "availability": "open", "source_fresh_until": (
        now + timedelta(hours=-1 if expired else 1)).isoformat()}
    if source == "internshipdeadlines":
        evidence.update(release_id="a" * 64, release_expires_at=(now + timedelta(hours=1)).isoformat(),
                        validation_provenance="internshipdeadlines.postings.v1 public export")
    row = {"actionable": True, "advanceable": True, "verification_state": "first_party_resolved",
           "opportunity_kind": "posted_employment", "posting_id": "post-fixture", "requisition_id": "REQ123",
           "observations": [{"source": source, "source_job_id": "capture-fixture", "application_url": GENERIC,
                             "verification_state": "first_party_resolved", "opportunity_kind": "posted_employment",
                             "observed_at": (now - timedelta(minutes=1)).isoformat(), "metadata": evidence}]}
    return _posting(GENERIC, metadata=row)


def test_default_browser_factory_keeps_no_argument_behavior_and_does_not_load_sessions(tmp_path, monkeypatch):
    marker = object()
    monkeypatch.setattr(runtime, "_browser", lambda: marker)
    sessions = SimpleNamespace(context_options=lambda *_a, **_k: pytest.fail("default read session state"))
    factory = runtime.EmployerBrowserFactory(tmp_path, sessions=sessions)
    assert factory() is marker and factory.for_job(_posting()) is marker
    assert factory.bindings[JOB].posting_id == "R123"


def test_enabled_factory_restores_exact_tenant_before_browser_creation(tmp_path, monkeypatch):
    match, calls = resolve_platform(JOB), []
    _policies(tmp_path, {account_namespace(match): _entry()})
    sessions = SimpleNamespace(context_options=lambda host, **kwargs: calls.append((host, kwargs)) or {"storage_state": "fixture-session"})
    monkeypatch.setattr(runtime, "_browser", lambda **kwargs: calls.append(kwargs) or "context")
    factory = runtime.EmployerBrowserFactory(tmp_path, accounts_enabled=True, sessions=sessions,
                                             account_email=lambda: "Morgan@Example.Test")
    assert factory.for_job(_posting()) == "context"
    assert calls == [("acme.wd5.myworkdayjobs.com", {"namespace": account_namespace(match), "account_email": "morgan@example.test"}),
                     {"storage_state": "fixture-session"}]
    policy = factory.account_policy(JOB)
    assert policy.tenant_namespace == account_namespace(match)
    assert policy.url_validator(JOB, "application")
    assert not policy.url_validator(JOB.replace("R123", "R124"), "auth")


def test_empty_or_unconfigured_session_preserves_mocked_no_argument_browser(tmp_path, monkeypatch):
    _policies(tmp_path, {account_namespace(resolve_platform(JOB)): _entry()})
    monkeypatch.setattr(runtime, "_browser", lambda: "no-state-context")
    factory = runtime.EmployerBrowserFactory(tmp_path, accounts_enabled=True,
        sessions=SimpleNamespace(context_options=lambda *_a, **_k: {}), account_email=lambda: "morgan@example.test")
    assert factory.for_job(_posting()) == "no-state-context"
    (tmp_path / "accounts" / "policies.json").unlink()
    assert factory.for_job(_posting()) == "no-state-context"
    with pytest.raises(AccountError, match="verification_policy_unconfigured"):
        factory.account_policy(JOB)


def test_shared_host_session_namespaces_and_verification_links_cannot_cross_tenants(tmp_path, monkeypatch):
    jobs = ["https://career5.successfactors.com/career?company=" + company + "&career_ns=job_application&career_job_req_id=123"
            for company in ("Acme", "Other")]
    matches = [resolve_platform(url) for url in jobs]
    _policies(tmp_path, {account_namespace(match): _entry("career5.successfactors.com", "/career/verify") for match in matches})
    names = []
    sessions = SimpleNamespace(context_options=lambda host, namespace, account_email: names.append(namespace) or {"storage_state": namespace})
    monkeypatch.setattr(runtime, "_browser", lambda **kwargs: kwargs["storage_state"])
    factory = runtime.EmployerBrowserFactory(tmp_path, accounts_enabled=True, sessions=sessions,
                                             account_email=lambda: "morgan@example.test")
    restored = [factory.for_job(_posting(url)) for url in jobs]
    assert len(set(restored)) == len(set(names)) == 2
    policy = factory.account_policy(jobs[0])
    assert policy.verification_links[0].allows("https://career5.successfactors.com/career/verify?company=Acme&token=fixture")
    assert not policy.verification_links[0].allows("https://career5.successfactors.com/career/verify?company=Other&token=fixture")


@pytest.mark.parametrize("enabled", [False, True])
def test_prepare_only_disables_accounts_even_when_explicitly_enabled(tmp_path, monkeypatch, enabled):
    _configure(tmp_path, monkeypatch, automatic_employer_accounts=enabled, auto_submit=True, daily_submit_cap=2)
    before = (tmp_path / "copilot-settings.json").read_bytes()
    runner = runtime.build_runner(prepare_only=True)
    assert runner.accounts is None
    assert runner.browser_context.accounts_enabled is False
    assert runner.settings.auto_submit is False and runner.settings.daily_submit_cap == 0
    assert (tmp_path / "copilot-settings.json").read_bytes() == before
    assert callable(runner.browser_context) and callable(runner.browser_context.for_job)


@pytest.mark.parametrize("enabled", [False, True])
def test_normal_runtime_accounts_require_opt_in_and_do_not_enable_submission(tmp_path, monkeypatch, enabled):
    _configure(tmp_path, monkeypatch, automatic_employer_accounts=enabled, auto_submit=False, daily_submit_cap=0)
    value = runtime.build_runner()
    assert (value.accounts is not None) is enabled
    assert value.settings.auto_submit is False and value.settings.daily_submit_cap == 0


def test_runtime_job_context_carries_exact_platform_binding(tmp_path, monkeypatch):
    _configure(tmp_path, monkeypatch)
    context = runtime.build_runner().job_context(_posting())
    assert context.source_binding.platform_id == "workday"
    assert context.source_binding.same_application(JOB)
    assert not context.source_binding.same_application(JOB.replace("R123", "R124"))


@pytest.mark.parametrize("identity", [None, "", "not-an-email"])
def test_enabled_factory_without_an_exact_account_identity_never_reads_sessions(tmp_path, monkeypatch, identity):
    _policies(tmp_path, {account_namespace(resolve_platform(JOB)): _entry()})
    sessions = SimpleNamespace(context_options=lambda *_a, **_k: pytest.fail("unbound session read"))
    monkeypatch.setattr(runtime, "_browser", lambda: "clean-context")
    factory = runtime.EmployerBrowserFactory(tmp_path, accounts_enabled=True, sessions=sessions,
                                             account_email=lambda: identity)
    assert factory.for_job(_posting()) == "clean-context"


def test_runner_factory_uses_current_profile_and_application_email_settings(tmp_path, monkeypatch):
    _configure(tmp_path, monkeypatch, automatic_employer_accounts=True, application_email="alternate@example.test")
    _policies(tmp_path, {account_namespace(resolve_platform(JOB)): _entry()})
    runner = runtime.build_runner()
    calls = []
    runner.browser_context.sessions = SimpleNamespace(context_options=lambda host, **kwargs: calls.append(kwargs) or {})
    monkeypatch.setattr(runtime, "_browser", lambda: "clean-context")
    runner.browser_context.for_job(_posting())
    runner.profile = runner.profile.model_copy(update={"contact": runner.profile.contact.model_copy(
        update={"email": "Other@Example.Test"})})
    runner.browser_context.for_job(_posting())
    runner.settings = runner.settings.model_copy(update={"use_application_email": True})
    runner.assistant.settings = runner.settings
    runner.browser_context.for_job(_posting())
    runner.settings = runner.settings.model_copy(update={"application_email": " Third+Alias@Example.Test "})
    runner.assistant.settings = runner.settings
    runner.browser_context.for_job(_posting())
    runner.settings = runner.settings.model_copy(update={"use_application_email": False})
    runner.assistant.settings = runner.settings
    runner.browser_context.for_job(_posting())
    assert [call["account_email"] for call in calls] == ["synthetic@example.test", "other@example.test",
        "alternate@example.test", "third+alias@example.test", "other@example.test"]
    runner.settings = runner.settings.model_copy(update={"automatic_employer_accounts": False})
    runner.browser_context.for_job(_posting())
    assert len(calls) == 5


def test_changed_applicant_does_not_restore_the_previous_account_from_an_injected_session_provider(tmp_path, monkeypatch):
    _configure(tmp_path, monkeypatch, automatic_employer_accounts=True)
    _policies(tmp_path, {account_namespace(resolve_platform(JOB)): _entry()})
    runner = runtime.build_runner()

    class Sessions:
        def context_options(self, host, *, namespace, account_email=None):
            # A legacy provider without an identity argument exposes the old
            # tenant-only state; the caller must supply the current account.
            return {"storage_state": "previous-account"} if account_email in {None, "synthetic@example.test"} else {}

    runner.browser_context.sessions = Sessions()
    monkeypatch.setattr(runtime, "_browser", lambda **options: options.get("storage_state"))
    assert runner.browser_context.for_job(_posting()) == "previous-account"
    runner.profile = runner.profile.model_copy(update={"contact": runner.profile.contact.model_copy(
        update={"email": "different@example.test"})})
    assert runner.browser_context.for_job(_posting()) is None


@pytest.mark.parametrize("change", ["value", "flag", "invalid"])
def test_divergent_execution_settings_hold_before_any_browser_or_account_action(tmp_path, monkeypatch, change):
    _configure(tmp_path, monkeypatch, automatic_employer_accounts=True, use_application_email=change != "flag",
               application_email="first@example.test")
    _policies(tmp_path, {account_namespace(resolve_platform(JOB)): _entry()})
    runner = runtime.build_runner()
    runner.review = None
    runner._preparation_documents = lambda job: ((), runner.assistant)
    browser_actions, account_actions = [], []

    def no_browser(**options):
        browser_actions.append(options)
        pytest.fail("divergent settings opened a browser")

    def no_account(*args, **kwargs):
        account_actions.append((args, kwargs))
        pytest.fail("divergent settings performed an account action")

    monkeypatch.setattr(runtime, "_browser", no_browser)
    runner.accounts = SimpleNamespace(run=no_account)
    changed = {"application_email": "second@example.test"} if change == "value" else (
        {"application_email": "invalid"} if change == "invalid" else {"use_application_email": True})
    runner.settings = runner.settings.model_copy(update=changed)
    result = runner._process(_posting(matched=True))
    assert (result.status, result.reason) == ("failed", "AccountIdentityChangedError")
    assert browser_actions == account_actions == []


@pytest.mark.parametrize("source", ["reviewed_capture", "internshipdeadlines"])
def test_generic_requires_exact_qualified_or_reviewed_observation(source):
    job = _reviewed_generic(source=source)
    match = posting_source_binding(job)
    assert match is not None and match.platform_id == "employer" and match.posting_id == "REQ123"
    assert not match.same_application(GENERIC.replace("REQ123", "REQ124"))
    assert posting_source_binding(_posting(GENERIC, matched=True)) is None
    assert posting_source_binding(_posting(GENERIC, matched=True, metadata={"capture_reviewed": True, "matched": True})) is None
    assert posting_source_binding(replace(job, url=GENERIC.replace("REQ123", "REQ124"))) is None
    assert posting_source_binding(_reviewed_generic(source=source, expired=True)) is None
    assert posting_source_binding(_reviewed_generic(source="direct_ats")) is None


def test_generic_factory_caches_reviewed_provenance_only_for_current_job(tmp_path, monkeypatch):
    job = _reviewed_generic()
    match = posting_source_binding(job)
    _policies(tmp_path, {account_namespace(match): _entry("employer.example", "/verify")})
    monkeypatch.setattr(runtime, "_browser", lambda: "context")
    factory = runtime.EmployerBrowserFactory(tmp_path)
    assert factory.for_job(job) == "context"
    assert factory.account_policy(GENERIC).tenant_namespace == account_namespace(match)
    factory.for_job(_posting(GENERIC, matched=True))
    with pytest.raises(AccountError, match="verification_policy_unconfigured"):
        factory.account_policy(GENERIC)


@pytest.mark.parametrize("change", [
    {"password": "not-allowed"}, {"sender_domains": []}, {"sender_domains": ["*.employer.example"]},
    {"verification_links": [{"host": "foreign.example", "path_pattern": "/verify"}]},
    {"verification_links": [{"host": "acme.wd5.myworkdayjobs.com", "path_pattern": "["}]},
    {"verification_links": [{"host": "acme.wd5.myworkdayjobs.com", "path_pattern": "/.*"}]},
    {"verification_links": [{"host": "acme.wd5.myworkdayjobs.com", "path_pattern": "/verify", "token": "forbidden"}]},
    {"otp_pattern": "["}, {"subject_pattern": False}, {"allowed_terms": "unreviewed"},
])
def test_account_policy_fails_closed_on_unknown_malformed_or_foreign_fields(tmp_path, change):
    match = resolve_platform(JOB)
    _policies(tmp_path, {account_namespace(match): {**_entry(), **change}})
    with pytest.raises(AccountError, match="verification_policy_unconfigured"):
        load_account_policy(tmp_path, match)


def test_tenant_policy_has_exact_sender_terms_and_bound_auth_routes(tmp_path):
    match = resolve_platform(JOB)
    _policies(tmp_path, {account_namespace(match): {**_entry(), "allowed_terms": ["I agree to account terms"]}})
    policy = load_account_policy(tmp_path, match)
    assert policy.sender_domains == ("mail.employer.example",)
    assert policy.allowed_terms == ("I agree to account terms",)
    rule = policy.verification_links[0]
    assert rule.allows("https://acme.wd5.myworkdayjobs.com" + POLICY_PATH + "?token=fixture")
    assert not rule.allows("https://other.wd5.myworkdayjobs.com" + POLICY_PATH)
    assert not rule.allows("https://acme.wd5.myworkdayjobs.com/en-US/Internal/verify")
    assert not rule.allows("https://acme.wd5.myworkdayjobs.com" + POLICY_PATH + "?jobId=OTHER")
    assert policy.url_validator("https://acme.wd5.myworkdayjobs.com/en-US/External/login", "auth")
    with pytest.raises(AccountError, match="verification_policy_unconfigured"):
        load_account_policy(tmp_path, resolve_platform(JOB.replace("acme", "other")))


def test_policy_schema_and_duplicate_fields_fail_closed(tmp_path):
    match = resolve_platform(JOB)
    path = _policies(tmp_path, {})
    for text in ('{"schema_version":"wrong","policies":{}}', '{"schema_version":"' + SCHEMA + '","policies":{},"secret":"x"}',
                 '{"schema_version":"' + SCHEMA + '","policies":{},"policies":{}}'):
        path.write_text(text)
        with pytest.raises(AccountError, match="verification_policy_unconfigured"):
            load_account_policy(tmp_path, match)


def test_execution_fingerprint_tracks_flags_and_reviewed_policy_without_reading_secrets(tmp_path, monkeypatch):
    before = execution_policy_fingerprint(tmp_path)
    CopilotSettings(automatic_employer_accounts=True).save(tmp_path)
    accounts = execution_policy_fingerprint(tmp_path)
    CopilotSettings(automatic_employer_accounts=True, automatic_grounded_narratives=True).save(tmp_path)
    grounded = execution_policy_fingerprint(tmp_path)
    match = resolve_platform(JOB)
    _policies(tmp_path, {account_namespace(match): _entry()})
    reviewed = execution_policy_fingerprint(tmp_path)
    assert len({before, accounts, grounded, reviewed}) == 4
    original, reads = Path.read_text, []
    def read(path, *args, **kwargs):
        reads.append(path)
        assert path.name in {"copilot-settings.json", "policies.json"}
        return original(path, *args, **kwargs)
    monkeypatch.setattr(Path, "read_text", read)
    assert execution_policy_fingerprint(tmp_path) == reviewed
    assert {path.name for path in reads} == {"copilot-settings.json", "policies.json"}
    _policies(tmp_path, {account_namespace(match): {**_entry(), "allowed_terms": ["Approved account terms"]}})
    assert execution_policy_fingerprint(tmp_path) != reviewed


@pytest.mark.parametrize("idl_url", [
    None, "https://internshipdeadlines.com/data/postings.json", "https://archive.example.test/postings.json",
])
def test_retired_feed_stays_off_without_losing_direct_ats_or_durable_inbox(tmp_path, monkeypatch, idl_url):
    _configure(tmp_path, monkeypatch)
    source_settings = tmp_path / "autopilot-sources.json"
    source_settings.write_text(json.dumps({"idl_export_url": idl_url, "direct_ats": True}))
    original_settings = source_settings.read_bytes()
    monkeypatch.setattr(runtime, "fetch_postings", lambda *_a: pytest.fail("disabled feed fetched"))
    url = "https://jobs.lever.co/acme/11111111-1111-1111-1111-111111111111"
    saved = RawJob(SourceKind.REVIEWED_CAPTURE, "saved", "Engineer", "Acme", "Remote, US", url, url, "", datetime.now(UTC),
                   application_url=url, metadata={"capture_reviewed": True})
    with closing(AggregationStore(config.AGGREGATION_DB_PATH, run_dir=config.AGGREGATION_RUN_DIR)) as store:
        TrustedInbox(store).save([saved], source=SourceKind.REVIEWED_CAPTURE, import_key="saved", content_sha256="a" * 64)
    direct = replace(saved, source=SourceKind.DIRECT_ATS, source_job_id="direct", official_url="https://boards.greenhouse.io/other/jobs/123",
                     application_url="https://boards.greenhouse.io/other/jobs/123", metadata={"ats_public_board_api": True})
    async def direct_jobs(terms):
        return [direct], []
    monkeypatch.setattr(runtime, "_direct_jobs", direct_jobs)
    batch = runtime._discover()
    assert {job.url for job in batch.postings} == {saved.application_url, direct.application_url}
    assert batch.sources["internshipdeadlines"]["disabled"] is True
    assert batch.sources["direct_ats"]["fetched"] == 1
    assert "error" not in batch.sources["direct_ats"]
    assert source_settings.read_bytes() == original_settings


def test_default_install_keeps_retired_feed_disabled(tmp_path, monkeypatch):
    _configure(tmp_path, monkeypatch)
    assert runtime._source_settings() == {"idl_export_url": None, "direct_ats": True, "revisit_hours": 24, "simplify": False}


def test_retirement_does_not_enable_another_disabled_source(tmp_path, monkeypatch):
    _configure(tmp_path, monkeypatch)
    (tmp_path / "autopilot-sources.json").write_text(json.dumps({
        "idl_export_url": "https://internshipdeadlines.com/data/postings.json", "direct_ats": False,
        "revisit_hours": 12,
    }))
    monkeypatch.setattr(runtime, "fetch_postings", lambda *_a: pytest.fail("retired feed fetched"))

    async def direct_jobs(_terms):
        pytest.fail("disabled direct ATS source fetched")

    monkeypatch.setattr(runtime, "_direct_jobs", direct_jobs)
    batch = runtime._discover()
    assert batch.postings == []
    assert batch.sources["internshipdeadlines"]["disabled"] is True
    assert batch.sources["direct_ats"]["fetched"] == 0
    assert runtime._source_settings()["revisit_hours"] == 12
