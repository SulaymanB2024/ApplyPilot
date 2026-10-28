# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Score guarded hosted-result controls with the reviewed v2 expectations."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import statistics
from typing import Any, Mapping

try:  # Supports both ``python file.py`` and package-style test imports.
    from .expectations_v2 import EXPECTATIONS, normalize_question
except ImportError:
    from expectations_v2 import EXPECTATIONS, normalize_question

CATEGORIES = ("correct", "correct_unselected", "held_for_approval", "drafted", "gated", "missed")


def _question(control: Mapping[str, Any]) -> str:
    return normalize_question(str(control.get("section_heading") or control.get("label") or ""))


def _same(actual: Any, expected: Any) -> bool:
    if actual == expected:
        return True
    if isinstance(expected, (int, float)) and not isinstance(expected, bool):
        try:
            return float(actual) == float(expected)
        except (TypeError, ValueError):
            return False
    left, right = normalize_question(str(actual)), normalize_question(str(expected))
    if left == right:
        return True
    # Hosted telephone widgets may present the same E.164 number punctuation-formatted.
    if left.startswith("+") and right.startswith("+"):
        return "".join(filter(str.isdigit, left)) == "".join(filter(str.isdigit, right))
    return False


def _readbacks(posting: Mapping[str, Any]) -> dict[str, Mapping[str, Any]]:
    rows: dict[str, Mapping[str, Any]] = {}
    for audit in posting.get("audits", []):
        identifier = audit.get("field", {}).get("field_id_sha256")
        readback = audit.get("final_readback")
        if identifier and isinstance(readback, Mapping):
            rows[str(identifier)] = readback
    return rows


def _score_control(benchmark_id: str, control: Mapping[str, Any], readback: Mapping[str, Any] | None,
                   expectations: Mapping[tuple[str, str], Mapping[str, Any]]) -> str:
    expectation = expectations.get((benchmark_id, _question(control)), {"category": "no_expectation"})
    category = expectation["category"]
    if category in {"held_for_approval", "drafted", "gated"}:
        return str(category)
    if category != "expected" or not readback or not readback.get("found"):
        return "missed"
    members = expectation.get("members")
    if isinstance(members, Mapping):
        state = members.get(normalize_question(str(control.get("label") or "")))
        if state not in {"selected", "unselected"}:
            return "missed"
        checked = readback.get("value")
        if not isinstance(checked, bool):
            checked = readback.get("checked")
        if isinstance(checked, bool) and checked == (state == "selected"):
            return "correct" if checked else "correct_unselected"
        return "missed"
    actual = readback.get("selected_label")
    if actual is None:
        actual = readback.get("value")
    answer = expectation.get("answer")
    answers = answer if isinstance(answer, list) else [answer]
    return "correct" if any(_same(actual, item) for item in answers) else "missed"


def score_results(data: Mapping[str, Any],
                  expectations: Mapping[tuple[str, str], Mapping[str, Any]] = EXPECTATIONS) -> dict[str, Any]:
    """Return per-control, per-question, category, ATS and overall v2 scores."""
    controls_out: list[dict[str, Any]] = []
    question_groups: dict[tuple[str, str], list[str]] = defaultdict(list)
    by_ats: dict[str, Counter[str]] = defaultdict(Counter)
    needs_review = 0
    timings: list[float] = []
    for posting in data.get("postings", []):
        benchmark_id, ats = str(posting["benchmark_id"]), str(posting["ats"])
        readbacks = _readbacks(posting)
        needs_review += int(posting.get("needs_review", 0))
        total_ms = posting.get("timing_ms", {}).get("total")
        if isinstance(total_ms, (int, float)):
            timings.append(float(total_ms))
        for control in posting.get("controls", []):
            identifier = str(control.get("field_id_sha256") or "")
            question = _question(control)
            # Challenge labels are deliberately hashed by the hosted runner. The
            # posting-level observed gate is therefore the only reviewable key.
            category = ("gated" if posting.get("gate") == "applicant_challenge" else
                        _score_control(benchmark_id, control, readbacks.get(identifier), expectations))
            row = {"benchmark_id": benchmark_id, "ats": ats, "question": question,
                   "field_id_sha256": identifier, "category": category}
            controls_out.append(row)
            question_groups[(benchmark_id, question)].append(category)
            by_ats[ats][category] += 1
    questions_out = []
    question_totals: Counter[str] = Counter()
    for (benchmark_id, question), categories in sorted(question_groups.items()):
        if all(category in {"correct", "correct_unselected"} for category in categories):
            category = "correct" if "correct" in categories else "correct_unselected"
        elif len(set(categories)) == 1 and categories[0] in {"held_for_approval", "drafted", "gated"}:
            category = categories[0]
        else:
            category = "missed"
        questions_out.append({"benchmark_id": benchmark_id, "question": question, "category": category,
                              "controls": len(categories)})
        question_totals[category] += 1
    totals = Counter(row["category"] for row in controls_out)
    observed = len(controls_out)
    summary = {name: totals[name] for name in CATEGORIES}
    summary.update({"observed": observed,
                    "coverage": (totals["correct"] + totals["correct_unselected"]) / observed if observed else None,
                    "needs_review": needs_review,
                    "needs_review_rate": needs_review / observed if observed else None,
                    "median_time_per_application_ms": statistics.median(timings) if timings else None})
    return {"schema_version": "applypilot.measurement-v2.1", "summary": summary,
            "by_ats": {ats: {name: counts[name] for name in CATEGORIES} | {"observed": sum(counts.values())}
                       for ats, counts in sorted(by_ats.items())},
            "question_summary": {name: question_totals[name] for name in CATEGORIES} | {"observed": len(questions_out)},
            "controls": controls_out, "questions": questions_out}


def score_file(path: Path) -> dict[str, Any]:
    return score_results(json.loads(path.read_text()))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    score = score_file(args.results)
    rendered = json.dumps(score, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered)
    print(json.dumps({key: score[key] for key in ("summary", "by_ats", "question_summary")}, indent=2))


if __name__ == "__main__":
    main()
