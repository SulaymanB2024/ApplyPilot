<!-- Copyright (C) 2026 ApplyPilot contributors -->
<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot measurement v2 baseline

## Scope

This report is a **re-scoring of the same accepted guarded run**, not a new
browser run. Its only input is
`docs/validation/public-postings/hosted-results.synthetic.json`. No application
was submitted, no account was created, and no employer was contacted.
Measurement v1 remains unchanged and reproducible; v2 applies the reviewed
question/group expectations in `expectations_v2.py` to the retained final
readbacks.

## Baseline comparison

| Metric | Measurement v1 | Measurement v2 |
| --- | ---: | ---: |
| Observed controls | 642 | 642 |
| Correct, final-readback verified | 124 | 124 |
| Correct unselected group members | not measured | 0 |
| Verified coverage | **124/642 (19.31%)** | **124/642 (19.31%)** |
| Needs review | 506/642 (78.82%) | 506/642 (78.82%) |
| Median time per application | 9,477.78 ms | 9,477.78 ms |
| Held for approval | not categorized | 20 controls |
| Drafted narrative | not categorized | 44 controls |
| Gated | not categorized | 18 controls |
| Missed | 518 controls | 436 controls |

The unchanged coverage is expected for this historical artifact. The runner
retained final readbacks for attempted controls, but it did not retain final
readbacks for untouched radio and checkbox members. V2 intentionally does not
assume that those controls were unchecked: a control without a final readback
can never be correct. A future v2 run can therefore credit verified unselected
group members without the old 1-of-N penalty.

At question granularity, v2 reports 111 correct, 14 held for approval, 44
drafted, 14 gated, and 142 missed questions across 325 observed questions.

## V2 control categories by observed ATS

| ATS | Correct | Correct unselected | Held | Drafted | Gated | Missed | Observed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ashby | 31 | 0 | 2 | 12 | 18 | 101 | 164 |
| Greenhouse | 35 | 0 | 4 | 5 | 0 | 83 | 127 |
| Lever | 58 | 0 | 14 | 27 | 0 | 252 | 351 |
| **Total** | **124** | **0** | **20** | **44** | **18** | **436** | **642** |

Workday and SmartRecruiters had no observed application controls in the
accepted run, so they do not appear in this observed-control table.

## Reviewed expectation questions by ATS and category

This is the requested human-review summary of the committed 420-row expectation
table. Counts are questions in the captures, not controls in the hosted run.
Workday exposed an account gate and therefore contributed no captured questions.

| ATS | Expected answer | Held for approval | Drafted | Gated | No expectation | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Greenhouse | 76 | 6 | 7 | 0 | 20 | 109 |
| Lever | 82 | 8 | 27 | 0 | 18 | 135 |
| Ashby | 43 | 3 | 12 | 14 | 25 | 97 |
| SmartRecruiters | 54 | 0 | 6 | 0 | 19 | 79 |
| **Total** | **255** | **17** | **52** | **14** | **82** | **420** |

## Reproduction

```sh
python benchmarks/public_postings/scoring_v2.py \
  docs/validation/public-postings/hosted-results.synthetic.json
```

The scorer reports control and question outcomes, ATS breakdowns, coverage,
needs-review rate, and median application time. Its matching is independent of
planner decisions; only a retained final readback can earn `correct` or
`correct_unselected`.
