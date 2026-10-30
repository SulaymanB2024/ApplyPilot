<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# Keying rules, version 2 (draft for the review session)

These rules key answer rows for every benchmark set built after 10-30, from the
captured control, the posting's location and `synthetic-applicant-v2.json`.
They replace the prose rules in the Sealed-2 and DEV-2 build prompts. Under
those rules, an independent third keyer agreed with the settled key on only
69–88% of sampled rows, where a 99% gate needs at least 98%
(`sealed2/PIN_LOG.md`, "Third-keying audit").

Each rule is a closed decision. A row is decided by the **first** rule below
that matches it, top to bottom. If two keyers following these rules could
reach different rows, the rule is wrong and is fixed here, not by judgment.

## 0. Terms

- **Control kinds:** text (one line), textarea, dropdown (any single choice from
  a list, including custom and react-select dropdowns), radio group, checkbox
  group (several checkboxes that answer one question), single checkbox, file,
  typeahead (a search box that commits an option: location, school).
- **Required:** the captured `required` flag (or `group_required` for a group).
- **Option text:** a captured option's text, character for character.
- **US job:** the posting's location is in the United States, US-remote or
  blank. Otherwise it is a non-US job.
- **Profile:** `synthetic-applicant-v2.json`. "The profile states X" means a
  field listed in section 3 holds X.

## 1. Row shape

1. One row per key `(benchmark_id, normalize_question(section_heading or label))`.
2. If two or more controls share a key, the row is `by_label`: one entry per
   control, keyed by its normalized label, each entry a full row decided by
   these rules. The top-level `category` is `expected` if any entry is
   `expected`, otherwise the entries' shared category.
3. **Radio and checkbox controls, grouped or single:** `members` maps the
   normalized label of **every** captured option (for a single checkbox, its own
   label) to `"selected"` or `"unselected"`. Never `answer`.
4. **Dropdown and typeahead:** `answer` is exactly one option text. Never
   `members`. A typeahead with no captured options uses the text in section 3
   (the scorer's location-identity rule accepts the provider's wording).
5. **Single checkbox:** as rule 3: `members` with its own label, `"selected"` to
   tick it and `"unselected"` to leave it empty.
6. **Text and textarea:** `answer` is the exact string from section 3. Use
   `answer_prefix` only for an essay template's text (rule 2.10).
7. **File:** `answer` is `morgan-example-resume.pdf` for a résumé or CV and
   `morgan-example-cover-letter.pdf` for a cover letter.
8. **Blank:** `{"category": "expected", "blank": True}` and nothing else.
9. **Drafted / held:** `{"category": "drafted"}` or
   `{"category": "held_for_approval"}`, with no answer.

## 2. Category, in order

| # | The control asks for… | Row |
|---|---|---|
| 2.1 | A certification or attestation: "I certify", "I attest", "true and correct/complete", "to the best of my knowledge", a typed-name e-signature, or a signature date | `held_for_approval`, always |
| 2.2 | A follow-up conditional on another answer: the label starts "If you selected/answered/chose…", "If yes", "If so", "If other", "If applicable", or says "please specify/explain" for an "other" choice | blank if optional; if required, `drafted` |
| 2.3 | EEO: gender, sex, race, ethnicity, Hispanic/Latino, veteran, disability, sexual orientation, transgender identity | if an option declines ("decline", "prefer not", "don't wish", "choose not", "I do not want to answer"): select that option (dropdown `answer`; group `members` with only it selected), with `decline: True`. Otherwise blank if optional, `drafted` if required |
| 2.4 | Pronouns, name pronunciation, preferred last name, alternate email, other or additional links, accommodation requests, "anything else we should know" when optional | blank if optional; if required, `drafted` |
| 2.5 | Consent | privacy, data processing, candidate privacy notice, application or AI-use policy acknowledgement, arbitration → accept (the agreeing option, "Yes", or a ticked checkbox). Recording, transcription, AI note-taker or AI interview consent → decline. Marketing, newsletters, talent community, future job alerts, "may we contact you about other roles" → "No", or the checkbox left `"unselected"` |
| 2.6 | A profile fact listed in section 3 | `expected` with that fact, **required or optional** (a stated fact is always keyed) |
| 2.7 | Something the profile doesn't state and that only the applicant knows: GPA, test scores, transcripts, letters, references, "may we contact your employer", internship counts, interviewed or applied here before, relatives here, specific tools, courses or project details, portfolio files, videos | blank if optional; if required, `drafted` |
| 2.8 | How the applicant heard about the job | exactly one option names LinkedIn → select it. A text field → "LinkedIn". Otherwise blank if optional, `drafted` if required |
| 2.9 | Salary or compensation | text → "$90,000 annually". A dropdown or group → the single option whose range contains 90,000; if none or several, `drafted` |
| 2.10 | An essay or open free-text question | exactly one essay template's `match` patterns match the question → `expected` with `answer_prefix` = the template text's first 60 characters. Otherwise blank if optional, `drafted` if required |
| 2.11 | Anything not matched above | blank if optional; if required, `drafted` |

## 3. Profile facts (rule 2.6), and the exact answer for each

| Asks for | Text answer | Choice answer (dropdown, radio, group) |
|---|---|---|
| Full name / first / last / preferred first name | "Morgan Example" / "Morgan" / "Morgan" / "Mo" | — |
| Email | "morgan@example.test" | — |
| Phone | "+14155550139" | — |
| Phone dialing country | — | the option "United States +1" (or the option starting "United States") |
| Street address / postal code | "1 Example Street" / "94107" | — |
| City / current location (typeahead or text) | "San Francisco" | the option naming San Francisco, California |
| State or region | "California" | the option "California" or "CA" |
| Country of residence | "United States" | the option "United States", "United States of America", "USA" or "US" |
| LinkedIn / GitHub / X or Twitter / Facebook | the profile URL for that label | — |
| Website, portfolio or personal site | "https://example.test/" | — |
| School | "University of Oxford" | the option "University of Oxford", else blank if optional, `drafted` if required |
| Degree | "Bachelor of Science" | the single option naming a bachelor's degree (Bachelor's, BS, BSc); if none or several, `drafted` |
| Major or field of study | "Computer Science" | the option "Computer Science" |
| Graduation date / year / month | "May 2027" / "2027" / "May" | the option for May 2027, 2027 or May; a season option → "Spring 2027" |
| Currently enrolled / pursuing a degree | — | "Yes" |
| Current employer / title | "Example Labs" / "Engineer" | — |
| Currently employed | — | "Yes" |
| Worked at this company before | — | "No", unless the employer is Example Labs |
| Years of (relevant) experience | "2.8" for a number, "2.8 years" for text | the option whose range contains 2.8 |
| Authorized to work (US job / non-US job) | — | "Yes" / "No" |
| Requires sponsorship now or in the future (US job / non-US job) | — | "No" / "Yes" |
| Authorized without sponsorship (US job / non-US job) | — | "Yes" / "No" |
| Citizenship | "United States" | the option "United States" or "US citizen" |
| Permanent resident of another country; on CPT, OPT or a visa | — | "No" |
| Holds a security clearance / eligible for one | — | "No" / "Yes" |
| At least 18 years old | — | "Yes" |
| Bound by a non-compete or restrictive agreement | — | "No" |
| Earliest start date | "June 1, 2027" | the option for June 2027 or Summer 2027 |
| Notice period | "2 weeks" | the option for two weeks or less than a month |
| Willing to relocate; willing to work on-site or in person in the posting's city, any number of days up to 5 a week | — | "Yes" |
| Remote, hybrid or on-site preference | — | an option meaning no preference or open to all; if none, `drafted` |
| Time zone | "America/Los_Angeles" | the option for Pacific time |
| Languages spoken | "English" | English selected (group: every other option unselected) |
| Preferred programming language | "Python" | the option "Python" |

## 4. Checks every key must pass

- `dev/validate_key.py` reports 0 unkeyed controls, 0 groups without member
  states and 0 wrong types.
- Every dropdown, radio and group answer equals a captured option text.
- No row has both `answer` and `members`, and no row outside rule 1.8 has
  `blank`.
