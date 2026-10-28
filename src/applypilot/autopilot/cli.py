# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Autopilot command group."""
from __future__ import annotations

import typer

from applypilot.autopilot.schedule import install, uninstall

autopilot_app = typer.Typer(help="Run and schedule approval-bound unattended preparation.", no_args_is_help=True)


@autopilot_app.command("run")
def run_cycle() -> None:
    """Run one configured discovery-to-submit-gate cycle."""
    from applypilot.autopilot.runtime import build_runner
    summary = build_runner().run()
    typer.echo(f"Run log: {summary.markdown_path}")


@autopilot_app.command("install-schedule")
def install_schedule(
    every: str = typer.Option(..., "--every", help="Interval such as 2h or 30m."),
    print_plist: bool = typer.Option(False, "--print", help="Print without writing."),
    load: bool = typer.Option(False, "--load", help="Load with launchctl after writing."),
) -> None:
    """Write (but by default do not load) a current-user launchd plist."""
    try:
        path, content = install(every, print_only=print_plist, load=load)
    except ValueError as exc:
        raise typer.BadParameter(str(exc), param_hint="--every") from exc
    typer.echo(content.decode() if print_plist else str(path))


@autopilot_app.command("uninstall-schedule")
def uninstall_schedule() -> None:
    """Remove the current-user launchd plist if present."""
    typer.echo("removed" if uninstall() else "not installed")
