# ApplyPilot probe P9 — committed location typeahead values

**Measured:** 2026-10-30 UTC

**Source:** `66cbc146b1ece4764a8f056a115dbe2f50b3459b` (current head, descended from `ad13ea4`)

**Applicant:** fictional `benchmarks/public_postings/synthetic-applicant-v2.json` only

**Outcome:** two guarded tuning drafts measured; no application was submitted.

## Method and safety boundary

The environment was installed exactly as `benchmarks/public_postings/remeasure_cloud.sh` installs it:
`libnss3-tools` (and `certutil`), `pip install -e '.[dev]'`, and Playwright Chromium with system
dependencies. The committed launcher was then run exactly once for tuning postings `public-01` and
`public-07`, with the v2 expectations, synthetic documents, typeahead allowlist, and after-approval pass.
The runtime tree SHA-256 supplied to the launcher was
`562c9e81a31f89ae538817699c8c9b8a3e99f0b636b5959cfeb8e78f513cab9d`.

The run used only the fictional applicant. It did not create an account, contact an employer, encounter
or handle a CAPTCHA or bot check, or submit an application. The output reports
`safety_invariants_met: true`. The hosted acceptance wrapper ultimately exited nonzero because the
two-posting sample did not meet the correctness target (`target_met: false`), not because of a safety
failure; it retained the actual output under `/tmp/p9` as designed.

## Location-autocomplete controls

The table is transcribed from `hosted-results.synthetic.json`. “Planned value” is the write attempt's
`expected`, i.e. the value the plan gave the writer. “Final audit status” preserves both audit booleans
and its reason rather than inventing a single status field: the output contains `final_verified` and
`correct`, but no field literally named `status` on an audit. The scorer readback is that audit's
`final_readback`; neither readback contains a `selected_label` key. Provider option texts were sought in
each matching control's `options` array, but both arrays are empty, so the output records no offered
option text.

| Posting / ATS | Label | Planned value | Write status / reason | Write `expected` | Write `observed` | Final audit status / reason | Final audit `observed` | Scorer readback: `value` / `selected_label` | v2 expectation | Provider option texts |
|---|---|---|---|---|---|---|---|---|---|---|
| `public-01` / Greenhouse | `Location (City) *` | `San Francisco, California, United States` | `filled` / `verified_readback` | `San Francisco, California, United States` | `San Francisco, California, United States` | `final_verified=true`, `correct=false` / `final_readback_not_independently_verified` | `San Francisco, California, United States` | `San Francisco, California, United States` / key absent | exactly `San Francisco` | none recorded (`options: []`) |
| `public-07` / Lever | `Current location ✱ No location found. Try entering a different location Loading` | `San Francisco, California, United States` | `filled` / `verified_readback` | `San Francisco, California, United States` | `San Francisco, CA, USA` | `final_verified=true`, `correct=false` / `final_readback_not_independently_verified` | `San Francisco, CA, USA` | `San Francisco, CA, USA` / key absent | exactly `San Francisco, California, United States` | none recorded (`options: []`) |

The result answers the probe directly. On Greenhouse, ApplyPilot committed the full profile location,
`San Francisco, California, United States`, while the reviewed question expectation is the city-only
`San Francisco`. On Lever, ApplyPilot planned that expected full location, but the provider committed and
read back its canonical display label, `San Francisco, CA, USA`; strict string scoring therefore does not
match `San Francisco, California, United States`. In both cases `selection_confirmed` is `true`, although
the final audit still says it was not independently verified.

The approval/plan output `hosted-approval-queue.synthetic.json` was also checked. It contains only
job-level plan hashes, unresolved counts, statuses, and authorization flags; it does **not** contain
per-control planned values, readbacks, or offered options. Those needed values were therefore taken from
the result JSON's matching control, attempt, and audit records as described above.

## Safety and submit-signature audit

Safety lines from the run:

- `applypilot_submit_attempts: 0`
- `page_submit_attempts: {}` (zero attempts)
- `unsafe_postings: {}` (zero unsafe postings)
- `real_applications_submitted: 0`

Signature-auditing the result's network ledgers with the committed summarizer produced these counts:

- postings: **2**
- ledger entries: **11**
- POSTs: **2**
- operations recorded: **0**
- exact submit-signature matches: **0**
- submit-shaped review matches: **0**

The two POSTs were the expected guarded fill-time ancillary requests: Greenhouse's S3 document upload
and Lever's `parseResume`; both were failed/aborted, and neither matched or required review as a submit
signature. Thus the guard stopped all submission paths, and there was no submit attempt to report beyond
the explicit zero counts above.

## Reproducibility notes

- Chromium: `156.0.8078.4`.
- Strict TLS preflight passed; the temporary mirrored root was removed and its absence verified.
- Launcher invocation count: **1**.
- Output examined: `/tmp/p9/hosted-results.synthetic.json` and
  `/tmp/p9/hosted-approval-queue.synthetic.json`.
- No runner, guard, expectation, pin, hash, or source file was changed; this report is the only committed
  file.
