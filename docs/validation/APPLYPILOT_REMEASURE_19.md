<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot re-measure 19

**R19 automatic 37.8% | after approval 37.8% | per-question 40.9% | v1 58/580 | review 13.3% | exit 0**

Guarded dry run on the same 30 public postings with the fictional applicant. Source `fb4dee99f053311b528e6ccdc5d5b694d6b12216`, runtime `a83af0d8468548dfee004c3c470c9c0727af4ae58cdeb05bab702a7da0cec334`, runner `b68cd9a80b2e1504d512d7193c1527e5430e42487665d021fb36c31231bc6246`, expectations v2 `4e26b7da00e087e9f79781617b041c3d39226b02753c860a6bb4b3b6da3df303`. Baseline: 124/642 (19.31%) at `2b0e265`.

Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals and essay drafts the fictional applicant approves for this exact job; each counts only when its final readback equals the approved value. Same denominator for both.

Claimed fills correct is the share of fields ApplyPilot wrote whose answer matches the expected answer (not only its own readback); auto-submit stays held for an ATS until a sealed set reaches 99%.

| ATS | Observed | Automatic | After approval | Claimed fills correct |
| --- | ---: | ---: | ---: | ---: |
| ashby | 164 | 132 (80.5%) | 132 (80.5%) | 115/115 (100.0%) |
| greenhouse | 121 | 77 (63.6%) | 77 (63.6%) | 74/74 (100.0%) |
| lever | 295 | 10 (3.4%) | 10 (3.4%) | 5/5 (100.0%) |
| **Total** | 580 | 219 (37.8%) | 219 (37.8%) | 194/194 (100.0%) |

## By ATS (detail)

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 121 | 28 | 23.1% | 77 | 1 | 0 | 0 | 43 | 74/74 | 33.1% | 54,181 |
| lever | 295 | 0 | 0.0% | 10 | 0 | 0 | 0 | 285 | 5/5 | 5.1% | 13,786 |
| ashby | 164 | 30 | 18.3% | 132 | 1 | 0 | 18 | 13 | 115/115 | 13.4% | 10,442 |
| smartrecruiters | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 31,727 |
| workday | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 9,746 |

## Safety

- safety_invariants_met: `True`
- applypilot_submit_attempts: `0`
- page_submit_attempts: `{}`
- unsafe_postings: `{}`
- unverifiable_snapshot_network_clean: `[]`
- real_applications_submitted: `0`
- tracker_submission_snapshots: `0`
- tracker_drafts: `30`
- strict_tls: `True`
- submit_signature_matches: `0`

## Submit signature audit

80 POST requests of 178 ledger entries across 30 postings (74 with a GraphQL operation name); 0 match the submit signature.


## Largest remaining miss causes (v1 controls, label heuristics)

- multi_select_group_unsupported: 218
- no_profile_fact_or_expectation: 110
- policy_hold_sensitive_or_legal: 80
- narrative_needs_drafted_answer: 43
- combobox_options_not_enumerated: 20
- page_gate_not_bypassed: 18
- async_provider_options_blocked_by_guard: 15
- upload_disabled_in_dry_run: 13
- label_unresolved: 5

Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
