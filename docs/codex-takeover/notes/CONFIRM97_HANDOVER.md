# CONFIRM-97 hand-over (fresh keyer, 11-01 10:11 CST)

**State:** frozen and pushed: fork `claude/keyer-20261030` at `94cc82a`, worktree
`/Users/sulaymanbowles/Projects/CodexWork/applypilot-keyer-20261030`. The record is `benchmarks/public_postings/keyer/PIN_LOG.md`,
sections from "CONFIRM-97: the formal 97% confirmation set" to "CONFIRM-97: frozen and ready to score".

**Commits, in order:** `da885c5` (sizing and draw rule, pushed before any board was read), `8d8bf4c` (draw), `24858ac`
(ApplyPilot's captures from its `5823e26`), `1ab5126` (keying setup logged before any key was opened), `8618b92`
(Ashby and Lever checkpoint), `94cc82a` (freeze).

**Scoring (not done; waits on G1):** one pooled run at the first pinned ApplyPilot head carrying G1, after the keyer
reviews the G1 runner diff (`claude-managed/applypilot-assist/proposals/G1-upload-guard.md` is still only a
description; there is no diff yet) and the FROZEN_RUNNER re-pin is logged. Use `keyer/score_run.py` with:
- Greenhouse keys: `keys/dev2-check-greenhouse-full/expectations.py` + `keys/confirm97-greenhouse/expectations.py`
- Ashby keys: `keys/dev2-check-ashby-full` + `keys/dev2-check-ashby-supp` + `keys/confirm97-ashby`
- Lever keys: `keys/dev2-check-lever-full` + `keys/dev2-check-lever-supp` + `keys/confirm97-lever`
- Corpora: the DEV-2 check recapture (G `672b025b…`, L `12d4c3c0…`, A `404bea90…`) plus `confirm97/<ats>/captures.json`.
The formal reading needs ≥300 scored claims per ATS in that run; report any shortfall as is.

**Private work folder** (keyer and adjudicator folders, transcripts' outputs): `~/Library/Application Support/applypilot-keyer/confirm97/`.

**Open points:** Lever is thin (projected 321; 3 of 4 drawn Lever pages submit on load). If the review wants more
margin, ranked reserves `c97-l05`… are in `confirm97/lever/postings.json`, to be logged before capture.

**Ready to run (14:1x):** `~/Library/Application Support/applypilot-keyer/run_confirm97.sh <checkout> <head-sha>
<runtime-sha256> <applicant.json> <out-root>` runs all 82 postings (DEV-2 check 64 from the checkout's pinned
recapture, then the 18 top-up from the keyer branch's frozen captures), fail keyring backend, one at a time under the
load gate; it refuses a moved or dirty head. Then `score_confirm97.py <run-dir> <head> <applicant>` checks all 8
frozen key hashes, scores pooled plus the DEV-2/top-up split, reports ≥300 claims per ATS, and refuses to score twice.
Flags are run 2's (`--synthetic-documents --typeahead-allowlist --after-approval --navigation-timeout-ms 60000`):
match them to ApplyPilot's pinned flag list at the G1 pin before running.

**Held (11-01 evening):** G1 runner review PASS (keyer `f4a7f45`). The review holds the pooled score until G2, ten real postings used by Sulayman (due Mon 11-02 20:00), and sends the go. Run nothing before that go.

**Scored (11-01 23:2x):** once, pooled, at `4c89324` (G1). 98.43% overall; G 98.0% (396 claims), A 99.0% (293, 7 short of 300), L 98.5% (332). Totals in keyer `scores/confirm97-4c89324.json`; method and the wrong-claim check in PIN_LOG `cfb738f`. Do not rescore this set; the score script refuses a second run.
