# SPDX-License-Identifier: AGPL-3.0-only
"""Composed pending-account restarts using real selection/flow and pure transports."""
from __future__ import annotations

import fcntl
import json
import time
from contextlib import contextmanager
from dataclasses import replace
from datetime import datetime, timedelta
from types import SimpleNamespace

import pytest

from applypilot.accounts.credentials import CredentialRecord, SecretPassword
from applypilot.accounts.email_verify import VerificationLinkRule, VerificationMessage
from applypilot.accounts.identity import effective_account_email, normalize_account_email
from applypilot.accounts.signup import AccountFlow, AccountPolicy, _SURFACE
from applypilot.answers import AnswerBank
from applypilot.autopilot.runner import AutopilotRunner, Posting, RunAlreadyActive
from applypilot.autopilot.submit import SubmissionTracker
from applypilot.copilot.service import JobContext
from applypilot.copilot.settings import CopilotSettings
from applypilot.profile_v2 import ProfileV2
from applypilot.terra_policy import TerraPolicy


URL = "https://employer.example/tenant/fictional/jobs/42"
HOST, NAMESPACE, EMAIL = "employer.example", "fixture-tenant", "morgan@example.test"
JOB = Posting("fixture-job", "Fictional Employer", "Intern", URL, account_needed=True)
RULE = VerificationLinkRule(HOST, r"/tenant/fictional/verify")
POLICY = AccountPolicy(
    application_hosts=(HOST,), auth_hosts=(HOST,), sender_domains=("mail.employer.example",),
    verification_links=(RULE,), tenant_namespace=NAMESPACE,
    url_validator=lambda url, _phase: url == URL or RULE.allows(url),
)


class MemoryCredentials:
    """A persistent test provider, still enforcing account and tenant lookup."""

    def __init__(self):
        self.rows = {}

    def load(self, host, email, *, namespace=""):
        return self.rows.get((host, normalize_account_email(email), namespace))

    def save(self, host, email, record, *, namespace=""):
        self.rows[host, normalize_account_email(email), namespace] = record

    @property
    def record(self):
        return self.load(HOST, EMAIL, namespace=NAMESPACE)


class Page:
    frames = ()

    def __init__(self):
        self.url, self.kind, self.authenticated = URL, "create_account", False
        self.context = SimpleNamespace(fixture_context=True)

    def add_init_script(self, _script):
        pass

    def on(self, *_args):
        pass

    def goto(self, url, **_kwargs):
        self.url = url

    def wait_for_selector(self, *_args, **_kwargs):
        pass

    def evaluate(self, script):
        return self.kind if script == _SURFACE else self.authenticated


class Sessions:
    def __init__(self):
        self.lookups, self.saved = [], []

    def context_options(self, host, *, namespace, account_email):
        self.lookups.append((host, namespace, account_email))
        return {}

    def save(self, _context, host, *, namespace, account_email):
        self.saved.append((host, namespace, account_email))


class Mailbox:
    configured = True

    def __init__(self):
        self.ready, self.requests = False, []

    def wait_for_verification(self, request):
        self.requests.append(request)
        if not self.ready:
            raise RuntimeError("verification_email_timeout")
        return VerificationMessage("fixture-message", request.after + timedelta(seconds=1),
                                   "https://employer.example/tenant/fictional/verify")


class TransportFlow(AccountFlow):
    """Only native transport is replaced; run/_run and its guards stay real."""

    def __init__(self, state):
        super().__init__(app_dir=state.app, credential_store=state.credentials, mailbox=state.mailbox,
                         sessions=state.sessions, policy_resolver=lambda url: POLICY if url == URL else None)
        self.state = state

    def run(self, *args, **kwargs):
        self.state.deadlines.append((time.monotonic(), kwargs.get("deadline")))
        result = super().run(*args, **kwargs)
        self.state.account_results.append(result)
        return result

    def _submit(self, page, profile, kind, record, job_url, policy, deadline, **_kwargs):
        self.state.submits.append(kind)
        assert kind == "create_account", "This fixture must never recreate or guess a login"
        record.signup_submitted, record.signup_attempts = True, record.signup_attempts + 1
        self.credentials.save(HOST, profile.contact.email, record, namespace=policy.tenant_namespace)
        page.kind = "verify_email"


class GateAssistant:
    """A thin account-gate adapter; no fabricated application writes or readiness."""

    def __init__(self, settings):
        self.settings, self.answer_bank, self.policy = settings, AnswerBank(), TerraPolicy()

    def run(self, page, profile, job, *, accounts, account_approval, account_deadline, **_kwargs):
        account_profile = profile
        if self.settings.use_application_email and self.settings.application_email.strip():
            account_profile = profile.model_copy(update={"contact": profile.contact.model_copy(
                update={"email": self.settings.application_email.strip()})})
        result = accounts.run(page, account_profile, job.url, account_approval, deadline=account_deadline)
        completed = result.status in {"verified", "signed_in", "account_created"}
        return {"blocked": "fixture_account_step_completed_application_unfilled" if completed
                else "account_gate_requires_specific_job_review", "account_status": result.status,
                "plan": {}, "actions": [], "final_audits": [], "filled_claims": []}


class State:
    def __init__(self, app):
        self.app, self.credentials, self.mailbox, self.sessions = app, MemoryCredentials(), Mailbox(), Sessions()
        self.submits, self.account_results, self.deadlines, self.browser_calls = [], [], [], []
        self.profile = ProfileV2.model_validate({"contact": {"full_name": "Morgan Fixture", "email": EMAIL}})
        self.settings = CopilotSettings(automatic_employer_accounts=True, tailor_resume=False)
        (app / "profile.json").write_text(self.profile.model_dump_json())
        self.settings.save(app)

    @contextmanager
    def for_job(self, job, settings):
        self.browser_calls.append(job.url)
        email = effective_account_email(self.profile, settings)
        self.sessions.context_options(HOST, namespace=NAMESPACE, account_email=email)
        yield Page()

    def runner(self, *, enabled=True, provider=True):
        settings = self.settings.model_copy(update={"automatic_employer_accounts": enabled})
        settings.save(self.app)
        return AutopilotRunner(
            app_dir=self.app, discover=lambda: [JOB], score=lambda _job: True,
            browser_context=SimpleNamespace(for_job=lambda job: self.for_job(job, settings)),
            assistant=GateAssistant(settings), profile=self.profile,
            job_context=lambda job: JobContext(job.url, job.employer, job.role),
            settings=settings, accounts=TransportFlow(self) if provider else None,
            tracker=SubmissionTracker(self.app), retries=0, job_timeout_seconds=300,
            submit=lambda *_args: pytest.fail("Account resume attempted an application submit"),
        )

    def checkpoint(self):
        return json.loads((self.app / "autopilot-seen.json").read_text())

    def save_checkpoint(self, value):
        (self.app / "autopilot-seen.json").write_text(json.dumps(value))


@pytest.fixture
def pending(tmp_path, monkeypatch):
    state = State(tmp_path)

    def verify(page, *_args, **_kwargs):
        page.kind, page.authenticated = None, True

    monkeypatch.setattr("applypilot.accounts.signup.visit_verification_link", verify)
    summary = state.runner().run()
    assert len(summary.jobs) == 1 and summary.jobs[0].status == "waiting"
    assert summary.jobs[0].reason == "account_gate_requires_specific_job_review"
    assert state.account_results[-1].status == "verification_email_timeout"
    assert isinstance(state.credentials.record, CredentialRecord)
    assert state.credentials.record.state == "pending" and state.credentials.record.signup_submitted
    assert state.credentials.record.signup_attempts == 1 and state.submits == ["create_account"]
    return state


def test_pending_verification_resumes_through_reconstructed_runner_without_recreating(pending):
    state = pending
    issued, password = state.credentials.record.requested_at, state.credentials.record.password
    state.mailbox.ready = True
    summary = state.runner().run()
    assert len(summary.jobs) == 1, "Same-code pending verification was skipped before reaching AccountFlow"
    assert state.account_results[-1].status == "verified"
    assert summary.jobs[0].status == "waiting"  # No application control was filled.
    assert summary.jobs[0].reason == "fixture_account_step_completed_application_unfilled"
    assert state.submits == ["create_account"] and state.credentials.record.signup_attempts == 1
    assert state.credentials.record.requested_at == issued and state.credentials.record.password is password
    assert all(request.after == datetime.fromisoformat(issued) for request in state.mailbox.requests)
    assert state.sessions.saved == [(HOST, NAMESPACE, EMAIL)]
    assert state.sessions.lookups == [(HOST, NAMESPACE, EMAIL), (HOST, NAMESPACE, EMAIL)]
    for request, (started, original_deadline) in zip(state.mailbox.requests, state.deadlines):
        assert original_deadline is not None and request.deadline <= original_deadline
        assert request.deadline <= started + 120.1


def test_second_timeout_consumes_the_pending_request_resume_before_a_third_cycle(pending):
    state = pending
    issued = state.credentials.record.requested_at
    assert len(state.runner().run().jobs) == 1, "The one bounded pending-verification resume was not selected"
    assert state.account_results[-1].status == "verification_email_timeout"
    calls = len(state.browser_calls), len(state.mailbox.requests), len(state.account_results)
    assert state.runner().run().jobs == ()
    assert (len(state.browser_calls), len(state.mailbox.requests), len(state.account_results)) == calls
    assert state.submits == ["create_account"] and state.credentials.record.signup_attempts == 1
    assert state.credentials.record.requested_at == issued


def test_submit_cap_does_not_consume_a_later_account_resume_claim(pending):
    from hashlib import sha256

    from applypilot.autopilot.runner import JobResult

    runner = pending.runner()
    runner.settings = runner.settings.model_copy(update={"auto_submit": True, "daily_submit_cap": 1})
    first = Posting("first", "Invented", "Invented role", "https://jobs.lever.co/invented/role",
                    deadline="2027-01-01")
    runner.discover = lambda: [JOB, first]
    original_claims = pending.checkpoint().get("account_resume_claims", [])

    def process(job):
        assert job.job_id == first.job_id
        path = pending.app / "receipts" / "fixture.png"
        path.parent.mkdir()
        payload = b"fixture receipt screenshot"
        path.write_bytes(payload)
        receipt = {"confirmation_phrase": "Thank you for applying", "final_url": job.url,
                   "screenshot_path": str(path), "screenshot_sha256": sha256(payload).hexdigest()}
        runner.tracker.record(job, status="submit_attempted", reason="fixture", attempt_id="a" * 32)
        runner.tracker.record(job, status="submitted", reason="fixture", receipt=receipt, attempt_id="a" * 32)
        return JobResult(job.job_id, job.employer, job.role, "1/1", "submitted")

    runner._process = process
    assert [job.job_id for job in runner.run().jobs] == [first.job_id]
    assert pending.checkpoint().get("account_resume_claims", []) == original_claims
    assert len(pending.browser_calls) == len(pending.mailbox.requests) == 1


def test_pending_probe_is_read_only_opaque_and_keeps_requisition_query_identity(pending):
    state = pending
    flow = TransportFlow(state)
    before = len(state.submits), len(state.mailbox.requests), len(state.sessions.saved)
    record = state.credentials.record
    issued = record.requested_at
    binding = flow.pending_resume_binding(state.profile, URL)
    assert set(binding) == {"request_sha256"} and len(binding["request_sha256"]) == 64
    assert flow.pending_resume_binding(state.profile, URL) == binding
    assert record.requested_at == issued and record.signup_attempts == 1
    assert (len(state.submits), len(state.mailbox.requests), len(state.sessions.saved)) == before
    record.job_url = URL + "?requisitionId=other"
    assert flow.pending_resume_binding(state.profile, URL) is None


@pytest.mark.parametrize("enabled,provider", [(False, True), (True, False)])
def test_disabled_or_absent_account_provider_does_not_release_pending_work(pending, enabled, provider):
    state = pending
    state.mailbox.ready = True
    assert state.runner(enabled=enabled, provider=provider).run().jobs == ()
    assert len(state.mailbox.requests) == len(state.browser_calls) == 1


@pytest.mark.parametrize("status", ["human_only_authentication_required", "account_scope_changed", "verification_request_unbound", ""])
def test_manual_unknown_or_scope_account_status_keeps_review_hold(pending, status):
    state = pending
    checkpoint = state.checkpoint()
    checkpoint["postings"][-1]["result"]["account_status"] = status
    state.save_checkpoint(checkpoint)
    state.mailbox.ready = True
    assert state.runner().run().jobs == ()
    assert len(state.mailbox.requests) == len(state.browser_calls) == 1


@pytest.mark.parametrize("mismatch", ["job", "account", "tenant", "issued-time"])
def test_pending_resume_requires_original_request_job_account_and_tenant_binding(pending, mismatch):
    state = pending
    record = state.credentials.record
    if mismatch == "job":
        record.job_url = URL + "-different"
    elif mismatch == "issued-time":
        record.requested_at = ""
    else:
        state.credentials.rows.pop((HOST, EMAIL, NAMESPACE))
        key = (HOST, "different@example.test", NAMESPACE) if mismatch == "account" else (HOST, EMAIL, "other-tenant")
        state.credentials.rows[key] = record
    state.mailbox.ready = True
    assert state.runner().run().jobs == ()
    assert len(state.mailbox.requests) == len(state.browser_calls) == 1


@pytest.mark.parametrize("status", ["submit_attempted", "possibly_submitted", "held_for_review"])
def test_submission_ledger_still_precedes_account_resume(pending, status):
    state = pending
    SubmissionTracker(state.app).record(JOB, status=status, reason="fixture submit uncertainty")
    state.mailbox.ready = True
    assert state.runner().run().jobs == ()
    assert len(state.mailbox.requests) == len(state.browser_calls) == 1


def test_uncertain_seen_history_still_blocks_account_resume(pending):
    state = pending
    checkpoint = state.checkpoint()
    old = {**checkpoint["postings"][-1], "result": {**checkpoint["postings"][-1]["result"],
                                                    "reason": "submit_watch_unverified"}}
    checkpoint["postings"].insert(0, old)
    state.save_checkpoint(checkpoint)
    state.mailbox.ready = True
    assert state.runner().run().jobs == ()
    assert len(state.mailbox.requests) == len(state.browser_calls) == 1


def test_active_cycle_lock_prevents_even_account_resume_lookup_or_transport(pending):
    state = pending
    state.mailbox.ready = True
    calls = len(state.mailbox.requests), len(state.browser_calls), len(state.sessions.lookups)
    with (state.app / "autopilot.lock").open("rb") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            with pytest.raises(RunAlreadyActive):
                state.runner().run()
        finally:
            fcntl.flock(handle, fcntl.LOCK_UN)
    assert (len(state.mailbox.requests), len(state.browser_calls), len(state.sessions.lookups)) == calls


APPLICATION_EMAIL = "morgan+applications@example.test"


def application_email_pending(app, monkeypatch):
    state = State(app)
    state.settings = state.settings.model_copy(update={"use_application_email": True,
                                                      "application_email": "  Morgan+Applications@Example.Test  "})

    def verify(page, *_args, **_kwargs):
        page.kind, page.authenticated = None, True

    monkeypatch.setattr("applypilot.accounts.signup.visit_verification_link", verify)
    summary = state.runner().run()
    assert len(summary.jobs) == 1 and state.account_results[-1].status == "verification_email_timeout"
    record = state.credentials.load(HOST, APPLICATION_EMAIL, namespace=NAMESPACE)
    assert record.state == "pending" and record.signup_submitted and record.signup_attempts == 1
    assert state.credentials.record is None  # Original profile account A was not used.
    assert state.profile.contact.email == EMAIL
    return state, record


@pytest.mark.parametrize("old_original_signup", [False, True])
def test_application_email_resume_claims_only_the_executing_account_request(tmp_path, monkeypatch, old_original_signup):
    state, executing = application_email_pending(tmp_path, monkeypatch)
    original_profile, original_bytes = state.profile.model_dump(mode="json"), (state.app / "profile.json").read_bytes()
    issued, password = executing.requested_at, executing.password
    account_profile = state.profile.model_copy(update={"contact": state.profile.contact.model_copy(
        update={"email": APPLICATION_EMAIL})})
    flow = TransportFlow(state)
    executing_hash = flow.pending_resume_binding(account_profile, URL)["request_sha256"]
    old_hash, old_record = None, None
    if old_original_signup:
        old_record = replace(executing, password=SecretPassword("fictional-original-account-password"),
                             requested_at=(datetime.fromisoformat(issued) - timedelta(days=1)).isoformat())
        state.credentials.save(HOST, EMAIL, old_record, namespace=NAMESPACE)
        old_hash = flow.pending_resume_binding(state.profile, URL)["request_sha256"]
        assert old_hash != executing_hash
    state.mailbox.ready = True
    summary = state.runner().run()
    assert len(summary.jobs) == 1 and state.account_results[-1].status == "verified"
    assert summary.jobs[0].status == "waiting"  # No downstream application-ready claim.
    assert state.checkpoint()["account_resume_claims"] == [executing_hash]
    assert old_hash not in state.checkpoint()["account_resume_claims"]
    assert state.submits == ["create_account"] and executing.signup_attempts == 1
    assert executing.requested_at == issued and executing.password is password
    assert all(request.recipient == APPLICATION_EMAIL and request.after == datetime.fromisoformat(issued)
               for request in state.mailbox.requests)
    assert state.sessions.saved == [(HOST, NAMESPACE, APPLICATION_EMAIL)]
    assert state.sessions.lookups == [(HOST, NAMESPACE, APPLICATION_EMAIL)] * 2
    assert state.profile.model_dump(mode="json") == original_profile
    assert (state.app / "profile.json").read_bytes() == original_bytes
    if old_record is not None:
        assert old_record.state == "pending" and old_record.signup_attempts == 1


def test_divergent_actual_assistant_account_identity_does_not_claim_or_resume(tmp_path, monkeypatch):
    state, executing = application_email_pending(tmp_path, monkeypatch)
    issued = executing.requested_at
    before = (state.app / "autopilot-seen.json").read_bytes()
    runner = state.runner()
    runner.assistant.settings = runner.assistant.settings.model_copy(
        update={"application_email": "different-executing-account@example.test"})
    state.mailbox.ready = True
    assert runner.run().jobs == ()
    assert (state.app / "autopilot-seen.json").read_bytes() == before
    assert state.checkpoint().get("account_resume_claims", []) == []
    assert len(state.mailbox.requests) == len(state.browser_calls) == len(state.account_results) == 1
    assert state.sessions.lookups == [(HOST, NAMESPACE, APPLICATION_EMAIL)] and not state.sessions.saved
    assert state.submits == ["create_account"] and executing.signup_attempts == 1
    assert executing.requested_at == issued and executing.state == "pending"
    assert state.profile.contact.email == EMAIL
