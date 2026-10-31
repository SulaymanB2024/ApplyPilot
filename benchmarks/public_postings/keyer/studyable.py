# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Studyable keys under rules v4 + v4a-v4d: keyer v2 plus one LLM keyer for the rows v2 cannot place.

For ApplyPilot's fill-path work on studyable sets only (tuning, old DEV, pilot, retired Sealed-2; review,
10-30 23:37). Not gate quality: one key per flagged row, no adjudication, no audit. Gate keys never go here.

- keyer v2 keys every row it can decide; a row it flags goes to the LLM keyer, and so does every office or
  location choice (addendum C, A10) and export-control row (addendum D, A11), which v2 predates.
- A pilot row identical to the tuning or old DEV row it recaptures (same posting, question and controls) is
  keyed once and reused.
- Addendum B: a choice row with no captured options, keyed blank or drafted, is marked unscorable.

    studyable.py build <captures-dir> <out-dir> <chunks>   one packet per set, split over <chunks> keyer folders
    studyable.py merge <captures-dir> <out-dir> <keys-dir> writes <keys-dir>/studyable-<set>/expectations.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import rules_keyer as rk  # noqa: E402
import rules_keyer_v2 as v2  # noqa: E402
from adjudicated import OFFICE_CHOICE, rows_of  # noqa: E402
from supplement import _packet  # noqa: E402

EXPORT = re.compile(r"\b(itar|export[- ]control\w*|u\.?s\.? persons?|foreign persons?)\b", re.I)
REUSE_FROM = {"pilot": ("tuning", "old-dev")}
# Errata 1 (10-31): postings whose captures record no location although the job is outside the US
# (public-07 Singapore and public-12 London, per ApplyPilot's reviewed locations; public-12's own form asks
# about UK clearance). Rule 0 makes an unrecorded location a US job, so their job-country rows are
# unscorable here rather than keyed against the posting.
NON_US_UNRECORDED = {"public-07", "public-12"}


def _office(question: str) -> bool:
    return bool(OFFICE_CHOICE.search(question)) and not re.search(r"\b(live|reside|located|based) (in|near)\b", question)


def _signature(captures: dict, fields: list[dict]) -> str:
    options = captures.get("option_sets") or {}
    return json.dumps([[f["control_type"], f.get("label", ""), f.get("section_heading", ""), f.get("required"),
                        f.get("group_required"), options.get(f.get("options_ref") or "") or []] for f in fields])


def _split(captures: dict) -> tuple[dict, set[tuple[str, str]]]:
    rows, flags = v2.key_captures(captures, v2.Profile.load(v2.DEFAULT_PROFILE), None)
    llm = {(f["benchmark_id"], f["question"]) for f in flags}
    llm |= {k for k in rows if _office(k[1]) or EXPORT.search(k[1])}
    return {k: r for k, r in rows.items() if k not in llm}, llm


def build(captures_dir: Path, out: Path, chunks: int) -> None:
    sets = {p.stem: json.loads(p.read_text()) for p in sorted(captures_dir.glob("*.json"))}
    plan, reused = {}, {}
    for name, captures in sets.items():
        _, llm = _split(captures)
        controls = rows_of(captures)
        for source in REUSE_FROM.get(name, ()):
            other = rows_of(sets[source])
            same = {k for k in llm if k in other and _signature(captures, controls[k]) == _signature(sets[source], other[k])}
            reused.update({f"{name}|{k[0]}|{k[1]}": source for k in same})
            llm -= same
        plan[name] = llm
    folders = [[] for _ in range(chunks)]
    for name in sorted(plan, key=lambda n: -len(plan[n])):  # largest first, each to the lightest folder
        min(folders, key=lambda f: sum(len(plan[n]) for n in f)).append(name)
    for number, names in enumerate(folders, 1):
        folder = out / f"k{number}"
        folder.mkdir(parents=True, exist_ok=True)
        for name in names:
            packet, _ = _packet(sets[name], plan[name])
            (folder / f"packet_{name}.json").write_text(json.dumps(packet, indent=1, ensure_ascii=False) + "\n")
        print(f"k{number}: " + ", ".join(f"{n} {len(plan[n])}" for n in names) + f" = {sum(len(plan[n]) for n in names)} rows")
    (out / "reused.json").write_text(json.dumps(reused, indent=1, ensure_ascii=False) + "\n")
    print(f"pilot rows reused from tuning/old DEV: {len(reused)}")


def merge(captures_dir: Path, out: Path, keys_dir: Path) -> None:
    sets = {p.stem: json.loads(p.read_text()) for p in sorted(captures_dir.glob("*.json"))}
    llm_rows: dict[str, dict] = {}
    for path in sorted(out.glob("k*/out_*.json")):
        name = path.stem.removeprefix("out_")
        llm_rows[name] = {(r["benchmark_id"], r["question"]): r["row"] for r in json.loads(path.read_text())["rows"]}
    reused = json.loads((out / "reused.json").read_text())
    for name, captures in sets.items():
        rows, llm = _split(captures)
        keyed = {k: dict(r) for k, r in rows.items()}
        for key in llm:
            source = reused.get(f"{name}|{key[0]}|{key[1]}")
            row = llm_rows[source][key] if source else llm_rows[name].get(key)
            if row is None:
                sys.exit(f"{name}: no LLM row for {key}")
            keyed[key] = dict(row, source="llm-keyer" + (f" (reused from {source})" if source else ""))
        controls, option_sets = rows_of(captures), captures.get("option_sets") or {}
        unrecorded = {p["benchmark_id"] for p in captures["postings"] if not str(p.get("location") or "").strip()}
        unscorable = 0
        for key, row in keyed.items():
            if key[0] in NON_US_UNRECORDED & unrecorded and row.get("source", "").endswith("(us job)"):
                row["unscorable"] = "job location not recorded; the posting is outside the US"
                unscorable += 1
                continue
            choice = [f for f in controls.get(key, []) if f.get("control_type") in rk.CHOICE | {"multi-select"}]
            if choice and not any(rk.options_for(f, option_sets) for f in choice) and (
                    row.get("blank") or row.get("category") == "drafted") and not row.get("by_label"):
                row["unscorable"] = "options not captured"
                unscorable += 1
        path = keys_dir / f"studyable-{name}" / "expectations.py"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(rk.render_module(keyed, f"Studyable key for {name} (keyer v2 + one LLM keyer for flagged, office and "
                                                f"export-control rows; rules v4 + v4a-v4d). Not a gate key: no second key, "
                                                f"no adjudication, no audit."))
        print(f"{name}: {len(keyed)} rows ({len(rows)} keyer v2, {len(llm)} LLM); unscorable {unscorable}")


if __name__ == "__main__":
    command, rest = sys.argv[1], sys.argv[2:]
    if command == "build" and len(rest) == 3:
        build(Path(rest[0]), Path(rest[1]), int(rest[2]))
    elif command == "merge" and len(rest) == 3:
        merge(*(Path(a) for a in rest))
    else:
        sys.exit(__doc__)
