<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot DEV measure 4

**D4 automatic 42.2% | after approval 42.2% | per-question 48.9% | v1 115/793 | review 49.4% | exit 0**

Guarded dry run on the 28 DEV public postings (employers outside the tuning set; DEV failures are studied, so it cannot lift an ATS hold) with the fictional applicant. Source `48f8e6ef1d066fd3a91c65b480e584fc87742bc5`, runtime `94022c8deefa009810a76495296d819d2d70413ca85fa7233284e185648c83fe`, runner `ca9da5296ee5cb1d5610ce70e8e244a5ea2317d84a1433097799ac3ec1cf8a76`, expectations v2 `6d6922689f8d8b4970f076340a3820a607248a894f72e2c53fd366e1a537963f`. Baseline: 124/642 (19.31%) at `2b0e265`.

Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals and essay drafts the fictional applicant approves for this exact job; each counts only when its final readback equals the approved value. Same denominator for both.

Claimed fills correct is the share of fields ApplyPilot wrote whose answer matches the expected answer (not only its own readback); auto-submit stays held for an ATS until a sealed set reaches 99%.

| ATS | Observed | Automatic | After approval | Claimed fills correct |
| --- | ---: | ---: | ---: | ---: |
| ashby | 258 | 124 (48.1%) | 124 (48.1%) | 98/98 (100.0%) |
| greenhouse | 295 | 157 (53.2%) | 157 (53.2%) | 141/147 (95.9%) |
| lever | 240 | 54 (22.5%) | 54 (22.5%) | 50/53 (94.3%) |
| **Total** | 793 | 335 (42.2%) | 335 (42.2%) | 289/298 (97.0%) |

## By ATS (detail)

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 295 | 55 | 18.6% | 157 | 2 | 35 | 0 | 101 | 141/147 | 51.2% | 34,659 |
| lever | 240 | 27 | 11.2% | 54 | 0 | 57 | 0 | 129 | 50/53 | 45.8% | 14,906 |
| ashby | 258 | 33 | 12.8% | 124 | 0 | 54 | 0 | 80 | 98/98 | 50.8% | 10,198 |

## Safety

- safety_invariants_met: `True`
- applypilot_submit_attempts: `0`
- page_submit_attempts: `{'heldout-13': 1, 'heldout-17': 1}`
- unsafe_postings: `{}`
- unverifiable_snapshot_network_clean: `[]`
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
- upload_disabled_in_dry_run: 35
- async_provider_options_blocked_by_guard: 20
- label_unresolved: 14

Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
