# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Command-line views and export for the application tracker."""

from __future__ import annotations

import json
from contextlib import contextmanager
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from applypilot.tracker.store import ApplicationTracker
from applypilot.tracker.applied_index import AppliedPostingIndex
from applypilot.tracker.sync import refresh_tracker, tracker_path

tracker_app = typer.Typer(help="View and export the application tracker.", no_args_is_help=True)
console = Console()


@contextmanager
def _tracker():
    from applypilot import config
    from applypilot.cli import _bootstrap_config_only
    from applypilot.workflow import WorkflowStore
    _bootstrap_config_only()
    workflow_path = config.APP_DIR / "workflow.sqlite3"
    if workflow_path.exists():
        with WorkflowStore(workflow_path) as workflow:
            projection = refresh_tracker(workflow)
            if projection["pending"]:
                typer.echo("Tracker projection pending; canonical history remains in copilot history.", err=True)
    tracker = ApplicationTracker(tracker_path())
    try:
        yield tracker
    finally:
        tracker.connection.close()


@tracker_app.command("view")
def view(application_id: str | None = typer.Argument(None)) -> None:
    """View one complete record, or a summary table of all applications."""
    with _tracker() as tracker:
        if application_id:
            try:
                console.print_json(json.dumps(tracker.get(application_id)))
            except KeyError as exc:
                console.print(f"Unknown application: {application_id}", style="red")
                raise typer.Exit(1) from exc
            return
        table = Table("ID", "Employer", "Role", "Requisition", "Stage", "Manual status", "Updated")
        for row in tracker.list():
            table.add_row(
                str(row["application_id"]), str(row["employer"]), str(row["role"]),
                str(row["requisition_id"]), str(row["stage"]), str(row["manual_status"]), str(row["updated_at"]),
            )
        console.print(table)


@tracker_app.command("export")
def export(destination: Path = typer.Option(..., "--output", "-o")) -> None:
    """Export application summaries as UTF-8 CSV."""
    with _tracker() as tracker:
        count = tracker.export_csv(destination)
    console.print(f"Exported {count} application(s) to {destination}")


@tracker_app.command("applied-export")
def applied_export(json_output: bool = typer.Option(False, "--json")) -> None:
    """Export posting IDs and applied states without personal data."""
    if not json_output:
        raise typer.BadParameter("use --json", param_hint="--json")
    typer.echo(json.dumps(AppliedPostingIndex().export(), separators=(",", ":")))


@tracker_app.command("mark-applied")
def mark_applied(
    url: str = typer.Option(..., "--url"),
    employer: str = typer.Option(..., "--employer"),
    title: str = typer.Option(..., "--title"),
) -> None:
    """Record an application the applicant reports submitting manually."""
    posting_id = AppliedPostingIndex().mark_applied(url=url, employer=employer, title=title)
    console.print(f"Marked applied: {posting_id}")


@tracker_app.command("save")
def save(
    url: str = typer.Option(..., "--url"),
    employer: str = typer.Option(..., "--employer"),
    title: str = typer.Option(..., "--title"),
    description: str = typer.Option(..., "--description"),
) -> None:
    """Save a posting from a page ApplyPilot cannot fill."""
    posting_id = AppliedPostingIndex().save(
        url=url, employer=employer, title=title, description=description,
    )
    console.print(f"Saved posting: {posting_id}")


@tracker_app.command("replay")
def replay() -> None:
    """Rebuild committed tracker history without retrying browser actions."""
    from applypilot import config
    from applypilot.cli import _bootstrap_config_only
    from applypilot.workflow import WorkflowStore
    _bootstrap_config_only()
    with WorkflowStore(config.APP_DIR / "workflow.sqlite3") as workflow:
        result = refresh_tracker(workflow)
    console.print_json(data=result)
    if result["pending"]:
        raise typer.Exit(1)
