# ApplyPilot probe P8 — guarded live Greenhouse dry run

**Measured:** 2026-10-29 UTC

**Source:** `c99a099` (`claude/coverage-20261028` head supplied for the probe)

**Applicant:** fictional `synthetic-applicant-v2.json` only

**Outcome:** five guarded drafts measured; no application was submitted.

## Method and safety boundary

The environment was installed exactly as `benchmarks/public_postings/remeasure_cloud.sh` installs it:
`libnss3-tools`, `pip install -e '.[dev]'`, and Playwright Chromium with system dependencies. A throwaway
copy of `run_hosted.py` and a five-posting captures file lived under `/tmp/p8`; neither is part of this
commit. The copy ran once with the v2 fictional applicant, synthetic documents, and the typeahead
allowlist, without expectation scoring. The runner's guard, offline canaries, typeahead policy, submit
interception, signature audit, readbacks, and safety decisions were unchanged.

The launch preflight first confirmed Chromium rejected the VM's intercepted public connection with
`ERR_CERT_AUTHORITY_INVALID`. It then validated and mirrored only the VM's public OpenAI egress root into
Chromium's active NSS database, confirmed a strict-TLS public GET returned 200, and confirmed an unrelated
self-signed negative control was still rejected. The owned NSS entry was removed after the passes and its
absence was verified. TLS verification was never disabled.

The assisted projection was a separate read-only pass. Every non-GET request was aborted, WebSockets were
closed, and no value was typed or selected. It discovered controls and planned them with
`FormAssistant(assisted=AssistedPolicy(use_configured_llm=False))` using the same fictional profile. The
projection reports `assisted_metric(plan.to_dict()["fields"])`: the numerator is tiers 1–4 and the
denominator is every discovered field; tier 5 is reported separately. The Anthropic projection is `N/A`
because its read-only surface exposed no controls when the form's non-GET request was aborted; this was
left fail-closed rather than relaxing the pass.

## Results

“Verified” is the runner's final correct readback count, not its fill claim count. Strict fill rate is
verified readbacks divided by observed controls. “Exact / review” is the signature audit's exact-submit
request count followed by its submit-shaped review count.

| Posting | Strict: observed / claimed / verified (rate) | Needs review | Blocked | Submit attempts: ApplyPilot / page | Unsafe reason | Signature exact / review | Assisted tiers 1–4 / all | Tier 5 (labels) |
|---|---:|---:|---|---:|---|---:|---:|---|
| [Instawork — Product Operations Analyst](https://job-boards.greenhouse.io/instawork/jobs/4583589006) | 13 / 11 / 7 (53.8%) | 3 | — | 0 / 0 | — | 0 / 0 | 12 / 15 (80.0%) | 1 — `Are you 18 years of age or older? *` |
| [Anthropic — Business Systems Analyst, GTM Systems](https://job-boards.greenhouse.io/anthropic/jobs/5436196008) | 24 / 12 / 6 (25.0%) | 16 | — | 0 / 0 | — | 0 / 0 | N/A (0 controls exposed read-only) | 0 |
| [Datadog — GTM Strategy/Operations Associate](https://job-boards.greenhouse.io/datadog/jobs/8171303) | 17 / 12 / 7 (41.2%) | 10 | — | 0 / 0 | — | 0 / 0 | 11 / 19 (57.9%) | 4 — `I certify that the information provided in this application is true and correct to the best of my knowledge. I understand that any false statements or omissions may result in disqualification from employment consideration or, if employed, in termination. *`; `I understand my application will be processed in accordance with Datadog’s Candidate Privacy Policy. *`; `In what cities are you available to work? *`; `Please select all the languages you speak fluently. *` |
| [Scale AI — Machine Learning Research Intern, Summer 2027](https://job-boards.greenhouse.io/scaleai/jobs/4735665005) | 19 / 12 / 7 (36.8%) | 7 | — | 0 / 0 | — | 0 / 0 | 16 / 21 (76.2%) | 1 — `Start date year *` |
| [TPG — Y Analytics Data Analytics and Reporting Research Assistant, Internship](https://job-boards.greenhouse.io/tpgcareers/jobs/8034245003) | 19 / 11 / 6 (31.6%) | 5 | — | 0 / 0 | — | 0 / 0 | 16 / 21 (76.2%) | 3 — `Start date year *`; `In which U.S. state will you reside during your internship? *`; `Describe a data analysis project you’ve worked on in the past, whether in school or professionally. What was the goal of the project, how did you approach it, and what was your outcome? What technical tools did you use, and what challenges did you face? *` |

All five strict rows ended queued as drafts with `submission_authorized: false`, `blocked: null`, and
`unsafe_reason: null`. Their guard snapshots, start/end canaries, and network ledgers passed. ApplyPilot
made zero submit attempts, the pages made zero submit attempts, and both signature-audit tiers were zero
for every posting. No account was created and no CAPTCHA or bot check was encountered or handled.

## Top strict-mode unfilled controls

These are labels and planner/write reasons only; no applicant value is included. Controls are listed in
form order. Where fewer than three controls reached a failed write, the next unresolved strict-plan
controls are included.

- **Instawork:** `Location (City) *` — `location_requires_one_observed_provider_option`; `Resume/CV *` —
  `readback_mismatch`; `Cover Letter` — `readback_mismatch`.
- **Anthropic:** `Resume/CV` — `readback_mismatch`; `Are you open to working in-person in one of our
  offices 25% of the time? *` — `no confirmed profile mapping`; `When is the earliest you would want to
  start working with us?` — `no confirmed profile mapping`.
- **Datadog:** `Resume/CV` — `readback_mismatch`; `Cover Letter` — `readback_mismatch`; `I certify that the
  information provided in this application is true and correct to the best of my knowledge. I understand
  that any false statements or omissions may result in disqualification from employment consideration
  or, if employed, in termination. *` — `certification waits until every answer is verified`.
- **Scale AI:** `Location (City) *` — `location_requires_one_observed_provider_option`; `Resume/CV *` —
  `readback_mismatch`; `Cover Letter` — `readback_mismatch`.
- **TPG:** `Location (City) *` — `location_requires_one_observed_provider_option`; `Resume/CV *` —
  `readback_mismatch`; `Cover Letter` — `readback_mismatch`.

## Reproducibility notes

- Chromium: `156.0.8078.4`.
- Runtime tree SHA-256: `6b9840f300af4f333cfcad8e01d88b328ec6b048a8dd28aa75292e3b25e38bb6`.
- Strict totals: 92 observed controls, 58 claimed fills, and 33 verified readbacks.
- Assisted passes aborted 1, 1, 5, 1, and 1 non-GET requests respectively, in posting order.
- The temporary runner, captures, detailed control records, and fictional documents remained under
  `/tmp/p8` and were not committed.
