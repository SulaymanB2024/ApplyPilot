# SPDX-License-Identifier: AGPL-3.0-only
"""Synthetic model-mail transport; no live worker, connector, inbox, or browser."""
from __future__ import annotations

import base64
import json
import subprocess
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from pathlib import Path
from types import SimpleNamespace

import pytest
from typer.testing import CliRunner

from applypilot.accounts import cli
from applypilot.accounts.email_verify import VerificationLinkRule, VerificationRequest
from applypilot.accounts.model_mailbox import (
    CodexMailFetcher, ModelMailBatch, ModelMailMessage, ModelMailbox, default_mailbox,
    mailbox_backend, save_mailbox_backend,
)
from applypilot.accounts.signup import AccountFlow, AccountPolicy
from applypilot.accounts.status import account_readiness

EMAIL = "morgan+applications@example.test"
HOST = "employer.example"
JOB = "https://employer.example/jobs/123"
LINK = "https://employer.example/tenant/acme/verify?token=synthetic-secret"
AFTER = datetime(2026, 11, 9, 0, 0, tzinfo=timezone.utc)
RULE = VerificationLinkRule(HOST, r"/tenant/acme/verify")


def _request(**changes):
    return VerificationRequest(**{"recipient": EMAIL, "tenant_host": HOST, "after": AFTER,
                                  "sender_domains": ("mail.employer.example",), "link_rules": (RULE,), **changes})


def _message(*, recipient=EMAIL, sender="account@mail.employer.example", received=None,
             body=LINK, subject="Verify your email", authentication="dkim=pass"):
    message = EmailMessage()
    message["To"], message["From"], message["Subject"] = recipient, sender, subject
    message["Date"] = (AFTER + timedelta(seconds=1)).strftime("%a, %d %b %Y %H:%M:%S %z")
    message["Authentication-Results"] = authentication
    message.set_content(body)
    return ModelMailMessage("synthetic-7", message.as_bytes(), received or AFTER + timedelta(seconds=1))


def _mailbox(batch, *, identity=EMAIL, wait=1):
    now, calls = [0.0], []
    def fetch(request, *, timeout_seconds):
        calls.append((request, timeout_seconds))
        return batch
    mailbox = ModelMailbox(fetch, identity=identity, clock=lambda: now[0], max_wait_seconds=wait,
                           sleep=lambda seconds: now.__setitem__(0, now[0] + seconds))
    return mailbox, calls, now


def test_model_mail_reuses_exact_local_parser_and_keeps_tokens_out_of_diagnostics():
    row = _message()
    batch = ModelMailBatch(EMAIL, (row,))
    mailbox, calls, _ = _mailbox(batch)
    found = mailbox.wait_for_verification(_request())
    assert found.link == LINK and found.uid == "synthetic-7"
    assert len(calls) == 1
    assert LINK not in repr(found) + repr(batch) + repr(row)
    assert EMAIL not in repr(batch)


@pytest.mark.parametrize("change", [
    {"recipient": "other@example.test"}, {"sender": "account@sub.mail.employer.example"},
    {"received": AFTER - timedelta(seconds=1)}, {"subject": "A different message"},
    {"body": LINK.replace("/acme/", "/other/")}, {"authentication": "dmarc=fail"},
    {"body": LINK + "\n" + LINK + "-second"},
])
def test_model_mail_rejects_mismatched_stale_foreign_or_ambiguous_source_mail(change):
    mailbox, calls, now = _mailbox(ModelMailBatch(EMAIL, (_message(**change),)))
    with pytest.raises(RuntimeError, match="verification_email_timeout"):
        mailbox.wait_for_verification(_request())
    assert len(calls) == 1 and now[0] == 1


def test_equal_time_conflicting_tokens_are_held_instead_of_selected_by_model_order():
    mailbox, _, _ = _mailbox(ModelMailBatch(EMAIL, (_message(), _message(body=LINK + "-second"))))
    with pytest.raises(RuntimeError, match="verification_email_ambiguous"):
        mailbox.wait_for_verification(_request())


def test_profile_probe_is_cached_only_in_process_and_wrong_identity_performs_no_search():
    probes = []
    mailbox, calls, now = _mailbox(ModelMailBatch(EMAIL, ()))
    mailbox.profile = lambda **kwargs: probes.append(kwargs) or EMAIL
    mailbox.ensure_access(EMAIL)
    mailbox.ensure_access(EMAIL)
    assert len(probes) == 1 and calls == []
    now[0] = 61
    mailbox.profile = lambda **kwargs: probes.append(kwargs) or "other@example.test"
    with pytest.raises(RuntimeError, match="mailbox_identity_mismatch"):
        mailbox.wait_for_verification(_request())
    assert len(probes) == 2 and calls == []


def test_wrong_search_identity_rejects_even_a_matching_verification_message():
    mailbox, calls, _ = _mailbox(ModelMailBatch("other@example.test", (_message(),)))
    with pytest.raises(RuntimeError, match="mailbox_identity_mismatch"):
        mailbox.wait_for_verification(_request())
    assert len(calls) == 1


def test_wrong_connector_identity_prevents_account_creation_before_any_auth_write(tmp_path, monkeypatch):
    mailbox, calls, _ = _mailbox(ModelMailBatch("other@example.test", ()), identity="other@example.test")
    writes = []
    class Credentials:
        def load(self, *_a, **_k): return None
        def save(self, *_a, **_k): writes.append("credential")
    class Page:
        url = JOB
        def evaluate(self, _script): return "create_account"
    class Flow(AccountFlow):
        def _submit(self, *_a, **_k): writes.append("authentication")
    monkeypatch.setattr("applypilot.accounts.signup.challenge_shown", lambda _page: False)
    policy = AccountPolicy((HOST,), (HOST,), ("mail.employer.example",), (RULE,))
    flow = Flow(app_dir=tmp_path, credential_store=Credentials(), mailbox=mailbox)
    result = flow.run(Page(), SimpleNamespace(contact=SimpleNamespace(email=EMAIL)), JOB,
                      {"approved": True, "job_url": JOB, "account_step_allowed": True}, account_policy=policy)
    assert result.status == "mailbox_identity_mismatch"
    assert writes == [] and calls == []


def test_deadline_is_not_renewed_and_search_count_is_bounded():
    mailbox, calls, now = _mailbox(ModelMailBatch(EMAIL, ()), wait=120)
    with pytest.raises(RuntimeError, match="verification_email_timeout"):
        mailbox.wait_for_verification(_request(deadline=15))
    assert [timeout for _, timeout in calls] == [15, 5]
    assert now[0] == 15
    mailbox, calls, _ = _mailbox(ModelMailBatch(EMAIL, ()), wait=120)
    with pytest.raises(RuntimeError, match="verification_email_timeout"):
        mailbox.wait_for_verification(_request())
    assert len(calls) == 3


def test_runtime_selects_persisted_model_backend_without_an_in_memory_hook(tmp_path, monkeypatch):
    monkeypatch.setattr(cli.config, "APP_DIR", tmp_path)
    monkeypatch.setattr("applypilot.apply.field_resolver.find_codex_executable", lambda: "/synthetic/codex")
    result = CliRunner().invoke(cli.accounts_app, ["use-mailbox", "model"])
    assert result.exit_code == 0, result.output
    assert mailbox_backend(tmp_path) == "model"
    assert isinstance(default_mailbox(tmp_path), ModelMailbox)
    assert account_readiness(tmp_path)["mailbox_configured"] is True
    assert json.loads((tmp_path / "accounts" / "mailbox.json").read_text()) == {"backend": "model"}
    (tmp_path / "accounts" / "mailbox.json").write_text('{"backend":"model","password":"no"}')
    with pytest.raises(ValueError, match="mailbox_configuration_invalid"):
        default_mailbox(tmp_path)


def _worker(monkeypatch, responses, calls):
    class Process:
        returncode = 0
        pid = 424242
        def __init__(self, command, **kwargs):
            self.command = command
            calls.append((command, kwargs))
            assert kwargs["stdout"] == subprocess.DEVNULL and kwargs["stderr"] == subprocess.DEVNULL
            assert kwargs["start_new_session"] is True
        def communicate(self, prompt, *, timeout):
            calls.append((json.loads(prompt), timeout))
            output = Path(self.command[self.command.index("--output-last-message") + 1])
            output.write_text(json.dumps(responses.pop(0)))
            return None, None
    monkeypatch.setattr("applypilot.accounts.model_mailbox.subprocess.Popen", Process)


def test_production_fetcher_copies_raw_source_and_removes_private_worker_output(tmp_path, monkeypatch):
    row = _message()
    responses = [{"status": "ok", "account_email": EMAIL}, {"status": "ok", "account_email": EMAIL, "messages": [
        {"uid": row.uid, "received": row.received.isoformat(), "raw_base64": base64.b64encode(row.raw).decode()},
    ]}]
    calls = []
    _worker(monkeypatch, responses, calls)
    fetch = CodexMailFetcher(tmp_path, executable="/synthetic/codex")
    assert fetch.profile(timeout_seconds=7) == EMAIL
    batch = fetch(_request(), timeout_seconds=12)
    assert batch.messages[0].raw == row.raw
    assert batch.messages[0].received == row.received
    command, kwargs = calls[0]
    assert command[:2] == ["/synthetic/codex", "exec"]
    assert "--ephemeral" in command and command[command.index("--sandbox") + 1] == "read-only"
    assert kwargs["env"]["PYTHON_KEYRING_BACKEND"] == "keyring.backends.fail.Keyring"
    assert "APPLYPILOT_KEYCHAIN" not in kwargs["env"]
    payload, timeout = calls[3]
    assert payload["request"]["recipient"] == EMAIL and payload["request"]["limit"] == 10 and timeout == 12
    assert "Never synthesize MIME" in payload["instructions"]
    assert list((tmp_path / "runtime" / "mailbox-workers").iterdir()) == []


@pytest.mark.parametrize("response", [
    {"status": "connector_unavailable", "account_email": "", "messages": []},
    {"status": "ok", "account_email": EMAIL, "messages": [{"uid": "7", "received": AFTER.isoformat(), "raw_base64": "invalid"}]},
    {"status": "ok", "account_email": EMAIL, "messages": [{"uid": "7", "received": "bad", "raw_base64": "aGk="}]},
    {"status": "ok", "account_email": EMAIL, "messages": [], "selected_code": "not allowed"},
])
def test_worker_failures_or_non_source_results_are_redacted_and_not_retained(tmp_path, monkeypatch, response):
    _worker(monkeypatch, [response], [])
    with pytest.raises(RuntimeError, match="^mailbox_connector_unavailable$"):
        CodexMailFetcher(tmp_path, executable="/synthetic/codex")(_request(), timeout_seconds=5)
    assert list((tmp_path / "runtime" / "mailbox-workers").iterdir()) == []


def test_invalid_backend_cannot_replace_existing_selection(tmp_path):
    save_mailbox_backend(tmp_path, "model")
    path = tmp_path / "accounts" / "mailbox.json"
    before = path.read_bytes()
    with pytest.raises(ValueError):
        save_mailbox_backend(tmp_path, "other")
    assert path.read_bytes() == before
