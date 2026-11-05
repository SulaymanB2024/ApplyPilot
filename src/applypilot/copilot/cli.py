# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""One resumable entry point and an exact-job approval queue."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated, Optional

import typer

from applypilot.answers import Answer, AnswerBank, AnswerSource, AnswerStatus, AnswerService
from applypilot.autofill import FieldState
from applypilot.copilot.service import FormAssistant, JobContext, checked_plan, confirmed_profile, load_profile, ranked_profile_skills, reviewed_navigation, write_private_json
from applypilot.tracker import ApplicationTracker
from applypilot.tracker.sync import refresh_tracker, require_tracker_consistency, tracker_path

copilot_app = typer.Typer(help="Discover, prepare, assist forms, and review one exact job before submission.")


def _bootstrap() -> None:
    from applypilot.cli import _bootstrap_config_only
    _bootstrap_config_only()


@copilot_app.command("settings")
def settings_command(
    action: str = typer.Argument(..., help="show or set"),
    key: Optional[str] = typer.Argument(None),
    value: Optional[str] = typer.Argument(None),
) -> None:
    """Show or update applicant-owned Copilot settings (never submission)."""
    _bootstrap()
    from applypilot import config
    from applypilot.copilot.settings import CopilotSettings
    current = CopilotSettings.load(config.APP_DIR)
    if action == "show":
        if key is not None or value is not None:
            raise typer.BadParameter("show does not accept a key or value")
    elif action == "set":
        if key is None or value is None:
            raise typer.BadParameter("set requires KEY VALUE")
        if key not in CopilotSettings.model_fields:
            raise typer.BadParameter(f"unknown settings key: {key}")
        try:
            parsed = json.loads(value)
        except json.JSONDecodeError:
            parsed = value
        try:
            current = CopilotSettings.model_validate({**current.model_dump(mode="json"), key: parsed})
        except ValueError as exc:
            raise typer.BadParameter(str(exc)) from exc
        current.save(config.APP_DIR)
    else:
        raise typer.BadParameter("action must be show or set")
    typer.echo(current.model_dump_json(indent=2))


@copilot_app.command("run")
def run(
    query: Optional[str] = typer.Option(None, "--query"),
    term: Optional[list[str]] = typer.Option(None, "--term"),
    location: Optional[list[str]] = typer.Option(None, "--location"),
    run_id: Optional[str] = typer.Option(None, "--run-id"),
    response: Optional[Path] = typer.Option(None, "--response"),
    aggregation_snapshot: Optional[str] = typer.Option(None, "--aggregation-snapshot"),
    source: Optional[list[str]] = typer.Option(None, "--source"),
    idl_release: Optional[Path] = typer.Option(None, "--idl-release", exists=True, dir_okay=False),
    idl_manifest: Optional[Path] = typer.Option(None, "--idl-manifest", exists=True, dir_okay=False),
    capture_import: Optional[Path] = typer.Option(None, "--capture-import", exists=True, dir_okay=False),
    inbox: bool = typer.Option(False, "--inbox", help="Prepare from the latest committed local job inbox."),
) -> None:
    """Start discovery or resume the canonical workflow up to its next handoff."""
    _bootstrap()
    from rich.console import Console
    from applypilot.copilot.runner import start_or_resume
    try:
        result = start_or_resume(query=query, terms=term or [], locations=location or [], run_id=run_id, response=response,
                                 snapshot=aggregation_snapshot, source_names=source, idl_release=idl_release,
                                 idl_manifest=idl_manifest, capture_import=capture_import, inbox=inbox)
        Console().print_json(data=result)
    except (ValueError, RuntimeError) as exc:
        typer.echo(f"Copilot stopped: {exc}", err=True)
        raise typer.Exit(1) from exc


@copilot_app.command("fields")
def fields(
    run_id: str = typer.Option(..., "--run-id"),
    candidate: str = typer.Option(..., "--candidate"),
    snapshot: Path = typer.Option(..., "--snapshot", exists=True, dir_okay=False),
    reviewed_application_url: Optional[str] = typer.Option(None, "--reviewed-application-url", help="Exact observed Apply destination you reviewed for this job."),
    navigation_evidence: Optional[Path] = typer.Option(None, "--navigation-evidence", exists=True, dir_okay=False, help="Local screenshot or DOM evidence of the reviewed Apply navigation."),
    suggest_answers: bool = typer.Option(False, "--suggest-answers", help="Use your configured LLM for proposals; all generated answers require review."),
) -> None:
    """Plan captured browser controls using the run's confirmed local facts."""
    _bootstrap()
    from applypilot import config
    from applypilot.cli import _confirmed_form_fact_snapshot
    from applypilot.workflow import WorkflowStore
    with WorkflowStore(config.APP_DIR / "workflow.sqlite3") as store:
        require_tracker_consistency(store)
        matches = [item for item in store.shortlist(run_id, limit=100) if item["candidate_id"] == candidate]
        if len(matches) != 1:
            raise typer.BadParameter("candidate is not in this run's reviewed shortlist")
        row = matches[0]
        data = json.loads(snapshot.read_text(encoding="utf-8"))
        if data.get("gate"):
            raise typer.BadParameter("observed account/challenge gate requires review; no form fill is authorized")
        try:
            binding = reviewed_navigation(row["official_url"], str(data.get("url", "")), reviewed_application_url, navigation_evidence)
        except ValueError as exc:
            raise typer.BadParameter(str(exc)) from exc
        fact_digest, raw_profile = _confirmed_form_fact_snapshot(store, run_id)
        fact_path = store.source_run_dir(run_id) / "workflow-facts" / f"facts.{fact_digest}.json"
        profile = load_profile(confirmed_profile(raw_profile, json.loads(fact_path.read_text())))
        from applypilot.profile_v2 import DocumentKind, DocumentVariant
        paths = store.reviewed_materials(run_id, candidate)
        documents = []
        for kind, keys in [(DocumentKind.RESUME, ("resume_pdf", "resume_text")), (DocumentKind.COVER_LETTER, ("cover_letter_pdf", "cover_letter"))]:
            selected = next((str(paths[key]) for key in keys if paths.get(key)), None)
            if selected:
                documents.append(DocumentVariant(document_id=candidate + "-" + kind.value, kind=kind, path=selected, applicant_reviewed=True))
        descriptions = [FieldState(**item) for item in data["fields"]]
        if not descriptions:
            raise typer.BadParameter("no form controls were observed; do not treat this as a successful dry-run")
        from applypilot.copilot.settings import CopilotSettings
        assistant = FormAssistant(
            answer_bank=AnswerBank(config.APP_DIR / "answers.json"),
            settings=CopilotSettings.load(config.APP_DIR),
        )
        plan = assistant.plan(descriptions, profile, JobContext(
            row["official_url"], row["company"], row["title"], str(row.get("requisition_id") or ""),
            str(data.get("job_description") or ""),
        ), source_fact_digest=fact_digest, documents=documents)
        from dataclasses import replace
        plan = replace(plan, application_binding=binding)
        if suggest_answers:
            plan = assistant.suggest(plan, AnswerService(assistant.answer_bank), profile)
        payload = plan.to_dict()
        path = store.save_copilot_plan(run_id, candidate, payload)
        tracker = ApplicationTracker(tracker_path())
        try:
            assistant.track(plan, tracker)
        finally:
            tracker.connection.close()
        from rich.console import Console
        Console().print_json(data={
            "plan_path": str(path), "sha256": payload["sha256"], "counts": payload["counts"],
            "required_unresolved": payload["required_unresolved"], "submission_authorized": False,
            "ranked_profile_skills": ranked_profile_skills(profile, plan.job.description),
            "tracker_projection": refresh_tracker(store),
        })


@copilot_app.command("queue")
def queue(run_id: str = typer.Option(..., "--run-id"), history: bool = typer.Option(False, "--history")) -> None:
    """Show exact URLs, materials, form evidence, and unresolved fields."""
    _bootstrap()
    from applypilot import config
    from applypilot.workflow import WorkflowStore
    from rich.console import Console
    with WorkflowStore(config.APP_DIR / "workflow.sqlite3") as store:
        rows = store.queue(run_id, history=history)
        for row in rows:
            path = store.source_run_dir(run_id) / "copilot" / f"{row['candidate_id']}.plan.json"
            row["copilot_plan_path"] = str(path) if path.exists() else None
            row["copilot_plan"] = json.loads(path.read_text()) if path.exists() else None
            history = store.candidate_status(run_id, row["candidate_id"])
            row["stage"], row["attempts"] = history["stage"], history["attempts"]
        Console().print_json(data={"run_id": run_id, "jobs": rows, "approval_is_per_job": True,
                                  "tracker_projection": refresh_tracker(store)})


@copilot_app.command("resume-preparation")
def resume_preparation_command(
    run_id: Annotated[str, typer.Option("--run-id")], candidate: Annotated[str, typer.Option("--candidate")],
    snapshot: Annotated[Path, typer.Option("--snapshot", exists=True, dir_okay=False)],
    verification: Annotated[Path, typer.Option("--verification", exists=True, dir_okay=False)],
    reviewed_application_url: Annotated[str | None, typer.Option("--reviewed-application-url")] = None,
    navigation_evidence: Annotated[Path | None, typer.Option("--navigation-evidence", exists=True, dir_okay=False)] = None,
) -> None:
    """Resume a saved fill through confirmed facts, materials and current posting review."""
    _bootstrap()
    from rich.console import Console

    from applypilot import config
    from applypilot.autopilot.review import resume_preparation

    result = resume_preparation(config.APP_DIR, run_id=run_id, candidate_id=candidate, snapshot=snapshot,
                                 verification=verification, reviewed_application_url=reviewed_application_url,
                                 navigation_evidence=navigation_evidence)
    Console().print_json(data=result)


@copilot_app.command("history")
def history(
    run_id: str = typer.Option(..., "--run-id"),
    candidate: str = typer.Option(..., "--candidate"),
) -> None:
    """Resume one posting's saved drafts, exact attempts and receipt references."""
    _bootstrap()
    from applypilot import config
    from applypilot.workflow import WorkflowStore
    from rich.console import Console
    with WorkflowStore(config.APP_DIR / "workflow.sqlite3") as store:
        Console().print_json(data={**store.candidate_history(run_id, candidate),
                                  "tracker_projection": refresh_tracker(store)})


@copilot_app.command("correct-requisition")
def correct_requisition(
    run_id: str = typer.Option(..., "--run-id"), candidate: str = typer.Option(..., "--candidate"),
    legacy_id: str = typer.Option(..., "--legacy-id"), requisition: str = typer.Option(..., "--requisition"),
) -> None:
    """Explicitly repair an unattempted legacy ID and invalidate its old review."""
    _bootstrap()
    from applypilot import config
    from applypilot.workflow import WorkflowStore
    from rich.console import Console
    with WorkflowStore(config.APP_DIR / "workflow.sqlite3") as store:
        result = store.correct_legacy_requisition(run_id=run_id, candidate_id=candidate,
                                                  legacy_requisition_id=legacy_id, requisition_id=requisition)
        Console().print_json(data={**result, "tracker_projection": refresh_tracker(store)})


@copilot_app.command("begin-attempt")
def begin_attempt(
    approval_id: str = typer.Option(..., "--approval-id"), candidate: str = typer.Option(..., "--candidate"),
) -> None:
    """Record the approved driver's start immediately before its final action.

    This marker performs no browser action and is not a submission receipt.
    An acknowledged attempt must be reconciled before any retry.
    """
    _bootstrap()
    from applypilot import config
    from applypilot.workflow import WorkflowStore
    from rich.console import Console
    with WorkflowStore(config.APP_DIR / "workflow.sqlite3") as store:
        require_tracker_consistency(store)
        result = store.mark_submission_attempted(approval_id=approval_id, candidate_id=candidate)
        Console().print_json(data={**result, "tracker_projection": refresh_tracker(store)})


@copilot_app.command("review")
def review(run_id: str = typer.Option(..., "--run-id"), output: Path = typer.Option(Path("applypilot-review.html"), "--output"), json_mode: bool = typer.Option(False, "--json")) -> None:
    """Write a read-only deadline-ordered review page, or print its JSON data."""
    _bootstrap()
    from applypilot import config
    from applypilot.copilot.review_queue import load_review_queue, write_html
    from applypilot.workflow import WorkflowStore
    with WorkflowStore(config.APP_DIR / "workflow.sqlite3") as store:
        data = load_review_queue(run_id, store, ApplicationTracker(config.DB_PATH))
    typer.echo(json.dumps(data, indent=2, ensure_ascii=False) if json_mode else str(write_html(data, output)))


@copilot_app.command("dry-run")
def dry_run(
    run_id: str = typer.Option(..., "--run-id"),
    candidate: str = typer.Option(..., "--candidate"),
    request: Optional[Path] = typer.Option(None, "--request", exists=True, dir_okay=False),
    response: Optional[Path] = typer.Option(None, "--response", exists=True, dir_okay=False),
) -> None:
    """Request a visible review without account creation, OTP, or submission."""
    _bootstrap()
    from applypilot import config
    from applypilot.apply.browser_actions import BrowserInterventionPolicy
    from applypilot.cli import _confirmed_form_fact_snapshot
    from applypilot.workflow import WorkflowStore
    from rich.console import Console
    with WorkflowStore(config.APP_DIR / "workflow.sqlite3") as store:
        if request is not None or response is not None:
            if request is None or response is None:
                raise typer.BadParameter("--request and --response must be supplied together")
            packet = json.loads(request.read_text())
            if packet.get("run_id") != run_id or packet.get("candidate_id") != candidate or packet.get("mode") != "dry_run":
                raise typer.BadParameter("browser request belongs to another run, candidate, or mode")
            result = store.import_browser_response(request_path=request, input_path=response)
            Console().print_json(data={**result, "tracker_projection": refresh_tracker(store)})
            return
        require_tracker_consistency(store)
        fact_digest, _ = _confirmed_form_fact_snapshot(store, run_id)
        row = store.candidate_status(run_id, candidate)
        path = store.source_run_dir(run_id) / "copilot" / f"{candidate}.plan.json"
        checked_plan(path, official_url=row["official_url"], fact_digest=fact_digest)
        requests = store.create_dry_run_requests(
            run_id=run_id, candidate_ids=[candidate], form_fact_digest=fact_digest,
            action_policy=BrowserInterventionPolicy.create(),
        )
        Console().print_json(data={"requests": [str(item) for item in requests], "submission_authorized": False,
                                  "tracker_projection": refresh_tracker(store)})


@copilot_app.command("answer")
def approve_answer(
    run_id: str = typer.Option(..., "--run-id"),
    candidate: str = typer.Option(..., "--candidate"),
    field_id: str = typer.Option(..., "--field-id"),
    value: Optional[list[str]] = typer.Option(None, "--value", help="Your reviewed answer; repeat for checkbox choices."),
    clear_choices: bool = typer.Option(False, "--clear-choices", help="Explicitly leave all choices in this checkbox group unchecked."),
    check: bool = typer.Option(False, "--check", help="Explicitly check a standalone checkbox after reviewing its statement."),
) -> None:
    """Save one user-reviewed answer; regenerate the field plan afterward."""
    _bootstrap()
    from applypilot import config
    from applypilot.workflow import WorkflowStore
    with WorkflowStore(config.APP_DIR / "workflow.sqlite3") as store:
        store.candidate_status(run_id, candidate)
        path = store.source_run_dir(run_id) / "copilot" / f"{candidate}.plan.json"
        data = json.loads(path.read_text())
        matches = [f for f in data["fields"] if f["field_id"] == field_id]
        if len(matches) != 1:
            raise typer.BadParameter("field is not uniquely present in the current plan")
        field = matches[0]
        choices = tuple(field.get("options") or ())
        values = value or []
        if check:
            if values or clear_choices or field.get("control_type") != "checkbox" or len(choices) != 1:
                raise typer.BadParameter("--check selects one standalone checkbox without other values")
            values = [choices[0]]
        if clear_choices and (values or field.get("control_type") != "checkbox"):
            raise typer.BadParameter("--clear-choices applies only to an otherwise empty checkbox selection")
        if not values and not clear_choices:
            raise typer.BadParameter("supply an explicit --value or --clear-choices")
        if choices and any(item not in choices for item in values):
            raise typer.BadParameter("answer is not one of this field's exact choices")
        if len(values) > 1 and field.get("control_type") != "checkbox":
            raise typer.BadParameter("multiple values apply only to a checkbox group")
        approved_value = tuple(values) if field.get("control_type") == "checkbox" else values[0]
        store.invalidate_form_review(run_id=run_id, candidate_id=candidate, reason="user_reviewed_answer_changed")
        AnswerBank(config.APP_DIR / "answers.json").approve(Answer(
            field_id, field["label"], approved_value, AnswerSource.SAVED, AnswerStatus.APPROVED,
            context_key=str(field["answer_context_key"]), choices=choices,
        ))
        # This file is no longer the current proposal. Existing approval bindings
        # fail closed until a new snapshot is planned and reviewed.
        data["required_unresolved"] = sorted(set(data.get("required_unresolved") or []) | {field_id})
        data.pop("sha256", None)
        write_private_json(path, data)
        typer.echo("Answer saved for this job. Regenerate the plan and repeat the visible dry-run before approval.")


@copilot_app.command("approve")
def approve(
    run_id: str = typer.Option(..., "--run-id"),
    candidate: str = typer.Option(..., "--candidate"),
    plan_digest: str = typer.Option(..., "--plan-digest", help="Exact SHA-256 shown in the reviewed queue."),
    applicant_confirmation: Optional[list[str]] = typer.Option(None, "--applicant-confirmation"),
) -> None:
    """Approve this exact job after reviewing its fields, documents, and dry-run."""
    _bootstrap()
    from applypilot import config
    from applypilot.apply.browser_actions import BrowserInterventionPolicy
    from applypilot.cli import _confirmed_form_fact_snapshot
    from applypilot.workflow import WorkflowStore
    from rich.console import Console
    with WorkflowStore(config.APP_DIR / "workflow.sqlite3") as store:
        require_tracker_consistency(store)
        require_tracker_consistency(store)
        fact_digest, _ = _confirmed_form_fact_snapshot(store, run_id)
        row = store.candidate_status(run_id, candidate)
        path = store.source_run_dir(run_id) / "copilot" / f"{candidate}.plan.json"
        plan = checked_plan(path, official_url=row["official_url"], fact_digest=fact_digest)
        if plan["sha256"] != plan_digest:
            raise typer.BadParameter("reviewed plan digest does not match the current plan")
        approval = store.create_approval(
            run_id=run_id, candidate_ids=[candidate], form_fact_digest=fact_digest, max_submissions=1,
            action_policy=BrowserInterventionPolicy.create(applicant_confirmations=applicant_confirmation or ()),
        )
        Console().print_json(data={**approval, "tracker_projection": refresh_tracker(store)})


@copilot_app.command("confirm-materials")
def confirm_materials(
    run_id: Annotated[str, typer.Option("--run-id")],
    candidate: Annotated[str, typer.Option("--candidate")],
    hold_id: Annotated[str, typer.Option("--hold-id")],
    packet_digest: Annotated[str, typer.Option("--packet-digest")],
    material_digest: Annotated[str, typer.Option("--material-digest")],
    confirm_contents: Annotated[bool, typer.Option("--confirm-contents")] = False,
) -> None:
    """Record your review of the exact files and requirement for this job."""
    if not confirm_contents:
        raise typer.BadParameter("requires --confirm-contents after reviewing the exact files and material requirement")
    _bootstrap()
    from applypilot import config
    from applypilot.workflow import WorkflowStore
    from rich.console import Console
    with WorkflowStore(config.APP_DIR / "workflow.sqlite3") as store:
        require_tracker_consistency(store)
        review = store.confirm_material_review(
            run_id, candidate, hold_id=hold_id, packet_digest=packet_digest,
            material_digest=material_digest, applicant_confirmed_contents=True,
        )
        Console().print_json(data={"material_review": review, "tracker_projection": refresh_tracker(store)})


@copilot_app.command("execute")
def execute(
    approval_id: str = typer.Option(..., "--approval-id"),
    request: Optional[Path] = typer.Option(None, "--request", exists=True, dir_okay=False),
    response: Optional[Path] = typer.Option(None, "--response", exists=True, dir_okay=False),
) -> None:
    """Resume only the canonical transport bound to an existing exact-job approval."""
    if request is not None or response is not None:
        if request is None or response is None:
            raise typer.BadParameter("--request and --response must be supplied together")
        packet = json.loads(request.read_text())
        if packet.get("approval_id") != approval_id or packet.get("mode") != "submit":
            raise typer.BadParameter("browser request belongs to another approval or mode")
    from applypilot.cli import execute_workflow_batch
    execute_workflow_batch(approval_id=approval_id, request=request, response=response)
