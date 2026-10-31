<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot engine on the mock ATS, end to end from a spreadsheet

Each run: `e2e_demo.py --job-pages --no-submit` writes a sheet of job-description links (plus one
duplicate), `sheet_apply.py` runs ApplyPilot's assist CLI once per row, the engine opens Apply in a new
tab and fills, nothing is submitted, and `check.py --drafts` scores the forms' autosaved values.

Fill command: `assist.py afill-url {url} --employer {employer} --title {title} --location {location}
offline --fictional --headless --result {out}` (fictional applicant, off-screen browser, offline drafts).

| When (10-30) | Engine head | gh-1 | lv-1 | ab-1 | gh-2 | wd-1 | Right |
| --- | --- | --- | --- | --- | --- | --- | ---: |
| 16:57 | `1bde5f5` | 16/16 | 10/10 | 11/11 (certify held) | 8/8 | 5/9: stopped after step 1, `navigation_did_not_change_the_observed_page` | 50/54 (92.6%) |
| 23:08 | `1fa225e` | 16/16 | 10/10 | 11/11 (certify held) | 8/8 | 6/9: passes the script-driven step; stops at required "at least 18?" (`required_fields_need_review`) | 51/54 (94.4%) |

wd-1 at 16:57: "Save and Continue" became `type="button"` at `988b035` (review's 16:31 ruling). It saves the
step by script and then loads the next step URL, as on real Workday; the engine does not wait for that
navigation. The four misses are wd-1's step 2 and 3 fields. The duplicate row was skipped.

wd-1 at 23:08: the step navigation fix works. The stop is a missing fact: fictional applicant v2 has no
`screening.at_least_18`. The review approved applicant v3 with it (17:17), so wd-1's last two fields (veteran
decline, privacy consent) wait on v3.
