<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# Standing answers Sulayman gives once

ApplyPilot runs with nobody present and submits within the limits in
`goals/APPLYPILOT.md`: matching jobs only, a daily cap, and only when every
required field is filled and verified. Everything below goes in the
`standing`, `eeo` and `screening` sections of your local `profile.json`
(`~/Library/Application Support/ApplyPilot/profile.json`). It stays on your
Mac and out of git. Anything left empty waits in your queue and is never
guessed.

## 1. Consent decisions: answered October 28

```json
"standing": {"consents": {
  "recording_consent": true,
  "marketing_opt_in": false,
  "privacy_acknowledgement": true,
  "arbitration": true,
  "attestation": true
}}
```

| Kind | Your answer | Postings in the benchmark |
| --- | --- | --- |
| Interview recording / AI note-takers | Yes | Palantir ×6 |
| Future-opportunity contact, SMS, marketing | No | Palantir ×2, Quora |
| Privacy-policy acknowledgement | Accept | Cloudflare, Datadog, Airbnb (Japan) |
| Arbitration acknowledgement | Accept | OpenAI |
| "Information is true and correct" / "I agree" | Accept, but see below | Datadog, OpenAI, Perplexity |

The truthfulness certification is accepted automatically only when every
other answer on that application comes from your verified profile, standing
answers or approved templates. If any field would be a guess or an unapproved
draft, the application waits for you.

## 2. Additional information (optional boxes, ×9 on the benchmark)

Current answer: `https://sulayman-bowles.tech`

Proposed line, awaiting your OK:

> Portfolio: https://sulayman-bowles.tech. At Chegg I helped the
> Internships.com SEO team double sitewide clicks, and at VOID Agency I
> delivered more than $50K in site and SEO work for clients.

## 3. Essay templates: still to write (yours, in your words)

| Template | Covers |
| --- | --- |
| Why this company | "Why do you want to join / work at X" and "interest working there" |
| A project you're proud of | Proudest accomplishment, favourite project or internal tool |
| Strengths / what you could teach | |
| Your story | |
| What you'd work on / what excites you | |
| How you use AI | |
| Cover letter | |

Each template has `match` patterns and text with `{company}` and `{role}`. A
question uses a template only when exactly one matches.
`benchmarks/public_postings/synthetic-applicant-v2.json` shows the format
with fictional text. Brand-new employer-specific questions (Linear's product
questions, Cohere's and similar) wait in your queue and are never
auto-submitted.

## Rule for all application copy

Essays, the additional-information line and cover letters never mention
Sapien, Outrove or asksapien.ai. They lead with:

- **Chegg:** helped Internships.com's SEO team double sitewide clicks.
- **VOID Agency:** more than $50K in site and SEO work for clients.

ApplyPilot enforces the exclusion. Any standing text or template containing
a forbidden term is not used.

## 4. EEO and screening facts

- **EEO:** for each of gender, race_ethnicity, veteran_status and
  disability_status, either `{"preference": "decline_to_answer"}` or
  `{"preference": "applicant_provided", "answer": "<exact option text>"}`.
- **Screening facts:**
  - languages;
  - referral source;
  - citizenships;
  - max in-office days;
  - timezone;
  - years of experience;
  - previous employers (contracts included);
  - restrictive agreements;
  - preferred programming language.
- **Work authorization:** countries, plus sponsorship.

### Questions only you can answer (seen on real forms)

ApplyPilot leaves these for you and never guesses them. Each answer goes in
`profile.json` once and is then reused.

| Question as asked | Where it goes |
| --- | --- |
| "Are you currently bound by any agreements with a current or prior employer that may restrict your ability to work for <employer>?" (Scale AI) | `screening.bound_by_restrictive_agreement`: true or false |
| "Have you ever been employed by <employer> or an affiliate?" (Stripe) | `screening.previous_employers`: every organization you have worked for, including internships and contracts |
| "If this role offers the option to work from a remote location, do you plan to work remotely?" (Stripe) | `relocation.remote_preference`: "remote", "hybrid", "onsite" or "open" |

Where a form asks whether you can work in *the job's* country and the posting
does not state one, ApplyPilot waits for you. It uses your own country only
when the question is about you, for example "the country you reside in".

## Skipped, never filled

- **CAPTCHAs:** any CAPTCHA-blocked posting or step is skipped and logged.
- **Ramp's applicant challenge:** a bot check, so it is skipped. This caps the
  30-posting measure at 96.9%.

## Accounts

ApplyPilot creates Workday, SmartRecruiters and similar accounts for any job
that matches your criteria:

- your real details;
- a generated password kept in your macOS Keychain;
- the verification email read from your inbox;
- one saved session per site.

Benchmark and cloud runs use fictional identities only.
