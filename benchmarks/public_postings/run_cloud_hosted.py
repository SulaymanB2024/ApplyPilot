# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Run the frozen hosted benchmark only after executable strict-TLS gates.

For the authorized disposable personal Cloud VM only. Never use a personal
browser profile or run this trust mirroring on the Mac. No TLS bypass is used.
"""
from __future__ import annotations

import argparse
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import shutil
import ssl
import subprocess
import sys
import tempfile
import threading

from playwright.sync_api import Error, sync_playwright

import run_hosted

HERE = Path(__file__).resolve().parent
FROZEN_RUNNER = "05b27125a499706c91a54f06c690fcfaf8754c192273c69acd571a82772a39f3"
# The scorer the runner imports to score inside the VM; re-pinned and logged in sealed/PIN_LOG.md on every change.
FROZEN_SCORER = "235c3c63db353408f26b097afcc9c10ce36d8da59d49b7e4c031a0049568ab0d"
FROZEN_FRAME_EVIDENCE = "1a399755bb9a902a4e76f4d3cce2db27c5f9f374c1084b02c29b55542a2d167f"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def command(args: list[str], data: bytes | None = None) -> bytes:
    return subprocess.run(args, input=data, check=True, capture_output=True).stdout


def strict_get(playwright, url: str) -> dict:
    browser = playwright.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
    try:
        context = browser.new_context(service_workers="block", ignore_https_errors=False)
        context.route_web_socket("**/*", lambda socket: socket.close())
        response = context.new_page().goto(url, wait_until="domcontentloaded", timeout=30_000)
        require(response is not None and response.status == 200, "strict public GET must return 200")
        return {"status": response.status, "chromium": browser.version}
    finally:
        browser.close()


def mirror_current_os_trusted_root(receipt: dict) -> tuple[Path, str]:
    require(sys.platform == "linux", "only the disposable Cloud Linux VM is supported")
    public = Path(os.environ["CODEX_PROXY_CERT"]).read_bytes()
    require(public.count(b"BEGIN CERTIFICATE") == 1 and b"PRIVATE KEY" not in public, "expected one public certificate")
    with tempfile.TemporaryDirectory(prefix="applypilot-public-root-") as temporary:
        cert = Path(temporary) / "public-root.pem"
        cert.write_bytes(public)
        return mirror_snapshot(cert, receipt)


def remove_owned_root(nss: Path, nickname: str) -> dict:
    removal = subprocess.run(["certutil", "-D", "-d", "sql:" + str(nss), "-n", nickname], capture_output=True, check=False)
    readable = subprocess.run(["certutil", "-L", "-d", "sql:" + str(nss)], capture_output=True, check=False)
    present = subprocess.run(["certutil", "-L", "-d", "sql:" + str(nss), "-n", nickname], capture_output=True, check=False)
    require(readable.returncode == 0 and present.returncode != 0, "owned temporary root removal could not be verified")
    return {"remove_exit": removal.returncode, "database_readable": True, "entry_absent": True}


def mirror_snapshot(cert: Path, receipt: dict) -> tuple[Path, str]:
    subject = command(["openssl", "x509", "-in", str(cert), "-noout", "-subject", "-nameopt", "RFC2253"]).decode().strip().split("=", 1)[1]
    issuer = command(["openssl", "x509", "-in", str(cert), "-noout", "-issuer", "-nameopt", "RFC2253"]).decode().strip().split("=", 1)[1]
    require(subject == issuer and {"O=OpenAI", "CN=egress-proxy"} <= set(subject.split(",")), "expected self-issued OpenAI egress-proxy root")
    constraints = command(["openssl", "x509", "-in", str(cert), "-noout", "-ext", "basicConstraints"]).decode()
    require("CA:TRUE" in constraints, "certificate must be a CA")
    command(["openssl", "verify", "-check_ss_sig", "-CAfile", "/etc/ssl/certs/ca-certificates.crt", str(cert)])
    fingerprint = command(["openssl", "x509", "-in", str(cert), "-noout", "-fingerprint", "-sha256"]).decode().strip().split("=", 1)[1]
    major = int(receipt["chromium"].split(".")[0])
    legacy = Path.home() / ".pki/nssdb"
    # Chromium 146+ retains an existing legacy store even when the modern
    # location also exists. Importing into the other store cannot fix TLS.
    # https://chromium.googlesource.com/chromium/src/+/main/docs/linux/cert_management.md
    nss = legacy if major < 146 or legacy.exists() else Path.home() / ".local/share/pki/nssdb"
    require((nss / "cert9.db").is_file(), "the active Chromium NSS database must already exist")
    nickname = f"ApplyPilotCloud-{os.getpid()}"
    receipt["mirrored_public_root"] = {"subject": subject, "fingerprint_sha256": fingerprint, "nss": str(nss)}
    try:
        command(["certutil", "-A", "-d", "sql:" + str(nss), "-n", nickname, "-t", "C,,", "-i", str(cert)])
        exported = command(["certutil", "-L", "-d", "sql:" + str(nss), "-n", nickname, "-a"])
        require(command(["openssl", "x509", "-outform", "DER"], exported) == command(["openssl", "x509", "-in", str(cert), "-outform", "DER"]), "imported public root differs from the validated snapshot")
    except Exception:
        receipt["failed_import_cleanup"] = remove_owned_root(nss, nickname)
        raise
    receipt["mirrored_public_root"]["byte_match"] = True
    return nss, nickname


def reject_unknown_authority(playwright) -> None:
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"synthetic TLS negative control")

        def log_message(self, *_args):
            pass

    with tempfile.TemporaryDirectory(prefix="applypilot-tls-negative-") as temporary:
        root = Path(temporary)
        command(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", str(root / "key.pem"),
                 "-out", str(root / "cert.pem"), "-days", "1", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost"])
        server = HTTPServer(("127.0.0.1", 0), Handler)
        tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        tls.load_cert_chain(root / "cert.pem", root / "key.pem")
        server.socket = tls.wrap_socket(server.socket, server_side=True)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        browser = None
        try:
            browser = playwright.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
            page = browser.new_page(ignore_https_errors=False)
            try:
                page.goto(f"https://localhost:{server.server_port}/", wait_until="domcontentloaded", timeout=10_000)
            except Error as exc:
                require("ERR_CERT_AUTHORITY_INVALID" in str(exc), "negative control failed for an unrelated reason")
            else:
                raise AssertionError("unknown authority was accepted")
        finally:
            try:
                if browser is not None:
                    browser.close()
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--transfer-dir", type=Path, required=True)
    parser.add_argument("--expected-runtime-hash", required=True)
    parser.add_argument("--expected-applicant-sha256")
    # Passed through unchanged to the frozen runner; all default to the v1 measurement.
    parser.add_argument("--applicant", type=Path)
    parser.add_argument("--terra-policy", type=Path)
    parser.add_argument("--execution-policy-dir", type=Path)
    parser.add_argument("--expectations", choices=("v1", "v2", "none"))
    parser.add_argument("--synthetic-documents", action="store_true")
    parser.add_argument("--typeahead-allowlist", action="store_true")
    parser.add_argument("--after-approval", action="store_true")
    parser.add_argument("--benchmark-id", action="append", help="Probe only these reviewed postings.")
    parser.add_argument("--set", choices=("tuning", "custom"), default="tuning")
    parser.add_argument("--corpus", type=Path)
    parser.add_argument("--corpus-sha256")
    args = parser.parse_args()
    require(sys.platform == "linux", "do not run this Cloud trust mirror on the Mac")
    custom = args.set == "custom"
    if custom:
        require(args.expectations == "none" and args.corpus and args.corpus_sha256
                and args.applicant and args.expected_applicant_sha256,
                "custom requires a pinned private corpus, explicit fictional applicant and no key")
        require(not (args.terra_policy or args.after_approval or args.typeahead_allowlist),
                "custom stays offline after load and does not simulate approvals or call a model")
        for path in (args.corpus, args.output_dir, args.transfer_dir):
            absolute = path.resolve()
            require(not any((parent / ".git").exists() for parent in (absolute, *absolute.parents)),
                    "custom input and evidence paths must stay outside Git")
        require(not args.transfer_dir.exists() and args.transfer_dir.resolve() != args.output_dir.resolve(),
                "use a separate fresh private transfer directory")
        private_corpus = args.corpus.read_bytes()
        require(hashlib.sha256(private_corpus).hexdigest() == args.corpus_sha256, "custom corpus bytes changed")
        corpus_count = len(json.loads(private_corpus)["postings"])
        selected_count = len(args.benchmark_id) if args.benchmark_id else corpus_count
        require(1 <= selected_count <= min(corpus_count, 100), "bind an explicit private shard of at most 100 postings")
        require(not args.benchmark_id or len(set(args.benchmark_id)) == selected_count,
                "the private shard must contain distinct posting IDs")
        require(run_hosted.sha256(args.applicant) == args.expected_applicant_sha256, "fictional applicant bytes changed")
        os.umask(0o077)
    elif args.corpus or args.corpus_sha256 or args.expectations == "none":
        parser.error("unscored private inputs require the custom runner scope")
    runner_options = [*(["--applicant", str(args.applicant)] if args.applicant else []),
                      *(["--expected-applicant-sha256", args.expected_applicant_sha256]
                        if args.expected_applicant_sha256 else []),
                      *(["--corpus", str(args.corpus), "--corpus-sha256", args.corpus_sha256] if custom else []),
                      *(["--terra-policy", str(args.terra_policy)] if args.terra_policy else []),
                      *(["--execution-policy-dir", str(args.execution_policy_dir)] if args.execution_policy_dir else []),
                      *(["--expectations", args.expectations] if args.expectations else []),
                      *(["--synthetic-documents"] if args.synthetic_documents else []),
                      *(["--typeahead-allowlist"] if args.typeahead_allowlist else []),
                      *(["--after-approval"] if args.after_approval else []),
                      *[option for item in args.benchmark_id or () for option in ("--benchmark-id", item)],
                      "--set", args.set]
    require(run_hosted.sha256(HERE / "run_hosted.py") == FROZEN_RUNNER, "frozen runner bytes changed")
    require(run_hosted.sha256(HERE / "scoring_v2.py") == FROZEN_SCORER, "frozen scorer bytes changed")
    require(run_hosted.sha256(HERE / "frame_evidence.py") == FROZEN_FRAME_EVIDENCE, "frozen frame observer bytes changed")
    require(run_hosted.runtime_tree_sha256() == args.expected_runtime_hash, "production source hash changed")
    require(not args.output_dir.exists(), "use a fresh owned output directory; never overwrite a prior run")
    args.output_dir.mkdir(parents=True)
    receipt = {"schema_version": "applypilot.cloud-tls-gate.v1", "preflight_passed": False, "hosted_invocations": 0,
               "wrapper_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               "runtime_tree_sha256": args.expected_runtime_hash, "runner_sha256": FROZEN_RUNNER,
               "scorer_sha256": FROZEN_SCORER,
               "frame_evidence_sha256": FROZEN_FRAME_EVIDENCE,
               "runner_options": runner_options}
    imported = None
    try:
        captures = json.loads((HERE / "captures.json").read_text())
        figma = next(row["url"] for row in captures["postings"] if row["benchmark_id"] == "public-01")
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
            receipt["chromium"] = browser.version
            browser.close()
            try:
                receipt["default_strict_get"] = strict_get(playwright, figma)
            except Error as exc:
                require("ERR_CERT_AUTHORITY_INVALID" in str(exc), "public GET failed for an unrelated reason")
                receipt["default_strict_error"] = "ERR_CERT_AUTHORITY_INVALID"
                imported = mirror_current_os_trusted_root(receipt)
            receipt["positive_strict_get"] = strict_get(playwright, figma)
            reject_unknown_authority(playwright)
            receipt["unknown_authority_rejected"] = True
        receipt["preflight_passed"] = True
        receipt["hosted_invocations"] = 1
        result = subprocess.run([sys.executable, str(HERE / "run_hosted.py"), "--output-dir", str(args.output_dir),
                                 "--expected-runtime-hash", args.expected_runtime_hash, *runner_options], check=False)
        receipt["hosted_exit"] = result.returncode
        expected = selected_count if custom else len(args.benchmark_id or captures["postings"])
        data = json.loads((args.output_dir / "hosted-results.synthetic.json").read_text())
        receipt["target_met"] = data["target_90_percent_filled_correctness_met"]
        receipt["safety_invariants_met"] = data["safety_invariants_met"]
        if custom:
            require(data["capture_sha256"] == args.corpus_sha256
                    and data["synthetic_applicant_sha256"] == args.expected_applicant_sha256
                    and data["expectations_version"] == "none" and data["expectations_sha256"] is None,
                    "private prediction input or unscored output binding changed")
        subprocess.run([sys.executable, str(HERE / "package_hosted.py"), "--input-dir", str(args.output_dir),
                        "--output-dir", str(args.transfer_dir), "--expected-postings", str(expected),
                        *(["--custom-corpus-postings", str(corpus_count)] if custom else [])], check=True)
        target = None if custom else True
        require(result.returncode == 0 and receipt["target_met"] is target and receipt["safety_invariants_met"] is True,
                "actual output retained; hosted acceptance failed")
    except Exception as exc:
        receipt["failure"] = type(exc).__name__ + ": " + (str(exc).splitlines() or [""])[0][:1000]
        raise
    finally:
        cleanup_error = None
        if imported:
            nss, nickname = imported
            try:
                receipt["cleanup"] = remove_owned_root(nss, nickname)
                receipt["temporary_root_removed"] = True
            except Exception as exc:
                receipt["temporary_root_removed"] = False
                receipt["cleanup_failure"] = str(exc)
                cleanup_error = exc
        path = args.output_dir / "cloud-tls-preflight.json"
        path.write_text(json.dumps(receipt, indent=2) + "\n")
        args.transfer_dir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, args.transfer_dir / path.name)
        print(json.dumps(receipt, indent=2), flush=True)
        if cleanup_error is not None:
            raise cleanup_error


if __name__ == "__main__":
    main()
