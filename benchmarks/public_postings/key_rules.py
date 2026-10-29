# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Documented answer-key rules, applied identically to the tuning, DEV and sealed keys.

A rule selects key rows by control type and label pattern in a set's captures,
never by any run's results, and rewrites only those rows of the reviewed
literal. Every other row must load back unchanged, or nothing is written.

    python benchmarks/public_postings/key_rules.py [--write] tuning dev sealed
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
SETS = {"tuning": ("captures.json", "expectations_v2.py"),
        "dev": ("dev/captures.json", "dev/expectations.py"),
        "sealed": ("sealed/captures.json", "sealed/expectations.py")}
APPLICANT = HERE / "synthetic-applicant-v2.json"

DIALING_COUNTRY = ("Phone dialing-country rows expect the full option text 'Country +code' for the profile's "
                   "country: a custom dropdown with control id 'country' under the Phone heading (Greenhouse's "
                   "dialing-code picker) lists options such as 'United States +1'.")
CALLING_CODES = {"United States": "1"}


def normalize_question(value: str) -> str:
    """The keys' own normalization (expectations_v2.normalize_question)."""
    return re.sub(r"\s+", " ", value or "").strip(" *✱:").casefold()


def dialing_country_answer(applicant: dict[str, Any]) -> str:
    country, phone = applicant["contact"]["country"], applicant["contact"]["phone"]
    code = CALLING_CODES[country]
    if not str(phone).startswith("+" + code):
        raise ValueError("the profile's phone is not in its country's calling code")
    return f"{country} +{code}"


def dialing_country_rows(captures: dict[str, Any]) -> list[tuple[str, str, str]]:
    """(benchmark id, question, label) of every captured dialing-country control."""
    rows = []
    for posting in captures["postings"]:
        for control in posting.get("controls") or posting.get("fields") or []:
            if (control.get("control_type") == "custom-dropdown" and control.get("control_id") == "country"
                    and normalize_question(control.get("section_heading") or "") == "phone"):
                rows.append((posting["benchmark_id"], "phone", normalize_question(control.get("label") or "")))
    return sorted(set(rows))


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def _load(text: str) -> dict[tuple[str, str], dict[str, Any]]:
    namespace: dict[str, Any] = {}
    exec(compile(text, "<key>", "exec"), namespace)  # noqa: S102 - the repository's own reviewed literal
    return namespace["EXPECTATIONS"]


def apply_dialing_country(text: str, rows: list[tuple[str, str, str]], answer: str) -> tuple[str, dict[str, list]]:
    """Rewrite the selected rows' answer; report what changed, already held, or has no row."""
    report: dict[str, list] = {"changed": [], "already": [], "no_row": []}
    before = _load(text)
    for benchmark_id, question, label in rows:
        override = (before.get((benchmark_id, question)) or {}).get("by_label", {}).get(label)
        if override is None:
            report["no_row"].append((benchmark_id, question, label))
            continue
        if override.get("answer") == answer and "answer_prefix" not in override:
            report["already"].append((benchmark_id, question, label))
            continue
        start = text.index(repr((benchmark_id, question)) + ": {")
        end = text.find("\n (", start + 1)
        end = len(text) if end < 0 else end
        segment, count = re.subn(r"(" + re.escape(repr(label)) + r": \{)'(?:answer|answer_prefix)': '[^']*'",
                                 lambda match: match.group(1) + repr("answer") + ": " + repr(answer),
                                 text[start:end])
        if count != 1:
            raise ValueError(f"{benchmark_id}: expected one {label!r} override in the row, found {count}")
        text = text[:start] + segment + text[end:]
        report["changed"].append((benchmark_id, question, label))
    after = _load(text)
    selected = {(benchmark_id, question): label for benchmark_id, question, label in report["changed"]}
    for row_key in before.keys() | after.keys():
        old, new = before.get(row_key), after.get(row_key)
        if row_key in selected:
            label = selected[row_key]
            want = {k: v for k, v in old["by_label"][label].items() if k != "answer_prefix"} | {"answer": answer}
            old = {**old, "by_label": {**old["by_label"], label: want}}
        if old != new:
            raise ValueError(f"row {row_key} changed outside the rule")
    return text, report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("sets", nargs="+", choices=sorted(SETS))
    parser.add_argument("--write", action="store_true", help="write the keys (default: report only)")
    args = parser.parse_args()
    answer = dialing_country_answer(json.loads(APPLICANT.read_text()))
    print("rule:", DIALING_COUNTRY)
    print("answer for the synthetic applicant:", answer)
    for name in args.sets:
        captures, key = (HERE / part for part in SETS[name])
        text = key.read_text()
        new_text, report = apply_dialing_country(text, dialing_country_rows(json.loads(captures.read_text())), answer)
        print(f"{name}: changed {len(report['changed'])}, already {len(report['already'])}, "
              f"no row {len(report['no_row'])}; key {_sha256(text)} -> {_sha256(new_text)}")
        for kind in ("changed", "already", "no_row"):
            for row in report[kind]:
                print(f"  {kind}: {row[0]} {row[1]!r} by_label {row[2]!r}")
        if args.write and new_text != text:
            key.write_text(new_text)


if __name__ == "__main__":
    main()
