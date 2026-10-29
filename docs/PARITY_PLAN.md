<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# Copilot parity plan (October 28, 2026)

Sulayman asked for ApplyPilot to have all of Simplify Copilot's functionality.
This table maps each capability, as observed from the product's behaviour, to
ApplyPilot's state and the task that builds it. Everything is clean-room. No
Simplify code, selectors, recipe data or assets are used; the behavioural
summary is in the rea-simplify study (outside this repository).

| Capability | ApplyPilot before today | Task |
| --- | --- | --- |
| Fill in the applicant's own signed-in browser | Headless Playwright dry runs only | PX01 Chrome extension, PX02 local companion server |
| Field discovery across frames, re-scan after page changes | Yes (engine) | — |
| Framework-aware writes with read-back and per-field states | Yes (engine) | — |
| Dropdowns and comboboxes, including option lists that open on click | Native selects only | CV01 (merged) |
| Checkbox lists and multi-select | No | CV02 (merged) |
| EEO answers from applicant preferences | Always sent to review | CV03 (merged) |
| Screening facts (authorization, sponsorship, clearance, office, timezone, experience) | Partial | CV05 (merged) |
| Résumé and cover-letter upload | Off | CV06 (merged, dry-run guarded); PX01 in the live browser |
| Location and school typeahead | No | CV07 (merged, GET-only allowlist) |
| Continuous multi-page fill, auto-continue separate from submit | Yes; submit is never automatic | PX06 settings expose it |
| Account step (Workday sign-in or create account) | Stops with no explanation | PX10 hand-off: the applicant signs in, ApplyPilot resumes; never creates accounts |
| AI answers for unknown questions, batched with job context | No | PX03 (suggestions; filled only after approval) |
| Narrative answers (why us, tell us) | No | CV10 (merged) drafts for review |
| Saved answers and reuse | Exact-context answer bank | PX05 captures the applicant's edits and corrections |
| Résumé choice and keyword match score | Document selection only | PX04 |
| Cover-letter templates and generation | Generator only | PX04 templates and PDF |
| Consents and attestations | Sent to review | CV09 (merged) held for exact-job approval |
| Settings and field/category exclusions | No | PX06 |
| Application tracker, unsupported-page save, manual "I applied" | Tracker drafts | PX11; the IDL inbox is with APPLYPILOT-LOCAL |
| Applied badges on job lists | No | PX11 export for InternshipDeadlines and the extension |
| ATS breadth | 10 recipe scaffolds; 3 ATSs measured | PX07 enterprise, PX08 small and mid-size, PX09 modern career sites; Workday and SmartRecruiters with APPLYPILOT-ATS2 |
| Approval before anything is sent | Exact-job approval CLI | CV08 (merged) deadline-ordered review page |

Deliberately different from Simplify:

- **Submission:** ApplyPilot never presses a final Submit. In the browser,
  Sulayman clicks it; headless runs submit only after an exact-job approval.
- **Accounts:** ApplyPilot never stores job-site passwords or creates accounts.
- **Measurement:** reported numbers are verified read-backs against
  independent expectations, never a fixed seconds-per-field estimate.

## Coverage

The 19.31% baseline predates the CV wave. Measurement v2 and the live
re-measures are recorded in `docs/validation/APPLYPILOT_REMEASURE_*.md`. Live
browser filling (PX01) is where Workday's account-gated forms and challenge
pages become reachable, because Sulayman signs in and solves those steps himself.
