# ApplyPilot probe P8D — enumerated assisted projection with synthetic documents

**Measured:** 2026-10-30 UTC

**Source:** `08f9d12848979eec697798bfb3a13cf4b08599a0` (`claude/coverage-20261028` supplied head)

**Comparisons:** P8 at `c99a099`; P8C at `17baf704f32cb5931127000e519a8a9e8d39d40f`

**Applicant:** fictional `synthetic-applicant-v2.json` and its generated synthetic documents only

**Outcome:** five guarded, read-only assisted projections measured after actively opening and reading dropdowns; nothing was typed, selected, uploaded, or submitted.

## Method and safety boundary

The environment was installed exactly as `benchmarks/public_postings/remeasure_cloud.sh` installs it:
`libnss3-tools`, `pip install -e '.[dev]'`, and Playwright Chromium with system dependencies. Chromium
was `156.0.8078.4`.

As in P8, Chromium first rejected the intercepted public connection with
`ERR_CERT_AUTHORITY_INVALID`. Only the VM's public OpenAI egress root was then added to Chromium's active
NSS database. A strict-TLS public Greenhouse GET returned 200, while a local HTTPS server using an
unrelated self-signed certificate remained rejected with `ERR_CERT_AUTHORITY_INVALID`. The owned NSS
entry was removed after the passes and its absence was verified. TLS verification was never disabled.

Each posting received a fresh anonymous browser context with service workers blocked. Every non-GET
request was aborted, WebSockets and popup windows were closed, and a submit interceptor remained active.
The pass loaded each public page, called
`AutofillEngine(page, AutofillSettings(dry_run=True)).enumerate_options(engine.discover())`, and opened and
closed eligible menus solely to read their displayed options. It did not type search text or applicant
data, select an option, upload a file, click a submission control, or submit. There were zero intercepted
submit attempts. No account was created and no CAPTCHA or bot check was encountered or handled.

The enumerated fields were planned with
`FormAssistant(assisted=AssistedPolicy(use_configured_llm=False))`, the v2 fictional profile, a
`JobContext` carrying the supplied posting location, and
`documents=synthetic_documents(Path('/tmp/p8d/documents'))`, matching the hosted runner's
`--synthetic-documents` input. The result is `assisted_metric(plan.to_dict()["fields"])`: tiers 1–4 over
all discovered fields, with tier 5 reported separately. Tier-0 fields remain in the denominator but are
neither counted as tiers 1–4 nor tier 5.

All pages returned HTTP 200 and exposed controls, including Anthropic, so no row is N/A. The guard was
not relaxed. The passes aborted 1, 1, 6, 1, and 1 non-GET requests respectively, in posting order. The
field export is `docs/validation/p8d-fields.json`; it contains no planned values. At 76,122 bytes it is
under 400 KB, so no options were truncated. “No options after enumeration” counts every discovered field
whose captured `options` list remained empty, including controls such as text inputs and file inputs that
do not normally have choices.

## Results

| Posting | P8 assisted tiers 1–4 / all | P8C assisted tiers 1–4 / all | P8D enumerated tiers 1–4 / all | P8D tier 5 (labels) | Fields with no options after enumeration |
|---|---:|---:|---:|---|---:|
| [Instawork — Product Operations Analyst](https://job-boards.greenhouse.io/instawork/jobs/4583589006) | 12 / 15 (80.0%) | 12 / 15 (80.0%) | 14 / 15 (93.3%) | 1 — `Are you 18 years of age or older? *` | 10 |
| [Anthropic — Business Systems Analyst, GTM Systems](https://job-boards.greenhouse.io/anthropic/jobs/5436196008) | N/A (0 controls exposed read-only) | 17 / 25 (68.0%) | 19 / 25 (76.0%) | 6 — `Are you open to working in-person in one of our offices 25% of the time? *`; `AI Policy for Application *`; `Are you open to relocation for this role? *`; `Have you ever interviewed at Anthropic before? *`; `Please read the arbitration agreement below *`; `Agreement to Arbitrate *` | 13 |
| [Datadog — GTM Strategy/Operations Associate](https://job-boards.greenhouse.io/datadog/jobs/8171303) | 11 / 19 (57.9%) | 12 / 19 (63.2%) | 18 / 19 (94.7%) | 1 — `I certify that the information provided in this application is true and correct to the best of my knowledge. I understand that any false statements or omissions may result in disqualification from employment consideration or, if employed, in termination. *` | 11 |
| [Scale AI — Machine Learning Research Intern, Summer 2027](https://job-boards.greenhouse.io/scaleai/jobs/4735665005) | 16 / 21 (76.2%) | 16 / 21 (76.2%) | 18 / 21 (85.7%) | 3 — `Start date year *`; `I confirm my availability for a Summer 2027 (May/June start) Internship *`; `I'm a current student aiming to complete my degree in either Fall 2027 or Spring 2028. *` | 15 |
| [TPG — Y Analytics Data Analytics and Reporting Research Assistant, Internship](https://job-boards.greenhouse.io/tpgcareers/jobs/8034245003) | 16 / 21 (76.2%) | 17 / 21 (81.0%) | 18 / 21 (85.7%) | 3 — `Start date month *`; `Start date year *`; `Describe a data analysis project you’ve worked on in the past, whether in school or professionally. What was the goal of the project, how did you approach it, and what was your outcome? What technical tools did you use, and what challenges did you face? *` | 17 |
