# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Private local account and mailbox administration; no Keychain access."""
from __future__ import annotations

import getpass

import typer

from applypilot import config

from .credentials import forget_password
from .email_verify import save_imap_settings
from .sessions import SessionStore

accounts_app = typer.Typer(help="Manage private ATS credentials, email verification, and sessions.", no_args_is_help=True)


@accounts_app.command("status")
def status(host: str = typer.Argument(...), email: str = typer.Option("", "--email")) -> None:
    """Report only whether local state exists; never print credentials."""
    store = SessionStore(config.APP_DIR)
    typer.echo(f"host={host.casefold()} session_saved={str(store.exists(host)).lower()}")


@accounts_app.command("setup-email")
def setup_email() -> None:
    """Explicitly save IMAP settings in the private encrypted local vault."""
    host = typer.prompt("IMAP host")
    user = typer.prompt("IMAP user")
    password = getpass.getpass("IMAP app password: ")
    save_imap_settings(host, user, password)
    typer.echo("IMAP settings saved in the private encrypted local vault.")


@accounts_app.command("forget")
def forget(host: str = typer.Argument(...), email: str = typer.Option("", "--email")) -> None:
    """Delete a tenant session and, when supplied, its credential."""
    SessionStore(config.APP_DIR).forget(host)
    if email:
        forget_password(host, email)
    typer.echo(f"Forgot local account state for {host.casefold()}.")
