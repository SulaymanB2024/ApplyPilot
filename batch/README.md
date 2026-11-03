<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# Spreadsheet → navigate → apply

Sulayman's goal (10-30): "give it a spreadsheet and have it automatically navigate, apply", with 100%
automatic filling and tab navigation. This folder is the harness around ApplyPilot's fill engine. It
never imports the engine (`src/`); the engine is plugged in as a command.

| Piece | What it does |
| --- | --- |
| `sheet_apply.py` | Reads a CSV, TSV or XLSX of job links; for each job runs the fill command, records automatic %, fields left and outcome in `<sheet>.results.csv/json`; resumes; skips duplicates. Submits only when `--submit`, the ATS is in `--submit-ats`, every field is filled and verified, and the daily cap allows. |
| `mock_ats/` | A local mock ATS (127.0.0.1, nothing leaves the Mac): Apply opens a new tab, multi-step forms behind Next, in-page tab strips, an iframe embed, custom comboboxes, a location typeahead, Yes/No buttons, and a Workday-style page-per-step flow. Submit is real but local. |
| `mock_ats/check.py` | Scores submissions against the rules v4 + v4a answers for the fictional applicant and names every wrong or missing field. 100% is the bar. |
| `mock_ats/oracle_fill.py` | A labelled oracle driver that knows the mock's answers. It proves the runner end to end; it is not an engine. |
| `STANDING_ANSWERS_NEEDED.md` | Why no engine can reach 100% automatic on real postings yet: 10.2% of rows on unseen employers need answers only Sulayman can give once. |

## Run it

```sh
python batch/mock_ats/server.py --port 8799 &   # any free port; 8765 is taken by another local app
python batch/mock_ats/server.py --port 8799 --list-urls > jobs.csv        # or any sheet of real job links
python batch/sheet_apply.py jobs.csv --fill-cmd '<engine command with {url} {out} {submit}>'
python batch/mock_ats/check.py
```

The fill command writes JSON to `{out}`:
`{"status": "filled"|"gated"|"error"|"submitted", "fields", "filled", "verified", "left": [...], "detail", "receipt"}`.
`{submit}` expands to `--submit` only after every gate has passed.

Real applications: the runner's gates are the floor, not the decision. Turning on `--submit` for real
postings, and for which ATS, stays Sulayman's call and the per-ATS hold.
