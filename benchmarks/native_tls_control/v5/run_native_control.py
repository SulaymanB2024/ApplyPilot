# SPDX-License-Identifier: AGPL-3.0-only
"""Qualify strict TLS and the offline guard before a blind capture."""
from __future__ import annotations

import hashlib
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EXPECTED = {
    "capture_readonly.py": "443e51360ff3fc03be3142de51f9b9b86d4855a718b7295874bd0a00ecf45595",
    "bootstrap_guard.py": "e80707df4b99a88ef75742595f051656ee2365e063df4d3b3d3b06c652a918b1",
    "native_guard.js": "64e40dac807b4c31fcc53a8cd239c992683cf6739f566a76fc64b5cc07ff385d",
}
BROWSER_FLAGS = ["--use-mock-keychain", "--password-store=basic"]


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


class ObservedBootstrap:
    """Observe the exact preflight's native certificate failure."""

    def __init__(self, browser):
        self.browser = browser
        self.failed = []

    def new_context(self, **kwargs):
        context = self.browser.new_context(**kwargs)
        context.on("requestfailed", lambda request: self.failed.append((request.url, request.failure)))
        return context


def main():
    require(sys.platform == "linux" and sys.version_info[:3] == (3, 11, 15), "unexpected Cloud runtime")
    for file, expected in EXPECTED.items():
        require(hashlib.sha256((HERE / file).read_bytes()).hexdigest() == expected, "frozen control changed")
    sys.path[:0] = [str(HERE), str(ROOT / "src"), str(ROOT / "benchmarks" / "public_postings")]
    import applypilot
    import capture_readonly as capture
    import run_cloud_hosted as hosted
    from playwright.sync_api import Error, sync_playwright

    require(Path(applypilot.__file__).resolve().is_relative_to(ROOT / "src"), "wrong ApplyPilot import")
    require(Path(capture.__file__).resolve() == HERE / "capture_readonly.py", "wrong control import")
    require(Path(hosted.__file__).resolve() == ROOT / "benchmarks/public_postings/run_cloud_hosted.py",
            "wrong trust-helper import")
    url = capture.PLATFORM_TLS_CONTROL_URL
    capture.platform_tls_positive_control(url)
    print("platform_tls=passed", flush=True)

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, args=BROWSER_FLAGS)
        version = browser.version
        observer = ObservedBootstrap(browser)
        needs_mirror = False
        try:
            require(capture.native_tls_positive_control(observer, url) is True, "default native TLS control failed")
        except Error:
            require(observer.failed == [(url, "net::ERR_CERT_AUTHORITY_INVALID")],
                    "default native TLS failed outside the expected trust boundary")
            needs_mirror = True
        finally:
            browser.close()
        print("default_native_tls=" + ("managed_ca_rejected" if needs_mirror else "passed"), flush=True)

        owned = None
        try:
            if needs_mirror:
                owned = hosted.mirror_current_os_trusted_root({"chromium": version})
                print("temporary_managed_ca=mirrored", flush=True)
            browser = playwright.chromium.launch(headless=True, args=BROWSER_FLAGS)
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
