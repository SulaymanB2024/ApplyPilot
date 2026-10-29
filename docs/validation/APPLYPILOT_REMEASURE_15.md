<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot re-measure 15

**R15 automatic 89.0% | after approval 89.0% | per-question 80.3% | v1 114/582 | review 13.9% | exit 0**

Guarded dry run on the same 30 public postings with the fictional applicant. Source `4cc2faf18c9bc18c5fe763d975bb63388e9b86fe`, runtime `cda9763b1be257888f40ae870fbc2b21995ada7eaa677daa91cff1f731b1080a`, runner `573f7d5d2546d9a14d3fec38d1d2de8d972a2f49360776d582dcd57004c0b3c1`, expectations v2 `a6be2cf385b2547ca38fc33e0a802985a1cdad0551d0f02078ce126512f57dc5`. Baseline: 124/642 (19.31%) at `2b0e265`.

Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals and essay drafts the fictional applicant approves for this exact job; each counts only when its final readback equals the approved value. Same denominator for both.

Claimed fills correct is the share of fields ApplyPilot wrote whose answer matches the expected answer (not only its own readback); auto-submit stays held for an ATS until a sealed set reaches 99%.

| ATS | Observed | Automatic | After approval | Claimed fills correct |
| --- | ---: | ---: | ---: | ---: |
| ashby | 164 | 132 (80.5%) | 132 (80.5%) | 115/115 (100.0%) |
| greenhouse | 119 | 98 (82.4%) | 98 (82.4%) | 95/95 (100.0%) |
| lever | 299 | 288 (96.3%) | 288 (96.3%) | 263/265 (99.2%) |
| **Total** | 582 | 518 (89.0%) | 518 (89.0%) | 473/475 (99.6%) |

## By ATS (detail)

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 119 | 36 | 30.3% | 98 | 1 | 0 | 0 | 20 | 95/95 | 35.3% | 48,608 |
| lever | 299 | 48 | 16.1% | 288 | 0 | 0 | 0 | 11 | 263/265 | 5.7% | 45,647 |
| ashby | 164 | 30 | 18.3% | 132 | 1 | 0 | 18 | 13 | 115/115 | 13.4% | 10,380 |
| smartrecruiters | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 31,833 |
| workday | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 9,257 |

## Safety

- safety_invariants_met: `True`
- real_applications_submitted: `0`
- tracker_submission_snapshots: `0`
- tracker_drafts: `30`
- strict_tls: `True`

## Largest remaining miss causes (v1 controls, label heuristics)

- multi_select_group_unsupported: 218
- policy_hold_sensitive_or_legal: 80
- no_profile_fact_or_expectation: 64
- narrative_needs_drafted_answer: 37
- combobox_options_not_enumerated: 19
- page_gate_not_bypassed: 18
- async_provider_options_blocked_by_guard: 15
- upload_disabled_in_dry_run: 12
- label_unresolved: 5

Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
