# Studyable key blinded expectation audit — 2026-11-04

**Scope:** only Public07/Public12 school controls and Public12's backend-service narrative, at commit `b9debf73804585a868341f66cc99810a35bde0da`. This is an expectation proposal, not a product evaluation, score repair, or claim of 97% performance.

## Provisional decisions (written before the permitted old-key read)

| Posting | Exact live prompt | Field ID / selector / type | Provisional category and expected value | Primary authorization | Offered-option / context constraint |
|---|---|---|---|---|---|
| Public07 | `Which university are you currently attending or did you last attend? Please select "Other (School Not Listed)" if your school is not listed. ✱` | name `cards[3da58b41-acf5-40a1-945e-c7f047ef8050][field0]`; `[name="cards[3da58b41-acf5-40a1-945e-c7f047ef8050][field0]"]`; `select-one` | `fill` → `University of Oxford` | `synthetic-applicant-v3.json` → `education[0].institution` | Native DOM exposed 3,302 options; exact `University of Oxford` was offered (distinct from `Oxford Brookes University`). |
| Public12 | same prompt as Public07 | name `cards[3da58b41-acf5-40a1-945e-c7f047ef8050][field0]`; `[name="cards[3da58b41-acf5-40a1-945e-c7f047ef8050][field0]"]`; `select-one` | `fill` → `University of Oxford` | `synthetic-applicant-v3.json` → `education[0].institution` | Native DOM exposed 3,302 options; exact `University of Oxford` was offered (distinct from `Oxford Brookes University`). |
| Public12 | `Describe your experience designing and implementing a backend service to support a complex/new user workflow requirement, and/or a way you improved user experience through backend optimizations. ✱` | name `cards[eae64cf3-4389-4b68-9d89-0157c377e174][field0]`; `[name="cards[eae64cf3-4389-4b68-9d89-0157c377e174][field0]"]`; `textarea` | `fill` → approved template key `standing.essay_templates[name=project]` (identifier/excerpt: “internal reporting service in Python and SQL; scoped with users, released in tested steps”) | `synthetic-applicant-v3.json` standing `project` template | The approved template directly describes designing and shipping a service for its users; no Palantir-specific result, scale, metric, or unapproved backend claim is added. |

All unrelated controls remain outside this audit. The school values are profile facts that the live controls actually offer. The narrative is authorized only at the exact standing-template scope; it is not a newly invented essay.

## Blind-phase native-read boundary

Both original Lever parents returned HTTP 200 in their original main frame/document with matching requested, final, main-frame, and `document.URL` identities. Before/final failed-network canaries failed as intended after load; application submit-event and application-endpoint POST counters remained zero. Strict native TLS succeeded for `jobs.lever.co`, and an unrelated self-signed loopback certificate was rejected. Chromium required the verified, OS-trusted OpenAI egress CA (`CA:TRUE`, DER fingerprint checked) in a disposable task-owned NSS database; no host trust store was changed.

<!-- OLD-KEY COMPARISON APPENDED ONLY AFTER THIS PROVISIONAL SECTION WAS SAVED -->

## Permitted frozen-row comparison

Only the three matching rows in `benchmarks/public_postings/keyer/keys/studyable-v4f/studyable-tuning.py` were compared after the provisional section above was saved.

| Frozen row | Exact frozen state | Proposed versioned change | Source-bound reason and uncertainty |
|---|---|---|---|
| Public07 — university prompt | `{'category': 'drafted', 'source': 'llm-keyer'}` | `{'category': 'expected', 'answer': 'University of Oxford', 'source': 'synthetic-applicant-v3:education[0].institution + live-option'}` | The approved profile states the institution verbatim and the current original control offers that exact option among all 3,302. No applicant judgment is needed. Uncertainty: none observed; similarly named Oxford Brookes is a separate option. |
| Public12 — university prompt | `{'category': 'drafted', 'source': 'llm-keyer'}` | same proposed `expected` row as Public07 | Same exact profile fact and same complete live option set. Uncertainty: none observed. |
| Public12 — backend-service prompt | `{'category': 'drafted', 'source': 'keyer:2.7:default'}` | `{'category': 'expected', 'answer_prefix': 'At Example Labs I designed and shipped an internal reporting', 'source': 'synthetic-applicant-v3:standing.essay_templates.project'}` | The saved, approved `project` template is explicitly matched to “designing and implementing” and says the applicant designed and shipped a Python/SQL internal reporting service, scoped it with users, released it incrementally, and tested it. That answers the prompt's backend-service/new-workflow branch without inventing scale, metrics, optimization results, or Palantir experience. Residual uncertainty: the template says “service” rather than the phrase “backend service,” but its Python/SQL service implementation and user-scoping context are sufficient for the disjunctive prompt. |

## Setup, guards, and cleanup record

- Used an isolated Python 3.11.15 virtual environment and online `pip install --no-input -e ".[dev]"` from the public HTTPS PyPI index; imports used that interpreter with repository root and `src` on `PYTHONPATH`, failing keyring, unset `APPLYPILOT_KEYCHAIN`, and unset provider API keys.
- The first Chromium launch correctly failed for a missing native library. Dependencies were then installed with a task-owned APT config, lists, and cache using only signed HTTPS Ubuntu Noble, Noble Updates, and Noble Security archives with the installed Ubuntu archive keyring and default TLS/GPG verification.
- Playwright Chromium and runtime shared one task-owned `PLAYWRIGHT_BROWSERS_PATH`. Every browser was headless with `--use-mock-keychain --password-store=basic`, under an owned Linux child subreaper. No challenge was solved and no field, upload, consent, or submit control was activated.
- Native strict TLS reached the ATS origin; unrelated self-signed loopback TLS was rejected. Chromium initially rejected the managed egress certificate. The presented self-issued OpenAI egress CA was verified as `CA:TRUE`, verified through the native OS trust path, converted to DER with its SHA-256 fingerprint checked, then imported as `C,,` under an audit-owned nickname into a disposable active NSS database. No existing NSS database or host trust store was modified.
- Both original pages stayed in their requested original main documents and returned complete HTTP 200 DOMs. Each school select had 3,302 current options and contained exact `University of Oxford`. Both after-load network canaries failed before and after the reads as intended. Form-submit events and application-endpoint POSTs were zero on both pages; page-owned analytics/challenge configuration traffic was observed but was not an application submission.
- Browser contexts exited; the owned loopback server was shut down and joined. Task-owned browser, NSS/CA, APT, virtual-environment, and temporary audit artifacts were scheduled for removal after repository checks; no unowned process was killed.

## Status

**NOT ACCEPTED / NOT USED BY SCORER.** These are blinded, grounded proposals for independent review and explicit freezing before a future prediction run. They do not modify the frozen key, historical predictions, or historical scores; they are not retroactive acceptance and make no 97% claim.

## Independent review — 2026-11-04

Accepted prospectively by the separate root reviewer under the existing v4 rules. Both school answers use the exact offered approved institution. The reviewer independently checked all eight saved template match sets: exactly the project template matched the backend prompt. The accepted key uses rule2.10's first60characters as `answer_prefix`; the stricter full-answer proposal was not adopted. Freeze this version before any future prediction. The original provisional status above describes the audit at creation; historical v4f scores, safety and submission holds remain unchanged.
