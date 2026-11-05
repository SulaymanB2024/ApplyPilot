# Copyright (C) 2026 ApplyPilot contributors; SPDX-License-Identifier: AGPL-3.0-only
"""Run Linux Cloud release checks with one interpreter and a required browser preflight.

Usage: python3.11 scripts/cloud_release_check.py --bootstrap -- -q
"""

import argparse
import os
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOSTED_PREFLIGHT = """
from shutil import which

for executable in ("certutil", "openssl"):
    if not which(executable):
        raise SystemExit(f"Missing {executable}; use --bootstrap with signed Ubuntu package sources.")
"""
PREFLIGHT = """
from importlib import import_module
from pathlib import Path
import sys
import applypilot
from playwright.sync_api import sync_playwright

root = Path(sys.argv[1]).resolve()
synthetic_documents = import_module("benchmarks.public_postings.synthetic_documents")
assert Path(applypilot.__file__).resolve().is_relative_to(root / "src"), "Wrong ApplyPilot checkout"
assert Path(synthetic_documents.__file__).resolve().is_relative_to(root / "benchmarks"), "Wrong benchmark imports"
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(
        headless=True, args=["--use-mock-keychain", "--password-store=basic"],
    )
    browser.close()
print("Cloud imports and Chromium launch passed.")
"""


def validation_environment(environ):
    env = dict(environ)
    paths = [str(ROOT), str(ROOT / "src")]
    if env.get("PYTHONPATH"):
        paths.append(env["PYTHONPATH"])
    env["PYTHONPATH"] = os.pathsep.join(paths)
    env["PYTHON_KEYRING_BACKEND"] = "keyring.backends.fail.Keyring"
    env.pop("APPLYPILOT_KEYCHAIN", None)
    return env


def cloud_runtime_supported():
    return platform.system() == "Linux" and sys.version_info[:2] == (3, 11)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bootstrap", action="store_true", help="Install test packages, Chromium and Linux libraries")
    parser.add_argument("--hosted-public", action="store_true", help="Check TLS tools and use an explicit browser cache")
    parser.add_argument("--preflight-only", action="store_true", help="Check setup without running pytest")
    parser.add_argument("pytest_args", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    pytest_args = args.pytest_args[1:] if args.pytest_args[:1] == ["--"] else args.pytest_args
    if args.preflight_only and pytest_args:
        parser.error("--preflight-only cannot take pytest arguments")
    if not cloud_runtime_supported():
        print("Use Linux with Python 3.11; nothing was installed or tested.", file=sys.stderr)
        return 2

    env = validation_environment(os.environ)
    if args.hosted_public and not Path(env.get("PLAYWRIGHT_BROWSERS_PATH", "")).is_absolute():
        parser.error("--hosted-public requires an absolute PLAYWRIGHT_BROWSERS_PATH")

    stages = []
    if args.bootstrap:
        stages.extend([
            ("Project test dependencies", [sys.executable, "-m", "pip", "install", "--no-input", "-e", ".[dev]"]),
            ("Chromium and Linux libraries", [sys.executable, "-m", "playwright", "install", "--with-deps", "chromium"]),
        ])
        if args.hosted_public:
            apt_install = ["apt-get", "install", "-y", "--no-install-recommends", "libnss3-tools", "openssl"]
            if os.geteuid() != 0:
                apt_install = ["sudo", "-n", *apt_install]
            stages.append(("Hosted TLS tools", apt_install))
    preflight = HOSTED_PREFLIGHT + PREFLIGHT if args.hosted_public else PREFLIGHT
    stages.append(("Import and browser preflight", [sys.executable, "-c", preflight, str(ROOT)]))
    if not args.preflight_only:
        stages.append(("Pytest", [sys.executable, "-m", "pytest", *(pytest_args or ["-q"])]))

    for label, command in stages:
        print(f"{label}...", flush=True)
        try:
            subprocess.run(command, cwd=ROOT, env=env, check=True)
        except subprocess.CalledProcessError as error:
            print(f"{label} failed (exit {error.returncode}); later checks were not run.", file=sys.stderr)
            return error.returncode if error.returncode > 0 else 1
    if args.preflight_only:
        print("Preflight completed; pytest was not requested.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
