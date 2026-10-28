<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# Standing answers Sulayman gives once

ApplyPilot is meant to run with nobody present. Everything below goes in the
`standing`, `eeo` and `screening` sections of your local `profile.json`. It
stays on your Mac and out of git. Anything you leave empty stays with you
(held or in review), never guessed. Counts are from the 30-posting measure
(590 fields).

## 1. Consent decisions: one yes/no per kind (19 fields)

```json
"standing": {"consents": {
  "attestation": true,
  "privacy_acknowledgement": true,
  "arbitration": true,
  "recording_consent": false,
  "marketing_opt_in": false
}}
```

| Kind | Example questions on the 30 postings |
| --- | --- |
| attestation | "I certify the information is true" (Datadog, OpenAI), "I agree" (Perplexity) |
| privacy_acknowledgement | Cloudflare and Datadog candidate privacy policy, Airbnb Japan privacy notice |
| arbitration | OpenAI's arbitration agreement |
| recording_consent | Palantir's AI note-taker consent (×6) |
| marketing_opt_in | Palantir future-opportunity contact (×2), Quora SMS |

Your true/false choice is used for every posting. A consent kind you leave
out is held until you approve that job.

## 2. Essay templates: write each once (46 fields)

Each template has `match` patterns and text, with `{company}` and `{role}`
filled in per job. A question uses a template only when exactly one template
matches.

| Template | Questions it covers on the 30 postings |
| --- | --- |
| Why this company | Figma, Airbnb, Palantir ×5, SmartRecruiters "interest working there" ×6 |
| A project you're proud of | Palantir ×6, Cohere "favourite internal application" |
| Strengths / what you could teach | Linear, Palantir fellowship |
| Your story | Palantir fellowship |
| What you'd work on / what excites you | Linear, Perplexity, Palantir fellowship |
| A product problem you solved | Linear |
| How you use AI | Perplexity |
| Cover letter | Linear |
| Additional information (optional, ×9) | One reusable line, such as your portfolio link |

`benchmarks/public_postings/synthetic-applicant-v2.json` shows the format
with fictional text. Replace it with your own words.

## 3. EEO and screening facts (already in the profile format)

- **EEO:** for each of gender, race_ethnicity, veteran_status and
  disability_status, either `{"preference": "decline_to_answer"}` or
  `{"preference": "applicant_provided", "answer": "<exact option text>"}`.
- **Screening:**
  - languages;
  - referral source;
  - citizenships;
  - max in-office days;
  - timezone;
  - years of experience;
  - previous employers (contracts included);
  - restrictive agreements;
  - preferred programming language.
- Work authorization countries and sponsorship.

## Never filled

- **Ramp's applicant challenge (18 fields):** a bot check. It is skipped and
  logged, which caps the 590 at 96.9%.
- **CAPTCHA-blocked postings:** skipped and logged.
- **Workday and SmartRecruiters (12 postings, outside the 590):** ApplyPilot
  creates the account itself for jobs you approve. CAPTCHA-blocked steps are
  skipped. These are reported separately.
