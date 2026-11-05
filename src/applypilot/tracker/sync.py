# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Best-effort read-model refresh after the authoritative workflow commits."""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import TYPE_CHECKING, Any

from applypilot.tracker.projection import ProjectionConflict
from applypilot.tracker.store import ApplicationTracker, TrackerIdentityConflict

if TYPE_CHECKING:
    from applypilot.workflow import WorkflowStore


def tracker_path(workflow: WorkflowStore | None = None) -> Path:
    from applypilot import config
    app_dir = workflow.path.parent if workflow is not None else config.APP_DIR
    return app_dir / config.DB_PATH.name


def refresh_tracker(workflow: WorkflowStore) -> dict[str, Any]:
    """A tracker outage cannot turn a committed outcome into a failed action."""
    tracker = None
    try:
        tracker = ApplicationTracker(tracker_path(workflow))
        return {"pending": False, **workflow.project_tracker(tracker)}
    except (sqlite3.Error, OSError, ProjectionConflict, TrackerIdentityConflict) as exc:
        blocked = isinstance(exc, (ProjectionConflict, TrackerIdentityConflict))
        return {"pending": True, "blocked": blocked, "error_type": type(exc).__name__,
                "next_action": "reconcile_tracker_lineage" if blocked else "replay_tracker_projection"}
    finally:
        if tracker is not None:
            tracker.connection.close()


def require_tracker_consistency(workflow: WorkflowStore) -> dict[str, Any]:
    """Known backup/identity conflicts halt new actions; receipts may still commit."""
    result = refresh_tracker(workflow)
    if result.get("blocked"):
        raise ProjectionConflict("tracker identity or backup lineage conflict; reconcile before new actions")
    return result
