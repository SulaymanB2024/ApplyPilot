# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Composition over the existing discovery and canonical workflow stores."""
from __future__ import annotations

import asyncio
import json
import re
import secrets
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def start_or_resume(
    *, query: str | None, terms: list[str], locations: list[str], run_id: str | None,
    response: Path | None, snapshot: str | None,
    source_names: list[str] | None = None, idl_release: Path | None = None,
    idl_manifest: Path | None = None, capture_import: Path | None = None, inbox: bool = False,
) -> dict[str, Any]:
    from applypilot import config
    from applypilot.cli import _aggregation_data_paths, _build_aggregation_sources, _one_active_handoff_request
    from applypilot.autonomy.runner import prepare_run, advance_artifact_run
    from applypilot.autonomy.handoff import import_response_artifact
    from applypilot.workflow import WorkflowStore
    from applypilot.tracker.sync import refresh_tracker, require_tracker_consistency
    with WorkflowStore(config.APP_DIR / "workflow.sqlite3") as workflow:
        require_tracker_consistency(workflow)
        if run_id:
            if query or terms or snapshot or source_names or idl_release or idl_manifest or capture_import or inbox:
                raise ValueError("resume binds the existing query and snapshot; supply only --run-id and optional --response")
            run_dir = workflow.source_run_dir(run_id)
            if response:
                import_response_artifact(request_path=_one_active_handoff_request(run_dir), input_path=response)
            ledger = json.loads((run_dir / "fact_ledger.json").read_text())
            result = advance_artifact_run(run_dir=run_dir, approved_fact_digest=str(ledger["digest"]))
            status = workflow.sync_batch_result(run_dir=run_dir, result=result)
            return {"run_id": run_id, "status": status, "handoff": result, "tracker_projection": refresh_tracker(workflow), "next_action": "review_queue_or_service_exact_handoff", "submission_authorized": False}
        if inbox:
            from applypilot.aggregation.inbox import INBOX_QUERY
            if snapshot or terms or source_names or idl_release or idl_manifest or capture_import:
                raise ValueError("--inbox selects its exact committed local snapshot")
            if query and query != INBOX_QUERY:
                raise ValueError("the saved inbox binds its existing query; omit --query")
            query = INBOX_QUERY
        if not query or response:
            raise ValueError("a new run requires --query and cannot import a response")
        from applypilot.aggregation.store import AggregationStore
        db_path, run_root, cache_path = _aggregation_data_paths()
        aggregation = AggregationStore(db_path, run_dir=run_root)
        try:
            if inbox:
                from applypilot.aggregation.inbox import INBOX_RUN
                snapshot = f"{INBOX_RUN}@{aggregation.latest_revision(INBOX_RUN)}"
            if snapshot:
                if not re.fullmatch(r"[a-zA-Z0-9_.:-]{1,120}@[1-9][0-9]*", snapshot):
                    raise ValueError("snapshot must be an exact RUN_ID@REVISION")
                agg_id, revision = snapshot.rsplit("@", 1)
                path, payload = aggregation.verify_snapshot_chain(agg_id, int(revision))
            else:
                if not terms:
                    raise ValueError("new discovery requires at least one explicit --term")
                from applypilot.aggregation.models import AggregationRequest
                from applypilot.aggregation.orchestrator import Aggregator
                from applypilot.observability.events import EventJournal
                agg_id = "agg-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + secrets.token_hex(4)
                directory = run_root / agg_id
                directory.mkdir(parents=True, exist_ok=False, mode=0o700)
                adapters = _build_aggregation_sources(
                    source_names=source_names or ([] if idl_release or capture_import else ["cache", "direct_ats", "workday"]),
                    import_path=None, cache_db_path=cache_path, internshipdeadlines_path=idl_release,
                    internshipdeadlines_manifest=idl_manifest, capture_path=capture_import)
                aggregator = Aggregator(store=aggregation, journal=EventJournal(directory / "events.ndjson", run_id=agg_id), sources=adapters)
                result = asyncio.run(aggregator.run(agg_id, AggregationRequest(
                    query=query, query_terms=tuple(terms), locations=tuple(locations), mode="quick",
                    global_deadline_seconds=15.0, per_source_timeout_seconds=10.0,
                )))
                path, payload = aggregation.get_snapshot(agg_id, int(result["revision"]))
            paths = prepare_run(
                query=query, output_dir=config.APP_DIR / "autonomy-runs", aggregation_snapshot_path=path,
                aggregation_snapshot_revision=int(payload["revision"]), aggregation_snapshot_sha256=str(payload["sha256"]),
                legacy_web_discovery=False,
            )
            new_id = workflow.register_run(Path(paths["run_dir"]))
            return {
                "run_id": new_id, "run_dir": str(paths["run_dir"]), "snapshot": f"{agg_id}@{payload['revision']}",
                "status": workflow.status(new_id), "request_path": str(paths.get("request") or ""),
                "tracker_projection": refresh_tracker(workflow),
                "next_action": "service_exact_handoff_or_resume_run", "submission_authorized": False,
            }
        finally:
            aggregation.close()
