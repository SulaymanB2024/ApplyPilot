# SPDX-License-Identifier: AGPL-3.0-only
"""Offline qualification fixtures for complete account-backed applications.

Every browser request is intercepted. The provider-shaped pages and request
models are invented fixtures, not assertions about a current public employer.
"""
from __future__ import annotations

import json
import re
import sys
from contextlib import contextmanager
from datetime import timedelta
from email.message import EmailMessage
from urllib.parse import parse_qs, urlsplit

import pytest

from applypilot.accounts import AccountFlow, FileCredentialStore, SessionStore
from applypilot.accounts.model_mailbox import ModelMailBatch, ModelMailMessage, ModelMailbox
from applypilot.answers import AnswerBank
from applypilot.autopilot import readiness, runtime
from applypilot.autopilot.employer_policy import account_namespace, configure_account_policy
from applypilot.autopilot.runner import AutopilotRunner, Posting
from applypilot.autopilot.submit import SubmissionTracker, _today
from applypilot.copilot.service import FormAssistant, JobContext
from applypilot.copilot.settings import CopilotSettings
from applypilot.platforms import resolve_platform
from applypilot.profile_v2 import ProfileV2
from applypilot.workflow import WorkflowStore

pytestmark = pytest.mark.skipif(sys.platform != "linux", reason="native browser qualification runs in Cloud")

# Reserved .invalid identity: no real mailbox, employer or connector is used.
EMAIL = "morgan@qualification.invalid"
OTP = "654321"
SENDER = "mail.qualification.invalid"
PROFILE = ProfileV2(contact={"first_name": "Morgan", "last_name": "Fixture", "email": EMAIL})


class ProviderFixture:
    def __init__(self, platform):
        self.platform = platform
        if platform == "workday":
            self.origin = "https://acme.wd5.myworkdayjobs.com"
            self.prefix = "/en-US/External"
            self.jobs = [Posting("offline-" + posting, "Acme Fixture", "Fixture Engineer",
                                 self.origin + self.prefix + "/job/Austin/Engineer_" + posting)
                         for posting in ("R123", "R124")]
            self.create = self.origin + self.prefix + "/createAccount"
            self.home = self.origin + self.prefix + "/userHome"
        else:
            self.origin = "https://jobs.smartrecruiters.com"
            self.prefix = "/oneclick-ui/company/acme"
            self.jobs = [Posting("offline-" + posting, "Acme Fixture", "Fixture Engineer",
                                 self.origin + self.prefix + "/publication/" + posting)
                         for posting in ("11111111-1111-4111-8111-111111111111",
                                         "22222222-2222-4222-8222-222222222222")]
            self.create = self.origin + self.prefix + "/register"
            # A reviewed auth destination can render Candidate Home after login.
            self.home = self.origin + self.prefix + "/login"
        self.verify = self.origin + self.prefix + "/verify"
        self.host = urlsplit(self.origin).hostname
        self.auth_posts, self.application_posts, self.job_gets = [], [], []
        self.unexpected_writes, self.mail_requests, self.snapshots, self.restored = [], [], [], []

    def workday_ids(self, job):
        suffix = resolve_platform(job.url).posting_id.removeprefix("R")
        return "a" * 29 + suffix, "b" * 29 + suffix

    def endpoint(self, job):
        posting = resolve_platform(job.url).posting_id
        if self.platform == "workday":
            return self.origin + "/wday/cxs/acme/jobapplication/" + self.workday_ids(job)[1] + "/finalize"
        return self.origin + "/oneclick-ui/api/company/acme/publication/" + posting + "/application"

    def configure(self, app_dir):
        return configure_account_policy(app_dir, resolve_platform(self.jobs[0].url), {
            "sender_domains": [SENDER], "allowed_terms": [], "otp_pattern": r"Code: (\d{6})",
            "verification_links": [{"host": self.host, "path_pattern": re.escape(self.prefix + "/verify")}],
        })

    def fetch_mail(self, request, *, timeout_seconds):
        assert timeout_seconds > 0
        self.mail_requests.append(request)
        received = request.after + timedelta(seconds=1)
        message = EmailMessage()
        message["From"], message["To"] = "accounts@" + SENDER, EMAIL
        message["Subject"] = "Verify your email"
        message["Date"] = received.strftime("%a, %d %b %Y %H:%M:%S %z")
        message["Authentication-Results"] = "dkim=pass; dmarc=pass"
        message.set_content("Code: " + OTP)
        return ModelMailBatch(EMAIL, (ModelMailMessage("offline-source-7", message.as_bytes(), received),))

    def create_page(self):
        return """<!doctype html><title>Offline account fixture</title><h1>Create Account</h1>
          <form method=post action=%s>
            <label for=account-email>Email</label><input id=account-email name=email type=email required>
            <label for=account-password>Password</label><input id=account-password name=password type=password required>
            <label for=confirm-password>Confirm password</label><input id=confirm-password name=confirmPassword type=password required>
            <button type=submit>Create Account</button>
          </form>""" % json.dumps(self.create)

    def verify_page(self):
        return """<!doctype html><h1>Verify your email</h1><form method=post action=%s>
          <label for=verification-code>Verification code</label>
          <input id=verification-code name=verificationCode autocomplete=one-time-code required>
          <button type=submit>Verify email</button></form>""" % json.dumps(self.verify)

    def application_page(self, job):
        marker = ('data-automation-id="applyFlowPage"' if self.platform == "workday"
                  else 'data-test="application-form"')
        prefix = "/wday/cxs/acme"
        if self.platform == "workday":
            posting, draft = self.workday_ids(job)
            listing = prefix + "/External/job/Austin/Engineer_" + resolve_platform(job.url).posting_id
            draft_endpoint = prefix + '/jobpostings/' + posting + '/jobapplications'
            init = f"""fetch({json.dumps(listing)}).then(response=>response.json()).then(body=>{{
              if(body.jobPostingInfo.id!=={json.dumps(posting)}) throw new Error('Wrong fixture posting');
              return send({json.dumps(draft_endpoint)}, {{}});
            }}).then(response=>response.json()).then(body=>{{
              if(body.id!=={json.dumps(draft)}) throw new Error('Wrong fixture draft');
              session=body.sessionId;
            }})"""
            stage = json.dumps(prefix + "/jobapplication/" + draft)
        else:
            init, stage = "Promise.resolve()", "null"
        confirmation = "" if self.platform == "workday" else job.url + "/success"
        return """<!doctype html><title>Offline application fixture</title><h1>Fixture Engineer</h1>
          <div %s><section id=first-step>
            <h2>My information</h2>
            <label for=firstName>First name</label><input id=firstName name=firstName required>
            <label for=lastName>Last name</label><input id=lastName name=lastName required>
            <button id=next type=button>Next</button>
          </section><section id=second-step hidden>
            <h2>Contact information</h2>
            <label for=email>Email</label><input id=email name=email type=email required>
            <button id=final-submit type=button>Submit application</button>
          </section></div><script>
            window.nextCount=0;window.submitCount=0;
            let session=null;
            const send=(url, body)=>fetch(url,{method:'POST',headers:{'Content-Type':'application/json',
              ...(session && url.includes('/jobapplication/') ? {'X-Cxs-Session-Id':session} : {})},body:JSON.stringify(body)});
            const initial=%s;
            const stage=%s;
            const names=()=>({firstName:document.querySelector('#firstName').value,
              lastName:document.querySelector('#lastName').value});
            document.querySelector('#next').onclick=async()=>{
              if(!document.querySelector('#firstName').checkValidity() ||
                 !document.querySelector('#lastName').checkValidity()) return;
              await initial;
              if(stage) await send(stage+'/name',names());
              window.nextCount++;document.querySelector('#first-step').hidden=true;
              document.querySelector('#second-step').hidden=false;
            };
            document.querySelector('#email').oninput=async (event)=>{
              if(stage) await send(stage+'/emailaddress',{email:event.target.value});
            };
            document.querySelector('#final-submit').onclick=async()=>{
              const body=stage ? {} : {profile:{...names(),email:document.querySelector('#email').value},
                answers:[],metadata:{},consent:true,consentDecision:{}};
              const response=await send(%s,body);
              if(response.ok) {
                window.submitCount++;
                const confirmation=%s;
                if(confirmation) {
                  history.pushState({},'',confirmation);
                }
                document.body.innerHTML='<h1>Thank you for applying!</h1>';
              }
            };
          </script>""" % (marker, init, stage, json.dumps(self.endpoint(job)), json.dumps(confirmation))

    def route(self, route):
        request = route.request
        if request.method == "GET":
            if self.platform == "workday" and "/wday/cxs/acme/External/job/" in request.url:
                job = next(job for job in self.jobs if request.url.endswith(job.url.split('/job/')[1]))
                body = {"jobPostingInfo": {"id": self.workday_ids(job)[0],
                                          "jobReqId": resolve_platform(job.url).posting_id, "externalUrl": job.url}}
                route.fulfill(status=200, json=body)
                return
            job = next((job for job in self.jobs if request.url == job.url), None)
            if job is not None:
                authenticated = "qualification_session=bound" in request.all_headers().get("cookie", "")
                self.job_gets.append((job.url, authenticated))
                route.fulfill(status=200, content_type="text/html",
                              body=self.application_page(job) if authenticated else self.create_page())
                return
            if request.url == self.home:
                route.fulfill(status=200, content_type="text/html",
                              body="<h1>Candidate Home</h1><button type=button>Sign out</button>")
                return
        elif request.method == "POST":
            if request.url == self.create:
                # Do not retain or print generated passwords, even in a fixture.
                self.auth_posts.append("create")
                route.fulfill(status=200, content_type="text/html", body=self.verify_page())
                return
            if request.url == self.verify:
                assert parse_qs(request.post_data or "").get("verificationCode") == [OTP]
                self.auth_posts.append("verify")
                # Use a new browser navigation so the offline route intercepts
                # the home GET as well as this POST. Playwright skips later hops
                # of the same HTTP redirect chain.
                route.fulfill(status=200, headers={"Content-Type": "text/html",
                              "Set-Cookie": "qualification_session=bound; Path=/; Secure; HttpOnly; SameSite=Lax"},
                              body="<h1>Verify your email</h1><script>location.replace(%s)</script>" % json.dumps(self.home))
                return
            if self.platform == "workday":
                for job in self.jobs:
                    posting, draft = self.workday_ids(job)
                    if request.url.endswith(f"/jobpostings/{posting}/jobapplications"):
                        route.fulfill(status=200, json={"id": draft, "sessionId": "bound-session"})
                        return
                    if any(request.url.endswith(f"/jobapplication/{draft}/{section}") for section in ("name", "emailaddress")):
                        route.fulfill(status=200, json=json.loads(request.post_data))
                        return
            job = next((job for job in self.jobs if request.url == self.endpoint(job)), None)
            if job is not None:
                self.application_posts.append((job.job_id, json.loads(request.post_data or "")))
                route.fulfill(status=200, json=({"id": self.workday_ids(job)[1]} if self.platform == "workday"
                                                else {"success": True}))
                return
        if request.method not in {"GET", "HEAD", "OPTIONS"}:
            self.unexpected_writes.append(request.url)
        route.abort()


@pytest.fixture
def browser(monkeypatch):
    from playwright.sync_api import sync_playwright

    monkeypatch.setenv("PYTHON_KEYRING_BACKEND", "keyring.backends.fail.Keyring")
    monkeypatch.delenv("APPLYPILOT_KEYCHAIN", raising=False)
    monkeypatch.delenv("APPLYPILOT_NO_SUBMIT", raising=False)
    with sync_playwright() as playwright:
        instance = playwright.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
        yield instance
        instance.close()


@pytest.mark.parametrize("platform", ["workday", "smartrecruiters"])
@pytest.mark.parametrize('one_cycle', [True, False])
def test_account_mail_application_submit_session_reuse_and_restart_are_composed(
    browser, tmp_path, monkeypatch, platform, one_cycle,
):
    site = ProviderFixture(platform)
    site.configure(tmp_path)
    settings = CopilotSettings(auto_submit=True, daily_submit_cap=3, automatic_employer_accounts=True,
                              tailor_resume=False, unconfirmed_submission_policy="quarantine_and_continue")
    settings.save(tmp_path)
    with WorkflowStore(tmp_path / "workflow.sqlite3"):
        pass
    # This test qualifies the mechanical pipeline under a fixture-only policy;
    # it does not manufacture a production accuracy measurement.
    monkeypatch.setattr(readiness, "state", lambda *_a, **_k: {"enabled": True})
    staging = {}
    if platform == 'workday':
        from applypilot.autopilot.workday_submission import WorkdaySubmissionEvidence

        original = WorkdaySubmissionEvidence.matches_fields

        def check_staging(evidence, fields):
            staging.update(posting=bool(evidence.posting), draft=bool(evidence.draft), invalid=evidence.invalid,
                           pending=len(evidence.pending), sections=sorted(evidence.sections),
                           matched=[bool(evidence._matches_field(field)) for field in fields])
            return original(evidence, fields)

        monkeypatch.setattr(WorkdaySubmissionEvidence, 'matches_fields', check_staging)

    @contextmanager
    def offline_browser(storage_state=None):
        site.restored.append(storage_state is not None)
        context = browser.new_context(service_workers="block", ignore_https_errors=False,
                                      **({"storage_state": storage_state} if storage_state is not None else {}))
        page = context.new_page()
        page.set_default_timeout(2500)
        page.route("**/*", site.route)
        try:
            yield page
            site.snapshots.append(page.evaluate("({next:window.nextCount,submit:window.submitCount})"))
        finally:
            context.close()

    monkeypatch.setattr(runtime, "_browser", offline_browser)

    def diagnostics(summary):
        return {"account_statuses": [result.account_status for result in summary.jobs],
                "auth_posts": len(site.auth_posts), "mail_requests": len(site.mail_requests),
                "job_gets": len(site.job_gets), "application_posts": len(site.application_posts),
                "unexpected_writes": len(site.unexpected_writes), "staging": staging}

    def runner(jobs):
        browsers = runtime.EmployerBrowserFactory(tmp_path, accounts_enabled=True, account_email=lambda: EMAIL)
        accounts = AccountFlow(app_dir=tmp_path, policy_resolver=browsers.account_policy,
                               mailbox=ModelMailbox(site.fetch_mail, identity=EMAIL))
        assistant = FormAssistant(answer_bank=AnswerBank(tmp_path / "answers.json"), settings=settings, app_dir=tmp_path)
        return AutopilotRunner(app_dir=tmp_path, discover=lambda: jobs, score=lambda _job: True,
                               browser_context=browsers, assistant=assistant, profile=PROFILE,
                               job_context=lambda job: JobContext(job.url, job.employer, job.role), accounts=accounts,
                               tracker=SubmissionTracker(tmp_path), settings=settings, retries=0)

    first = runner(site.jobs if one_cycle else site.jobs[:1]).run()
    assert [(result.job_id, result.status, result.reason) for result in first.jobs] == [
        (job.job_id, "submitted", "confirmation_detected") for job in (site.jobs if one_cycle else site.jobs[:1])
    ], diagnostics(first)
    results = list(first.jobs)
    if not one_cycle:
        second = runner(site.jobs).run()
        assert [(result.job_id, result.status, result.reason) for result in second.jobs] == [
            (site.jobs[1].job_id, "submitted", "confirmation_detected")], diagnostics(second)
        results.extend(second.jobs)
    assert all(result.verified_fields == 3 and result.receipt_path for result in results)
    assert site.restored == [False, True]
    assert site.job_gets == [(site.jobs[0].url, False), (site.jobs[0].url, True), (site.jobs[1].url, True)]
    assert site.auth_posts == ["create", "verify"] and len(site.mail_requests) == 1
    assert site.snapshots == [{"next": 1, "submit": 1}] * 2
    assert site.unexpected_writes == []
    payload = {} if platform == "workday" else {
        "profile": {"firstName": "Morgan", "lastName": "Fixture", "email": EMAIL}, "answers": [],
        "metadata": {}, "consent": True, "consentDecision": {}}
    assert site.application_posts == [(job.job_id, payload) for job in site.jobs]
    namespace = account_namespace(resolve_platform(site.jobs[0].url))
    assert namespace == account_namespace(resolve_platform(site.jobs[1].url))
    record = FileCredentialStore(tmp_path).load(site.host, EMAIL, namespace=namespace)
    assert record.state == "active" and record.signup_attempts == 1
    assert SessionStore(tmp_path).exists(site.host, namespace=namespace, account_email=EMAIL)
    ledger = SubmissionTracker(tmp_path)
    assert [row["status"] for row in ledger.records] == ["submit_attempted", "submitted"] * 2
    assert ledger.attempts_on(_today()) == 2
    assert len({row["attempt_id"] for row in ledger.records}) == 2

    again = runner(site.jobs).run()
    assert again.jobs == ()
    assert site.restored == [False, True] and len(site.application_posts) == 2
    assert SubmissionTracker(tmp_path).attempts_on(_today()) == 2
