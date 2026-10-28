# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Export independently graded, synthetic-only plans for guarded live dry runs.

This exporter only plans from the retained public metadata capture.  It does
not open a browser, write a form, authorize submission, or submit anything.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import re
import subprocess
from typing import Any

from applypilot.autofill import FieldState
from applypilot.copilot import FormAssistant, JobContext
from applypilot.profile_v2 import ProfileV2
from expectations import allowed

ROOT = Path(__file__).resolve().parent
REPOSITORY = ROOT.parents[1]
EXPECTED_RUNTIME_TREE_SHA256 = "8accc1a2a0688d161a39fa2cbdb7b3195a9696826def6cef45a1bf55682b10e0"


def sha256(path: Path) -> str:
    """Return the SHA-256 digest of one retained input."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def runtime_tree_sha256() -> str:
    """Identify production Python/config bytes using the benchmark convention."""
    source = REPOSITORY / "src"
    files = sorted(path for path in source.rglob("*") if path.suffix in {".py", ".json", ".yaml"})
    manifest = [(str(path.relative_to(source)), sha256(path)) for path in files]
    encoded = json.dumps(manifest, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def expand_fields(job: dict[str, Any], option_sets: dict[str, list[str]]) -> list[FieldState]:
    """Expand capture option references exactly as the existing replay does."""
    fields = []
    for raw in job["fields"]:
        values = {key: value for key, value in raw.items() if key in FieldState.__dataclass_fields__}
        values["options"] = tuple(option_sets[raw["options_ref"]])
        fields.append(FieldState(**values))
    return fields


def source_sha() -> str:
    """Return the checked-out source commit without consulting a remote."""
    result = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=REPOSITORY, check=True, capture_output=True, text=True
    )
    return result.stdout.strip()


def safe_ats_name(value: str) -> str:
    """Make a stable filename from a capture-provided ATS family name."""
    return re.sub(r"[^a-z0-9]+", "-", value.casefold()).strip("-")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=REPOSITORY / "docs/validation/public-postings/live-plans.synthetic.json",
    )
    args = parser.parse_args()

    captures_path = ROOT / "captures.json"
    applicant_path = ROOT / "synthetic-applicant.json"
    expectations_path = ROOT / "expectations.py"
    captures = json.loads(captures_path.read_bytes())
    profile = ProfileV2.model_validate_json(applicant_path.read_text())

    runtime_hash = runtime_tree_sha256()
    if runtime_hash != EXPECTED_RUNTIME_TREE_SHA256:
        raise RuntimeError(
            f"production runtime tree changed: expected {EXPECTED_RUNTIME_TREE_SHA256}, got {runtime_hash}"
        )

    assistant = FormAssistant()
    jobs = []
    totals: Counter[str] = Counter()
    grouped: defaultdict[str, list[dict[str, Any]]] = defaultdict(list)
    for job in captures["postings"]:
        fields = expand_fields(job, captures["option_sets"])
        plan = assistant.plan(fields, profile, JobContext(job["url"], job["employer"], job["title"]))
        ready_fields = []
        for index, (field, proposal) in enumerate(zip(fields, plan.fields, strict=True)):
            if proposal.state != "ready":
                continue
            allowable = allowed(field)
            correct = proposal.value in allowable
            if not correct:
                raise RuntimeError(
                    f"refusing unapproved ready value for {job['benchmark_id']} field {index}: "
                    f"{proposal.value!r} not in {allowable!r}"
                )
            field_state = asdict(field)
            ready_fields.append(
                {
                    "captured_index": job["fields"][index].get("captured_index", index),
                    "field_state": field_state,
                    "context": {
                        "section_heading": field.section_heading,
                        "nearby_text": field.nearby_text,
                        "answer_context_key": proposal.answer_context_key,
                        "context_text": proposal.context_text,
                    },
                    "proposal": asdict(proposal),
                    "allowed_values": allowable,
                    "correct": correct,
                }
            )

        counts = {
            "observed": len(fields),
            "needs_review": sum(item.state == "needs_review" for item in plan.fields),
            "ready": len(ready_fields),
        }
        totals.update(counts)
        row = {
            "benchmark_id": job["benchmark_id"],
            "url": job["url"],
            "title": job["title"],
            "employer": job["employer"],
            "ats": job["ats"],
            "gate": job.get("gate"),
            "original_counts": counts,
            "required_unresolved": plan.to_dict()["required_unresolved"],
            "submission_authorized": False,
            "ready_fields": ready_fields,
        }
        jobs.append(row)
        grouped[job["ats"]].append(row)

    inputs = {
        "captures_sha256": sha256(captures_path),
        "synthetic_applicant_sha256": sha256(applicant_path),
        "expectations_sha256": sha256(expectations_path),
    }
    provenance = {
        "source_sha": source_sha(),
        "runtime_tree_sha256": runtime_hash,
        "inputs": inputs,
    }
    output = {
        "schema_version": "applypilot.synthetic-live-plan-export.v1",
        "synthetic_only": True,
        "boundary": "Plan export only: no browser use, hosted writes, uploads, accounts, or submissions.",
        **provenance,
        "submission_authorized": False,
        "counts": {"postings": len(jobs), **dict(totals)},
        "jobs": jobs,
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    batch_directory = args.output.parent / "live-plans"
    batch_directory.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2) + "\n")
    for ats, ats_jobs in sorted(grouped.items()):
        compact_jobs = [
            {
                key: value
                for key, value in row.items()
                if key
                in {
                    "benchmark_id",
                    "url",
                    "title",
                    "employer",
                    "ats",
                    "gate",
                    "submission_authorized",
                    "ready_fields",
                }
            }
            for row in ats_jobs
        ]
        batch = {
            "schema_version": output["schema_version"],
            "synthetic_only": True,
            **provenance,
            "submission_authorized": False,
            "ats": ats,
            "jobs": compact_jobs,
        }
        path = batch_directory / f"{safe_ats_name(ats)}.synthetic.json"
        path.write_text(json.dumps(batch, separators=(",", ":")) + "\n")

    print(json.dumps({**provenance, "counts": output["counts"], "ats_files": len(grouped)}, indent=2))


if __name__ == "__main__":
    main()
