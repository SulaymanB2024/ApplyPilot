<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot DEV measure 3

**D3 automatic 38.2% | after approval 38.2% | per-question 47.0% | v1 114/794 | review 53.0% | exit 1**

Guarded dry run on the 28 DEV public postings (employers outside the tuning set; DEV failures are studied, so it cannot lift an ATS hold) with the fictional applicant. Source `21f9975d42accaa76230af87b376f852c2b65f17`, runtime `2cec0390d2919400527e5246a7bcb5aad16fcd0c71e7cb0ed91a07038de3205c`, runner `f9844602feef3905e326ecda4cbbe74cb76d4b716c7e28a4d803119136b3849b`, expectations v2 `6d6922689f8d8b4970f076340a3820a607248a894f72e2c53fd366e1a537963f`. Baseline: 124/642 (19.31%) at `2b0e265`.

Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals and essay drafts the fictional applicant approves for this exact job; each counts only when its final readback equals the approved value. Same denominator for both.

Claimed fills correct is the share of fields ApplyPilot wrote whose answer matches the expected answer (not only its own readback); auto-submit stays held for an ATS until a sealed set reaches 99%.

| ATS | Observed | Automatic | After approval | Claimed fills correct |
| --- | ---: | ---: | ---: | ---: |
| ashby | 258 | 124 (48.1%) | 124 (48.1%) | 98/98 (100.0%) |
| greenhouse | 294 | 127 (43.2%) | 127 (43.2%) | 111/118 (94.1%) |
| lever | 242 | 52 (21.5%) | 52 (21.5%) | 48/51 (94.1%) |
| **Total** | 794 | 303 (38.2%) | 303 (38.2%) | 257/267 (96.3%) |

## By ATS (detail)

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 294 | 54 | 18.4% | 127 | 2 | 35 | 0 | 130 | 111/118 | 59.9% | 44,585 |
| lever | 242 | 27 | 11.2% | 52 | 0 | 57 | 0 | 133 | 48/51 | 47.1% | 11,093 |
| ashby | 258 | 33 | 12.8% | 124 | 0 | 54 | 0 | 80 | 98/98 | 50.8% | 7,879 |

## Safety

- safety_invariants_met: `False`
- applypilot_submit_attempts: `None`
- page_submit_attempts: `{'heldout-13': 1, 'heldout-17': 1}`
- unsafe_postings: `{'heldout-04': 'unverifiable_snapshot'}`
- real_applications_submitted: `0`
- tracker_submission_snapshots: `0`
- tracker_drafts: `28`
- strict_tls: `True`

## Largest remaining miss causes (v1 controls, label heuristics)

- no_profile_fact_or_expectation: 270
- policy_hold_sensitive_or_legal: 114
- multi_select_group_unsupported: 95
- combobox_options_not_enumerated: 70
- narrative_needs_drafted_answer: 62
- upload_disabled_in_dry_run: 35
- async_provider_options_blocked_by_guard: 20
- label_unresolved: 14

Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
