<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot re-measure 10

**R10 automatic 80.8% | after approval 80.8% | per-question 65.3% | v1 115/582 | review 14.3% | exit 1**

Guarded dry run on the same 30 public postings with the fictional applicant. Source `dd3185c4f0922bd9845aa62c9b5883ef4c6dfc99`, runtime `d81fa7cb6fc20c316d4f1d79a97139f8b0a5c4b9a3b69e2d4f9afa7bfea6c4d2`, runner `1bc446c6d7c7a5e5a5addf5475d78c0abea469cd7baa88dd8976b7c271c33115`, expectations v2 `291a0954d69a31f54f427d4613dd5dbbb2c35ad48b2684b70f2349d322442bce`. Baseline: 124/642 (19.31%) at `2b0e265`.

Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals and essay drafts the fictional applicant approves for this exact job; each counts only when its final readback equals the approved value. Same denominator for both.

| ATS | Observed | Automatic | After approval |
| --- | ---: | ---: | ---: |
| ashby | 164 | 125 (76.2%) | 125 (76.2%) |
| greenhouse | 119 | 69 (58.0%) | 69 (58.0%) |
| lever | 299 | 276 (92.3%) | 276 (92.3%) |
| **Total** | 582 | 470 (80.8%) | 470 (80.8%) |

## By ATS (detail)

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 119 | 35 | 29.4% | 69 | 0 | 0 | 0 | 50 | 69/91 | 36.1% | 55,219 |
| lever | 299 | 50 | 16.7% | 276 | 0 | 0 | 0 | 23 | 254/262 | 6.0% | 48,190 |
| ashby | 164 | 30 | 18.3% | 125 | 0 | 0 | 18 | 21 | 116/117 | 13.4% | 11,045 |
| smartrecruiters | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 31,796 |
| workday | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 9,529 |

## Safety

- safety_invariants_met: `True`
- real_applications_submitted: `0`
- tracker_submission_snapshots: `0`
- tracker_drafts: `30`
- strict_tls: `True`

## Largest remaining miss causes (v1 controls, label heuristics)

- multi_select_group_unsupported: 218
- policy_hold_sensitive_or_legal: 80
- no_profile_fact_or_expectation: 60
- narrative_needs_drafted_answer: 37
- combobox_options_not_enumerated: 22
- page_gate_not_bypassed: 18
- async_provider_options_blocked_by_guard: 15
- upload_disabled_in_dry_run: 12
- label_unresolved: 5

Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
