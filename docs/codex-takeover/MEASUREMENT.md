# Measuring ApplyPilot

This page is the short version of `benchmarks/public_postings/keyer/PIN_LOG.md`, which records every step from
Oct 30 to Nov 2: each draw, freeze, score and ruling, logged before the work it governs.

## What a score means

- **Claim:** a control ApplyPilot wrote. It's correct only if its readback verified and the key scores it `correct`
  or `correct_unselected`. A write into a row the key leaves drafted, held, gated or blank is a wrong claim.
- **Accuracy:** correct claims ÷ claims, per ATS and overall. The target is 97%; auto-submit needs 99% on Sealed-2.
- **Automatic %:** controls scoring correct ÷ scorable controls. This is coverage, and it's the number that's low.
- **Unscorable** rows (addendum v4b) and **unkeyed** controls (live drift after capture) are counted and left out.
- **A proof needs:** postings from employers the fill path has never been studied against, at least 300 claims per
  ATS, and a key that was built and frozen (by SHA-256) before the run. It's scored once, at a head pinned before
  the run.

The scorer is `keyer/score_run.py`. It uses `scoring_v2._score_control` unchanged, writes per-ATS totals (shareable)
and per-row results (kept private).

## The sets

| Set | Size | Status | Use now |
| --- | --- | --- | --- |
| Tuning (`public-*`) | 18 postings | development | fix against it freely |
| Old DEV (`heldout-*`), pilot, retired Sealed-2 | 28 + pilot + 89 | development | studyable keys below |
| DEV-2 check | 64 postings, 1,134 rows | scored at `01089d3` and `0f03737`; informed | regression check |
| CONFIRM-97 | DEV-2 check + a top-up of new employers | scored once at `4c89324`: 98.43%; informed | regression check |
| DEV-3 | 109 postings (G 31, A 31, L 47, incl. reserves) | frozen at `181d736`; scored once at `df310a6`: 98.83%; informed now | regression check |
| **Sealed-2** | G 629 rows, A 276 + 154 top-up, L 824 | frozen 10-30/10-31; **never scored** | the 99% auto-submit gate only |

**Studyable keys** are for fixing the fill path: `keyer/keys/studyable-{tuning,old-dev,pilot,s2-retired-*}` (v4d),
and `keyer/keys/studyable-v4f/` (the same rows, with how-heard choices re-keyed under A13). Fixes are measured on
these, never on a gate set.

## Scores so far

| Head | Set | Greenhouse | Ashby | Lever | Overall | Automatic % (G / A / L) |
| --- | --- | --- | --- | --- | --- | --- |
| `4c89324` (G1) | CONFIRM-97 | 388/396 98.0% | 290/293 99.0% | 327/332 98.5% | 1,005/1,021 98.43% | 61.7 / 62.6 / 36.4 |
| `df310a6` (G1–G8) | DEV-3 | 373/379 98.4% | 384/388 99.0% | 341/344 99.1% | 1,098/1,111 98.83% | 64.0 / 69.8 / 28.4 |

Both runs had 0 unsafe postings and 0 submit attempts. Lever's automatic % is low because about a third of its pages
submit on load and the guard blocks them (65.2% on DEV-3's open Lever pages). Totals are in `keyer/scores/*.json`.

The 16 wrong claims on CONFIRM-97 became failure classes G2–G8 (`notes/CONFIRM97-failure-classes.md`), and all were
fixed by `df310a6`. DEV-3's 13 wrong claims are in [PROBLEMS.md](PROBLEMS.md#6-wrong-answers-it-still-makes).

## The keying rules

- Base: `benchmarks/public_postings/KEYING_RULES.md` (v4).
- Addenda in `keyer/`:
  - A1–A9 (v4a, shared readings);
  - B1–B2 (v4b, unscorable rows);
  - A10 (v4c, office and location choices);
  - A11 (v4d, export control and "U.S. person");
  - A12 (v4e, sponsorship for a named non-US country, keyed from his facts);
  - A13 (v4f, how-heard takes the first real option).
- A frozen set keeps the rule version it was keyed under.
- Keyer and adjudicator instructions: `keyer/instructions/KEYER_v4e.md` and `ADJUDICATE_v4e.md`. For a new set, add
  A13 from v4f.

## How a gate key is built

1. **Draw.** Write the draw rule and push it before any job board is read: tiers, US rule, employer exclusions
   against every earlier set, and the seed, which is the first 16 hex characters of the SHA-256 of the sorted pool
   URLs. Examples: `keyer/confirm97_draw.py` and `keyer/dev3_draw.py`. Project the claims per ATS first
   (`dev3_project.py`) so each ATS reaches 300.
2. **Capture.** ApplyPilot captures the forms read-only, and the hashes are logged (`benchmarks/public_postings/dev3/`).
3. **Key twice, blind.** Two independent keyers, different models (Opus and Sonnet), each with only the rules, the
   applicant file and the captures.
4. **Adjudicate.** An unlabelled adjudicator rules on every disagreement, plus every office or location row.
5. **Audit.** A third key on a seeded 20% sample, plus a 10% check of rows where both keys agreed. Freeze at ≥98%
   adjudicated. If it falls short because the key is wrong, rekey that part fully adjudicated and audit again.
6. **Freeze.** Hash each `expectations.py` (for example `keyer/keys/dev3-frozen.json`), then commit and push before
   any candidate is scored.
7. **Score once** at the pinned head with `keyer/ops/score_dev3.py`, which refuses a hash mismatch or a second run
   ([RUNBOOK.md](RUNBOOK.md#score-a-frozen-set)).

## Independence

Until Nov 3, the keyer never read the fill path (`src/`, the runners, results), and the fill path never read a gate
key. That kept the two from sharing a bug. Now Codex owns both, so:
- every set above except Sealed-2 is informed;
- an honest claim of "97% on unseen employers" at a new head needs a new set.

### A new unseen set

1. Copy the DEV-3 pattern (`dev3_draw.py`), excluding every earlier set's employers.
2. Run the keying in a thread or session that never opens `src/` or any run output.
3. Freeze it, then score it once.

Keep the keyer's tools mechanical (`rules_keyer.py` imports only the standard library, and
`test_rules_keyer.Independence` asserts it).

### Sealed-2

- **What it is:** the reserved gate for auto-submit. Keys are on fork `claude/keyer-20261030` only
  (`keys/sealed2r-*`, `keys/full-s2-*`, `audits/sealed2r-*`). The hashes are in `keyer/PIN_LOG.md` under "All gate
  keys final". The Ashby top-up keying work is in `keyer-data/topup/`. ApplyPilot's captures are in
  `benchmarks/public_postings/sealed2r/`.
- **The rule (review, Oct 30, and Sulayman's "Keep it for 99%"):** nothing in Sealed-2 is scored until ApplyPilot
  clears 99% per ATS on its informed sets. Then it's run once per frozen release candidate, and only totals leave
  the run. Only a sealed pass can lift an ATS's hold (`autopilot record-readiness` refuses anything else).
- **Who runs it:** someone who doesn't write the fill path. That person checks out `claude/keyer-20261030` in a
  separate worktree, hash-checks the keys and scores. The fill-path writer sees only the per-ATS totals.
