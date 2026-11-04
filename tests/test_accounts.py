# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
from __future__ import annotations

import json
import stat

import pytest

from applypilot.accounts.credentials import generate_password
from applypilot.accounts.sessions import SessionStore
from applypilot.accounts.signup import _approved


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
    path = SessionStore(tmp_path).save(Context(), "tenant.example")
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
    saved = store.save(Context(), "tenant.example", namespace="fixture:Acme")
    state = json.loads(saved.read_text())
    assert state["origins"] == [{"origin": "https://tenant.example", "localStorage": [], "indexedDB": [database]}]
    assert store.context_options("tenant.example", namespace="fixture:Acme") == {"storage_state": str(saved)}
    assert store.context_options("tenant.example", namespace="fixture:Other") == {}
    assert stat.S_IMODE(store.directory.stat().st_mode) == 0o700
    assert stat.S_IMODE(saved.stat().st_mode) == 0o600


@pytest.mark.parametrize("failure", ["unsupported_keyword", "provider_failure"])
def test_session_never_falls_back_to_state_without_indexeddb_or_overwrites_previous_state(tmp_path, failure):
    store = SessionStore(tmp_path)
    store.directory.mkdir(mode=0o700)
    saved = store.path("tenant.example", namespace="fixture:Acme")
    previous = json.dumps({"cookies": [], "origins": []})
    saved.write_text(previous)
    saved.chmod(0o600)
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
        store.save(context, "tenant.example", namespace="fixture:Acme")
    assert saved.read_text() == previous
    assert calls == ([] if failure == "unsupported_keyword" else [True])
    assert list(store.directory.glob(".session-*")) == []
