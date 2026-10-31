<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot engine on the mock ATS, end to end from a spreadsheet

Each run: `e2e_demo.py --job-pages --no-submit` writes a sheet of job-description links (plus one
duplicate), `sheet_apply.py` runs ApplyPilot's assist CLI once per row, the engine opens Apply in a new
tab and fills, nothing is submitted, and `check.py --drafts` scores the forms' autosaved values.

Fill command: `assist.py afill-url {url} --employer {employer} --title {title} --location {location}
offline --fictional --headless --result {out}` (fictional applicant, off-screen browser, offline drafts).

| When | Engine head | gh-1 | lv-1 | ab-1 | gh-2 | wd-1 | gh-3 (G1 frames) | Right |
| --- | --- | --- | --- | --- | --- | --- | --- | ---: |
| 10-30 16:57 | `1bde5f5` | 16/16 | 10/10 | 11/11 (certify held) | 8/8 | 5/9: stopped after step 1, `navigation_did_not_change_the_observed_page` | — | 50/54 (92.6%) |
| 10-30 23:08 | `1fa225e` | 16/16 | 10/10 | 11/11 (certify held) | 8/8 | 6/9: passes the script-driven step; stops at required "at least 18?" (`required_fields_need_review`) | — | 51/54 (94.4%) |
| 10-31 02:04 | `fe410b7` | 16/16 | 10/10 | 11/11 (certify held) | 8/8 | 8/9: all three steps; leaves the optional "Veteran Status" select on step 3 blank | — | 53/54 (98.1%) |
| 10-31 03:36 | `da27340` | 16/16 | 10/10 | 11/11 (certify held) | 8/8 | 8/9: same miss; the optional "Veteran Status" select is still blank (not in this head's fixes) | — | 53/54 (98.1%) |
| 10-31 04:18 | `0f03737` | 16/16 | 10/10 | 11/11 (certify held) | 8/8 | 9/9: all three steps; "Veteran Status" takes the decline option (rule 2.3) | — | **54/54 (100%)** |
| 10-31 04:28 | `22d95b5` (log only; fill path as `0f03737`) | 16/16 | 10/10 | 11/11 (certify held) | 8/8 | 9/9 | — | **54/54 (100%)** |
| 10-31 14:27 | `8737503` (includes `ef7ef44`, how-you-heard from the sheet row) | 16/16 | 10/10 | 11/11 (certify held) | 8/8 | 9/9 | — | **54/54 (100%)** |
| 10-31 14:44 | `8737503`, sheet with gh-3 | 16/16 | 10/10 | 11/11 (certify held) | 8/8 | 9/9 | 7/7: résumé uploaded while frames attach, navigate and detach | **61/61 (100%)** |

gh-3 (10-31): gate-informed fix G1's failure class only (keyer PIN_LOG; review 14:26). A Greenhouse-style form
with a required résumé upload whose page attaches, navigates and detaches a reCAPTCHA-like anchor frame and
about:blank frames at 1, 2.5, 5, 9, 15 and 22 s after load. The spreadsheet path at `8737503` uploads the résumé
through the churn, so this path doesn't show G1's refusal; G1 shows where an upload requires the network guard
(the hosted runner on live pages). gh-3 stays as a regression check that a guard fix doesn't break this path.

wd-1 at 16:57: "Save and Continue" became `type="button"` at `988b035` (review's 16:31 ruling). It saves the
step by script and then loads the next step URL, as on real Workday; the engine does not wait for that
navigation. The four misses are wd-1's step 2 and 3 fields. The duplicate row was skipped.

wd-1 at 23:08: the step navigation fix works. The stop is a missing fact: fictional applicant v2 has no
`screening.at_least_18`. The review approved applicant v3 with it (17:17), so wd-1's last two fields (veteran
decline, privacy consent) wait on v3.

wd-1 at 02:04: the engine now answers "Are you at least 18 years of age?" (applicant v3's fact) and reaches
step 3. It fills the required privacy consent there, but leaves the optional native "Veteran Status" select
blank, where the rules' EEO decline ("I do not wish to self-identify") is expected. That one field is the
gap to 54/54. The engine's own report says 51/54: it counts one lv-1 field short and ab-1's held certification
as unfilled. The mock's autosaved drafts, which `check.py` scores, have the lv-1 field right, and holding the
certification is the expected answer.
