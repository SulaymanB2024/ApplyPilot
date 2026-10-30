# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Fully adjudicated keying (review session's fallback): two independent keys, one adjudicator.

Every row of a part is keyed by two independent LLM keyers from the captures, rules v4 + v4a and the
profile. Rows where `audit_keys.agrees` says they match are settled; every other row goes to an
adjudicator who sees both answers unlabelled. No deterministic shortcut.

    adjudicated.py packets <captures.json> <out-dir> [--chunk 120]
        Writes packet_<n>.json files covering every row (for the keyers).
    adjudicated.py cases <captures.json> <key1-dir> <key2-dir> <out-dir>
        Reads out_<n>.json from both keyers and writes adjudication.json (disagreements only, A/B in
        seeded random order) and cases_private.json.
    adjudicated.py settle <captures.json> <key1-dir> <out-dir> <expectations.py>
        Writes the settled key: agreed rows from key 1, adjudicated rows from the verdicts, with v4b
        unscorable marks for rows whose choice control had no captured options and whose rule fell to
        its "otherwise".
"""
from __future__ import annotations

import hashlib
import json
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import audit_keys  # noqa: E402
import rules_keyer as rk  # noqa: E402


def rows_of(captures: dict) -> dict[tuple[str, str], list[dict]]:
    rows: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for posting in captures["postings"]:
        for field in posting["fields"]:
            rows[(posting["benchmark_id"], rk.normalize_question(field.get("section_heading") or field.get("label") or ""))].append(field)
    return rows


def packets(captures_path: Path, out: Path, chunk: int = 120) -> None:
    captures = json.loads(captures_path.read_text())
    option_sets = captures.get("option_sets") or {}
    out.mkdir(parents=True, exist_ok=True)
    groups, current, size = [], [], 0
    for posting in captures["postings"]:
        n = len({rk.normalize_question(f.get("section_heading") or f.get("label") or "") for f in posting["fields"]})
        if current and size + n > chunk:
            groups.append(current)
            current, size = [], 0
        current.append(posting)
        size += n
    if current:
        groups.append(current)
    for number, group in enumerate(groups, 1):
        table, items = {}, []
        for posting in group:
            controls = []
            for field in posting["fields"]:
                options = option_sets.get(field.get("options_ref") or "") or []
                if len(options) > 12:
                    name = "opts-" + hashlib.sha256(json.dumps(options).encode()).hexdigest()[:8]
                    table[name], options = options, f'see option_tables["{name}"]'
                controls.append({"row_question": rk.normalize_question(field.get("section_heading") or field.get("label") or ""),
                                 "control_type": field["control_type"], "label": field.get("label", ""),
                                 "section_heading": field.get("section_heading", ""), "required": field.get("required"),
                                 "group_required": field.get("group_required"), "options": options, "to_key": True})
            items.append({"benchmark_id": posting["benchmark_id"], "ats": posting["ats"], "employer": posting.get("employer"),
                          "title": posting.get("title"), "location": posting.get("location"), "controls_in_page_order": controls,
                          "rows_to_key": sorted({c["row_question"] for c in controls})})
        total = sum(len(i["rows_to_key"]) for i in items)
        (out / f"packet_{number}.json").write_text(json.dumps({"ats": group[0]["ats"], "rows_to_key_total": total,
                                                               "postings": items, "option_tables": table},
                                                              indent=1, ensure_ascii=False) + "\n")
        print(f"packet_{number}: {len(items)} postings, {total} rows")


def load_out(directory: Path) -> dict[tuple[str, str], dict]:
    rows = {}
    for path in sorted(directory.glob("out_*.json")):
        for item in json.loads(path.read_text())["rows"]:
            rows[(item["benchmark_id"], item["question"])] = item["row"]
    return rows


OFFICE_CHOICE = re.compile(r"\b(which|what|preferred|top|select|indicate|choose)\b.*\b(office|offices|location|locations|hub|hubs|"
                           r"cities|city|site)\b|\b(office|location) (preference|choice)", re.I)


def cases(captures_path: Path, first: Path, second: Path, out: Path) -> None:
    captures = json.loads(captures_path.read_text())
    controls = rows_of(captures)
    postings = {p["benchmark_id"]: p for p in captures["postings"]}
    a, b = load_out(first), load_out(second)
    missing = [k for k in controls if k not in a or k not in b]
    if missing:
        sys.exit(f"{len(missing)} rows missing from a key, e.g. {missing[:3]}")
    rng = random.Random(int(hashlib.sha256(captures_path.read_bytes()).hexdigest()[:16], 16))
    public, private = [], []
    for key in sorted(controls):
        agree = audit_keys.agrees(a[key], b[key])
        office = bool(OFFICE_CHOICE.search(key[1])) and not re.search(r"\b(live|reside|located|based) (in|near)\b", key[1])
        if agree and not office:  # office and location choices always go to the adjudicator (addendum C, A10)
            continue
        posting = postings[key[0]]
        pair = [("key1", a[key]), ("key2", b[key])]
        rng.shuffle(pair)
        number = len(public) + 1
        public.append({"case": number, "kind": "one answer" if agree else "two answers",
                       "benchmark_id": key[0], "question": key[1],
                       "posting": {k: posting.get(k) for k in ("ats", "employer", "title", "location")},
                       "controls": [{"control_type": f["control_type"], "label": f.get("label", ""),
                                     "section_heading": f.get("section_heading", ""), "required": f.get("required"),
                                     "group_required": f.get("group_required"),
                                     "options": (captures.get("option_sets", {}).get(f.get("options_ref") or "") or [])[:80]}
                                    for f in controls[key]],
                       "page_in_order": [[rk.normalize_question(f.get("section_heading") or f.get("label") or "")[:120],
                                          f["control_type"]] for f in posting["fields"]],
                       "A": pair[0][1], **({} if agree else {"B": pair[1][1]})})
        private.append({"case": number, "row": list(key), "kind": "one answer" if agree else "two answers",
                        "who": {"A": pair[0][0], "B": pair[1][0]}})
    out.mkdir(parents=True, exist_ok=True)
    (out / "adjudication.json").write_text(json.dumps({"cases": public}, indent=1, ensure_ascii=False) + "\n")
    (out / "cases_private.json").write_text(json.dumps(private, indent=1) + "\n")
    disputes = sum(1 for p in private if p["kind"] == "two answers")
    print(f"rows {len(controls)}; agreed {len(controls) - disputes}; disputes {disputes}; "
          f"office/location rows sent anyway {len(private) - disputes}")


def settle(captures_path: Path, first: Path, out: Path, key_path: Path) -> None:
    captures = json.loads(captures_path.read_text())
    controls = rows_of(captures)
    option_sets = captures.get("option_sets") or {}
    a = load_out(first)
    verdicts = {v["case"]: v for v in json.loads((out / "verdicts.json").read_text())["verdicts"]}
    cases_public = {c["case"]: c for c in json.loads((out / "adjudication.json").read_text())["cases"]}
    private = {p["case"]: p for p in json.loads((out / "cases_private.json").read_text())}
    settled = {k: dict(v, source="agreed") for k, v in a.items()}
    for number, item in private.items():
        verdict = verdicts[number]
        row = (cases_public[number]["A"] if verdict["verdict"] in {"A", "both"} else
               cases_public[number]["B"] if verdict["verdict"] == "B" and "B" in cases_public[number] else
               verdict["correct"])
        settled[tuple(item["row"])] = dict(row, source=f"adjudicated:{verdict['verdict']}")
    marked = 0
    for key, row in settled.items():
        choice = [f for f in controls[key] if f.get("control_type") in rk.CHOICE | {"multi-select"}]
        if choice and not any(rk.options_for(f, option_sets) for f in choice) and (
                row.get("blank") or row.get("category") == "drafted") and not row.get("by_label"):
            row["unscorable"] = "options not captured"
            marked += 1
    key_path.parent.mkdir(parents=True, exist_ok=True)
    key_path.write_text(rk.render_module(settled, f"Fully adjudicated key for {captures_path.parent.name} (rules v4 + v4a + v4b)"))
    print(f"settled {len(settled)} rows; unscorable {marked}")


if __name__ == "__main__":
    command, rest = sys.argv[1], sys.argv[2:]
    if command == "packets":
        packets(Path(rest[0]), Path(rest[1]), int(rest[3]) if len(rest) > 3 and rest[2] == "--chunk" else 120)
    elif command == "cases":
        cases(*map(Path, rest))
    elif command == "settle":
        settle(*map(Path, rest))
    else:
        sys.exit(__doc__)
