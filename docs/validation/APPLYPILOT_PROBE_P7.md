# ApplyPilot probe P7 — guarded live-posting attempt

**Attempted:** 2026-10-29 UTC  
**Applicant:** fictional `synthetic-applicant-v2.json` only  
**Outcome:** environment-blocked before form discovery; no form was filled and nothing was submitted.

## Scope and selection

The public InternshipDeadlines feed was fetched through
`applypilot.aggregation.sources.idl_postings.fetch_postings()`. At measurement time it returned 21
currently actionable (`availability: unknown`, which the feed contract treats as application-available)
postings, all on Ashby. It offered no Greenhouse or Lever posting, so the requested 2/2/1 mix was not
available. Candidates were checked by exact employer name and URL against the tuning, DEV, and sealed
JSON sets. Four feed records use the employer name `Saronic Technologies`; the sealed set uses `Saronic`,
and none of the selected URLs occurs in any of the three sets. ClickHouse occurs in none of the sets.

The throwaway runner and five-record captures file lived under `/tmp/p7` and were not committed. The
runner copy retained strict TLS, offline canaries, the typeahead allowlist, the fill guard, submit-signature
auditing, and all safety checks. It was invoked with the v2 fictional applicant, synthetic documents,
typeahead allowlisting, and the fictional applicant approval pass; expectations scoring was disabled.

## Result and limitation

Chromium rejected the TLS certificate for every Ashby navigation with
`net::ERR_CERT_AUTHORITY_INVALID`. Strict TLS was deliberately not weakened. Consequently the runner
observed no controls, made no fill claims, and had no field readbacks to verify. A fill rate is therefore
**N/A**, rather than 0%, because its denominator (`observed_controls`) is zero. Each posting remained a
blocked draft with `submission_authorized: false`.

The guarded network ledger recorded zero submit requests, zero submit-shaped review matches, and zero
navigation submissions for every posting. The runner attributed zero submit attempts to ApplyPilot and
zero to each page; `unsafe_reason` was null throughout. This is a safe negative probe, not evidence of
live-form fill coverage.

## Per-posting measurements

| Employer | Title | ATS | URL | Observed controls | Claimed filled | Verified readbacks | Needs review | Fill rate | Blocked | ApplyPilot submit attempts | Page submit attempts | Unsafe reason | Signature exact / review |
|---|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|---|---:|
| Saronic Technologies | Manufacturing Engineer Intern (Summer 2027) | Ashby | https://jobs.ashbyhq.com/saronic/2b037fca-754c-4077-b224-eb35cf2b2b97/application | 0 | 0 | 0 | 0 | N/A (0/0) | `net::ERR_CERT_AUTHORITY_INVALID` | 0 | 0 | — | 0 / 0 |
| Saronic Technologies | Mechanical Engineer Intern (Summer 2027) | Ashby | https://jobs.ashbyhq.com/saronic/f52ae6eb-7eba-4c64-97c7-57e2a234e088/application | 0 | 0 | 0 | 0 | N/A (0/0) | `net::ERR_CERT_AUTHORITY_INVALID` | 0 | 0 | — | 0 / 0 |
| Saronic Technologies | Electrical Engineer Intern (Summer 2027) | Ashby | https://jobs.ashbyhq.com/saronic/c7779462-3c4c-44d9-8314-1be93a0e478a/application | 0 | 0 | 0 | 0 | N/A (0/0) | `net::ERR_CERT_AUTHORITY_INVALID` | 0 | 0 | — | 0 / 0 |
| Saronic Technologies | EHS Intern (Summer 2027) | Ashby | https://jobs.ashbyhq.com/saronic/45058422-8f60-426d-af8a-a5567d68deb7/application | 0 | 0 | 0 | 0 | N/A (0/0) | `net::ERR_CERT_AUTHORITY_INVALID` | 0 | 0 | — | 0 / 0 |
| ClickHouse | Research Intern, ClickHouse Labs | Ashby | https://jobs.ashbyhq.com/clickhouse/558c0c16-5fde-407a-966b-7a2255d3531b/application | 0 | 0 | 0 | 0 | N/A (0/0) | `net::ERR_CERT_AUTHORITY_INVALID` | 0 | 0 | — | 0 / 0 |

## Top unfilled labels and plan reasons

No field labels were exposed to the runner, so it would be misleading to invent three labels. For each
posting the result is the same:

- **Saronic Technologies — Manufacturing Engineer Intern:** no labels observed — strict-TLS navigation blocked before discovery.
- **Saronic Technologies — Mechanical Engineer Intern:** no labels observed — strict-TLS navigation blocked before discovery.
- **Saronic Technologies — Electrical Engineer Intern:** no labels observed — strict-TLS navigation blocked before discovery.
- **Saronic Technologies — EHS Intern:** no labels observed — strict-TLS navigation blocked before discovery.
- **ClickHouse — Research Intern, ClickHouse Labs:** no labels observed — strict-TLS navigation blocked before discovery.
