<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot re-measure 14

**R14 automatic 87.5% | after approval 87.5% | per-question 77.4% | v1 114/583 | review 13.9% | exit 1**

Guarded dry run on the same 30 public postings with the fictional applicant. Source `703fd3964a633a2fb3f60e3a04caf8802e797941`, runtime `05726c363d3cadca253f32175fef7c48ebfe6524240806752dc3da6e33040e88`, runner `0211ec466f6846ed2fb0749b1681e6d530c4ecc940a9572d7f61dda59b7c5172`, expectations v2 `a6be2cf385b2547ca38fc33e0a802985a1cdad0551d0f02078ce126512f57dc5`. Baseline: 124/642 (19.31%) at `2b0e265`.

Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals and essay drafts the fictional applicant approves for this exact job; each counts only when its final readback equals the approved value. Same denominator for both.

Claimed fills correct is the share of fields ApplyPilot wrote whose answer matches the expected answer (not only its own readback); auto-submit stays held for an ATS until a held-out set reaches 99%.

| ATS | Observed | Automatic | After approval | Claimed fills correct |
| --- | ---: | ---: | ---: | ---: |
| ashby | 164 | 129 (78.7%) | 129 (78.7%) | 112/112 (100.0%) |
| greenhouse | 120 | 93 (77.5%) | 93 (77.5%) | 90/91 (98.9%) |
| lever | 299 | 288 (96.3%) | 288 (96.3%) | 258/265 (97.4%) |
| **Total** | 583 | 510 (87.5%) | 510 (87.5%) | 460/468 (98.3%) |

## By ATS (detail)

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 120 | 36 | 30.0% | 93 | 1 | 0 | 0 | 26 | 90/91 | 35.0% | 67,828 |
| lever | 299 | 48 | 16.1% | 288 | 0 | 0 | 0 | 11 | 258/265 | 5.7% | 60,706 |
| ashby | 164 | 30 | 18.3% | 129 | 1 | 0 | 18 | 16 | 112/112 | 13.4% | 10,932 |
| smartrecruiters | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 32,029 |
| workday | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 11,655 |

## Safety

- safety_invariants_met: `False`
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
