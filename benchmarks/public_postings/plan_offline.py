# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Replay the reviewed public-posting captures through the planner, offline."""
from __future__ import annotations

import argparse
import json
import tempfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable

from applypilot.autofill import FieldState
from applypilot.copilot import FormAssistant, JobContext
from applypilot.copilot.service import load_profile

from benchmarks.public_postings.expectations_v2 import EXPECTATIONS, normalize_question
from benchmarks.public_postings.scoring_v2 import DECLINE_PHRASES
from benchmarks.public_postings.synthetic_documents import synthetic_documents

ROOT = Path(__file__).resolve().parents[2]
# Posting locations the live runner reads from each page (Lever's header,
# Ashby's JSON-LD); the captures predate location reading. Greenhouse boards
# publish none, so their job-country questions stay unscoped live and here.
REVIEWED_LOCATIONS = {
    "public-07": "Singapore, Singapore", "public-09": "Washington, D.C., United States",
    "public-10": "New York, NY, United States", "public-12": "London, United Kingdom",
    "public-13": "San Francisco, California, United States", "public-17": "Toronto, Ontario, Canada",
    "public-18": "San Francisco, California, United States",
}
CAPTURES = ROOT / "benchmarks/public_postings/captures.json"
PROFILE = ROOT / "benchmarks/public_postings/synthetic-applicant-v2.json"
REPORT = ROOT / "docs/validation/APPLYPILOT_PLAN_GAPS.md"


def _group_key(raw: dict[str, Any]) -> str:
    """Recreate the group identity emitted by hosted discovery."""
    if raw.get("group_id"):
        return str(raw["group_id"])
    if raw.get("control_type") in {"radio", "checkbox"} and raw.get("section_heading"):
        # Greenhouse checkboxes in the original capture predate group_id.  The
        # input name and heading together distinguish every question.
        return "capture:" + "|".join((str(raw.get("frame_index", 0)), str(raw.get("name", "")),
                                       normalize_question(str(raw["section_heading"]))))
    return ""


def build_fields(posting: dict[str, Any], option_sets: dict[str, list[str]]) -> list[FieldState]:
    """Expand a captured posting into the exact planner value objects."""
    result = []
    for raw in posting.get("fields", []):
        options = option_sets.get(str(raw.get("options_ref", "")), [])
        result.append(FieldState(
            field_id=str(raw["field_id"]), frame_url=str(raw.get("frame_url") or posting["url"]),
            selector=str(raw.get("selector", "")), tag=str(raw.get("tag", "input")),
            control_type=str(raw.get("control_type", "text")), label=str(raw.get("label", "")),
            required=bool(raw.get("required")), options=tuple(options),
            frame_index=int(raw.get("frame_index", 0)), name=str(raw.get("name", "")),
            control_id=str(raw.get("control_id", "")), placeholder=str(raw.get("placeholder", "")),
            section_heading=str(raw.get("section_heading", "")),
            option_value=str(raw.get("option_value", "")), group_id=_group_key(raw),
            group_required=bool(raw.get("required")), nearby_text=str(raw.get("nearby_text", "")),
            stable_key=str(raw.get("stable_key", "")), field_role=str(raw.get("field_role", "")),
        ))
    return result


def _matches(expected: dict[str, Any], proposals: list[Any]) -> bool:
    ready = [row for row in proposals if row.state == "ready"]
    if expected.get("blank"):
        # Reviewed optional field the applicant leaves empty: nothing written.
        return bool(proposals) and not ready
    if expected.get("decline"):
        selected = [row for row in ready if row.value is True or row.control_type not in {"radio", "checkbox"}]
        if len(selected) != 1:
            return False
        row = selected[0]
        chosen = str(row.option_label if row.control_type in {"radio", "checkbox"} else row.value).strip().casefold()
        return any(chosen == phrase.casefold() for phrase in DECLINE_PHRASES)
    answer = expected.get("answer")
    if "answer_prefix" in expected:
        return len(ready) == 1 and str(ready[0].value or "").startswith(expected["answer_prefix"])
    if "members" in expected:
        states = {normalize_question(row.option_label): row.value is True for row in ready
                  if row.control_type in {"radio", "checkbox"}}
        return all(states.get(name) is True if state == "selected" else states.get(name) is not True
                   for name, state in expected["members"].items())
    if isinstance(answer, list) and len(proposals) > 1 and all(
            row.control_type in {"radio", "checkbox"} for row in proposals):
        selected = {str(row.option_label).strip().casefold() for row in ready if row.value is True}
        return selected == {str(value).strip().casefold() for value in answer}
    if not isinstance(answer, list):
        scalar = [row for row in proposals if row.control_type not in {"radio", "checkbox"}]
        if scalar:
            proposals = scalar
            ready = [row for row in proposals if row.state == "ready"]
    if len(proposals) != 1 or len(ready) != 1:
        return False
    actual = ready[0].value
    if ready[0].control_type == "file":
        actual = Path(str(actual)).name
    if isinstance(answer, list):
        if isinstance(actual, list):
            return {str(v).casefold() for v in actual} == {str(v).casefold() for v in answer}
        # A list for a single text or choice field lists acceptable answers.
        return str(actual).strip().casefold() in {str(v).strip().casefold() for v in answer}
    return str(actual).strip().casefold() == str(answer).strip().casefold()


def measure(posting_ids: Iterable[str] | None = None) -> dict[str, Any]:
    """Return expected-answer gaps and contradictions without browser access."""
    capture = json.loads(CAPTURES.read_text())
    profile = load_profile(json.loads(PROFILE.read_text()))
    wanted = set(posting_ids or ())
    gaps, wrong = [], []
    # The same fictional documents the guarded hosted run uploads.
    documents = synthetic_documents(Path(tempfile.mkdtemp(prefix="applypilot-plan-offline-")))
    for posting in capture["postings"]:
        benchmark_id = posting["benchmark_id"]
        if wanted and benchmark_id not in wanted:
            continue
        fields = build_fields(posting, capture["option_sets"])
        plan = FormAssistant().plan(fields, profile, JobContext(
            posting["url"], posting["employer"], posting["title"],
            location=posting.get("location") or REVIEWED_LOCATIONS.get(benchmark_id),
        ), documents=documents)
        # Key proposals exactly as scoring_v2 keys controls: the field's own
        # section heading, else its label (not the planner's display label).
        by_question: dict[str, list[tuple[FieldState, Any]]] = defaultdict(list)
        for field, proposal in zip(fields, plan.fields):
            by_question[normalize_question(field.section_heading or field.label)].append((field, proposal))
        checks = []
        for (item_id, question), expectation in EXPECTATIONS.items():
            if item_id != benchmark_id or expectation.get("category") != "expected":
                continue
            pairs = by_question.get(question, [])
            # A per-label override (e.g. a dialling-country combobox under a
            # Phone heading) is checked separately, exactly as scoring_v2 does.
            overrides = expectation.get("by_label", {})
            base = [proposal for field, proposal in pairs if normalize_question(field.label) not in overrides]
            checks.append((question, expectation, base))
            for label, override in overrides.items():
                sub = [proposal for field, proposal in pairs if normalize_question(field.label) == label]
                if sub and override.get("category") == "expected":
                    checks.append((f"{question} :: {label}", override, sub))
        for question, expectation, proposals in checks:
            if _matches(expectation, proposals):
                continue
            ready = [row for row in proposals if row.state == "ready"]
            reason = "; ".join(sorted({row.reason for row in proposals if row.state != "ready"})) or "question not captured/planned"
            row = {"posting": benchmark_id, "ats": posting["ats"], "question": question,
                   "expected": "(blank)" if expectation.get("blank") else
                   expectation.get("answer", expectation.get("answer_prefix", "decline")), "reason": reason,
                   "planned": [item.value for item in ready]}
            gaps.append(row)
            if ready:
                wrong.append(row)
    return {"gaps": gaps, "wrong": wrong}


def render(result: dict[str, Any]) -> str:
    gaps, wrong = result["gaps"], result["wrong"]
    lines = ["<!-- SPDX-License-Identifier: AGPL-3.0-only -->", "# ApplyPilot offline plan gaps", "",
             "This report replays the committed captures only. It performs no browser or network operations.", "",
             "## Before and after", "",
             "| Replay | Expected-question gaps | Wrong ready plans |", "| --- | ---: | ---: |",
             "| Initial FX6 replay (before planner fixes) | 116 | 18 |",
             "| After FX6 | 97 | 1 |",
             "| Replay keyed like scoring_v2, documents, wording fixes | 62 | 0 |",
             "| Standing answers for consents and essays | 67 | 0 |",
             f"| Current (reviewed blanks, posting locations, location question) | {len(gaps)} | {len(wrong)} |", "",
             f"**Current: {len(gaps)} expected questions remain gaps; {len(wrong)} are wrong ready plans.** "
             "Greenhouse comboboxes (async_options) are only measurable live: the capture never opened them.", "",
             "## Gap counts by ATS", "", "| ATS | Gaps |", "| --- | ---: |"]
    for ats, count in sorted(Counter(row["ats"] for row in gaps).items()):
        lines.append(f"| {ats} | {count} |")
    lines += ["", "## Gaps grouped by plan reason", ""]
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in gaps:
        grouped[row["reason"]].append(row)
    for reason, rows in sorted(grouped.items(), key=lambda item: (-len(item[1]), item[0])):
        lines += [f"### {reason} ({len(rows)})", ""]
        lines.extend(f"- `{row['posting']}` ({row['ats']}): {row['question']} — expected `{row['expected']}`"
                     for row in rows)
        lines.append("")
    lines += ["## Wrong ready plans", ""]
    lines.extend(f"- `{row['posting']}`: {row['question']} — expected `{row['expected']}`, planned `{row['planned']}`"
                 for row in wrong)
    if not wrong:
        lines.append("None.")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--posting", action="append", dest="postings")
    parser.add_argument("--output", type=Path, default=REPORT)
    args = parser.parse_args(argv)
    result = measure(args.postings)
    report = render(result)
    print(report, end="")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
