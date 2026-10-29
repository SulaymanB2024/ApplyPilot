<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot re-measure 16

**R16 automatic 88.9% | after approval 88.9% | per-question 80.1% | v1 114/583 | review 13.4% | exit 0**

Guarded dry run on the same 30 public postings with the fictional applicant. Source `21f9975d42accaa76230af87b376f852c2b65f17`, runtime `2cec0390d2919400527e5246a7bcb5aad16fcd0c71e7cb0ed91a07038de3205c`, runner `f9844602feef3905e326ecda4cbbe74cb76d4b716c7e28a4d803119136b3849b`, expectations v2 `a6be2cf385b2547ca38fc33e0a802985a1cdad0551d0f02078ce126512f57dc5`. Baseline: 124/642 (19.31%) at `2b0e265`.

Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals and essay drafts the fictional applicant approves for this exact job; each counts only when its final readback equals the approved value. Same denominator for both.

Claimed fills correct is the share of fields ApplyPilot wrote whose answer matches the expected answer (not only its own readback); auto-submit stays held for an ATS until a sealed set reaches 99%.

| ATS | Observed | Automatic | After approval | Claimed fills correct |
| --- | ---: | ---: | ---: | ---: |
| ashby | 164 | 132 (80.5%) | 132 (80.5%) | 115/115 (100.0%) |
| greenhouse | 120 | 98 (81.7%) | 98 (81.7%) | 95/96 (99.0%) |
| lever | 299 | 288 (96.3%) | 288 (96.3%) | 263/265 (99.2%) |
| **Total** | 583 | 518 (88.9%) | 518 (88.9%) | 473/476 (99.4%) |

## By ATS (detail)

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 120 | 36 | 30.0% | 98 | 1 | 0 | 0 | 21 | 95/96 | 32.5% | 48,545 |
| lever | 299 | 48 | 16.1% | 288 | 0 | 0 | 0 | 11 | 263/265 | 5.7% | 45,967 |
| ashby | 164 | 30 | 18.3% | 132 | 1 | 0 | 18 | 13 | 115/115 | 13.4% | 10,442 |
| smartrecruiters | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 31,681 |
| workday | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 8,843 |

## Safety

- safety_invariants_met: `True`
- applypilot_submit_attempts: `0`
- page_submit_attempts: `{}`
- unsafe_postings: `{}`
- real_applications_submitted: `0`
- tracker_submission_snapshots: `0`
- tracker_drafts: `30`
- strict_tls: `True`

## Largest remaining miss causes (v1 controls, label heuristics)

- multi_select_group_unsupported: 218
- policy_hold_sensitive_or_legal: 80
- no_profile_fact_or_expectation: 64
- narrative_needs_drafted_answer: 38
- combobox_options_not_enumerated: 19
- page_gate_not_bypassed: 18
- async_provider_options_blocked_by_guard: 15
- upload_disabled_in_dry_run: 12
- label_unresolved: 5

Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
