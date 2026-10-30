# ApplyPilot probe P8B — assisted projection re-measure

**Measured:** 2026-10-30 UTC

**Source:** `109c1e4e03e1ec21c6030f8b471091086131acb2` (`claude/coverage-20261028` launch head)

**Comparison:** P8 at `c99a099`

**Applicant:** fictional `synthetic-applicant-v2.json` only

**Outcome:** five guarded, read-only assisted projections measured; nothing was typed, selected, or submitted.

## Method and safety boundary

The environment was installed exactly as `benchmarks/public_postings/remeasure_cloud.sh` installs it:
`libnss3-tools`, `pip install -e '.[dev]'`, and Playwright Chromium with system dependencies. Chromium
was `156.0.8078.4`.

As in P8, a temporary NSS database first demonstrated that Chromium rejected the intercepted public
connection with `ERR_CERT_AUTHORITY_INVALID`. Only the VM's public OpenAI egress root was then copied into
that database. A strict-TLS public Greenhouse GET returned 200, while a local HTTPS server using an
unrelated self-signed certificate remained rejected with `ERR_CERT_AUTHORITY_INVALID`. The owned NSS
entry was removed after the passes and its absence was verified. TLS verification was never disabled.

Each posting received a fresh anonymous browser context. Every non-GET request was aborted, WebSockets
were closed, and popup windows were closed. The pass only loaded the public page and discovered controls;
it did not type, select, upload, click a submission control, or submit. Fields were planned with
`FormAssistant(assisted=AssistedPolicy(use_configured_llm=False))`, the v2 fictional profile, and a
`JobContext` carrying the supplied posting location. The result is
`assisted_metric(plan.to_dict()["fields"])`: tiers 1–4 over every discovered field, with tier 5 reported
separately. Tier-0 fields remain in the denominator but are neither counted as tiers 1–4 nor tier 5.

Unlike P8, Anthropic's read-only surface at this measurement exposed 25 controls even though its one
non-GET request was aborted, so it is measured rather than reported as N/A. The guard was not relaxed.
The five passes aborted 0, 1, 6, 1, and 0 non-GET requests respectively, in posting order, and observed
no WebSockets.

## Results

| Posting | P8 assisted tiers 1–4 / all | P8B assisted tiers 1–4 / all | P8B tier 5 (labels) |
|---|---:|---:|---|
| [Instawork — Product Operations Analyst](https://job-boards.greenhouse.io/instawork/jobs/4583589006) | 12 / 15 (80.0%) | 11 / 15 (73.3%) | 2 — `Resume/CV *`; `Are you 18 years of age or older? *` |
| [Anthropic — Business Systems Analyst, GTM Systems](https://job-boards.greenhouse.io/anthropic/jobs/5436196008) | N/A (0 controls exposed read-only) | 17 / 25 (68.0%) | 3 — `Have you ever interviewed at Anthropic before? *`; `Please read the arbitration agreement below *`; `Agreement to Arbitrate *` |
| [Datadog — GTM Strategy/Operations Associate](https://job-boards.greenhouse.io/datadog/jobs/8171303) | 11 / 19 (57.9%) | 12 / 19 (63.2%) | 4 — `I certify that the information provided in this application is true and correct to the best of my knowledge. I understand that any false statements or omissions may result in disqualification from employment consideration or, if employed, in termination. *`; `I understand my application will be processed in accordance with Datadog’s Candidate Privacy Policy. *`; `In what cities are you available to work? *`; `Please select all the languages you speak fluently. *` |
| [Scale AI — Machine Learning Research Intern, Summer 2027](https://job-boards.greenhouse.io/scaleai/jobs/4735665005) | 16 / 21 (76.2%) | 15 / 21 (71.4%) | 2 — `Resume/CV *`; `Start date year *` |
| [TPG — Y Analytics Data Analytics and Reporting Research Assistant, Internship](https://job-boards.greenhouse.io/tpgcareers/jobs/8034245003) | 16 / 21 (76.2%) | 16 / 21 (76.2%) | 3 — `Resume/CV *`; `Start date year *`; `Describe a data analysis project you’ve worked on in the past, whether in school or professionally. What was the goal of the project, how did you approach it, and what was your outcome? What technical tools did you use, and what challenges did you face? *` |
