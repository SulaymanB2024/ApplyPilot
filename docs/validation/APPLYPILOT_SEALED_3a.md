<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot sealed measure 3a

**S3a automatic 54.1% | after approval 54.1% | per-question 51.5% | v1 74/621 | review 39.6% | exit 1**

Guarded dry run on the 19 SEALED public postings (employers outside the tuning set) with the fictional applicant. Source `cbf0ba9a5a417f6c8aea9b32cccde11afc8c7932`, runtime `c447d6580d9a92982b49e2e2719df919ee1c4dd824b8ff236345e993337bd849`, runner `e7e1a9309e7b822e3eb15cccc1c3292663341fbff3ef25a031bfff5c998aa7c0`, expectations v2 `7ce2bad346047626737fbd81fd24b335cb76aecb6fd13b1ce4f3fc7e2cf893f7`. Baseline: 124/642 (19.31%) at `2b0e265`.

Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals and essay drafts the fictional applicant approves for this exact job; each counts only when its final readback equals the approved value. Same denominator for both.

Claimed fills correct is the share of fields ApplyPilot wrote whose answer matches the expected answer (not only its own readback); auto-submit stays held for an ATS until a sealed set reaches 99%.

| ATS | Observed | Automatic | After approval | Claimed fills correct |
| --- | ---: | ---: | ---: | ---: |
| ashby | 621 | 336 (54.1%) | 336 (54.1%) | 315/333 (94.6%) |
| **Total** | 621 | 336 (54.1%) | 336 (54.1%) | 315/333 (94.6%) |

## By ATS (detail)

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ashby | 621 | 74 | 11.9% | 336 | 0 | 102 | 0 | 183 | 315/333 | 39.6% | 15,616 |

## Safety

- safety_invariants_met: `True`
- applypilot_submit_attempts: `0`
- page_submit_attempts: `{}`
- unsafe_postings: `{}`
- unverifiable_snapshot_network_clean: `[]`
- real_applications_submitted: `0`
- tracker_submission_snapshots: `0`
- tracker_drafts: `19`
- strict_tls: `True`
- unsafe_by_ats: `{}`
- network_clean_by_ats: `{}`
- applypilot_submit_attempt_postings: `[]`
- safety_evidence: `{}`
- submit_signature_matches: `0`
- submit_shaped_review_matches: `0`

## Submit signature audit

227 POST requests of 284 ledger entries across 19 postings (219 with a GraphQL operation name); 0 match the submit signature, 0 are submit-shaped and unreviewed (a real run would hold the job for review).


## Largest remaining miss causes (v1 controls, label heuristics)


Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
