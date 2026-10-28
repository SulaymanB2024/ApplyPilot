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
construction from 78 generic synthetic examples in the source builder. It stores no
weights on disk and uses no downloaded corpus, embedding API, applicant information,
or paid provider. A lexical out-of-distribution check and a 0.45 probability threshold
map weak/new questions to `unknown`.

The comparison baseline is an ordered, auditable keyword matcher (`rules_baseline`).
No external pretrained model was benchmarked: therefore there is no third-party model
release or licence to claim or verify. The implementation and examples are contributed
under this repository's existing AGPL-3.0-only licence. Tiny-transformer performance is
not reported because no genuinely available candidate was downloaded or run.

## Results

Run with `python -m pytest -q tests/test_form_decisions.py` on the committed offline
fixture. Both approaches classified 30/30 fields (100%). Accuracy by slot was:

| Profile slot | Count | Logistic regression | Rules baseline |
|---|---:|---:|---:|
| `contact.first_name` | 8 | 100% | 100% |
| `contact.last_name` | 8 | 100% | 100% |
| `contact.email` | 7 | 100% | 100% |
| `contact.phone` | 7 | 100% | 100% |
| **Overall** | **30** | **100%** | **100%** |

The tie is expected for standard ATS controls and must not be generalized beyond this
tiny sample. Separate synthetic tests exercise contextual graduation-date recognition,
new-question abstention, six common screening decisions, and fail-closed handling of
missing authorization and novel EEO questions.

## Reproduction

```bash
python -m pytest -q tests/test_form_decisions.py
```

The test reads only the committed JSON fixture. Re-fetching source URLs is optional
read-only research, is not part of the test, and must never be changed to POST.

## Integrated use

This remains the thirty one-field Greenhouse API smoke evaluation. The integrated
planner uses classifier scores as review advice; semantic rules and exact-context
human answers authorize values. The separate public DOM corpus contains 744
controls across thirty postings/five ATS families and retains account/challenge
gates. Its source-specific reports under `docs/validation/` supply broader
proposal, coverage and isolated readback measurements. Those layers do not turn
this small smoke score into a general live-fill claim.
