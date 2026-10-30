# ApplyPilot probe P8E — enumerated assisted projection at supplied head

**Measured:** 2026-10-30 UTC

**Source:** `b1890c9500e1c32bbcba85ed27b75312247dfc10` (`claude/coverage-20261028` supplied head)

**Comparisons:** P8 at `c99a099`; P8D at `08f9d12848979eec697798bfb3a13cf4b08599a0`

**Applicant:** fictional `synthetic-applicant-v2.json` and its generated synthetic documents only

**Outcome:** five guarded, read-only assisted projections measured after actively opening and reading dropdowns; nothing was typed, selected, uploaded, or submitted.

## Method and safety boundary

Before any other work, `git rev-parse HEAD` returned the required
`b1890c9500e1c32bbcba85ed27b75312247dfc10`. The environment was then installed exactly as
`benchmarks/public_postings/remeasure_cloud.sh` installs it: `libnss3-tools`,
`pip install -e '.[dev]'`, and Playwright Chromium with system dependencies. Chromium was
`156.0.8078.4`.

As in P8, Chromium first rejected the intercepted public connection with
`ERR_CERT_AUTHORITY_INVALID`. Only the VM's public OpenAI egress root was then added to Chromium's active
NSS database. A strict-TLS public Greenhouse GET returned 200, while a local HTTPS server using an
unrelated self-signed certificate remained rejected with `ERR_CERT_AUTHORITY_INVALID`. The owned NSS
entry was removed after the passes and its absence was verified. TLS verification was never disabled.

Each posting received a fresh anonymous browser context with service workers blocked. Every non-GET
request was aborted, WebSockets and popup windows were closed, and a submit interceptor remained active.
The pass loaded each public page, then called
`AutofillEngine(page, AutofillSettings(dry_run=True)).enumerate_options(engine.discover())`. It opened and
closed eligible menus solely to read their displayed options. It did not type search text or applicant
data, select an option, upload a file, click a submission control, or submit. There were zero intercepted
submit attempts. No account was created and no CAPTCHA or bot check was encountered or handled.

The enumerated fields were planned with
`FormAssistant(assisted=AssistedPolicy(use_configured_llm=False))`, the v2 fictional profile, a
`JobContext` carrying the supplied posting location, and
`documents=synthetic_documents(Path('/tmp/p8e/documents'))`, matching the hosted runner's
`--synthetic-documents` input. The result is `assisted_metric(plan.to_dict()["fields"])`: tiers 1–4 over
all discovered fields, with tier 5 reported separately. Tier-0 fields remain in the denominator but are
neither counted as tiers 1–4 nor tier 5.

All pages returned HTTP 200 and exposed controls, including Anthropic, so no row is N/A. The guard was
not relaxed. The passes aborted 1, 1, 4, 1, and 1 non-GET requests respectively, in posting order. The
field export is `docs/validation/p8e-fields.json`; it contains no planned values. At 76,151 bytes it is
under 400 KB, so no options were truncated. “No options after enumeration” counts every discovered field
whose captured `options` list remained empty, including controls such as text inputs and file inputs that
do not normally have choices.

## Results

| Posting | P8 assisted tiers 1–4 / all | P8D assisted tiers 1–4 / all | P8E tiers 1–4 / all | P8E tier 5 (labels) | Fields with no options after enumeration |
|---|---:|---:|---:|---|---:|
| [Instawork — Product Operations Analyst](https://job-boards.greenhouse.io/instawork/jobs/4583589006) | 12 / 15 (80.0%) | 14 / 15 (93.3%) | 14 / 15 (93.3%) | 1 — `Are you 18 years of age or older? *` | 10 |
| [Anthropic — Business Systems Analyst, GTM Systems](https://job-boards.greenhouse.io/anthropic/jobs/5436196008) | N/A (0 controls exposed read-only) | 19 / 25 (76.0%) | 21 / 25 (84.0%) | 4 — `AI Policy for Application *`; `Have you ever interviewed at Anthropic before? *`; `Please read the arbitration agreement below *`; `Agreement to Arbitrate *` | 13 |
| [Datadog — GTM Strategy/Operations Associate](https://job-boards.greenhouse.io/datadog/jobs/8171303) | 11 / 19 (57.9%) | 18 / 19 (94.7%) | 16 / 19 (84.2%) | 3 — `I certify that the information provided in this application is true and correct to the best of my knowledge. I understand that any false statements or omissions may result in disqualification from employment consideration or, if employed, in termination. *`; `In what cities are you available to work? *`; `Please select all the languages you speak fluently. *` | 11 |
| [Scale AI — Machine Learning Research Intern, Summer 2027](https://job-boards.greenhouse.io/scaleai/jobs/4735665005) | 16 / 21 (76.2%) | 18 / 21 (85.7%) | 20 / 21 (95.2%) | 1 — `Start date year *` | 15 |
| [TPG — Y Analytics Data Analytics and Reporting Research Assistant, Internship](https://job-boards.greenhouse.io/tpgcareers/jobs/8034245003) | 16 / 21 (76.2%) | 18 / 21 (85.7%) | 18 / 21 (85.7%) | 3 — `Start date month *`; `Start date year *`; `Describe a data analysis project you’ve worked on in the past, whether in school or professionally. What was the goal of the project, how did you approach it, and what was your outcome? What technical tools did you use, and what challenges did you face? *` | 17 |
