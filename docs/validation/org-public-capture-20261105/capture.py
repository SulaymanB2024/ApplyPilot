"""Capture only the frozen directory and ASBMB profile on an owned Linux browser.

Requires the exact final HTTP policy for both routes. Installs nothing.
"""
import argparse
import asyncio
import base64
import hashlib
import importlib.metadata
import io
import json
import lzma
import mimetypes
import os
from pathlib import Path, PurePosixPath
import platform
import signal
import subprocess
import sys
import tarfile
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlsplit

ROUTES = ("/ut/organizations", "/ut/organizations/asbmb")
MAX_EXPORT = 800_000
DENIED_HEADERS = {"authorization", "proxy-authorization", "cookie", "set-cookie", "content-length", "connection", "location"}
OBSERVE_CSP = """
window.__orgCaptureCsp = [];
document.addEventListener("securitypolicyviolation", event => {
  window.__orgCaptureCsp.push({
    directive: event.effectiveDirective, blockedURI: event.blockedURI,
    disposition: event.disposition
  });
});
"""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def load_inputs(args):
    manifest = json.loads(args.manifest.read_text())
    require(manifest["schema"] == "org-public-capture-inputs.v1", "Unknown input manifest")
    require(manifest["source"] == args.expected_source, "Source pin mismatch")
    bundle = args.bundle.read_bytes()
    require(sha(bundle) == args.expected_bundle_sha256 == manifest["bundle"]["sha256"], "Bundle digest mismatch")
    require(len(bundle) == manifest["bundle"]["bytes"], "Bundle size mismatch")
    production = manifest["production_inputs"]
    require(isinstance(production, list) and 1 <= len(production) <= 24, "Invalid explicit production closure")
    require(all(isinstance(path, str) and path.startswith("groundwork/") for path in production), "Invalid production input path")
    require(len(set(production)) == len(production), "Duplicate production input")
    expected = set(production) | {
        "groundwork/organizations/qa-browser.mjs", "groundwork/organizations/preview.mjs",
        "baseline/system/tokens.css", "baseline/system/system.css",
        "baseline/housing/fonts/plex-sans-400.woff2", "baseline/housing/fonts/plex-sans-500.woff2",
        "baseline/release.json",
    }
    require(len(expected) == len(production) + 7, "Source/preview/asset inputs overlap")
    entries = {entry["path"]: entry for entry in manifest["files"]}
    require(set(entries) == expected and len(entries) == len(manifest["files"]), "Manifest differs from the exact declared closure")
    files = {}
    # The pinned bundle is small; refuse unexpectedly large decompression.
    decoder = lzma.LZMADecompressor()
    raw = decoder.decompress(bundle, max_length=6 * 1024 * 1024)
    require(decoder.eof and not decoder.unused_data, "Bundle is oversized or has trailing streams")
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
        for member in archive:
            path = PurePosixPath(member.name)
            require(member.isfile() and not path.is_absolute() and ".." not in path.parts, "Unsafe archive member")
            require(member.name in entries and member.name not in files, "Unexpected or duplicate archive member")
            entry = entries[member.name]
            require(member.size == entry["bytes"], "Input size mismatch: " + member.name)
            data = archive.extractfile(member).read()
            require(sha(data) == entry["sha256"], "Input digest mismatch: " + member.name)
            files[member.name] = data
    require(set(files) == set(entries), "Incomplete source closure")
    return manifest, files


def load_headers(path, source):
    document = json.loads(path.read_text())
    require(document["schema"] == "org-capture-final-http-headers.v1", "Unknown header input")
    require(document["source"] == source, "Header source pin mismatch")
    require(set(document["pages"]) == set(ROUTES), "Provide both exact page policies")
    policies = {}
    for route, pairs in document["pages"].items():
        require(isinstance(pairs, list), "Page headers must be explicit pairs")
        normalized = []
        for pair in pairs:
            require(isinstance(pair, list) and len(pair) == 2 and all(isinstance(v, str) for v in pair), "Malformed header pair")
            name, value = pair
            require(name and name.lower() not in DENIED_HEADERS, "Credential or transport header is forbidden")
            require(all(ch not in name + value for ch in "\r\n\0"), "Invalid header bytes")
            require("REPLACE_WITH" not in value and value.strip(), "Final headers must replace placeholders")
            normalized.append((name, value))
        require(any(name.lower() == "content-security-policy" for name, _ in normalized), "An actual CSP is required for both captured pages")
        policies[route] = normalized
    return policies


def start_server(section, baseline, policies):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def do_HEAD(self):
            self.respond(False)

        def do_GET(self):
            self.respond(True)

        def do_POST(self):
            self.send_error(405)

        def respond(self, body):
            route = unquote(urlsplit(self.path).path)
            if "\0" in route or "\\" in route or ".." in PurePosixPath(route).parts:
                self.send_error(400)
                return
            key = route.lstrip("/")
            # Favicon has no bearing on page rendering; it is deliberately not copied.
            if route == "/favicon.svg":
                self.send_response(204)
                self.end_headers()
                return
            selected = None
            for root in (section, baseline):
                candidate = root / key
                if candidate.is_dir():
                    candidate /= "index.html"
                if candidate.is_file() and not candidate.is_symlink():
                    selected = candidate
                    break
            if selected is None:
                self.send_error(404)
                return
            data = selected.read_bytes()
            content_type = {".mjs": "text/javascript; charset=utf-8", ".woff2": "font/woff2"}.get(
                selected.suffix, mimetypes.guess_type(str(selected))[0] or "application/octet-stream"
            )
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            for name, value in policies.get(route.rstrip("/"), ()):
                self.send_header(name, value)
            self.end_headers()
            if body:
                self.wfile.write(data)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.daemon_threads = True
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, thread


async def capture_pages(section, baseline, policies, output):
    from playwright.async_api import async_playwright

    require(platform.system() == "Linux", "Actual capture is Linux Cloud only; no Mac browser is admitted")
    require(importlib.metadata.version("playwright") == "1.64.1", "Expected existing Playwright 1.64.1; installs are forbidden")
    server, thread = start_server(section, baseline, policies)
    base = "http://127.0.0.1:" + str(server.server_port)
    report = {"source": None, "pages": [], "errors": [], "teardown": False}
    browser_closed = False
    context_closed = False
    try:
        async with async_playwright() as playwright:
            browser = await playwright.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
            try:
                report["chromium"] = browser.version
                report["playwright"] = importlib.metadata.version("playwright")
                context = await browser.new_context(
                    viewport={"width": 1440, "height": 900}, device_scale_factor=1,
                    reduced_motion="reduce", service_workers="block", ignore_https_errors=False,
                )
                try:
                    await context.add_init_script(OBSERVE_CSP)
                    # The capture is read-only even if future public copy gains a form.
                    async def read_only(route):
                        if route.request.method in ("GET", "HEAD"):
                            await route.continue_()
                        else:
                            await route.abort()
                    await context.route("**/*", read_only)
                    for width, height in ((1440, 900), (390, 844)):
                        for route in ROUTES:
                            page = await context.new_page()
                            await page.set_viewport_size({"width": width, "height": height})
                            errors = []
                            csp_console_errors = []
                            page.on("pageerror", lambda error: errors.append(str(error)))
                            def record_console(message):
                                if message.type == "error" and any(token in message.text.lower() for token in ("content security policy", "content-security-policy", "violates the following")):
                                    csp_console_errors.append(message.text)
                            page.on("console", record_console)
                            label = ("directory" if route == ROUTES[0] else "profile-asbmb") + "-" + str(width)
                            item = {"name": label, "route": route, "width": width, "height": height, "errors": errors, "csp_console_errors": csp_console_errors}
                            try:
                                response = await page.goto(base + route, wait_until="domcontentloaded", timeout=45_000)
                                require(response is not None and response.status == 200, "HTML did not return HTTP 200")
                                actual = [(header["name"], header["value"]) for header in await response.headers_array()]
                                item["response_headers"] = actual
                                for name, value in policies[route]:
                                    require(any(n.lower() == name.lower() and v == value for n, v in actual), "Final header was not served verbatim")
                                await page.evaluate("() => document.fonts.ready")
                                if route == ROUTES[0]:
                                    await page.wait_for_function("() => document.querySelector('[name=q]') && !document.querySelector('[name=q]').disabled", timeout=20_000)
                                    require(await page.locator(".org-row").count() == 40, "Directory readiness changed")
                                else:
                                    require(await page.locator("h1").count() == 1, "Profile heading is missing")
                                    require("Biochemistry and Molecular Biology" in await page.locator("h1").inner_text(), "Wrong profile")
                                require(not await page.evaluate("() => document.documentElement.scrollWidth > innerWidth + 1"), "Horizontal overflow")
                                require(await page.locator("h1").count() == 1, "Expected one heading")
                                item["font_ready"] = await page.evaluate('() => document.fonts.check(\'16px "IBM Plex Sans"\')')
                                require(item["font_ready"], "Qualified font is not ready")
                                try:
                                    await page.wait_for_function("() => [...document.querySelectorAll('.org-logo img')].some(img => img.complete && img.naturalWidth > 0)", timeout=12_000)
                                except Exception:
                                    report["errors"].append(label + ": no organization logo became ready")
                                # Wait for every image painted in the intended capture, without changing its URL or loading attributes.
                                item["images"] = await page.evaluate("""async fullPage => {
                                  const relevant = img => { const r=img.getBoundingClientRect(); return r.width>0 && r.height>0 && (fullPage || (r.bottom>0 && r.top<innerHeight && r.right>0 && r.left<innerWidth)); };
                                  const images=[...document.images];
                                  await Promise.all(images.filter(relevant).map(img => Promise.race([
                                    img.decode().catch(()=>{}), new Promise(resolve=>setTimeout(resolve,12000))
                                  ])));
                                  return images.map(img=>({url:img.currentSrc||img.src, complete:img.complete, logo:!!img.closest(".org-logo"),
                                    naturalWidth:img.naturalWidth, relevant:relevant(img),
                                    status:img.complete ? (img.naturalWidth>0 ? "loaded" : "failed") : "not-ready"}));
                                }""", route != ROUTES[0])
                                item["csp_violations"] = await page.evaluate("() => window.__orgCaptureCsp")
                                if any(image["relevant"] and image["status"] != "loaded" for image in item["images"]):
                                    report["errors"].append(label + ": captured image is not ready")
                                if not any(image["logo"] and image["status"] == "loaded" for image in item["images"]):
                                    report["errors"].append(label + ": no organization logo loaded")
                                if any(event["disposition"] == "enforce" for event in item["csp_violations"]):
                                    report["errors"].append(label + ": enforced CSP violation")
                                if errors:
                                    report["errors"].append(label + ": page script error")
                                if csp_console_errors:
                                    report["errors"].append(label + ": CSP console error")
                                await page.screenshot(path=str(output / (label + ".png")), full_page=route != ROUTES[0], animations="disabled", caret="hide", timeout=20_000)
                                item["screenshot"] = label + ".png"
                            except Exception as error:
                                item["failure"] = type(error).__name__ + ": " + str(error)
                                report["errors"].append(label + ": " + item["failure"])
                            finally:
                                report["pages"].append(item)
                                await page.close()
                finally:
                    await context.close()
                    context_closed = True
            finally:
                await browser.close()
                browser_closed = True
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
        report["teardown"] = not thread.is_alive() and browser_closed and context_closed
        (output / "capture-report.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def export_results(output, destination, source, bundle_hash, limit):
    files = {}
    for path in sorted(output.iterdir()):
        if path.name == "capture-report.json" or path.suffix == ".png":
            data = path.read_bytes()
            if path.suffix == ".png":
                require(data.startswith(b"\x89PNG\r\n\x1a\n"), "Output is not a PNG")
            files[path.name] = data
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w", format=tarfile.USTAR_FORMAT) as archive:
        for name, data in sorted(files.items()):
            member = tarfile.TarInfo(name)
            member.size = len(data)
            member.mode = 0o644
            member.mtime = 0
            archive.addfile(member, io.BytesIO(data))
    compressed = lzma.compress(stream.getvalue())
    encoded = base64.b64encode(compressed).decode("ascii")
    document = {
        "schema": "org-capture-export.v1", "source": source, "input_bundle_sha256": bundle_hash,
        "encoding": "tar.xz+base64", "archive_sha256": sha(compressed), "archive_base64": encoded,
        "files": [{"path": name, "bytes": len(data), "sha256": sha(data)} for name, data in sorted(files.items())],
    }
    payload = (json.dumps(document, separators=(",", ":"), sort_keys=True) + "\n").encode()
    if len(payload) > limit:
        # Keep full native PNGs in the disposable job; never claim a partial export succeeded.
        failure = {"schema": "org-capture-export-too-large.v1", "source": source,
                   "encoded_export_bytes": len(payload), "limit": limit, "native_pngs_retained_in_job": True}
        destination.write_text(json.dumps(failure, indent=2) + "\n")
        raise RuntimeError("Export exceeds finite byte cap: " + str(len(payload)))
    destination.write_bytes(payload)
    return len(payload)


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", required=True, type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--expected-source", required=True)
    parser.add_argument("--expected-bundle-sha256", required=True)
    parser.add_argument("--headers-file", type=Path)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--export-file", type=Path)
    parser.add_argument("--max-export-bytes", type=int, default=MAX_EXPORT)
    parser.add_argument("--timeout-seconds", type=int, default=180)
    parser.add_argument("--verify-inputs-only", action="store_true")
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    return parser.parse_args()


def main():
    args = parse_args()
    manifest, files = load_inputs(args)
    if args.verify_inputs_only:
        print(json.dumps({"verified": True, "source": manifest["source"], "files": len(files), "bundle_bytes": manifest["bundle"]["bytes"]}))
        return 0
    require(args.headers_file and args.output_dir and args.export_file, "Capture requires final headers and fresh output/export paths")
    policies = load_headers(args.headers_file, args.expected_source)
    require(0 < args.max_export_bytes <= MAX_EXPORT, "Export cap must be at most 800000 bytes")
    require(0 < args.timeout_seconds <= 240, "Capture deadline must be at most 240 seconds")
    require(platform.system() == "Linux", "Actual capture is Linux Cloud only")
    if args.worker:
        def terminate_owned_capture(_signum, _frame):
            raise TimeoutError("Owned Cloud capture deadline reached")
        signal.signal(signal.SIGTERM, terminate_owned_capture)
        with tempfile.TemporaryDirectory(prefix="org-public-capture-") as temporary:
            root = Path(temporary)
            for path, data in files.items():
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
            section = root / "section"
            environment = dict(os.environ)
            environment.pop("NODE_OPTIONS", None)
            environment.pop("NODE_PATH", None)
            subprocess.run(["node", str(root / "groundwork/organizations/build.mjs"), str(section)],
                           check=True, timeout=45, env=environment, stdout=subprocess.DEVNULL)
            report = asyncio.run(capture_pages(section, root / "baseline", policies, args.output_dir))
            report["source"] = args.expected_source
            report["input_bundle_sha256"] = args.expected_bundle_sha256
            (args.output_dir / "capture-report.json").write_text(json.dumps(report, indent=2) + "\n")
            return 1 if report["errors"] or not report["teardown"] else 0
    require(not args.output_dir.exists() and not args.export_file.exists(), "Use fresh owned output/export paths")
    args.output_dir.mkdir(parents=True)
    args.export_file.parent.mkdir(parents=True, exist_ok=True)
    command = [sys.executable, str(Path(__file__).resolve()), *sys.argv[1:], "--worker"]
    process = subprocess.Popen(command, start_new_session=True)
    try:
        try:
            status = process.wait(timeout=args.timeout_seconds)
        except subprocess.TimeoutExpired:
            status = 124
    finally:
        # This unique process group belongs only to this Cloud capture and its Chromium.
        try:
            os.killpg(process.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait(timeout=5)
    if not (args.output_dir / "capture-report.json").exists():
        (args.output_dir / "capture-report.json").write_text(json.dumps({
            "source": args.expected_source, "errors": ["Capture worker failed or exceeded its deadline"],
            "worker_exit": status, "teardown": False,
        }, indent=2) + "\n")
    report_path = args.output_dir / "capture-report.json"
    parent_report = json.loads(report_path.read_text())
    parent_report["worker_exit"] = status
    parent_report["source"] = args.expected_source
    parent_report["input_bundle_sha256"] = args.expected_bundle_sha256
    report_path.write_text(json.dumps(parent_report, indent=2) + "\n")
    export_bytes = export_results(args.output_dir, args.export_file, args.expected_source, args.expected_bundle_sha256, args.max_export_bytes)
    print(json.dumps({"source": args.expected_source, "worker_exit": status, "export_bytes": export_bytes, "export": str(args.export_file)}, sort_keys=True))
    return status


if __name__ == "__main__":
    raise SystemExit(main())
