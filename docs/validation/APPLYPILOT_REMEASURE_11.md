<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot re-measure 11

**R11 automatic 84.5% | after approval 84.5% | per-question 72.3% | v1 116/582 | review 14.3% | exit 0**

Guarded dry run on the same 30 public postings with the fictional applicant. Source `809fa26c8204f29015ec8e0eef3386c4bfa267cb`, runtime `cd0a92d02d404452baff154473f82186040e870660c95d5760ad76561a20f738`, runner `72c2057b7a740e636e6b859946036195706418ed3f341a7a28a191e6659a9195`, expectations v2 `291a0954d69a31f54f427d4613dd5dbbb2c35ad48b2684b70f2349d322442bce`. Baseline: 124/642 (19.31%) at `2b0e265`.

Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals and essay drafts the fictional applicant approves for this exact job; each counts only when its final readback equals the approved value. Same denominator for both.

| ATS | Observed | Automatic | After approval |
| --- | ---: | ---: | ---: |
| ashby | 164 | 125 (76.2%) | 125 (76.2%) |
| greenhouse | 119 | 89 (74.8%) | 89 (74.8%) |
| lever | 299 | 278 (93.0%) | 278 (93.0%) |
| **Total** | 582 | 492 (84.5%) | 492 (84.5%) |

## By ATS (detail)

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 119 | 36 | 30.3% | 89 | 0 | 0 | 0 | 30 | 89/91 | 36.1% | 51,228 |
| lever | 299 | 50 | 16.7% | 278 | 0 | 0 | 0 | 21 | 255/263 | 6.0% | 47,305 |
| ashby | 164 | 30 | 18.3% | 125 | 0 | 0 | 18 | 21 | 116/117 | 13.4% | 10,561 |
| smartrecruiters | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 31,608 |
| workday | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 9,248 |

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
- combobox_options_not_enumerated: 21
- page_gate_not_bypassed: 18
- async_provider_options_blocked_by_guard: 15
- upload_disabled_in_dry_run: 12
- label_unresolved: 5

Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
