#!/usr/bin/env python3
"""Verify and stage the private input for the single authorized personal Cloud smoke."""
import base64
import hashlib
import importlib.metadata
import json
import lzma
import os
from pathlib import Path
import re
import sys

CONTROL_REVISION = '55afc40894000e91a73b803b297149cb4e301dc4'
CHROMIUM = '156.0.8078.4'
SUPPORT = Path(__file__).resolve().parent
QUALIFIED = SUPPORT.parent
DESTINATION = Path('/tmp/unseen97-v5-private')
FRAME_MAGIC = b'UNSEEN97-DATA\x01'
DATA_ORDER = ('authorization.json', 'bootstrap-allowlist.json', 'cohort.json', 'frozen-contract.json')
CODE_SOURCES = {
    'capture_readonly.py': (QUALIFIED, '4fff15ce59f1f4c9115a6b19ec55e959252f6d6741b71b951744e7c90175f88d'),
    'bootstrap_guard.py': (QUALIFIED, 'e80707df4b99a88ef75742595f051656ee2365e063df4d3b3d3b06c652a918b1'),
    'native_guard.js': (QUALIFIED, '64e40dac807b4c31fcc53a8cd239c992683cf6739f566a76fc64b5cc07ff385d'),
    'native_snapshot.js': (SUPPORT, '0bd9d150bd938f917a2ab03087df5629c461ae2e28b16efefcdc5c7e96643381'),
    'run_phase.sh': (SUPPORT, '0bdcad787c6248d563f7a7b162af1d80dc637e3421fe89e5d95ca743fe28f258'),
}
LINE_WIDTH = 384
LINE_COUNT = 43
MAX_ENCODED = 16384
GROUP_ENDS = (12, 24, 36, 43)
MAX_MEMBER = 2000000
MAX_FRAME = len(FRAME_MAGIC) + len(DATA_ORDER) * (4 + MAX_MEMBER)
MAX_WIRE = MAX_ENCODED + LINE_COUNT * 4 + 4 * 65


class Hold(RuntimeError):
    pass


def require(condition, reason):
    if not condition:
        raise Hold(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def decode_wire(wire, approved_sha256):
    require(isinstance(approved_sha256, str) and re.fullmatch(r'[0-9a-f]{64}', approved_sha256),
            'missing approved data digest')
    require(len(wire) <= MAX_WIRE and wire.endswith(b'\n'), 'private carrier envelope mismatch')
    lines = wire[:-1].split(b'\n')
    require(len(lines) == LINE_COUNT + 1, 'private carrier line count mismatch')
    group_digests = lines[0].split(b' ')
    require(len(group_digests) == len(GROUP_ENDS)
            and all(re.fullmatch(rb'[0-9a-f]{64}', value) for value in group_digests),
            'private carrier group digest header mismatch')
    chunks = []
    for index, line in enumerate(lines[1:], start=1):
        prefix = f'{index:02d}:'.encode('ascii')
        body = line[len(prefix):]
        require(line.startswith(prefix)
                and (len(body) == LINE_WIDTH if index < LINE_COUNT else 0 < len(body) <= LINE_WIDTH),
                'private carrier line sequence or width mismatch')
        chunks.append(body)
    previous = 0
    for expected, end in zip(group_digests, GROUP_ENDS):
        group = b''.join(chunks[previous:end])
        require(digest(group).encode('ascii') == expected, 'private carrier group digest mismatch')
        previous = end
    encoded = b''.join(chunks)
    require(len(encoded) <= MAX_ENCODED and len(encoded) % 4 == 0, 'private carrier encoded length mismatch')
    compressed = base64.b64decode(encoded, validate=True)
    require(base64.b64encode(compressed) == encoded and digest(compressed) == approved_sha256,
            'private carrier whole digest mismatch')
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=16 << 20)
    frame = decoder.decompress(compressed, max_length=MAX_FRAME + 1)
    require(len(frame) <= MAX_FRAME and decoder.eof and not decoder.unused_data and frame.startswith(FRAME_MAGIC),
            'private data frame mismatch')
    offset = len(FRAME_MAGIC)
    private = {}
    for name in DATA_ORDER:
        require(offset + 4 <= len(frame), 'private data frame length missing')
        size = int.from_bytes(frame[offset:offset + 4], 'big')
        offset += 4
        require(0 < size <= MAX_MEMBER and offset + size <= len(frame), 'private data member length mismatch')
        private[name] = frame[offset:offset + size]
        offset += size
    require(offset == len(frame), 'unexpected trailing private data')
    return private


def read_pinned_code():
    code = {}
    for name, (directory, expected) in CODE_SOURCES.items():
        path = directory / name
        require(path.is_file() and not path.is_symlink(), 'reviewed support path missing')
        code[name] = path.read_bytes()
        require(digest(code[name]) == expected, 'qualified code or reviewed support digest mismatch')
    return code


def verify_approved(private, code, environment_id, qualification_task_id):
    auth = json.loads(private['authorization.json'])
    transport = auth.get('approved_transport', {})
    require(bool(environment_id) and auth.get('personal_cloud_environment_id') == environment_id
            and auth.get('personal_cloud_routing_verified_by_root') is True
            and auth.get('status') == 'APPROVED_ONE_PERSONAL_CLOUD_CAPTURE_PHASE' and auth.get('phase') == 'smoke'
            and auth.get('allow_exact_proved_public_bootstrap_only') is True
            and auth.get('freeze_all_network_after_load') is True
            and not auth.get('smoke_summary_sha256') and not auth.get('smoke_guard_reviewed')
            and not auth.get('smoke_three_ats_scope_reviewed'), 'approved single smoke scope missing')
    require(transport.get('control_commit') == CONTROL_REVISION
            and bool(qualification_task_id) and transport.get('qualification_task_id') == qualification_task_id
            and transport.get('chromium_version') == CHROMIUM
            and transport.get('owned_empty_nss_qualified_by_root') is True
            and transport.get('same_task_signed_ubuntu_setup_required') is True, 'qualified personal transport mismatch')
    runtime = {**code, 'bootstrap-allowlist.json': private['bootstrap-allowlist.json'],
               'frozen-contract.json': private['frozen-contract.json']}
    bundle = digest(b''.join(name.encode() + b'\0' + runtime[name] + b'\0' for name in sorted(runtime)))
    contract = json.loads(private['frozen-contract.json'])
    cohort = json.loads(private['cohort.json'])
    require(auth.get('bundle_sha256') == bundle and auth.get('cohort_sha256') == digest(private['cohort.json'])
            and auth.get('frozen_draw_sha256') == contract['frozen_draw_sha256'] == cohort['frozen_draw_sha256']
            and contract['published_commit'] == cohort['published_commit']
            and contract['full_fixed_cohort'] == len(cohort['rows']) == 393, 'exact frozen input binding mismatch')
    return CHROMIUM


def main():
    require(sys.platform == 'linux' and sys.version_info[:3] == (3, 11, 15), 'wrong Cloud Python runtime')
    require(importlib.metadata.version('playwright') == '1.64.1', 'wrong Playwright runtime')
    private = decode_wire(sys.stdin.buffer.read(MAX_WIRE + 1), os.environ.get('UNSEEN97_APPROVED_DATA_SHA256'))
    code = read_pinned_code()
    chromium = verify_approved(private, code, os.environ.get('UNSEEN97_PERSONAL_CLOUD_ENVIRONMENT_ID'),
                               os.environ.get('UNSEEN97_EXPECTED_QUALIFICATION_TASK'))
    require(not any((parent / '.git').exists() for parent in (DESTINATION.resolve(), *DESTINATION.resolve().parents)),
            'private staging directory would enter Git')
    DESTINATION.mkdir(mode=0o700, exist_ok=False)
    for name, data in {**code, **private}.items():
        descriptor = os.open(DESTINATION / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, 'wb') as output:
            output.write(data)
    print(chromium)


if __name__ == '__main__':
    try:
        main()
    except Hold as error:
        print(json.dumps({'status': 'HOLD', 'stage': 'approved_data_carrier', 'reason': str(error)}),
              file=sys.stderr)
        raise SystemExit(1) from None
    except (Exception, KeyboardInterrupt):
        print(json.dumps({'status': 'HOLD', 'stage': 'approved_data_carrier'}), file=sys.stderr)
        raise SystemExit(1) from None
