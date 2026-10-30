# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Blind accuracy measurement for the keyer's candidate key (keyer/PIN_LOG.md, "Measurement").

    measure.py compare <pool.json> <sample.json> <candidate_key.py> <independent-dir> <out-dir>
        Loads the independent keyer's out_<ats>.json files, compares each sampled row with
        audit_keys.agrees (unchanged comparator), and writes adjudication.json: every disagreeing
        row with both answers as A and B in seeded random order, no labels.
    measure.py score <sample.json> <candidate_key.py> <out-dir>
        Reads <out-dir>/verdicts.json from the adjudicator and prints the per-ATS result, split into
        deterministic and hand-keyed rows.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import random
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE.parent))
import audit_keys  # noqa: E402
from rules_keyer import normalize_question  # noqa: E402

PASS = 0.98


def load_key(path: Path) -> dict:
    spec = importlib.util.spec_from_file_location("candidate", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module.EXPECTATIONS


def strip(row: dict) -> dict:
    out = {k: v for k, v in row.items() if k not in {"source", "note"}}
    if isinstance(out.get("by_label"), dict):
        out["by_label"] = {label: strip(entry) if isinstance(entry, dict) else entry
                           for label, entry in out["by_label"].items()}
    return out


def sampled(sample_path: Path) -> dict[tuple[str, str], str]:
    sample = json.loads(sample_path.read_text())
    return {(b, q): ats for ats, rows in sample["rows"].items() for b, q in rows}


def compare(pool_path: Path, sample_path: Path, key_path: Path, indep: Path, out: Path) -> None:
    pool = json.loads(pool_path.read_text())
    postings = {p["benchmark_id"]: p for p in pool["postings"]}
    want = sampled(sample_path)
    mine = load_key(key_path)
    theirs: dict[tuple[str, str], dict] = {}
    for ats in ("greenhouse", "lever", "ashby"):
        for item in json.loads((indep / f"out_{ats}.json").read_text())["rows"]:
            theirs[(item["benchmark_id"], item["question"])] = item["row"]
    missing = [row for row in want if row not in theirs]
    extra = [row for row in theirs if row not in want]
    seed = hashlib.sha256(key_path.read_bytes()).hexdigest()[:16]
    rng = random.Random(int(seed, 16))
    cases, agree = [], Counter()
    for row_key in sorted(want):
        ats = want[row_key]
        a, b = strip(mine[row_key]), theirs.get(row_key)
        if b is not None and audit_keys.agrees(a, b):
            agree[ats] += 1
            continue
        posting = postings[row_key[0]]
        controls = []
        for field in posting["fields"]:
            if normalize_question(field.get("section_heading") or field.get("label") or "") == row_key[1]:
                controls.append({"control_type": field["control_type"], "label": field.get("label", ""),
                                 "section_heading": field.get("section_heading", ""),
                                 "required": field.get("required"), "group_required": field.get("group_required"),
                                 "options": pool["option_sets"].get(field.get("options_ref") or "") or []})
        page = [[normalize_question(f.get("section_heading") or f.get("label") or "")[:120], f["control_type"]]
                for f in posting["fields"]]
        answers = [("candidate", a), ("independent", b if b is not None else {"missing": True})]
        rng.shuffle(answers)
        cases.append({"case": len(cases) + 1, "benchmark_id": row_key[0], "question": row_key[1],
                      "posting": {k: posting.get(k) for k in ("ats", "employer", "title", "location")},
                      "controls": controls, "page_in_order": page,
                      "A": answers[0][1], "B": answers[1][1], "_who": {"A": answers[0][0], "B": answers[1][0]}})
    out.mkdir(parents=True, exist_ok=True)
    (out / "cases_private.json").write_text(json.dumps(cases, indent=1, ensure_ascii=False) + "\n")
    public = [{k: v for k, v in case.items() if k != "_who"} for case in cases]
    (out / "adjudication.json").write_text(json.dumps({"seed": seed, "cases": public}, indent=1, ensure_ascii=False) + "\n")
    rows = Counter(want.values())
    print(f"missing from independent key: {len(missing)}; extra: {len(extra)}")
    for ats in ("greenhouse", "lever", "ashby"):
        print(f"{ats}: agree {agree[ats]}/{rows[ats]}; to adjudicate {rows[ats] - agree[ats]}")


def score(sample_path: Path, key_path: Path, out: Path) -> None:
    want = sampled(sample_path)
    mine = load_key(key_path)
    cases = {c["case"]: c for c in json.loads((out / "cases_private.json").read_text())}
    verdicts = {v["case"]: v for v in json.loads((out / "verdicts.json").read_text())["verdicts"]}
    disputed = {(c["benchmark_id"], c["question"]): c for c in cases.values()}
    table: dict[str, Counter] = {}
    for row_key, ats in want.items():
        kind = "manual" if mine[row_key].get("source") == "manual" else "deterministic"
        t = table.setdefault(ats, Counter())
        t[f"{kind}_rows"] += 1
        part = "topup" if row_key[0].startswith(("s2l-", "s2a-")) else "olddev"
        t[f"{part}_rows"] += 1
        case = disputed.get(row_key)
        if case is None:
            t[f"{kind}_right"] += 1
            t[f"{part}_right"] += 1
            t["agreed"] += 1
            continue
        verdict = verdicts[case["case"]]["verdict"]
        mine_is = "A" if case["_who"]["A"] == "candidate" else "B"
        if verdict == mine_is:
            t[f"{kind}_right"] += 1
            t[f"{part}_right"] += 1
            t["adjudicated_right"] += 1
        elif verdict == "both":
            t[f"{kind}_right"] += 1
            t[f"{part}_right"] += 1
            t["both_allowed"] += 1
        else:
            t[f"{kind}_wrong"] += 1
            t["wrong"] += 1
    for ats in ("greenhouse", "lever", "ashby"):
        t = table[ats]
        rows = t["deterministic_rows"] + t["manual_rows"]
        right = t["deterministic_right"] + t["manual_right"]
        strict = right - t["both_allowed"]
        print(f"{ats}: {right}/{rows} right ({100 * right / rows:.1f}%; {'PASS' if right / rows >= PASS else 'below 98%'}); "
              f"strict, 'both allowed' counted wrong: {strict}/{rows} ({100 * strict / rows:.1f}%) | "
              f"deterministic {t['deterministic_right']}/{t['deterministic_rows']}, "
              f"hand-keyed {t['manual_right']}/{t['manual_rows']} | agreed {t['agreed']}, "
              f"adjudicated right {t['adjudicated_right']}, both allowed {t['both_allowed']}, wrong {t['wrong']} | "
              f"old DEV {t['olddev_right']}/{t['olddev_rows']}, top-up {t['topup_right']}/{t['topup_rows']}")


if __name__ == "__main__":
    command, args = sys.argv[1], [Path(a) for a in sys.argv[2:]]
    if command == "compare" and len(args) == 5:
        compare(*args)
    elif command == "score" and len(args) == 3:
        score(*args)
    else:
        sys.exit(__doc__)
