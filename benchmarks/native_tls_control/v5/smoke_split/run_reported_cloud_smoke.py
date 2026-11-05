#!/usr/bin/env python3
"""Write only machine-verified smoke aggregate values into the checkout."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import tempfile

SUPPORT = Path(__file__).resolve().parent
REPORT = SUPPORT.parents[3] / 'docs/validation/UNSEEN97_SMOKE_AGGREGATE.md'
PRIVATE = Path('/tmp/unseen97-v5-private')
OUTPUT = PRIVATE / 'smoke'
WORKER_SHA = '53573c89b7425267b74c4889fafc93f51e6b546b68e7872b2210e8276c0b4ebb'
VERIFIER_SHA = '9456fd997d69a03798869a7df69abc4f0e9711a48faf3fe8f100b97f654e8dc3'
COLLECTOR_SHA = '4fff15ce59f1f4c9115a6b19ec55e959252f6d6741b71b951744e7c90175f88d'
ATS = ('greenhouse', 'lever', 'ashby')
TLS_FLAGS = ('platform_tls_verified', 'guarded_browser_https_load_verified',
             'native_browser_tls_verified', 'untrusted_loopback_tls_rejected')
OFFLINE_FLAGS = ('synthetic_native_submit_guard_verified', 'synthetic_native_network_block_verified')
STAGES = (
    'approved_carrier', 'approved_carrier_verified', 'signed_setup', 'signed_setup_verified',
    'runtime_dependencies', 'runtime_dependencies_verified', 'pinned_browser', 'pinned_browser_verified',
    'owned_nss', 'owned_nss_verified', 'managed_ca_verification', 'temporary_ca_import', 'temporary_ca_imported',
    'collector_launch', 'collector_command_launched', 'collector_command_zero', 'collector_command_nonzero',
    'temporary_ca_cleanup', 'temporary_ca_removed', 'private_aggregate', 'private_aggregate_verified',
)


class Hold(RuntimeError):
    pass


def require(condition):
    if not condition:
        raise Hold()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def outside_git(path):
    return not any((parent / '.git').exists() for parent in (path, *path.parents))


def private_path(path, *, directory=False):
    mode = path.lstat()
    expected_type = stat.S_ISDIR if directory else stat.S_ISREG
    return (expected_type(mode.st_mode) and stat.S_IMODE(mode.st_mode) == (0o700 if directory else 0o600)
            and mode.st_uid == os.geteuid() and path.resolve() == path)


def flag_text(value):
    if value is None:
        return 'unavailable'
    return str(value).lower()


class Aggregate:
    def __init__(self):
        self.status = 'running'
        self.stage = 'wire_file'
        self.wire_file_verified = False
        self.worker_exit_zero = None
        self.events = []
        self.entry = False
        self.tls = {name: False for name in TLS_FLAGS}
        self.offline = {name: False for name in OFFLINE_FLAGS}
        self.summary_started = False
        self.summary_sha = None
        self.counts = None
        self.preflight_bindings = 0
        self.attempt_bindings = 0
        self.support_file_bindings = 0
        self.native_bindings = 0
        self.guard_halt = None

    def text(self):
        events = set(self.events)
        if 'collector_command_launched' in events or self.entry:
            invocations = 1
        else:
            invocations = None if 'collector_launch' in events else 0
        attempted = sum(count for count, _ in self.counts.values()) if self.counts is not None else None
        if invocations == 0:
            attempted = 0
        rows = [
            ('Status', self.status),
            ('Last stage', self.stage),
            ('Regular private wire verified', self.wire_file_verified),
            ('Approved private carrier verified', 'approved_carrier_verified' in events),
            ('Runtime and support code digests verified', 5 if 'approved_carrier_verified' in events else 0),
            ('Signed Ubuntu setup passed', 'signed_setup_verified' in events),
            ('Runtime dependency check passed', 'runtime_dependencies_verified' in events),
            ('Qualified Chromium verified', 'pinned_browser_verified' in events),
            ('Fresh owned NSS initialized', 'owned_nss_verified' in events),
            ('Temporary CA import started', 'temporary_ca_import' in events),
            ('Temporary CA imported and verified', 'temporary_ca_imported' in events),
            ('Temporary CA cleanup started', 'temporary_ca_cleanup' in events),
            ('Temporary CA removal verified', 'temporary_ca_removed' in events),
            ('Collector launch command invocations', invocations),
            ('Collector entry observed in private output', self.entry),
            ('Collector command exited zero', (True if 'collector_command_zero' in events else
                                               False if 'collector_command_nonzero' in events else None)),
            ('Worker exit zero', self.worker_exit_zero),
            ('Expected fixed smoke attempts', 9),
            ('Attempts supported by evidence', attempted),
            ('Guard halt', self.guard_halt),
            ('Verified preflight file bindings', self.preflight_bindings),
            ('Verified attempt bindings', self.attempt_bindings),
            ('Verified attempt support-file bindings', self.support_file_bindings),
            ('Verified native attempt bindings', self.native_bindings),
            ('Verified summary SHA-256', self.summary_sha),
            ('Retained directory', str(OUTPUT) if self.entry else None),
        ]
        rows.extend((name, value) for name, value in self.tls.items())
        rows.extend((name, value) for name, value in self.offline.items())
        lines = ['# Unseen97 smoke aggregate', '']
        lines.extend(f'- {label} {flag_text(value)}' for label, value in rows)
        lines.extend(['', '| ATS | Attempted | Guard or load issues |', '| --- | ---: | ---: |'])
        for ats in ATS:
            if self.counts is not None:
                count, issues = self.counts[ats]
            else:
                count = issues = 0 if invocations == 0 else None
            lines.append(f'| {ats} | {flag_text(count)} | {flag_text(issues)} |')
        return '\n'.join(lines) + '\n'

    def start(self):
        require(REPORT.parent.is_dir() and REPORT.parent.resolve() == REPORT.parent)
        fd = os.open(REPORT, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
        with os.fdopen(fd, 'w', encoding='ascii') as output:
            output.write(self.text())

    def write(self):
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(mode='w', encoding='ascii', dir=REPORT.parent, delete=False) as output:
                temporary = Path(output.name)
                output.write(self.text())
            temporary.chmod(0o644)
            os.replace(temporary, REPORT)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    def refresh(self, progress):
        with progress.open('rb') as source:
            raw = source.read(4097)
        require(len(raw) <= 4096)
        # Ignore the incomplete last line if the worker is between writes.
        events = raw.decode('ascii').split('\n')[:-1]
        require(all(event in STAGES for event in events) and len(events) == len(set(events))
                and events[:len(self.events)] == self.events)
        if events != self.events:
            self.events = events
            self.stage = events[-1]
            self.write()


def verify_wire_file():
    descriptor = os.fstat(sys.stdin.fileno())
    require(stat.S_ISREG(descriptor.st_mode) and stat.S_IMODE(descriptor.st_mode) == 0o600
            and descriptor.st_uid == os.geteuid())
    path = Path('/proc/self/fd/0').resolve(strict=True)
    require(outside_git(path) and private_path(path) and os.lseek(sys.stdin.fileno(), 0, os.SEEK_CUR) == 0)


def require_support(name, expected):
    path = SUPPORT / name
    require(path.is_file() and not path.is_symlink() and sha(path.read_bytes()) == expected)


def provision_pinned_python(aggregate):
    environment = {**os.environ, 'PYENV_VERSION': '3.11.15'}
    interpreter = ['python3.11', '-I', '-B']
    aggregate.stage = 'qualified_python'
    aggregate.write()
    subprocess.run([*interpreter, '-c', 'import sys; sys.exit(sys.version_info[:3] != (3, 11, 15))'],
                   env=environment, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, timeout=20)
    aggregate.stage = 'pinned_playwright_package'
    aggregate.write()
    check = 'import importlib.metadata, sys; sys.exit(importlib.metadata.version("playwright") != "1.64.1")'
    probe = subprocess.run([*interpreter, '-c', check], env=environment, stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, timeout=20)
    if probe.returncode:
        subprocess.run([*interpreter, '-m', 'pip', 'install', '--disable-pip-version-check', '--no-input',
                        'playwright==1.64.1'], env=environment, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, check=True, timeout=120)
        subprocess.run([*interpreter, '-c', check], env=environment, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, check=True, timeout=20)


def supervise(aggregate):
    with tempfile.TemporaryDirectory(prefix='unseen97-report-progress-', dir='/tmp') as temporary:
        progress = Path(temporary) / 'stages'
        descriptor = os.open(progress, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        os.close(descriptor)
        environment = {**os.environ, 'UNSEEN97_REPORT_EVENTS': str(progress)}
        worker = subprocess.Popen(['/bin/bash', str(SUPPORT / 'run_cloud_smoke.sh')],
                                  stdin=sys.stdin, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                  env=environment, start_new_session=True)
        try:
            while worker.poll() is None:
                aggregate.refresh(progress)
                try:
                    worker.wait(timeout=0.25)
                except subprocess.TimeoutExpired:
                    pass
        except BaseException:
            if worker.poll() is None:
                os.killpg(worker.pid, signal.SIGINT)
                worker.wait()
            raise
        finally:
            aggregate.worker_exit_zero = worker.returncode == 0 if worker.returncode is not None else None
            aggregate.refresh(progress)


def read_private_json(path):
    require(private_path(path))
    data = path.read_bytes()
    return data, json.loads(data)


def verify_preflight(aggregate):
    if (OUTPUT / 'TLS_PREFLIGHT.json').is_file():
        _, tls = read_private_json(OUTPUT / 'TLS_PREFLIGHT.json')
        aggregate.tls = {name: tls.get(name) is True for name in TLS_FLAGS}
    if (OUTPUT / 'OFFLINE_GUARD_PREFLIGHT.json').is_file():
        _, offline = read_private_json(OUTPUT / 'OFFLINE_GUARD_PREFLIGHT.json')
        aggregate.offline = {name: offline.get(name) is True for name in OFFLINE_FLAGS}


def verify_summary(aggregate):
    if 'collector_launch' not in aggregate.events or not OUTPUT.exists():
        return
    require(private_path(PRIVATE, directory=True) and private_path(OUTPUT, directory=True))
    aggregate.entry = True
    verify_preflight(aggregate)
    if not (OUTPUT / 'SUMMARY.json').exists():
        return
    aggregate.summary_started = True
    summary_bytes, summary = read_private_json(OUTPUT / 'SUMMARY.json')
    cohort_bytes, cohort = read_private_json(PRIVATE / 'cohort.json')
    _, authorization = read_private_json(PRIVATE / 'authorization.json')
    require('approved_carrier_verified' in aggregate.events and all(aggregate.tls.values())
            and all(aggregate.offline.values()) and summary['phase'] == 'smoke'
            and summary['bundle_sha256'] == authorization['bundle_sha256']
            and summary['cohort_sha256'] == authorization['cohort_sha256'] == sha(cohort_bytes)
            and summary['prior_private_directory'] is None and summary['prior_attempts'] == []
            and summary['no_replacement_or_retry'] is True and summary['prediction_key_scoring_performed'] is False)
    collector = PRIVATE / 'capture_readonly.py'
    require(private_path(collector) and sha(collector.read_bytes()) == COLLECTOR_SHA)
    spec = importlib.util.spec_from_file_location('unseen97_approved_collector', collector)
    capture = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(capture)
    capture.verify_smoke_preflight_artifacts(OUTPUT, summary['preflight_artifacts'])
    fixed = [row for row in cohort['rows'] if row['rank'] in (1, 2, 3)]
    attempts = summary['attempts']
    halt = summary['guard_halt']
    require(len(fixed) == 9 and 0 < len(attempts) <= 9 and type(halt) is bool
            and summary['unattempted_count'] == 9 - len(attempts) and (halt or len(attempts) == 9))
    counts = {ats: [0, 0] for ats in ATS}
    support_files = 0
    native_bindings = 0
    for index, (attempt, row) in enumerate(zip(attempts, fixed)):
        require(all(attempt[key] == row[key] for key in ('benchmark_id', 'ats', 'rank', 'role'))
                and attempt['folder'] == row['benchmark_id'] and Path(attempt['folder']).name == attempt['folder']
                and attempt['application_evidence_complete'] is False
                and type(attempt['has_guard_or_load_issue']) is bool
                and attempt['fatal_guard_issue'] is (halt and index == len(attempts) - 1))
        folder = OUTPUT / attempt['folder']
        require(private_path(folder, directory=True) and capture.bind_artifacts(folder) == attempt['artifacts'])
        capture_bytes, record = read_private_json(folder / 'capture.json')
        require(record['row'] == row and record['attempted_once'] is True
                and record['application_evidence_complete'] is False and sha(capture_bytes) == attempt['capture_sha256'])
        counts[row['ats']][0] += 1
        counts[row['ats']][1] += attempt['has_guard_or_load_issue']
        support_files += len(attempt['artifacts'])
        try:
            capture.verify_smoke_artifacts(OUTPUT, attempt, row)
        except (OSError, KeyError, TypeError, ValueError, RuntimeError):
            pass
        else:
            native_bindings += 1
    aggregate.counts = counts
    aggregate.guard_halt = halt
    aggregate.preflight_bindings = len(summary['preflight_artifacts'])
    aggregate.attempt_bindings = len(attempts)
    aggregate.support_file_bindings = support_files
    aggregate.native_bindings = native_bindings
    aggregate.summary_sha = sha(summary_bytes)


def interrupted(_signum, _frame):
    raise KeyboardInterrupt()


def main():
    aggregate = Aggregate()
    aggregate.start()
    try:
        signal.signal(signal.SIGTERM, interrupted)
        verify_wire_file()
        aggregate.wire_file_verified = True
        aggregate.stage = 'pinned_reporting_support'
        aggregate.write()
        require_support('stage_split_smoke.py', VERIFIER_SHA)
        require_support('run_cloud_smoke.sh', WORKER_SHA)
        provision_pinned_python(aggregate)
        supervise(aggregate)
    except (Exception, KeyboardInterrupt):
        pass
    finally:
        aggregate.status = 'hold'
        try:
            verify_summary(aggregate)
            if (aggregate.worker_exit_zero is True and aggregate.summary_sha is not None
                    and 'temporary_ca_removed' in aggregate.events and 'private_aggregate_verified' in aggregate.events):
                if aggregate.guard_halt:
                    aggregate.status = 'guard_halt'
                elif aggregate.native_bindings == 9:
                    aggregate.status = 'private_initial_evidence_recorded'
                else:
                    aggregate.stage = 'native_support_binding'
        except (Exception, KeyboardInterrupt):
            if aggregate.summary_started:
                aggregate.stage = 'private_summary_binding'
        finally:
            aggregate.write()
    return 0 if aggregate.status == 'private_initial_evidence_recorded' else 1


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (Exception, KeyboardInterrupt):
        raise SystemExit(1) from None
