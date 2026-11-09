# SPDX-License-Identifier: AGPL-3.0-only
"""Local account administration with synthetic identities; no network/browser."""
from __future__ import annotations

import json
import stat

import pytest
from typer.testing import CliRunner

from applypilot.accounts import cli
from applypilot.accounts.credentials import CredentialRecord, FileCredentialStore, SecretPassword
from applypilot.accounts.sessions import SessionStore
from applypilot.accounts.status import account_readiness
from applypilot.autopilot.employer_policy import SCHEMA, account_namespace, configure_account_policy, load_account_policy
from applypilot.copilot.settings import CopilotSettings
from applypilot.platforms import resolve_platform

HOST = "acme.wd5.myworkdayjobs.com"
JOB = "https://" + HOST + "/en-US/External/job/Austin/Engineer_R123"
MATCH = resolve_platform(JOB)
NAMESPACE = account_namespace(MATCH)
EMAIL = "morgan+applications@example.test"
SECRET = "synthetic-private-password"
ENDPOINT = "https://" + HOST + "/wday/authgwy/acme/login"


def _entry():
    return {"sender_domains": ["mail.employer.example"], "verification_links": [
        {"host": HOST, "path_pattern": r"/en-US/External/verify"}], "allowed_terms": []}


@pytest.fixture
def app_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(cli.config, "APP_DIR", tmp_path)
    for key in ("HOST", "USER", "PASSWORD", "PORT"):
        monkeypatch.delenv("APPLYPILOT_IMAP_" + key, raising=False)
    return tmp_path


def test_configure_tenant_preserves_legacy_entries_and_keeps_api_trust_out_of_navigation(app_dir):
    directory = app_dir / "accounts"
    directory.mkdir()
    legacy = {"sender_domains": ["mail.legacy.example"], "verification_links": [],
              "allowed_terms": ["Previously approved terms"], "otp_pattern": r"Code: (\d{6})"}
    path = directory / "policies.json"
    path.write_text(json.dumps({"schema_version": SCHEMA, "policies": {"fixture:legacy": legacy}}))
    result = CliRunner().invoke(cli.accounts_app, [
        "configure-tenant", JOB, "--sender-domain", "mail.employer.example",
        "--verification-host", HOST, "--verification-path-pattern", r"/en-US/External/verify",
        "--auth-endpoint", ENDPOINT,
    ])
    assert result.exit_code == 0, result.output
    document = json.loads(path.read_text())
    assert document["policies"]["fixture:legacy"] == legacy
    assert document["policies"][NAMESPACE]["auth_endpoints"] == [ENDPOINT]
    policy = load_account_policy(app_dir, MATCH)
    assert policy.auth_endpoints == (ENDPOINT,)
    assert not policy.url_validator(ENDPOINT, "auth")
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    assert stat.S_IMODE(directory.stat().st_mode) == 0o700


@pytest.mark.parametrize("change", [
    {"sender_domains": ["not a domain"]}, {"verification_links": [], "otp_pattern": None},
    {"verification_links": [{"host": HOST, "path_pattern": r"/verify["}]},
    {"verification_links": [{"host": "foreign.example", "path_pattern": r"/verify"}]},
    {"auth_endpoints": ["https://foreign.example/auth/login"]},
    {"auth_endpoints": ["https://" + HOST + "/wday/authgwy/other/login"]},
    {"auth_endpoints": ["https://" + HOST + "/api/login"]},
    {"auth_endpoints": ["https://" + HOST + "/en-US/Internal/api/login"]},
    {"auth_endpoints": [JOB]}, {"auth_endpoints": [ENDPOINT + "?token=synthetic"]},
    {"unexpected": "value"},
])
def test_invalid_tenant_configuration_never_replaces_existing_policy(app_dir, change):
    configure_account_policy(app_dir, MATCH, _entry())
    path = app_dir / "accounts" / "policies.json"
    before = path.read_bytes()
    with pytest.raises(RuntimeError):
        configure_account_policy(app_dir, MATCH, {**_entry(), **change})
    assert path.read_bytes() == before


def test_configure_tenant_rejects_unknown_postings_and_unpaired_link_rules(app_dir):
    runner = CliRunner()
    for arguments in (["https://unreviewed.example/jobs/123"], [JOB, "--verification-host", HOST]):
        result = runner.invoke(cli.accounts_app, ["configure-tenant", *arguments])
        assert result.exit_code == 1
    assert not (app_dir / "accounts").exists()


def test_corrupt_existing_policy_is_retained_instead_of_replaced(app_dir):
    directory = app_dir / "accounts"
    directory.mkdir()
    path = directory / "policies.json"
    path.write_text('{"schema_version":"wrong","policies":{}}')
    before = path.read_bytes()
    with pytest.raises(RuntimeError):
        configure_account_policy(app_dir, MATCH, _entry())
    assert path.read_bytes() == before


def test_hidden_credentials_use_effective_application_email_and_existing_encrypted_vault(app_dir, monkeypatch):
    (app_dir / "profile.json").write_text(json.dumps({"contact": {"email": "profile@example.test"}}))
    CopilotSettings(use_application_email=True, application_email=" Morgan+Applications@Example.Test ").save(app_dir)
    monkeypatch.setattr(cli.getpass, "getpass", lambda _: SECRET)
    runner = CliRunner()
    assert "set-credentials" not in runner.invoke(cli.accounts_app, ["--help"]).output
    result = runner.invoke(cli.accounts_app, ["set-credentials", JOB])
    assert result.exit_code == 0, result.output
    assert SECRET not in result.output and EMAIL not in result.output
    store = FileCredentialStore(app_dir)
    record = store.load(HOST, EMAIL, namespace=NAMESPACE)
    assert record.state == "active" and record.password.reveal() == SECRET
    assert store.load(HOST, EMAIL) is None
    assert SECRET.encode() not in store.path.read_bytes()
    assert store.load(HOST, "profile@example.test", namespace=NAMESPACE) is None


def test_existing_pending_signup_cannot_be_overwritten_by_provisioning(app_dir, monkeypatch):
    store = FileCredentialStore(app_dir)
    store.save(HOST, EMAIL, CredentialRecord(SecretPassword(SECRET), signup_submitted=True, signup_attempts=1),
               namespace=NAMESPACE)
    before = store.path.read_bytes()
    monkeypatch.setattr(cli.getpass, "getpass", lambda _: pytest.fail("Pending signup must not prompt for replacement"))
    result = CliRunner().invoke(cli.accounts_app, ["set-credentials", JOB, "--email", EMAIL])
    assert result.exit_code == 1
    assert store.path.read_bytes() == before


def _session(store, email, namespace):
    class Context:
        def storage_state(self, *, path, indexed_db):
            assert indexed_db is True
            with open(path, "w") as output:
                json.dump({"cookies": [], "origins": []}, output)
    return store.save(Context(), HOST, namespace=namespace, account_email=email)


def test_status_and_forget_use_both_namespace_and_normalized_email(app_dir):
    sessions, credentials = SessionStore(app_dir), FileCredentialStore(app_dir)
    selected = _session(sessions, EMAIL, NAMESPACE)
    other_account = _session(sessions, "other@example.test", NAMESPACE)
    other_tenant = _session(sessions, EMAIL, "workday:other")
    for email, namespace in ((EMAIL, NAMESPACE), ("other@example.test", NAMESPACE), (EMAIL, "workday:other")):
        credentials.save(HOST, email, CredentialRecord(SecretPassword(SECRET), state="active"), namespace=namespace)
    runner = CliRunner()
    arguments = [HOST, "--namespace", NAMESPACE, "--email", " Morgan+Applications@Example.Test "]
    status = runner.invoke(cli.accounts_app, ["status", *arguments])
    assert status.exit_code == 0
    assert "session_saved=true credential_saved=true" in status.output
    assert EMAIL not in status.output and SECRET not in status.output
    wrong = runner.invoke(cli.accounts_app, ["forget", JOB, "--namespace", "workday:other", "--email", EMAIL])
    assert wrong.exit_code == 1 and selected.exists()
    result = runner.invoke(cli.accounts_app, ["forget", *arguments])
    assert result.exit_code == 0, result.output
    assert not selected.exists() and other_account.exists() and other_tenant.exists()
    assert credentials.load(HOST, EMAIL, namespace=NAMESPACE) is None
    assert credentials.load(HOST, "other@example.test", namespace=NAMESPACE) is not None
    assert credentials.load(HOST, EMAIL, namespace="workday:other") is not None


def test_redacted_readiness_does_not_create_files_or_connect_to_inbox(app_dir, monkeypatch):
    import applypilot.accounts.email_verify as email_verify

    monkeypatch.setattr(email_verify.imaplib, "IMAP4_SSL", lambda *_a, **_k: pytest.fail("Readiness must not connect"))
    empty = account_readiness(app_dir, [JOB, JOB])
    assert empty == {"mailbox_configured": False, "vault_available": True,
                     "tenant_policy_count": 0, "tenant_policy_missing_count": 1}
    assert list(app_dir.iterdir()) == []
    configure_account_policy(app_dir, MATCH, _entry())
    FileCredentialStore(app_dir).save_settings("imap", {"host": "imap.example.test", "user": EMAIL, "password": SECRET})
    before = {path: path.read_bytes() for path in app_dir.rglob("*") if path.is_file()}
    ready = account_readiness(app_dir, [JOB])
    assert ready == {"mailbox_configured": True, "vault_available": True,
                     "tenant_policy_count": 1, "tenant_policy_missing_count": 0}
    assert all(path.read_bytes() == raw for path, raw in before.items())
    assert {path for path in app_dir.rglob("*") if path.is_file()} == set(before)
    assert SECRET not in str(ready) and EMAIL not in str(ready)
