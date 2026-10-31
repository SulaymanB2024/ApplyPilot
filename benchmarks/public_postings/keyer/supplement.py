# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Key the rows a recapture added to a frozen part, without touching the frozen rows.

Live pages drift: a recapture can carry questions the frozen key has no row for. Those rows are keyed
the same fully adjudicated way (two independent keys, an unlabelled adjudicator, office rows always
adjudicated) into a separate supplement key; the frozen key is never edited.

    supplement.py packets <recapture.json> <frozen expectations.py> <out-dir>
        Writes packet_<ats>.json (every control of each affected posting for context; only the new rows
        to key) and captures.json (the affected postings of the recapture).
    supplement.py cases <out-dir> <key1-dir> <key2-dir>
        Writes <out-dir>/adj/adjudication.json and cases_private.json.
    supplement.py settle <out-dir> <key1-dir> <expectations.py>
        Writes the supplement key from the agreed rows and <out-dir>/adj/verdicts.json.
    supplement.py audit-packet <captures.json> <sample.json> <packet.json>
        Writes a third keyer's packet: the sampled rows (audit_keys.py sample) to key, every control as context.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import audit_keys  # noqa: E402
import rules_keyer as rk  # noqa: E402
from adjudicated import OFFICE_CHOICE, load_out, rows_of  # noqa: E402


def frozen_rows(path: Path) -> set[tuple[str, str]]:
    spec = importlib.util.spec_from_file_location("frozen_key", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return set(module.EXPECTATIONS)


def _packet(captures: dict, new: set[tuple[str, str]]) -> tuple[dict, list[dict]]:
    option_sets = captures.get("option_sets") or {}
    affected = [p for p in captures["postings"] if any(key[0] == p["benchmark_id"] for key in new)]
    table, items = {}, []
    for posting in affected:
        controls = []
        for field in posting["fields"]:
            question = rk.normalize_question(field.get("section_heading") or field.get("label") or "")
            options = option_sets.get(field.get("options_ref") or "") or []
            if len(options) > 12:
                name = "opts-" + hashlib.sha256(json.dumps(options).encode()).hexdigest()[:8]
                table[name], options = options, f'see option_tables["{name}"]'
            controls.append({"row_question": question, "control_type": field["control_type"],
                             "label": field.get("label", ""), "section_heading": field.get("section_heading", ""),
                             "required": field.get("required"), "group_required": field.get("group_required"),
                             "options": options, "to_key": (posting["benchmark_id"], question) in new})
        items.append({"benchmark_id": posting["benchmark_id"], "ats": posting["ats"], "employer": posting.get("employer"),
                      "title": posting.get("title"), "location": posting.get("location"),
                      "controls_in_page_order": controls,
                      "rows_to_key": sorted(q for pid, q in new if pid == posting["benchmark_id"])})
    ats = captures["postings"][0]["ats"]
    return {"ats": ats, "rows_to_key_total": len(new), "postings": items, "option_tables": table}, affected


def packets(recapture_path: Path, frozen_path: Path, out: Path) -> None:
    captures = json.loads(recapture_path.read_text())
    option_sets, frozen = captures.get("option_sets") or {}, frozen_rows(frozen_path)
    new = {key for key in rows_of(captures) if key not in frozen}
    packet, affected = _packet(captures, new)
    ats = packet["ats"]
    out.mkdir(parents=True, exist_ok=True)
    (out / f"packet_{ats}.json").write_text(json.dumps(packet, indent=1, ensure_ascii=False) + "\n")
    used = {o for p in affected for f in p["fields"] for o in [f.get("options_ref")] if o}
    (out / "captures.json").write_text(json.dumps({**{k: v for k, v in captures.items() if k not in {"postings", "option_sets"}},
                                                   "postings": affected,
                                                   "option_sets": {k: v for k, v in option_sets.items() if k in used},
                                                   "recapture_sha256": hashlib.sha256(recapture_path.read_bytes()).hexdigest(),
                                                   "frozen_key_sha256": hashlib.sha256(frozen_path.read_bytes()).hexdigest(),
                                                   "rows_to_key": sorted(map(list, new))},
                                                  indent=1, ensure_ascii=False) + "\n")
    print(f"{ats}: {len(affected)} postings, {len(new)} new rows")


def audit_packet(captures_path: Path, sample_path: Path, packet_path: Path) -> None:
    rows = {tuple(r) for r in json.loads(sample_path.read_text())["rows"]}
    packet, _ = _packet(json.loads(captures_path.read_text()), rows)
    packet_path.write_text(json.dumps(packet, indent=1, ensure_ascii=False) + "\n")
    print(f"{packet['ats']}: {len(packet['postings'])} postings, {len(rows)} sampled rows")


def _new_rows(out: Path) -> tuple[dict, dict[tuple[str, str], list[dict]], list[tuple[str, str]]]:
    captures = json.loads((out / "captures.json").read_text())
    return captures, rows_of(captures), [tuple(k) for k in captures["rows_to_key"]]


def cases(out: Path, first: Path, second: Path) -> None:
    captures, controls, new = _new_rows(out)
    postings = {p["benchmark_id"]: p for p in captures["postings"]}
    a, b = ({k: v for k, v in load_out(d).items() if k[0] in postings} for d in (first, second))
    if any(k not in a or k not in b for k in new) or set(a) - set(new) or set(b) - set(new):
        sys.exit("a key does not cover exactly the new rows")
    rng = random.Random(int(hashlib.sha256((out / "captures.json").read_bytes()).hexdigest()[:16], 16))
    public, private = [], []
    for key in sorted(new):
        agree = audit_keys.agrees(a[key], b[key])
        office = bool(OFFICE_CHOICE.search(key[1])) and not re.search(r"\b(live|reside|located|based) (in|near)\b", key[1])
        if agree and not office:
            continue
        pair = [("key1", a[key]), ("key2", b[key])]
        rng.shuffle(pair)
        number = len(public) + 1
        posting = postings[key[0]]
        public.append({"case": number, "kind": "one answer" if agree else "two answers", "benchmark_id": key[0],
                       "question": key[1], "posting": {k: posting.get(k) for k in ("ats", "employer", "title", "location")},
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
    (out / "adj").mkdir(parents=True, exist_ok=True)
    (out / "adj" / "adjudication.json").write_text(json.dumps({"cases": public}, indent=1, ensure_ascii=False) + "\n")
    (out / "adj" / "cases_private.json").write_text(json.dumps(private, indent=1) + "\n")
    disputes = sum(1 for p in private if p["kind"] == "two answers")
    print(f"new rows {len(new)}; agreed {len(new) - disputes}; disputes {disputes}; office rows sent anyway {len(private) - disputes}")


def settle(out: Path, first: Path, key_path: Path) -> None:
    captures, controls, new = _new_rows(out)
    option_sets = captures.get("option_sets") or {}
    a = {k: v for k, v in load_out(first).items() if k[0] in {p["benchmark_id"] for p in captures["postings"]}}
    adj = out / "adj"
    public = {c["case"]: c for c in json.loads((adj / "adjudication.json").read_text())["cases"]}
    verdicts = {v["case"]: v for v in json.loads((adj / "verdicts.json").read_text())["verdicts"]} if public else {}
    settled = {k: dict(a[k], source="agreed") for k in new}
    for item in json.loads((adj / "cases_private.json").read_text()):
        verdict, case = verdicts[item["case"]], public[item["case"]]
        row = (case["A"] if verdict["verdict"] in {"A", "both"} else
               case["B"] if verdict["verdict"] == "B" and "B" in case else verdict["correct"])
        settled[tuple(item["row"])] = dict(row, source=f"adjudicated:{verdict['verdict']}")
    for key, row in settled.items():
        choice = [f for f in controls[key] if f.get("control_type") in rk.CHOICE | {"multi-select"}]
        if choice and not any(rk.options_for(f, option_sets) for f in choice) and (
                row.get("blank") or row.get("category") == "drafted") and not row.get("by_label"):
            row["unscorable"] = "options not captured"
    key_path.parent.mkdir(parents=True, exist_ok=True)
    key_path.write_text(rk.render_module(settled, f"Supplement key: rows the recapture {captures['recapture_sha256'][:8]} added "
                                                  f"to frozen key {captures['frozen_key_sha256'][:8]} (rules v4 + v4a-v4d)"))
    print(f"settled {len(settled)} new rows; unscorable {sum(1 for r in settled.values() if r.get('unscorable'))}")


if __name__ == "__main__":
    command, rest = sys.argv[1], [Path(a) for a in sys.argv[2:]]
    if command == "packets" and len(rest) == 3:
        packets(*rest)
    elif command == "cases" and len(rest) == 3:
        cases(*rest)
    elif command == "settle" and len(rest) == 3:
        settle(*rest)
    elif command == "audit-packet" and len(rest) == 3:
        audit_packet(*rest)
    else:
        sys.exit(__doc__)
