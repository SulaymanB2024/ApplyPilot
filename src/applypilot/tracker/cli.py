# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Command-line views and export for the application tracker."""

from __future__ import annotations

import json
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from applypilot.tracker.store import ApplicationTracker
from applypilot.tracker.applied_index import AppliedPostingIndex

tracker_app = typer.Typer(help="View and export the application tracker.", no_args_is_help=True)
console = Console()


@tracker_app.command("view")
def view(application_id: str | None = typer.Argument(None)) -> None:
    """View one complete record, or a summary table of all applications."""
    tracker = ApplicationTracker()
    if application_id:
        try:
            console.print_json(json.dumps(tracker.get(application_id)))
        except KeyError as exc:
            console.print(f"Unknown application: {application_id}", style="red")
            raise typer.Exit(1) from exc
        return
    table = Table("ID", "Employer", "Role", "Requisition", "Status", "Updated")
    for row in tracker.list():
        table.add_row(
            str(row["application_id"]), str(row["employer"]), str(row["role"]),
            str(row["requisition_id"]), str(row["current_status"]), str(row["updated_at"]),
        )
    console.print(table)


@tracker_app.command("export")
def export(destination: Path = typer.Option(..., "--output", "-o")) -> None:
    """Export application summaries as UTF-8 CSV."""
    count = ApplicationTracker().export_csv(destination)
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
