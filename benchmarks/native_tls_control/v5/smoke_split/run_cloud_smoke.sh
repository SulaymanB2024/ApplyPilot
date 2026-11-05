#!/bin/bash
set -euo pipefail
export PYENV_VERSION=3.11.15
support_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
unset APPLYPILOT_KEYCHAIN APPLYPILOT_HOME APPLYPILOT_PROFILE CHROME_USER_DATA_DIR
unset OPENAI_API_KEY ANTHROPIC_API_KEY GOOGLE_API_KEY GEMINI_API_KEY MISTRAL_API_KEY
unset COHERE_API_KEY GROQ_API_KEY TOGETHER_API_KEY CAPSOLVER_API_KEY
report_step() { printf '%s\n' "$1" >>"$UNSEEN97_REPORT_EVENTS"; }
report_step approved_carrier
expected_chromium="$(python3.11 -I -B "$support_dir/stage_split_smoke.py")"
report_step approved_carrier_verified
report_step signed_setup

# Run signed package provisioning as a separate process before the capture launcher.
if ! /bin/bash -euo pipefail <<'SIGNED_UBUNTU_SETUP' >/dev/null 2>&1
[[ $(id -u) == 0 ]]
grep -Eq '^ID="?ubuntu"?$' /etc/os-release
suite=$(awk -F= '$1 == "VERSION_CODENAME" {gsub(/"/, "", $2); print $2}' /etc/os-release)
[[ "$suite" =~ ^[a-z]+$ ]]
case "$(/usr/bin/dpkg --print-architecture)" in
    amd64)
        archive=https://archive.ubuntu.com/ubuntu
        security=https://security.ubuntu.com/ubuntu
        ;;
    arm64)
        archive=https://ports.ubuntu.com/ubuntu-ports
        security=$archive
        ;;
    *) exit 1 ;;
esac
keyring=/usr/share/keyrings/ubuntu-archive-keyring.gpg
[[ -r "$keyring" ]]
apt_stage=$(mktemp -d /tmp/unseen97-signed-ubuntu.XXXXXXXX)
trap 'rm -rf -- "$apt_stage"' EXIT
chmod 0755 "$apt_stage"
mkdir -m 0755 "$apt_stage/lists" "$apt_stage/conf.d"
cat >"$apt_stage/sources.list" <<APT_SOURCES
deb [signed-by=$keyring] $archive $suite main universe
deb [signed-by=$keyring] $archive $suite-updates main universe
deb [signed-by=$keyring] $security $suite-security main universe
APT_SOURCES
cat >"$apt_stage/apt.conf" <<APT_SETTINGS
Dir::Etc::Parts "$apt_stage/conf.d";
Dir::Etc::Main "/dev/null";
Dir::Etc::SourceList "$apt_stage/sources.list";
Dir::Etc::SourceParts "-";
Dir::State::Lists "$apt_stage/lists";
APT::Update::Error-Mode "any";
APT::Get::AllowUnauthenticated "false";
Acquire::AllowInsecureRepositories "false";
Acquire::AllowWeakRepositories "false";
Acquire::AllowDowngradeToInsecureRepositories "false";
Acquire::https::Verify-Peer "true";
Acquire::https::Verify-Host "true";
APT_SETTINGS
export APT_CONFIG="$apt_stage/apt.conf"
/usr/bin/apt-get update
compgen -G "$apt_stage/lists/*_InRelease" >/dev/null
/usr/bin/apt-get install -y --no-install-recommends --reinstall libnss3-tools
python3.11 -I -B -m playwright install --with-deps chromium
SIGNED_UBUNTU_SETUP
then
    printf '%s\n' '{"status":"HOLD","stage":"same_task_signed_ubuntu_setup","expected_smoke_attempts":9,"retain_private_output_in_same_task":true}'
    exit 1
fi
report_step signed_setup_verified

UNSEEN97_EXPECTED_CHROMIUM="$expected_chromium" UNSEEN97_SAME_TASK_SIGNED_UBUNTU_SETUP=completed \
python3.11 -I -B - <<'RUN_SMOKE'
import importlib.metadata
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import uuid

DESTINATION = Path('/tmp/unseen97-v5-private')
OUTPUT = DESTINATION / 'smoke'
SYSTEM_CA = '/etc/ssl/certs/ca-certificates.crt'
ATS = ('greenhouse', 'lever', 'ashby')
FLAGS = {'expected_smoke_attempts': 9, 'temporary_ca_imported': False, 'temporary_ca_removed': False,
         'same_task_signed_ubuntu_setup_passed': False, 'runtime_validation_passed': False,
         'retain_private_output_in_same_task': True}


class Hold(RuntimeError):
    pass


def require(condition, reason):
    if not condition:
        raise Hold(reason)


def report_step(event):
    with open(os.environ['UNSEEN97_REPORT_EVENTS'], 'a', encoding='ascii') as progress:
        progress.write(event + '\n')


def command(*args, data=None):
    return subprocess.run(args, input=data, check=True, capture_output=True).stdout


def verify_provisioned_runtime():
    require(sys.platform == 'linux' and sys.version_info[:3] == (3, 11, 15), 'wrong Cloud Python runtime')
    require(importlib.metadata.version('playwright') == '1.64.1', 'wrong Playwright runtime')
    release = Path('/etc/os-release').read_text().splitlines()
    require('ID=ubuntu' in release or 'ID="ubuntu"' in release, 'expected signed Ubuntu setup')
    status = command('/usr/bin/dpkg-query', '-W', '-f=$' + '{Status}\n',
                     'libnss3-tools', 'openssl', 'ca-certificates').decode().splitlines()
    require(status == ['install ok installed'] * 3
            and shutil.which('certutil') == '/usr/bin/certutil'
            and shutil.which('openssl') == '/usr/bin/openssl'
            and Path(SYSTEM_CA).is_file(), 'required Ubuntu dependencies are absent')


def browser_version():
    spec = importlib.util.spec_from_file_location('unseen97_pinned_transport', DESTINATION / 'capture_readonly.py')
    capture = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(capture)
    for name in capture.FORBIDDEN_ENV:
        os.environ.pop(name, None)
    os.environ['PYTHON_KEYRING_BACKEND'] = 'keyring.backends.fail.Keyring'
    options = capture.cloud_chromium_options()
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(**options)
        try:
            return browser.version
        finally:
            browser.close()


def initialize_owned_empty_nss(version):
    home = Path.home()
    legacy = home / '.pki/nssdb'
    require(not legacy.is_symlink(), 'unexpected legacy NSS link')
    nss = legacy if int(version.split('.')[0]) < 146 or legacy.exists() else home / '.local/share/pki/nssdb'
    require(home.is_absolute() and home.resolve() == home and nss.resolve() == nss,
            'unexpected Chromium NSS directory')
    if nss.exists():
        require(nss.is_dir() and nss.stat().st_uid == os.geteuid() and nss.stat().st_mode & 0o022 == 0
                and not any(nss.iterdir()), 'Chromium NSS directory is already in use')
    else:
        nss.mkdir(mode=0o700, parents=True, exist_ok=False)
    database = 'sql:' + str(nss)
    command('/usr/bin/certutil', '-N', '-d', database, '--empty-password')
    require((nss / 'cert9.db').is_file(), 'owned NSS initialization failed')
    return database


def certificate_der(cert):
    subject = command('/usr/bin/openssl', 'x509', '-in', str(cert), '-noout', '-subject',
                      '-nameopt', 'RFC2253').decode().strip().split('=', 1)[1]
    issuer = command('/usr/bin/openssl', 'x509', '-in', str(cert), '-noout', '-issuer',
                     '-nameopt', 'RFC2253').decode().strip().split('=', 1)[1]
    constraints = command('/usr/bin/openssl', 'x509', '-in', str(cert), '-noout', '-ext', 'basicConstraints')
    require(subject == issuer and {'O=OpenAI', 'CN=egress-proxy'} <= set(subject.split(','))
            and b'CA:TRUE' in constraints, 'managed public root identity mismatch')
    command('/usr/bin/openssl', 'verify', '-check_ss_sig', '-CAfile', SYSTEM_CA, str(cert))
    return command('/usr/bin/openssl', 'x509', '-in', str(cert), '-outform', 'DER')


def remove_owned_alias(database, alias):
    tool = '/usr/bin/certutil'
    subprocess.run([tool, '-D', '-d', database, '-n', alias], capture_output=True)
    readable = subprocess.run([tool, '-L', '-d', database], capture_output=True)
    lookup = subprocess.run([tool, '-L', '-d', database, '-n', alias], capture_output=True)
    require(readable.returncode == 0 and lookup.returncode != 0, 'temporary NSS alias cleanup unverified')
    FLAGS['temporary_ca_removed'] = True


def smoke_once(database):
    public = Path(os.environ['CODEX_PROXY_CERT']).read_bytes()
    require(public.count(b'BEGIN CERTIFICATE') == 1 and b'PRIVATE KEY' not in public,
            'expected one platform-provided public certificate')
    with tempfile.TemporaryDirectory(prefix='unseen97-public-root-') as folder:
        cert = Path(folder) / 'public-root.pem'
        cert.write_bytes(public)
        expected_der = certificate_der(cert)
        alias = 'Unseen97Cloud-' + uuid.uuid4().hex
        report_step('temporary_ca_import')
        try:
            command('/usr/bin/certutil', '-A', '-d', database, '-n', alias, '-t', 'C,,', '-i', str(cert))
            exported = command('/usr/bin/certutil', '-L', '-d', database, '-n', alias, '-a')
            require(command('/usr/bin/openssl', 'x509', '-outform', 'DER', data=exported) == expected_der,
                    'NSS entry differs from the verified public root')
            FLAGS['temporary_ca_imported'] = True
            report_step('temporary_ca_imported')
            report_step('collector_launch')
            with subprocess.Popen(['/bin/bash', str(DESTINATION / 'run_phase.sh'), 'smoke'],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as child:
                report_step('collector_command_launched')
                returncode = child.wait()
            report_step('collector_command_zero' if returncode == 0 else 'collector_command_nonzero')
        finally:
            try:
                report_step('temporary_ca_cleanup')
            finally:
                remove_owned_alias(database, alias)
            report_step('temporary_ca_removed')
    require(returncode == 0, 'smoke launcher stopped, preserve private state')


def aggregate():
    tls = json.loads((OUTPUT / 'TLS_PREFLIGHT.json').read_bytes())
    offline = json.loads((OUTPUT / 'OFFLINE_GUARD_PREFLIGHT.json').read_bytes())
    require(all(tls.get(flag) is True for flag in ('platform_tls_verified', 'guarded_browser_https_load_verified',
                                                   'native_browser_tls_verified', 'untrusted_loopback_tls_rejected'))
            and offline == {'synthetic_native_submit_guard_verified': True,
                            'synthetic_native_network_block_verified': True}, 'smoke preflight evidence is incomplete')
    summary = json.loads((OUTPUT / 'SUMMARY.json').read_bytes())
    counts = {ats: {'attempted': 0, 'issues': 0} for ats in ATS}
    for attempt in summary['attempts']:
        group = counts[attempt['ats']]
        group['attempted'] += 1
        group['issues'] += int(attempt['has_guard_or_load_issue'])
    attempted = sum(group['attempted'] for group in counts.values())
    halt = summary['guard_halt']
    require(summary['phase'] == 'smoke' and summary['no_replacement_or_retry'] is True
            and summary['prediction_key_scoring_performed'] is False
            and summary['unattempted_count'] == 9 - attempted
            and all(group['attempted'] <= 3 for group in counts.values())
            and (halt is True or (halt is False and attempted == 9)), 'smoke aggregate scope mismatch')
    return {'status': 'HOLD_GUARD_FAILURE' if halt else 'PRIVATE_INITIAL_EVIDENCE_RECORDED',
            'strict_tls_verified': True, 'offline_guards_verified': True,
            'attempted': attempted, 'by_ats': counts, 'private_output_path': str(OUTPUT)}


step = 'signed_setup'
try:
    expected_version = os.environ.get('UNSEEN97_EXPECTED_CHROMIUM')
    require(os.environ.get('UNSEEN97_SAME_TASK_SIGNED_UBUNTU_SETUP') == 'completed'
            and expected_version == '156.0.8078.4', 'same-task signed setup is required')
    FLAGS['same_task_signed_ubuntu_setup_passed'] = True
    report_step('runtime_dependencies')
    verify_provisioned_runtime()
    report_step('runtime_dependencies_verified')
    step = 'pinned_browser'
    report_step('pinned_browser')
    actual_version = browser_version()
    require(actual_version == expected_version, 'Chromium version differs from qualified Cloud runtime')
    FLAGS['runtime_validation_passed'] = True
    report_step('pinned_browser_verified')
    step = 'owned_nss'
    report_step('owned_nss')
    database = initialize_owned_empty_nss(actual_version)
    report_step('owned_nss_verified')
    step = 'strict_smoke_and_cleanup'
    report_step('managed_ca_verification')
    smoke_once(database)
    step = 'private_aggregate'
    report_step('private_aggregate')
    aggregate()
    report_step('private_aggregate_verified')
except Hold as error:
    print(json.dumps({**FLAGS, 'status': 'HOLD', 'stage': step, 'reason': str(error)}))
    raise SystemExit(1) from None
except (Exception, KeyboardInterrupt):
    print(json.dumps({**FLAGS, 'status': 'HOLD', 'stage': step}))
    raise SystemExit(1) from None
RUN_SMOKE
