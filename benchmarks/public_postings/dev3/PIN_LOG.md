# DEV-3 pin log

DEV-3 is the clean, unseen 97% re-measure (review, 11-01 night): employers new to every set, CONFIRM-97 included,
keyed under rules v4 with addenda v4a–v4e by the independent keyer. It is scored once, at the first pinned head
carrying gate-informed fixes G2–G8. The keyer logged the draw first (fork `claude/keyer-20261030`: rule `7bb66cc`,
draw `e4df19a`, reserve call `8025ceb`). ApplyPilot captured it read-only (`f539089`, reserves `30a7941`) and has run
no planner, runner or fill on these postings.

## Scoring pin (11-02), logged before any run

- **Head:** `df310a6`, carrying G1 (runner), G2–G7 (`4b2ed6f`) and G8 (`df310a6`). Hashes from a clean `git archive` of
  the commit:
  - `fill_path_sha256` `50e1cc9c747e965754e70093896c91658dd1add8d372bfcf3b79a3520a164f85`
  - `runtime_tree_sha256` `8764c311f4810d4d2f63daf0d583c8dc5ab7527f55dd09459ddbf5823f3f96a3`
- **Runner:** `run_hosted.py` `0621a4acea365fc4cd378fbc6b0756998e42ca018c8589643bb7e959e7351139` (G1, the
  `FROZEN_RUNNER` pin). Scorer `scoring_v2.py` `a2290b43…`, unchanged.
- **Applicant:** v3 (`9466b9bb7085eb00efaed06f5edd05cd9e7b8cfa952a5d4e44244ddc4349fb77`).
- **Corpora** (five runs, each `--set custom` with its file and hash):

  | ATS | File | SHA-256 | Postings |
  | --- | --- | --- | ---: |
  | Greenhouse | `dev3/greenhouse/captures.json` | `3a2f9f441d8a1bb44435f505ac09eb79f51344d81049d396b61834405a874535` | 25 |
  | Greenhouse | `dev3/greenhouse/captures-r1.json` | `16c27790f7f15ba5669f4ac03a2fcffc4cdc0825ec9945530f5f9250330bd7d3` | 6 |
  | Ashby | `dev3/ashby/captures.json` | `2d0d61eb1b20a006262e5bdb92bfcc6bc6b09ea126e6bcf2fe945a52d4128131` | 31 |
  | Lever | `dev3/lever/captures.json` | `3d4d168449a8ad71dbc2841a62d2ee9886bd78e80e2e7ed18c45c134c5d8cb1a` | 27 |
  | Lever | `dev3/lever/captures-r1.json` | `44baec3ba38ca81d22756a7355d068807a68a00590eb0999c2f6a65629fe03e3` | 20 |

- **Flags**, the same as every DEV-2 check run and CONFIRM-97, one run per posting:

  ```
  run_hosted.py --set custom --corpus <captures file> --corpus-sha256 <its hash>
    --applicant benchmarks/public_postings/synthetic-applicant-v3.json
    --synthetic-documents --typeahead-allowlist --after-approval
    --navigation-timeout-ms 60000
    --expected-runtime-hash 8764c311f4810d4d2f63daf0d583c8dc5ab7527f55dd09459ddbf5823f3f96a3
    --benchmark-id <id> --output-dir <keyer-owned folder>
  ```

  Every run is headless, sets `PYTHON_KEYRING_BACKEND=keyring.backends.fail.Keyring`, and leaves
  `APPLYPILOT_KEYCHAIN` unset. Nothing is submitted.
- **Run from** a temporary clone at `df310a6`, deleted after the run (the fleet allows no new checkouts).
  `--expected-runtime-hash` refuses any other source.
- **Keys and reporting:** the keyer scores its adjudicated DEV-3 keys under v4–v4e. Outputs go to a keyer-owned folder
  this lane never reads. ApplyPilot receives totals only: per ATS and pooled claims correct, automatic %, unscorable,
  upload decisions by reason, and safety. Each total names G1–G8 and applicant v3.

## Scored (keyer, 11-02, totals only)

At `df310a6` (G1–G8), against the keyer's audited DEV-3 keys under v4–v4e (keyer PIN_LOG `dca6628`):

| ATS | Claims correct | Automatic |
| --- | ---: | ---: |
| Greenhouse | 373/379 (98.4%) | 64.0% |
| Ashby | 384/388 (99.0%) | 69.8% |
| Lever | 341/344 (99.1%) | 28.4% (65.2% on open pages; 21 submit-on-load pages blocked) |
| Overall | 1,098/1,111 (98.83%) | |

97% is met on every ATS, on unseen employers, with at least 300 claims each. Every posting was safe: 0 submit
attempts, and all 86 uploads passed on `guard_complete`. DEV-3 is now an informed set.

## After DEV-3: how-you-heard takes the first option (A13, v4f)

Sulayman, typed in the keyer session (11-02 evening): "for how did you hear, we just always need to choose the first
option. It really doesn't matter." The keyer pinned it as addendum v4f, rule A13. The fill now gives a how-you-heard
or referral-source choice its first real option in page order, past placeholders; a multi-select takes that one option.
A text field still takes his source ("LinkedIn", or the spreadsheet row's).

One deliberate difference from A13: an option that names a person or agency who sent him (a referral, a recruiter, an
agency, an employee, a friend) is passed over for the next real option. Choosing it would claim a referrer he doesn't
have and could open a required name field. The keyer left this edge to the fill.

Studyable measure: the keys there are v4d (rule 2.8, "LinkedIn"), so the 19 how-you-heard rows A13 changes read as
wrong against them (Ashby 1, Greenhouse 8, Lever 10). They are right under v4f. No other row changed.
