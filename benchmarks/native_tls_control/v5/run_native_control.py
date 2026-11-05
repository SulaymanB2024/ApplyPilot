# SPDX-License-Identifier: AGPL-3.0-only
"""Qualify strict TLS and the offline guard before a blind capture."""
from __future__ import annotations

import hashlib
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EXPECTED = {
    "capture_readonly.py": "ee60ff22a1f0d7f1a95eba19bf9576c9d755a12984b01c0cc8c00943630bbf45",
    "bootstrap_guard.py": "e80707df4b99a88ef75742595f051656ee2365e063df4d3b3d3b06c652a918b1",
    "native_guard.js": "64e40dac807b4c31fcc53a8cd239c992683cf6739f566a76fc64b5cc07ff385d",
}


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def initialize_empty_nss(version):
    """Create only the empty trust database Chromium selects in this Cloud VM."""
    legacy = Path.home() / ".pki/nssdb"
    nss = legacy if int(version.split(".")[0]) < 146 or legacy.exists() else Path.home() / ".local/share/pki/nssdb"
    require(not nss.is_symlink(), "unexpected Chromium trust-store link")
    if (nss / "cert9.db").is_file():
        return nss, False
    require(not nss.exists() or (nss.is_dir() and not any(nss.iterdir())),
            "cannot initialize a nonempty Chromium trust directory")
    nss.mkdir(mode=0o700, parents=True, exist_ok=True)
    subprocess.run(["certutil", "-N", "-d", "sql:" + str(nss), "--empty-password"],
                   check=True, capture_output=True)
    require((nss / "cert9.db").is_file(), "Chromium trust database was not initialized")
    return nss, True


def main():
    require(sys.platform == "linux" and sys.version_info[:3] == (3, 11, 15), "unexpected Cloud runtime")
    for file, expected in EXPECTED.items():
        require(hashlib.sha256((HERE / file).read_bytes()).hexdigest() == expected, "frozen control changed")
    sys.path[:0] = [str(HERE), str(ROOT / "src"), str(ROOT / "benchmarks" / "public_postings")]
    import applypilot
    import capture_readonly as capture
    import run_cloud_hosted as hosted
    from playwright.sync_api import sync_playwright

    require(Path(applypilot.__file__).resolve().is_relative_to(ROOT / "src"), "wrong ApplyPilot import")
    require(Path(capture.__file__).resolve() == HERE / "capture_readonly.py", "wrong control import")
    require(Path(hosted.__file__).resolve() == ROOT / "benchmarks/public_postings/run_cloud_hosted.py",
            "wrong trust-helper import")
    url = capture.PLATFORM_TLS_CONTROL_URL
    row = {"ats": "greenhouse", "url": url}
    allowlist = {"static_client_prefix": "https://cdn.example.org/"}
    for host in ("localhost", "sub.localhost.", "127.0.0.1", "[::1]", "192.168.1.1",
                 "worker.local", "worker.internal", "home.arpa"):
        require(capture.request_policy("GET", f"https://{host}/image.png", "image", "", None, row, allowlist)
                == (False, None, "nonpublic_request_host"), "capture would fetch a nonpublic asset")
    require(capture.request_policy("GET", url, "document", "", None, row, allowlist)
            == (True, None, "fixed_posting_document"), "known public document fell outside scope")
    require(capture.request_policy("GET", "https://cdn.example.org/image.png", "image", "", None, row, allowlist)
            == (True, None, "initial_static_GET"), "public asset fell outside scope")
    print("public_request_scope=passed", flush=True)
    capture.platform_tls_positive_control(url)
    print("platform_tls=passed", flush=True)

    browser_options = capture.cloud_chromium_options()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(**browser_options)
        version = browser.version
        browser.close()
        nss, initialized = initialize_empty_nss(version)
        print("chromium_nss=" + ("initialized_empty" if initialized else "present"), flush=True)

        owned = None
        try:
            if initialized:
                owned = hosted.mirror_current_os_trusted_root({"chromium": version})
                require(owned[0] == nss, "managed certificate imported into another trust store")
                print("temporary_managed_ca=mirrored", flush=True)
            browser = playwright.chromium.launch(**browser_options)
            try:
                tls = capture.tls_preflight(browser)
                require(all(tls.get(key) is True for key in (
                    "platform_tls_verified", "guarded_browser_https_load_verified",
                    "native_browser_tls_verified", "untrusted_loopback_tls_rejected",
                )), "required TLS controls did not all pass")
                print("tls_controls=passed", flush=True)
                offline = capture.offline_guard_preflight(browser)
                require(offline == {"synthetic_native_submit_guard_verified": True,
                                    "synthetic_native_network_block_verified": True}, "offline controls failed")
                print("offline_controls=passed", flush=True)
            finally:
                browser.close()
        finally:
            if owned is not None:
                result = hosted.remove_owned_root(*owned)
                require(result["database_readable"] and result["entry_absent"], "temporary trust cleanup failed")
                print("temporary_managed_ca=removed", flush=True)


if __name__ == "__main__":
    main()
