# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests for sheet_apply.py with a fake fill driver (no browser, no network, nothing submitted)."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sheet_apply as sa  # noqa: E402


def args(**kw):
    base = dict(submit=False, submit_ats=set(), daily_cap=10, redo=False)
    base.update(kw)
    return argparse.Namespace(**base)


def write_xlsx(path: Path, rows: list[list[str]]) -> None:
    strings = sorted({cell for row in rows for cell in row})
    index = {s: i for i, s in enumerate(strings)}
    sheet = "".join(
        f'<row r="{r + 1}">' + "".join(f'<c r="{chr(65 + c)}{r + 1}" t="s"><v>{index[v]}</v></c>' for c, v in enumerate(row))
        + "</row>" for r, row in enumerate(rows))
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    with zipfile.ZipFile(path, "w") as book:
        book.writestr("xl/sharedStrings.xml", f"<sst {ns}>" + "".join(f"<si><t>{s}</t></si>" for s in strings) + "</sst>")
        book.writestr("xl/worksheets/sheet1.xml", f"<worksheet {ns}><sheetData>{sheet}</sheetData></worksheet>")


class FakeDriver:
    def __init__(self, fills):
        self.fills, self.calls = fills, []

    def __call__(self, url, row, submit):
        self.calls.append((url, submit))
        fill = self.fills[url]
        if submit:
            return sa.Fill("submitted", fill.fields, fill.filled, fill.verified, receipt="conf-123")
        return fill


GH = "https://job-boards.greenhouse.io/acme/jobs/1"
LV = "https://jobs.lever.co/acme/2"
AB = "https://jobs.ashbyhq.com/acme/3"
FULL = sa.Fill("filled", 10, 10, 10)
PARTIAL = sa.Fill("filled", 10, 8, 8, left=["Are you 18+?", "Essay"])


class Sheets(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())

    def test_csv_and_xlsx_and_headerless(self):
        csv_path = self.dir / "jobs.csv"
        csv_path.write_text(f"Company,Job link\nAcme,{GH}\nBeta,{LV}\n")
        rows = sa.read_sheet(csv_path)
        self.assertEqual(sa.url_column(rows), "Job link")
        xlsx = self.dir / "jobs.xlsx"
        write_xlsx(xlsx, [["Company", "URL"], ["Acme", GH], ["Gamma", AB]])
        rows = sa.read_sheet(xlsx)
        self.assertEqual([r["URL"] for r in rows], [GH, AB])
        bare = self.dir / "bare.csv"
        bare.write_text(f"{GH}\n{LV}\n")
        self.assertEqual(len(sa.read_sheet(bare)), 2)

    def test_ats_and_canonical(self):
        self.assertEqual([sa.detect_ats(u) for u in (GH, LV, AB, "https://x.myworkdayjobs.com/a")],
                         ["greenhouse", "lever", "ashby", "workday"])
        self.assertEqual(sa.canonical(GH + "/?gh_src=abc#app"), sa.canonical(GH))


class Running(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.sheet = self.dir / "jobs.csv"
        self.sheet.write_text(f"url\n{GH}\n{LV}\n{GH}?ref=x\n{AB}\n")

    def test_default_never_submits(self):
        driver = FakeDriver({GH: FULL, LV: PARTIAL, AB: FULL})
        results = sa.run(self.sheet, driver, args())
        self.assertEqual([r.status for r in results], ["ready_for_review", "ready_for_review", "skipped_duplicate",
                                                        "ready_for_review"])
        self.assertFalse(any(submit for _, submit in driver.calls))
        self.assertEqual(results[1].left, "Are you 18+?; Essay")
        self.assertTrue(self.sheet.with_suffix(".results.csv").exists())

    def test_submit_only_when_every_gate_passes(self):
        driver = FakeDriver({GH: FULL, LV: FULL, AB: PARTIAL})
        results = sa.run(self.sheet, driver, args(submit=True, submit_ats={"greenhouse", "ashby"}))
        by_url = {r.url: r for r in results if r.status != "skipped_duplicate"}
        self.assertEqual(by_url[GH].status, "submitted")          # allowed ATS, all verified
        self.assertEqual(by_url[LV].status, "ready_for_review")   # ATS not allowed
        self.assertIn("not in --submit-ats", by_url[LV].detail)
        self.assertEqual(by_url[AB].status, "ready_for_review")   # fields left
        self.assertEqual(sum(submit for _, submit in driver.calls), 1)

    def test_daily_cap_and_resume(self):
        driver = FakeDriver({GH: FULL, LV: FULL, AB: FULL})
        first = sa.run(self.sheet, driver, args(submit=True, submit_ats={"greenhouse", "lever", "ashby"}, daily_cap=1))
        self.assertEqual([r.status for r in first if r.status != "skipped_duplicate"],
                         ["submitted", "ready_for_review", "ready_for_review"])
        driver.calls.clear()
        again = sa.run(self.sheet, driver, args(submit=True, submit_ats={"greenhouse", "lever", "ashby"}, daily_cap=1))
        self.assertEqual(driver.calls, [])                        # nothing redone, nothing submitted twice
        self.assertEqual([r.status for r in again][0], "submitted")
        tomorrow = lambda: dt.datetime.now() + dt.timedelta(days=1)  # noqa: E731
        third = sa.run(self.sheet, driver, args(submit=True, submit_ats={"lever"}, daily_cap=1, redo=True), now=tomorrow)
        self.assertEqual([r.status for r in third if r.url == LV], ["submitted"])

    def test_error_and_gate_are_recorded(self):
        driver = FakeDriver({GH: sa.Fill("gated", detail="CAPTCHA"), LV: sa.Fill("error", detail="timeout"), AB: FULL})
        results = sa.run(self.sheet, driver, args())
        self.assertEqual([r.status for r in results if r.status != "skipped_duplicate"], ["gated", "error", "ready_for_review"])
        saved = json.loads(self.sheet.with_suffix(".results.json").read_text())
        self.assertEqual(len(saved), 4)


if __name__ == "__main__":
    unittest.main()
