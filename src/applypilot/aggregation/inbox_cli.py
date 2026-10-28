# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Explicit local job capture/import and an honest deadline-aware inbox."""
from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console

inbox_app = typer.Typer(help="Import validated internship releases or save reviewed jobs.", no_args_is_help=True)


def _store():
    from applypilot.aggregation.store import AggregationStore
    from applypilot.cli import _aggregation_data_paths, _bootstrap_config_only
    _bootstrap_config_only()
    database, runs, _ = _aggregation_data_paths()
    return AggregationStore(database, run_dir=runs)


@inbox_app.command("import")
def import_release(
    release: Path = typer.Option(..., "--release", exists=True, dir_okay=False),
    manifest: Path | None = typer.Option(None, "--manifest", exists=True, dir_okay=False),
) -> None:
    """Validate a complete local JSON/CSV release before publishing any change."""
    from applypilot.aggregation.inbox import TrustedInbox
    from applypilot.aggregation.models import SourceKind
    from applypilot.aggregation.sources.internshipdeadlines import load_release
    store = None
    try:
        loaded = load_release(release, manifest)
        store = _store()
        payload = TrustedInbox(store).save(loaded.jobs, source=SourceKind.INTERNSHIPDEADLINES,
                                         import_key=loaded.release_id, content_sha256=loaded.sha256, sequence=loaded.sequence)
        Console().print_json(data={"snapshot": f"{payload['run_id']}@{payload['revision']}",
                                  "release_id": loaded.release_id, "release_sha256": loaded.sha256,
                                  "jobs": payload["candidate_count"], "submission_authorized": False})
    except (ValueError, KeyError, OSError) as exc:
        typer.echo(f"Inbox import stopped: {exc}", err=True)
        raise typer.Exit(1) from exc
    finally:
        if store is not None:
            store.close()


@inbox_app.command("capture")
def save_capture(
    url: str = typer.Option(..., "--url"),
    title: str = typer.Option("", "--title"), company: str = typer.Option("", "--company"),
    location: str = typer.Option("", "--location"), application_url: str = typer.Option("", "--application-url"),
    text: str = typer.Option("", "--text"),
    text_file: Path | None = typer.Option(None, "--text-file", exists=True, dir_okay=False),
    html_file: Path | None = typer.Option(None, "--html-file", exists=True, dir_okay=False),
    reviewed: bool = typer.Option(False, "--reviewed", help="Confirm the extracted/corrected job before saving."),
    deadline: str = typer.Option("", "--deadline"),
    deadline_kind: str = typer.Option("UNKNOWN", "--deadline-kind"),
    deadline_certainty: str = typer.Option("unknown", "--deadline-certainty"),
    deadline_timezone: str = typer.Option("", "--deadline-timezone"),
    availability: str = typer.Option("unknown", "--availability"),
    requisition_id: str = typer.Option("", "--requisition-id"),
    track: str = typer.Option("", "--track"), season: str = typer.Option("", "--season"),
) -> None:
    """Preview a pasted job; only --reviewed saves it into the shared inbox."""
    from applypilot.aggregation.capture import capture_job, capture_payload
    from applypilot.aggregation.inbox import TrustedInbox
    from applypilot.aggregation.models import SourceKind
    from applypilot.aggregation.sources.internshipdeadlines import read_local
    from applypilot.aggregation.timing import Deadline
    store = None
    try:
        timing = Deadline.from_metadata({"deadline_kind": deadline_kind, "deadline_value": deadline,
                                        "deadline_certainty": deadline_certainty, "deadline_timezone": deadline_timezone}) if deadline or deadline_kind != "UNKNOWN" else None
        job = capture_job(url=url, title=title, company=company, location=location, application_url=application_url,
                          text=read_local(text_file).decode() if text_file else text,
                          html=read_local(html_file).decode() if html_file else "", reviewed=reviewed, deadline=timing,
                          availability=availability, track=track, season=season, requisition_id=requisition_id)
        if not reviewed:
            Console().print_json(data={"preview": capture_payload(job), "saved": False, "next_action": "correct_fields_then_repeat_with_reviewed"})
            return
        store = _store()
        payload = TrustedInbox(store).save([job], source=SourceKind.REVIEWED_CAPTURE,
                                          import_key=job.source_job_id, content_sha256=job.source_job_id)
        Console().print_json(data={"saved": True, "snapshot": f"{payload['run_id']}@{payload['revision']}",
                                  "jobs": payload["candidate_count"], "submission_authorized": False})
    except (ValueError, KeyError, OSError) as exc:
        typer.echo(f"Job capture stopped: {exc}", err=True)
        raise typer.Exit(1) from exc
    finally:
        if store is not None:
            store.close()


@inbox_app.command("list")
def list_jobs(history: bool = typer.Option(False, "--history"),
              cohort: list[str] | None = typer.Option(None, "--cohort"),
              track: list[str] | None = typer.Option(None, "--track")) -> None:
    """Show deadline precision, provenance and next action; preserve closed history."""
    from applypilot.aggregation.inbox import TrustedInbox
    store = _store()
    try:
        Console().print_json(data=TrustedInbox(store).view(history=history, cohorts=tuple(cohort or []), tracks=tuple(track or [])))
    except KeyError:
        Console().print_json(data={"jobs": [], "submission_authorized": False})
    finally:
        store.close()
