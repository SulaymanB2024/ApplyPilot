# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
from __future__ import annotations

import hashlib
import json
import stat
from types import SimpleNamespace

import pytest

from applypilot.accounts.credentials import generate_password
from applypilot.accounts.identity import effective_account_email, normalize_account_email
from applypilot.accounts.sessions import SessionStore
from applypilot.accounts.signup import _approved

_ACCOUNT = "morgan+applications@example.test"


def test_password_has_every_required_class_and_is_redacted():
    password = generate_password()
    raw = password.reveal()
    assert len(raw) == 20
    assert any(c.isupper() for c in raw) and any(c.islower() for c in raw)
    assert any(c.isdigit() for c in raw) and any(not c.isalnum() for c in raw)
    assert raw not in repr(password) and raw not in str(password)


def test_account_approval_is_exact_job_and_explicit():
    url = "https://tenant.example/jobs/123"
    assert _approved({"approved": True, "job_url": url, "account_step_allowed": True}, url)
    assert not _approved({"approved": True, "job_url": url}, url)
    assert not _approved({"approved": True, "job_url": url + "4", "account_step_allowed": True}, url)


def test_session_is_private(tmp_path):
    class Context:
        def storage_state(self, *, path, indexed_db):
            assert indexed_db is True
            with open(path, "w", encoding="utf-8") as output:
                json.dump({"cookies": []}, output)
    path = SessionStore(tmp_path).save(Context(), "tenant.example", account_email=_ACCOUNT)
    assert stat.S_IMODE(path.stat().st_mode) == 0o600


def test_session_preserves_indexeddb_only_for_the_exact_tenant(tmp_path):
    database = {"name": "synthetic-auth", "version": 1, "stores": [
        {"name": "tokens", "autoIncrement": False, "keyPath": None, "indexes": [],
         "records": [{"key": "session", "value": {"token": "synthetic-tenant-token"}}]},
    ]}

    class Context:
        def storage_state(self, *, path, indexed_db):
            assert indexed_db is True
            with open(path, "w", encoding="utf-8") as output:
                json.dump({"cookies": [], "origins": [
                    {"origin": "https://tenant.example", "localStorage": [], "indexedDB": [database]},
                    {"origin": "https://foreign.example", "localStorage": [], "indexedDB": [database]},
                ]}, output)

    store = SessionStore(tmp_path)
    saved = store.save(Context(), "tenant.example", namespace="fixture:Acme", account_email=_ACCOUNT)
    state = json.loads(saved.read_text())["storage_state"]
    assert state["origins"] == [{"origin": "https://tenant.example", "localStorage": [], "indexedDB": [database]}]
    assert store.context_options("tenant.example", namespace="fixture:Acme", account_email=_ACCOUNT) == {"storage_state": state}
    assert store.context_options("tenant.example", namespace="fixture:Other", account_email=_ACCOUNT) == {}
    assert stat.S_IMODE(store.directory.stat().st_mode) == 0o700
    assert stat.S_IMODE(saved.stat().st_mode) == 0o600
    with pytest.raises(ValueError, match="account_session_new_context_required"):
        store.restore(SimpleNamespace(), "tenant.example", namespace="fixture:Acme", account_email=_ACCOUNT)


@pytest.mark.parametrize("failure", ["unsupported_keyword", "provider_failure"])
def test_session_never_falls_back_to_state_without_indexeddb_or_overwrites_previous_state(tmp_path, failure):
    store = SessionStore(tmp_path)
    saved = _save_bound(store)
    previous = saved.read_text()
    calls = []

    class UnsupportedContext:
        def storage_state(self, *, path):
            calls.append(path)
            pytest.fail("Reduced-state fallback must not be attempted")

    class FailingContext:
        def storage_state(self, *, path, indexed_db):
            calls.append(indexed_db)
            raise RuntimeError("synthetic snapshot failure")

    context = UnsupportedContext() if failure == "unsupported_keyword" else FailingContext()
    error = TypeError if failure == "unsupported_keyword" else RuntimeError
    with pytest.raises(error, match="indexed_db" if failure == "unsupported_keyword" else "synthetic snapshot failure"):
        store.save(context, "tenant.example", namespace="fixture:Acme", account_email=_ACCOUNT)
    assert saved.read_text() == previous
    assert calls == ([] if failure == "unsupported_keyword" else [True])
    assert list(store.directory.glob(".session-*")) == []


@pytest.mark.parametrize("value,expected", [
    (" Morgan+Applications@Example.Test ", _ACCOUNT), ("morgan@example.test", "morgan@example.test"),
    ("m.organ+jobs@example.test", "m.organ+jobs@example.test"),
])
def test_account_email_normalization_keeps_aliases_and_dots(value, expected):
    assert normalize_account_email(value) == expected


@pytest.mark.parametrize("email", [None, "", " ", "missing-at", "@example.test", "morgan@", "a@@example.test",
                                   "a b@example.test", "Name <a@example.test>", "a\n@example.test", "a..b@example.test",
                                   "a@-example.test", "a@example..test", "a@example.test/path"])
def test_malformed_email_is_rejected_without_creating_a_session(tmp_path, email):
    store = SessionStore(tmp_path)
    with pytest.raises(ValueError, match="account_email_invalid"):
        store.save(SimpleNamespace(storage_state=lambda **_: pytest.fail("Snapshot without identity")),
                   "tenant.example", account_email=email)
    assert not store.directory.exists()


@pytest.mark.parametrize("override,use,expected", [
    (" Override+Jobs@Example.Test ", True, "override+jobs@example.test"),
    ("override@example.test", False, _ACCOUNT), ("  ", True, _ACCOUNT), (None, True, _ACCOUNT),
])
def test_effective_account_identity_matches_the_nonblank_application_email_override(override, use, expected):
    profile = SimpleNamespace(contact=SimpleNamespace(email=" Morgan+Applications@Example.Test "))
    settings = SimpleNamespace(use_application_email=use, application_email=override)
    assert effective_account_email(profile, settings) == expected
    assert effective_account_email({"contact": {"email": profile.contact.email}},
                                   {"use_application_email": use, "application_email": override}) == expected


def test_effective_account_identity_missing_is_not_a_default_or_string_none():
    assert effective_account_email(SimpleNamespace(contact=SimpleNamespace(email=None))) is None
    assert effective_account_email({"contact": {"email": "  "}}) is None
    with pytest.raises(ValueError, match="account_email_invalid"):
        effective_account_email({"contact": {"email": "bad"}})


def _save_bound(store, email=_ACCOUNT, *, host="tenant.example", namespace="fixture:Acme", token="synthetic"):
    class Context:
        def storage_state(self, *, path, indexed_db):
            assert indexed_db is True
            with open(path, "w", encoding="utf-8") as output:
                json.dump({"cookies": [{"name": "fixture", "value": token, "domain": host}], "origins": []}, output)
    return store.save(Context(), host, namespace=namespace, account_email=email)


def test_same_host_and_tenant_bind_sessions_to_normalized_account_identity(tmp_path):
    store = SessionStore(tmp_path)
    first = _save_bound(store, " Morgan+Applications@Example.Test ", token="first")
    second = _save_bound(store, "other@example.test", token="second")
    assert first != second
    assert first == store.path("TENANT.EXAMPLE", namespace="fixture:Acme", account_email=_ACCOUNT)
    assert first != store.path("tenant.example", namespace="fixture:Acme", account_email="morgan@example.test")
    assert _ACCOUNT not in first.name
    for account, token in [(_ACCOUNT, "first"), ("other@example.test", "second")]:
        state = store.load("tenant.example", namespace="fixture:Acme", account_email=account)
        assert state["cookies"][0]["value"] == token
        options = store.context_options("tenant.example", namespace="fixture:Acme", account_email=account)
        assert options == {"storage_state": state}
        assert set(options["storage_state"]) == {"cookies", "origins"}
    assert not store.exists("tenant.example", namespace="fixture:Acme", account_email="missing@example.test")


@pytest.mark.parametrize("identity", [None, "", "  "])
def test_missing_identity_never_restores_any_bound_or_legacy_session(tmp_path, identity):
    store = SessionStore(tmp_path)
    saved = _save_bound(store)
    legacy = store.directory / "tenant.example.json"
    legacy.write_text('{"cookies":[],"origins":[]}')
    before = {path: path.read_bytes() for path in (saved, legacy)}
    assert store.load("tenant.example", account_email=identity) is None
    assert not store.exists("tenant.example", account_email=identity)
    assert store.context_options("tenant.example", account_email=identity) == {}
    assert not store.restore(SimpleNamespace(), "tenant.example", account_email=identity)
    assert not store.forget("tenant.example", account_email=identity)
    assert all(path.read_bytes() == content for path, content in before.items())


@pytest.mark.parametrize("change", ["host", "tenant", "account", "version", "missing_binding", "legacy_raw"])
def test_metadata_binding_is_verified_even_when_a_file_is_copied_to_the_requested_filename(tmp_path, change):
    store = SessionStore(tmp_path)
    saved = _save_bound(store)
    envelope = json.loads(saved.read_text())
    if change in {"host", "tenant", "account"}:
        key = {"host": "host", "tenant": "tenant_namespace", "account": "account_sha256"}[change]
        envelope["binding"][key] = "different"
    elif change == "version":
        envelope["version"] = "legacy"
    elif change == "missing_binding":
        del envelope["binding"]
    else:
        envelope = envelope["storage_state"]
    saved.write_text(json.dumps(envelope))
    before = saved.read_bytes()
    for read in (store.load, store.exists, store.context_options, store.forget):
        with pytest.raises(ValueError, match="account_session_binding_invalid"):
            read("tenant.example", namespace="fixture:Acme", account_email=_ACCOUNT)
    with pytest.raises(ValueError, match="account_session_binding_invalid"):
        store.restore(SimpleNamespace(), "tenant.example", namespace="fixture:Acme", account_email=_ACCOUNT)
    assert saved.read_bytes() == before


def test_legacy_host_and_namespace_files_remain_untouched_and_ineligible(tmp_path):
    store = SessionStore(tmp_path)
    store.directory.mkdir(mode=0o700)
    suffix = hashlib.sha256(b"fixture:Acme").hexdigest()
    legacy = [store.directory / "tenant.example.json", store.directory / f"tenant.example--{suffix}.json"]
    for path in legacy:
        path.write_text('{"cookies":[],"origins":[]}')
        path.chmod(0o600)
    before = {path: path.read_bytes() for path in legacy}
    assert store.context_options("tenant.example", namespace="fixture:Acme", account_email=_ACCOUNT) == {}
    bound = _save_bound(store)
    assert bound not in legacy
    assert store.forget("tenant.example", namespace="fixture:Acme", account_email=_ACCOUNT)
    assert all(path.read_bytes() == content for path, content in before.items())


def test_provider_metadata_cannot_be_mistaken_for_an_empty_raw_browser_state(tmp_path):
    store = SessionStore(tmp_path)
    saved = _save_bound(store)
    before = saved.read_bytes()

    class WrongProvider:
        def storage_state(self, *, path, indexed_db):
            with open(path, "wb") as output:
                output.write(before)

    with pytest.raises(ValueError, match="account_session_state_invalid"):
        store.save(WrongProvider(), "tenant.example", namespace="fixture:Acme", account_email=_ACCOUNT)
    assert saved.read_bytes() == before
    assert list(store.directory.glob(".session-*")) == []
