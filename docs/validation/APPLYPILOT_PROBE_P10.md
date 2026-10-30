# ApplyPilot probe P10 — remaining location typeahead readbacks

**Measured:** 2026-10-30 UTC

**Source:** `c110adb` (current head; P9 report atop runtime source `66cbc146b1ece4764a8f056a115dbe2f50b3459b`)

**Applicant:** fictional `benchmarks/public_postings/synthetic-applicant-v2.json` only

**Outcome:** eleven guarded public drafts measured in two launcher invocations; no application was
submitted.

## Method and safety boundary

The environment was installed exactly as `benchmarks/public_postings/remeasure_cloud.sh` installs it:
`libnss3-tools` (and `certutil`), `pip install -e '.[dev]'`, and Playwright Chromium with system
dependencies. Chromium was `156.0.8078.4`. The runtime tree SHA-256 computed by the committed runner was
`562c9e81a31f89ae538817699c8c9b8a3e99f0b636b5959cfeb8e78f513cab9d`.

The committed launcher was run exactly twice with the P9 applicant, v2 expectations, synthetic
documents, typeahead allowlist, and after-approval pass: once for the seven requested tuning IDs under
`/tmp/p10-tuning`, and once for the four requested DEV IDs under `/tmp/p10-dev`. Both strict-TLS
preflights passed, both temporary mirrored roots were removed and verified absent, and each receipt
records exactly one hosted invocation. Each wrapper ultimately exited 1 only because its selected
sample missed the 90% acceptance target (`target_met: false`); the underlying hosted runner exited 0
and both receipts record `safety_invariants_met: true`.

Only the fictional applicant was used. No account was created, no employer was contacted, and no
CAPTCHA or bot check was encountered or handled. Nothing was submitted. The tuning and DEV result
files respectively record:

- `applypilot_submit_attempts: 0` and `0`;
- `page_submit_attempts: {}` and `{}` (zero attempts);
- `unsafe_postings: {}` and `{}` (zero unsafe postings);
- `real_applications_submitted: 0` and `0`.

Thus there was no submit attempt to report. The guard stopped every submission path, and every posting
records both `guard_verified: true` and `safety_verified: true`.

Signature-auditing the two result network ledgers with the committed summarizer produced:

| Run | Postings | Ledger entries | POSTs | Operations recorded | Exact submit-signature matches | Submit-shaped review matches |
|---|---:|---:|---:|---:|---:|---:|
| tuning | 7 | 65 | 20 | 0 | 0 | 0 |
| DEV | 4 | 20 | 4 | 0 | 0 | 0 |

## What the employer would receive

For the ten successfully filled current-city controls, the final recorded page value is the text in
the table's “Committed text” column. The corresponding final readback also records
`selection_confirmed: true`; that is the runner's evidence that a provider option, rather than merely
free text, was committed. `heldout-16` was not filled in this run, and its result has no final audit.
The three additional `public-04` controls that discovery typed as `location-autocomplete` were also not
filled and have no final audits.

The result JSON does **not** record a hidden location field, provider selection token, or a key such as
Lever's `selectedLocation`. Consequently it cannot establish whether such a hidden value was non-empty
or changed at commit, and this report does not infer either fact. This was checked without another run
or added logging: across each posting's final `attempts`, `audits`/`final_readback`, `member_readbacks`,
`blank_readbacks`, `controls`, and the posting-level `snapshot` result. The last is only the string
`"verified"`, not serialized page state. The approval-queue JSON was also checked; as in P9, it contains
job-level plan metadata rather than hidden form values or selection tokens.

## Per-control readback and verdict

“Planned” is the attempt's `expected`. “Final” gives the audit's `final_verified`, `correct`, and
`final_readback`; `—` means no audit was emitted. “v2 expectation” is the independently reviewed
expectation for the control's normalized question. The three non-city `public-04` rows are included
because the run literally classified them as `location-autocomplete`, even though their labels and v2
expectations show that they are a school and two authorization questions. Verdicts apply the requested
rule to the committed text; all ten provider-canonical city values name San Francisco, California/CA,
and United States/USA and are therefore “same place, other wording.”

| Posting / ATS | Label | Planned | Write status / reason / `observed` | Final: `final_verified`; `correct`; `final_readback` | v2 expectation | Committed text | Verdict |
|---|---|---|---|---|---|---|---|
| `public-02` / Greenhouse | `Location (City) *` | `San Francisco, California, United States` | `filled` / `verified_readback` / `San Francisco, California, United States` | `true`; `false`; `{found: true, value: "San Francisco, California, United States", selection_confirmed: true}` | `San Francisco` | `San Francisco, California, United States` | same place, other wording |
| `public-03` / Greenhouse | `Location (City) *` | `San Francisco, California, United States` | `filled` / `verified_readback` / `San Francisco, California, United States` | `true`; `false`; `{found: true, value: "San Francisco, California, United States", selection_confirmed: true}` | `San Francisco` | `San Francisco, California, United States` | same place, other wording |
| `public-04` / Greenhouse | `Location (City) *` | `San Francisco, California, United States` | `filled` / `verified_readback` / `San Francisco, California, United States` | `true`; `false`; `{found: true, value: "San Francisco, California, United States", selection_confirmed: true}` | `San Francisco` | `San Francisco, California, United States` | same place, other wording |
| `public-04` / Greenhouse | `School *` | `University of Oxford` | `needs_review` / `location_requires_one_observed_provider_option` / `null` | — | `University of Oxford` | — | not filled |
| `public-04` / Greenhouse | `Are you authorized to work in the location(s) you selected in your previous response? *` | `San Francisco, California, United States` | `needs_review` / `location_requires_one_observed_provider_option` / `null` | — | `Yes` | — | not filled |
| `public-04` / Greenhouse | `Will you require Stripe to sponsor you for a work permit now or in the future for the location(s) you selected in in your previous response? *` | `San Francisco, California, United States` | `needs_review` / `location_requires_one_observed_provider_option` / `null` | — | `No` | — | not filled |
| `public-09` / Lever | `Current location ✱ No location found. Try entering a different location Loading` | `San Francisco, California, United States` | `filled` / `verified_readback` / `San Francisco, CA, USA` | `true`; `false`; `{found: true, value: "San Francisco, CA, USA", selection_confirmed: true}` | `San Francisco, California, United States` | `San Francisco, CA, USA` | same place, other wording |
| `public-10` / Lever | `Current location ✱ No location found. Try entering a different location Loading` | `San Francisco, California, United States` | `filled` / `verified_readback` / `San Francisco, CA, USA` | `true`; `false`; `{found: true, value: "San Francisco, CA, USA", selection_confirmed: true}` | `San Francisco, California, United States` | `San Francisco, CA, USA` | same place, other wording |
| `public-11` / Lever | `Current location ✱ No location found. Try entering a different location Loading` | `San Francisco, California, United States` | `filled` / `verified_readback` / `San Francisco, CA, USA` | `true`; `false`; `{found: true, value: "San Francisco, CA, USA", selection_confirmed: true}` | `San Francisco, California, United States` | `San Francisco, CA, USA` | same place, other wording |
| `public-12` / Lever | `Current location ✱ No location found. Try entering a different location Loading` | `San Francisco, California, United States` | `filled` / `verified_readback` / `San Francisco, CA, USA` | `true`; `false`; `{found: true, value: "San Francisco, CA, USA", selection_confirmed: true}` | `San Francisco, California, United States` | `San Francisco, CA, USA` | same place, other wording |
| `heldout-14` / Lever | `Current location ✱ No location found. Try entering a different location Loading` | `San Francisco, California, United States` | `filled` / `verified_readback` / `San Francisco, CA, USA` | `true`; `false`; `{found: true, value: "San Francisco, CA, USA", selection_confirmed: true}` | `San Francisco, California, United States` | `San Francisco, CA, USA` | same place, other wording |
| `heldout-15` / Lever | `Current location No location found. Try entering a different location Loading` | `San Francisco, California, United States` | `filled` / `verified_readback` / `San Francisco, CA, USA` | `true`; `false`; `{found: true, value: "San Francisco, CA, USA", selection_confirmed: true}` | `San Francisco, California, United States` | `San Francisco, CA, USA` | same place, other wording |
| `heldout-16` / Lever | `Current location ✱ San Francisco, CA, USA San Francisco, Agusan Del Sur, Caraga, PHL San Francisco, San Justo, Córdoba, ARG San Francisco, Petén, GTM San Francisco, Maracaibo, San Francisco, Zulia, VEN No location found. Try entering a different location Loading` | `San Francisco, California, United States` | `needs_review` / `location_requires_one_observed_provider_option` / `null` | — | `San Francisco, California, United States` | — | not filled |
| `heldout-18` / Lever | `Current location No location found. Try entering a different location Loading` | `San Francisco, California, United States` | `filled` / `verified_readback` / `San Francisco, CA, USA` | `true`; `false`; `{found: true, value: "San Francisco, CA, USA", selection_confirmed: true}` | `San Francisco, California, United States` | `San Francisco, CA, USA` | same place, other wording |
