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
| Type your full name to agree to the terms (e-signature) | Not answered yet: yes or no, once | Galatea Associates (sealed set) |

A typed-name e-signature is its own decision (`standing.consents.typed_signature`).
Your "I agree" acceptance does not extend to typing your name as a signature.
Until you answer, those forms wait for you.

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

### Standing answers that unlock the most fields

On 28 postings from employers outside the tuning set (the DEV set), 86
questions (159 fields) wait for answers only you can give. Give each once in
`profile.json` and it is reused. Until then those fields stay in your queue and
are never guessed. The count is how many DEV questions (fields) each answer
covers.

| Answer | Goes in | DEV questions (fields) |
| --- | --- | ---: |
| Essay templates still to write: why this company, a project you built, the impact of your experience, AI tools you use, a high-stakes or persistence story, interests outside work | `standing.essay_templates` | 15 (15) |
| Office and relocation choices: on-site in a named city, the offices you'd work from, positions outside the US | `relocation.destinations`, `relocation.willing` | 8 (20) |
| GPA, exactly as on your transcript | `education[].gpa` | 6 (17) |
| Internship history: how many, and where the last one was | `screening.prior_internships`, `experience` (add internships) | 4 (10) |
| Availability: internship or full-time, a standard 40-hour week, the program's full dates | `screening.employment_type`, `screening.full_program_availability` | 3 (7) |
| Transcripts (a PDF you approve) | a document file next to your résumé | 4 (4) |
| Pronouns and how to pronounce your name | `contact.pronouns`, `contact.name_pronunciation` | 4 (4) |
| Salary expectation, as a range or "prefer to discuss" | `salary.expectation`, `salary.disclosure` | 2 (2) |
| "May we contact your current employer?" | `screening.may_contact_current_employer` | 2 (2) |
| Are you at least 18? | `screening.at_least_18` | 1 (1) |

Another 13 fields were errors in the DEV answer key, and ApplyPilot already
knows them: graduation month and year, the race checkboxes (declined) and a
LinkedIn field.

The other 24 questions (64 fields) stay per job by design. They are employer
accounts and usernames,
student groups, linked documents to read, accommodation questions, the
employment-history entry, and employer-specific essays no template fits.
ApplyPilot reads the new fields once their matching rules land; it still never
fills a field from a near match.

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
