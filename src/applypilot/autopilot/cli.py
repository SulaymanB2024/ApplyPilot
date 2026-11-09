# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Autopilot command group."""
from __future__ import annotations

from pathlib import Path

import typer

from applypilot import config
from applypilot.autopilot.schedule import install, uninstall
from applypilot.copilot.settings import CopilotSettings

autopilot_app = typer.Typer(help="Run and schedule approval-bound unattended preparation.", no_args_is_help=True)
_FAILED_RETRY_OPTION = typer.Option(
    None, "--retry-failed-cycle", exists=True, dir_okay=False,
    help="Retry only zero-progress WorkflowError preparations from this app's saved run once; requires --prepare-only.",
)
_STOPPED_JOB_OPTION = typer.Option(None, "--resume-stopped-job", help="Prepare only this exact STOP-interrupted job once.")
_STOPPED_SESSION_OPTION = typer.Option(
    None, "--stopped-session", exists=True, file_okay=False,
    help="Original stopped prepare-only session; requires --resume-stopped-job and --retry-failed-cycle.",
)


@autopilot_app.command("enable")
def enable(
    daily_cap: int | None = typer.Option(None, "--daily-cap", min=1, max=50, help="Daily limit (default: 10)."),
    unlimited: bool = typer.Option(False, "--unlimited", help="Enable submission with no daily limit."),
) -> None:
    """Enable final submission for eligible jobs under the existing approval checks."""
    if unlimited and daily_cap is not None:
        raise typer.BadParameter("choose either --daily-cap or --unlimited")
    cap = "unlimited" if unlimited else daily_cap or 10
    current = CopilotSettings.load(config.APP_DIR)
    current.model_copy(update={"auto_submit": True, "daily_submit_cap": cap}).save(config.APP_DIR)
    typer.echo(f"Autopilot submission enabled (daily cap: {cap}).")


@autopilot_app.command("disable")
def disable() -> None:
    """Turn off final submission without changing other preferences."""
    current = CopilotSettings.load(config.APP_DIR)
    current.model_copy(update={"auto_submit": False}).save(config.APP_DIR)
    typer.echo("Autopilot submission disabled.")


@autopilot_app.command("status")
def status() -> None:
    """Show submission settings, each ATS's hold, today's count, and the latest run."""
    import fcntl
    import json
    from datetime import datetime

    from applypilot.autopilot import readiness
    from applypilot.autopilot.submit import SubmissionTracker
    from applypilot.accounts.status import account_readiness
    settings = CopilotSettings.load(config.APP_DIR)
    tracker = SubmissionTracker(config.APP_DIR)
    today = datetime.now().astimezone().date().isoformat()
    runs = sorted((config.APP_DIR / "runs").glob("*.json")) if (config.APP_DIR / "runs").exists() else []
    summary = json.loads(runs[-1].read_text(encoding="utf-8")) if runs else None
    active = False
    try:
        with (config.APP_DIR / "autopilot.lock").open("rb") as handle:
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                active = True
    except FileNotFoundError:
        pass
    if summary and summary.get("cycle_status") == "running" and not active:
        summary = {**summary, "cycle_status": "interrupted"}
    ats = {name: readiness.state(config.APP_DIR, name) for name in readiness.KNOWN_ATS}
    typer.echo(json.dumps({"auto_submit": settings.auto_submit, "daily_submit_cap": settings.daily_submit_cap,
                           "unconfirmed_submission_policy": settings.unconfirmed_submission_policy,
                           "accounts": {**account_readiness(config.APP_DIR),
                                        "enabled": settings.automatic_employer_accounts},
                           "submit_attempts_today": tracker.attempts_on(today),
                           "ats": {name: {"submission": "enabled" if row["enabled"] else "held",
                                          "claimed_fills_correct": f"{row['correct']}/{row['claimed']}",
                                          "rate": row["rate"], "reason": row["reason"]} for name, row in ats.items()},
                           "worker_active": active, "last_run": summary}, indent=2, sort_keys=True))


@autopilot_app.command("record-readiness")
def record_readiness(
    summary: Path = typer.Option(..., "--summary", exists=True, dir_okay=False,
                                 help="summary.json from a sealed measurement."),
) -> None:
    """Record per-ATS claimed-fill correctness from a sealed measurement (the only kind that can lift a hold)."""
    import json

    from applypilot.autopilot import readiness
    try:
        entries = readiness.record(config.APP_DIR, json.loads(summary.read_text(encoding="utf-8")),
                                   source=summary.name)
    except (ValueError, KeyError, TypeError) as exc:
        raise typer.BadParameter(str(exc), param_hint="--summary") from exc
    for name in sorted(entries):
        row = readiness.state(config.APP_DIR, name)
        typer.echo(f"{name}: {'enabled' if row['enabled'] else 'held'} ({row['correct']}/{row['claimed']}; {row['reason']})")


@autopilot_app.command("unconfirmed-disposition")
def unconfirmed_disposition(
    job_id: str = typer.Option(..., "--job-id"),
    job_url: str = typer.Option(..., "--job-url"),
    apply: bool = typer.Option(False, "--apply", help="Append the explicitly reviewed do-not-retry disposition."),
    intent_sha256: str | None = typer.Option(None, "--intent-sha256"),
    unconfirmed_sha256: str | None = typer.Option(None, "--unconfirmed-sha256"),
) -> None:
    """Preview or quarantine one exact unresolved submit; delivery stays unconfirmed."""
    import json

    from applypilot.autopilot.submission_disposition import mark_unconfirmed_no_retry, preview_no_retry

    try:
        if apply:
            if not intent_sha256 or not unconfirmed_sha256:
                raise ValueError("--apply requires both digests from the previewed attempt")
            mark_unconfirmed_no_retry(config.APP_DIR, job_id=job_id, url=job_url,
                                      intent_sha256=intent_sha256, unconfirmed_sha256=unconfirmed_sha256)
            typer.echo("Delivery stays unconfirmed. This attempt will not be retried.")
        else:
            if intent_sha256 is not None or unconfirmed_sha256 is not None:
                raise ValueError("digests are only used with --apply")
            typer.echo(json.dumps(preview_no_retry(config.APP_DIR, job_id=job_id, url=job_url), sort_keys=True))
    except BlockingIOError as exc:
        raise typer.BadParameter("the submission worker still owns a lease") from exc
    except (OSError, TypeError, ValueError, KeyError) as exc:
        raise typer.BadParameter(str(exc)) from exc


@autopilot_app.command("run")
def run_cycle(
    prepare_only: bool = typer.Option(False, "--prepare-only", help="Queue preparations without submitting or using accounts; keep saved settings."),
    retry_failed_cycle: Path | None = _FAILED_RETRY_OPTION,
    resume_stopped_job: str | None = _STOPPED_JOB_OPTION,
    stopped_session: Path | None = _STOPPED_SESSION_OPTION,
    only_job_id: str | None = typer.Option(None, "--only-job-id", help="Process this exact discovered job; requires --only-job-url."),
    only_job_url: str | None = typer.Option(None, "--only-job-url", help="Exact application URL paired with --only-job-id."),
    ignore_job_fit: bool = typer.Option(False, "--ignore-job-fit", help="Skip keyword and schedule fit for one exact job in this run."),
) -> None:
    """Run one configured discovery-to-submit-gate cycle."""
    from applypilot.autopilot.runtime import build_runner
    from applypilot.autopilot.target import ApplicationTarget, TargetSelectionError, scope_discovery

    try:
        target = ApplicationTarget.from_options(only_job_id, only_job_url)
    except TargetSelectionError as exc:
        raise typer.BadParameter(str(exc), param_hint="--only-job-id/--only-job-url") from exc
    if (resume_stopped_job is None) != (stopped_session is None) or (
        resume_stopped_job is not None and retry_failed_cycle is None
    ):
        raise typer.BadParameter("requires an exact job, --stopped-session and --retry-failed-cycle together",
                                 param_hint="--resume-stopped-job")
    if retry_failed_cycle is not None and not prepare_only:
        raise typer.BadParameter("requires --prepare-only", param_hint="--retry-failed-cycle")
    if ignore_job_fit:
        if target is None or prepare_only:
            raise typer.BadParameter("requires an exact job ID and URL in a submission run", param_hint="--ignore-job-fit")
        runner = build_runner(ignore_job_fit_for=target)
    else:
        runner = build_runner(prepare_only=prepare_only)
        runner.discover = scope_discovery(runner.discover, target)
    try:
        summary = runner.run(retry_failed_cycle=retry_failed_cycle, resume_stopped_job=resume_stopped_job,
                             stopped_session=stopped_session) if retry_failed_cycle is not None else runner.run()
    except TargetSelectionError as exc:
        raise typer.BadParameter(str(exc), param_hint="--only-job-id/--only-job-url") from exc
    except ValueError as exc:
        if retry_failed_cycle is None:
            raise
        raise typer.BadParameter(str(exc), param_hint="--retry-failed-cycle") from exc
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
