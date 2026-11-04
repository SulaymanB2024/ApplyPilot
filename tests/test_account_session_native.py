# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Linux Cloud-only IndexedDB session round trips on harmless HTTPS fixtures."""
from __future__ import annotations

import hashlib
import json
import stat
import sys

import pytest

from applypilot.accounts.sessions import SessionStore

_TENANT = "tenant.accounts.example.test"
_FOREIGN = "foreign.accounts.example.test"
_DATABASE = "synthetic-account-auth"
_ACCOUNT = "morgan+applications@example.test"

_SEED = r"""
async value => {
  localStorage.setItem('fixture-auth', value);
  await new Promise((resolve, reject) => {
    const request = indexedDB.open('synthetic-account-auth', 1);
    request.onupgradeneeded = () => request.result.createObjectStore('tokens');
    request.onerror = () => reject(request.error);
    request.onsuccess = () => {
      const db = request.result, transaction = db.transaction('tokens', 'readwrite');
      transaction.objectStore('tokens').put({token: value, issuer: 'fictional-fixture'}, 'session');
      transaction.oncomplete = () => { db.close(); resolve(); };
      transaction.onerror = () => { db.close(); reject(transaction.error); };
    };
  });
}
"""

_READ = r"""
async () => {
  const databases = await indexedDB.databases();
  if (!databases.some(database => database.name === 'synthetic-account-auth')) return null;
  return await new Promise((resolve, reject) => {
    const request = indexedDB.open('synthetic-account-auth', 1);
    request.onerror = () => reject(request.error);
    request.onsuccess = () => {
      const db = request.result;
      const read = db.transaction('tokens', 'readonly').objectStore('tokens').get('session');
      read.onsuccess = () => { const token = read.result?.token || null; db.close(); resolve(token); };
      read.onerror = () => { db.close(); reject(read.error); };
    };
  });
}
"""


@pytest.fixture
def native_browser(monkeypatch):
    if sys.platform != "linux":
        pytest.skip("Native account session checks run in Linux Codex Cloud only")
    from playwright.sync_api import sync_playwright

    monkeypatch.setenv("PYTHON_KEYRING_BACKEND", "keyring.backends.fail.Keyring")
    monkeypatch.delenv("APPLYPILOT_KEYCHAIN", raising=False)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True, args=["--use-mock-keychain", "--password-store=basic"],
        )
        yield browser
        browser.close()


def _context(browser, options=None):
    context = browser.new_context(service_workers="block", ignore_https_errors=False, **(options or {}))
    allowed = {"https://" + _TENANT + "/", "https://" + _FOREIGN + "/"}
    context.route("**/*", lambda route: route.fulfill(status=200, content_type="text/html",
                                                     body="<!doctype html><title>Fictional account fixture</title>")
                  if route.request.url in allowed else route.abort())
    return context


@pytest.mark.parametrize("namespace", ["", "fixture:Acme"], ids=["host_scope", "named_tenant"])
def test_native_new_context_restores_tenant_indexeddb_without_foreign_origin(native_browser, tmp_path, namespace):
    store = SessionStore(tmp_path)
    source = _context(native_browser)
    page = source.new_page()
    page.goto("https://" + _TENANT + "/")
    page.evaluate(_SEED, "synthetic-tenant-token")
    page.goto("https://" + _FOREIGN + "/")
    page.evaluate(_SEED, "synthetic-foreign-token")
    source.add_cookies([
        {"name": "fixture-auth", "value": "synthetic-tenant-cookie", "domain": _TENANT, "path": "/", "secure": True},
        {"name": "fixture-auth", "value": "synthetic-foreign-cookie", "domain": _FOREIGN, "path": "/", "secure": True},
    ])
    saved = store.save(source, _TENANT, namespace=namespace, account_email=_ACCOUNT)
    source.close()
    state = json.loads(saved.read_text())["storage_state"]
    assert [origin["origin"] for origin in state["origins"]] == ["https://" + _TENANT]
    assert [database["name"] for database in state["origins"][0]["indexedDB"]] == [_DATABASE]
    assert {cookie["domain"] for cookie in state["cookies"]} == {_TENANT}
    assert stat.S_IMODE(saved.stat().st_mode) == 0o600
    assert stat.S_IMODE(store.directory.stat().st_mode) == 0o700

    options = store.context_options(_TENANT, namespace=namespace, account_email=_ACCOUNT)
    assert set(options["storage_state"]) == {"cookies", "origins"}
    restored = _context(native_browser, options)
    page = restored.new_page()
    page.goto("https://" + _TENANT + "/")
    assert page.evaluate(_READ) == "synthetic-tenant-token"
    assert page.evaluate("localStorage.getItem('fixture-auth')") == "synthetic-tenant-token"
    assert [cookie["value"] for cookie in restored.cookies("https://" + _TENANT)] == ["synthetic-tenant-cookie"]
    page.goto("https://" + _FOREIGN + "/")
    assert page.evaluate(_READ) is None
    assert page.evaluate("localStorage.getItem('fixture-auth')") is None
    assert restored.cookies("https://" + _FOREIGN) == []
    restored.close()


def test_native_same_host_tenant_namespaces_restore_only_their_own_indexeddb(native_browser, tmp_path):
    store = SessionStore(tmp_path)
    for tenant in ("Acme", "Other"):
        context = _context(native_browser)
        page = context.new_page()
        page.goto("https://" + _TENANT + "/")
        page.evaluate(_SEED, "synthetic-" + tenant)
        store.save(context, _TENANT, namespace="fixture:" + tenant, account_email=_ACCOUNT)
        context.close()
    assert store.path(_TENANT, namespace="fixture:Acme", account_email=_ACCOUNT) != store.path(
        _TENANT, namespace="fixture:Other", account_email=_ACCOUNT,
    )
    for tenant in ("Acme", "Other", "Missing"):
        context = _context(native_browser, store.context_options(_TENANT, namespace="fixture:" + tenant,
                                                                account_email=_ACCOUNT))
        page = context.new_page()
        page.goto("https://" + _TENANT + "/")
        assert page.evaluate(_READ) == (None if tenant == "Missing" else "synthetic-" + tenant)
        context.close()


def test_native_same_tenant_two_account_emails_isolate_cookies_and_indexeddb(native_browser, tmp_path):
    store = SessionStore(tmp_path)
    namespace = "fixture:Acme"
    accounts = (_ACCOUNT, "other+applications@example.test")
    for index, account in enumerate(accounts):
        context = _context(native_browser)
        page = context.new_page()
        page.goto("https://" + _TENANT + "/")
        page.evaluate(_SEED, "synthetic-account-" + str(index))
        context.add_cookies([{"name": "fixture-account", "value": "cookie-" + str(index),
                              "domain": _TENANT, "path": "/", "secure": True}])
        store.save(context, _TENANT, namespace=namespace, account_email=account)
        context.close()
    assert store.path(_TENANT, namespace=namespace, account_email=accounts[0]) != store.path(
        _TENANT, namespace=namespace, account_email=accounts[1],
    )
    for index, account in enumerate((*accounts, "missing@example.test", None)):
        options = store.context_options(_TENANT, namespace=namespace, account_email=account)
        context = _context(native_browser, options)
        page = context.new_page()
        page.goto("https://" + _TENANT + "/")
        expected = "synthetic-account-" + str(index) if index < 2 else None
        assert page.evaluate(_READ) == expected
        assert [cookie["value"] for cookie in context.cookies()] == (["cookie-" + str(index)] if index < 2 else [])
        context.close()


def test_native_legacy_and_relabelled_account_state_are_never_loaded_or_changed(native_browser, tmp_path):
    store = SessionStore(tmp_path)
    context = _context(native_browser)
    page = context.new_page()
    page.goto("https://" + _TENANT + "/")
    page.evaluate(_SEED, "synthetic-old-account")
    namespace = "fixture:Acme"
    saved = store.save(context, _TENANT, namespace=namespace, account_email=_ACCOUNT)
    context.close()
    envelope = json.loads(saved.read_text())
    suffix = hashlib.sha256(namespace.encode()).hexdigest()
    legacy = store.directory / f"{_TENANT}--{suffix}.json"
    legacy.write_text(json.dumps(envelope["storage_state"]))
    legacy.chmod(0o600)
    before = legacy.read_bytes()
    # No bound state exists for this other applicant. The old host/tenant file
    # cannot supply it, even though it contains an actual IndexedDB token.
    other = "different@example.test"
    restored = _context(native_browser, store.context_options(_TENANT, namespace=namespace, account_email=other))
    page = restored.new_page()
    page.goto("https://" + _TENANT + "/")
    assert page.evaluate(_READ) is None and restored.cookies() == []
    restored.close()
    relabelled = store.path(_TENANT, namespace=namespace, account_email=other)
    relabelled.write_bytes(saved.read_bytes())
    relabelled.chmod(0o600)
    with pytest.raises(ValueError, match="account_session_binding_invalid"):
        store.context_options(_TENANT, namespace=namespace, account_email=other)
    assert legacy.read_bytes() == before
    assert relabelled.read_bytes() == saved.read_bytes()
