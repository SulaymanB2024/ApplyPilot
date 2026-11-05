# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Pure account/mailbox/runtime checks; no browser, inbox, or OS keychain."""
from __future__ import annotations

import json
import stat
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from types import SimpleNamespace

import pytest
from typer.testing import CliRunner

from applypilot.accounts import cli as accounts_cli, email_verify
from applypilot.accounts.credentials import CredentialRecord, FileCredentialStore, SecretPassword, generate_password
from applypilot.accounts.email_verify import (
    ImapMailbox,
    ImapSettings,
    VerificationLinkRule,
    VerificationMessage,
    VerificationRequest,
    parse_verification_message,
    save_imap_settings,
)
from applypilot.accounts.identity import normalize_account_email
from applypilot.accounts.sessions import SessionStore
from applypilot.accounts.signup import _SURFACE, AccountFlow, AccountPolicy

AFTER = datetime(2026, 11, 4, 12, tzinfo=timezone.utc)
JOB = "https://employer.example/jobs/42"
RULE = VerificationLinkRule("employer.example", r"/tenant/acme/verify")
APPROVAL = {"approved": True, "job_url": JOB, "account_step_allowed": True}
PROFILE = SimpleNamespace(contact=SimpleNamespace(email="morgan@example.test", first_name="Morgan", last_name="Example"))
POLICY = AccountPolicy(("employer.example",), ("employer.example",), ("mail.employer.example",), (RULE,),
                       otp_pattern=r"Code: (\d{6})", url_validator=lambda url, _phase: url == JOB or RULE.allows(url))


def _request(**updates):
    base = VerificationRequest("morgan@example.test", "employer.example", AFTER,
                               ("mail.employer.example",), (RULE,), otp_pattern=r"Code: (\d{6})")
    return replace(base, **updates)


def _mail(body="https://employer.example/tenant/acme/verify?token=fixture", *, to="morgan@example.test",
          sender="accounts@mail.employer.example", date=AFTER + timedelta(seconds=1), subject="Verify your email"):
    message = EmailMessage()
    message["To"], message["From"], message["Date"], message["Subject"] = to, sender, date, subject
    message.set_content(body)
    return message.as_bytes()


def test_encrypted_vault_roundtrip_pending_state_without_keyring(tmp_path, monkeypatch):
    import keyring
    monkeypatch.setattr(keyring, "get_password", lambda *_a: pytest.fail("Keychain read"))
    monkeypatch.setattr(keyring, "set_password", lambda *_a: pytest.fail("Keychain write"))
    store = FileCredentialStore(tmp_path)
    assert store.load("employer.example", PROFILE.contact.email) is None
    assert not store.directory.exists()
    password = generate_password()
    record = CredentialRecord(password, signup_submitted=True, signup_attempts=1,
                              requested_at=AFTER.isoformat(), job_url=JOB)
    store.save("employer.example", PROFILE.contact.email, record)
    recovered = FileCredentialStore(tmp_path).load("EMPLOYER.EXAMPLE", PROFILE.contact.email)
    assert recovered.password.reveal() == password.reveal()
    assert recovered.state == "pending" and recovered.signup_submitted and recovered.signup_attempts == 1
    assert password.reveal() not in repr(recovered)
    assert password.reveal().encode() not in store.path.read_bytes()
    assert PROFILE.contact.email.encode() not in store.path.read_bytes()
    assert stat.S_IMODE(store.directory.stat().st_mode) == 0o700
    assert stat.S_IMODE(store.key_path.stat().st_mode) == stat.S_IMODE(store.path.stat().st_mode) == 0o600
    store.forget("employer.example", PROFILE.contact.email)
    assert store.load("employer.example", PROFILE.contact.email) is None


def test_vault_does_not_replace_missing_or_corrupt_key(tmp_path):
    store = FileCredentialStore(tmp_path)
    store.save("employer.example", "a@b.test", CredentialRecord(generate_password()))
    encrypted = store.path.read_bytes()
    store.key_path.unlink()
    with pytest.raises(ValueError, match="account_vault_unreadable"):
        store.load("employer.example", "a@b.test")
    assert not store.key_path.exists() and store.path.read_bytes() == encrypted


def test_vault_rejects_symlink_and_loose_secret_permissions(tmp_path):
    store = FileCredentialStore(tmp_path)
    store.save("employer.example", "a@b.test", CredentialRecord(generate_password()))
    store.key_path.chmod(0o644)
    with pytest.raises(ValueError, match="account_vault_unreadable"):
        store.load("employer.example", "a@b.test")
    linked = tmp_path / "linked"
    linked.mkdir()
    (linked / "accounts").symlink_to(store.directory, target_is_directory=True)
    with pytest.raises(ValueError, match="directory_invalid"):
        FileCredentialStore(linked).load("employer.example", "a@b.test")


@pytest.mark.parametrize("link", [
    "http://employer.example/tenant/acme/verify", "https://employer.example.evil.test/tenant/acme/verify",
    "https://user@employer.example/tenant/acme/verify", "https://employer.example:444/tenant/acme/verify",
    "https://employer.example/tenant/other/verify", "https://employer.example/jobs/42/submit",
])
def test_verification_url_rejects_wrong_scheme_host_tenant_path_credentials_and_port(link):
    assert not RULE.allows(link)
    assert parse_verification_message(_mail(link), _request()) is None


@pytest.mark.parametrize("change", [
    {"to": "someone@example.test"}, {"sender": "fake@evil.test"},
    {"date": AFTER - timedelta(seconds=1)}, {"subject": "Your application receipt"},
])
def test_verification_mail_requires_recipient_sender_request_time_and_subject(change):
    assert parse_verification_message(_mail(**change), _request()) is None


def test_verification_mail_requires_one_allowed_link_or_code_and_redacts_results():
    link = "https://employer.example/tenant/acme/verify?token=private-fixture"
    result = parse_verification_message(_mail(link), _request(), uid="7")
    assert result.link == link and "private-fixture" not in repr(result)
    assert parse_verification_message(_mail(link + "\n" + link + "2"), _request()) is None
    assert parse_verification_message(_mail("Code: 123456\nCode: 234567"), _request()) is None
    code = parse_verification_message(_mail("Code: 123456"), _request())
    assert code.code.reveal() == "123456" and "123456" not in repr(code)
    assert parse_verification_message(_mail("Code: 123456", sender="a@sub.mail.employer.example"), _request()) is None


def test_verification_uses_internal_delivery_time_and_rejects_explicit_auth_failure():
    raw = _mail()
    stale = b'1 (UID 7 INTERNALDATE "04-Nov-2026 11:59:00 +0000")'
    assert parse_verification_message(raw, _request(), metadata=stale) is None
    message = EmailMessage()
    message.set_content("https://employer.example/tenant/acme/verify")
    for name, value in (("To", "morgan@example.test"), ("From", "a@mail.employer.example"),
                        ("Date", AFTER + timedelta(seconds=1)), ("Subject", "Verify your email"),
                        ("Authentication-Results", "mx.example; dmarc=fail")):
        message[name] = value
    assert parse_verification_message(message.as_bytes(), _request()) is None


def test_verification_requires_explicit_policy_not_a_tenant_hostname():
    with pytest.raises(ValueError, match="policy_unconfigured"):
        VerificationRequest("morgan@example.test", "employer.example", AFTER, ())


def test_imap_settings_explicit_app_env_and_encrypted_setup(tmp_path, monkeypatch):
    monkeypatch.delenv("APPLYPILOT_IMAP_HOST", raising=False)
    monkeypatch.delenv("APPLYPILOT_IMAP_USER", raising=False)
    monkeypatch.delenv("APPLYPILOT_IMAP_PASSWORD", raising=False)
    assert ImapSettings.from_environment(tmp_path, environ={}) is None
    (tmp_path / ".env").write_text("APPLYPILOT_IMAP_HOST=imap.example.test\nAPPLYPILOT_IMAP_USER=morgan@example.test\n"
                                  "APPLYPILOT_IMAP_PASSWORD=private-test-password\n")
    settings = ImapSettings.from_environment(tmp_path, environ={})
    assert settings.host == "imap.example.test" and settings.password.reveal() == "private-test-password"
    assert "private-test-password" not in repr(settings)
    (tmp_path / ".env").unlink()
    save_imap_settings("imap.example.test", "morgan@example.test", "encrypted-fixture", app_dir=tmp_path)
    mailbox = ImapMailbox(app_dir=tmp_path)
    assert mailbox.configured and mailbox.settings.password.reveal() == "encrypted-fixture"
    assert b"encrypted-fixture" not in (tmp_path / "accounts" / "credentials.enc").read_bytes()


@pytest.mark.parametrize("accepted", [True, False])
def test_email_setup_validates_readonly_access_before_saving(tmp_path, monkeypatch, accepted):
    import imaplib

    class SetupMailbox:
        def __enter__(self):
            return self

        def __exit__(self, *_args):
            pass

        def login(self, user, password):
            assert (user, password) == ("morgan@example.test", "private-fixture")
            if not accepted:
                raise imaplib.IMAP4.error("private-fixture")
            return "OK", []

        def select(self, mailbox, readonly):
            assert (mailbox, readonly) == ("INBOX", True)
            return "OK", []

    monkeypatch.setattr(accounts_cli.config, "APP_DIR", tmp_path)
    monkeypatch.setattr(accounts_cli.getpass, "getpass", lambda _: "private-fixture")
    monkeypatch.setattr(email_verify.imaplib, "IMAP4_SSL", lambda *_a, **_kw: SetupMailbox())
    for key in ("HOST", "USER", "PASSWORD"):
        monkeypatch.delenv(f"APPLYPILOT_IMAP_{key}", raising=False)
    runner = CliRunner()
    result = runner.invoke(accounts_cli.accounts_app, [
        "setup-email", "--host", "imap.example.test", "--user", "morgan@example.test",
    ])
    assert result.exit_code == (0 if accepted else 1)
    assert "private-fixture" not in result.output
    assert ImapMailbox(app_dir=tmp_path).configured is accepted
    status = runner.invoke(accounts_cli.accounts_app, ["email-status", "--check"])
    assert status.exit_code == (0 if accepted else 1)
    assert ("reachable read-only" if accepted else "not configured") in status.output


class FakeImap:
    def __init__(self, calls, raw):
        self.calls, self.raw = calls, raw
    def __enter__(self):
        return self
    def __exit__(self, *_args):
        return None
    def login(self, *_args):
        self.calls.append("login")
    def select(self, box, *, readonly):
        self.calls.append(("select", box, readonly))
        return "OK", []
    def uid(self, command, *args):
        self.calls.append((command, *args))
        if command == "search":
            return "OK", [b"7"]
        metadata = b'1 (UID 7 INTERNALDATE "04-Nov-2026 12:00:01 +0000")'
        return "OK", [(metadata, self.raw)]


def test_imap_reads_only_matching_headers_then_uid_peek_and_readonly_mailbox():
    calls = []
    settings = ImapSettings("imap.example.test", "morgan@example.test", SecretPassword("fixture"))
    mailbox = ImapMailbox(settings, mailbox_factory=lambda *_a, **_k: FakeImap(calls, _mail()))
    assert mailbox.wait_for_verification(_request()).uid == "7"
    assert ("select", "INBOX", True) in calls
    fetches = [row[-1] for row in calls if isinstance(row, tuple) and row[0] == "fetch"]
    assert len(fetches) == 2 and all("BODY.PEEK[" in value for value in fetches)
    assert "HEADER.FIELDS" in fetches[0]
    calls.clear()
    mailbox.factory = lambda *_a, **_k: FakeImap(calls, _mail(to="other@example.test"))
    assert mailbox._poll(_request(), mailbox.clock() + 3) is None
    assert len([row for row in calls if isinstance(row, tuple) and row[0] == "fetch"]) == 1


@pytest.mark.parametrize("requested_wait,deadline,expected", [(500, 999, 120), (120, 5, 5), (2, 999, 2)])
def test_mailbox_polling_never_renews_deadline_or_exceeds_two_minutes(requested_wait, deadline, expected):
    now = [0.0]
    settings = ImapSettings("imap.example.test", "morgan@example.test", SecretPassword("fixture"))
    mailbox = ImapMailbox(settings, clock=lambda: now[0], sleep=lambda seconds: now.__setitem__(0, now[0] + seconds),
                          max_wait_seconds=requested_wait)
    mailbox._poll = lambda *_args: None
    with pytest.raises(RuntimeError, match="verification_email_timeout"):
        mailbox.wait_for_verification(_request(deadline=deadline))
    assert now[0] == expected


def test_expired_mail_deadline_performs_no_connection():
    settings = ImapSettings("imap.example.test", "morgan@example.test", SecretPassword("fixture"))
    mailbox = ImapMailbox(settings, clock=lambda: 0, mailbox_factory=lambda *_a, **_k: pytest.fail("expired connection"))
    with pytest.raises(RuntimeError, match="verification_email_timeout"):
        mailbox.wait_for_verification(_request(deadline=0))


def test_imap_updates_socket_timeout_before_each_operation_with_remaining_budget():
    now, timeouts = [0.0], []
    class SlowImap(FakeImap):
        sock = SimpleNamespace(settimeout=lambda seconds: timeouts.append(seconds))
        def login(self, *_args):
            now[0] += 2
        def select(self, *_args, **_kwargs):
            now[0] += 1
            return "OK", []
    settings = ImapSettings("imap.example.test", "morgan@example.test", SecretPassword("fixture"))
    mailbox = ImapMailbox(settings, clock=lambda: now[0], mailbox_factory=lambda *_a, **_k: SlowImap([], _mail()))
    with pytest.raises(RuntimeError, match="verification_email_timeout"):
        mailbox._poll(_request(), 3)
    assert timeouts == [3, 1] and now[0] == 3


def test_session_filters_cross_tenant_storage_and_restores_without_secret_output(tmp_path):
    class Context:
        def storage_state(self, *, path, indexed_db):
            assert indexed_db is True
            with open(path, "w") as output:
                json.dump({"cookies": [{"name": "auth", "value": "private", "domain": "employer.example"},
                                       {"name": "other", "value": "third-party", "domain": "other.test"}],
                           "origins": [{"origin": "https://employer.example", "localStorage": []},
                                       {"origin": "https://other.test", "localStorage": []}]}, output)
    store = SessionStore(tmp_path)
    path = store.save(Context(), "employer.example", account_email=PROFILE.contact.email)
    envelope = json.loads(path.read_text())
    state = envelope["storage_state"]
    assert len(state["cookies"]) == len(state["origins"]) == 1
    assert store.context_options("employer.example", account_email=PROFILE.contact.email) == {"storage_state": state}
    page = SimpleNamespace(context=SimpleNamespace(add_cookies=lambda rows: state.__setitem__("restored", rows)),
                           add_init_script=lambda script: state.__setitem__("script", script))
    assert store.restore(page, "employer.example", account_email=PROFILE.contact.email)
    assert state["restored"] == state["cookies"] and "location.hostname" in state["script"]
    state["cookies"][0]["domain"] = "evil.test"
    envelope["storage_state"] = {"cookies": state["cookies"], "origins": []}
    path.write_text(json.dumps(envelope))
    with pytest.raises(ValueError, match="scope_invalid"):
        store.context_options("employer.example", account_email=PROFILE.contact.email)


class MemoryCredentials:
    def __init__(self, record=None):
        self.record = record
    def load(self, *_args, **_kwargs):
        return self.record
    def save(self, _host, _email, record, **_kwargs):
        self.record = record
    def forget(self, *_args, **_kwargs):
        self.record = None


class FakePage:
    frames = ()
    context = None
    url = JOB
    def __init__(self, kind="create_account", authenticated=False):
        self.kind, self.authenticated = kind, authenticated
    def evaluate(self, script):
        return self.kind if script == _SURFACE else self.authenticated


class FakeMailbox:
    def __init__(self, configured=True):
        self.configured, self.requests = configured, []
    def wait_for_verification(self, request):
        self.requests.append(request)
        return VerificationMessage("1", AFTER, "https://employer.example/tenant/acme/verify")


class ModelFlow(AccountFlow):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.submits = []
    def _switch(self, *_args):
        return False
    def _submit(self, page, profile, kind, record, job_url, policy, deadline, **_kwargs):
        self.submits.append(kind)
        if kind == "create_account":
            record.signup_submitted, record.signup_attempts = True, record.signup_attempts + 1
            self.credentials.save("employer.example", profile.contact.email, record)
        page.kind = "verify_email" if kind == "create_account" else None
        page.authenticated = kind == "sign_in"


def _flow(tmp_path, **kwargs):
    class Sessions:
        def __init__(self):
            self.saved = []
        def save(self, _context, host, *, namespace, account_email):
            assert normalize_account_email(account_email) == account_email
            self.saved.append((host, namespace, account_email))
    return ModelFlow(app_dir=tmp_path, sessions=Sessions(), **kwargs)


def test_unconfigured_mailbox_and_missing_existing_credentials_do_not_create(tmp_path):
    flow = _flow(tmp_path, credential_store=MemoryCredentials(), mailbox=FakeMailbox(False))
    assert flow.run(FakePage(), PROFILE, JOB, APPROVAL, account_policy=POLICY).status == "mailbox_unconfigured"
    assert flow.credentials.record is None and flow.submits == []
    assert flow.run(FakePage("sign_in"), PROFILE, JOB, APPROVAL, account_policy=POLICY).status == "existing_account_credentials_missing"


def test_account_authority_is_job_bound_and_scope_or_challenge_does_not_write(tmp_path, monkeypatch):
    flow = _flow(tmp_path, credential_store=MemoryCredentials(), mailbox=FakeMailbox())
    assert flow.run(FakePage(), PROFILE, JOB, {}).status == "approval_required"
    page = FakePage()
    page.url = "https://evil.test/jobs/42"
    assert flow.run(page, PROFILE, JOB, APPROVAL, account_policy=POLICY).status == "account_scope_changed"
    monkeypatch.setattr("applypilot.accounts.signup.challenge_shown", lambda _page: True)
    assert flow.run(FakePage(), PROFILE, JOB, APPROVAL, account_policy=POLICY).status == "captcha_skipped"
    assert flow.submits == []


def test_new_account_creates_once_verifies_and_requires_positive_postcondition(tmp_path, monkeypatch):
    flow = _flow(tmp_path, credential_store=MemoryCredentials(), mailbox=FakeMailbox())
    page = FakePage()
    def visit(*_args, **_kwargs):
        page.kind, page.authenticated = None, True
    monkeypatch.setattr("applypilot.accounts.signup.visit_verification_link", visit)
    result = flow.run(page, PROFILE, JOB, APPROVAL, account_policy=POLICY)
    assert result.status == "verified" and flow.submits == ["create_account"]
    assert flow.credentials.record.state == "active" and flow.credentials.record.signup_attempts == 1
    assert flow._mailbox.requests[0].recipient == PROFILE.contact.email
    assert flow._mailbox.requests[0].tenant_host == "employer.example"
    page.kind, page.authenticated = "sign_in", False
    assert flow.run(page, PROFILE, JOB, APPROVAL, account_policy=POLICY).status == "signed_in"
    assert flow.submits == ["create_account", "sign_in"]


def test_pending_signup_restart_reuses_credential_and_never_recreates(tmp_path, monkeypatch):
    pending = CredentialRecord(generate_password(), signup_submitted=True, signup_attempts=1,
                               requested_at=AFTER.isoformat(), job_url=JOB)
    credentials = MemoryCredentials(pending)
    flow = _flow(tmp_path, credential_store=credentials, mailbox=FakeMailbox())
    monkeypatch.setattr("applypilot.accounts.signup.visit_verification_link", lambda *_a, **_k: None)
    result = flow.run(FakePage(), PROFILE, JOB, APPROVAL, account_policy=POLICY)
    assert result.status == "email_verification_unconfirmed"
    assert flow.submits == [] and flow._mailbox.requests[0].after == AFTER
    assert flow.credentials.record.password is pending.password
    assert flow.credentials.record.state == "pending"


def test_empty_or_unchanged_auth_surface_is_never_reported_signed_in(tmp_path):
    flow = _flow(tmp_path, credential_store=MemoryCredentials(), mailbox=FakeMailbox())
    assert flow.run(FakePage(None, False), PROFILE, JOB, APPROVAL, account_policy=POLICY).status == "account_postcondition_unconfirmed"
    assert flow.run(FakePage(), PROFILE, JOB, APPROVAL).status == "verification_policy_unconfigured"


def test_required_terms_need_exact_approved_account_policy():
    class Box:
        checked = False
        def is_visible(self, **_kwargs): return True
        def is_checked(self, **_kwargs): return self.checked
        def get_attribute(self, name, **_kwargs): return "" if name == "required" else None
        def evaluate(self, _script, **_kwargs): return "I agree to account terms"
        def check(self, **_kwargs): self.checked = True
    box = Box()
    container = SimpleNamespace(locator=lambda _selector: SimpleNamespace(all=lambda: [box]))
    with pytest.raises(RuntimeError, match="terms_require_policy"):
        AccountFlow._terms(container, AccountPolicy())
    assert not box.checked
    AccountFlow._terms(container, AccountPolicy(allowed_terms=("I agree to account terms",)))
    assert box.checked
    with pytest.raises(RuntimeError, match="terms_require_policy"):
        AccountFlow._terms(container, AccountPolicy())


def test_same_host_tenants_have_separate_credentials_pending_state_and_sessions(tmp_path):
    host, email = "career5.successfactors.com", PROFILE.contact.email
    store, sessions = FileCredentialStore(tmp_path), SessionStore(tmp_path)
    legacy = CredentialRecord(generate_password(), state="active")
    acme = CredentialRecord(generate_password(), state="pending", signup_submitted=True, signup_attempts=1)
    other = CredentialRecord(generate_password(), state="active")
    store.save(host, email, legacy)
    store.save(host, email, acme, namespace="successfactors:Acme")
    assert store.load(host, email, namespace="successfactors:Other") is None
    store.save(host, email, other, namespace="successfactors:Other")
    assert store.load(host, email, namespace="successfactors:Acme").password.reveal() == acme.password.reveal()
    assert store.load(host, email, namespace="successfactors:Acme").signup_submitted
    assert store.load(host, email, namespace="successfactors:Other").password.reveal() == other.password.reveal()
    assert not store.load(host, email, namespace="successfactors:Other").signup_submitted

    class Context:
        def __init__(self, value): self.value = value
        def storage_state(self, *, path, indexed_db):
            assert indexed_db is True
            with open(path, "w") as output:
                json.dump({"cookies": [{"name": "session", "value": self.value, "domain": host}], "origins": []}, output)
    sessions.save(Context("no_namespace"), host, account_email=email)
    assert sessions.context_options(host, namespace="successfactors:Acme", account_email=email) == {}
    acme_path = sessions.save(Context("Acme"), host, namespace="successfactors:Acme", account_email=email)
    assert sessions.context_options(host, namespace="successfactors:Other", account_email=email) == {}
    other_path = sessions.save(Context("Other"), host, namespace="successfactors:Other", account_email=email)
    assert acme_path != other_path != sessions.path(host, account_email=email)
    assert json.loads(acme_path.read_text())["storage_state"]["cookies"][0]["value"] == "Acme"
    assert json.loads(other_path.read_text())["storage_state"]["cookies"][0]["value"] == "Other"
    sessions.forget(host, namespace="successfactors:Other", account_email=email)
    assert sessions.exists(host, namespace="successfactors:Acme", account_email=email) and sessions.exists(host, account_email=email)


def test_account_flow_saves_only_the_effective_profile_account_identity(tmp_path):
    effective = SimpleNamespace(contact=SimpleNamespace(email=" Override+Applications@Example.Test ",
                                                      first_name="Morgan", last_name="Example"))
    flow = _flow(tmp_path, credential_store=MemoryCredentials())
    policy = replace(POLICY, tenant_namespace="fixture:Acme")
    result = flow.run(FakePage(kind=None, authenticated=True), effective, JOB, APPROVAL, account_policy=policy)
    assert result.status == "signed_in"
    assert flow.sessions.saved == [("employer.example", "fixture:Acme", "override+applications@example.test")]


@pytest.mark.parametrize("email", [None, "", "bad", "missing@"])
def test_account_flow_missing_or_malformed_identity_cannot_save_an_authenticated_context(tmp_path, email):
    profile = SimpleNamespace(contact=SimpleNamespace(email=email, first_name="Morgan", last_name="Example"))
    flow = _flow(tmp_path, credential_store=MemoryCredentials())
    result = flow.run(FakePage(kind=None, authenticated=True), profile, JOB, APPROVAL, account_policy=POLICY)
    assert result.status == "account_contact_unavailable"
    assert flow.sessions.saved == []


def test_account_flow_does_not_reuse_a_different_same_host_tenant(tmp_path):
    host = "career5.successfactors.com"
    job = "https://career5.successfactors.com/career?company=Other&jobId=2"
    store = FileCredentialStore(tmp_path)
    store.save(host, PROFILE.contact.email, CredentialRecord(generate_password(), state="active"),
               namespace="successfactors:Acme")
    store.save(host, PROFILE.contact.email, CredentialRecord(generate_password(), state="active"))
    page = FakePage("sign_in")
    page.url = job
    policy = AccountPolicy(application_hosts=(host,), auth_hosts=(host,), tenant_namespace="successfactors:Other")
    approval = {"approved": True, "job_url": job, "account_step_allowed": True}
    flow = _flow(tmp_path, credential_store=store, mailbox=FakeMailbox(False))
    assert flow.run(page, PROFILE, job, approval, account_policy=policy).status == "existing_account_credentials_missing"
    assert flow.submits == []


def test_terms_check_uses_remaining_deadline_and_never_renews_after_expiry(monkeypatch):
    now, checks = [100.0], []
    monkeypatch.setattr("applypilot.accounts.signup.time.monotonic", lambda: now[0])
    class Box:
        def is_visible(self, **_kwargs): return True
        def is_checked(self, **_kwargs): return False
        def get_attribute(self, name, **_kwargs): return "" if name == "required" else None
        def evaluate(self, _script, **_kwargs): return "I agree to account terms"
        def check(self, *, timeout): checks.append(timeout)
    container = SimpleNamespace(locator=lambda _selector: SimpleNamespace(all=lambda: [Box()]))
    policy = AccountPolicy(allowed_terms=("I agree to account terms",))
    AccountFlow._terms(container, policy, deadline=100.025)
    assert len(checks) == 1 and 1 <= checks[0] <= 25
    now[0] = 100.025
    with pytest.raises(RuntimeError, match="account_deadline_exceeded"):
        AccountFlow._terms(container, policy, deadline=100.025)
    assert len(checks) == 1
