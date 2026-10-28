<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# Form coverage plan (October 28, 2026)

Baseline: the accepted guarded dry run on 30 public postings
([`APPLYPILOT_HOSTED_PUBLIC.md`](validation/APPLYPILOT_HOSTED_PUBLIC.md), source
`f615f90`, merged at `2b0e265`). Every filled value was correct (124/124), but only
**124 of 642 observed controls (19.31%)** were filled. This plan breaks the other
518 down and assigns each gap to a small, testable task.

Reproduce the tables:

```sh
python benchmarks/public_postings/coverage_breakdown.py \
  docs/validation/public-postings/hosted-results.synthetic.json
```

Families and causes are label heuristics for planning. The headline numbers
still come only from the runner's independent expectations and final readback.

## What the 19.31% measures

- **Per control.** Each radio button and each checkbox counts as one control.
  Lever's "Language Skill(s)" question has 33 checkboxes, so one question adds
  33 to the denominator. Under the current expectations only the selected
  option of a group can count as correct, which caps a two-option yes/no at
  50% and a 33-option list at 3%.
- **Per question** (controls grouped by posting and question): 124 of **324**
  questions answered correctly, **38.3%**. Greenhouse 35/98, Lever 58/129,
  Ashby 31/97.
- **Not in the denominator at all:** 13 of 30 postings exposed no fields.
  Six Workday postings stop at Create Account/Sign In. The six SmartRecruiters
  postings rendered no controls in the hosted run (the capture shows a first
  page with Next). Airbnb's page has its Greenhouse form behind an Apply entry.
  Fixing these adds fields to the denominator; it can lower the percentage while
  making the tool more useful.

Both metrics are reported from now on. The per-control number stays the
headline so that progress is comparable with 19.31%.

## Where the 518 misses are

### By field family and ATS (controls)

| Family | Ashby | Greenhouse | Lever | Total |
| --- | ---: | ---: | ---: | ---: |
| Languages (multi-select) | 3 | 1 | 198 | **202** |
| EEO (gender, race, veteran, disability) | 38 | 16 | 4 | **58** |
| Location and logistics (city, country, office, remote, timezone) | 6 | 40 | 6 | **52** |
| Custom narrative (why us, tell us, additional info) | 13 | 3 | 26 | **42** |
| Work authorization, sponsorship, citizenship | 4 | 7 | 19 | **30** |
| File uploads (résumé, cover letter) | 12 | 8 | 6 | **26** |
| Referral source ("how did you hear") | 24 | 2 | · | **26** |
| Consent and attestations | 3 | 4 | 14 | **21** |
| Other custom choice (security clearance, in-office) | 3 | · | 18 | **21** |
| Page-gated (Ramp applicant challenge) | 18 | · | · | **18** |
| Contact (phone country, legal name) | 2 | 6 | · | **8** |
| Experience (years, preferred language) | 4 | · | 2 | **6** |
| Employment history (worked here before, agreements, referral) | 1 | 3 | · | **4** |
| Education (school, degree) | · | 2 | · | **2** |
| Custom short text | 2 | · | · | **2** |
| **Total** | **133** | **92** | **293** | **518** |

### By cause and ATS (controls)

| Cause | Ashby | Greenhouse | Lever | Total |
| --- | ---: | ---: | ---: | ---: |
| Multi-select group not supported (checkbox lists) | 23 | 30 | 198 | **251** |
| Policy hold: EEO, consent, citizenship blocked outright | 41 | 20 | 22 | **83** |
| No profile fact or expectation for the question | 20 | 3 | 27 | **50** |
| Combobox options never opened, so no option to pick | 4 | 28 | · | **32** |
| Narrative answer needed | 15 | 3 | 12 | **30** |
| Label unresolved (`cards[uuid][field0]`, empty labels) | 5 | · | 22 | **27** |
| Uploads disabled in the dry run | 7 | 8 | 6 | **21** |
| Page gate not bypassed (by rule) | 18 | · | · | **18** |
| Async provider options blocked by the network guard | · | · | 6 | **6** |
| **Total** | **133** | **92** | **293** | **518** |

### By widget and ATS (controls)

| Widget | Ashby | Greenhouse | Lever | Total |
| --- | ---: | ---: | ---: | ---: |
| Checkbox multi-select | 34 | 30 | 198 | **262** |
| Radio group | 43 | · | 43 | **86** |
| Free text | 25 | 6 | 27 | **58** |
| Combobox (react-select and similar) | 5 | 47 | · | **52** |
| File | 15 | 8 | 6 | **29** |
| Native select | · | · | 11 | **11** |
| Button choice (yes/no buttons) | 8 | · | · | **8** |
| Single checkbox | 3 | 1 | 2 | **6** |
| Location autocomplete | · | · | 6 | **6** |
| **Total** | **133** | **92** | **293** | **518** |

### Missed questions (not controls) by family and ATS

| Family | Ashby | Greenhouse | Lever | Total |
| --- | ---: | ---: | ---: | ---: |
| Custom narrative | 13 | 3 | 26 | **42** |
| EEO | 7 | 16 | 4 | **27** |
| File uploads | 12 | 8 | 6 | **26** |
| Location and logistics | 6 | 11 | 6 | **23** |
| Work authorization | 3 | 7 | 12 | **22** |
| Consent | 3 | 4 | 8 | **15** |
| Other custom choice | 3 | · | 12 | **15** |
| Page-gated | 14 | · | · | **14** |
| Languages | 1 | 1 | 6 | **8** |
| Contact | 1 | 6 | · | **7** |
| Source, employment history, experience, education, short text | 6 | 5 | 2 | **15** |
| **Total** | **69** | **63** | **82** | **214** |

## Root causes in the code

1. **Planner hard blocks.** `copilot/service.py` sends every label that matches
   `_SENSITIVE` (gender, race, veteran, disability, pronouns, citizen) or
   `_LEGAL` (consent, agree, certify, privacy) to review, even when the profile
   already holds an explicit answer. `ProfileV2.eeo` exists but is never read.
2. **Comboboxes are planned before their options are known.** Greenhouse's
   current job boards render every select-like question as a react-select
   combobox with no options in the DOM until opened. The planner then refuses:
   "dropdown requires an observed offered option".
3. **Groups are scored and planned one control at a time.** Checkbox lists need
   a group answer (select English, leave the other 32 unchecked). The planner
   only fills a checkbox from an exact-context answer-bank entry.
4. **Thin applicant facts.** The profile had nowhere to record languages,
   referral source, citizenship, clearance, office days, timezone, years of
   experience or past employers. `ScreeningFacts` (`profile.screening`) now holds
   them; empty means needs review.
5. **Lever custom-question cards** expose `name="cards[uuid][field0]"` and the
   discovery script takes that as the label, so the question text is lost.
6. **Uploads are off** in the dry run, and **async typeaheads** (Lever current
   location, Greenhouse city and school, Ashby location) cannot load suggestions
   because every request is aborted before writes.
7. **Benchmark expectations** whitelist contact fields and exact strings for two
   work-authorization questions. Group members, EEO, languages and referral
   source can never count as correct today, even if filled.

## Tasks (Codex Cloud, one per platform × family gap)

Each task is small, names its files, and adds a fixture-backed offline test.
Fixtures are hand-written HTML that reproduces the public widget structure;
no vendor scripts. Expected gains are in controls under measurement v2 (CV11).

| ID | Platform × family | Files | Test | Expected gain |
| --- | --- | --- | --- | ---: |
| CV01 | Greenhouse comboboxes: work auth, sponsorship, worked-here-before, office, residence country, referral source, degree, phone country | `autofill/combobox.py` (new), custom-dropdown branch of `autofill/engine.py` | `tests/test_combobox_options.py` + `tests/fixtures/forms/greenhouse_react_select.html` | ~30 |
| CV02 | All ATSs: multi-select groups (Lever languages, Stripe countries, OpenAI referral, Datadog languages and cities) | `copilot/groups.py` (new), one hook in `copilot/service.py` | `tests/test_group_answers.py` + three fixtures | ~250 |
| CV03 | All ATSs: EEO from explicit profile preferences (decline-phrasing map) | `decide/forms/eeo.py` (new), `_SENSITIVE` branch in `copilot/service.py` | `tests/test_eeo_answers.py` + fixtures | ~58 |
| CV04 | Lever: custom-card label resolution; Ashby empty-label inputs | `autofill/labels.py` (new), discovery script hook in `autofill/engine.py` | `tests/test_field_labels.py` + `tests/fixtures/forms/lever_cards.html` | ~27 |
| CV05 | Lever radios, Ashby button choices, native selects: work auth, citizenship, clearance, office days, timezone, years, past employer, agreements, referral | `decide/forms/screening_facts.py` (new), `decide/forms/answers.py` | `tests/test_screening_facts.py` | ~50 |
| CV06 | All ATSs: uploads in the guarded dry run with synthetic PDFs; skip résumé-parse inputs | `benchmarks/public_postings/synthetic_documents.py` (new), file branch of `autofill/engine.py` | `tests/test_dry_run_uploads.py` | ~21 |
| CV07 | Lever, Greenhouse, Ashby: guarded typeahead (GET-only allowlist for the ATS's own suggestion endpoints) | `benchmarks/public_postings/guard_policy.py` (new), location branch of `autofill/engine.py` | `tests/test_guard_policy.py` | ~14 |
| CV08 | Approval queue: deadline-ordered review page, exact-job approval only | `copilot/review_queue.py` (new), one CLI registration | `tests/test_review_queue.py` | step 5 |
| CV09 | All ATSs: consents and attestations held for exact-job approval | `copilot/consents.py` (new), `_LEGAL` branch in `copilot/service.py` | `tests/test_consent_holds.py` | 21 held |
| CV10 | All ATSs: narrative drafts for review, never auto-filled | `answers/drafts.py` (new), `FormAssistant.suggest` | `tests/test_narrative_drafts.py` | ~44 drafted |
| CV11 | Benchmark: measurement v2 (per question, group state, held/drafted categories, v2 expectations) | `benchmarks/public_postings/expectations_v2.py`, `scoring_v2.py` (new), runner flag | `tests/test_scoring_v2.py` | metric |
| CV12 | Greenhouse embeds: open the Apply entry on employer careers pages (Airbnb) | `autofill/entry.py` (new), `open_observed_entry` in runners | `tests/test_entry_detection.py` | +1 posting |

Workday (account gate) and SmartRecruiters (first page not rendered) stay with
the local APPLYPILOT-ATS2 worker, which already holds uncommitted adapter work.
Workday account creation is never automated: the approval queue shows
"account required at <tenant>" so Sulayman can decide per job.

## Ceiling and what stays with Sulayman

If every task lands, the projected per-control coverage is about **85%**
(≈550/642). The rest stays out of automatic filling by design:

- **Consents and attestations** (21): held until Sulayman approves that job.
- **Narrative answers** (~44): drafted for review; filled only from his
  approved answers.
- **Ramp applicant challenge** (18): never solved.

Counting fields held for his approval as resolved, the projection is about
**97%**. The two numbers are always reported separately. Reaching 90% on
automatic filling alone would need an approved answer bank for recurring
narrative questions, which is his call per question.

## Measurement v2 (CV11)

- Score each question once, and each control by its final verified state.
  A group member is correct when its final readback matches the expected
  checked/unchecked state of a question that has an expected answer.
- Categories: `correct`, `correct_unselected`, `held_for_approval`, `drafted`,
  `gated`, `missed`. Only `correct` and `correct_unselected` count as filled.
- Expectations v2 are an explicit per-posting table built from `captures.json`
  and `synthetic-applicant-v2.json`, reviewed by hand, independent of the
  engine. v1 expectations and the 19.31% result stay reproducible.
- After each merged batch, rerun the same 30 postings in Codex Cloud and record
  per-control and per-question coverage, needs-review rate and median time per
  application, with source SHA and expectation hashes.

## Rules that do not change

No real submission, account creation or employer message without Sulayman
approving that job in the queue. No personal data or secrets in git; the
synthetic applicant is fictional. AGPL-3.0 headers stay. Clean-room only: no
Simplify code, adapters or data.
