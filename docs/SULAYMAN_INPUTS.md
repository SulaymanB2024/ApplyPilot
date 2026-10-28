<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# What only Sulayman can provide

Coverage is measured on the 590 observed controls of the 30 public postings
(re-measure 7). Three groups of fields cannot be filled automatically under
the rules; the counts below are what remains after everything automatic
works. ApplyPilot never invents these answers.

## 1. Consents and attestations: 19 fields (13 questions)

| Question type | Postings | What ApplyPilot does |
| --- | --- | --- |
| AI note-taker / interview recording consent | Palantir ×5 | No proposal; you choose |
| "Contact me about future opportunities" | Palantir | Proposes decline |
| SMS / text-message consent | Quora | Proposes decline |
| Privacy-policy acknowledgement | Cloudflare, Datadog | Proposes acknowledge |
| "Information is true and correct" certification | Datadog | Proposes certify |
| Arbitration agreement acknowledgement | OpenAI | Proposes acknowledge |
| "I agree" | Perplexity | Proposes agree |

They fill only after you approve that specific job in the queue. Two
standing choices would cover most of them: a yes or no for interview
recording, and a yes or no for future-contact and marketing messages
(default no).

## 2. Essay answers: 35 fields (22 questions)

- **Employer-specific (8 questions):** "Why do you want to join Figma?",
  Linear's three product questions and its cover-letter box, Perplexity's
  two, and Cohere's "favourite internal application you've built".
  ApplyPilot drafts these from your profile; you edit and approve per job.
- **Optional "Additional information" and unlabelled Lever cards (14
  questions):** give one standing answer you are happy to reuse (for example
  your portfolio link and a one-line note). Leaving them blank stays
  counted as not filled.

## 3. Ramp's applicant challenge: 18 fields

Ramp asks applicants to solve a challenge before the form. ApplyPilot never
solves challenges or CAPTCHAs. Fill it yourself in the browser; the
extension handles the rest of the form. This sets the ceiling at
572/590 = 96.9%.

## Outside the 590

Workday (6 postings) requires an account, and SmartRecruiters (6) shows a
CAPTCHA in headless browsers, so none of their fields are in the 590. In
your own Chrome, with the extension, you sign in or clear the check
yourself and ApplyPilot fills the form.

## Your real profile

For real applications, `profile.json` needs your own facts. See
`docs/BROWSER_QUICKSTART.md`:

- EEO preferences;
- work authorization and sponsorship;
- the `screening` section;
- your résumé PDF.

Anything you leave out stays in review.
