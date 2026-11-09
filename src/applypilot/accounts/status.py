# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Redacted local account readiness; no network, browser, or secret-file writes."""
from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

from .credentials import FileCredentialStore, SecretPassword
from .email_verify import ImapSettings


def account_readiness(app_dir: Path, job_urls: Iterable[str] = ()) -> dict[str, bool | int]:
    """Inspect mailbox/vault configuration and distinct requested tenant policies.

    Configured means local settings exist. It does not open the mailbox or
    expose an address, password, token, session, or verification message.
    """
    from applypilot.autopilot.employer_policy import _policy_document, account_namespace, load_account_policy
    from applypilot.platforms import resolve_platform

    store = FileCredentialStore(app_dir)
    vault_available = store.is_available()
    mailbox_configured = False
    try:
        from .model_mailbox import CodexMailFetcher, mailbox_backend

        if mailbox_backend(app_dir) == "model":
            mailbox_configured = CodexMailFetcher(app_dir).configured
        else:
            settings = ImapSettings.from_environment(app_dir)
            if settings is None and vault_available:
                stored = store.inspect_settings("imap")
                if stored:
                    settings = ImapSettings(stored["host"], stored["user"], SecretPassword(stored["password"]))
            mailbox_configured = settings is not None
    except (OSError, ValueError, RuntimeError, TypeError, KeyError):
        pass
    try:
        policy_count = len(_policy_document(app_dir)["policies"])
    except (OSError, ValueError, RuntimeError):
        policy_count = 0
    missing, seen = 0, set()
    for url in job_urls:
        match = resolve_platform(url)
        namespace = account_namespace(match) if match else str(url)
        if namespace in seen:
            continue
        seen.add(namespace)
        try:
            if match is None:
                raise ValueError("account_platform_unrecognized")
            load_account_policy(app_dir, match)
        except (OSError, ValueError, RuntimeError):
            missing += 1
    return {"mailbox_configured": mailbox_configured, "vault_available": vault_available,
            "tenant_policy_count": policy_count, "tenant_policy_missing_count": missing}
