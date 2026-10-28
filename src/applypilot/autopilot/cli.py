# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Autopilot command group."""
from __future__ import annotations

import typer

from applypilot import config
from applypilot.copilot.settings import CopilotSettings
from applypilot.autopilot.schedule import install, uninstall

autopilot_app = typer.Typer(help="Run and schedule approval-bound unattended preparation.", no_args_is_help=True)


@autopilot_app.command("enable")
def enable(daily_cap: int = typer.Option(10, "--daily-cap", min=1, max=50)) -> None:
    """Enable final submission for matched jobs, at most ``--daily-cap`` per local day."""
    current = CopilotSettings.load(config.APP_DIR)
    current.model_copy(update={"auto_submit": True, "daily_submit_cap": daily_cap}).save(config.APP_DIR)
    typer.echo(f"Autopilot submission enabled (daily cap: {daily_cap}).")


@autopilot_app.command("disable")
def disable() -> None:
    """Turn off final submission without changing other preferences."""
    current = CopilotSettings.load(config.APP_DIR)
    current.model_copy(update={"auto_submit": False}).save(config.APP_DIR)
    typer.echo("Autopilot submission disabled.")


@autopilot_app.command("status")
def status() -> None:
    """Show submission settings, today's count, and the latest run."""
    import json
    from datetime import datetime
    from applypilot.autopilot.submit import SubmissionTracker
    settings = CopilotSettings.load(config.APP_DIR)
    tracker = SubmissionTracker(config.APP_DIR)
    today = datetime.now().astimezone().date().isoformat()
    runs = sorted((config.APP_DIR / "runs").glob("*.json")) if (config.APP_DIR / "runs").exists() else []
    summary = json.loads(runs[-1].read_text(encoding="utf-8")) if runs else None
    typer.echo(json.dumps({"auto_submit": settings.auto_submit, "daily_submit_cap": settings.daily_submit_cap,
                           "submit_attempts_today": tracker.attempts_on(today),
                           "last_run": summary}, indent=2, sort_keys=True))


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
