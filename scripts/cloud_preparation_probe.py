#!/usr/bin/env python3
# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Fail-closed launcher for the finite, Cloud-only preparation proof.

The launcher deliberately separates setup from the public queue.  Its default
``preflight`` command never imports inbox data or starts a queue job.  A later
operator may use ``gate`` to wait for the sole publisher; the queue remains a
separate, explicit step because its private Simplify input must stay outside
Git.  Every process started here is a descendant of this Linux subreaper.
"""
from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import sysconfig
import time
from typing import Any, Iterable

BASE_SHA = "1526651"
ALLOWED_REMOTE = "https://github.com/SulaymanB2024/ApplyPilot.git"
KEYCHAIN_FLAGS = ("--use-mock-keychain", "--password-store=basic")
SOURCE_REVISIONS = (
    "07bfd7f1b40158a730827c9fd439a517543aed7c",
    "c820701fbaee4667c4b3241cf1701255a0e56aff",
)
PR_SET_CHILD_SUBREAPER = 36


class ProbeFailure(RuntimeError):
    """A safety or reproducibility condition was not met."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ProbeFailure(message)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def safe_environment(app_dir: Path) -> dict[str, str]:
    """Return a child environment without changing HOME or proxy selection."""
    env = dict(os.environ)
    env.pop("APPLYPILOT_KEYCHAIN", None)
    env.update(
        APPLYPILOT_DIR=str(app_dir.resolve()),
        PYTHON_KEYRING_BACKEND="keyring.backends.fail.Keyring",
        APPLYPILOT_CLOUD_PROBE="fictional-v3",
        APPLYPILOT_ABORT_ALL="1",
        APPLYPILOT_NETWORK_WRITES="0",
    )
    require(env.get("HOME") == os.environ.get("HOME"), "HOME must be preserved")
    return env


def become_subreaper() -> None:
    require(sys.platform == "linux", "this probe is Linux-only")
    require(sys.version_info[:2] == (3, 11), "this probe requires Python 3.11")
    libc = ctypes.CDLL(None, use_errno=True)
    result = libc.prctl(PR_SET_CHILD_SUBREAPER, 1, 0, 0, 0)
    require(result == 0, f"PR_SET_CHILD_SUBREAPER failed: errno {ctypes.get_errno()}")


def reap_owned_adoptees(*, block_seconds: float = 3.0) -> list[int]:
    """Reap only children adopted by this process; never inspect/kill PID 1's."""
    reaped: list[int] = []
    deadline = time.monotonic() + block_seconds
    while True:
        try:
            pid, _status = os.waitpid(-1, os.WNOHANG)
        except ChildProcessError:
            break
        if pid > 0:
            reaped.append(pid)
            continue
        if time.monotonic() >= deadline:
            break
        time.sleep(0.02)
    return reaped


def managed(command: list[str], *, env: dict[str, str], timeout: float = 60) -> subprocess.CompletedProcess[str]:
    """Run one owned process group and boundedly close/reap its descendants."""
    child = subprocess.Popen(
        command, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True, start_new_session=True,
    )
    try:
        stdout, stderr = child.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        os.killpg(child.pid, signal.SIGTERM)
        try:
            stdout, stderr = child.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            os.killpg(child.pid, signal.SIGKILL)
            stdout, stderr = child.communicate(timeout=5)
        raise ProbeFailure(f"owned command timed out: {command[0]}")
    finally:
        # A leader can exit before a driver/browser. This signal is scoped to
        # the owned group; adopted exits are then reaped by this subreaper.
        try:
            os.killpg(child.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        reap_owned_adoptees()
    return subprocess.CompletedProcess(command, child.returncode, stdout, stderr)


def selected_nss(home: Path) -> Path:
    """Use Chromium's precedence: legacy NSS wins when it already exists."""
    legacy = home / ".pki" / "nssdb"
    modern = home / ".local" / "share" / "pki" / "nssdb"
    return legacy if (legacy / "cert9.db").is_file() else modern


def validate_platform_ca(cert: Path) -> dict[str, str]:
    require(cert.is_file(), "CODEX_PROXY_CERT does not identify a certificate")
    data = cert.read_bytes()
    require(data.count(b"BEGIN CERTIFICATE") == 1 and b"PRIVATE KEY" not in data, "CA input is not one public certificate")

    def openssl(*args: str) -> str:
        result = subprocess.run(["openssl", "x509", "-in", str(cert), *args], capture_output=True, text=True, check=False)
        require(result.returncode == 0, "platform CA is not readable by OpenSSL")
        return result.stdout.strip()

    constraints = openssl("-noout", "-ext", "basicConstraints")
    require("CA:TRUE" in constraints, "platform certificate is not CA:TRUE")
    verified = subprocess.run(
        ["openssl", "verify", "-check_ss_sig", "-CAfile", "/etc/ssl/certs/ca-certificates.crt", str(cert)],
        capture_output=True, text=True, check=False,
    )
    require(verified.returncode == 0, "platform CA is not natively trusted")
    subject = openssl("-noout", "-subject", "-nameopt", "RFC2253")
    require("CN=egress-proxy" in subject and "O=OpenAI" in subject, "unexpected platform CA origin")
    return {"fingerprint_sha256": openssl("-noout", "-fingerprint", "-sha256").split("=", 1)[-1]}


class TemporaryNSSRoot:
    """An owned NSS import whose lifetime encloses all child browsers."""

    def __init__(self, nss: Path, cert: Path):
        self.nss, self.cert = nss, cert
        self.nickname = f"ApplyPilotCloudProbe-{os.getpid()}"

    def __enter__(self) -> "TemporaryNSSRoot":
        require((self.nss / "cert9.db").is_file(), "selected Chromium NSS database is absent")
        result = subprocess.run(
            ["certutil", "-A", "-d", f"sql:{self.nss}", "-n", self.nickname, "-t", "C,,", "-i", str(self.cert)],
            capture_output=True, text=True, check=False,
        )
        require(result.returncode == 0, "managed CA import failed")
        return self

    def __exit__(self, *_exc: object) -> None:
        reap_owned_adoptees()
        subprocess.run(
            ["certutil", "-D", "-d", f"sql:{self.nss}", "-n", self.nickname],
            capture_output=True, check=False,
        )
        absent = subprocess.run(
            ["certutil", "-L", "-d", f"sql:{self.nss}", "-n", self.nickname],
            capture_output=True, check=False,
        )
        require(absent.returncode != 0, "owned NSS certificate cleanup failed")


def guard_source() -> str:
    """Source for the isolated-child hook; intentionally stdlib-only."""
    return '''\
import os
if os.environ.get("APPLYPILOT_CLOUD_PROBE") == "fictional-v3":
    assert os.environ.get("APPLYPILOT_ABORT_ALL") == "1"
    assert os.environ.get("APPLYPILOT_NETWORK_WRITES") == "0"
    assert os.environ.get("PYTHON_KEYRING_BACKEND") == "keyring.backends.fail.Keyring"
    os.environ["APPLYPILOT_GUARD_ACTIVE"] = "fictional-v3:abort-all:offline-writes"
'''


class IsolatedGuard:
    """Non-overwriting .pth hook in the interpreter's actual purelib."""

    def __init__(self) -> None:
        purelib = Path(sysconfig.get_paths()["purelib"])
        self.module = purelib / "_applypilot_cloud_probe_guard.py"
        self.pth = purelib / "applypilot_cloud_probe_guard.pth"

    def __enter__(self) -> "IsolatedGuard":
        require(not self.module.exists() and not self.pth.exists(), "refusing to overwrite a guard hook")
        self.module.write_text(guard_source())
        self.pth.write_text("import _applypilot_cloud_probe_guard\n")
        return self

    def __exit__(self, *_exc: object) -> None:
        self.pth.unlink(missing_ok=True)
        self.module.unlink(missing_ok=True)


def isolated_runtime_check(env: dict[str, str], surfaces: tuple[str, ...] = ()) -> dict[str, Any]:
    child_env = dict(env)
    child_env["APPLYPILOT_PROBE_SURFACES"] = json.dumps(surfaces)
    code = r'''
import json, os, sys, urllib.parse
from applypilot.autopilot import runtime
rows = []
with runtime._browser() as page:
 for url in json.loads(os.environ["APPLYPILOT_PROBE_SURFACES"]):
  response = page.goto(url, wait_until="domcontentloaded", timeout=30000)
  rows.append({"host": urllib.parse.urlsplit(page.url).hostname,
               "status": response.status if response else None,
               "controls": page.locator("input,select,textarea,button").count()})
print(json.dumps({
 "executable": sys.executable, "guard": os.environ.get("APPLYPILOT_GUARD_ACTIVE"),
 "home_preserved": os.environ.get("HOME"), "uid": os.getuid(),
 "browser_module": runtime.__file__, "surfaces": rows,
 "flags": ["--use-mock-keychain", "--password-store=basic"]}))
'''
    result = managed([sys.executable, "-I", "-c", code], env=child_env)
    require(result.returncode == 0, "isolated installed runtime/browser import failed")
    record = json.loads(result.stdout)
    require(record["guard"] == "fictional-v3:abort-all:offline-writes", "guard hook is inactive in isolated child")
    require(record["home_preserved"] == os.environ.get("HOME"), "isolated child HOME changed")
    require(all(row["status"] and row["controls"] > 0 for row in record["surfaces"]),
            "an actual selected ATS surface did not load nonempty controls")
    return record


def git_output(args: Iterable[str], cwd: Path) -> str:
    result = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=False)
    require(result.returncode == 0, result.stderr.strip() or "git operation failed")
    return result.stdout.strip()


def wait_for_publisher(repo: Path, *, minutes: int, poll_seconds: int = 60) -> str | None:
    """Fetch at most once/minute and accept only a descendant beyond BASE_SHA."""
    require(0 <= minutes <= 30 and poll_seconds >= 60, "publisher wait is bounded to 30 minutes and one fetch/minute")
    deadline = time.monotonic() + minutes * 60
    while True:
        fetch = subprocess.run(
            ["git", "fetch", ALLOWED_REMOTE, "main"], cwd=repo, capture_output=True, text=True, check=False,
        )
        require(fetch.returncode == 0, "verified publisher main fetch failed")
        candidate = git_output(["rev-parse", "FETCH_HEAD"], repo)
        base = git_output(["rev-parse", BASE_SHA], repo)
        ancestor = subprocess.run(["git", "merge-base", "--is-ancestor", base, candidate], cwd=repo, check=False)
        require(ancestor.returncode == 0, "publisher ref does not descend from the qualified base")
        if candidate != base:
            return candidate
        if time.monotonic() + poll_seconds > deadline:
            return None
        time.sleep(poll_seconds)


def preflight(app_dir: Path, surfaces: tuple[str, ...] = ()) -> dict[str, Any]:
    require(app_dir.exists() and not any(app_dir.iterdir()), "APPLYPILOT_DIR must be a fresh owned directory")
    require(Path.home() != app_dir.resolve(), "HOME cannot be repurposed as APPLYPILOT_DIR")
    become_subreaper()  # Must precede the first browser/driver process.
    env = safe_environment(app_dir)
    ca_path = Path(os.environ.get("CODEX_PROXY_CERT", ""))
    receipt: dict[str, Any] = {
        "schema": "applypilot.cloud-preparation-probe.v1", "queue_jobs_started": 0,
        "base_gate": BASE_SHA, "source_revisions": SOURCE_REVISIONS,
        "probe_sha256": sha256(Path(__file__)), "prior_failures_preserved": True,
    }
    receipt["platform_ca"] = validate_platform_ca(ca_path)
    nss = selected_nss(Path.home())
    receipt["nss"] = str(nss)
    with TemporaryNSSRoot(nss, ca_path), IsolatedGuard():
        # This checks the actual -I interpreter and installed browser adapter.
        # The adapter's own smoke/TLS command is intentionally required rather
        # than substituting a wrapper-owned Playwright browser.
        receipt["isolated_runtime"] = isolated_runtime_check(env, surfaces)
    receipt["owned_adoptees_reaped"] = reap_owned_adoptees()
    receipt["preflight_passed"] = True
    return receipt


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("preflight", "gate"))
    parser.add_argument("--app-dir", type=Path)
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("--wait-minutes", type=int, default=30)
    parser.add_argument("--surface", action="append", default=[], help="Selected anonymous ATS form URL (repeat three times).")
    args = parser.parse_args()
    require(not args.receipt.exists(), "refusing to overwrite a result receipt")
    if args.command == "preflight":
        require(args.app_dir is not None, "preflight requires --app-dir")
        require(len(args.surface) == 3, "preflight requires one selected Greenhouse, Lever and Ashby surface")
        hosts = {part for url in args.surface for part in (url.lower(),)}
        require(all(any(ats in host for host in hosts) for ats in ("greenhouse", "lever", "ashby")),
                "selected surfaces must cover Greenhouse, Lever and Ashby")
        result = preflight(args.app_dir, tuple(args.surface))
    else:
        become_subreaper()
        sha = wait_for_publisher(Path.cwd(), minutes=args.wait_minutes)
        result = {"schema": "applypilot.cloud-preparation-probe.v1", "queue_jobs_started": 0,
                  "gate": "advanced" if sha else "timed_out", "approved_sha": sha, "base_gate": BASE_SHA}
    args.receipt.parent.mkdir(parents=True, exist_ok=True)
    args.receipt.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
