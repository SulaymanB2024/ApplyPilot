# Form-field understanding evaluation

## Scope and safety

This report covers a clean-room, offline classifier and rules baseline. It does not
submit an application, continue an external form, upload a document, contact an
employer, or use applicant data. The committed snapshot contains only public form
metadata and provenance; tests never make a network request. Screening decisions
abstain when an explicit profile fact is absent and do not infer authorization,
sponsorship, or EEO answers.

## Data

`tests/fixtures/public_ats_forms_30.json` contains one field from each of 30 distinct
live Greenhouse forms, read with the unauthenticated, read-only `GET
/v1/boards/{board_token}/jobs/{job_id}?questions=true` endpoint on 2026-10-28.
Greenhouse's official Job Board API documentation states that GET job-board data is
public and that `questions=true` returns application fields. Source URLs, board tokens,
job IDs, retrieval date, field metadata, and hand-checked expected slots are retained
for audit. The small evaluation intentionally excludes applicant answers and
compliance/demographic questions.

The sample is a smoke evaluation, not evidence of broad ATS or language coverage:
30 forms all use one ATS, and the available standard fields produced four slots.
Closed or changed postings can make later live reproduction differ; the fixture is the
stable test input.

## Model

The candidate is a dependency-free multinomial logistic regression over hashed binary
word and character-trigram features (`FieldClassifier`). It trains deterministically at
construction from 59 generic synthetic examples in the source builder. It stores no
weights on disk and uses no downloaded corpus, embedding API, applicant information,
or paid provider. A lexical out-of-distribution check and a 0.45 probability threshold
map weak/new questions to `unknown`.

The comparison baseline is an ordered, auditable keyword matcher (`rules_baseline`).
No external pretrained model was benchmarked: therefore there is no third-party model
release or licence to claim or verify. The implementation and examples are contributed
under this repository's existing AGPL-3.0-only licence. Tiny-transformer performance is
not reported because no genuinely available candidate was downloaded or run.

## Results and returned-artifact verification

The Cloud author reported both methods at30/30, but the diff export does not contain an
execution receipt. Root did not rerun that evaluation. The original8/8/7/7 slot-count table
did not match the returned fixture; its actual expected-label counts are:

| Profile slot | Returned fixture rows |
|---|---:|
| `contact.first_name` | 12 |
| `contact.last_name` | 6 |
| `contact.email` | 6 |
| `contact.phone` | 6 |
| **Total** | **30** |

No independently observed accuracy, calibration or portable latency claim is made.
These are standard contact fields on one ATS, not evidence of broad form understanding.
The integration owner must rerun the committed tests and inspect sensitive/new/negated
questions and exact offered choices before using the classifier.

## Reproduction

```bash
python -m pytest -q tests/test_form_decisions.py
```

The test reads only the committed JSON fixture. Re-fetching source URLs is optional
read-only research, is not part of the test, and must never be changed to POST.

## Root delivery hold

Source probes demonstrate unknown sentinels, negated question meaning and offered-choice mismatches; FILLED here denotes a proposal, not observed browser read-back. APPLYPILOT must correct these before integration. The extra parent decide/__init__.py was dropped so J2 retains root exports.
