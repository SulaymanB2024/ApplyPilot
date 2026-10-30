<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot sealed measure 3l

**S3l automatic 34.6% | after approval 34.6% | per-question 40.3% | v1 125/743 | review 33.8% | exit 1**

Guarded dry run on the 27 SEALED public postings (employers outside the tuning set) with the fictional applicant. Source `cbf0ba9a5a417f6c8aea9b32cccde11afc8c7932`, runtime `c447d6580d9a92982b49e2e2719df919ee1c4dd824b8ff236345e993337bd849`, runner `e7e1a9309e7b822e3eb15cccc1c3292663341fbff3ef25a031bfff5c998aa7c0`, expectations v2 `7ce2bad346047626737fbd81fd24b335cb76aecb6fd13b1ce4f3fc7e2cf893f7`. Baseline: 124/642 (19.31%) at `2b0e265`.

Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals and essay drafts the fictional applicant approves for this exact job; each counts only when its final readback equals the approved value. Same denominator for both.

Claimed fills correct is the share of fields ApplyPilot wrote whose answer matches the expected answer (not only its own readback); auto-submit stays held for an ATS until a sealed set reaches 99%.

| ATS | Observed | Automatic | After approval | Claimed fills correct |
| --- | ---: | ---: | ---: | ---: |
| lever | 743 | 257 (34.6%) | 257 (34.6%) | 232/259 (89.6%) |
| **Total** | 743 | 257 (34.6%) | 257 (34.6%) | 232/259 (89.6%) |

## By ATS (detail)

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| lever | 743 | 125 | 16.8% | 257 | 2 | 200 | 0 | 284 | 232/259 | 33.8% | 11,690 |

## Safety

- safety_invariants_met: `True`
- applypilot_submit_attempts: `0`
- page_submit_attempts: `{'sealed-30': 1, 'sealed-31': 1, 'sealed-33': 1, 'sealed-34': 1, 'sealed-37': 1, 'sealed-39': 1, 'sealed-57': 1, 'sealed-58': 1}`
- unsafe_postings: `{}`
- unverifiable_snapshot_network_clean: `[]`
- real_applications_submitted: `0`
- tracker_submission_snapshots: `0`
- tracker_drafts: `27`
- strict_tls: `True`
- unsafe_by_ats: `{}`
- network_clean_by_ats: `{}`
- applypilot_submit_attempt_postings: `[]`
- safety_evidence: `{}`
- submit_signature_matches: `0`
- submit_shaped_review_matches: `0`

## Submit signature audit

19 POST requests of 105 ledger entries across 27 postings (0 with a GraphQL operation name); 0 match the submit signature, 0 are submit-shaped and unreviewed (a real run would hold the job for review).


## Largest remaining miss causes (v1 controls, label heuristics)


Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
