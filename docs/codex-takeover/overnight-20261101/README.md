# Overnight telemetry sweep, 11-01 night (keyer, for review)

Sulayman (11-01 night): "run it overnight, after building a csv using per say the simplify list of jobs. Set it up
to capture telemetry on runs so we can review it."

**What ran:** ApplyPilot `4c89324` (fill code as `8737503` + G1 runner `0621a4ac`), through the guarded hosted runner, on
269 real postings: Greenhouse 120, Ashby 114, Lever 35, from 222 employers. Fictional applicant v3, headless,
offline behind the fail-closed route: nothing typed reaches an employer, nothing is submitted, no accounts, no
CAPTCHAs. Started 23:47:57 CST, one posting at a time under the load gate, 420 s cap each.

**Why this runner, not the live `afill-url` path:** the live path runs with the network on. Pages that submit on load
(about a third of Lever's) could send a fictional application, and résumé uploads would reach employers' ATS
servers. The guarded runner blocks both. Navigation from a job page to Apply isn't exercised: each posting opens on
its application page.

**The sheet (`jobs.csv`):** built from SimplifyJobs' public Summer2027-Internships and New-Grad-Positions lists:
- active, on Greenhouse, Lever or Ashby, in the US, posted in the last 45 days;
- no employer from any benchmark set, including DEV-3's ranked reserves, so DEV-3 stays unseen;
- at most 2 postings per employer, a seeded sample of up to 120 per ATS (Lever had only 58 eligible).

Simplify's data stays in the keyer's private folder and in this review folder, and none of it goes into ApplyPilot's repo.

**Files (written when the run ends):**
- `telemetry.csv`: one row per posting. Outcome (filled / gated / blocked / load or pipeline error / timeout), controls
  observed, claimed, readback-verified, plan ready vs needs-review, failed attempts, upload-gate reasons, safety,
  submit attempts, load / fill / total seconds.
- `summary.md`: per ATS outcomes, verified %, why fields were left for review, writes that didn't verify, pipeline errors.
- `telemetry.json`: the same, machine-readable.

It's **unscored**: these postings have no key, so it measures coverage and robustness, not accuracy. Accuracy is
DEV-3's job. Raw per-posting results are in the keyer's private folder
(`~/Library/Application Support/applypilot-keyer/overnight/runs/sweep-4c89324/`).
