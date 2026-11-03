# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Settle a part's flagged rows by two independent keys and an adjudicator, then assemble its key.

Keyer v2 keys every row the closed table decides; the rows it flags are keyed by two independent
subagents instead of by hand. Rows the two agree on are settled; the rest go to an unlabelled
adjudicator.

    flagged_settle.py cases <captures.json> <k1/out_x.json> <k2/out_x.json> <case-dir>
        Writes <case-dir>/adjudication.json (disagreements, A/B in seeded order) and cases_private.json.
    flagged_settle.py assemble <captures.json> <k1/out_x.json> <case-dir> <out-dir>
        Writes <out-dir>/expectations.py: keyer v2 rows + settled flagged rows (`source: double-keyed` or
        `adjudicated:<verdict>`), with addendum v4b's unscorable marks; copies captures.json beside it.
"""
from __future__ import annotations

import hashlib
import json
import random
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import audit_keys  # noqa: E402
import rules_keyer_v2 as rk  # noqa: E402
from adjudicated import OFFICE_CHOICE, rows_of  # noqa: E402
import re  # noqa: E402
from finalize_key import mark_unscorable  # noqa: E402


def load(path: Path) -> dict:
    return {(r["benchmark_id"], r["question"]): r["row"] for r in json.loads(path.read_text())["rows"]}


def cases(captures_path: Path, first: Path, second: Path, out: Path) -> None:
    captures = json.loads(captures_path.read_text())
    controls, postings = rows_of(captures), {p["benchmark_id"]: p for p in captures["postings"]}
    a, b = load(first), load(second)
    if set(a) != set(b):
        sys.exit(f"the two keys cover different rows ({len(set(a) ^ set(b))} differ)")
    rng = random.Random(int(hashlib.sha256(first.read_bytes()).hexdigest()[:16], 16))
    public, private = [], []
    for key in sorted(a):
        agree = audit_keys.agrees(a[key], b[key])
        office = bool(OFFICE_CHOICE.search(key[1])) and not re.search(r"\b(live|reside|located|based) (in|near)\b", key[1])
        if agree and not office:  # office and location choices always go to the adjudicator (addendum C, A10)
            continue
        posting, pair = postings[key[0]], [("k1", a[key]), ("k2", b[key])]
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
    print(f"flagged rows {len(a)}; agreed {len(a) - disputes}; disputes {disputes}; office rows sent anyway {len(public) - disputes}")


def assemble(captures_path: Path, first: Path, case_dir: Path, out: Path) -> None:
    captures = json.loads(captures_path.read_text())
    option_sets, controls = captures.get("option_sets") or {}, rows_of(captures)
    rows, flags = rk.key_captures(captures, rk.Profile.load(rk.DEFAULT_PROFILE))
    flagged = {(f["benchmark_id"], f["question"]) for f in flags}
    settled = {k: dict(v, source="double-keyed") for k, v in load(first).items()}
    if set(settled) != flagged:
        sys.exit("the settled rows don't match keyer v2's flagged rows")
    public = {c["case"]: c for c in json.loads((case_dir / "adjudication.json").read_text())["cases"]}
    verdicts = {v["case"]: v for v in json.loads((case_dir / "verdicts.json").read_text())["verdicts"]} if public else {}
    for item in json.loads((case_dir / "cases_private.json").read_text()):
        verdict = verdicts[item["case"]]
        chosen = (public[item["case"]]["A"] if verdict["verdict"] in {"A", "both"} else
                  public[item["case"]]["B"] if verdict["verdict"] == "B" and "B" in public[item["case"]] else
                  verdict["correct"])
        settled[tuple(item["row"])] = dict(chosen, source=f"adjudicated:{verdict['verdict']}")
    for key, row in list(rows.items()) + list(settled.items()):
        mark_unscorable(row, controls[key], option_sets)
    for key, row in settled.items():  # flagged rows: any choice row without options that fell to blank/drafted
        choice = [f for f in controls[key] if f.get("control_type") in rk.CHOICE | {"multi-select"}]
        if choice and not any(rk.options_for(f, option_sets) for f in choice) and (
                row.get("blank") or row.get("category") == "drafted") and "by_label" not in row:
            row["unscorable"] = "options not captured"
    rows.update(settled)
    out.mkdir(parents=True, exist_ok=True)
    (out / "expectations.py").write_text(rk.render_module(rows, f"Key for {captures_path.parent.name}: keyer v2 rows + "
                                                          "double-keyed and adjudicated flagged rows; rules v4 + v4a + v4b"))
    shutil.copyfile(captures_path, out / "captures.json")
    print(f"rows {len(rows)}; flagged settled {len(settled)}; unscorable {sum(1 for r in rows.values() if r.get('unscorable'))}")


if __name__ == "__main__":
    command, rest = sys.argv[1], [Path(a) for a in sys.argv[2:]]
    if command == "cases" and len(rest) == 4:
        cases(*rest)
    elif command == "assemble" and len(rest) == 4:
        assemble(*rest)
    else:
        sys.exit(__doc__)
