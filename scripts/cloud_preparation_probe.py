# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Execute a finite fictional Cloud CLI/STOP/same-inbox restart proof.

The real installed CLI, browser factory and canonical stores do the work.
No approval or submission is permitted. Linux Cloud and Python 3.11 only.
"""
from __future__ import annotations

import argparse
import ctypes
import fcntl
import importlib
import json
import os
import signal
import sqlite3
import ssl
import subprocess
import sys
import threading
import time
from collections import Counter
from collections.abc import Iterator
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit, urlunsplit
from urllib.request import urlopen

SOURCES = (
    ("Summer2027-Internships", "07bfd7f1b40158a730827c9fd439a517543aed7c"),
    ("New-Grad-Positions", "c820701fbaee4667c4b3241cf1701255a0e56aff"),
)
ATS = ("greenhouse", "lever", "ashby")


class ProbeFailure(RuntimeError):
    """Actual execution did not prove a required condition."""


def require(condition: Any, message: str) -> None:
    if not condition:
        raise ProbeFailure(message)


def read_json(path: Path, default: Any = None) -> Any:
    try:
        return json.loads(path.read_text())
    except FileNotFoundError:
        return default


def private_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w") as stream:
        json.dump(value, stream)


def safe_environment(app_dir: Path, temporary: Path) -> dict[str, str]:
    env = dict(os.environ)
    for key in ("APPLYPILOT_KEYCHAIN", "OPENAI_API_KEY", "GEMINI_API_KEY", "LLM_API_KEY", "CAPSOLVER_API_KEY", "PYTHONPATH"):
        env.pop(key, None)
    env.update(APPLYPILOT_DIR=str(app_dir), TMPDIR=str(temporary),
               PYTHON_KEYRING_BACKEND="keyring.backends.fail.Keyring", PYTHON_DOTENV_DISABLED="1",
               PYTHONDONTWRITEBYTECODE="1", NO_COLOR="1")
    return env


def become_subreaper() -> None:
    require(sys.platform == "linux" and sys.version_info[:2] == (3, 11), "Cloud Linux/Python 3.11 required")
    library = ctypes.CDLL(None, use_errno=True)
    require(library.prctl(36, 1, 0, 0, 0) == 0, "could not own orphaned descendants")


def descendants() -> set[int]:
    """Read only this process's descendants, including adopted children."""
    by_parent: dict[int, set[int]] = {}
    for path in Path("/proc").glob("[0-9]*/status"):
        try:
            fields = dict(line.split(":", 1) for line in path.read_text().splitlines() if ":" in line)
            by_parent.setdefault(int(fields["PPid"].strip()), set()).add(int(path.parent.name))
        except (FileNotFoundError, ProcessLookupError, PermissionError, KeyError, ValueError):
            continue
    pending, found = [os.getpid()], set()
    while pending:
        parent = pending.pop()
        new = by_parent.get(parent, set()) - found - {os.getpid()}
        found.update(new)
        pending.extend(new)
    return found


def reap_adopted() -> bool:
    """Called after Popen owners have reaped their own leaders."""
    while True:
        try:
            pid, _ = os.waitpid(-1, os.WNOHANG)
        except ChildProcessError:
            return True
        if pid == 0:
            return False


def clean_descendants() -> None:
    """Stop/reap only descendants of this dedicated outer subreaper."""
    for sig, seconds in ((signal.SIGTERM, 2), (signal.SIGKILL, 3)):
        for pid in descendants():
            try:
                os.kill(pid, sig)
            except ProcessLookupError:
                pass
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            reap_adopted()
            if not descendants() and reap_adopted():
                return
            time.sleep(.05)
    require(not descendants() and reap_adopted(), "owned live or defunct descendants remain")


def require_natural_cleanup(*, seconds: float = 3) -> None:
    """Reap dead adoptees without rescuing a broken browser/supervisor stop."""
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        reap_adopted()
        if not descendants() and reap_adopted():
            return
        time.sleep(.05)
    require(not descendants() and reap_adopted(), "product left owned descendants after its cleanup")


def managed(command: list[str], *, env: dict[str, str], timeout: float = 90) -> subprocess.CompletedProcess[str]:
    child = subprocess.Popen(command, env=env, stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
    try:
        out, err = child.communicate(timeout=timeout)
        require_natural_cleanup()
    except subprocess.TimeoutExpired as exc:
        try:
            os.killpg(child.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        child.communicate(timeout=10)
        raise ProbeFailure(f"owned command exceeded its bound: {command[0]}") from exc
    finally:
        # Never invoke managed() while a supervisor session is active.
        clean_descendants()
    return subprocess.CompletedProcess(command, child.returncode, out, err)


def cli(env: dict[str, str], *arguments: str) -> Any:
    result = managed([sys.executable, "-I", "-m", "applypilot", *arguments], env=env)
    require(result.returncode == 0, "actual CLI failed: " + result.stderr[-500:])
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise ProbeFailure("CLI did not return its normal structured result") from exc


def snapshot_check(repo: Path, revision: str, env: dict[str, str]) -> None:
    for args in (("merge-base", "--is-ancestor", revision, "HEAD"),
                 ("diff", "--quiet", revision, "--", "src", "pyproject.toml")):
        result = managed(["git", "-C", str(repo), *args], env=env)
        require(result.returncode == 0, "qualified production snapshot changed")
    imported = managed([sys.executable, "-I", "-c",
                        "from applypilot.autopilot import runtime;print(runtime.__file__)"], env=env)
    require(imported.returncode == 0 and Path(imported.stdout.strip()).resolve().is_relative_to(repo),
            "installed runtime is outside this Cloud checkout")


def application_url(url: str) -> tuple[str, str] | None:
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.username or parts.password or parts.port not in {None, 443}:
        return None
    host, path = parts.hostname, parts.path.rstrip("/")
    if host in {"boards.greenhouse.io", "job-boards.greenhouse.io"}:
        ats = "greenhouse"
    elif host == "jobs.lever.co":
        ats, path = "lever", path if path.endswith("/apply") else path + "/apply"
    elif host == "jobs.ashbyhq.com":
        ats, path = "ashby", path if path.endswith("/application") else path + "/application"
    else:
        return None
    return ats, urlunsplit((parts.scheme, parts.netloc, path, parts.query, ""))


def source_candidates() -> list[dict[str, str]]:
    """Read immutable public Simplify revisions without personal-fit filtering."""
    jobs, seen = [], set()
    from applypilot.employment import OpportunityKind, classify_opportunity
    for repository, revision in SOURCES:
        source = f"https://raw.githubusercontent.com/SimplifyJobs/{repository}/{revision}/.github/scripts/listings.json"
        with urlopen(source, timeout=30) as response:
            body = response.read(16 * 1024**2 + 1)
        require(len(body) <= 16 * 1024**2, "public Simplify source exceeds the bounded reader")
        rows = json.loads(body)
        require(isinstance(rows, list), "unexpected Simplify listing schema")
        for row in rows:
            if not isinstance(row, dict) or row.get("active") is not True or row.get("is_visible") is False:
                continue
            original = str(row.get("url") or "")
            resolved = application_url(original)
            company, title = str(row.get("company_name") or "").strip(), str(row.get("title") or "").strip()
            if not resolved or not company or not title or resolved[1] in seen:
                continue
            if classify_opportunity(title=title, description="", official_url=resolved[1]).kind is not OpportunityKind.POSTED_EMPLOYMENT:
                continue
            seen.add(resolved[1])
            locations = row.get("locations") or []
            jobs.append({"ats": resolved[0], "url": resolved[1], "original_url": original,
                         "company": company, "title": title,
                         "location": "; ".join(map(str, locations)) if isinstance(locations, list) else str(locations),
                         "source": source, "source_revision": revision})
    return sorted(jobs, key=lambda job: (job["company"].casefold(), job["title"].casefold(), job["url"]))


def supplied_candidates(path: Path) -> list[dict[str, str]]:
    """Accept only the public job fields of an already reviewed nine-role draw."""
    from applypilot.employment import OpportunityKind, classify_opportunity
    rows = read_json(path)
    keys = {"ats", "url", "original_url", "title", "company", "location", "source"}
    require(isinstance(rows, list) and len(rows) == 9, "candidate input must contain exactly nine public jobs")
    for row in rows:
        require(isinstance(row, dict) and set(row) == keys and all(isinstance(value, str) for value in row.values()),
                "candidate input may contain public job fields only")
        resolved = application_url(row["url"])
        require(resolved == (row["ats"], row["url"]) and row["title"].strip() and row["company"].strip(),
                "candidate application identity is unsupported")
        require(urlsplit(row["source"]).scheme in {"http", "https"}, "candidate source is not public")
        require(classify_opportunity(title=row["title"], description="", official_url=row["url"]).kind
                is OpportunityKind.POSTED_EMPLOYMENT, "candidate is not a product-classified posted role")
    require(Counter(row["ats"] for row in rows) == Counter({ats: 3 for ats in ATS}), "candidate draw must cover three roles per ATS")
    require(len({row["company"].casefold() for row in rows}) == len({row["url"] for row in rows}) == 9,
            "candidate draw repeats an employer or application")
    return rows


def choose_candidates(jobs: list[dict[str, str]], *, per_ats: int = 8) -> list[dict[str, str]]:
    counts: Counter[str] = Counter()
    companies, selected = set(), []
    for job in jobs:
        company = job["company"].casefold()
        if company in companies or counts[job["ats"]] >= per_ats:
            continue
        companies.add(company)
        counts[job["ats"]] += 1
        selected.append(job)
    require(all(counts[ats] >= 3 for ats in ATS), "fewer than three public employers for an ATS")
    return selected


def seed_fixture(repo: Path, app_dir: Path) -> Path:
    fixture = repo / "benchmarks/public_postings/synthetic-applicant-v3.json"
    (app_dir / "profile.json").write_bytes(fixture.read_bytes())
    sys.path.insert(0, str(repo / "benchmarks/public_postings"))
    documents = importlib.import_module("synthetic_documents").synthetic_documents(app_dir / "documents")
    resume = next(document for document in documents if document.kind.value == "resume")
    (app_dir / "resume.pdf").write_bytes(Path(resume.path).read_bytes())
    (app_dir / "resume.txt").write_text("Morgan Example\nFictional benchmark applicant only.\nSoftware engineering, Python and testing.\n")
    private_json(app_dir / "copilot-settings.json", {"auto_submit": False, "daily_submit_cap": 0, "tailor_resume": False})
    private_json(app_dir / "autopilot-sources.json", {"direct_ats": False, "revisit_hours": 24})
    return fixture


@contextmanager
def negative_server(work: Path, env: dict[str, str]) -> Iterator[str]:
    key, cert = work / "untrusted.key", work / "untrusted.pem"
    generated = managed(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", str(key),
                         "-out", str(cert), "-days", "1", "-subj", "/CN=localhost",
                         "-addext", "subjectAltName=DNS:localhost"], env=env)
    require(generated.returncode == 0, "could not construct unrelated TLS negative control")

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"untrusted TLS control")

        def log_message(self, *_args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    tls.load_cert_chain(cert, key)
    server.socket = tls.wrap_socket(server.socket, server_side=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"https://localhost:{server.server_port}/"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


def native_preflight(env: dict[str, str], candidates: list[dict[str, str]], negative_url: str,
                     *, timeout: float) -> dict[str, Any]:
    """Use the same actual -I runtime browser as the production cycle."""
    child_env = {**env, "APPLYPILOT_PROBE_CANDIDATES": json.dumps(candidates), "APPLYPILOT_PROBE_NEGATIVE": negative_url}
    code = r'''
import json, os, re, time
from applypilot.autopilot import runtime
from applypilot.autofill import AutofillEngine, AutofillSettings
from applypilot.copilot.service import detect_account_gate
from applypilot.employment import OpportunityKind, classify_opportunity
from applypilot.identity import canonical_posting_url
from playwright.sync_api import Error
rows=[]; selected=[]; companies=set(); counts={"greenhouse":0,"lever":0,"ashby":0}
for job in json.loads(os.environ["APPLYPILOT_PROBE_CANDIDATES"]):
 if counts[job["ats"]]>=3 or job["company"].casefold() in companies: continue
 with runtime._browser() as page:
  try:
   response=page.goto(job["url"],wait_until="domcontentloaded",timeout=30000)
   engine=AutofillEngine(page,AutofillSettings(dry_run=True))
   deadline=time.monotonic()+20; fields=[]; gate=None; contact=False
   while time.monotonic()<deadline:
    fields=engine.discover(); gate=detect_account_gate(page,fields)
    contact=any(re.search(r"email|full name|first name|last name",f.label,re.I) for f in fields)
    if gate or (len(fields)>=3 and contact): break
    page.wait_for_timeout(200)
   challenge=any(re.search(r"not a bot auto-applying|figure out the correct secret",field.label,re.I) for field in fields)
   valid=bool(response and response.status<400 and fields and contact and not gate and not engine.discovery_gates and not challenge)
   valid=valid and canonical_posting_url(job["url"])==canonical_posting_url(page.url)
   body=page.locator("body").inner_text(timeout=5000) if valid else ""
   normalize=lambda value: re.sub(r"[\W_]+"," ",value.casefold()).strip()
   valid=valid and normalize(job["title"]) in normalize(body)
   # Capture the source-bound public job record, not unrelated site footer copy.
   text=f"{job['title']}\nCompany: {job['company']}\nLocation: {job['location']}\nSource: {job['source']}\nApplication: {job['url']}" if valid else ""
   if valid:
    valid=classify_opportunity(title=job["title"],description=text,official_url=page.url).kind is OpportunityKind.POSTED_EMPLOYMENT
   rows.append({"company":job["company"],"ats":job["ats"],"controls":len(fields),"accepted":valid,"gate":gate or engine.discovery_gates})
   if valid:
    selected.append({**job,"text":text[:100000]}); counts[job["ats"]]+=1; companies.add(job["company"].casefold())
  except Exception as exc:
   rows.append({"company":job["company"],"ats":job["ats"],"accepted":False,"error":type(exc).__name__})
negative=False
with runtime._browser() as page:
 try: page.goto(os.environ["APPLYPILOT_PROBE_NEGATIVE"],wait_until="domcontentloaded",timeout=10000)
 except Error as exc: negative="ERR_CERT_AUTHORITY_INVALID" in str(exc)
print(json.dumps({"selected":selected,"validation":rows,"untrusted_authority_rejected":negative}))
'''
    result = managed([sys.executable, "-I", "-c", code], env=child_env, timeout=timeout)
    require(result.returncode == 0, "actual isolated browser preflight failed: " + result.stderr[-500:])
    value = json.loads(result.stdout)
    require(value["untrusted_authority_rejected"] is True, "unrelated authority was not rejected natively")
    require(Counter(job["ats"] for job in value["selected"]) == Counter({ats: 3 for ats in ATS}),
            "nine real application surfaces did not validate: " + json.dumps(value["validation"]))
    return value


def seed_inbox(env: dict[str, str], selected: list[dict[str, str]], work: Path) -> list[dict[str, Any]]:
    """Exercise both actual preview and explicit reviewed product capture."""
    for number, job in enumerate(selected):
        text = work / f"public-job-{number}.txt"
        text.write_text(job["text"])
        arguments = ["inbox", "capture", "--url", job["original_url"], "--application-url", job["url"],
                     "--company", job["company"], "--title", job["title"], "--location", job["location"],
                     "--text-file", str(text)]
        require(cli(env, *arguments)["saved"] is False, "preview unexpectedly saved a job")
        require(cli(env, *arguments, "--reviewed")["saved"] is True, "reviewed capture was not saved")
    rows = cli(env, "inbox", "list")["jobs"]
    require(len(rows) == 9 and all(row.get("actionable", True) for row in rows), "trusted inbox is not nine actionable jobs")
    (Path(env["APPLYPILOT_DIR"]) / "autopilot-approved-criteria.txt").write_text(
        "\n".join(sorted({job["title"] for job in selected})) + "\n")
    require(len({row["posting_id"] for row in rows}) == 9, "inbox does not preserve nine distinct posting identities")
    return rows


def events(directory: Path) -> list[dict[str, Any]]:
    rows = []
    for path in directory.glob("*.jsonl"):
        content = path.read_text()
        lines = content.splitlines()
        for index, line in enumerate(lines):
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                if index == len(lines) - 1 and not content.endswith("\n"):
                    continue  # currently incomplete final write; read next poll
                raise ProbeFailure("completed guard event is unreadable") from exc
    return sorted(rows, key=lambda row: float(row["time"]))


def cycles(app_dir: Path) -> dict[str, dict[str, Any]]:
    return {path.name: read_json(path) for path in sorted((app_dir / "runs").glob("*.json"))}


def completed_jobs(logs: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    completed = {}
    for cycle in logs.values():
        for job in cycle["jobs"]:
            require(job["job_id"] not in completed, "completed posting processed in two cycles")
            completed[job["job_id"]] = job
    return completed


def active_assistants(rows: list[dict[str, Any]]) -> set[str]:
    active = set()
    for row in rows:
        if row["event"] == "assistant_start":
            active.add(row["context_id"])
        elif row["event"] in {"assistant_end", "browser_close"}:
            active.discard(row["context_id"])
    return active


def wait_until(predicate, *, deadline: float, message: str, child: subprocess.Popen | None = None):
    while time.time() < deadline:
        result = predicate()
        if result:
            return result
        if child is not None:
            require(child.poll() is None, "real supervisor exited before " + message)
        time.sleep(.1)
    raise ProbeFailure("deadline reached before " + message)


def launch(repo: Path, app_dir: Path, env: dict[str, str], deadline: float, work: Path) -> tuple[subprocess.Popen, Path]:
    previous = set((app_dir / "overnight").glob("*"))
    hours = (deadline - time.time() - 5) / 3600
    require(hours > 1 / 60, "insufficient original deadline for another finite session")
    with (work / f"supervisor-{time.time_ns()}.log").open("w") as output:
        child = subprocess.Popen([sys.executable, "-I", str(repo / "scripts/overnight_prepare.py"), "start",
                                  "--foreground", "--app-dir", str(app_dir), "--hours", str(hours),
                                  "--interval-minutes", "1", "--minimum-free-gib", "5", "--max-restarts", "1"],
                                 env=env, stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.STDOUT,
                                 start_new_session=True)
    folder = wait_until(lambda: next((path for path in (app_dir / "overnight").glob("*")
                                     if path not in previous and (path / "session.json").exists()), None),
                        deadline=min(deadline, time.time() + 30), message="actual session creation", child=child)
    require(read_json(folder / "session.json")["deadline"] <= deadline, "new session extended the original deadline")
    return child, folder


def stop(child: subprocess.Popen, folder: Path, env: dict[str, str], app_dir: Path) -> dict[str, Any]:
    (folder / "STOP").touch(mode=0o600)
    try:
        child.wait(timeout=35)
        require_natural_cleanup()
    except subprocess.TimeoutExpired as exc:
        try:
            os.killpg(child.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        child.wait(timeout=10)
        raise ProbeFailure("supervisor did not finish its STOP cleanup within35s") from exc
    finally:
        clean_descendants()
    state = read_json(folder / "status.json")
    require(state.get("status") == "stopped", "actual STOP did not persist stopped status")
    status = cli(env, "autopilot", "status")
    require(status["worker_active"] is False and status["auto_submit"] is False and status["daily_submit_cap"] == 0,
            "stopped worker/prepare-only settings could not be verified")
    for name in ("autopilot.lock", "overnight.lock"):
        with (app_dir / name).open("rb") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    return status


def packet_readback(app_dir: Path, jobs: dict[str, dict[str, Any]],
                    expected: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """Read committed packets without spawning/killing an active supervisor."""
    from applypilot.copilot.service import digest
    from applypilot.identity import canonical_posting_url
    database = app_dir / "workflow.sqlite3"
    require(database.is_file(), "canonical preparation store is missing")
    packets, bindings = [], set()
    with sqlite3.connect(database.as_uri() + "?mode=ro", uri=True) as connection:
        connection.row_factory = sqlite3.Row
        for job_id, job in jobs.items():
            require(job_id in expected and job.get("review_run_id") and job.get("review_candidate_id"),
                    "a selected job lacks its canonical preparation packet")
            binding = (job["review_run_id"], job["review_candidate_id"])
            require(binding not in bindings, "two selected jobs point to the same preparation")
            bindings.add(binding)
            row = connection.execute(
                "SELECT posting_id, form_review_json FROM workflow_candidates WHERE run_id=? AND candidate_id=?", binding,
            ).fetchone()
            require(row is not None and row["posting_id"] == job_id, "canonical job identity does not match the inbox")
            review = json.loads(row["form_review_json"])
            path = Path(review["packet_path"]).resolve()
            require(path.is_relative_to(app_dir.resolve()), "preparation packet is outside the owned app directory")
            packet = read_json(path)
            require(packet and packet.get("schema_version") == "applypilot-autopilot-preparation-v1"
                    and packet["run_id"] == binding[0] and packet["candidate_id"] == binding[1]
                    and packet["submission_authorized"] is False, "canonical packet binding is missing or authorized")
            require(review.get("packet_digest") == digest(packet) and packet["status"] == job["status"]
                    and packet["status"] in {"ready_to_submit", "waiting"}, "durable packet content or status changed")
            proposed_url = str((packet.get("plan") or {}).get("job", {}).get("url") or "")
            target = expected[job_id].get("application_url") or expected[job_id].get("official_url") or ""
            require(canonical_posting_url(proposed_url) == canonical_posting_url(target), "packet belongs to another posting URL")
            latest = {audit["field"]["field_id"]: audit["status"] for audit in packet["final_audits"]}
            require(sum(status == "filled" for status in latest.values()) == job["verified_fields"],
                    "durable packet verification does not match its completed job")
            packets.append(packet)
    return packets


def canonical_readback(app_dir: Path, completed: dict[str, dict[str, Any]],
                       expected: dict[str, dict[str, Any]], env: dict[str, str]) -> dict[str, Any]:
    from applypilot.tracker.store import ApplicationTracker
    from applypilot.workflow import WorkflowStore
    database = app_dir / "workflow.sqlite3"
    require(database.is_file(), "no canonical review store was created")
    require(set(completed) == set(expected) and len(expected) == 9, "terminal jobs do not match the selected nine")
    packets = packet_readback(app_dir, completed, expected)
    rows = []
    with WorkflowStore(database) as store:
        for table in ("workflow_approvals", "workflow_attempts", "workflow_submission_registry"):
            require(store.connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] == 0,
                    "preparation created action authority or a submission record")
        for run_id in sorted({job["review_run_id"] for job in completed.values() if job.get("review_run_id")}):
            cli(env, "copilot", "queue", "--run-id", run_id)
            rows.extend(store.queue(run_id))
    require((app_dir / "applypilot.db").is_file(), "tracker projection is missing")
    tracker = ApplicationTracker(app_dir / "applypilot.db")
    try:
        tracked = tracker.list()
    finally:
        tracker.connection.close()
    posting_ids = [row["posting_id"] for row in rows]
    require(set(posting_ids) == set(expected) and len(posting_ids) == 9, "canonical queue does not cover the selected nine")
    tracked_ids = [row["posting_id"] for row in tracked]
    require(set(tracked_ids) == set(expected) and len(tracked_ids) == 9, "tracker does not cover the same exact nine postings")
    require(not read_json(app_dir / "submission-ledger.json", []), "submission ledger is nonempty")
    verified = sum(job["verified_fields"] for job in completed.values())
    return {"packets": len(packets), "verified_fields": verified, "tracker_postings": len(tracked),
            "preparation_statuses": dict(Counter(packet["status"] for packet in packets)),
            "job_statuses": dict(Counter(job["status"] for job in completed.values()))}


def queue_proof(repo: Path, app_dir: Path, work: Path, event_dir: Path,
                env: dict[str, str], deadline: float, selected: list[dict[str, Any]]) -> dict[str, Any]:
    expected = {row["posting_id"]: row for row in selected}
    require(len(expected) == 9, "proof requires the exact selected nine inbox identities")
    first, first_folder = launch(repo, app_dir, env, deadline, work)
    deadline = min(deadline, float(read_json(first_folder / "session.json")["deadline"]))

    def interruption_boundary():
        completed = completed_jobs(cycles(app_dir))
        nonempty = [job for job in completed.values() if job.get("review_run_id") and job["verified_fields"] > 0]
        return completed if len(nonempty) >= 2 and len(completed) < 9 and active_assistants(events(event_dir)) else None

    before_stop = wait_until(interruption_boundary, deadline=deadline,
                             message="two durable nonempty preparations and a later in-flight assistant", child=first)
    first_two = dict([(key, job) for key, job in before_stop.items()
                      if job.get("review_run_id") and job["verified_fields"] > 0][:2])
    require(len(packet_readback(app_dir, first_two, expected)) == 2, "first two completed preparations are not durable")
    stopped = stop(first, first_folder, env, app_dir)
    first_logs = cycles(app_dir)
    checkpoint = completed_jobs(first_logs)
    require(set(before_stop) <= set(checkpoint) and 2 <= len(checkpoint) < 9,
            "completed work was lost or no job was interrupted")
    require(stopped["last_run"]["cycle_status"] == "interrupted", "dead interrupted cycle reported active or complete")
    require(len(read_json(app_dir / "autopilot-seen.json")["postings"]) == len(checkpoint), "seen checkpoint consumed untouched jobs")
    restarted, second_folder = launch(repo, app_dir, env, deadline, work)
    require(second_folder != first_folder and (first_folder / "STOP").exists(), "explicitly stopped session was reused")
    old_logs = set(first_logs)

    def all_terminal():
        logs = cycles(app_dir)
        done = completed_jobs(logs)
        return logs if len(done) == 9 and any(name not in old_logs and row["cycle_status"] == "complete" for name, row in logs.items()) else None

    finished = wait_until(all_terminal, deadline=deadline, message="same-inbox remaining jobs", child=restarted)
    completed = completed_jobs(finished)
    require(set(checkpoint) <= set(completed), "restart lost a completed checkpoint")
    opens = sum(row["event"] == "browser_open" for row in events(event_dir))

    def no_repeat_cycle():
        return next((row for name, row in cycles(app_dir).items()
                     if name not in finished and row["cycle_status"] == "complete"
                     and row["counts"]["processed"] == row["counts"]["matched"] == row["counts"]["remaining"] == 0), None)

    third = wait_until(no_repeat_cycle, deadline=deadline, message="actual one-minute zero-repeat cycle", child=restarted)
    require(sum(row["event"] == "browser_open" for row in events(event_dir)) == opens, "zero-repeat cycle opened another browser")
    stop(restarted, second_folder, env, app_dir)
    require(not any(row["event"] == "guard_error" for row in events(event_dir)), "a guard boundary failed")
    readback = canonical_readback(app_dir, completed, expected, env)
    return {"recovery_qualified": True, "processed": len(completed), "remaining": 0,
            "completed_before_stop": len(checkpoint), "resumed": len(completed) - len(checkpoint),
            "no_repeat_processed": third["counts"]["processed"], "new_browser_visits": 0,
            "owned_descendants_remaining": len(descendants()), **readback}


def run_proof(repo: Path, workspace: Path, revision: str, minutes: int,
              candidate_path: Path | None = None) -> dict[str, Any]:
    require(10 <= minutes <= 45, "finite proof must be10..45minutes")
    require(not workspace.exists(), "use a fresh owned Cloud workspace")
    workspace.mkdir(parents=True, mode=0o700)
    app_dir, temporary, event_dir = workspace / "private-app", workspace / "tmp", workspace / "events"
    for path in (app_dir, temporary, event_dir):
        path.mkdir(mode=0o700)
    become_subreaper()
    env = safe_environment(app_dir, temporary)
    for key in ("APPLYPILOT_KEYCHAIN", "OPENAI_API_KEY", "GEMINI_API_KEY", "LLM_API_KEY", "CAPSOLVER_API_KEY", "PYTHONPATH"):
        os.environ.pop(key, None)
    os.environ.update({key: env[key] for key in ("APPLYPILOT_DIR", "TMPDIR", "PYTHON_KEYRING_BACKEND", "PYTHON_DOTENV_DISABLED", "PYTHONDONTWRITEBYTECODE")})
    deadline = time.time() + minutes * 60
    snapshot_check(repo, revision, env)
    fixture = seed_fixture(repo, app_dir)
    candidates = supplied_candidates(candidate_path) if candidate_path else choose_candidates(source_candidates())
    from cloud_preparation_guard import install_child_hook
    wrapper = importlib.import_module("run_cloud_hosted")
    with install_child_hook(repo, app_dir, event_dir, fixture_profile=fixture) as child_env:
        imported = None
        try:
            env.update(child_env)
            version = managed([sys.executable, "-I", "-c",
                               "from applypilot.autopilot import runtime\nwith runtime._browser() as page: print(page.context.browser.version)"], env=env)
            require(version.returncode == 0, "real isolated browser did not start")
            major = int(version.stdout.strip().split(".")[0])
            legacy = Path.home() / ".pki/nssdb"
            nss = legacy if major < 146 or legacy.exists() else Path.home() / ".local/share/pki/nssdb"
            if not (nss / "cert9.db").exists():
                require(not nss.exists() or not any(nss.iterdir()), "existing NSS store must not be replaced")
                nss.mkdir(parents=True, exist_ok=True, mode=0o700)
                initialized = managed(["certutil", "-N", "-d", "sql:" + str(nss), "--empty-password"], env=env)
                require(initialized.returncode == 0, "selected NSS store initialization failed")
            imported = wrapper.mirror_snapshot(Path(os.environ["CODEX_PROXY_CERT"]), {"chromium": version.stdout.strip()})
            with negative_server(workspace, env) as url:
                require(deadline - time.time() > 300, "insufficient original time for preflight and recovery")
                preflight = native_preflight(env, candidates, url, timeout=min(1100, deadline - time.time() - 300))
            require(time.time() < deadline - 300, "preflight left insufficient original proof time")
            selected = seed_inbox(env, preflight["selected"], workspace)
            result = queue_proof(repo, app_dir, workspace, event_dir, env, deadline, selected)
            result["preflight_unavailable"] = sum(not row["accepted"] for row in preflight["validation"])
            return result
        finally:
            # Keep both enforcement and the CA alive until EVERY owned process
            # has exited; a fresh unguarded cycle must never race hook removal.
            clean_descendants()
            if imported is not None:
                wrapper.remove_owned_root(*imported)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--source-revision", required=True)
    parser.add_argument("--minutes", type=int, default=35)
    parser.add_argument("--candidates", type=Path, help="Nine public Simplify job records only; never applicant state.")
    args = parser.parse_args()
    result = run_proof(Path(__file__).resolve().parents[1], args.workspace.resolve(), args.source_revision,
                       args.minutes, args.candidates)
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
