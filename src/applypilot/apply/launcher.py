"""Apply orchestration: acquire jobs, spawn agent sessions, track results.

This is the main entry point for the apply pipeline. It pulls jobs from
the database, launches Chrome + an agent executor for each one, parses the
result, and updates the database. Supports parallel workers via --workers.
"""

import atexit
import json
import logging
import os
import platform
import re
import signal
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

from rich.console import Console
from rich.live import Live

from applypilot import config
from applypilot.database import get_connection
from applypilot.apply import harness, prompt as prompt_mod
from applypilot.apply.chrome import (
    launch_chrome, cleanup_worker, kill_all_chrome,
    reset_worker_dir, cleanup_on_exit, _kill_process_tree,
    BASE_CDP_PORT,
)
from applypilot.apply.runtime import (
    breaker_open_until,
    canonical_job_id,
    domain_from_job_url,
    isoformat_utc,
    next_retry_at,
    should_open_breaker,
)
from applypilot.apply.dashboard import (
    init_worker, update_state, add_event, get_state,
    render_full, get_totals,
)

logger = logging.getLogger(__name__)

# Blocked sites loaded from config/sites.yaml
def _load_blocked():
    from applypilot.config import load_blocked_sites
    return load_blocked_sites()

# How often to poll the DB when the queue is empty (seconds)
POLL_INTERVAL = config.DEFAULTS["poll_interval"]

# Thread-safe shutdown coordination
_stop_event = threading.Event()

# Track active agent processes for skip (Ctrl+C) handling
_claude_procs: dict[int, subprocess.Popen] = {}
_claude_lock = threading.Lock()

# Register cleanup on exit
atexit.register(cleanup_on_exit)
if platform.system() != "Windows":
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))


# ---------------------------------------------------------------------------
# MCP config
# ---------------------------------------------------------------------------

def _make_mcp_config(cdp_port: int) -> dict:
    """Build MCP config dict for a specific CDP port."""
    return {
        "mcpServers": {
            "playwright": {
                "command": "npx",
                "args": [
                    "@playwright/mcp@latest",
                    f"--cdp-endpoint=http://localhost:{cdp_port}",
                    f"--viewport-size={config.DEFAULTS['viewport']}",
                ],
            },
        }
    }


# ---------------------------------------------------------------------------
# Database operations
# ---------------------------------------------------------------------------

def acquire_job(target_url: str | None = None, min_score: int = 7,
                worker_id: int = 0) -> dict | None:
    """Atomically acquire the next job to apply to.

    Args:
        target_url: Apply to a specific URL instead of picking from queue.
        min_score: Minimum fit_score threshold.
        worker_id: Worker claiming this job (for tracking).

    Returns:
        Job dict or None if the queue is empty.
    """
    conn = get_connection()
    try:
        conn.execute("BEGIN IMMEDIATE")
        now = isoformat_utc()

        if target_url:
            like = f"%{target_url.split('?')[0].rstrip('/')}%"
            canonical_target = canonical_job_id(target_url)
            row = conn.execute("""
                SELECT jobs.url, jobs.title, jobs.site, jobs.application_url,
                       jobs.tailored_resume_path, jobs.fit_score, jobs.location,
                       jobs.full_description, jobs.cover_letter_path,
                       jobs.canonical_job_id, jobs.apply_domain
                FROM jobs
                LEFT JOIN apply_domain_circuit_breakers breaker
                  ON breaker.domain = jobs.apply_domain
                WHERE (jobs.url = ? OR jobs.application_url = ? OR jobs.application_url LIKE ? OR jobs.url LIKE ?
                       OR jobs.canonical_job_id = ?)
                  AND jobs.tailored_resume_path IS NOT NULL
                  AND (jobs.apply_status IS NULL OR jobs.apply_status = 'failed')
                  AND jobs.applied_at IS NULL
                  AND (jobs.apply_attempts IS NULL OR jobs.apply_attempts < ?)
                  AND COALESCE(jobs.apply_error_class, '') != 'permanent'
                  AND (jobs.next_apply_attempt_at IS NULL OR jobs.next_apply_attempt_at <= ?)
                  AND (breaker.opened_until IS NULL OR breaker.opened_until <= ?)
                LIMIT 1
            """, (
                target_url,
                target_url,
                like,
                like,
                canonical_target,
                config.DEFAULTS["max_apply_attempts"],
                now,
                now,
            )).fetchone()
        else:
            blocked_sites, blocked_patterns = _load_blocked()
            # Build parameterized filters to avoid SQL injection
            params: list = [now, min_score]
            site_clause = ""
            if blocked_sites:
                placeholders = ",".join("?" * len(blocked_sites))
                site_clause = f"AND site NOT IN ({placeholders})"
                params.extend(blocked_sites)
            url_clauses = ""
            if blocked_patterns:
                url_clauses = " ".join("AND url NOT LIKE ?" for _ in blocked_patterns)
                params.extend(blocked_patterns)
            row = conn.execute(f"""
                SELECT jobs.url, jobs.title, jobs.site, jobs.application_url, jobs.tailored_resume_path,
                       jobs.fit_score, jobs.location, jobs.full_description, jobs.cover_letter_path,
                       jobs.canonical_job_id, jobs.apply_domain
                FROM jobs
                LEFT JOIN apply_domain_circuit_breakers breaker
                  ON breaker.domain = jobs.apply_domain
                WHERE jobs.tailored_resume_path IS NOT NULL
                  AND (jobs.apply_status IS NULL OR jobs.apply_status = 'failed')
                  AND (jobs.apply_attempts IS NULL OR jobs.apply_attempts < ?)
                  AND (jobs.next_apply_attempt_at IS NULL OR jobs.next_apply_attempt_at <= ?)
                  AND (breaker.opened_until IS NULL OR breaker.opened_until <= ?)
                  AND jobs.fit_score >= ?
                  {site_clause}
                  {url_clauses}
                ORDER BY jobs.fit_score DESC, jobs.url
                LIMIT 1
            """, [config.DEFAULTS["max_apply_attempts"], now] + params).fetchone()

        if not row:
            conn.rollback()
            return None

        # Skip manual ATS sites (unsolvable CAPTCHAs)
        from applypilot.config import is_manual_ats
        apply_url = row["application_url"] or row["url"]
        if is_manual_ats(apply_url):
            conn.execute(
                "UPDATE jobs SET apply_status = 'manual', apply_error = 'manual ATS', "
                "apply_error_class = 'permanent', next_apply_attempt_at = NULL WHERE url = ?",
                (row["url"],),
            )
            conn.commit()
            logger.info("Skipping manual ATS: %s", row["url"][:80])
            return None

        now = datetime.now(timezone.utc).isoformat()
        conn.execute("""
            UPDATE jobs SET apply_status = 'in_progress',
                           agent_id = ?,
                           last_attempted_at = ?,
                           canonical_job_id = COALESCE(NULLIF(canonical_job_id, ''), ?),
                           apply_domain = COALESCE(NULLIF(apply_domain, ''), ?)
            WHERE url = ?
        """, (
            f"worker-{worker_id}",
            now,
            row["canonical_job_id"] or canonical_job_id(row["url"], row["application_url"]),
            row["apply_domain"] or domain_from_job_url(row["application_url"] or row["url"]),
            row["url"],
        ))
        conn.commit()

        return dict(row)
    except Exception:
        conn.rollback()
        raise


def mark_result(url: str, status: str, error: str | None = None,
                permanent: bool = False, duration_ms: int | None = None,
                task_id: str | None = None,
                verification_confidence: str | None = None) -> None:
    """Update a job's apply status in the database."""
    conn = get_connection()
    now = datetime.now(timezone.utc).isoformat()
    row = conn.execute(
        "SELECT apply_attempts, application_url, apply_domain FROM jobs WHERE url = ?",
        (url,),
    ).fetchone()
    attempts_before = int(row["apply_attempts"] or 0) if row else 0
    attempts_after = attempts_before + (0 if status == "applied" else 1)
    domain = (
        (row["apply_domain"] if row else None)
        or domain_from_job_url((row["application_url"] if row else None) or url)
    )
    if status == "applied":
        conn.execute("""
            UPDATE jobs SET apply_status = 'applied', applied_at = ?,
                           apply_error = NULL, agent_id = NULL,
                           apply_duration_ms = ?, apply_task_id = ?,
                           verification_confidence = ?,
                           next_apply_attempt_at = NULL,
                           apply_error_class = NULL
            WHERE url = ?
        """, (now, duration_ms, task_id, verification_confidence, url))
        _record_domain_success(conn, domain)
    else:
        attempts = 99 if permanent else "COALESCE(apply_attempts, 0) + 1"
        retry_at = None if permanent else next_retry_at(attempts_after)
        error_class = "permanent" if permanent else "retryable"
        conn.execute(f"""
            UPDATE jobs SET apply_status = ?, apply_error = ?,
                           apply_attempts = {attempts}, agent_id = NULL,
                           apply_duration_ms = ?, apply_task_id = ?,
                           verification_confidence = ?,
                           next_apply_attempt_at = ?,
                           apply_error_class = ?
            WHERE url = ?
        """, (
            status,
            error or "unknown",
            duration_ms,
            task_id,
            verification_confidence,
            retry_at,
            error_class,
            url,
        ))
        if should_open_breaker(error or status):
            _record_domain_failure(conn, domain, error or status)
    conn.commit()


def mark_dry_run_verified(url: str, duration_ms: int | None = None) -> None:
    """Release an apply lock after a verified dry run without marking applied."""
    conn = get_connection()
    conn.execute("""
        UPDATE jobs SET apply_status = NULL, apply_error = NULL,
                       agent_id = NULL, apply_duration_ms = ?,
                       verification_confidence = 'dry_run',
                       next_apply_attempt_at = NULL,
                       apply_error_class = NULL
        WHERE url = ?
    """, (duration_ms, url))
    domain_row = conn.execute("SELECT apply_domain, application_url FROM jobs WHERE url = ?", (url,)).fetchone()
    domain = (
        (domain_row["apply_domain"] if domain_row else None)
        or domain_from_job_url((domain_row["application_url"] if domain_row else None) or url)
    )
    _record_domain_success(conn, domain)
    conn.commit()


def release_lock(url: str) -> None:
    """Release the in_progress lock without changing status."""
    conn = get_connection()
    conn.execute(
        "UPDATE jobs SET apply_status = NULL, agent_id = NULL WHERE url = ? AND apply_status = 'in_progress'",
        (url,),
    )
    conn.commit()


def _record_domain_failure(conn, domain: str, reason: str) -> None:
    """Increment and possibly open a domain circuit breaker."""
    if not domain:
        return
    now = isoformat_utc()
    row = conn.execute(
        "SELECT failure_count FROM apply_domain_circuit_breakers WHERE domain = ?",
        (domain,),
    ).fetchone()
    failure_count = (int(row["failure_count"] or 0) if row else 0) + 1
    opened_until = breaker_open_until() if failure_count >= 3 else None
    conn.execute("""
        INSERT INTO apply_domain_circuit_breakers
            (domain, failure_count, opened_until, last_reason, updated_at)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(domain) DO UPDATE SET
            failure_count = excluded.failure_count,
            opened_until = excluded.opened_until,
            last_reason = excluded.last_reason,
            updated_at = excluded.updated_at
    """, (domain, failure_count, opened_until, reason, now))


def _record_domain_success(conn, domain: str) -> None:
    """Clear a domain breaker after a confirmed healthy apply path."""
    if not domain:
        return
    conn.execute("""
        DELETE FROM apply_domain_circuit_breakers
        WHERE domain = ?
    """, (domain,))


# ---------------------------------------------------------------------------
# Utility modes (--gen, --mark-applied, --mark-failed, --reset-failed)
# ---------------------------------------------------------------------------

def gen_prompt(target_url: str, min_score: int = 7,
               model: str | None = None, worker_id: int = 0,
               agent_backend: str | None = None,
               supervisor_model: str | None = None,
               dry_run: bool = True) -> Path | None:
    """Generate a prompt file and print the agent CLI command for manual debugging.

    Returns:
        Path to the generated prompt file, or None if no job found.
    """
    job = acquire_job(target_url=target_url, min_score=min_score, worker_id=worker_id)
    if not job:
        return None

    # Read resume text
    resume_path = job.get("tailored_resume_path")
    txt_path = Path(resume_path).with_suffix(".txt") if resume_path else None
    resume_text = ""
    if txt_path and txt_path.exists():
        resume_text = txt_path.read_text(encoding="utf-8")

    settings = harness.load_settings(
        agent_backend=agent_backend,
        executor_model=model,
        supervisor_model=supervisor_model,
    )
    prompt = prompt_mod.build_prompt(job=job, tailored_resume=resume_text, dry_run=dry_run)
    prompt = f"{harness.prompt_header(settings)}\n\n{prompt}"

    # Release the lock so the job stays available
    release_lock(job["url"])

    # Write prompt file
    config.ensure_dirs()
    site_slug = (job.get("site") or "unknown")[:20].replace(" ", "_")
    prompt_file = config.LOG_DIR / f"prompt_{site_slug}_{job['title'][:30].replace(' ', '_')}.txt"
    prompt_file.write_text(prompt, encoding="utf-8")
    training_manifest_path = prompt_file.with_name(f"{prompt_file.stem}_training_manifest.json")
    training_manifest_path.write_text(
        json.dumps(prompt_mod.build_training_manifest(), indent=2),
        encoding="utf-8",
    )

    # Write MCP config for reference
    port = BASE_CDP_PORT + worker_id
    mcp_path = config.APP_DIR / f".mcp-apply-{worker_id}.json"
    mcp_path.write_text(json.dumps(_make_mcp_config(port)), encoding="utf-8")

    return prompt_file


def mark_job(url: str, status: str, reason: str | None = None) -> None:
    """Manually mark a job's apply status in the database.

    Args:
        url: Job URL to mark.
        status: Either 'applied' or 'failed'.
        reason: Failure reason (only for status='failed').
    """
    conn = get_connection()
    now = datetime.now(timezone.utc).isoformat()
    if status == "applied":
        conn.execute("""
            UPDATE jobs SET apply_status = 'applied', applied_at = ?,
                           apply_error = NULL, agent_id = NULL,
                           next_apply_attempt_at = NULL,
                           apply_error_class = NULL,
                           verification_confidence = 'manual'
            WHERE url = ?
        """, (now, url))
    else:
        conn.execute("""
            UPDATE jobs SET apply_status = 'failed', apply_error = ?,
                           apply_attempts = 99, agent_id = NULL,
                           next_apply_attempt_at = NULL,
                           apply_error_class = 'permanent',
                           verification_confidence = 'manual'
            WHERE url = ?
        """, (reason or "manual", url))
    conn.commit()


def reset_failed() -> int:
    """Reset all failed jobs so they can be retried.

    Returns:
        Number of jobs reset.
    """
    conn = get_connection()
    cursor = conn.execute("""
        UPDATE jobs SET apply_status = NULL, apply_error = NULL,
                       apply_attempts = 0, agent_id = NULL,
                       next_apply_attempt_at = NULL,
                       apply_error_class = NULL
        WHERE apply_status = 'failed'
          OR (apply_status IS NOT NULL AND apply_status != 'applied'
              AND apply_status != 'in_progress')
    """)
    conn.commit()
    return cursor.rowcount


def _run_deterministic_job(
    job: dict,
    port: int,
    worker_id: int,
    settings: harness.HarnessSettings,
    dry_run: bool,
    fact_ledger=None,
    authorization_manifest: Path | None = None,
) -> tuple[str, int]:
    """Run the code-first Codex apply controller for one job."""
    from applypilot.apply.controller import run_deterministic_controller

    mcp_config_path = config.APP_DIR / f".mcp-apply-{worker_id}.json"
    mcp_config_path.write_text(json.dumps(_make_mcp_config(port)), encoding="utf-8")

    worker_dir = reset_worker_dir(worker_id)
    controller_plan_path = worker_dir / "deterministic_controller_plan.json"
    controller_plan_path.write_text(
        json.dumps(
            {
                "mode": "deterministic_controller",
                "codex_fallback_model": settings.executor_model,
                "codex_fallback_effort": settings.executor_effort,
                "codex_service_tier": settings.model_service_tier,
                "dry_run": dry_run,
                "job_url": job.get("application_url") or job.get("url"),
                "account_creation_allowed": settings.allow_account_creation,
                "credential_provider": settings.credential_provider,
                "google_password_manager": settings.uses_google_password_manager,
                "onepassword_enabled": settings.uses_onepassword,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    training_manifest_path = worker_dir / "apply_training_manifest.json"
    training_manifest_path.write_text(
        json.dumps(prompt_mod.build_training_manifest(), indent=2),
        encoding="utf-8",
    )
    contract_path = harness.write_contract(
        worker_dir=worker_dir,
        worker_id=worker_id,
        port=port,
        job=job,
        settings=settings,
        prompt_path=controller_plan_path,
        mcp_config_path=mcp_config_path,
        training_manifest_path=training_manifest_path,
    )

    update_state(worker_id, status="applying", job_title=job["title"],
                 company=job.get("site", ""), score=job.get("fit_score", 0),
                 start_time=time.time(), actions=0, last_action="deterministic controller")
    add_event(f"[W{worker_id}] Deterministic controller: {job['title'][:40]} @ {job.get('site', '')}")

    result = run_deterministic_controller(
        job=job,
        port=port,
        worker_dir=worker_dir,
        settings=settings,
        dry_run=dry_run,
        fact_ledger=fact_ledger,
        authorization_manifest=authorization_manifest,
    )
    elapsed = max(result.duration_ms // 1000, 0)
    status = result.launcher_status()
    update_state(worker_id, status=result.status, last_action=f"{status} ({elapsed}s)")
    add_event(f"[W{worker_id}] {status.upper()} ({elapsed}s): {job['title'][:30]}")

    worker_log = config.LOG_DIR / f"worker-{worker_id}.log"
    with open(worker_log, "a", encoding="utf-8") as lf:
        lf.write(
            f"\n{'=' * 60}\n"
            f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {job['title']} @ {job.get('site', '')}\n"
            f"URL: {job.get('application_url') or job['url']}\n"
            f"Agent: deterministic-controller / {settings.executor_model} / "
            f"{settings.executor_effort}\n"
            f"Contract: {contract_path}\n"
            f"Result: {status}\n"
            f"Artifacts: {json.dumps(result.artifacts, indent=2)}\n"
            f"Evidence: {json.dumps(result.evidence, indent=2)}\n"
        )
    return status, result.duration_ms


# ---------------------------------------------------------------------------
# Per-job execution
# ---------------------------------------------------------------------------

def run_job(job: dict, port: int, worker_id: int = 0,
            model: str | None = None, dry_run: bool = True,
            agent_backend: str | None = None,
            supervisor_model: str | None = None,
            allow_account_creation: bool | None = None,
            approved_fact_digest: str | None = None,
            corrections_path: Path | None = None,
            authorization_manifest: Path | None = None) -> tuple[str, int]:
    """Spawn an agent session for one job application.

    Returns:
        Tuple of (status_string, duration_ms). Status is one of:
        'applied', 'expired', 'captcha', 'login_issue',
        'failed:reason', or 'skipped'.
    """
    settings = harness.load_settings(
        agent_backend=agent_backend,
        executor_model=model,
        supervisor_model=supervisor_model,
        allow_account_creation=allow_account_creation,
    )
    if settings.agent_backend == "codex" and settings.deterministic_controller:
        fact_ledger = None
        if not dry_run and not approved_fact_digest:
            raise RuntimeError("approved_fact_digest_required_for_submit")
        if approved_fact_digest:
            from applypilot.autonomy.facts import build_fact_ledger, load_corrections
            from applypilot.autonomy.runner import require_approved_fact_digest

            resume_text = config.RESUME_PATH.read_text(encoding="utf-8")
            corrections = load_corrections(corrections_path) if corrections_path else ()
            fact_ledger = build_fact_ledger(
                config.load_profile(),
                resume_text=resume_text,
                corrections=corrections,
            )
            require_approved_fact_digest(fact_ledger.digest, approved_fact_digest)
        return _run_deterministic_job(
            job=job,
            port=port,
            worker_id=worker_id,
            settings=settings,
            dry_run=dry_run,
            fact_ledger=fact_ledger,
            authorization_manifest=authorization_manifest,
        )

    raise RuntimeError(
        "legacy_agent_controller_disabled: use the deterministic Codex controller"
    )

    # Read tailored resume text
    resume_path = job.get("tailored_resume_path")
    txt_path = Path(resume_path).with_suffix(".txt") if resume_path else None
    resume_text = ""
    if txt_path and txt_path.exists():
        resume_text = txt_path.read_text(encoding="utf-8")

    # Build the prompt
    agent_prompt = prompt_mod.build_prompt(
        job=job,
        tailored_resume=resume_text,
        dry_run=dry_run,
    )
    agent_prompt = f"{harness.prompt_header(settings)}\n\n{agent_prompt}"

    # Write per-worker MCP config
    mcp_config_path = config.APP_DIR / f".mcp-apply-{worker_id}.json"
    mcp_config_path.write_text(json.dumps(_make_mcp_config(port)), encoding="utf-8")

    env = os.environ.copy()
    env.pop("CLAUDECODE", None)
    env.pop("CLAUDE_CODE_ENTRYPOINT", None)

    worker_dir = reset_worker_dir(worker_id)
    prompt_path = worker_dir / "input_prompt.md"
    prompt_path.write_text(agent_prompt, encoding="utf-8")
    training_manifest_path = worker_dir / "apply_training_manifest.json"
    training_manifest_path.write_text(
        json.dumps(prompt_mod.build_training_manifest(), indent=2),
        encoding="utf-8",
    )
    contract_path = harness.write_contract(
        worker_dir=worker_dir,
        worker_id=worker_id,
        port=port,
        job=job,
        settings=settings,
        prompt_path=prompt_path,
        mcp_config_path=mcp_config_path,
        training_manifest_path=training_manifest_path,
    )

    codex_output_path = worker_dir / "codex-last-message.txt"
    if settings.agent_backend == "claude":
        cmd = [
            "claude",
            "--model", settings.executor_model,
            "-p",
            "--mcp-config", str(mcp_config_path),
            "--permission-mode", "default",
            "--no-session-persistence",
            "--disallowedTools", (
                "mcp__gmail__send_email,mcp__gmail__reply_email,"
                "mcp__gmail__forward_email,"
                "mcp__gmail__draft_email,mcp__gmail__modify_email,"
                "mcp__gmail__delete_email,mcp__gmail__download_attachment,"
                "mcp__gmail__batch_modify_emails,mcp__gmail__batch_delete_emails,"
                "mcp__gmail__create_label,mcp__gmail__update_label,"
                "mcp__gmail__delete_label,mcp__gmail__get_or_create_label,"
                "mcp__gmail__list_email_labels,mcp__gmail__create_filter,"
                "mcp__gmail__list_filters,mcp__gmail__get_filter,"
                "mcp__gmail__delete_filter"
            ),
            "--output-format", "stream-json",
            "--verbose", "-",
        ]
    else:
        cmd = [
            "codex",
            "exec",
            "--model", settings.executor_model,
            "-c", f'model_reasoning_effort="{settings.executor_effort}"',
            "-c", f'service_tier="{settings.model_service_tier}"',
            "--sandbox", "read-only",
            "--ephemeral",
            "--cd", str(worker_dir),
            "--output-last-message", str(codex_output_path),
            "-",
        ]

    update_state(worker_id, status="applying", job_title=job["title"],
                 company=job.get("site", ""), score=job.get("fit_score", 0),
                 start_time=time.time(), actions=0, last_action="starting")
    add_event(f"[W{worker_id}] Starting: {job['title'][:40]} @ {job.get('site', '')}")

    worker_log = config.LOG_DIR / f"worker-{worker_id}.log"
    ts_header = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_header = (
        f"\n{'=' * 60}\n"
        f"[{ts_header}] {job['title']} @ {job.get('site', '')}\n"
        f"URL: {job.get('application_url') or job['url']}\n"
        f"Score: {job.get('fit_score', 'N/A')}/10\n"
        f"Agent: {settings.agent_backend} / {settings.executor_model} / {settings.executor_effort}\n"
        f"Supervisor: {settings.supervisor_model} / {settings.supervisor_effort} "
        f"({settings.supervisor_poll_seconds}s poll)\n"
        f"Contract: {contract_path}\n"
        f"{'=' * 60}\n"
    )

    start = time.time()
    stats: dict = {}
    proc = None

    try:
        proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            cwd=str(worker_dir),
        )
        with _claude_lock:
            _claude_procs[worker_id] = proc

        proc.stdin.write(agent_prompt)
        proc.stdin.close()

        text_parts: list[str] = []
        with open(worker_log, "a", encoding="utf-8") as lf:
            lf.write(log_header)

            for line in proc.stdout:
                line = line.strip()
                if not line:
                    continue
                try:
                    msg = json.loads(line)
                    msg_type = msg.get("type")
                    if msg_type == "assistant":
                        for block in msg.get("message", {}).get("content", []):
                            bt = block.get("type")
                            if bt == "text":
                                text_parts.append(block["text"])
                                lf.write(block["text"] + "\n")
                            elif bt == "tool_use":
                                name = (
                                    block.get("name", "")
                                    .replace("mcp__playwright__", "")
                                    .replace("mcp__gmail__", "gmail:")
                                )
                                inp = block.get("input", {})
                                if "url" in inp:
                                    desc = f"{name} {inp['url'][:60]}"
                                elif "ref" in inp:
                                    desc = f"{name} {inp.get('element', inp.get('text', ''))}"[:50]
                                elif "fields" in inp:
                                    desc = f"{name} ({len(inp['fields'])} fields)"
                                elif "paths" in inp:
                                    desc = f"{name} upload"
                                else:
                                    desc = name

                                lf.write(f"  >> {desc}\n")
                                ws = get_state(worker_id)
                                cur_actions = ws.actions if ws else 0
                                update_state(worker_id,
                                             actions=cur_actions + 1,
                                             last_action=desc[:35])
                    elif msg_type == "result":
                        stats = {
                            "input_tokens": msg.get("usage", {}).get("input_tokens", 0),
                            "output_tokens": msg.get("usage", {}).get("output_tokens", 0),
                            "cache_read": msg.get("usage", {}).get("cache_read_input_tokens", 0),
                            "cache_create": msg.get("usage", {}).get("cache_creation_input_tokens", 0),
                            "cost_usd": msg.get("total_cost_usd", 0),
                            "turns": msg.get("num_turns", 0),
                        }
                        text_parts.append(msg.get("result", ""))
                except json.JSONDecodeError:
                    text_parts.append(line)
                    lf.write(line + "\n")

        proc.wait(timeout=300)
        returncode = proc.returncode
        proc = None

        if settings.agent_backend == "codex" and codex_output_path.exists():
            text_parts.append(codex_output_path.read_text(encoding="utf-8"))

        if returncode and returncode < 0:
            return "skipped", int((time.time() - start) * 1000)

        output = "\n".join(text_parts)
        elapsed = int(time.time() - start)
        duration_ms = int((time.time() - start) * 1000)

        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        job_log = config.LOG_DIR / f"{settings.agent_backend}_{ts}_w{worker_id}_{job.get('site', 'unknown')[:20]}.txt"
        job_log.write_text(output, encoding="utf-8")

        if stats:
            cost = stats.get("cost_usd", 0)
            ws = get_state(worker_id)
            prev_cost = ws.total_cost if ws else 0.0
            update_state(worker_id, total_cost=prev_cost + cost)

        def _clean_reason(s: str) -> str:
            return re.sub(r'[*`"]+$', '', s).strip()

        for result_status in ["APPLIED", "EMAIL_DRAFT", "EXPIRED", "CAPTCHA", "LOGIN_ISSUE"]:
            if f"RESULT:{result_status}" in output:
                add_event(f"[W{worker_id}] {result_status} ({elapsed}s): {job['title'][:30]}")
                update_state(worker_id, status=result_status.lower(),
                             last_action=f"{result_status} ({elapsed}s)")
                return result_status.lower(), duration_ms

        if "RESULT:FAILED" in output:
            for out_line in output.split("\n"):
                if "RESULT:FAILED" in out_line:
                    reason = (
                        out_line.split("RESULT:FAILED:")[-1].strip()
                        if ":" in out_line[out_line.index("FAILED") + 6:]
                        else "unknown"
                    )
                    reason = _clean_reason(reason)
                    PROMOTE_TO_STATUS = {"captcha", "expired", "login_issue"}
                    if reason in PROMOTE_TO_STATUS:
                        add_event(f"[W{worker_id}] {reason.upper()} ({elapsed}s): {job['title'][:30]}")
                        update_state(worker_id, status=reason,
                                     last_action=f"{reason.upper()} ({elapsed}s)")
                        return reason, duration_ms
                    add_event(f"[W{worker_id}] FAILED ({elapsed}s): {reason[:30]}")
                    update_state(worker_id, status="failed",
                                 last_action=f"FAILED: {reason[:25]}")
                    return f"failed:{reason}", duration_ms
            return "failed:unknown", duration_ms

        add_event(f"[W{worker_id}] NO RESULT ({elapsed}s)")
        update_state(worker_id, status="failed", last_action=f"no result ({elapsed}s)")
        return "failed:no_result_line", duration_ms

    except subprocess.TimeoutExpired:
        duration_ms = int((time.time() - start) * 1000)
        elapsed = int(time.time() - start)
        add_event(f"[W{worker_id}] TIMEOUT ({elapsed}s)")
        update_state(worker_id, status="failed", last_action=f"TIMEOUT ({elapsed}s)")
        return "failed:timeout", duration_ms
    except Exception as e:
        duration_ms = int((time.time() - start) * 1000)
        add_event(f"[W{worker_id}] ERROR: {str(e)[:40]}")
        update_state(worker_id, status="failed", last_action=f"ERROR: {str(e)[:25]}")
        return f"failed:{str(e)[:100]}", duration_ms
    finally:
        with _claude_lock:
            _claude_procs.pop(worker_id, None)
        if proc is not None and proc.poll() is None:
            _kill_process_tree(proc.pid)


# ---------------------------------------------------------------------------
# Permanent failure classification
# ---------------------------------------------------------------------------

PERMANENT_FAILURES: set[str] = {
    "expired", "captcha", "login_issue", "email_draft",
    "not_eligible_location", "not_eligible_salary",
    "already_applied", "account_required",
    "not_a_job_application", "unsafe_permissions",
    "unsafe_verification", "sso_required",
    "mfa_required", "payment_or_tax_info",
    "site_blocked", "cloudflare_blocked", "blocked_by_cloudflare",
    "required_field_unresolved", "submitted_unconfirmed",
    "no_fillable_form", "submit_button_not_found",
}

PERMANENT_PREFIXES: tuple[str, ...] = ("site_blocked", "cloudflare", "blocked_by")


def _is_permanent_failure(result: str) -> bool:
    """Determine if a failure should never be retried."""
    reason = result.split(":", 1)[-1] if ":" in result else result
    return (
        result in PERMANENT_FAILURES
        or reason in PERMANENT_FAILURES
        or any(reason.startswith(p) for p in PERMANENT_PREFIXES)
    )


# ---------------------------------------------------------------------------
# Worker loop
# ---------------------------------------------------------------------------

def worker_loop(worker_id: int = 0, limit: int = 1,
                target_url: str | None = None,
                min_score: int = 7, headless: bool = False,
                model: str | None = None, dry_run: bool = True,
                agent_backend: str | None = None,
                supervisor_model: str | None = None,
                allow_account_creation: bool | None = None,
                approved_fact_digest: str | None = None,
                corrections_path: Path | None = None,
                authorization_manifest: Path | None = None) -> tuple[int, int]:
    """Run jobs sequentially until limit is reached or queue is empty.

    Args:
        worker_id: Numeric worker identifier.
        limit: Max jobs to process (0 = continuous).
        target_url: Apply to a specific URL.
        min_score: Minimum fit_score threshold.
        headless: Run Chrome headless.
        model: Agent model name.
        dry_run: Don't click Submit.
        agent_backend: Agent runner backend.
        supervisor_model: Optional supervisor model label for the harness contract.
        allow_account_creation: Whether this invocation may create a job-site account.

    Returns:
        Tuple of (applied_count, failed_count).
    """
    applied = 0
    failed = 0
    continuous = limit == 0
    jobs_done = 0
    empty_polls = 0
    port = BASE_CDP_PORT + worker_id

    while not _stop_event.is_set():
        if not continuous and jobs_done >= limit:
            break

        update_state(worker_id, status="idle", job_title="", company="",
                     last_action="waiting for job", actions=0)

        job = acquire_job(target_url=target_url, min_score=min_score,
                          worker_id=worker_id)
        if not job:
            if not continuous:
                add_event(f"[W{worker_id}] Queue empty")
                update_state(worker_id, status="done", last_action="queue empty")
                break
            empty_polls += 1
            update_state(worker_id, status="idle",
                         last_action=f"polling ({empty_polls})")
            if empty_polls == 1:
                add_event(f"[W{worker_id}] Queue empty, polling every {POLL_INTERVAL}s...")
            # Use Event.wait for interruptible sleep
            if _stop_event.wait(timeout=POLL_INTERVAL):
                break  # Stop was requested during wait
            continue

        empty_polls = 0

        chrome_proc = None
        try:
            add_event(f"[W{worker_id}] Launching Chrome...")
            worker_settings = harness.load_settings(
                agent_backend=agent_backend,
                executor_model=model,
                supervisor_model=supervisor_model,
                allow_account_creation=allow_account_creation,
            )
            if (
                headless
                and worker_settings.agent_backend == "codex"
                and worker_settings.deterministic_controller
                and worker_settings.uses_onepassword
                and worker_settings.allow_account_creation
            ):
                raise RuntimeError("headless_not_supported_with_1password_account_creation")
            chrome_proc = launch_chrome(
                worker_id,
                port=port,
                headless=headless,
                profile_directory=os.environ.get("APPLYPILOT_CHROME_PROFILE_DIRECTORY"),
                credential_provider=(
                    "onepassword" if worker_settings.uses_onepassword else worker_settings.credential_provider
                ),
                onepassword_extension_id=worker_settings.onepassword_extension_id,
            )

            result, duration_ms = run_job(job, port=port, worker_id=worker_id,
                                            model=model, dry_run=dry_run,
                                            agent_backend=agent_backend,
                                            supervisor_model=supervisor_model,
                                            allow_account_creation=allow_account_creation,
                                            approved_fact_digest=approved_fact_digest,
                                            corrections_path=corrections_path,
                                            authorization_manifest=authorization_manifest)

            if result == "skipped":
                release_lock(job["url"])
                add_event(f"[W{worker_id}] Skipped: {job['title'][:30]}")
                continue
            elif result == "applied":
                mark_result(
                    job["url"],
                    "applied",
                    duration_ms=duration_ms,
                    verification_confidence="confirmed",
                )
                applied += 1
                update_state(worker_id, jobs_applied=applied,
                             jobs_done=applied + failed)
            elif result == "dry_run_verified":
                mark_dry_run_verified(job["url"], duration_ms=duration_ms)
                add_event(f"[W{worker_id}] DRY RUN VERIFIED: {job['title'][:30]}")
                update_state(worker_id, jobs_done=applied + failed)
            elif result == "email_draft":
                mark_result(job["url"], "email_draft", "email draft required",
                            permanent=True, duration_ms=duration_ms,
                            verification_confidence="failed_closed")
                failed += 1
                update_state(worker_id, jobs_failed=failed,
                             jobs_done=applied + failed)
            elif result == "submitted_unconfirmed":
                mark_result(job["url"], "submitted_unconfirmed", "submitted_unconfirmed",
                            permanent=True, duration_ms=duration_ms,
                            verification_confidence="unconfirmed")
                failed += 1
                update_state(worker_id, jobs_failed=failed,
                             jobs_done=applied + failed)
            else:
                reason = result.split(":", 1)[-1] if ":" in result else result
                confidence = "unconfirmed" if reason == "submitted_unconfirmed" else "failed_closed"
                status = "submitted_unconfirmed" if reason == "submitted_unconfirmed" else "failed"
                mark_result(job["url"], status, reason,
                            permanent=_is_permanent_failure(result),
                            duration_ms=duration_ms,
                            verification_confidence=confidence)
                failed += 1
                update_state(worker_id, jobs_failed=failed,
                             jobs_done=applied + failed)

        except KeyboardInterrupt:
            release_lock(job["url"])
            if _stop_event.is_set():
                break
            add_event(f"[W{worker_id}] Job skipped (Ctrl+C)")
            continue
        except Exception as e:
            logger.exception("Worker %d launcher error", worker_id)
            add_event(f"[W{worker_id}] Launcher error: {str(e)[:40]}")
            release_lock(job["url"])
            failed += 1
            update_state(worker_id, jobs_failed=failed)
        finally:
            if chrome_proc:
                cleanup_worker(worker_id, chrome_proc)

        jobs_done += 1
        if target_url:
            break

    update_state(worker_id, status="done", last_action="finished")
    return applied, failed


# ---------------------------------------------------------------------------
# Main entry point (called from cli.py)
# ---------------------------------------------------------------------------

def main(limit: int = 1, target_url: str | None = None,
         min_score: int = 7, headless: bool = False, model: str | None = None,
         dry_run: bool = True, continuous: bool = False,
         poll_interval: int = 60, workers: int = 1,
         agent_backend: str | None = None,
         supervisor_model: str | None = None,
         allow_account_creation: bool | None = None,
         approved_fact_digest: str | None = None,
         corrections_path: Path | None = None,
         authorization_manifest: Path | None = None) -> None:
    """Launch the apply pipeline.

    Args:
        limit: Max jobs to apply to (0 or with continuous=True means run forever).
        target_url: Apply to a specific URL.
        min_score: Minimum fit_score threshold.
        headless: Run Chrome in headless mode.
        model: Agent model name.
        dry_run: Don't click Submit.
        continuous: Run forever, polling for new jobs.
        poll_interval: Seconds between DB polls when queue is empty.
        workers: Number of parallel workers (default 1).
        agent_backend: Agent runner backend.
        supervisor_model: Optional supervisor model label for harness contracts.
        allow_account_creation: Whether this invocation may create a job-site account.
    """
    global POLL_INTERVAL
    POLL_INTERVAL = poll_interval
    _stop_event.clear()

    config.ensure_dirs()
    console = Console()

    if continuous:
        effective_limit = 0
        mode_label = "continuous"
    else:
        effective_limit = limit
        mode_label = f"{limit} jobs"

    # Initialize dashboard for all workers
    for i in range(workers):
        init_worker(i)

    worker_label = f"{workers} worker{'s' if workers > 1 else ''}"
    console.print(f"Launching apply pipeline ({mode_label}, {worker_label}, poll every {POLL_INTERVAL}s)...")
    console.print("[dim]Ctrl+C = skip current job(s) | Ctrl+C x2 = stop[/dim]")

    # Double Ctrl+C handler
    _ctrl_c_count = 0

    def _sigint_handler(sig, frame):
        nonlocal _ctrl_c_count
        _ctrl_c_count += 1
        if _ctrl_c_count == 1:
            console.print("\n[yellow]Skipping current job(s)... (Ctrl+C again to STOP)[/yellow]")
            # Kill all active agent processes to skip current jobs
            with _claude_lock:
                for wid, cproc in list(_claude_procs.items()):
                    if cproc.poll() is None:
                        _kill_process_tree(cproc.pid)
        else:
            console.print("\n[red bold]STOPPING[/red bold]")
            _stop_event.set()
            with _claude_lock:
                for wid, cproc in list(_claude_procs.items()):
                    if cproc.poll() is None:
                        _kill_process_tree(cproc.pid)
            kill_all_chrome()
            raise KeyboardInterrupt

    signal.signal(signal.SIGINT, _sigint_handler)

    try:
        with Live(render_full(), console=console, refresh_per_second=2) as live:
            # Daemon thread for display refresh only (no business logic)
            _dashboard_running = True

            def _refresh():
                while _dashboard_running:
                    live.update(render_full())
                    time.sleep(0.5)

            refresh_thread = threading.Thread(target=_refresh, daemon=True)
            refresh_thread.start()

            if workers == 1:
                # Single worker — run directly in main thread
                total_applied, total_failed = worker_loop(
                    worker_id=0,
                    limit=effective_limit,
                    target_url=target_url,
                    min_score=min_score,
                    headless=headless,
                    model=model,
                    dry_run=dry_run,
                    agent_backend=agent_backend,
                    supervisor_model=supervisor_model,
                    allow_account_creation=allow_account_creation,
                    approved_fact_digest=approved_fact_digest,
                    corrections_path=corrections_path,
                    authorization_manifest=authorization_manifest,
                )
            else:
                # Multi-worker — distribute limit across workers
                if effective_limit:
                    base = effective_limit // workers
                    extra = effective_limit % workers
                    limits = [base + (1 if i < extra else 0)
                              for i in range(workers)]
                else:
                    limits = [0] * workers  # continuous mode

                with ThreadPoolExecutor(max_workers=workers,
                                        thread_name_prefix="apply-worker") as executor:
                    futures = {
                        executor.submit(
                            worker_loop,
                            worker_id=i,
                            limit=limits[i],
                            target_url=target_url,
                            min_score=min_score,
                            headless=headless,
                            model=model,
                            dry_run=dry_run,
                            agent_backend=agent_backend,
                            supervisor_model=supervisor_model,
                            allow_account_creation=allow_account_creation,
                            approved_fact_digest=approved_fact_digest,
                            corrections_path=corrections_path,
                            authorization_manifest=authorization_manifest,
                        ): i
                        for i in range(workers)
                    }

                    results: list[tuple[int, int]] = []
                    for future in as_completed(futures):
                        wid = futures[future]
                        try:
                            results.append(future.result())
                        except Exception:
                            logger.exception("Worker %d crashed", wid)
                            results.append((0, 0))

                total_applied = sum(r[0] for r in results)
                total_failed = sum(r[1] for r in results)

            _dashboard_running = False
            refresh_thread.join(timeout=2)
            live.update(render_full())

        totals = get_totals()
        console.print(
            f"\n[bold]Done: {total_applied} applied, {total_failed} failed "
            f"(${totals['cost']:.3f})[/bold]"
        )
        console.print(f"Logs: {config.LOG_DIR}")

    except KeyboardInterrupt:
        pass
    finally:
        _stop_event.set()
        kill_all_chrome()
