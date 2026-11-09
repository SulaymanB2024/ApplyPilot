# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Private local account and mailbox administration; no Keychain access."""
from __future__ import annotations

import getpass
import json
import warnings
from urllib.parse import urlsplit

import typer

from applypilot import config

from .credentials import CredentialRecord, FileCredentialStore, SecretPassword
from .email_verify import ImapMailbox, ImapSettings, save_imap_settings
from .identity import effective_account_email, normalize_account_email
from .sessions import SessionStore, _safe_host

accounts_app = typer.Typer(help="Manage private ATS credentials, email verification, and sessions.", no_args_is_help=True)


def _target(value: str, namespace: str) -> tuple[str, str]:
    from applypilot.autopilot.employer_policy import account_namespace
    from applypilot.platforms import resolve_platform

    match = resolve_platform(value)
    if match is not None:
        expected = account_namespace(match)
        if namespace and namespace != expected:
            raise ValueError("account_namespace_mismatch")
        return _safe_host(urlsplit(match.canonical_job_url).hostname or ""), expected
    if (not isinstance(namespace, str) or len(namespace) > 500
            or namespace != namespace.strip() or any(ord(char) < 32 or ord(char) == 127 for char in namespace)):
        raise ValueError("account_namespace_invalid")
    return _safe_host(value), namespace


def _email(value: str = "") -> str | None:
    if value:
        return normalize_account_email(value)
    from applypilot.copilot.settings import CopilotSettings

    settings = CopilotSettings.load(config.APP_DIR)
    path = config.APP_DIR / "profile.json"
    raw = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if not isinstance(raw, dict):
        raise ValueError("account_profile_invalid")
    # Legacy profiles use personal.email; current profiles use contact.email.
    profile = raw if "contact" in raw else {"contact": raw.get("personal", {})}
    return effective_account_email(profile, settings)


def _hidden_password(prompt: str) -> str:
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            return getpass.getpass(prompt)
    except (getpass.GetPassWarning, EOFError, KeyboardInterrupt):
        typer.echo("Run setup in an interactive terminal so the password can be hidden.", err=True)
        raise typer.Exit(1) from None


@accounts_app.command("status")
def status(host: str = typer.Argument(..., help="Exact ATS posting URL, or a legacy tenant host."),
           email: str = typer.Option("", "--email"), namespace: str = typer.Option("", "--namespace")) -> None:
    """Report only whether local state exists; never print credentials."""
    try:
        host, namespace = _target(host, namespace)
        account_email = _email(email)
        saved = SessionStore(config.APP_DIR).exists(host, namespace=namespace, account_email=account_email)
        credential = (FileCredentialStore(config.APP_DIR).load(host, account_email, namespace=namespace)
                      if account_email else None)
    except (OSError, RuntimeError, ValueError, TypeError):
        typer.echo("Could not read the bound local account state.", err=True)
        raise typer.Exit(1) from None
    typer.echo(f"host={host} email_bound={str(account_email is not None).lower()} "
               f"session_saved={str(saved).lower()} credential_saved={str(credential is not None).lower()}")


@accounts_app.command("configure-tenant")
def configure_tenant(
    job_url: str = typer.Argument(..., help="Exact posting URL on a recognized ATS."),
    sender_domain: list[str] = typer.Option([], "--sender-domain", help="Reviewed verification sender domain; repeatable."),
    verification_host: list[str] = typer.Option([], "--verification-host", help="Reviewed verification host; paired with each path."),
    verification_path_pattern: list[str] = typer.Option([], "--verification-path-pattern", help="Full verification path regex; repeatable."),
    allowed_term: list[str] = typer.Option([], "--allowed-term", help="Exact approved account-terms label; repeatable."),
    otp_pattern: str | None = typer.Option(None, "--otp-pattern", help="Reviewed verification-code regex."),
    subject_pattern: str | None = typer.Option(None, "--subject-pattern", help="Reviewed verification-subject regex."),
    auth_endpoint: list[str] = typer.Option([], "--auth-endpoint", help="Exact tenant auth POST URL; repeatable."),
) -> None:
    """Validate and save one tenant's non-secret account verification policy."""
    from applypilot.autopilot.employer_policy import account_namespace, configure_account_policy
    from applypilot.platforms import resolve_platform

    try:
        match = resolve_platform(job_url)
        if match is None or len(verification_host) != len(verification_path_pattern):
            raise ValueError("account_policy_invalid")
        entry = {"sender_domains": [domain.casefold().strip() for domain in sender_domain],
                 "verification_links": [{"host": host.casefold().strip(), "path_pattern": pattern}
                                        for host, pattern in zip(verification_host, verification_path_pattern)],
                 "allowed_terms": allowed_term}
        if otp_pattern is not None:
            entry["otp_pattern"] = otp_pattern
        if subject_pattern is not None:
            entry["subject_pattern"] = subject_pattern
        if auth_endpoint:
            entry["auth_endpoints"] = auth_endpoint
        configure_account_policy(config.APP_DIR, match, entry)
    except (OSError, RuntimeError, ValueError, TypeError):
        typer.echo("Could not configure the tenant: check the posting, sender domains, verification rules and auth endpoints.", err=True)
        raise typer.Exit(1) from None
    typer.echo(f"Account policy configured for {account_namespace(match)}.")


@accounts_app.command("set-credentials", hidden=True)
def set_credentials(
    job_url: str = typer.Argument(..., help="Exact posting URL on a recognized ATS."),
    email: str = typer.Option("", "--email", help="Defaults to the configured application email."),
    namespace: str = typer.Option("", "--namespace", hidden=True),
) -> None:
    """Provision existing account credentials through a hidden password prompt."""
    from applypilot.platforms import resolve_platform

    try:
        if resolve_platform(job_url) is None:
            raise ValueError("account_platform_unrecognized")
        host, namespace = _target(job_url, namespace)
        account_email = _email(email)
        if account_email is None:
            raise ValueError("account_email_unavailable")
        store = FileCredentialStore(config.APP_DIR)
        existing = store.load(host, account_email, namespace=namespace)
        if existing and existing.state == "pending" and existing.signup_submitted:
            raise ValueError("account_signup_pending")
    except (OSError, RuntimeError, ValueError, TypeError):
        typer.echo("Could not bind credentials to this posting and account. Pending signups must finish verification first.", err=True)
        raise typer.Exit(1) from None
    password = _hidden_password("Existing account password: ")
    try:
        if not password or len(password) > 4096 or any(char in password for char in "\r\n\x00"):
            raise ValueError("account_password_invalid")
        store.save(host, account_email, CredentialRecord(SecretPassword(password), state="active"), namespace=namespace)
    except (OSError, RuntimeError, ValueError, TypeError):
        typer.echo("Could not save credentials in the private encrypted local vault.", err=True)
        raise typer.Exit(1) from None
    typer.echo("Account credentials saved in the private encrypted local vault.")


@accounts_app.command("use-mailbox")
def use_mailbox(backend: str = typer.Argument(..., help="model uses connected Gmail; imap uses saved IMAP settings.")) -> None:
    """Select the read-only verification transport without changing any address."""
    from .model_mailbox import save_mailbox_backend

    try:
        save_mailbox_backend(config.APP_DIR, backend)
    except (OSError, ValueError):
        typer.echo("Choose a supported mailbox backend: model or imap.", err=True)
        raise typer.Exit(1) from None
    typer.echo(f"Verification mailbox backend set to {backend}.")


@accounts_app.command("setup-email")
def setup_email(
    host: str | None = typer.Option(None, "--host", help="IMAP server, for example imap.gmail.com."),
    user: str | None = typer.Option(None, "--user", help="Mailbox address."),
) -> None:
    """Verify inbox access and save the app password in the private vault."""
    host = (host or typer.prompt("IMAP host")).strip()
    user = (user or typer.prompt("IMAP user")).strip()
    password = _hidden_password("IMAP app password: ")
    try:
        settings = ImapSettings(host, user, SecretPassword(password))
        ImapMailbox(settings).verify_connection()
        save_imap_settings(host, user, password, app_dir=config.APP_DIR)
    except (OSError, RuntimeError, ValueError):
        typer.echo("Could not set up the mailbox. No new settings were saved.", err=True)
        raise typer.Exit(1) from None
    typer.echo("Inbox verified read-only. Settings saved in the private encrypted local vault.")


@accounts_app.command("email-status")
def email_status(check: bool = typer.Option(False, "--check", help="Verify the saved inbox connection.")) -> None:
    """Report email setup without showing credentials or messages."""
    from .model_mailbox import default_mailbox

    try:
        mailbox = default_mailbox(config.APP_DIR)
        if not mailbox.configured:
            typer.echo("Verification inbox is not configured.")
            raise typer.Exit(1)
        if check:
            verify = getattr(mailbox, "verify_connection", None)
            if callable(verify):
                verify()
            else:
                recipient = _email()
                if recipient is None:
                    raise ValueError("account_email_unavailable")
                mailbox.ensure_access(recipient)
    except (OSError, RuntimeError, ValueError):
        typer.echo("Could not open the verification inbox read-only.", err=True)
        raise typer.Exit(1) from None
    typer.echo("Verification inbox is reachable read-only." if check else "Verification inbox is configured.")


@accounts_app.command("forget")
def forget(host: str = typer.Argument(..., help="Exact ATS posting URL, or a legacy tenant host."),
           email: str = typer.Option("", "--email"), namespace: str = typer.Option("", "--namespace")) -> None:
    """Delete a tenant session and, when supplied, its credential."""
    try:
        host, namespace = _target(host, namespace)
        account_email = _email(email)
        if account_email is None:
            raise ValueError("account_email_unavailable")
        SessionStore(config.APP_DIR).forget(host, namespace=namespace, account_email=account_email)
        FileCredentialStore(config.APP_DIR).forget(host, account_email, namespace=namespace)
    except (OSError, RuntimeError, ValueError, TypeError):
        typer.echo("Could not forget the bound local account state. Supply the exact account email and tenant.", err=True)
        raise typer.Exit(1) from None
    typer.echo(f"Forgot bound local account state for {host}.")
