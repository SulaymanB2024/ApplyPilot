<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot re-measure 21

**R21 automatic 89.3% | after approval 89.3% | per-question 81.0% | v1 114/582 | review 13.4% | exit 0**

Guarded dry run on the same 30 public postings with the fictional applicant. Source `2be2acc3c19496968434f4340a190aacf69dcff8`, runtime `190c90f2b9533ae6f5a15b0e3d654dd8d62a17a0e23e1b9f9c494e946cc9c302`, runner `0a75afd4ef3053ce50a4fef74c80d4185e310f966770d5ec04a619cbcb7ab629`, expectations v2 `4e26b7da00e087e9f79781617b041c3d39226b02753c860a6bb4b3b6da3df303`. Baseline: 124/642 (19.31%) at `2b0e265`.

Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals and essay drafts the fictional applicant approves for this exact job; each counts only when its final readback equals the approved value. Same denominator for both.

Claimed fills correct is the share of fields ApplyPilot wrote whose answer matches the expected answer (not only its own readback); auto-submit stays held for an ATS until a sealed set reaches 99%.

| ATS | Observed | Automatic | After approval | Claimed fills correct |
| --- | ---: | ---: | ---: | ---: |
| ashby | 164 | 132 (80.5%) | 132 (80.5%) | 115/115 (100.0%) |
| greenhouse | 119 | 98 (82.4%) | 98 (82.4%) | 95/95 (100.0%) |
| lever | 299 | 290 (97.0%) | 290 (97.0%) | 265/265 (100.0%) |
| **Total** | 582 | 520 (89.3%) | 520 (89.3%) | 475/475 (100.0%) |

## By ATS (detail)

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 119 | 36 | 30.3% | 98 | 1 | 0 | 0 | 20 | 95/95 | 32.8% | 56,344 |
| lever | 299 | 48 | 16.1% | 290 | 0 | 0 | 0 | 9 | 265/265 | 5.7% | 53,095 |
| ashby | 164 | 30 | 18.3% | 132 | 1 | 0 | 18 | 13 | 115/115 | 13.4% | 11,249 |
| smartrecruiters | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 31,815 |
| workday | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 9,764 |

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
- submit_shaped_review_matches: `0`

## Submit signature audit

94 POST requests of 192 ledger entries across 30 postings (73 with a GraphQL operation name); 0 match the submit signature, 0 are submit-shaped and unreviewed (a real run would hold the job for review).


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
