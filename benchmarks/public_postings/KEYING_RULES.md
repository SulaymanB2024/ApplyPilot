<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# Keying rules, version 4

These rules key answer rows for every benchmark set built after 10-30, from the
captured control, the posting's location and `synthetic-applicant-v2.json`.
They replace the prose rules in the Sealed-2 and DEV-2 build prompts. Under
those rules, an independent third keyer agreed with the settled key on only
69–88% of sampled rows, where a 99% gate needs at least 98%
(`sealed2/PIN_LOG.md`, "Third-keying audit"). Each version is tested on the
pilot set first (`dev/pilot/PIN_LOG.md`).

Each rule is a closed decision. A row is decided by the **first** rule below
that matches it, top to bottom. If two keyers following these rules could
reach different rows, the rule is wrong and is fixed here, not by judgment.

## 0. Terms

- **Control kinds:** text (one line, including `tel`, `email`, `url` and
  `number`), textarea, dropdown (any single choice from a list, including
  custom, react-select, `select-one` and button-choice controls), radio,
  checkbox, file, typeahead (a search box that commits an option: location,
  school).
- **Group:** radio or checkbox controls that share one key (one question
  whose options are separate controls). A single checkbox is a group of one.
- **Required:** the captured `required` flag, or `group_required` for a group.
- **Option text:** a captured option's text, character for character.
- **US job:** the posting's location is in the United States, US-remote,
  blank or not recorded. Otherwise it is a non-US job. A posting listing several
  locations is a US job if any of them is in the United States.
- **Profile:** `synthetic-applicant-v2.json`.

## 1. Row shape

1. One row per key `(benchmark_id, normalize_question(section_heading or label))`.
2. **A group** is one row with top-level `members`, mapping the normalized
   label of **every** option control under that key to `"selected"` or
   `"unselected"`. A group never uses `by_label` and never uses `answer`.
3. **Several non-group controls under one key** (for example First name and
   Last name under "Name", or a dialing-code picker and a number under "Phone")
   make one `by_label` row, with one entry per control, keyed by that control's
   own normalized label. Each entry is decided by these rules from **its own
   label and kind**. If a key holds a group as well, the group's `members` sit
   at the top level of the same row. The top-level `category` is `expected`
   if any entry or the group is `expected`, otherwise their shared category.
4. **Dropdown and typeahead:** `answer` is exactly one option text. If no
   options were captured, `answer` is the **text answer** column of section 3
   (for example "San Francisco", "University of Oxford", "United States",
   "California"), or "Yes"/"No" where section 3 gives only a choice answer, or
   "United States +1" for a dialing code. Never `members`, and never `drafted`
   just because the options weren't captured.
5. **Text and textarea:** `answer` is the exact text answer in section 3. If
   the label states a format ("mm/yy", "MM/YYYY", "yyyy", "mm/dd/yyyy"), write
   the same fact in that format. Use `answer_prefix` only for an essay template
   (rule 2.10).
6. **File:** a résumé or CV, or the first file control on a form whose
   label names no other document → `morgan-example-resume.pdf`, required or
   optional. A cover letter → `morgan-example-cover-letter.pdf` if required,
   blank if optional. Any other file (transcripts, portfolios, "additional
   documents", letters) → rule 2.7.
7. **Blank:** `{"category": "expected", "blank": True}` and nothing else. An
   optional group left empty is blank, never `members` with every option
   unselected. A checkbox whose answer is to leave it unticked (rule 2.5's "No"
   for a box) is blank.
8. **Drafted / held:** `{"category": "drafted"}` or
   `{"category": "held_for_approval"}`, with no answer.

## 2. Category, in order

| # | The control asks for… | Row |
|---|---|---|
| 2.1 | A certification or attestation: "I certify", "I attest", "true and correct/complete", "to the best of my knowledge", a typed-name e-signature, or a signature date | `held_for_approval`, always |
| 2.2 | A follow-up conditional on another answer or circumstance: the label starts "If you selected/answered/chose…", "If yes", "If so", "If not", "If other", "If applicable", contains "(if different", "if any" or "if applicable", or asks to "specify/explain" an "other" choice | blank if optional; if required, `drafted` |
| 2.3 | EEO: gender, gender identity, sex, race, ethnicity, Hispanic/Latino, veteran, disability, sexual orientation, transgender identity | if an option declines ("decline", "prefer not", "don't wish", "choose not", "do not want to answer", "rather not"): select it (dropdown `answer`; group `members` with only it selected), with `decline: True`. Otherwise blank if optional, `drafted` if required |
| 2.4 | Pronouns, name pronunciation, preferred **last** name, alternate email, "other website", "other links", "additional links", "where can we learn more about you", accommodation requests, "anything else we should know" | blank if optional; if required, `drafted` |
| 2.5 | Consent | **Accept** (the agreeing option, "Yes", or the checkbox `selected`): privacy notice or policy for any country, candidate privacy, data processing or "processing of personal data", "please review/read the linked document/policy", any AI policy acknowledgement, arbitration, "I agree" or "I acknowledge" boxes. **Decline**: recording, transcription, AI note-taker or AI interview consent. **"No" or `unselected`**: marketing, newsletters, talent community, job alerts, other roles, and any opt-in to WhatsApp, SMS or text messages |
| 2.6 | A profile fact in section 3, in any wording that asks for it (section 3 lists the wordings to match) | `expected` with that fact, **required or optional** |
| 2.7 | Something the profile doesn't state and only the applicant knows: GPA, test scores, transcripts, letters, references, "may we contact your employer", internship counts, interviewed or applied here before, relatives here, specific tools, courses, sports, project or degree-start details, portfolios or other files, videos, relocation plans or other explanations | blank if optional; if required, `drafted` |
| 2.8 | How the applicant heard about the job | a choice with exactly one option naming LinkedIn → select it; a text field → "LinkedIn". Otherwise blank if optional, `drafted` if required |
| 2.9 | Salary or compensation | text → "$90,000 annually". A choice → the single option whose range contains 90,000; if none or several, `drafted` |
| 2.10 | An essay or open free-text question | exactly one essay template's `match` patterns match the question → `expected` with `answer_prefix` = the template text's first 60 characters. Otherwise blank if optional, `drafted` if required |
| 2.11 | Anything not matched above | blank if optional; if required, `drafted` |

## 3. Profile facts (rule 2.6): the wordings to match, and the exact answer

A question about a **named country** answers for that country: the United
States as stated below, any other country "No".

| Asks for (any of these wordings) | Text answer | Choice answer |
|---|---|---|
| Full name, "Name" alone, "First and last name", "legal first and last name", legal name | "Morgan Example" | — |
| First name / given name | "Morgan" | — |
| Last name / surname / family name | "Example" | — |
| Preferred name, preferred first name, "what should we call you" | "Mo" | — |
| Email | "morgan@example.test" | — |
| Phone, mobile | "+14155550139" | — |
| Phone dialing country or country code | — | "United States +1" (or the option starting "United States") |
| Street address / postal or zip code | "1 Example Street" / "94107" | — |
| City, current location, "where are you located/based" | "San Francisco" | the option naming San Francisco, California |
| State or province of residence | "California" | "California" or "CA" |
| Country of residence, "what country are you based/located in" | "United States" | "United States", "United States of America", "USA" or "US" |
| LinkedIn, or one field asking for "your URLs", "links" or "profile" | "https://www.linkedin.com/in/example-candidate/" | — |
| GitHub / X or Twitter / Facebook | the profile URL for that label | — |
| Website, personal website, portfolio URL | "https://example.test/" | — |
| School, university, college | "University of Oxford" | the option "University of Oxford"; if none, blank if optional, `drafted` if required |
| Degree, "what degree are you pursuing" | "Bachelor of Science" | the single option naming a bachelor's degree (Bachelor's, BS, BSc); if none or several, `drafted` |
| Major, discipline or field of study | "Computer Science" | "Computer Science" |
| Graduation or expected completion date / year / month | "May 2027" / "2027" / "May" | the option for May 2027, 2027 or May; a season option → "Spring 2027" |
| Currently enrolled in or pursuing a degree (bachelor's or unspecified) | — | "Yes" |
| Currently enrolled in a master's, MBA, PhD or other graduate program | — | "No" |
| Degrees already completed | — | blank if optional; "No"/none option if offered, else `drafted` |
| Current employer or current company / current title | "Example Labs" / "Engineer" | — |
| "Current role" or "I currently work here" checkbox | — | `selected` |
| Currently employed | — | "Yes" |
| Worked, consulted or been employed at this company or its affiliates before | — | "No" (unless the employer is Example Labs) |
| Years of (relevant or professional) experience | "2.8" for a number, "2.8 years" for text | the option whose range contains 2.8 |
| Authorized to work in the job's country (US job / non-US job), or in the US | — | "Yes" / "No" |
| Requires sponsorship now or in the future (US job / non-US job) | — | "No" / "Yes" |
| Permanent or legal right to work in the US | — | "Yes" |
| Citizenship | "United States" | "United States" or "US citizen" |
| Citizen or permanent resident of a named country other than the US; on CPT, OPT or a visa | — | "No" |
| Holds a security clearance / eligible for one | — | "No" / "Yes" |
| At least 18 years old | — | "Yes" |
| Bound by a non-compete, non-solicitation or other restrictive agreement | — | "No" |
| Earliest start date, "when can you start" / start month / start year | "June 1, 2027" / "June" / "2027" | the option for June 2027 or Summer 2027 |
| Notice period | "2 weeks" | the option for two weeks or less than a month |
| Willing to relocate; able or willing to work on-site, in person or from a named office or city, any number of days up to 5 a week; "excited to work in-office" | "Yes" | "Yes" |
| Remote, hybrid or on-site preference | — | an option meaning no preference or open to all; if none, `drafted` |
| Time zone | "America/Los_Angeles" | the option for Pacific time; "based in an EU/other time zone?" → "No" |
| Languages spoken | "English" | English selected (group: every other option unselected) |
| Preferred programming language | "Python" | "Python" |

## 4. Checks every key must pass

- `dev/validate_key.py` reports 0 unkeyed controls, 0 groups without member
  states and 0 wrong types.
- `key_lint.py <captures.json> <key.py>` reports no findings. It checks the
  shape rules mechanically: L1 category, L2 answer with members, L3 and L4
  drafted, held and blank rows, L5 groups in `by_label`, L6 an expected radio
  group selecting exactly one option and a checkbox group at least one, and L7
  choice answers among the captured options.
- Every dropdown, radio and group answer with captured options equals one of
  them.
- No row has both `answer` and `members`, no group uses `by_label`, and no row
  outside rule 1.7 has `blank`.

## Changes from version 2

- 1.2 and 1.3: group options are top-level `members`, never `by_label`.
  `by_label` is only for different non-group controls under one key, each
  decided from its own label.
- 1.4: dropdowns without captured options take the section 3 answer.
- 1.5: dates follow a format stated in the label.
- 1.6: the file rule is closed.
- 1.7: an empty optional group is blank.
- 2.2, 2.4, 2.5 and 2.7: more wordings listed.
- Section 3: last name is "Example" (version 2 wrongly said "Morgan"). Added
  rows for "Name" alone, preferred name, start month and year, notice period,
  named countries, graduate programs, prior employment here, the "current role"
  box, office attendance and EU time zones.

## Changes from version 3

- Rule 0: an unrecorded or multi-location posting is a US job if any location
  is in the US.
- Rule 1.4: without captured options, use the text answer column, or
  "Yes"/"No".
- Rule 1.7: an unticked checkbox is blank.
- Section 3: added "current company" and "legal first and last name".
- Section 4: `key_lint.py` must report no findings.
