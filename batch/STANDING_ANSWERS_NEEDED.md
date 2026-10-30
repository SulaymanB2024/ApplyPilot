<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# What stands between ApplyPilot and 100% automatic filling

Measured on DEV-2 check (64 postings from employers ApplyPilot has never seen; 1,134 answer rows),
keyed under rules v4 + v4a by the independent keyer. A row counts as automatic when the rules give it
an answer from the profile or a standing answer, or leave an optional field blank on purpose.

| ATS | Rows | Left for the applicant (drafted or held) | Automatic ceiling under today's rules |
| --- | ---: | ---: | ---: |
| Greenhouse | 448 | 60 | 86.6% |
| Ashby | 240 | 20 | 91.7% |
| Lever | 446 | 36 | 91.9% |
| All | 1,134 | 116 | 89.8% |

No fill path can go past that ceiling without more standing answers, because the rules (rightly)
forbid guessing a fact only the applicant knows. To reach 100%, Sulayman answers each type below
once; ApplyPilot then fills it on every form, and the keying rules gain the same rows so the key
expects them.

| Count | Question type (examples) | Standing answer needed |
| ---: | --- | --- |
| 26 | Experience or skill yes/no ("experience with a back-end language?", "built AI agents?", "shipped production software?") | A skills inventory: languages, frameworks, tools, domains, with yes/no and years for each |
| 18 | GPA and test scores (undergraduate GPA, SAT, ACT, graduate GPA) | GPA (and scale), test scores, or "not applicable" for each |
| 15+ | Essays without a template ("why do you want to intern here", "what you want to gain") | More essay templates (why-internship, what-you-want-to-learn, project description), or a standing yes to draft-then-fill |
| 6 | Attestations and e-signatures ("I certify … true and correct", typed-name signature) | A standing approval to certify and sign with his typed name |
| 6 | Availability (earliest start and latest end, 40 hours a week, fixed program dates) | Latest end date, hours per week, and a yes/no rule for fixed date ranges |
| 6 | Relatives, conflicts, other offers, business entity | Standard answers ("no relatives employed", "no conflicts", offers policy) |
| 6 | Travel and office choice (travel 25–50%, nearest office, location preference) | Travel tolerance (%), office preference order, remote preference |
| 4 | Education start date, current academic year | Degree start month and year, current year (e.g. senior) |
| 3+ | Acknowledgements the rules don't list (contract-role terms, "questions are voluntary") | A standing yes to factual acknowledgements |
| 23 | Other one-offs (community membership, familiarity with the company, team size) | Mostly genuine one-offs; a "default to decline / not applicable" policy covers many |

Optional fields left blank on purpose (EEO declines, pronouns, other links, optional essays) already
count as automatic and need nothing.

**For testing** the fictional applicant (`synthetic-applicant-v2.json`) would need the same standing
answers. Adding them changes the profile the keys are built from, so it is a new profile version and
the keys are rebuilt; it doesn't change any key built so far.
