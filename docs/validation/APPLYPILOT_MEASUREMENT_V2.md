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
| Drafted narrative | not categorized | 39 controls |
| Gated | not categorized | 18 controls |
| Missed | 518 controls | 441 controls |

The unchanged coverage is expected for this historical artifact. The runner
retained final readbacks for attempted controls, but it did not retain final
readbacks for untouched radio and checkbox members. V2 intentionally does not
assume that those controls were unchecked: a control without a final readback
can never be correct. A future v2 run can therefore credit verified unselected
group members without the old 1-of-N penalty.

At question granularity, v2 reports 111 correct, 14 held for approval, 39
drafted, 14 gated, and 147 missed questions across 325 observed questions.

## V2 control categories by observed ATS

| ATS | Correct | Correct unselected | Held | Drafted | Gated | Missed | Observed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ashby | 31 | 0 | 2 | 10 | 18 | 103 | 164 |
| Greenhouse | 35 | 0 | 4 | 2 | 0 | 86 | 127 |
| Lever | 58 | 0 | 14 | 27 | 0 | 252 | 351 |
| **Total** | **124** | **0** | **20** | **39** | **18** | **441** | **642** |

Workday and SmartRecruiters had no observed application controls in the
accepted run, so they do not appear in this observed-control table.

## Reviewed expectation questions by ATS and category

This is the requested human-review summary of the committed 420-row expectation
table. Counts are questions in the captures, not controls in the hosted run.
Workday exposed an account gate and therefore contributed no captured questions.

| ATS | Expected answer | Held for approval | Drafted | Gated | No expectation | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Greenhouse | 92 | 6 | 3 | 0 | 8 | 109 |
| Lever | 94 | 8 | 27 | 0 | 6 | 135 |
| Ashby | 57 | 3 | 10 | 12 | 15 | 97 |
| SmartRecruiters | 54 | 0 | 6 | 0 | 19 | 79 |
| **Total** | **297** | **17** | **46** | **12** | **48** | **420** |

## Corrections (CV11b)

- Language expectations now select captured English labels and explicitly leave
  every other Lever language member unselected; Datadog expects English.
- Prior-employer, office-days, country/timezone, typo-bearing sponsorship, and
  referral-source questions now use the synthetic applicant's explicit facts.
- EEO declines are semantic expectations restricted to an observed option with
  one of the scorer's explicit decline phrases, rather than a possibly absent
  literal label.
- Experience answers now use the captured `2` and `2-4` bucket labels instead
  of the raw `2.8` profile value.
- Labeled résumé and cover-letter file inputs now expect
  `morgan-example-resume.pdf` and `morgan-example-cover-letter.pdf`. The
  `synthetic_documents.py` module is not present on this branch, so CV11b
  hard-codes those reviewed names; unlabeled Ashby parse inputs stay without an
  expectation, and cover-letter textareas stay drafted.

## Reproduction

```sh
python benchmarks/public_postings/scoring_v2.py \
  docs/validation/public-postings/hosted-results.synthetic.json
```

The scorer reports control and question outcomes, ATS breakdowns, coverage,
needs-review rate, and median application time. Its matching is independent of
planner decisions; only a retained final readback can earn `correct` or
`correct_unselected`.
