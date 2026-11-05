#!/usr/bin/env python3
"""HELD standalone native capture. No ApplyPilot, fill, model, key, or score imports."""
import argparse
import hashlib
import importlib.metadata
import json
import os
import re
import ssl
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from http.client import HTTPSConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qsl, unquote, urljoin, urlsplit
from urllib.request import getproxies

HERE = Path(__file__).resolve().parent
HOSTS = {'greenhouse': 'job-boards.greenhouse.io', 'lever': 'jobs.lever.co', 'ashby': 'jobs.ashbyhq.com'}
BUNDLE_FILES = ('capture_readonly.py', 'native_guard.js', 'native_snapshot.js', 'bootstrap_guard.py', 'bootstrap-allowlist.json', 'frozen-contract.json', 'run_phase.sh')
PREFLIGHT_SUPPORT_FILES = ('TLS_PREFLIGHT.json', 'OFFLINE_GUARD_PREFLIGHT.json')
SYSTEM_CA_FILE = '/etc/ssl/certs/ca-certificates.crt'
FORBIDDEN_ENV = ('APPLYPILOT_KEYCHAIN', 'APPLYPILOT_HOME', 'APPLYPILOT_PROFILE', 'CHROME_USER_DATA_DIR', 'OPENAI_API_KEY', 'ANTHROPIC_API_KEY', 'GOOGLE_API_KEY', 'GEMINI_API_KEY', 'MISTRAL_API_KEY', 'COHERE_API_KEY', 'GROQ_API_KEY', 'TOGETHER_API_KEY', 'CAPSOLVER_API_KEY')
BOOTSTRAP = {'__name__': 'unseen97_bootstrap_guard'}
exec(compile((HERE / 'bootstrap_guard.py').read_bytes(), str(HERE / 'bootstrap_guard.py'), 'exec'), BOOTSTRAP)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def bundle_sha():
    return sha(b''.join(name.encode() + b'\0' + (HERE / name).read_bytes() + b'\0' for name in sorted(BUNDLE_FILES)))


def private_json(path, value):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'w') as file:
        json.dump(value, file, ensure_ascii=False, sort_keys=True, indent=2)
        file.write('\n')


def outside_git(path):
    return not any((parent / '.git').exists() for parent in (path.resolve(), *path.resolve().parents))


def same_posting_document(url, row):
    """Only fixed identity and the published suffix-equivalent native surfaces."""
    try:
        target, fixed = urlsplit(url), urlsplit(row['url'])
        if target.scheme != 'https' or target.netloc != fixed.netloc or target.fragment or target.username or target.password or target.port:
            return False
        if target == fixed:
            return True
        target_parts, fixed_parts = ([p for p in value.path.split('/') if p] for value in (target, fixed))
        if any('%' in p for p in target_parts) or '//' in target.path:
            return False
        if row['ats'] == 'greenhouse' and target_parts == ['embed', 'job_app']:
            pairs = parse_qsl(target.query, keep_blank_values=True, strict_parsing=True)
            return len(pairs) == 2 and dict(pairs) == {'for': fixed_parts[0], 'token': fixed_parts[2]}
        if target.query or fixed.query:
            return False
        if row['ats'] in ('lever', 'ashby'):
            suffix = 'apply' if row['ats'] == 'lever' else 'application'
            if len(target_parts) == 3 and target_parts[-1] == suffix:
                target_parts = target_parts[:2]
            if len(fixed_parts) == 3 and fixed_parts[-1] == suffix:
                fixed_parts = fixed_parts[:2]
        return target_parts == fixed_parts
    except (ValueError, IndexError):
        return False


def initial_native_surface(row):
    """Use only the suffix equivalences already published for nonembedded URLs."""
    parsed = urlsplit(row['url'])
    if parsed.query:
        return row['url']
    if row['ats'] == 'lever':
        return row['url'].rstrip('/') + '/apply'
    if row['ats'] == 'ashby':
        return row['url'].rstrip('/') + '/application'
    return row['url']


def request_policy(method, url, resource_type, content_type, post_data, row, allowlist):
    """Operational requests are classified before every GET/static allowance."""
    try:
        parsed = urlsplit(url)
        if parsed.scheme != 'https' or parsed.username or parsed.password or parsed.port not in (None, 443) or parsed.fragment:
            return False, None, 'invalid_public_request'
        hostname = (parsed.hostname or '').rstrip('.')
        if (not re.fullmatch(r'[a-z0-9.-]+\.[a-z][a-z0-9-]*', hostname)
                or hostname == 'home.arpa'
                or hostname.endswith(('.localhost', '.local', '.internal', '.home.arpa'))):
            return False, None, 'nonpublic_request_host'
        if re.search(r'%(?![0-9a-fA-F]{2})', parsed.query):
            return False, None, 'malformed_query'
        pairs = parse_qsl(parsed.query, keep_blank_values=True, strict_parsing=True, errors='strict')
        keys = {key.casefold() for key, _ in pairs}
        path = unquote(parsed.path).casefold()
        known_manifest = url == allowlist['static_client_prefix'] + '.vite/manifest.json'
        api_path = bool(re.search(r'(^|/)(?:api|rpc)(?:/|[._-]|$)', path)) or 'graphql' in path
        operational = (method != 'GET' or api_path or bool(keys & {'op', 'operation', 'operationname', 'query', 'mutation', 'variables', 'extensions'})
                       or (resource_type in ('fetch', 'xhr') and not known_manifest))
        if operational:
            operation = BOOTSTRAP['allowed_bootstrap'](method, url, content_type, post_data, row['url'], allowlist)
            return operation is not None, operation, 'exact_first_party_public_query' if operation else 'unproved_operational_request'
        if resource_type == 'document':
            return same_posting_document(url, row), None, 'fixed_posting_document'
        if resource_type in ('script', 'stylesheet', 'font', 'image', 'media') or known_manifest:
            return True, None, 'initial_static_GET'
        return False, None, 'unproved_nonstatic_GET'
    except (ValueError, TypeError, AttributeError):
        return False, None, 'malformed_public_request'


def bind_artifacts(folder):
    result = {}
    for path in sorted(folder.iterdir()):
        if path.is_symlink() or not path.is_file() or not re.fullmatch(r'(?:capture|network)\.json|page\.png|F[0-9]+\.json|bootstrap-[0-9]+\.json', path.name):
            raise RuntimeError('Unexpected private capture artifact')
        result[path.name] = sha(path.read_bytes())
    return result


def bind_preflight_artifacts(root):
    if root.is_symlink() or not root.is_dir():
        raise RuntimeError('Smoke preflight artifact root mismatch')
    bound_root = root.resolve(strict=True)
    result = {}
    for name in PREFLIGHT_SUPPORT_FILES:
        path = root / name
        if path.is_symlink() or not path.is_file() or path.resolve(strict=True).parent != bound_root:
            raise RuntimeError('Smoke preflight artifact path mismatch')
        result[name] = sha(path.read_bytes())
    return result


def verify_smoke_preflight_artifacts(root, expected):
    if not isinstance(expected, dict) or set(expected) != set(PREFLIGHT_SUPPORT_FILES):
        raise RuntimeError('Smoke preflight artifact coverage mismatch')
    if bind_preflight_artifacts(root) != expected:
        raise RuntimeError('Smoke preflight artifact hash mismatch')


def verify_smoke_artifacts(root, attempt, expected_row):
    """Verify the approved summary binds all supporting files, not just metadata."""
    if attempt['folder'] != expected_row['benchmark_id'] or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]{0,40}', attempt['folder']):
        raise RuntimeError('Smoke artifact folder binding mismatch')
    folder = root / attempt['folder']
    if folder.is_symlink() or not folder.is_dir() or bind_artifacts(folder) != attempt['artifacts']:
        raise RuntimeError('Smoke supporting artifact hash mismatch')
    record = json.loads((folder / 'capture.json').read_text())
    if record['row'] != expected_row or sha((folder / 'capture.json').read_bytes()) != attempt['capture_sha256']:
        raise RuntimeError('Smoke cohort/metadata binding mismatch')
    required = {'capture.json', 'network.json', 'page.png'} | set(record['supporting_artifacts'])
    if set(attempt['artifacts']) != required or not (folder / 'page.png').read_bytes().startswith(b'\x89PNG\r\n\x1a\n'):
        raise RuntimeError('Smoke supporting artifact coverage mismatch')
    if not (record['outgoing_network_frozen'] and record['offline_network_canary_passed'] and record['final_posting_scope_verified']
            and record['initial_requests_drained'] and record['native_offline_installed'] and record['native_frame_document_final_check_pass']):
        raise RuntimeError('Smoke native safety proof incomplete')
    proofs = record['native_document_proofs']
    if (len(proofs) != record['frame_count'] or record['frames_read'] != record['frame_count']
            or len({proof['frame_id'] for proof in proofs}) != len(proofs)
            or len({proof['native_document_id'] for proof in proofs}) != len(proofs)):
        raise RuntimeError('Smoke native frame coverage mismatch')
    expected_frame_files = set()
    for proof in proofs:
        name = proof['frame_id'] + '.json'
        if not re.fullmatch(r'F[0-9]+\.json', name) or name not in required:
            raise RuntimeError('Smoke frame snapshot missing')
        expected_frame_files.add(name)
        snapshot = json.loads((folder / name).read_text())
        if (snapshot['context_id'] != record['context_id'] or snapshot['frame_id'] != proof['frame_id']
                or snapshot['native_document_id'] != proof['native_document_id'] or not proof['same_native_document']
                or not same_posting_document(snapshot['document_url'], expected_row)):
            raise RuntimeError('Smoke native snapshot binding mismatch')
    if {name for name in required if re.fullmatch(r'F[0-9]+\.json', name)} != expected_frame_files:
        raise RuntimeError('Smoke extra or duplicate frame snapshot')
    network = json.loads((folder / 'network.json').read_text())
    expected_bootstrap_ids = {item['request_id'] for item in network if item.get('operation') and item.get('response_observed')}
    actual_bootstrap_ids = set()
    bootstrap_files = 0
    for name in required:
        if not re.fullmatch(r'bootstrap-[0-9]+\.json', name):
            continue
        response = json.loads((folder / name).read_text())
        bootstrap_files += 1
        if (response['context_id'] != record['context_id'] or not response['response_document_matches_final_native_document']
                or response['native_document_id'] not in {proof['native_document_id'] for proof in proofs}):
            raise RuntimeError('Smoke bootstrap/native-document binding mismatch')
        actual_bootstrap_ids.add(response['request']['request_id'])
    if actual_bootstrap_ids != expected_bootstrap_ids or bootstrap_files != len(actual_bootstrap_ids):
        raise RuntimeError('Smoke bootstrap artifact coverage mismatch')


def anonymous_fetch_headers(request):
    headers = {key: value for key, value in request.all_headers().items()
               if key.lower() not in ('cookie', 'authorization', 'proxy-authorization', 'x-api-key')}
    # An explicit empty header prevents the API transport from restoring context cookies.
    headers['cookie'] = ''
    return headers


def guarded_tls_get(route, expected_url):
    request = route.request
    if request.method != 'GET' or request.url != expected_url:
        route.abort('blockedbyclient')
        return
    fetched = None
    try:
        fetched = route.fetch(headers=anonymous_fetch_headers(request), max_redirects=0, max_retries=0, timeout=20000)
        if not 200 <= fetched.status < 300 or fetched.url != expected_url:
            route.abort('blockedbyresponse')
            return
        route.fulfill(response=fetched)
    except Exception:
        route.abort('failed')
        raise
    finally:
        if fetched is not None:
            fetched.dispose()


def guarded_native_tls_probe(route, page, expected_url, permitted, rejected):
    request = route.request
    try:
        checks = {
            'exact_get': request.method == 'GET' and request.url == expected_url,
            'native_fetch': request.resource_type == 'fetch' and not request.is_navigation_request(),
            'own_frame': request.frame is page.main_frame and request.frame.page is page,
            'first_request': request.redirected_from is None and not permitted,
            'credential_free': not any(key.lower() in ('cookie', 'authorization', 'proxy-authorization', 'x-api-key')
                                       for key in request.all_headers()),
        }
        denied = [name for name, passed in checks.items() if not passed]
    except Exception as error:
        denied = [type(error).__name__]
    if denied:
        rejected.extend(denied)
        route.abort('blockedbyclient')
        return
    permitted.append(request)
    # The inert document's redirect:'error' fetch rejects any redirect.
    route.continue_()


def native_tls_positive_control(browser, expected_url):
    context = browser.new_context(ignore_https_errors=False, service_workers='block')
    page = context.new_page()
    source_requests = []
    source_ready = False
    permitted, rejected, observed = [], [], []
    network_failures = []

    def handle_route(route):
        if source_ready:
            guarded_native_tls_probe(route, page, expected_url, permitted, rejected)
            return
        request = route.request
        if (source_requests or request.method != 'GET' or request.url != expected_url
                or request.resource_type != 'document' or not request.is_navigation_request()
                or request.frame is not page.main_frame or request.redirected_from is not None):
            rejected.append('inert_source_scope')
            route.abort('blockedbyclient')
            return
        source_requests.append(request)
        route.fulfill(status=200, content_type='text/html; charset=utf-8',
                      headers={'content-security-policy': "default-src 'none'; connect-src 'self'; img-src data:; form-action 'none'"},
                      body='<title>TLS probe</title><link rel="icon" href="data:,">')

    context.route('**/*', handle_route)
    context.on('request', lambda request: observed.append(request))
    context.on('requestfailed', lambda request: network_failures.append(request.failure))
    try:
        source = page.goto(expected_url, wait_until='domcontentloaded', timeout=10000)
        if (source is None or len(source_requests) != 1 or source.request is not source_requests[0]
                or page.url != expected_url or page.title() != 'TLS probe'):
            raise RuntimeError('Native TLS probe could not establish its inert same-origin document')
        source_ready = True
        # TLS is established by native response headers. No page body is used.
        with page.expect_response(
            lambda candidate: candidate.url == expected_url and candidate.request.resource_type == 'fetch',
            timeout=20000,
        ) as native_response:
            result = page.evaluate("""async url => {
                const controller = new AbortController();
                const timer = setTimeout(() => controller.abort(), 15000);
                try {
                    const response = await fetch(url, {method:'GET', redirect:'error', credentials:'omit', mode:'same-origin', cache:'no-store', signal:controller.signal});
                    return response.ok && response.url === url && !response.redirected;
                } finally {
                    clearTimeout(timer);
                }
            }""", expected_url)
        if (result is not True or rejected or len(permitted) != 1
                or observed != [*source_requests, *permitted] or permitted[0].redirected_to is not None):
            raise RuntimeError('Native TLS positive control was redirected or outside the exact probe scope')
        response = native_response.value
        if (response.request is not permitted[0] or not 200 <= response.status < 300
                or response.security_details() is None):
            raise RuntimeError('Native TLS positive control requires an exact HTTP 2xx response with native TLS details')
    except Exception as error:
        raise RuntimeError('Native TLS positive control failed '
                           f'(observed={len(observed)}, inert={len(source_requests)}, permitted={len(permitted)}, '
                           f'rejected={rejected}, network_failures={network_failures})') from error
    finally:
        context.close()
    return True


PLATFORM_TLS_CONTROL_URL = 'https://job-boards.greenhouse.io/figma/jobs/5426468004?gh_jid=5426468004'


def configured_https_proxy():
    try:
        proxy = urlsplit(getproxies().get('https', ''))
        port = proxy.port
    except ValueError:
        raise RuntimeError('Invalid HTTPS proxy configuration') from None
    if (proxy.scheme != 'http' or not proxy.hostname or port == 0
            or proxy.username is not None or proxy.password is not None
            or proxy.path not in ('', '/') or proxy.query or proxy.fragment):
        raise RuntimeError('Platform TLS requires a configured credential-free HTTP proxy')
    return proxy


def cloud_chromium_options():
    """Use the platform proxy for both Chromium and Playwright's fetch transport."""
    proxy = configured_https_proxy()
    if os.environ.get('NODE_TLS_REJECT_UNAUTHORIZED') == '0':
        raise RuntimeError('Playwright TLS verification must be enabled')
    # The driver starts after this. It verifies TLS against the platform CA store.
    os.environ['NODE_EXTRA_CA_CERTS'] = SYSTEM_CA_FILE
    return {
        'headless': True,
        'args': ['--use-mock-keychain', '--password-store=basic'],
        'proxy': {'server': 'http://' + proxy.netloc, 'bypass': '127.0.0.1,localhost'},
    }


def platform_tls_positive_control(expected_url):
    """One exact HTTPS GET through the configured Cloud proxy."""
    host = HOSTS['greenhouse']
    if expected_url != PLATFORM_TLS_CONTROL_URL:
        raise RuntimeError('Unexpected platform TLS probe URL')
    proxy = configured_https_proxy()
    context = ssl.create_default_context(cafile=SYSTEM_CA_FILE)
    connection = HTTPSConnection(proxy.hostname, proxy.port or 80, timeout=20, context=context)
    try:
        connection.set_tunnel(host, 443)
        target = urlsplit(PLATFORM_TLS_CONTROL_URL)
        connection.request('GET', target.path + '?' + target.query, headers={'Host': host})
        with connection.getresponse() as response:
            if not 200 <= response.status < 300:
                raise RuntimeError(f'Platform TLS probe requires HTTP 2xx, got {response.status}')
    finally:
        connection.close()


def tls_preflight(browser):
    """Cloud only: verified public HTTPS and a native self-signed rejection."""
    expected_url = PLATFORM_TLS_CONTROL_URL
    platform_tls_positive_control(expected_url)
    context = browser.new_context(ignore_https_errors=False, service_workers='block')
    context.add_init_script(path=str(HERE / 'native_guard.js'))
    page = context.new_page()
    context.route('**/*', lambda route: guarded_tls_get(route, expected_url))
    try:
        response = page.goto(expected_url, wait_until='domcontentloaded', timeout=30000)
        if response is None or response.url != expected_url or not 200 <= response.status < 300:
            raise RuntimeError('Guarded TLS positive control requires an exact HTTP 2xx response')
    finally:
        context.close()
    native_tls_verified = native_tls_positive_control(browser, expected_url)
    with tempfile.TemporaryDirectory(prefix='unseen97-tls-') as temporary:
        folder = Path(temporary)
        subprocess.run(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '1', '-keyout', str(folder / 'key.pem'), '-out', str(folder / 'cert.pem'), '-subj', '/CN=localhost', '-addext', 'subjectAltName=DNS:localhost,IP:127.0.0.1'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        hits = []

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                hits.append(1)
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'untrusted TLS negative control')

            def log_message(self, *args):
                pass

        server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        tls.load_cert_chain(folder / 'cert.pem', folder / 'key.pem')
        server.socket = tls.wrap_socket(server.socket, server_side=True)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        context = browser.new_context(ignore_https_errors=False, service_workers='block')
        loopback = f'https://127.0.0.1:{server.server_port}/'
        native_rejected = transport_rejected = False
        try:
            try:
                context.new_page().goto(loopback, timeout=15000)
            except Exception as error:
                native_rejected = 'ERR_CERT_AUTHORITY_INVALID' in str(error) or 'ERR_CERT_INVALID' in str(error)
            try:
                context.request.get(loopback, max_redirects=0, max_retries=0, timeout=15000)
            except Exception as error:
                transport_rejected = 'self-signed certificate' in str(error).casefold()
        finally:
            context.close()
            server.shutdown()
            server.server_close()
            thread.join(timeout=3)
        if not native_rejected or not transport_rejected or hits:
            raise RuntimeError('Native or guarded transport accepted or failed to test the unknown CA')
    return {'platform_tls_verified': True, 'guarded_browser_https_load_verified': True,
            'native_browser_tls_verified': native_tls_verified, 'untrusted_loopback_tls_rejected': True}


def offline_guard_preflight(browser):
    context = browser.new_context(ignore_https_errors=False, service_workers='block')
    context.add_init_script(path=str(HERE / 'native_guard.js'))
    denied = []
    failed = []
    responses = []

    def deny(route):
        denied.append(route.request.url)
        route.abort('blockedbyclient')

    context.route('**/*', deny)
    context.on('requestfailed', lambda request: failed.append(request.url))
    context.on('response', lambda response: responses.append(response.url))
    page = context.new_page()
    try:
        page.goto('data:text/html,<form id="fixture"></form>')
        counts = page.evaluate("""() => {
            const form = document.getElementById('fixture');
            form.submit(); form.requestSubmit();
            form.dispatchEvent(new Event('submit', {bubbles:true, cancelable:true}));
            return window.__unseen97GuardSnapshot();
        }""")
        assert counts == {'submitCalls': 1, 'requestSubmitCalls': 1, 'submitEvents': 1}
        canary = 'https://example.invalid/__unseen97_offline_guard_canary'
        with page.expect_event('requestfailed', predicate=lambda request: request.url == canary, timeout=5000):
            rejected = page.evaluate('async url => {try {await fetch(url); return false;} catch(error) {return error instanceof TypeError;}}', canary)
        assert rejected and denied.count(canary) == failed.count(canary) == 1 and canary not in responses
        return {'synthetic_native_submit_guard_verified': True, 'synthetic_native_network_block_verified': True}
    finally:
        context.close()


def capture(browser, row, folder, allowlist):
    folder.mkdir(mode=0o700)
    context_id = uuid.uuid4().hex
    context = browser.new_context(viewport={'width': 1440, 'height': 1000}, ignore_https_errors=False, service_workers='block', accept_downloads=False)
    context.add_init_script(path=str(HERE / 'native_guard.js'))
    if not hasattr(context, 'route_web_socket'):
        context.close()
        raise RuntimeError('Required native WebSocket blocking unavailable')
    context.route_web_socket('**/*', lambda websocket: websocket.close(code=1008, reason='read-only capture'))
    state = {'frozen': False, 'native_offline_installed': False, 'redirect_blocked': False, 'unrouted_request': False}
    network, frames, responses, request_records = [], {}, [], {}
    issues = []
    documents = []
    allowed_pending = set()
    transport_pending = set()
    native_pending = set()

    def frame_id(frame):
        if frame not in frames:
            frames[frame] = 'F' + str(len(frames) + 1)
        return frames[frame]

    def route_request(route):
        request = route.request
        operation = None
        permitted = False
        reason = 'all_network_frozen'
        if not state['frozen']:
            permitted, operation, reason = request_policy(request.method, request.url, request.resource_type,
                                                         request.headers.get('content-type', ''), request.post_data, row, allowlist)
            if permitted and request.resource_type == 'document' and request.frame.page is not page:
                permitted, operation, reason = False, None, 'unowned_document_page'
        item = {'request_id': 'R' + str(len(network) + 1), 'url': request.url, 'method': request.method, 'resource_type': request.resource_type, 'permitted': permitted, 'reason': reason, 'operation': operation, 'failed': False, 'response_observed': False}
        try:
            item['frame_id'] = frame_id(request.frame)
        except Exception:
            item['frame_id'] = None
        request_records[request] = item
        network.append(item)
        if permitted:
            allowed_pending.add(request)
            transport_pending.add(request)
            headers = anonymous_fetch_headers(request)
            fetched = None
            try:
                # Browser routes do not re-intercept redirect hops. Fetch one
                # verified request only, and never fulfill a redirect response.
                fetched = route.fetch(headers=headers, max_redirects=0, max_retries=0, timeout=20000)
                item['transport_status'] = fetched.status
                if 300 <= fetched.status < 400:
                    location = fetched.headers.get('location')
                    destination = urljoin(request.url, location) if location else None
                    item.update(redirect_blocked=True, redirect_destination=destination,
                                redirect_destination_in_posting_scope=bool(destination and same_posting_document(destination, row)))
                    issues.append({'kind': 'redirect_not_followed', 'request_id': item['request_id']})
                    state['redirect_blocked'] |= request.resource_type == 'document' or operation is not None
                    route.abort('blockedbyresponse')
                elif fetched.url != request.url:
                    state['redirect_blocked'] = True
                    issues.append({'kind': 'transport_url_changed', 'request_id': item['request_id']})
                    route.abort('blockedbyresponse')
                else:
                    route.fulfill(response=fetched)
            except Exception as error:
                item['private_transport_error'] = str(error)
                issues.append({'kind': 'initial_transport_failed', 'request_id': item['request_id']})
                route.abort('failed')
            finally:
                transport_pending.discard(request)
                if fetched is not None:
                    fetched.dispose()
        else:
            route.abort('blockedbyclient')

    def finished(request):
        allowed_pending.discard(request)
        native_pending.discard(request)

    def failed(request):
        finished(request)
        if request not in request_records:
            reason = 'native_offline_before_route' if state['frozen'] and state['native_offline_installed'] else 'unrouted_request'
            state['unrouted_request'] |= reason == 'unrouted_request'
            item = {'request_id': 'R' + str(len(network) + 1), 'url': request.url, 'method': request.method,
                    'resource_type': request.resource_type, 'permitted': False, 'reason': reason, 'operation': None,
                    'failed': True, 'response_observed': False}
            request_records[request] = item
            network.append(item)
        request_records[request]['failed'] = True

    def response_seen(response):
        item = request_records.get(response.request)
        if item is None:
            state['unrouted_request'] = True
            issues.append({'kind': 'unrouted_native_response'})
        if item:
            item['response_observed'] = True
            item['status'] = response.status
            item['response_after_freeze'] = state['frozen']
            if item['operation']:
                try:
                    native_document = response.request.frame.evaluate_handle('document')
                except Exception:
                    native_document = None
                responses.append((response, item, native_document))

    context.route('**/*', route_request)
    context.on('request', lambda request: native_pending.add(request))
    context.on('requestfinished', finished)
    context.on('requestfailed', failed)
    context.on('response', response_seen)
    page = context.new_page()
    context.on('page', lambda popup: popup.close() if popup is not page else None)
    page.on('dialog', lambda dialog: dialog.dismiss())
    page.on('download', lambda download: download.cancel())
    navigation = None

    def stop_partial(kind):
        issues.append({'kind': kind})
        state['frozen'] = True
        closed = False
        try:
            context.close()
            closed = True
        finally:
            private_json(folder / 'network.json', network)
            support = sorted(path.name for path in folder.iterdir() if path.is_file())
            private_json(folder / 'capture.json', {'schema': 'unseen97-native-read-only-capture-2', 'row': row, 'context_id': context_id,
                         'navigation': navigation, 'issues': issues, 'partial_only': True, 'accepted_native_snapshots': False,
                         'outgoing_network_frozen': False, 'freeze_abort_mode_requested': True,
                         'initial_requests_drained': not allowed_pending and not transport_pending and not native_pending,
                         'native_offline_installed': state['native_offline_installed'], 'offline_network_canary_passed': False,
                         'context_closed': closed, 'final_posting_scope_verified': False,
                         'supporting_artifacts': support, 'application_evidence_complete': False, 'attempted_once': True})
        return {'benchmark_id': row['benchmark_id'], 'ats': row['ats'], 'rank': row['rank'], 'role': row['role'], 'folder': folder.name,
                'capture_sha256': sha((folder / 'capture.json').read_bytes()), 'artifacts': bind_artifacts(folder),
                'application_evidence_complete': False, 'has_guard_or_load_issue': True, 'fatal_guard_issue': True}

    def offline_canary():
        canary = 'https://' + HOSTS[row['ats']] + '/__unseen97_offline_' + uuid.uuid4().hex
        with page.expect_event('requestfailed', predicate=lambda request: request.url == canary, timeout=5000):
            rejected = page.evaluate('async url => { try { await fetch(url); return false; } catch (error) { return error instanceof TypeError; } }', canary)
        matches = [item for item in network if item['url'] == canary]
        if (not rejected or page.evaluate('navigator.onLine') is not False or not state['native_offline_installed']
                or allowed_pending or transport_pending or native_pending or state['unrouted_request'] or len(matches) != 1
                or any(item['permitted'] or not item['failed'] or item['response_observed'] for item in matches)):
            raise RuntimeError('native offline/abort canary failed')
        return True

    try:
        native_surface = initial_native_surface(row)
        initial = page.goto(native_surface, wait_until='domcontentloaded', timeout=30000)
        navigation = {'status': initial.status if initial else None, 'initial_native_surface_url': native_surface,
                      'published_nonembedded_suffix_equivalence_only': native_surface != row['url']}
        deadline = time.monotonic() + 12
        while time.monotonic() < deadline:
            if page.locator('form input:not([type="hidden"]), form select, form textarea, [role="combobox"]').count():
                page.wait_for_timeout(350)
                break
            page.wait_for_timeout(200)
    except Exception as error:
        issues.append({'kind': 'load_error', 'private_error': str(error)})
    state['frozen'] = True
    deadline = time.monotonic() + 3
    while (allowed_pending or transport_pending or native_pending) and time.monotonic() < deadline:
        page.wait_for_timeout(100)
    if allowed_pending or transport_pending or native_pending:
        return stop_partial('initial_requests_not_drained')
    if state['redirect_blocked']:
        return stop_partial('posting_or_operational_redirect_blocked')
    if state['unrouted_request']:
        return stop_partial('unrouted_native_request_observed')
    try:
        context.set_offline(True)
        state['native_offline_installed'] = True
        offline_canary()
    except Exception:
        return stop_partial('native_offline_not_proved')
    protected_frames = list(page.frames)
    if (not same_posting_document(page.url, row) or not protected_frames
            or any(not same_posting_document(frame.url, row) for frame in protected_frames)):
        return stop_partial('final_page_or_frame_outside_fixed_posting_scope')
    frame_ids = {frame: frame_id(frame) for frame in protected_frames}
    snapshot_js = (HERE / 'native_snapshot.js').read_text()
    for frame in protected_frames:
        try:
            if not same_posting_document(frame.url, row):
                return stop_partial('frame_left_fixed_posting_scope_before_snapshot')
            document = frame.evaluate_handle('document')
            document_url = frame.evaluate('d => d === document ? d.URL : null', document)
            if not same_posting_document(document_url, row):
                return stop_partial('native_document_outside_fixed_posting_scope_before_snapshot')
            data = frame.evaluate(snapshot_js, document)
            if not same_posting_document(data['document_url'], row) or not same_posting_document(frame.url, row):
                return stop_partial('snapshot_document_outside_fixed_posting_scope')
            native_id = uuid.uuid4().hex
            data.update(context_id=context_id, frame_id=frame_ids[frame], native_document_id=native_id,
                        parent_frame_id=frame_ids.get(frame.parent_frame), native_document_same_before=True)
            private_json(folder / (frame_ids[frame] + '.json'), data)
            documents.append((frame, document, native_id, data))
        except Exception as error:
            issues.append({'kind': 'frame_unreadable_or_replaced', 'frame_id': frame_ids[frame], 'private_error': str(error)})
    for index, (response, item, response_document) in enumerate(responses, 1):
        try:
            same = response_document is not None and response.request.frame.evaluate('d => d === document', response_document) is True
            capture_document_id = next((native_id for frame, _, native_id, _ in documents if frame is response.request.frame), None)
            private_json(folder / f'bootstrap-{index}.json', {'request': item, 'context_id': context_id, 'native_document_id': capture_document_id, 'response_document_matches_final_native_document': same, 'body': response.json()})
            if not same:
                issues.append({'kind': 'bootstrap_response_document_unknown', 'request_id': item['request_id']})
        except Exception as error:
            issues.append({'kind': 'bootstrap_body_unreadable', 'private_error': str(error)})
    try:
        page.screenshot(path=str(folder / 'page.png'), full_page=True, timeout=20000)
    except Exception as error:
        issues.append({'kind': 'screenshot_unavailable', 'private_error': str(error)})
    offline_canary_passed = False
    try:
        offline_canary_passed = offline_canary()
    except Exception as error:
        issues.append({'kind': 'offline_canary_failed', 'private_error': str(error)})
    document_proofs = []
    for frame, document, native_id, data in documents:
        try:
            same = frame.evaluate('d => d === document', document) is True
            counts = frame.evaluate('() => window.__unseen97GuardSnapshot?.()')
            final_revision = frame.evaluate('() => window.__unseen97DOMRevision?.()')
            if (not same or counts != {'submitCalls': 0, 'requestSubmitCalls': 0, 'submitEvents': 0}
                    or not same_posting_document(frame.url, row) or not same_posting_document(frame.evaluate('document.URL'), row)):
                raise RuntimeError('native document changed or submission attempt observed')
            document_proofs.append({'frame_id': frame_ids[frame], 'native_document_id': native_id, 'same_native_document': True, 'submission_counters': counts,
                                    'snapshot_dom_revision': data['dom_revision_at_snapshot'], 'final_dom_revision': final_revision})
            if final_revision != data['dom_revision_at_snapshot']:
                issues.append({'kind': 'dom_changed_during_capture', 'frame_id': frame_ids[frame]})
        except Exception as error:
            issues.append({'kind': 'final_native_guard_failed', 'frame_id': frame_ids[frame], 'native_document_id': native_id, 'private_error': str(error)})
    if set(page.frames) != set(protected_frames):
        issues.append({'kind': 'frame_set_changed'})
    final_scope = (same_posting_document(page.url, row) and set(page.frames) == set(protected_frames)
                   and all(same_posting_document(frame.url, row) for frame in page.frames))
    if not final_scope:
        return stop_partial('final_posting_scope_changed_during_capture')
    body = '\n'.join(data['body_text'] for _, _, _, data in documents)
    controls = [control for _, _, _, data in documents for control in data['controls']]
    indicators = []
    if re.search(r'captcha|verify (?:that )?you are human|checking your browser|access denied', body, re.I):
        indicators.append('challenge_or_access_gate')
    if any(control['attributes'].get('type') == 'password' for control in controls):
        indicators.append('account_gate')
    if re.search(r'no longer accepting applications|job (?:is )?no longer available|position (?:has been )?filled|job not found', body, re.I):
        indicators.append('closed_or_missing')
    if not any(control['tag'] in ('input', 'select', 'textarea') and control['rendered'] and control['attributes'].get('type') not in ('hidden', 'search', 'submit', 'button') for control in controls):
        indicators.append('nonapplication_or_unloaded_form')
    if any(item['method'] == 'POST' and not item['permitted'] for item in network):
        indicators.append('unproved_or_write_POST_blocked')
    freeze_proved = (offline_canary_passed and state['native_offline_installed'] and not allowed_pending
                     and not transport_pending and not native_pending and not state['unrouted_request'])
    context.close()
    private_json(folder / 'network.json', network)
    support = sorted(path.name for path in folder.iterdir() if path.is_file())
    record = {'schema': 'unseen97-native-read-only-capture-2', 'row': row, 'context_id': context_id,
              'navigation': navigation, 'frame_count': len(protected_frames), 'frames_read': len(documents),
              'native_frame_document_final_check_pass': not any(issue['kind'] in ('final_native_guard_failed', 'frame_set_changed', 'frame_unreadable_or_replaced') for issue in issues),
              'native_document_proofs': document_proofs,
              'outgoing_network_frozen': freeze_proved, 'offline_network_canary_passed': offline_canary_passed,
              'native_offline_installed': state['native_offline_installed'], 'initial_requests_drained': not allowed_pending and not transport_pending and not native_pending,
              'final_posting_scope_verified': final_scope, 'context_closed_after_capture': True,
              'supporting_artifacts': support, 'indicators': indicators, 'issues': issues,
              'application_evidence_complete': False,
              'completeness_unknowns': ['conditional_controls_not_revealed', 'unopened_or_virtualized_options', 'closed_shadow_roots'],
              'attempted_once': True}
    private_json(folder / 'capture.json', record)
    return {'benchmark_id': row['benchmark_id'], 'ats': row['ats'], 'rank': row['rank'], 'role': row['role'], 'folder': folder.name,
            'capture_sha256': sha((folder / 'capture.json').read_bytes()), 'artifacts': bind_artifacts(folder), 'application_evidence_complete': False,
            'has_guard_or_load_issue': bool(issues or indicators),
            'fatal_guard_issue': not freeze_proved or any(issue['kind'] in ('final_native_guard_failed', 'frame_unreadable_or_replaced') for issue in issues)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cohort', type=Path, required=True)
    parser.add_argument('--authorization', type=Path, required=True)
    parser.add_argument('--phase', choices=('smoke', 'full'), required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--continue-from', dest='prior', type=Path)
    args = parser.parse_args()
    assert sys.platform == 'linux', 'Only personal Codex Cloud Linux is permitted'
    assert not any(os.environ.get(name) for name in FORBIDDEN_ENV), 'Credentials/profile environment must be removed'
    assert os.environ.get('PYTHON_KEYRING_BACKEND') == 'keyring.backends.fail.Keyring'
    assert outside_git(args.out) and outside_git(args.cohort) and not args.out.exists()
    contract = json.loads((HERE / 'frozen-contract.json').read_text())
    auth = json.loads(args.authorization.read_text())
    raw = args.cohort.read_bytes()
    cohort_sha = sha(raw)
    cohort = json.loads(raw)
    assert auth['status'] == 'APPROVED_ONE_PERSONAL_CLOUD_CAPTURE_PHASE' and auth['phase'] == args.phase
    assert auth['personal_cloud_routing_verified_by_root'] is True
    assert auth['personal_cloud_environment_id'] == os.environ.get('UNSEEN97_PERSONAL_CLOUD_ENVIRONMENT_ID') and bool(auth['personal_cloud_environment_id'])
    assert auth['bundle_sha256'] == bundle_sha() and auth['cohort_sha256'] == cohort_sha
    assert auth['frozen_draw_sha256'] == contract['frozen_draw_sha256'] == cohort['frozen_draw_sha256']
    assert auth['allow_exact_proved_public_bootstrap_only'] is True and auth['freeze_all_network_after_load'] is True
    assert cohort['published_commit'] == contract['published_commit'] and len(cohort['rows']) == 393
    assert importlib.metadata.version('playwright') == '1.64.1'
    ids = set()
    ordered_rows = []
    for ats in ('greenhouse', 'lever', 'ashby'):
        rows = [row for row in cohort['rows'] if row['ats'] == ats]
        ordered_rows.extend(rows)
        assert len(rows) == contract['counts'][ats]['eligible_employers']
        for rank, row in enumerate(rows, 1):
            assert set(row) == {'benchmark_id', 'rank', 'role', 'ats', 'url'} and row['rank'] == rank
            assert row['role'] == ('primary' if rank <= contract['counts'][ats]['primary'] else 'reserve')
            assert urlsplit(row['url']).hostname == HOSTS[ats] and row['benchmark_id'] not in ids
            ids.add(row['benchmark_id'])
    assert cohort['rows'] == ordered_rows
    smoke = [row for row in cohort['rows'] if row['rank'] in (1, 2, 3)]
    assert len(smoke) == 9
    prior_attempts = []
    if args.phase == 'smoke':
        assert args.prior is None
        work = smoke
    else:
        assert args.prior is not None and outside_git(args.prior)
        prior = json.loads((args.prior / 'SUMMARY.json').read_text())
        assert prior['phase'] == 'smoke' and prior['cohort_sha256'] == cohort_sha and prior['bundle_sha256'] == bundle_sha()
        assert prior['guard_halt'] is False
        assert auth['smoke_summary_sha256'] == sha((args.prior / 'SUMMARY.json').read_bytes())
        assert auth['smoke_guard_reviewed'] is True and auth['smoke_three_ats_scope_reviewed'] is True
        verify_smoke_preflight_artifacts(args.prior, prior['preflight_artifacts'])
        prior_attempts = prior['attempts']
        assert {item['benchmark_id'] for item in prior_attempts} == {row['benchmark_id'] for row in smoke} and len(prior_attempts) == 9
        expected_smoke = {row['benchmark_id']: row for row in smoke}
        for item in prior_attempts:
            verify_smoke_artifacts(args.prior, item, expected_smoke[item['benchmark_id']])
        work = [row for row in cohort['rows'] if row['benchmark_id'] not in {item['benchmark_id'] for item in prior_attempts}]
        assert len(work) == 384
    args.out.mkdir(mode=0o700)
    allowlist = json.loads((HERE / 'bootstrap-allowlist.json').read_text())
    from playwright.sync_api import sync_playwright
    attempts = []
    guard_halt = False
    browser_options = cloud_chromium_options()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(**browser_options)
        try:
            tls = tls_preflight(browser)
            private_json(args.out / 'TLS_PREFLIGHT.json', tls)
            private_json(args.out / 'OFFLINE_GUARD_PREFLIGHT.json', offline_guard_preflight(browser))
            for row in work:
                try:
                    attempts.append(capture(browser, row, args.out / row['benchmark_id'], allowlist))
                except Exception as error:
                    folder = args.out / row['benchmark_id']
                    folder.mkdir(exist_ok=True, mode=0o700)
                    if not (folder / 'capture.json').exists():
                        private_json(folder / 'capture.json', {'row': row, 'application_evidence_complete': False, 'attempted_once': True, 'private_error': str(error)})
                    attempts.append({'benchmark_id': row['benchmark_id'], 'ats': row['ats'], 'rank': row['rank'], 'role': row['role'], 'folder': folder.name,
                                     'capture_sha256': sha((folder / 'capture.json').read_bytes()), 'artifacts': bind_artifacts(folder),
                                     'application_evidence_complete': False, 'has_guard_or_load_issue': True, 'fatal_guard_issue': True})
                finally:
                    for context in list(browser.contexts):
                        context.close()
                if attempts[-1]['fatal_guard_issue']:
                    guard_halt = True
                    break
            private_json(args.out / 'SUMMARY.json', {'phase': args.phase, 'cohort_sha256': cohort_sha, 'bundle_sha256': bundle_sha(),
                         'preflight_artifacts': bind_preflight_artifacts(args.out),
                         'prior_private_directory': str(args.prior) if args.prior else None, 'prior_attempts': prior_attempts, 'attempts': attempts,
                         'guard_halt': guard_halt, 'unattempted_count': len(work) - len(attempts),
                         'no_replacement_or_retry': True, 'prediction_key_scoring_performed': False})
        finally:
            browser.close()
    print(json.dumps({'status': 'HOLD_GUARD_FAILURE' if guard_halt else 'PRIVATE_INITIAL_EVIDENCE_RECORDED', 'phase': args.phase, 'attempted': len(attempts), 'application_evidence_incomplete': len(attempts), 'guard_or_load_issues': sum(item['has_guard_or_load_issue'] for item in attempts), 'private_output_path': str(args.out)}))


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        try:
            output = Path(sys.argv[sys.argv.index('--out') + 1])
            if output.is_dir() and outside_git(output):
                private_json(output / 'HOLD.json', {'status': 'HOLD', 'error_type': type(error).__name__, 'private_error': str(error), 'do_not_retry_or_replace': True})
        except Exception:
            pass
        print('HOLD: private capture setup/guard failed; do not retry or replace cohort', file=sys.stderr)
        raise SystemExit(1)
