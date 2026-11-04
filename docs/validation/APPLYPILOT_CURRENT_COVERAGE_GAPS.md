<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# Current coverage gaps: committed-capture diagnosis

**Scope.** Offline analysis only at executed head `404046a` (branch `codex/finite-memory-window-20261104`), using all 30 committed `captures.json` postings, `plan_offline.build_fields`, its reviewed locations, current planner, synthetic documents, and `synthetic-applicant-v3` (SHA-256 `9466b9bb7085eb00efaed06f5edd05cd9e7b8cfa952a5d4e44244ddc4349fb77`). No old expectations/default-v2 profile, browser, network, fill, submit, keys, or sealed material was used.

| ATS | postings | captured controls / proposals | ready | needs review | skipped | held |
|---|---:|---:|---:|---:|---:|---:|
| Greenhouse | 6 | 144 | 54 | 90 | 0 | 0 |
| Lever | 6 | 351 | 307 | 22 | 22 | 0 |
| Ashby | 6 | 164 | 118 | 35 | 8 | 3 |
| SmartRecruiters | 6 | 85 | 60 | 25 | 0 | 0 |
| Workday | 6 | 0 | 0 | 0 | 0 | 0 |
| **Total** | **30** | **744** | **539** | **172** | **30** | **3** |

**Actual non-ready reasons, separated (205 proposals).** (1) Captured school-option mismatches: **5** `confirmed value is not one exact offered option`; these are not established live implementation gaps. (2) Absent/exact-job facts: **75** = no mapping 17, narrative/third-party 17, work-country intent 30, work-location intent 3, unknown job country 3, conditional parent 4, job-specific submission 1. (3) Optional/demographic/consent: **33** = unselected confirmed radio alternatives 30 and review-only certification 3; unselected alternatives are expected, not unanswered questions. (4) Document/material review: **26** = reviewed upload permission 19 and optional cover letter blank 7. (5) Absent/gated capture evidence: **66** `async_options`, plus six Workday postings with zero captured controls (posting count, not proposals).

**Three captured school-option mismatches (not a demonstrated live defect).**
1. `public-07` — “Which university are you currently attending or did you last attend?”; `select-one`; source `education[0].institution`; exact reason `confirmed value is not one exact offered option`.
2. `public-08` — “Which university are you currently attending or did you last attend?”; `select-one`; source `education[0].institution`; exact reason `confirmed value is not one exact offered option`.
3. `public-09` — “Which university are you currently attending or did you last attend?”; `select-one`; source `education[0].institution`; exact reason `confirmed value is not one exact offered option` (also `public-10` and `public-12`).

**Owner reconciliation:** the independent [native option audit](../codex-takeover/STUDYABLE_KEY_AUDIT_20261104.md) already found exact `University of Oxford` among all 3,302 live options on Public07 and Public12. The replay's fallback suggestion is therefore not accepted as a fix for those postings. Preserve exact-school matching; any future `Other` fallback needs complete observed options and the form's explicit instruction. This replay establishes no new definite known-fact planner gap; `async_options` is missing capture evidence, and native write failure is not measurable offline. Planner-ready is not proof of a successful native write.

**One-time unknown-fact questions:** Are you a permanent resident of each country where you seek work? How many years have you built production software and AWS/Terraform systems? Which technical achievement or exceptional-performance example may be reused in applications?

**Do not compare denominators.** Historical live30 at `f15bd0e` remains 449/586 automatic (76.62%), 133/586 review (22.70%), 410 claims, with studyable-v4f accuracy 98.15%/98.07%/97.40%; these are not replay scores. This diagnosis counts 744 raw captured field controls (including separate radio options), whereas live scoring grouped/scored observed controls after runtime gates and option discovery; capture age, grouping, and six zero-control Workday pages explain captured-vs-live denominator drift. Fresh unseen qualification remains required independently.
