# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Private local account and mailbox administration; no Keychain access."""
from __future__ import annotations

import getpass
import warnings

import typer

from applypilot import config

from .credentials import SecretPassword, forget_password
from .email_verify import ImapMailbox, ImapSettings, save_imap_settings
from .sessions import SessionStore

accounts_app = typer.Typer(help="Manage private ATS credentials, email verification, and sessions.", no_args_is_help=True)


@accounts_app.command("status")
def status(host: str = typer.Argument(...), email: str = typer.Option("", "--email")) -> None:
    """Report only whether local state exists; never print credentials."""
    store = SessionStore(config.APP_DIR)
    typer.echo(f"host={host.casefold()} session_saved={str(store.exists(host)).lower()}")


@accounts_app.command("setup-email")
def setup_email(
    host: str | None = typer.Option(None, "--host", help="IMAP server, for example imap.gmail.com."),
    user: str | None = typer.Option(None, "--user", help="Mailbox address."),
) -> None:
    """Verify inbox access and save the app password in the private vault."""
    host = (host or typer.prompt("IMAP host")).strip()
    user = (user or typer.prompt("IMAP user")).strip()
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            password = getpass.getpass("IMAP app password: ")
    except getpass.GetPassWarning:
        typer.echo("Run setup in an interactive terminal so the app password can be hidden.", err=True)
        raise typer.Exit(1) from None
    try:
        settings = ImapSettings(host, user, SecretPassword(password))
        ImapMailbox(settings).verify_connection()
        save_imap_settings(host, user, password)
    except (OSError, RuntimeError, ValueError):
        typer.echo("Could not set up the mailbox. No new settings were saved.", err=True)
        raise typer.Exit(1) from None
    typer.echo("Inbox verified read-only. Settings saved in the private encrypted local vault.")


@accounts_app.command("email-status")
def email_status(check: bool = typer.Option(False, "--check", help="Verify the saved inbox connection.")) -> None:
    """Report email setup without showing credentials or messages."""
    try:
        mailbox = ImapMailbox(app_dir=config.APP_DIR)
        if not mailbox.configured:
            typer.echo("Verification inbox is not configured.")
            raise typer.Exit(1)
        if check:
            mailbox.verify_connection()
    except (OSError, RuntimeError, ValueError):
        typer.echo("Could not open the verification inbox read-only.", err=True)
        raise typer.Exit(1) from None
    typer.echo("Verification inbox is reachable read-only." if check else "Verification inbox is configured.")


@accounts_app.command("forget")
def forget(host: str = typer.Argument(...), email: str = typer.Option("", "--email")) -> None:
    """Delete a tenant session and, when supplied, its credential."""
    SessionStore(config.APP_DIR).forget(host)
    if email:
        forget_password(host, email)
    typer.echo(f"Forgot local account state for {host.casefold()}.")
