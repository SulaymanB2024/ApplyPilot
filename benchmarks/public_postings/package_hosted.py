# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Package complete measured evidence below the Cloud diff export budget."""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import lzma
from pathlib import Path
import tarfile
import textwrap

NAMES = (
    "hosted-results.synthetic.json",
    "hosted-approval-queue.synthetic.json",
    "hosted-screenshots.base64.json",
)
PREFIX = "docs/validation/public-postings/"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical(value: object) -> str:
    return digest(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--expected-postings", type=int, default=30)
    parser.add_argument("--custom-corpus-postings", type=int)
    parser.add_argument("--max-base64-bytes", type=int, default=800_000)
    args = parser.parse_args()
    raw = {name: (args.input_dir / name).read_bytes() for name in NAMES}
    values = {name: json.loads(data) for name, data in raw.items()}
    results, queue, images = (values[name] for name in NAMES)
    benchmark_set = results.get("benchmark_set", "tuning")
    if benchmark_set == "custom":
        if args.custom_corpus_postings is None or args.custom_corpus_postings < args.expected_postings:
            raise ValueError("custom evidence requires the exact enclosing corpus count")
        full_corpus = args.expected_postings == args.custom_corpus_postings
    else:
        if args.custom_corpus_postings is not None:
            raise ValueError("a custom corpus count only applies to private custom evidence")
        full_corpus = args.expected_postings == 30 if benchmark_set == "tuning" else True
    assert 1 <= args.expected_postings <= 100
    assert len(results["postings"]) == len(queue["jobs"]) == results["tracker_drafts"] == args.expected_postings
    assert len({row["benchmark_id"] for row in results["postings"]}) == args.expected_postings
    assert len(images["screenshots"]) <= 1, "retain one representative; never drop raw posting rows"
    pngs = []
    for shot in images["screenshots"]:
        data = base64.b64decode(shot["base64"], validate=True)
        assert data.startswith(b"\x89PNG\r\n\x1a\n") and digest(data) == shot["sha256"]
        pngs.append({key: shot[key] for key in ("ats", "benchmark_id", "sha256")})
        pngs[-1]["bytes"] = len(data)
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w", format=tarfile.USTAR_FORMAT) as archive:
        for name, data in raw.items():
            member = tarfile.TarInfo(PREFIX + name)
            member.size, member.mode, member.mtime = len(data), 0o644, 0
            archive.addfile(member, io.BytesIO(data))
    tar_bytes = stream.getvalue()
    compressed = lzma.compress(tar_bytes, preset=9)
    encoded = ("\n".join(textwrap.wrap(base64.b64encode(compressed).decode("ascii"), 76)) + "\n").encode()
    if len(encoded) > args.max_base64_bytes:
        raise ValueError(f"complete evidence is {len(encoded)} bytes, above export budget; no data was dropped")
    # Verify original file bytes and every JSON value before publishing a bundle.
    with tarfile.open(fileobj=io.BytesIO(lzma.decompress(compressed)), mode="r:") as archive:
        assert archive.getnames() == [PREFIX + name for name in NAMES]
        for member in archive.getmembers():
            handle = archive.extractfile(member)
            assert handle is not None
            data = handle.read()
            name = member.name.removeprefix(PREFIX)
            assert data == raw[name] and canonical(json.loads(data)) == canonical(values[name])
    identity = {key: results[key] for key in (
        "source_sha", "runtime_tree_sha256", "runner_sha256", "capture_sha256",
        "synthetic_applicant_sha256", "expectations_sha256",
    )}
    manifest = {
        "schema_version": "applypilot.hosted-evidence-transfer.v1", "identity": identity,
        "posting_count": args.expected_postings, "benchmark_set": benchmark_set,
        "full_corpus": full_corpus,
        "encoding": "base64, then xz, then uncompressed tar with three fixed JSON members",
        "bundle": {"path": "hosted-evidence.tar.xz.base64", "bytes": len(encoded),
                   "sha256": digest(encoded), "compressed_sha256": digest(compressed),
                   "tar_sha256": digest(tar_bytes)},
        "files": [{"path": PREFIX + name, "bytes": len(raw[name]), "sha256": digest(raw[name]),
                   "canonical_json_sha256": canonical(values[name])} for name in NAMES],
        "pngs": pngs, "totals": results["totals"], "by_ats": results["by_ats"],
        "safety_invariants_met": results["safety_invariants_met"],
        "target_met": results["target_90_percent_filled_correctness_met"],
        "tracker_submission_snapshots": results["tracker_submission_snapshots"],
        "submission_authorized_jobs": sum(bool(job["submission_authorized"]) for job in queue["jobs"]),
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "hosted-evidence.tar.xz.base64").write_bytes(encoded)
    (args.output_dir / "hosted-evidence.manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({"bundle_bytes": len(encoded), "compressed_sha256": digest(compressed),
                      "file_count": len(raw), "png_count": len(pngs), "roundtrip": "byte_identical"}))


if __name__ == "__main__":
    main()
