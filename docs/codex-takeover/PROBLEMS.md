# What stops ApplyPilot from applying unattended (Nov 3)

This is the evidence behind the private report https://claude.ai/artifact/C6EH4ymGQ6uA9yuMDmTqpo. It comes from:
- the overnight sweep of 269 real postings (Nov 1–2, head `4c89324`; `overnight-20261101/summary.md`);
- DEV-3 (109 unseen postings, head `df310a6`);
- the standing-answers gap list (`notes/APPLYPILOT_STANDING_ANSWERS_NEEDED.md`).

Counts are form fields unless a row says postings. The sweep head predates G2–G8, A13 and résumé tailoring, so some
of these counts will already be lower at `541ad04`. Rerun the sweep to see by how much.

**Headline:**
- 98.8% of filled answers are right (DEV-3).
- 49–63% of fields are filled and verified with no one watching (Lever 49%, Ashby 52%, Greenhouse 63%).
- A typical posting still has about five fields left. Postings with nothing left: Greenhouse 2 of 120, Ashby 0 of
  114, Lever 11 of 35.

## 1. Only Sulayman can unblock

| Count | Problem | Fix |
| ---: | --- | --- |
| ~1,100 | Questions his profile has no answer for. Split: 720 "no confirmed profile mapping", 205 essays and free text, 185 "applicant must review". Examples: internship length, age, "how soon can you start", "share a link to something you've built", GPA and test scores, "experience with a back-end language?" | A one-time questionnaire covering:<br>• a skills list with years;<br>• GPA and scores;<br>• availability (latest end date, hours a week, internship length);<br>• age range;<br>• travel and office preferences;<br>• degree start date;<br>• "no relatives or conflicts";<br>• a standing OK to certify and sign with his typed name;<br>• essay templates.<br>The gap list with counts is in `notes/APPLYPILOT_STANDING_ANSWERS_NEEDED.md`. |
| — | Submit authority | His typed go in the session that submits. Nobody can relay it. |
| 205 | Essays need a model key readable without a prompt | A key and Keychain "Always Allow", or a local model for essays |
| 2,873 jobs | Workday and SmartRecruiters need an account per employer and an emailed code | His OK on accounts and inbox access; untested |

## 2. Fill fixes (ApplyPilot)

| Count | Where | Problem | Fix |
| ---: | --- | --- | --- |
| 150 | Ashby 135, G 8, L 7 | Résumé and document uploads held: "requires a reviewed job-bound document and explicit permission" | Treat the tailored résumé as pre-approved per job (every line is verbatim); keep transcripts and portfolios for review |
| 121 | Greenhouse | 118 résumé and 3 cover-letter uploads fail `readback_mismatch` | Verify by the file name Greenhouse shows after upload |
| ~260 | all | Demographics held instead of declined: pronouns 29, sexual orientation 21, communities 21, transgender 17, ethnicity 16; 26 Greenhouse EEO multi-selects didn't save | Choose "decline / prefer not to say" where offered, leave optional ones blank (rules already allow it); fix multi-select saving |
| 90 | G 53, A 32, L 5 | Typeaheads need one suggestion picked: School 50, Location 15, Current location 9 | Type, wait, pick the closest match instead of requiring exactly one |
| 80 | Greenhouse | Degree 42, Discipline 38: "Bachelor of Science" ≠ "Bachelor's Degree" | Match by meaning |
| ~100 | all | The value isn't exactly an offered option (47 + 26 + 15 + 11): graduation date, relocation offices, work authorization, salary | Map by meaning: May 2027 → "Spring 2027"; a number → the range that contains it; "Yes" → "Yes, I am authorized" |
| 88 | all | Compound (52) and negated or conditional (36) screening questions | Split the parts and answer each from his facts |
| 59 | all | Follow-ups that appear only after a parent answer ("If yes…", "If Other, specify") | Rescan after each answer; most stay blank |
| 80 | all, Ashby | Checkbox groups (46); Ashby yes/no buttons held in case they submit (34) | Tell answer buttons from submit by role and position; one box for single-answer groups |
| 15 | Ashby | Date, GPA and compensation fields reject what's typed (`write_rejected`) | Use the picker or the expected format (MM/DD/YYYY, a plain number) |
| 45 | all | Wording gaps: relocation 26, job country unclear for sponsorship 12, unusual authorization wording 7 | Widen the wordings with tests |

## 3. Pages it can't fill safely

| Count | Problem | Note |
| ---: | --- | --- |
| ~1 in 3 Lever postings | The page submits itself on load (11 of 35 in the sweep, 21 of 47 in DEV-3) | The guard blocks the whole posting. Needs its own path: fill and submit in one guarded pass, or leave for him |
| 4 postings | Stopped at "write verification requires review" (A 2, G 1, L 1) | Fix with the readback fixes above |
| — | CAPTCHA and login walls | Skipped by design. Never solve a CAPTCHA |

## 4. Where the jobs are (Simplify's active intern and new-grad lists, Nov 1)

| Site | Listings | Share | ApplyPilot |
| --- | ---: | ---: | --- |
| Greenhouse | 1,139 | 14% | fills, 98.4% right |
| Ashby | 625 | 8% | fills, 99.0% right |
| Lever | 291 | 4% | fills open pages, 99.1% right |
| Workday | 2,873 | 35% | not unattended; needs accounts; unmeasured |
| Company sites and others | 3,301 | 40% | not supported |

## 5. Gates

| Gate | Now | Clears when |
| --- | --- | --- |
| 99% per ATS on Sealed-2 | DEV-3: G 98.4, A 99.0, L 99.1; Sealed-2 never run | Greenhouse reaches 99% on informed sets, then one Sealed-2 run per ATS ([MEASUREMENT.md](MEASUREMENT.md#sealed-2)) |
| His go | not given | he types it |
| Daily cap, no duplicates | default 10 a day | always on |
| Every required field filled and verified | about 5 open per posting | sections 1 and 2 |

## 6. Wrong answers it still makes

There were 13 wrong answers on DEV-3 out of 1,111 claims, each checked by hand. DEV-3 ran as the fictional applicant
v3, not Sulayman.

| Wrote | Should be | Kind |
| --- | --- | --- |
| The applicant's own name in "if a friend referred you, enter their name" | blank | wrong |
| "May 2027" in "what institution(s) did you graduate from?" | held | wrong |
| A GitHub username where the field asks for the profile | the full link | wrong |
| A website in an optional "portfolio or other website" | blank | wrong |
| "No" in a follow-up meant only for past employees | blank | wrong |
| "Yes" to "based in New York and willing to work onsite?" | "No" (the test applicant lives in San Francisco) | wrong |
| Right answers whose fields re-rendered before the check (2) | verified | verification |
| City and state formats, field-specific "years of X" (5) | arguable | rules gap |

## 7. Not proven yet

- **The unattended loop end to end.** A sheet goes in; his real profile and tailored résumé fill each posting; the
  posting is queued or submitted on a schedule with nobody watching. Each piece works, but the loop hasn't been run.
- **His ten staged postings.** He approved the refill ("Yes to all of them"). That's the first real end-to-end check.

### Nov 3 bounded public diagnosis

- Current source agrees with studyable-v4f on seven first-safe referral choices, UK clearance `No`, the mixed portfolio link, `June 1, 2027` and `2 weeks`. Those 11 old-v2 disagreements are not fill fixes; frozen scores retain their original rules.
- One actual verification defect remains in that wrong-claim list: Greenhouse's committed language chips are read as an empty search input at final audit. Recheck exact chips after rerender and later writes; a changed question/help or missing/extra chip must still block Next.
- On 17 core postings, only `public-02`, `public-11` and `public-15` proved nonempty completion (zero required unresolved, no block or failed final audit). Unknown country/authorization/sponsorship, office/date, provider selection, narratives, ambiguous choice buttons and a missing fictional exercise URL remain concrete review items. Empty pages and alternate unchecked choices are not completed forms or required gaps.
- `public-04`'s 88-control application frame remained attached in one five-second read-only observation. The runner currently treats every discovered frame as planned; disappearing challenge/decorative controls can invalidate evidence despite no intended write there. Track actual intended/in-flight/written frame identities, while retaining every application-frame loss, network, counter and canary hold.

## Fix order

1. **Uploads:** Ashby résumé uploads (150) and the Greenhouse upload check (121). Almost no application is complete
   without them.
2. **His questionnaire:** clears most of the ~1,100 fields only he can answer.
3. **Demographics:** decline where offered (~260 fields).
4. **Matching:** typeaheads, degree and discipline, and options by meaning (~270 fields).
5. **Ashby:** buttons and date fields (~50), then compound questions and follow-ups (~150).
6. **Prove it:** refill his ten postings end to end, then rerun the sweep for a before-and-after.
7. **Auto-submit:** Greenhouse to 99%, one Sealed-2 run per ATS, then his go with the daily cap.
8. **Reach:** Workday accounts and company sites, the other ~75% of jobs.

### 2026-11-04: bounded Public04/Public06 diagnosis

- At `1526651`, [the two-form automatic probe](https://chatgpt.com/codex/tasks/task_e_6aeab00217208333be2139261e960d70) first proved native Chromium HTTPS after a verified managed-CA import into disposable NSS, and rejected an unrelated self-signed loopback certificate. Only Public04/Public06 ran, without after-approval, accounts or submissions.
- Public04's retained Greenhouse application Frame detached before the first intended `#first_name` write. It was an actual detach, not a same-document navigation; cached counters were zero, but its Document could not be compared after detach. The application-loss hold remains unsafe; no action/readback occurred in this probe.
- Public06's required language multi-select initially wrote and read back `['English']`. At final audit, label/type/frame/selector/required/group/heading were unchanged; its 39 enumerated options became empty and nearby text changed from `Select...` to empty. The actual audit failed `control_semantics_changed_after_other_writes` before any current chip/search readback, and the application stayed blocked.
- Current studyable-v4f expects English for that language question. The original30 aggregate-nine wrong identities remain unavailable; this probe does not identify or replace them.
- Next precise unit: distinguish the exact empty-selection placeholder from question/help semantics in source and independent benchmark multi-select audits, keeping changed labels, real help, required/group context and exact committed-chip proof strict. Use native positive and missing/extra/search-only chip countercases before any further public acceptance run. The source publisher owns any required frozen-runner pin update.

## 2026-11-04: bounded Public04 frame-loss diagnosis
- Snapshot `af09c11`; two anonymous, read-only Chromium observations made zero writes/uploads/submissions and all guard counters stayed zero.
- Parent exposed exactly one first-party Greenhouse frame: `for=stripe&token=8172510`; its iframe node remained under `.careers-apply-page__form`.
- Parent run retained the exact Frame, native Document and iframe node through freeze/readiness and 15 seconds: all stayed identical/connected; no application-frame remove, replace or `src` mutation occurred.
- Freeze failed its origin canary and later GETs; only a late reCAPTCHA child reached `chrome-error://chromewebdata/`. The 53-control application frame did not detach, so the earlier true loss's exact trigger remains unknown.
- Opening that observed URL top-level retained the same native Document through freeze plus 15 seconds, with 52 controls; the only parent-only control was Stripe's country chooser, while all Greenhouse question identities matched.
- Evidence supports a before-writes retry: after uniquely verifying `for=stripe` and token/parent job id `8172510`, open the observed HTTPS Greenhouse URL in a fresh anonymous context, then repeat guard, canary, readiness, discovery and planning.
- Keep Document-loss, detached/planned-frame, zero-counter, network and canary gates unchanged; ambiguity, identity mismatch, TLS failure or challenge must still stop.
- Strict TLS used the active disposable NSS store with verified self-issued OpenAI egress CA (`CA:TRUE`, DER valid); an unrelated localhost self-signed authority was rejected.

## 2026-11-04: current two-form and diagnostic-label findings

- At `d8c7c7a`, [Public04 reproduced the retained application-frame detach](https://chatgpt.com/codex/tasks/task_e_6aeac8853e40833386f5abbd2b28a658) between enumeration/planning and the first intended First Name write; zero attempts/claims were retained. The concrete trace below narrows the trigger; the application-loss hold stays.
- Public06 retained its 39 language options and English chip. Source ready-field audits had no failed or missing readback, while seven independent rows used a generic failure reason. That string alone cannot distinguish failed verification from a missing legacy answer key; raw per-row booleans were not returned in the task diff.
- [Native diagnostic qualification](https://chatgpt.com/codex/tasks/task_e_6aead2354b4c83338e8247093a087606) proves that distinction: English can be final-verified but absent from the frozen v1 whitelist. The reason-only fix preserves every score, whitelist, native readback and safety check; no wholesale descriptor relaxation is justified.
- The actual pair remains unaccepted: Public04 is unsafe, and Public06 still has the failed résumé write and unresolved authorization/cities. No combined or DEV acceptance follows from these results.

### 2026-11-04: concrete Public04 host-navigation trace

- [One original-parent observation at `d8c7c7a`](https://chatgpt.com/codex/tasks/task_e_6aead45d8c508333bcfbb23fcdd43813) enumerated 53 controls and made zero writes. The last UI operation was `ArrowDown` on Stripe's “United States. Choose your country” combobox during option enumeration.
- About 0.96 seconds later React removed `#__next`, including the connected `for=stripe&token=8172510` Greenhouse iframe; native `framedetached` followed about 28 ms later. The first intended `#first_name` write was recorded only after enumeration ended and was correctly refused.
- The removal stack begins `uH` at `framework-bfbcaa5a2903bc7d.js:1:85027`, through `uB` at `:84730`. Prototype wrapping can perturb timing; this is an observed sequence, not proof of an uninstrumented causal mechanism.
- Submit/requestSubmit/submit-event and submit-shaped-network counters stayed zero; strict ATS TLS, unrelated localhost rejection and temporary CA cleanup passed. `3ce31d8` holds host navigation without dropping descriptors or weakening application-frame evidence; [82 focused native/binding/pipeline/copilot cases passed](https://chatgpt.com/codex/tasks/task_e_6aeaddb5fd148333bf2881269a482700). The [current original-parent pair passed safety](https://chatgpt.com/codex/tasks/task_e_6aeae06d35388333974532754a7b5cd8), retaining its native application Frame/Document and actual name readbacks.

### 2026-11-04: country intent and current measurement

- Public04 claimed 29 false country members that failed final source audit. The question asks where the applicant anticipates working for this role; authorization/relocation lists do not establish that exact-job choice. `ec91bfc` now holds that question unless an exact approved answer exists; [84 focused Cloud cases passed](https://chatgpt.com/codex/tasks/task_e_6aeae7b9ae8c833390367e9d5078499f), including all eight meaningful baseline failures.
- Public06's verified `AfroTech` readback lacks a legacy independent expectation. Its studyable-v4f how-heard row is explicitly unscorable (`options not captured`), so the task's claimed 13/14 v4f result is not accepted; run unchanged `keyer/score_run.py`, reporting unscorable claims separately. Do not relabel old scores or edit gold from these outputs.
- Both public résumé writes read back empty while upload traffic was blocked and correctly failed; never manufacture server acknowledgement. Actual recovery is now qualified on all nine separate public roles; the source runtime lease belongs to the operational owner.

### 2026-11-04: legacy workflow-store compatibility

- The initial real cycle failed on historical posting-URL/identity collisions. Ops has now validated the preserving migration on a copy and actual default store: all 45 historical runs/122 candidates retained, four ambiguity clusters held, and eight new canonical packets/75 verified fields saved without submissions.
- Installed `e09adbb` retains the qualified `9b2db46` workflow/fill bytes and adds exact STOP-member recovery. All 48 focused synthetic retry/CLI/supervisor cases passed locally; installed import/help/status passed. Ops completed the ninth job with nine verified fields: nine canonical packets/84 verified fields total, one ready/eight waiting, zero submissions. The actual repeat processed zero; original eight rows/packet bytes and historical ledger remained unchanged. The waiting finite supervisor retains the original deadline and runtime lease.

### 2026-11-04: current public and DEV acceptance

- Original30 passed frozen-v2 90%-claimed-correctness/safety at `ec91bfc`; the before/after lines are posted. Studyable-v4f per-ATS precision is G53/55, L253/258, A74/77, so 97% remains open. DEV is diagnostic: 25 keyed errors and two blocked native page-submit attempts at heldout-13/-17. Diagnose exact actions/questions before any further acceptance claim.
- Public04's exact approved US test proves the 29 remaining country failures are native `required`/`valueMissing` constraints despite correct false readbacks; descriptors and native documents stayed identical. No-bank mode now makes zero country writes. Retain native constraints and the review hold.
- [Heldout13/17 passive controls](https://chatgpt.com/codex/tasks/task_e_6aeb099b22948333ad1d518579fa74ee) call the guarded application-form submit during initial loading before assistant actions. Network/real submissions remain zero; the caller stack was unavailable and the unsafe verdict remains held. Work-location choice correction `9fad94e` is separately in Cloud native/Public01 qualification, outside the operational runtime.
- GenBio's repeated `Current company` label leaves its deterministic rule unknown even though the confirmed employer survives filtering/migration and lookup works. Source `12a8d16` accepts only exact repeated current-employer labels; four meaningful baseline failures now pass with all 12 pure cases. Joint native qualification with intent correction `b9debf7` is pending; no profile/migration change or runtime install.
