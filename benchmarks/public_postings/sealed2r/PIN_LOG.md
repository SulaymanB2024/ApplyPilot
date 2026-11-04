<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# Sealed-2 rebuild pin log

Sealed-2 (`../sealed2/`) was retired as a gate after its third-keying audit,
and this set replaces it. The review session approved the rebuild rule at
10-30 14:15. This log is written before any posting is chosen or captured, and
nothing in the commitment below changes after that.

## Commitment

**Split of work.** This lane (ApplyPilot, fill path) chooses postings and
captures them read-only. The keyer session (local_b5400cbb, branch
`claude/keyer-20261030`) writes and audits the key, and confirms at least 300
claims per ATS. This lane never writes or reads a key for this set and sees
totals only. No ApplyPilot code runs on these postings until the review gives
its go to spend the set.

**Layout.** One directory per ATS, `greenhouse/`, `lever/` and `ashby/`, each
with `postings.json` and `captures.json` in the format of `../dev/`. Benchmark
ids are `s2r-g01`…, `s2r-l01`… and `s2r-a01`….

**Employers.** Every employer is new to every set. A posting is excluded when
its employer name (case-insensitive, ignoring punctuation and suffixes such as
Inc or Labs) or its board token matches any posting in:
- tuning (`../captures.json`) and the old DEV set (`../dev/captures.json`);
- Sealed-1 (`../sealed/`) and every Sealed-2 part (`../sealed2/*/`);
- every DEV-2 check part (`../dev2/check/*/`);
- the employers ApplyPilot planned for Sulayman's own applications: Enova, Figma, TPG,
  AccuWeather, Waabi, Instawork, Anthropic, Datadog and Scale AI.

At most 2 postings per employer. Postings gated by a CAPTCHA, an account or an
applicant challenge are skipped. Pages that submit on load are kept.

**Kind.** These are the filters already logged for Sealed-2. Greenhouse and
Ashby take US internship, new-grad or entry-level roles in software, data,
product, analytics, marketing/SEO, or operations and strategy. Lever takes
entry-level US roles in any function, the filter logged for Sealed-2's last
Lever build and approved for DEV-2 Lever on 10-30 at 08:50.

**Stopping rule.** A fixed number of postings per ATS, taken in the order each
board's public API returns them:

| ATS | Postings |
| --- | ---: |
| Greenhouse | 28 |
| Lever | 40 |
| Ashby | 30 |

These counts come from Sealed-2's expected claims per posting (Greenhouse
19.2, Lever 13.8, Ashby 11.0), with margin for at least 300 claims per ATS.
A captured posting is never dropped. If an ATS runs out of eligible postings,
the build stops, the shortfall is posted, and nothing is widened without the
review's go. Any top-up the keyer's claim count calls for comes from new
employers, logged here before the draw.

## Builds

| Build | ATS | Task | Launched | Outcome |
| --- | --- | --- | --- | --- |
| S2Rl | Lever | `task_e_6ae4e97f5cc48333be9e348dc5667237` | 14:01, ready 14:22 | Count met: 40 postings, 27 employers (at most 2 each), 17 submit on load; 0 overlap with tuning, old DEV, Sealed-1, any Sealed-2 part, any DEV-2 check part or his 9. postings `9a1d2ade…`, captures `381b1103…`. Captures only; the keyer session keys them. |
| S2Ra | Ashby | `task_e_6ae4e984b2408333b6421abf81e58357` | 14:01, ready 14:27 | Count met: 30 postings, 22 employers (at most 2 each), 0 submit on load; 0 overlap with every excluded set or the Lever part. postings `14e66e00…`, captures `3f716fa6…`. Captures only; the keyer session keys them. |
| S2Rg | Greenhouse | `task_e_6ae4e97811ec8333afedd2a88b574b7e` | 14:01, ready 14:44 | Count met: 28 postings, 17 employers (at most 2 each), 0 submit on load; 0 overlap with every excluded set or the other parts. postings `a5df951d…`, captures `054a9c28…`. Captures only; the keyer session keys them. |

**All three parts captured** (10-30 14:46): 98 postings from 66 employers new to every set, with no employer shared between parts. `dev/capture.py` opened each custom-dropdown menu read-only and recorded the options (`enumerate_options`, P8D's method). Rows whose answer depends on options that weren't captured are unscorable under the review's 16:00 ruling.

## Fictional applicant versions

Every score names the applicant version it ran with (review, 10-30 17:17). Keys don't change
between versions: v3 adds only a fact that keying rules section 3 already states.

| Version | File | SHA-256 | Change | Used by |
| --- | --- | --- | --- | --- |
| v2 | `synthetic-applicant-v2.json` | `f7d577694066d327b2d964149d0bbffd5754aa1a87466ad781310bb5ec2d5919` | — | every run through 10-30 17:00, including DEV-2 check at `01089d3` (800/820) |
| v3 | `synthetic-applicant-v3.json` | `9466b9bb7085eb00efaed06f5edd05cd9e7b8cfa952a5d4e44244ddc4349fb77` | `screening.at_least_18: true` (section 3: "At least 18 years old → Yes"); the only section 3 fact v2 lacked that the profile schema holds | every run from 10-30 23:20; Sealed-2 runs use v3 or later |

## Ashby top-up (review, 10-30 16:05), logged before the draw

The frozen Ashby key has 254 claims; the review requires at least 300 before any Sealed-2 run.
This top-up is fixed here before any posting is chosen, and nothing in it changes after the draw.

- **Count:** exactly 8 postings, `s2r-a31` … `s2r-a38`, in `ashby-topup/` (`postings.json`,
  `captures.json`). The frozen `ashby/` files and their hashes are untouched. At the frozen part's
  8.5 claims per posting this adds about 68, for about 322. If the keyer's count still falls
  short of 300, a further top-up is logged here before its draw.
- **Exclusions:** the Commitment's list, plus every employer and board token in all three
  rebuild parts (`ashby/`, `greenhouse/`, `lever/`) and the pilot captures. At most 2 postings
  per employer; postings gated by a CAPTCHA, an account or an applicant challenge are skipped.
- **Kind:** the Commitment's Ashby kind, applied as a fixed title rule: the title matches
  intern/internship, new grad/graduate, entry level, early career, university grad, junior or
  associate, and names software/engineering/developer, data/analyst/analytics, product,
  marketing/SEO/growth, or operations/strategy/business; the posting's country is the United
  States (or US-remote).
- **Order:** candidate boards in this fixed alphabetical order, each board's postings in the
  order its public API returns them (GET `api.ashbyhq.com/posting-api/job-board/<org>`):
  airbyte, anysphere, astronomer, baseten, browserbase, census, clay, clerk, cohere, cribl,
  decagon, deel, elevenlabs, eppo, fal, glean, harvey, hebbia, hightouch, imbue, lambda,
  langchain, linear, mercor, modal, motherduck, multiverse, n8n, neon, notion, openai,
  perplexity, pinecone, plain, posthog, ramp, replit, retool, runway, sierra, supabase, suno,
  vanta, vercel, watershed, writer, zapier.
- **Who:** this lane draws and captures locally (no Cloud task) with `dev/capture.py` only. No
  ApplyPilot planner or runner touches these postings; this lane reads no key and reports totals
  only. The keyer session keys the top-up fully adjudicated, audits 20% and re-freezes.

| Build | ATS | Task | Launched | Outcome |
| --- | --- | --- | --- | --- |
| S2Ra-topup | Ashby | local (`dev/capture.py` only) | 10-30 23:20 | **Shortfall 6 of 8.** 47 candidate boards tried in the logged order: 22 excluded, 17 reachable, 8 not found. Only 1 employer had eligible postings (2, taken under the 2-per-employer cap), `s2r-a31`–`s2r-a32`; 0 gated, 0 submit on load. postings `511ea1c7…`, captures `47ce8a4d…`. Captured postings are kept; nothing is widened without the review's go. |

Draw notes: the public posting API refuses Python's default HTTP client (403), so boards were read
with curl and its own default User-Agent (no spoofed headers). `dev/capture.py --ids` only
replaces ids already in an output file, so each posting was captured to its own file and merged.

### Ashby top-up, widening 1 (review GO, 10-30 23:37), logged before its draw

Same count (the top-up stops at 8 postings in all, so 6 more: `s2r-a33` onward), kind, US rule
and exclusions as above, plus the employers already in `ashby-topup/`. At most 2 per employer.
Candidate boards, in this fixed alphabetical order, none of them in the first list:
1password, abridge, adept, airtable, alan, algolia, arcadia, benchling, bilt, bolt, chainguard,
character, circle, coda, commonroom, confluent, cursor, dbtlabs, descript, docker, fivetran,
flexport, gem, grammarly, hume, jasper, kalshi, lattice, lightdash, lob, loom, materialize,
mistral, moveworks, netlify, ollama, omnea, opal, openphone, orb, persona, pilot, poolside,
prefect, quora, readme, render, resend, rippling, rutter, semgrep, sourcegraph, tailscale,
temporal, together, trm, twelvelabs, unify, vapi, wealthsimple, whatnot, zip.
If this list also falls short, widening 2 (entry-level US roles in any function) is logged here
before its draw; after that the shortfall is posted and the draw stops.

Widening 1 result (10-30 23:48): 2 more captured (`s2r-a33`–`s2r-a34`); the top-up stands at 4 of
8 from 3 employers, 0 gated, 0 submit on load. 62 boards tried, 8 excluded, 26 reachable.

### Ashby top-up, widening 2 (review GO, 10-30 23:37), logged before its draw

The last widening the review allows. The kind is widened to entry-level US roles in **any
function**: the title must still match the level rule (intern/internship, new grad/graduate,
entry level, early career, university grad, junior or associate), and the function rule is
dropped. Same US rule, exclusions (plus every employer already in `ashby-topup/`), 2 per
employer, and count (8 in all, so 4 more, `s2r-a35` onward). Boards: the first list, then
widening 1's list, each in its logged order. If it is still short, the shortfall is posted and
the draw stops.

Widening 2 result (10-30 23:53): 3 more captured (`s2r-a35`–`s2r-a37`). **The top-up stops at 7 of
8, shortfall 1** (the review's last widening); 5 employers, 0 gated, 0 submit on load. 109 boards
tried, 33 excluded, 40 reachable. At the frozen part's 8.5 claims per posting, 7 postings add about
60, for about 314; the keyer's count decides. postings `d40006839a92e120d0449c08a7f009b1d4f8a662fd2dabbb88ff1b2b75b0666b`, captures `80f9c9c02ac099030182ec8911a8e6ecf171613e55edb877371130ffc056eee2`.
Captures only: no ApplyPilot planner or runner has touched these postings, and this lane reads no key.

## Full capture checksum metadata (2026-11-04)

Opaque SHA-256 streaming of the immutable `7c41b69` capture blobs; each matches its published prefix above.
No form content was parsed or exposed, and no key or expectation bytes were accessed.

| Capture blob at `7c41b69` | SHA-256 |
| --- | --- |
| `greenhouse/captures.json` | `054a9c28cf61aa92354d66b7521d80008df04195ea73db2f69ea82a5c238ef79` |
| `lever/captures.json` | `381b11036ef462a0e1c86efd0eb0aef9f53d2bff1206659d28a115fd7e636a1b` |
| `ashby/captures.json` | `3f716fa60be8b149dddd5cb168fcd940c36160316b9256af55a29bf1165418a6` |
