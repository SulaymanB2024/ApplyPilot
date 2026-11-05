#!/usr/bin/env python3
"""Recover the original approved smoke wire from indexed immutable public feeds."""

import argparse
import base64
import hashlib
import importlib.util
import json
import lzma
import os
from pathlib import Path
import re
import ssl
import stat
import struct
import sys
from urllib.request import HTTPSHandler, HTTPRedirectHandler, Request, build_opener


SUPPORT = Path(__file__).resolve().parent
INDEX_MAGIC = b'UNSEEN97-IDX\x01'
INDEX_WIDTH = 256
MAX_WIRE = 5400
MAX_FRAME = 20000
INDEX_SIZE = 1747
ROW_COUNT = 393
SOURCES = (
    ('Summer2027-Internships', '7fdf3b38055df0d5a6521dc05900e17074c98678', 13253028,
     'd55fa8000752906adc37d282235a240b476a8a7cf082527e5a40e6c197ceb041'),
    ('New-Grad-Positions', 'ef4eb867aeb4b1963534c2ff1db912ebece60af3', 13093332,
     '74fb70aa662d7eb7e45e1ad0772ea2c64b3abb234c991888affe17ce5199aba7'),
)
STAGE_SHA256 = '9456fd997d69a03798869a7df69abc4f0e9711a48faf3fe8f100b97f654e8dc3'
DRAW_SHA256 = '43548bdb79589ff85b3e69190ac496c972a8d67cef1b46aada48f0f18ba8c916'


class Hold(RuntimeError):
    """A pre-capture condition failed before any posting was attempted."""


def require(condition, reason):
    if not condition:
        raise Hold(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def load_pinned(name, path, expected):
    require(path.is_file() and not path.is_symlink() and digest(path.read_bytes()) == expected,
            'pinned_source_mismatch')
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def decode_indexed(wire, expected, data_order):
    require(bool(re.fullmatch(r'[0-9a-f]{64}', expected)), 'missing_indexed_digest')
    require(len(wire) <= MAX_WIRE and wire.endswith(b'\n'), 'indexed_wire_bounds')
    lines = wire[:-1].split(b'\n')
    chunks = []
    for number, line in enumerate(lines, 1):
        body = line[3:]
        require(line.startswith(f'{number:02d}:'.encode())
                and (len(body) == INDEX_WIDTH if number < len(lines) else 0 < len(body) <= INDEX_WIDTH),
                'indexed_wire_sequence')
        chunks.append(body)
    encoded = b''.join(chunks)
    compressed = base64.b64decode(encoded, validate=True)
    require(base64.b64encode(compressed) == encoded and digest(compressed) == expected, 'indexed_wire_digest')
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=16 << 20)
    frame = decoder.decompress(compressed, max_length=MAX_FRAME + 1)
    require(len(frame) <= MAX_FRAME and decoder.eof and not decoder.unused_data and frame.startswith(INDEX_MAGIC),
            'indexed_frame_bounds')
    offset = len(INDEX_MAGIC)
    members = {}
    for name in data_order:
        require(offset + 4 <= len(frame), 'indexed_member_header')
        size = int.from_bytes(frame[offset:offset + 4], 'big')
        offset += 4
        require(0 < size <= len(frame) - offset, 'indexed_member_bounds')
        members[name] = frame[offset:offset + size]
        offset += size
    require(offset == len(frame), 'indexed_frame_trailing_bytes')
    return members


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def read_public_feed(source):
    repo, commit, size, _ = source
    url = f'https://raw.githubusercontent.com/SimplifyJobs/{repo}/{commit}/.github/scripts/listings.json'
    context = ssl.create_default_context(cafile='/etc/ssl/certs/ca-certificates.crt')
    opener = build_opener(HTTPSHandler(context=context), NoRedirect())
    try:
        request = Request(url, headers={'Accept': 'application/json', 'Accept-Encoding': 'identity'}, method='GET')
        with opener.open(request, timeout=25) as response:
            require(response.status == 200 and response.geturl() == url, 'immutable_feed_response')
            return response.read(size + 1)
    except (OSError, ValueError):
        raise Hold('immutable_feed_transport') from None


def canonical_index(draw, feed_reader):
    values = {}
    for source in SOURCES:
        payload = feed_reader(source)
        require(len(payload) == source[2] and digest(payload) == source[3], 'immutable_feed_digest')
        for row in json.loads(payload):
            if row.get('active') is not True or row.get('is_visible') is not True:
                continue
            try:
                ats, _, url = draw.canonical_url(row['url'])
            except draw.DrawError:
                continue
            values[url] = ats
    require(len(values) == INDEX_SIZE, 'immutable_index_count')
    return [(url, values[url]) for url in sorted(values)]


def reconstruct_cohort(indexed_member, contract, auth, draw, index):
    meta_size = int.from_bytes(indexed_member[:2], 'big')
    require(0 < meta_size < len(indexed_member) and len(indexed_member) == 2 + meta_size + 2 * ROW_COUNT,
            'cohort_index_shape')
    cohort = json.loads(indexed_member[2:2 + meta_size])
    require(set(cohort) == {'frozen_draw_sha256', 'published_commit', 'schema'}, 'cohort_header_shape')
    choices = [number for number, in struct.iter_unpack('>H', indexed_member[2 + meta_size:])]
    require(len(set(choices)) == ROW_COUNT and all(number < INDEX_SIZE for number in choices), 'cohort_index_bounds')
    require(tuple(contract['ats_order']) == draw.ATS_ORDER and contract['full_fixed_cohort'] == ROW_COUNT,
            'frozen_contract_scope')
    cohort['rows'] = []
    for ats in draw.ATS_ORDER:
        counts = contract['counts'][ats]
        for rank in range(1, counts['eligible_employers'] + 1):
            require(len(cohort['rows']) < ROW_COUNT, 'frozen_contract_oversize')
            url, source_ats = index[choices[len(cohort['rows'])]]
            require(ats == source_ats, 'cohort_index_ats_mismatch')
            role = 'primary' if rank <= counts['primary'] else 'reserve'
            cohort['rows'].append({'ats': ats, 'benchmark_id': f'{draw.PREFIX[ats]}{rank:03d}',
                                   'rank': rank, 'role': role, 'url': url})
    require(len(cohort['rows']) == ROW_COUNT, 'frozen_contract_undersize')
    raw = (json.dumps(cohort, sort_keys=True, indent=2) + '\n').encode()
    require(digest(raw) == auth['cohort_sha256'], 'original_cohort_digest')
    return raw


def original_wire(wire, indexed_sha, legacy_sha, stage, draw, feed_reader):
    require(bool(re.fullmatch(r'[0-9a-f]{64}', legacy_sha)), 'missing_original_digest')
    members = decode_indexed(wire, indexed_sha, stage.DATA_ORDER)
    index = canonical_index(draw, feed_reader)
    members['cohort.json'] = reconstruct_cohort(members['cohort.json'],
                                                json.loads(members['frozen-contract.json']),
                                                json.loads(members['authorization.json']), draw, index)
    frame = stage.FRAME_MAGIC + b''.join(len(members[name]).to_bytes(4, 'big') + members[name]
                                         for name in stage.DATA_ORDER)
    compressed = lzma.compress(frame, format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64, filters=[{
        'id': lzma.FILTER_LZMA2, 'preset': 6 | lzma.PRESET_EXTREME, 'dict_size': 1 << 20, 'lc': 4, 'pb': 0,
    }])
    require(digest(compressed) == legacy_sha, 'original_carrier_digest')
    encoded = base64.b64encode(compressed)
    chunks = [encoded[pos:pos + stage.LINE_WIDTH] for pos in range(0, len(encoded), stage.LINE_WIDTH)]
    require(len(chunks) == stage.LINE_COUNT, 'original_carrier_shape')
    boundaries = (0, *stage.GROUP_ENDS)
    header = b' '.join(digest(b''.join(chunks[a:b])).encode() for a, b in zip(boundaries, boundaries[1:]))
    return header + b'\n' + b''.join(f'{number:02d}:'.encode() + chunk + b'\n'
                                     for number, chunk in enumerate(chunks, 1))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--indexed-wire', type=Path, required=True)
    parser.add_argument('--indexed-sha256', required=True)
    parser.add_argument('--legacy-wire-out', type=Path, required=True)
    parser.add_argument('--legacy-sha256', required=True)
    args = parser.parse_args()
    require(sys.platform == 'linux' and sys.version_info[:3] == (3, 11, 15), 'wrong_cloud_python')
    private_dir = args.indexed_wire.parent
    require(private_dir.is_absolute() and private_dir.resolve() == private_dir
            and private_dir == args.legacy_wire_out.parent and private_dir.parent == Path('/tmp')
            and not (private_dir / '.git').exists() and not (private_dir.parent / '.git').exists()
            and stat.S_IMODE(private_dir.stat().st_mode) == 0o700 and private_dir.stat().st_uid == os.geteuid(),
            'owned_private_directory_required')
    descriptor = os.open(args.indexed_wire, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(descriptor, 'rb') as input_file:
        mode = os.fstat(input_file.fileno())
        require(stat.S_ISREG(mode.st_mode) and stat.S_IMODE(mode.st_mode) == 0o600
                and mode.st_uid == os.geteuid() and mode.st_nlink == 1, 'owned_indexed_wire_required')
        wire = input_file.read(MAX_WIRE + 1)
    stage = load_pinned('split_smoke', SUPPORT / 'stage_split_smoke.py', STAGE_SHA256)
    draw_path = SUPPORT.parents[3] / 'benchmarks/public_postings/keyer/unseen97_draw.py'
    draw = load_pinned('frozen_draw', draw_path, DRAW_SHA256)
    recovered = original_wire(wire, args.indexed_sha256, args.legacy_sha256, stage, draw, read_public_feed)
    descriptor = os.open(args.legacy_wire_out, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(descriptor, 'wb') as output:
        output.write(recovered)
    print('indexed_expansion_ok original_wire_exact true')


if __name__ == '__main__':
    try:
        main()
    except Hold as error:
        print('indexed_expansion_hold', error, file=sys.stderr)
        raise SystemExit(1) from None
    except (Exception, KeyboardInterrupt):
        print('indexed_expansion_hold internal_failure', file=sys.stderr)
        raise SystemExit(1) from None
