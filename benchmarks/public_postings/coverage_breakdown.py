# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Break a guarded public dry run down by ATS, field family and miss cause.

Reads a hosted results file (``hosted-results.synthetic.json``) and reports
every observed control that was not verified correct. Families describe what
the question asks; causes describe why the current pipeline did not fill it.
Both are heuristics over public labels only, meant for planning work, never
for scoring. The headline coverage number still comes from the runner.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
from pathlib import Path
from typing import Any

FAMILIES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("consent", re.compile(r"\b(certify|acknowledg\w*|consent|agree|privacy|arbitration|opt-in|whatsapp|text messages|confirm i have read|terms)\b", re.I)),
    ("eeo", re.compile(r"\b(gender|hispanic|latin[oa]x?|race|ethnic\w*|veteran\w*|disabilit\w*|pronouns?|sexual)\b", re.I)),
    ("work_auth", re.compile(r"\b(authori[sz]ed|sponsor\w*|visa|citizen|permanent resident|work permit|immigration)\b", re.I)),
    ("education", re.compile(r"\b(school|degree|university|gpa|graduat\w*|major|discipline)\b", re.I)),
    ("languages", re.compile(r"\blanguages?\b(?!.*programming)", re.I)),
    ("source", re.compile(r"\b(hear about|find out about|how did you (hear|find))\b", re.I)),
    ("employment_history", re.compile(r"\b(worked for|employed by|bound by|agreements? with|referred|employee or|previously)\b", re.I)),
    ("location_logistics", re.compile(r"\b(location|city|cities|country|reside|timezone|based in|in person|office|remote\w*|relocat\w*|where do you|from where)\b", re.I)),
    ("experience", re.compile(r"\b(years of|experience|programming language)\b", re.I)),
    ("contact", re.compile(r"\b(name|e-?mail|phone|linkedin|github|website|portfolio|twitter)\b", re.I)),
)
NARRATIVE = re.compile(r"^(?:please\s+)?(?:why|what|tell|describe|explain|how|share|where can|are there|if (?:yes|you)|in a few words|has someone|any additional)|additional information|cover letter|type your response", re.I)
UNRESOLVED_LABEL = re.compile(r"^(?:cards\[|sha256:)|^\s*$")


def question_text(posting: dict[str, Any], control: dict[str, Any]) -> str:
    label, heading = control.get("label") or "", control.get("section_heading") or ""
    if control["control_type"] in {"radio", "checkbox"} and heading and len(control.get("options") or []) > 1:
        return heading
    if UNRESOLVED_LABEL.search(label) and heading:
        return heading
    return label or heading


def family(posting: dict[str, Any], control: dict[str, Any]) -> str:
    if posting.get("gate"):
        return "page_gated"
    if control["control_type"] == "file":
        return "file_upload"
    text = question_text(posting, control)
    for name, pattern in FAMILIES:
        if pattern.search(text):
            if name == "location_logistics" and control["control_type"] == "custom-dropdown" and text.startswith("Country") and "Phone" in (control.get("section_heading") or ""):
                return "contact"  # Greenhouse phone dialling country.
            return name
    if control["control_type"] in {"textarea", "text", "url"} and NARRATIVE.search(text):
        return "custom_narrative"
    if control["control_type"] == "textarea":
        return "custom_narrative"
    return "custom_choice" if control["control_type"] not in {"text", "email", "tel", "url"} else "custom_text"


def mechanism(control: dict[str, Any]) -> str:
    kind, options = control["control_type"], control.get("options") or []
    if kind == "checkbox":
        return "checkbox_multi" if len(options) > 1 else "checkbox_single"
    return {
        "custom-dropdown": "combobox", "select-one": "native_select", "radio": "radio_group",
        "button-choice": "button_choice", "location-autocomplete": "location_autocomplete",
        "file": "file", "textarea": "free_text", "text": "free_text", "url": "free_text",
        "email": "free_text", "tel": "free_text",
    }.get(kind, kind)


def cause(posting: dict[str, Any], control: dict[str, Any], fam: str) -> str:
    if posting.get("gate"):
        return "page_gate_not_bypassed"
    if UNRESOLVED_LABEL.search(control.get("label") or "") and not control.get("section_heading", "").strip():
        return "label_unresolved"
    if (control.get("label") or "").startswith("cards["):
        return "label_unresolved"
    if fam == "file_upload":
        return "upload_disabled_in_dry_run"
    if fam in {"consent", "eeo"} or (fam == "work_auth" and re.search(r"citizen|permanent resident", question_text(posting, control), re.I)):
        return "policy_hold_sensitive_or_legal"
    kind = control["control_type"]
    if kind == "custom-dropdown" and not control.get("options"):
        return "combobox_options_not_enumerated"
    if kind == "location-autocomplete":
        return "async_provider_options_blocked_by_guard"
    if kind == "checkbox" and len(control.get("options") or []) > 1:
        return "multi_select_group_unsupported"
    if fam in {"custom_narrative", "custom_text"}:
        return "narrative_needs_drafted_answer"
    return "no_profile_fact_or_expectation"


def breakdown(results: dict[str, Any]) -> dict[str, Any]:
    rows = []
    for posting in results["postings"]:
        correct = {a["field"]["field_id_sha256"] for a in posting.get("audits", []) if a.get("correct")}
        for control in posting.get("controls", []):
            fam = family(posting, control)
            hit = control["field_id_sha256"] in correct
            rows.append({
                "benchmark_id": posting["benchmark_id"], "ats": posting["ats"], "family": fam,
                "mechanism": mechanism(control), "required": bool(control.get("required")),
                "question": question_text(posting, control)[:120], "correct": hit,
                "cause": None if hit else cause(posting, control, fam),
            })
    questions: dict[tuple[str, str], list[dict[str, Any]]] = collections.defaultdict(list)
    for row in rows:
        questions[(row["benchmark_id"], row["question"])].append(row)
    return {"controls": rows, "question_count": len(questions),
            "questions_fully_correct": sum(all(r["correct"] for r in group) for group in questions.values()),
            "question_rows": [{"benchmark_id": k[0], "question": k[1], "ats": v[0]["ats"], "family": v[0]["family"],
                               "controls": len(v), "correct": all(r["correct"] for r in v)} for k, v in questions.items()]}


def table(counter: collections.Counter, rows: list[str], cols: list[str], title: str) -> str:
    lines = [f"| {title} | " + " | ".join(cols) + " | Total |", "| --- | " + " | ".join("---:" for _ in cols) + " | ---: |"]
    for r in rows:
        values = [counter[(r, c)] for c in cols]
        lines.append(f"| {r} | " + " | ".join(str(v) if v else "·" for v in values) + f" | **{sum(values)}** |")
    totals = [sum(counter[(r, c)] for r in rows) for c in cols]
    lines.append("| **Total** | " + " | ".join(f"**{t}**" for t in totals) + f" | **{sum(totals)}** |")
    return "\n".join(lines)


def render(data: dict[str, Any]) -> str:
    missed = [r for r in data["controls"] if not r["correct"]]
    ats = sorted({r["ats"] for r in data["controls"]})
    fams = [f for f, _ in collections.Counter(r["family"] for r in missed).most_common()]
    causes = [c for c, _ in collections.Counter(r["cause"] for r in missed).most_common()]
    mechs = [m for m, _ in collections.Counter(r["mechanism"] for r in missed).most_common()]
    out = [
        f"Observed controls: {len(data['controls'])}; verified correct: {len(data['controls']) - len(missed)}; missed: {len(missed)}.",
        f"Questions (controls grouped by posting and question): {data['question_count']}; fully correct: {data['questions_fully_correct']}.",
        "", "### Missed controls by family and ATS", "",
        table(collections.Counter((r["family"], r["ats"]) for r in missed), fams, ats, "Family"),
        "", "### Missed controls by cause and ATS", "",
        table(collections.Counter((r["cause"], r["ats"]) for r in missed), causes, ats, "Cause"),
        "", "### Missed controls by widget and ATS", "",
        table(collections.Counter((r["mechanism"], r["ats"]) for r in missed), mechs, ats, "Widget"),
        "", "### Missed questions by family and ATS", "",
        table(collections.Counter((q["family"], q["ats"]) for q in data["question_rows"] if not q["correct"]),
              fams, ats, "Family"),
    ]
    return "\n".join(out)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("--json", type=Path, help="also write per-control rows as JSON")
    args = parser.parse_args()
    data = breakdown(json.loads(args.results.read_text()))
    if args.json:
        args.json.write_text(json.dumps(data, indent=1) + "\n")
    print(render(data))


if __name__ == "__main__":
    main()
