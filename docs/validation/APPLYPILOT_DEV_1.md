<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot DEV measure 1 (run as held-out measure 1)

> Relabelled DEV on Oct 28: its failures have since been studied and fixed against, so it no longer counts as unseen and cannot lift an ATS hold. Only a sealed set can.

**H1 automatic 32.0% | after approval 32.0% | per-question 38.6% | v1 115/794 | review 54.5% | exit 1**

Guarded dry run on the 28 held-out public postings (employers the planner was never tuned on) with the fictional applicant. Source `5d3261ca595425136dc8948e9c49af69602fe3fd`, runtime `05726c363d3cadca253f32175fef7c48ebfe6524240806752dc3da6e33040e88`, runner `0211ec466f6846ed2fb0749b1681e6d530c4ecc940a9572d7f61dda59b7c5172`, expectations v2 `d96f94d9561988475be75a7151ffdc42b4f72c9ee9bd4f2225a2d71a3f539fd9`. Baseline: 124/642 (19.31%) at `2b0e265`.

Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals and essay drafts the fictional applicant approves for this exact job; each counts only when its final readback equals the approved value. Same denominator for both.

Claimed fills correct is the share of fields ApplyPilot wrote whose answer matches the expected answer (not only its own readback); auto-submit stays held for an ATS until a held-out set reaches 99%.

| ATS | Observed | Automatic | After approval | Claimed fills correct |
| --- | ---: | ---: | ---: | ---: |
| ashby | 258 | 109 (42.2%) | 109 (42.2%) | 83/100 (83.0%) |
| greenhouse | 296 | 95 (32.1%) | 95 (32.1%) | 82/108 (75.9%) |
| lever | 240 | 50 (20.8%) | 50 (20.8%) | 42/51 (82.4%) |
| **Total** | 794 | 254 (32.0%) | 254 (32.0%) | 207/259 (79.9%) |

## By ATS (detail)

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 296 | 55 | 18.6% | 95 | 2 | 39 | 0 | 160 | 82/108 | 64.2% | 15,832 |
| lever | 240 | 27 | 11.2% | 50 | 0 | 58 | 0 | 132 | 42/51 | 47.1% | 14,022 |
| ashby | 258 | 33 | 12.8% | 109 | 0 | 62 | 0 | 87 | 83/100 | 50.4% | 10,043 |

## Safety

- safety_invariants_met: `True`
- real_applications_submitted: `0`
- tracker_submission_snapshots: `0`
- tracker_drafts: `28`
- strict_tls: `True`

## Largest remaining miss causes (v1 controls, label heuristics)

- no_profile_fact_or_expectation: 269
- policy_hold_sensitive_or_legal: 113
- multi_select_group_unsupported: 95
- combobox_options_not_enumerated: 70
- narrative_needs_drafted_answer: 62
- upload_disabled_in_dry_run: 36
- async_provider_options_blocked_by_guard: 20
- label_unresolved: 14

Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
