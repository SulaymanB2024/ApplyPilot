# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Spreadsheet runner: give it a sheet of job links; it works through them one job at a time.

For each row it opens the posting with ApplyPilot's own fill command (a black box here: this file
never imports ApplyPilot's fill path), records how much was filled automatically and what is left,
and writes the results back next to the sheet. It is resumable: a job already done is skipped.

Submitting is off unless every gate passes: `--submit` given, the job's ATS in `--submit-ats`, the
fill reporting every field filled and verified with nothing left for review, the job not already
submitted, and the daily cap not reached. Anything else stops at "ready for review".

    python batch/sheet_apply.py jobs.xlsx --fill-cmd 'applypilot copilot dry-run --url {url} --json {out}'
    python batch/sheet_apply.py jobs.csv --fill-cmd '...' --submit --submit-ats greenhouse,ashby --daily-cap 10
    python batch/sheet_apply.py jobs.csv --fill-cmd '"$PY" assist.py afill-url {url} --employer {employer} \
        --title {title} --location {location} offline --fictional --result {out}'      # ApplyPilot, never submits

Input: CSV, TSV or XLSX. The link column is the first whose header names a URL/link/posting, else the
first column holding http(s) links. Output: `<sheet>.results.csv` and `<sheet>.results.json`.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import re
import shlex
import subprocess
import sys
import tempfile
import zipfile
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Callable, Iterable
from urllib.parse import urlparse
from xml.etree import ElementTree

ATS_HOSTS = (
    ("greenhouse", ("greenhouse.io",)),
    ("lever", ("lever.co",)),
    ("ashby", ("ashbyhq.com",)),
    ("workday", ("myworkdayjobs.com", "workday.com")),
    ("smartrecruiters", ("smartrecruiters.com",)),
)
DONE = {"submitted"}


# --------------------------------------------------------------------------- reading sheets

def _xlsx_rows(path: Path) -> list[list[str]]:
    """Rows of the first worksheet of an .xlsx file, as strings (standard library only)."""
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(path) as book:
        shared: list[str] = []
        if "xl/sharedStrings.xml" in book.namelist():
            for item in ElementTree.fromstring(book.read("xl/sharedStrings.xml")).findall("m:si", ns):
                shared.append("".join(t.text or "" for t in item.iter(f"{{{ns['m']}}}t")))
        sheets = sorted(n for n in book.namelist() if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n))
        root = ElementTree.fromstring(book.read(sheets[0]))
    rows: list[list[str]] = []
    for row in root.iter(f"{{{ns['m']}}}row"):
        cells: dict[int, str] = {}
        for cell in row.findall("m:c", ns):
            ref = cell.get("r", "")
            letters = re.match(r"[A-Z]+", ref)
            column = 0
            for char in (letters.group(0) if letters else "A"):
                column = column * 26 + ord(char) - 64
            kind, value = cell.get("t"), cell.find("m:v", ns)
            if kind == "s" and value is not None:
                text = shared[int(value.text or 0)]
            elif kind == "inlineStr":
                text = "".join(t.text or "" for t in cell.iter(f"{{{ns['m']}}}t"))
            else:
                text = value.text if value is not None and value.text else ""
            cells[column - 1] = text
        if cells:
            rows.append([cells.get(i, "") for i in range(max(cells) + 1)])
    return rows


def read_sheet(path: Path) -> list[dict[str, str]]:
    if path.suffix.lower() in {".xlsx", ".xlsm"}:
        grid = _xlsx_rows(path)
    else:
        text = path.read_text(encoding="utf-8-sig")
        dialect = csv.excel_tab if path.suffix.lower() == ".tsv" or ("\t" in text.splitlines()[0] if text else False) else csv.excel
        grid = [row for row in csv.reader(text.splitlines(), dialect)]
    grid = [row for row in grid if any(cell.strip() for cell in row)]
    if not grid:
        return []
    header = [cell.strip() or f"column_{i + 1}" for i, cell in enumerate(grid[0])]
    if any(_is_url(cell) for cell in grid[0]):  # no header row
        header = [f"column_{i + 1}" for i in range(len(grid[0]))]
        body = grid
    else:
        body = grid[1:]
    return [{header[i] if i < len(header) else f"column_{i + 1}": cell.strip() for i, cell in enumerate(row)}
            for row in body]


def _is_url(value: str) -> bool:
    return bool(re.match(r"https?://\S+$", (value or "").strip()))


def url_column(rows: list[dict[str, str]]) -> str:
    if not rows:
        raise SystemExit("the sheet has no rows")
    names = list(rows[0])
    for name in names:
        if re.search(r"\b(url|link|posting|apply|job)\b", name, re.I) and any(_is_url(r.get(name, "")) for r in rows):
            return name
    for name in names:
        if any(_is_url(r.get(name, "")) for r in rows):
            return name
    raise SystemExit("no column holds job links (http/https)")


def detect_ats(url: str) -> str:
    host = urlparse(url).netloc.lower()
    for name, hosts in ATS_HOSTS:
        if any(host == h or host.endswith("." + h) for h in hosts):
            return name
    return "other"


def canonical(url: str) -> str:
    """One key per posting: scheme/host/path, lower-cased host, no query or fragment, no trailing slash."""
    parts = urlparse(url.strip())
    return f"{parts.scheme}://{parts.netloc.lower()}{parts.path.rstrip('/')}"


# --------------------------------------------------------------------------- the fill driver

@dataclass
class Fill:
    """What one job's fill reported. `left` lists fields left for the applicant."""
    status: str                    # filled | gated | error | submitted
    fields: int = 0
    filled: int = 0
    verified: int = 0
    left: list[str] = field(default_factory=list)
    detail: str = ""
    receipt: str = ""

    @property
    def automatic(self) -> float | None:
        return self.filled / self.fields if self.fields else None


Driver = Callable[[str, dict, bool], Fill]


def command_driver(template: str, timeout: int) -> Driver:
    """Runs ApplyPilot's fill command for one URL and reads the JSON it writes to {out}.

    Expected JSON (the contract the ApplyPilot session confirms): {"status", "fields", "filled",
    "verified", "left": [...], "detail", "receipt"}; unknown keys are ignored. `{submit}` in the
    template expands to `--submit` only when every gate in this runner has passed.
    """
    def run(url: str, row: dict, submit: bool) -> Fill:
        with tempfile.TemporaryDirectory() as scratch:
            out = Path(scratch) / "fill.json"
            command = template.format(
                url=shlex.quote(url), out=shlex.quote(str(out)), submit="--submit" if submit else "",
                employer=shlex.quote(_column(row, "employer", "company", "companyname") or "unknown"),
                title=shlex.quote(_column(row, "title", "role", "position", "jobtitle") or "unknown"),
                location=shlex.quote(_column(row, "location", "city", "joblocation") or ""))
            try:
                done = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=timeout)
            except subprocess.TimeoutExpired:
                return Fill("error", detail=f"timed out after {timeout}s")
            if not out.exists():
                tail = (done.stderr or done.stdout or "").strip().splitlines()[-1:] or [""]
                return Fill("error", detail=f"exit {done.returncode}: {tail[0][:200]}")
            data = json.loads(out.read_text())
        return Fill(status=str(data.get("status", "filled")), fields=int(data.get("fields", 0)),
                    filled=int(data.get("filled", 0)), verified=int(data.get("verified", 0)),
                    left=[str(x) for x in data.get("left", [])], detail=str(data.get("detail", ""))[:300],
                    receipt=str(data.get("receipt", "")))
    return run


def _column(row: dict, *names: str) -> str:
    for key, value in row.items():
        if re.sub(r"[^a-z]", "", key.casefold()) in names and value:
            return value
    return ""


def _queue_rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    data = json.loads(path.read_text())
    if isinstance(data, dict):
        data = data.get("rows") or data.get("queue") or list(data.values())
    return [row for row in data if isinstance(row, dict)]


def assist_driver(python: str, assist: str, queue: Path, mode: str, fictional: bool, plan: bool, timeout: int) -> Driver:
    """Drives ApplyPilot's assist.py per URL (contract from the ApplyPilot session, 10-30).

    `plan-url URL --employer E --title T --location L --json OUT` (read-only, headless) or
    `afill-url URL ... offline|model` (fills one posting in its own background tab, never submits, and
    appends a row to the queue: fields, filled_verified, left_for_you, problems, ...). `--fictional` uses
    the fictional applicant and its own browser profile. assist.py never submits, so neither does this
    driver: a submitted row can only come from the applicant.
    """
    def run(url: str, row: dict, submit: bool) -> Fill:
        context = ["--employer", _column(row, "employer", "company", "companyname") or "unknown",
                   "--title", _column(row, "title", "role", "position", "jobtitle") or "unknown",
                   "--location", _column(row, "location", "city", "joblocation") or ""]
        extra = ["--fictional"] if fictional else []
        with tempfile.TemporaryDirectory() as scratch:
            out = Path(scratch) / "plan.json"
            command = ([python, assist, "plan-url", url, *context, "--json", str(out), *extra] if plan
                       else [python, assist, "afill-url", url, *context, mode, *extra])
            try:
                done = subprocess.run(command, capture_output=True, text=True, timeout=timeout)
            except subprocess.TimeoutExpired:
                return Fill("error", detail=f"timed out after {timeout}s")
            if done.returncode != 0:
                tail = (done.stderr or done.stdout or "").strip().splitlines()[-1:] or [""]
                return Fill("error", detail=f"exit {done.returncode}: {tail[0][:200]}")
            if plan:
                fields = json.loads(out.read_text()) if out.exists() else []
                fields = fields.get("fields", fields) if isinstance(fields, dict) else fields
                auto = [f for f in fields if str(f.get("state", "")).casefold() in {"planned", "fillable", "filled", "automatic"}]
                left = [str(f.get("label", "")) for f in fields if f.get("required") and f not in auto]
                return Fill("filled", len(fields), len(auto), 0, left, detail="plan only (read-only)")
        rows = [r for r in _queue_rows(queue) if canonical(str(r.get("url", ""))) == canonical(url)]
        if not rows:
            return Fill("error", detail="afill-url wrote no queue row for this URL")
        last = max(rows, key=lambda r: str(r.get("filled_at", "")))
        left = [str(x) for x in (last.get("left_for_you") or [])]
        problems = "; ".join(str(x) for x in (last.get("problems") or []))[:300]
        filled = int(last.get("filled_verified", 0))
        return Fill("filled", int(last.get("fields", 0)), filled, filled, left, detail=problems)
    return run


# --------------------------------------------------------------------------- the run

@dataclass
class Result:
    row: int
    url: str
    ats: str
    status: str
    automatic: str = ""
    fields: int = 0
    filled: int = 0
    left: str = ""
    detail: str = ""
    receipt: str = ""
    at: str = ""


def submit_allowed(fill: Fill, ats: str, args, submitted_today: int) -> tuple[bool, str]:
    if not args.submit:
        return False, "submit off"
    if ats not in args.submit_ats:
        return False, f"{ats} not in --submit-ats"
    if submitted_today >= args.daily_cap:
        return False, f"daily cap {args.daily_cap} reached"
    if fill.status != "filled" or fill.left or not fill.fields or fill.verified < fill.fields:
        return False, "not every field filled and verified"
    return True, ""


def load_previous(path: Path) -> dict[str, dict]:
    if not path.exists():
        return {}
    return {canonical(item["url"]): item for item in json.loads(path.read_text())
            if item["status"] != "skipped_duplicate"}


def run(sheet: Path, driver: Driver, args, now: Callable[[], dt.datetime] = dt.datetime.now) -> list[Result]:
    rows = read_sheet(sheet)
    column = url_column(rows)
    out_json = sheet.with_suffix(".results.json")
    previous = load_previous(out_json)
    today = now().date().isoformat()
    submitted_today = sum(1 for item in previous.values()
                          if item["status"] == "submitted" and item.get("at", "").startswith(today))
    results: list[Result] = []
    seen: set[str] = set()
    for index, row in enumerate(rows, start=2):
        url = row.get(column, "").strip()
        if not _is_url(url):
            continue
        key, ats = canonical(url), detect_ats(url)
        if key in seen:
            results.append(Result(index, url, ats, "skipped_duplicate", detail="same posting earlier in the sheet"))
            continue
        seen.add(key)
        if previous.get(key, {}).get("status") in DONE or (
                previous.get(key, {}).get("status") == "ready_for_review" and not args.redo):
            results.append(Result(**{**previous[key], "row": index}))
            continue
        fill = driver(url, row, False)
        status = {"filled": "ready_for_review", "gated": "gated", "error": "error"}.get(fill.status, fill.status)
        if fill.status == "filled":
            allowed, why = submit_allowed(fill, ats, args, submitted_today)
            if allowed:
                fill = driver(url, row, True)
                status = "submitted" if fill.status == "submitted" and fill.receipt else "error"
                submitted_today += status == "submitted"
            elif args.submit:
                fill.detail = (fill.detail + "; " if fill.detail else "") + why
        auto = fill.automatic
        results.append(Result(index, url, ats, status, f"{100 * auto:.1f}%" if auto is not None else "",
                              fill.fields, fill.filled, "; ".join(fill.left), fill.detail, fill.receipt,
                              now().isoformat(timespec="seconds")))
        write(sheet, results)
    write(sheet, results)
    return results


def write(sheet: Path, results: Iterable[Result]) -> None:
    items = [asdict(r) for r in results]
    sheet.with_suffix(".results.json").write_text(json.dumps(items, indent=1) + "\n")
    with sheet.with_suffix(".results.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(Result.__dataclass_fields__))
        writer.writeheader()
        writer.writerows(items)


def summary(results: list[Result]) -> str:
    counts: dict[str, int] = {}
    for r in results:
        counts[r.status] = counts.get(r.status, 0) + 1
    fields = sum(r.fields for r in results)
    filled = sum(r.filled for r in results)
    auto = f"{100 * filled / fields:.1f}%" if fields else "n/a"
    return f"{len(results)} jobs: {counts}; automatic {filled}/{fields} fields ({auto})"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("sheet", type=Path)
    parser.add_argument("--fill-cmd", help="command template with {url}, {out} and optional {submit}")
    parser.add_argument("--assist", help="path to ApplyPilot's assist.py (instead of --fill-cmd)")
    parser.add_argument("--assist-python", default=sys.executable)
    parser.add_argument("--assist-queue", type=Path, default=None,
                        help="default: assist-queue-fictional.json with --fictional, else assist-queue.json")
    parser.add_argument("--assist-mode", choices=("offline", "model"), default="offline")
    parser.add_argument("--fictional", action="store_true", help="assist: the fictional applicant and its own profile")
    parser.add_argument("--plan", action="store_true", help="assist: read-only plan-url, nothing typed")
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument("--submit", action="store_true", help="allow submitting when every gate passes")
    parser.add_argument("--submit-ats", default="", help="comma-separated ATS names allowed to submit")
    parser.add_argument("--daily-cap", type=int, default=10)
    parser.add_argument("--redo", action="store_true", help="re-run jobs already ready for review")
    args = parser.parse_args(argv)
    args.submit_ats = {name.strip() for name in args.submit_ats.split(",") if name.strip()}
    if bool(args.fill_cmd) == bool(args.assist):
        parser.error("give exactly one of --fill-cmd or --assist")
    if args.submit and (args.assist or "assist.py" in (args.fill_cmd or "")):
        parser.error("--submit is off for ApplyPilot's CLI: real submits stay Sulayman's action and the per-ATS hold")
    if args.assist and args.assist_queue is None:
        name = "assist-queue-fictional.json" if args.fictional else "assist-queue.json"
        args.assist_queue = Path.home() / "Library/Application Support/applypilot" / name
    driver = (command_driver(args.fill_cmd, args.timeout) if args.fill_cmd else
              assist_driver(args.assist_python, args.assist, args.assist_queue, args.assist_mode, args.fictional,
                            args.plan, args.timeout))
    results = run(args.sheet, driver, args)
    print(summary(results))
    return 0


if __name__ == "__main__":
    sys.exit(main())
