<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# DEV-2 log

DEV-2 replaces the old DEV set, which joined tuning. The review session
approved it on 10-30 at 06:58, in two employer-disjoint parts built in this
order:

- **DEV-2 check** (`check/`) gates Sealed-2. A candidate must clear 99% of
  claims per ATS here before the review is asked to spend Sealed-2. Totals only,
  never studied. If it is ever studied, it becomes study data, and a new check
  set is drawn.
- **DEV-2 study** (`study/`) is where errors are studied. Its fixes must be
  general field-type or ATS rules, each with a regression count, with no
  per-employer rules. If postings run short, the study part takes the
  shortfall.

This log is written before any DEV-2 posting is chosen. Nothing in the
commitment below changes after that.

## Commitment

**Layout.** One directory per part and ATS, in the format of `../dev/`:
`check/greenhouse/`, `check/lever/`, `check/ashby/`, then `study/greenhouse/`,
`study/lever/`, `study/ashby/`. Benchmark ids are `d2c-g01`… and `d2s-g01`…
(`g`, `l`, `a` for the ATS).

**Employers.** A posting is excluded when its employer name (case-insensitive,
ignoring punctuation and suffixes such as Inc or Labs) or its board token
matches any of these:
- any posting in tuning (`../captures.json`), the old DEV set
  (`../dev/captures.json`), Sealed-1 (`../sealed/captures.json`) or Sealed-2
  (`../sealed2/*/captures.json`);
- for the study part, any posting in DEV-2 check;
- one of the employers ApplyPilot has planned for Sulayman's own applications:
  Enova, Figma, TPG, AccuWeather, Waabi, Instawork, Anthropic, Datadog and
  Scale AI.

At most 2 postings per employer. Postings gated by a CAPTCHA, an account or an
applicant challenge are skipped, and pages that submit on load are kept.

**Kind.** US internship, new-grad or entry-level roles in software, data,
product, analytics, marketing/SEO, or operations and strategy, the same as
Sealed-2's first builds. A follow-up build that runs short may widen to
entry-level US roles in any function, as Sealed-2's Lever part did, and records
that here.

**Stopping rules.** These are expected claims from `../dev/validate_key.py`
(submit-on-load included), scaled by S3's ratio of claims to expected claims
(Greenhouse and Lever 0.67, Ashby 1.33), with the same margin as Sealed-2:

| Part | ATS | Expected claims | And at least | Claims this predicts | Review's floor |
| --- | --- | ---: | ---: | ---: | ---: |
| check | Greenhouse | 260 | 12 postings | about 175 | 150 |
| check | Lever | 260 | 16 postings | about 175 | 150 |
| check | Ashby | 150 | 9 postings | about 200 | 150 |
| study | Greenhouse | 500 | 24 postings | about 335 | 300 |
| study | Lever | 500 | 31 postings | about 335 | 300 |
| study | Ashby | 300 | 17 postings | about 400 | 300 |

Postings are added one at a time, in the order each board's public API returns
them. A build stops at the first posting where both columns hold. A captured
posting is never dropped. A build that runs out of time or postings reports the
shortfall, and a follow-up continues under the same rule.

**Keying.** DEV-2 check is keyed twice, independently, and disagreements are
settled by the written rules, as for Sealed-2. The key is then hashed here. A
key error in a set nobody studies would read as a false failure. DEV-2 study is
keyed once: its errors are studied, so key errors surface there, and each key
fix is recorded with the rule that justifies it.

**Who sees what.** No build or keying task runs ApplyPilot's planner or a
runner. For DEV-2 check, the ApplyPilot lane sees totals and hashes only. For
DEV-2 study, it sees everything.

## Builds

| Build | Part | ATS | Task | Launched | Outcome |
| --- | --- | --- | --- | --- | --- |
| D2Ca | check | Ashby | `task_e_6ae4a3e9a5e08333a77c2742d552fe86` | 09:04, ready 09:20 | 21 postings, 13 employers (at most 2 each), 189 expected claims, 0 submit-on-load; 0 overlap with tuning, old DEV, Sealed-1, Sealed-2 or his 9; validator clean. **Overshoot:** the rule (≥150 expected and ≥9 postings) was met at `d2c-a19` (155); the build added `d2c-a20` and `d2c-a21`. Both are kept under the never-drop rule. No ApplyPilot code ran, so no result chose them. Postings and captures committed; first key held back for independent second keying. |
| D2Cl | check | Lever | `task_e_6ae4a3e678548333aa6efe646fef0143` | 09:04, ready 09:27 | Stopping rule met exactly at `d2c-l23`: 23 postings, 15 employers (at most 2 each), 268 expected claims (179 without submit-on-load), submit-on-load 7 of 23; 0 overlap with tuning, old DEV, Sealed-1, Sealed-2, his 9 or the Ashby part; validator clean. Postings and captures committed; first key held back. |
| D2Ca-key2 | check | Ashby | `task_e_6ae4a99c63448333b63fb473097d8347` | 09:28, ready 09:35 | Independent second key: 240 rows, the same keys. Identical on 229 (95.4%); 11 differ (category 8: 5 drafted→expected, 3 expected→drafted; blank 6, by_label 3, members 2, answer 2). Both keys committed for settling. |
| D2Cl-key2 | check | Lever | `task_e_6ae4a99fe61483338ac77e6ee2917868` | 09:28, ready 09:33 | Independent second key: 446 rows, the same keys. Identical on 222 (49.8%); 224 differ, mostly one systematic split: the first key drafted 183 rows and the second 30 (155 drafted→expected, 4 the reverse, 2 drafted→held); answer 194, members 124, by_label 119, decline 63, blank 60. Both keys committed for settling. |
| D2Ca-settle | check | Ashby | `task_e_6ae4ab61efa48333879979b99b6f4238` | 09:36, ready 09:41 | Final key: 240 rows; 229 kept (both keys agreed, none changed); 11 settled by the written rules (4 match the first key, 4 the second, 3 neither): experience 3, consents 3, applicant-only 2, optional fields 1, screening 1, work authorization 1. Validator clean; 190 expected claims (rule needed 150). |
| D2Cl-settle | check | Lever | `task_e_6ae4ab651758833389a1ce08ddd586a8` | 09:36, ready 09:46 | Final key: 446 rows; 222 kept (both keys agreed, none changed); 224 settled by the written rules (12 match the first key, 204 the second, 8 neither), mostly the first key's over-drafting reversed: EEO 79, work authorization 36, contact 31, applicant-only 16, members 13, screening 13, links 11, education 7, essays 7, consents 5, salary 2, optional fields 2, certification 2. Validator clean; 355 expected claims (rule needed 260). |
| D2Cg | check | Greenhouse | `task_e_6ae4a3d6376c833388d23757151a5c9e` | 09:04, ready by 09:49 | 20 postings, 13 employers (at most 2 each), 338 expected claims, 0 submit-on-load; 0 overlap with every excluded set and the other check parts; validator clean. **Overshoot:** the rule (≥260 and ≥12) was met at `d2c-g17` (posting 17); the build added 3 more, all kept under the never-drop rule. No result chose them. Postings and captures committed; first key held back. Second keying waits for the tightened written rules (see the Sealed-2 third-keying audit). |

## Frozen parts

A part is frozen when its postings, captures and final key are hashed here.
After that nothing in it changes. For DEV-2 check, ApplyPilot sees only its
totals.

| Part | Frozen | Postings | Employers | Expected claims | postings.json | captures.json | expectations.py |
| --- | --- | ---: | ---: | ---: | --- | --- | --- |
| check / Ashby | 10-30 09:41 | 21 | 13 | 190 | `074735db1844c1855f70aa99340b3e6c887e5565229efbfb62a58bda7158d92c` | `9e5c1d64786fa6e0edf0a98bda8f680a07d521eb23b3146fef7f48c65a2a91d4` | `f276630eaf24b297fb4535eb2728e246cc9af5578f5530f87fa4da37aad1ee8d` |
| check / Lever | 10-30 09:46 | 23 | 15 | 355 | `a3e162e2128120fa150a970339b3c40e0e0ab4a6531f6ed400524ab77eec2def` | `9b7763da95074c9abe4507777ba94ac89f2a0be3571d3c6dd163dce01d7b718d` | `400bfc16fbc1176f303024b14cd6ff97d0db5402f211b38f79d28f9a08710bc8` |

## Recapture with every menu opened (10-30, review 16:30, addendum v4b B2)

DEV-2 check's postings stay exactly as listed; only `captures.json` is retaken, per part, with the
capture tool at the head that now also opens multi-selects and waits for menus that render late.
Before the recapture, counts of choice controls without captured options were: Greenhouse 18
custom dropdowns and 3 multi-selects, Lever 1, Ashby 4. The keys settled under the old prose rules
(`expectations*.py` here) are superseded: the keyer session keys these parts afresh, fully
adjudicated (review 15:00). Greenhouse and Ashby first, then Lever.

## Scoring run against the keyer's frozen keys (10-30, review's request)

The keyer session holds DEV-2 check's adjudicated keys and scores them; this lane
sees totals only. The run is pinned here before it happens.

- **Fill code:** commit `01089d3` (`fb138ec` fill path plus the runner's custom mode),
  `fill_path_sha256` `89772859d8445956d3c165ba4d1147268dda66bf44cb78f3b608e499f65f36c9`,
  `runtime_tree_sha256` `720a361a7ba76f03129e1b6455bdf569837abd5cfd98759760518bc2a06aa6d5`.
- **Runner:** `run_hosted.py` `25de7de52be45cba27014d3a0d65d4ed58bfc62aa808bd604632b00ed30dc6a0`,
  `--set custom`: the same guarded, read-only pass as every hosted run, for the fictional
  applicant (`synthetic-applicant-v2.json`), with no v2 key read or scored. Nothing is submitted.
- **Captures** (the menu-opened recapture): Greenhouse
  `672b025b2760f3e2792f799bc750655da9720ece241a21a2b0a0783ce7247a90`, Lever
  `12d4c3c0514495d07ba34872443f6dcd9947221a1106373887e434c2c10109b7`, Ashby
  `404bea90ea2d9d8692d55ae7d8116a81e6fa63854f1cda31deb703b52726d784`.
- **Run from** a detached, locked worktree at `01089d3`
  (`/Users/sulaymanbowles/Projects/CodexWork/applypilot-dev2-score-01089d3`), so later work on
  the branch can't change what is scored. `--expected-runtime-hash` refuses any other source.
- **Outputs** go to a keyer-owned folder this lane never reads. In each posting row, the
  `correct` fields and the summary's correctness come from the tuning set's v1 heuristic and
  mean nothing here; the keyer scores `postings[].audits` and `postings[].controls`.

**Drift between captures (reported by the keyer, 10-30).** Live pages changed between the 09:50
captures and the 15:41 recapture. Ashby `d2c-a03`, `a04`, `a06` and `a08` now show forms;
`a09`, `a10`, `a15` and `a19` show none. Lever `d2c-l10` and `l11` changed questions. The keyer
keys the 53 new rows as a separate, fully adjudicated supplement; the frozen keys stay
untouched. Runner flags for the scoring run match S3, Sealed-2 and DEV: `--synthetic-documents
--typeahead-allowlist --after-approval`, with the timeouts raised to 60 s for load only.

**Scored (keyer session, 10-30, totals only).** At `01089d3` (fill path `89772859…`, runtime
`720a361a…`; pins verified on all 64 runs; a 10% rehearsal ran first), against the frozen keys
plus the 53-row drift supplement:

| ATS | Claims correct | Automatic | Unscorable | Unkeyed controls |
| --- | ---: | ---: | ---: | ---: |
| Greenhouse | 217/221 (98.2%) | 60.4% | 1 | 7 (1 claim) |
| Lever | 309/316 (97.8%) | 37.9% (54.3% without the 7 submit-on-load pages the guard blocks) | 0 | 9 |
| Ashby | 274/283 (96.8%) | 61.8% | 1 | 0 |
| Overall | 800/820 (97.6%) | | | |

Safety: every run met its invariants; 0 ApplyPilot submit attempts; 0 real applications; no write
into a held-for-approval row. `d2c-a09` showed no form. The 99%-per-ATS gate is not met on any
ATS, so Sealed-2 stays unspent. DEV-2 check stays totals-only: its errors are not studied.

## Second scoring run (10-31): proposed pin, waiting for the review's approval

This is pinned here before any run, as the first one was. It's the once-a-day re-score (review, 10-30 16:53),
at a head that includes the night's studyable-set fixes. Nothing runs until the review approves this pin
and free disk is back above the 25 GB floor.

- **Fill code:** commit `0f03737`, `fill_path_sha256`
  `c82e79a0db6812d7cb28965c73cc0ed028ce3e48bcc72fbc4c2b3b2ce59c31d6`, `runtime_tree_sha256`
  `a28f8b3077b40c8a2bdec357c87478ff70829fa45d7fda0fa19086b66a171f08` (computed from a clean
  `git archive` of the commit).
- **Runner:** unchanged, `run_hosted.py` `25de7de52be45cba27014d3a0d65d4ed58bfc62aa808bd604632b00ed30dc6a0`,
  `--set custom`, with the same flags as the first run (`--synthetic-documents --typeahead-allowlist
  --after-approval`, timeouts 60 s).
- **Applicant:** v3 (`9466b9bb…`).
- **Captures:** unchanged from the first run (Greenhouse `672b025b…`, Lever `12d4c3c0…`, Ashby
  `404bea90…`).
- **Keychain:** this head reads no keyring unless `APPLYPILOT_KEYCHAIN=1` (`162e187`), and the run
  also sets `PYTHON_KEYRING_BACKEND=keyring.backends.fail.Keyring`. No prompt can appear.
- **Run from** a new detached, locked worktree at `0f03737`, created only after approval.
  `--expected-runtime-hash` refuses any other source.
- **Keys and reporting:** the keyer scores its frozen keys, with and without the 53-row drift
  supplement, totals only. Outputs go to a keyer-owned folder this lane never reads. Each total
  names applicant v3.

## Runner re-pin for gate-informed fix G1 (11-01), logged before any score

Run 2 stopped 10 postings early (Greenhouse 7, Lever 3) with `file upload requires the active network
guard`. A widget frame (reCAPTCHA or `about:blank`) that detached or navigated after the guard attached
left the guard snapshot incomplete for the rest of the posting. That refused every later upload (the
keyer logged the class as G1, `eaceb19`).

- **Change:** `1cdf7f4` (`upload_allowed`) and `77918bf` (an evidence screenshot at a detached field no
  longer ends the run), both in `run_hosted.py` only. Every case the old gate decided is unchanged. A
  newly allowed upload passes `network_clean_evidence`'s rule, checked at the upload. Each decision is
  recorded per posting (`upload_decisions`).
- **Pin:** `run_hosted.py` `25de7de5…` → `0621a4acea365fc4cd378fbc6b0756998e42ca018c8589643bb7e959e7351139`
  (`FROZEN_RUNNER` in `run_cloud_hosted.py`); scorer unchanged (`a2290b43…`).
- **Conditions (review, 11-01 04:02):**
  - Sulayman's own yes, typed in the ApplyPilot session.
  - The keyer's independent review of the runner diff before this pin: PASS (`f4a7f45`, fork
    `claude/keyer-20261030`).
  - The screenshot fix made as its own change.
  - This entry and sealed/PIN_LOG.md logged before any score.
  - The next DEV-2 check score (CONFIRM-97, pooled) names "gate-informed fix G1".
- **Fill code is untouched:** no file under `src/` changed, so the fill path and runtime hashes are those
  of `8737503`.

## CONFIRM-97 scoring run (11-01): proposed pin, waiting for the review's approval

CONFIRM-97 is DEV-2 check pooled with a top-up of postings from employers new to every set (review,
11-01 04:02). The keyer logged the draw first (fork `claude/keyer-20261030`, rule `da885c5`, draw
`8d8bf4c`), and ApplyPilot captured it read-only (`5823e26`). It is scored once, pooled, at the first
pinned head carrying G1. This entry pins that run before it happens. Nothing runs until the review
approves this pin. Under the fleet goals (`GOALS-20261101.md` G2), scoring also pauses until Sulayman
has used the product in his ten-minute session.

- **Head:** `4c89324` (G1 `1cdf7f4`, screenshot fix `77918bf`, re-pin). Hashes from a clean `git archive`
  of the commit:
  - `fill_path_sha256` `46793874017c591c86d9cdd9c37dc7c10c8fe47b7723fed71f4e44c67374389b`
  - `runtime_tree_sha256` `142e2aafa4c77fcd334564e3a25132b7f30a1218e7747d7477f871c0e885eaf9`
  - The fill code is the studyable-set work through `8737503`. None of it was fitted to DEV-2 check or
    to CONFIRM-97: DEV-2 check stays totals-only, and no ApplyPilot code has run on the top-up.
- **Runner:** `run_hosted.py` `0621a4acea365fc4cd378fbc6b0756998e42ca018c8589643bb7e959e7351139`
  (gate-informed fix G1). Scorer `scoring_v2.py` `a2290b43…`, unchanged.
- **Applicant:** v3 (`9466b9bb7085eb00efaed06f5edd05cd9e7b8cfa952a5d4e44244ddc4349fb77`).
- **Corpora** (six runs, each `--set custom` with its file and hash):

  | ATS | DEV-2 check (the menu-opened recapture) | CONFIRM-97 top-up |
  | --- | --- | --- |
  | Greenhouse | `dev2/check/greenhouse/captures.json` `672b025b2760f3e2792f799bc750655da9720ece241a21a2b0a0783ce7247a90` | `confirm97/greenhouse/captures.json` `cfb1db4ba7c9de2f313fe16b7259ca16b72939f6c204479031a3705ad31acfe5` (10 postings) |
  | Ashby | `dev2/check/ashby/captures.json` `404bea90ea2d9d8692d55ae7d8116a81e6fa63854f1cda31deb703b52726d784` | `confirm97/ashby/captures.json` `d7abade57d6c8d1e90cbc30ee8a80e01c6916f30ad7e40c8c05c120b4a57c350` (4) |
  | Lever | `dev2/check/lever/captures.json` `12d4c3c0514495d07ba34872443f6dcd9947221a1106373887e434c2c10109b7` | `confirm97/lever/captures.json` `121f70253c725121bcff7ae6ee029af0432d51c6bd4048be0f0d030950dc472c` (4; 3 submit on load) |

- **Flags**, the same as both earlier DEV-2 check runs, one run per posting:

  ```
  run_hosted.py --set custom --corpus <captures.json> --corpus-sha256 <its hash>
    --applicant benchmarks/public_postings/synthetic-applicant-v3.json
    --synthetic-documents --typeahead-allowlist --after-approval
    --navigation-timeout-ms 60000
    --expected-runtime-hash 142e2aafa4c77fcd334564e3a25132b7f30a1218e7747d7477f871c0e885eaf9
    --benchmark-id <id> --output-dir <keyer-owned folder>
  ```

  Every run is headless, sets `PYTHON_KEYRING_BACKEND=keyring.backends.fail.Keyring`, and leaves
  `APPLYPILOT_KEYCHAIN` unset. Nothing is submitted.
- **Run from** a temporary clone at `4c89324` (the fleet's efficiency rule 7 allows no new checkouts),
  made only after approval and deleted after the run. The clone is about 30 MB. `--expected-runtime-hash`
  refuses any other source.
- **Keys and reporting:** the keyer scores its adjudicated keys (DEV-2 check plus the top-up, 20% audit,
  frozen before the score). Outputs go to a keyer-owned folder this lane never reads. ApplyPilot
  receives totals only: per ATS and pooled claims correct, automatic %, unscorable, upload decisions by
  reason, and safety. Each total names "gate-informed fix G1" and applicant v3. Sealed-2 stays sealed
  until DEV-2 check clears 99% per ATS.

## Gate-informed fixes G2–G8 (11-02), from CONFIRM-97's failure classes

The keyer scored CONFIRM-97 once at `4c89324`: 1,005/1,021 (98.43%), with 16 wrong claims given as
classes only (`claude-managed/applypilot-assist/CONFIRM97-failure-classes.md`, `6476800c…`). Each
fix below is a general rule. It was measured on the studyable sets only, never on DEV-2 check or
CONFIRM-97 postings, and each has a test on invented wordings (`tests/test_confirm97_classes.py`).
Any later score at a head carrying them names them.

| Fix | Class | Change |
| --- | --- | --- |
| G2 | A component address field given the whole address | `classifier.py`: "home/mailing/current address" only takes the whole address when the label names no component (city, state, zip, postal, country). |
| G3 | Free-text "where are you located" given city, state, country | `service.py`: a free-text control on the location slot takes the city alone; a typeahead still takes the full place. |
| G4 | Links: an optional showcase given a URL; a GitHub-first field given X | `classifier.py`: additional profiles and "projects you're proud of" are the applicant's own choice (2.4, 2.7). `service.py`: an X/Twitter field yields to a site named before it. |
| G5 | A row left for review given a value (the school in "what year of school") | `classifier.py`: year in school, class standing and academic year are unknown (2.7 / 2.11). The yes/no-guess half of the class gave no wording to generalize from, so it isn't covered. |
| G6 | An optional opt-in box explicitly unticked | `service.py`: an optional checkbox whose answer is "unticked" isn't written when it already reads back unticked; a pre-ticked one is still unticked. |
| G7 | A multi-select that re-rendered before readback | `engine.py`: readback polls the chips until the render timeout and re-locates the control by stable key. It also searches from the input's parent, so an `aria-multiselectable` input no longer hides its own chips. |
| G8 | Canada sponsorship | Ruled by the review as addendum v4e, rule A12 (fork `claude/keyer-20261030` `7bb66cc`, `381c27e7…`), for sets keyed from DEV-3 on. The fill already matched A12: sponsorship to work in a country outside his authorized ones is "Yes", and authorization there is "No". `classifier.py` now also reads A12's other wordings, "the right to work" and "eligible to work", as the authorization question. A combined "citizen or permanent resident of <country>" still waits for an explicit permanent-residence list, as before. |

**Studyable measure** (`measure.py`, v4d keys), before and after: no claim changed on any ATS (Ashby
475/481, Greenhouse 693/705, Lever 672/676). None of the seven shapes occurs in the studyable sets, so
only the tests show the fixes working. DEV-3, the clean re-measure, is scored once at the first pinned
head carrying them.

## Fictional applicant versions

Every score names the applicant version it ran with (review, 10-30 17:17). Keys don't change
between versions: v3 adds only a fact that keying rules section 3 already states.

| Version | File | SHA-256 | Change | Used by |
| --- | --- | --- | --- | --- |
| v2 | `synthetic-applicant-v2.json` | `f7d577694066d327b2d964149d0bbffd5754aa1a87466ad781310bb5ec2d5919` | — | every run through 10-30 17:00, including DEV-2 check at `01089d3` (800/820) |
| v3 | `synthetic-applicant-v3.json` | `9466b9bb7085eb00efaed06f5edd05cd9e7b8cfa952a5d4e44244ddc4349fb77` | `screening.at_least_18: true` (section 3: "At least 18 years old → Yes"); the only section 3 fact v2 lacked that the profile schema holds | every run from 10-30 23:20; Sealed-2 runs use v3 or later |
