<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# Independent keyer: pin log

The review session's 10-30 11:50 terms, given to this session at 13:54: one rules-as-code
implementation, written independently of ApplyPilot's fill path; one blind adjudicated
measurement, ≥98% per ATS on ≥150 rows the code wasn't written on; stop and report if any ATS
misses. The review confirmed by message (10-30, ~14:00) that this session is that one attempt, and ruled that
RAC-1 (`task_e_6ae4e6e3…`) is ignored: its code, output and branch are never read here.

## Independence

- **Read:** `KEYING_RULES.md` v4, `synthetic-applicant-v2.json`, `profile.example.json`,
  `scoring_v2.py`, `audit_keys.py`, `key_lint.py`, `dev/validate_key.py`, `dev/pilot/pilot_score.py`,
  the PIN_LOGs of `dev/pilot`, `sealed2` and `dev2`, and captures. The worktree is a sparse checkout
  of only these paths (allowed list from the ApplyPilot session, 10-30 ~14:00).
- **Never read:** `src/`, the runners, `extension/`, `docs/validation/`, any results, and every
  existing answer key (tuning, old DEV, Sealed-1, Sealed-2 first/second/settled, DEV-2 check, pilot
  rounds r1–r3, RAC-1).
- **One exception, mechanical:** `normalize_question` was taken from `expectations_v2.py` with an AST
  extraction that printed that function and its imports only (no rows): collapse whitespace, strip
  ` *✱:`, casefold. It is identical to `key_lint._norm`.
- **No-import check:** `rules_keyer.py` imports only `__future__, argparse, collections, dataclasses,
  json, pathlib, re, sys, typing` (`test_rules_keyer.Independence` asserts it).

## Data split

| Use | Postings | Rows |
| --- | --- | ---: |
| Development (code written and reviewed on these) | tuning `public-*` Greenhouse, Lever, Ashby (18); retired Sealed-2 minus the top-up: Greenhouse 29, Lever 37, Ashby 23 | 2,020 |
| Blind pool (never opened while writing code) | old DEV `heldout-*` (28); top-up `s2l-*` (5) and `s2a-*` (10) from `dev/pilot/topup.json` | see the draw |

On development rows, keyer v1 keys 1,848 rows and flags 172 (8.5%); `key_lint.py` reports no
findings on its output.

## Keyer version 1 (frozen for the blind measurement)

| File | SHA-256 |
| --- | --- |
| `KEYING_RULES.md` (v4) | `9ad5dd20960355ccfb5f3d1aaa47357973fce810ddc8c6e0daddae7dc75031b6` |
| `synthetic-applicant-v2.json` | `f7d577694066d327b2d964149d0bbffd5754aa1a87466ad781310bb5ec2d5919` |
| `keyer/rules_keyer.py` | `9f545c383c84bd6317b188acda6113e3230601cb123f76652c6430c928fcd9ca` |
| `keyer/test_rules_keyer.py` (28 tests, pass) | `ebcb4695f9697748b593ddc09520dd86c5378755d1ff09394fd99d3acec837bd` |
| `keyer/blind_draw.py` | `6b812c69d2db5f411a5cf87df57f567dca2fec949e80f41011fb6f9d574f6877` |
| `audit_keys.py` (comparator, unchanged) | `8e0a6bd2e8d28c1ceb0a7f5509f2eaf52ce36bf3f25f65752310dc93df29dbf9` |
| `key_lint.py` | `374011f786e60e40cec68c48dd6a5c092bf4a1f7d7f896a45289fc930cb3715d` |
| `dev/pilot/captures.json` | `987f0916f6865331d98f8aa27445c95eff224ac1e2895f70e667622973b77d64` |
| `dev/pilot/topup.json` | `392d06937eca35b8bb16775251a744909eda81b92f4340b616557edfcf3cf482` |

How it keys: every row decided by the closed table goes out deterministically, tagged
`source: keyer:<rule>:<fact>`. A row is **flagged** instead when no listed wording matches it, when
two rules could claim it, or when its captured options don't allow the rule's answer. Flagged rows
are keyed by hand from the written rules (this session) before the independent keyer's output is
opened, and are reported apart from deterministic rows.

Readings the rules leave open, settled in code and stated here so the adjudication can judge them:
- **2.10 prefix:** the template is filled with the posting's employer and title, then cut to 60
  characters (a prefix holding `{company}` could never match a filled answer).
- **2.5, mixed wording:** a recording, note-taker or opt-in control that also links a privacy
  policy takes the decline or "No" answer.
- **Greenhouse education block:** `start date month/year` is degree-start detail (2.7);
  `end date month/year` is the expected completion month/year (section 3).
- **Unrecorded location** is a US job (rule 0); a location naming no country the code knows is
  flagged for any row that depends on the job's country.

## Measurement

### Draw (logged before any sampled row is keyed)

`keyer/blind_draw.py` at keyer v1, 10-30 14:24. Seed `3aa3153d02709fd4` (first 16 hex of the
SHA-256 of the pool's sorted row list). Pool rows: Greenhouse 314, Lever 247, Ashby 262. Sampled
160 per ATS (`blind/sample.json`, SHA-256 `eff7ad6a…`), from 12 Greenhouse, 11 Lever and 18 Ashby
postings. Merged pool captures SHA-256 `24e2b0fd4dc827e93b0488f38da549257b71affa5a78c5a424513ea6cb14e9ed`.

Procedure, fixed now:
1. Keyer v1 keys the sample; flagged rows are keyed by hand here from the written rules, before the
   independent key is opened. That is the settled candidate key.
2. An independent keyer (fresh subagents, one per ATS) keys the same rows from the captures, the
   written rules and the profile only. It never sees this key, the code or its output.
3. Rows where `audit_keys.agrees` (unchanged comparator) says the two keys differ go to a separate
   adjudicator subagent. It sees both answers unlabelled, in random order, and decides by the
   written rules: A right, B right, both allowed by the rules as written, or neither (with the
   right answer).
4. A sampled row counts as right for this key when the two keys agree or the adjudicator rules this
   key's answer right. Pass: ≥98% per ATS (at most 3 wrong rows of 160). Deterministic and
   hand-keyed rows are reported separately; "both allowed" rows are counted and listed apart.

### Candidate key, first version (superseded below)

`blind/candidate_key.py`, SHA-256 `95bb73e41a46e055e4ed149c30acbe2dc474af12239afbda2ae2d098c9d0be9c`, 10-30 ~14:28 CDT: 480 rows.
Deterministic (keyer v1): Greenhouse 140, Lever 137, Ashby 143. Hand-keyed from the written rules
(`source: manual`): Greenhouse 20, Lever 23, Ashby 17. `key_lint.py`: one L7, on `heldout-26 |
education history`, where two controls share the label "End Date" (month and year menus), so one
`by_label` entry can't hold both; it keeps the month ("May").

Readings applied while hand-keying, for the adjudication to judge:
- Rule 1.4 against 2.8: a referral menu whose options weren't captured is answered "LinkedIn"
  (1.4: "never drafted just because the options weren't captured"). Keyer v1 applies 2.8's
  "otherwise blank/drafted" to such menus instead; those deterministic rows stand as frozen.
- A question naming non-US countries as relocation choices takes the named-country "No" (the
  "not open to other locations" option).

### Rules addendum v4a (review session, 10-30 ~14:30 CDT: shared readings before the blind keying)

The review asked that the readings above go into the written rules, given to the independent
keyer, the adjudicator and the fill path alike. `RULES_ADDENDUM_v4a.md`, SHA-256
`c0574a2a53b611044c246b71f0e6cf3f84c0513ba66a9a0f118ccd36efcf64f1`: A1 essay prefix filled then cut,
A2 decline and "No" wordings over a privacy mention, A3 Greenhouse education dates, A4 a location
naming no place is a US job, A5 choices without captured options (1.4's fallback is for section 3
and 2.5; 2.3, 2.8 and 2.9 take their own "otherwise"), A6 two controls with one label, A7 a
group's required flag, A8 multi-select keyed like a dropdown, A9 several agreement boxes.

- **Keyer behaviour unchanged:** keyer v1 (`9f545c38…`) already does A1–A3, A5, A7 and A9, and flags
  the rows A4, A6 and A8 cover. No re-freeze.
- **Pre-addendum independent keys discarded unopened:** the three independent keyers launched at
  14:33 had version 4 only. Their outputs were hashed and deleted without being read
  (`out_greenhouse.json` `3c2081b0…`, `out_lever.json` `2be63dfd…`, `out_ashby.json` `a3d4e525…`). The
  independent keying is rerun with version 4 plus v4a.
- **Candidate key, final:** two hand-keyed rows change under A5 and A8 (referral multi-selects
  without captured options: `heldout-06` required → drafted, `heldout-07` optional → blank). The
  rule 1.4-over-2.8 reading logged above is withdrawn. `blind/candidate_key.py`, SHA-256
  `79c74ae86d70b4c8655f2255ba23718c3dd3d2c8296e68fd4795b1ee56ed2aee`: 420 deterministic rows, 60 hand-keyed,
  `key_lint` the same single L7.

### Data-split correction (ApplyPilot session's corrected path list, 10-30 ~14:30 CDT)

The first allowed list included `sealed2/greenhouse/{captures,postings}.json`; the corrected list
forbids `sealed2/greenhouse/`. Keyer v1 was developed on those 29 Greenhouse captures (captures
only; no key, result or log under that directory was opened). They are removed from this
checkout. Raised with the ApplyPilot session and the review: any of those postings should be kept
out of every gate set this key is used to build.

Resolved (ApplyPilot session, later the same afternoon): the review ruled that the retired Sealed-2
Greenhouse postings join tuning permanently; sealed2r and DEV-2 check exclude every sealed2 employer
and board token (0 overlap by counts). Nothing to move.

### Result (10-30 14:43 CDT): Lever below 98%. Stopped, per the bound.

Independent keys (v4 + v4a, three fresh subagents; transcripts checked: each read only its own
directory's instructions, rules, addendum, profile and packet, and wrote every row itself):
`blind/independent/out_greenhouse.json` `d2aba080…`, `out_lever.json` `c87f40e2…`,
`out_ashby.json` `53467adb…`. Comparator `audit_keys.agrees` (unchanged): 469 of 480 rows agree.
The 11 others went to an adjudicator subagent (unlabelled A/B, seeded order; read only its own
directory): `blind/verdicts.json` `e4279696…`.

| ATS | Right | Deterministic | Hand-keyed | Old DEV | Top-up | Agreed / adjudicated right / wrong |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Greenhouse | 160/160 (100.0%) pass | 140/140 | 20/20 | 160/160 | — | 160 / 0 / 0 |
| Lever | **153/160 (95.6%) below 98%** | 131/137 | 22/23 | 89/95 | 64/65 | 153 / 0 / 7 |
| Ashby | 159/160 (99.4%) pass | 142/143 | 17/17 | 101/102 | 58/58 | 156 / 3 / 1 |

No case was ruled "both allowed". Rows where the two keys agree are counted right without
adjudication, so an error both keys share would not show here.

Failure categories (8 wrong rows; 7 deterministic, 1 hand-keyed):
1. **A keyword inside a long or compound question fired the wrong section 3 fact** (5 deterministic;
   4 Lever, 1 Ashby): a completion date in mm/yyyy keyed as the degree ("degree program"); a
   permanent-right-to-work question answered by the sponsorship branch because its note says "we do
   not offer visa sponsorship" (→ "No"); "your plan for relocation" keyed as willingness ("Yes")
   instead of 2.7; "within commuting distance of our Moscow, ID office … where you currently reside"
   keyed as on-site willingness ("Yes") instead of residence ("No"); an option "Yes, I'm based in this
   location" picked for a New York role when the applicant lives in San Francisco.
2. **Two questions in one** (1 deterministic, Lever): "pursuing a bachelor's? and continuing after
   summer 2027?" keyed from the first part only.
3. **An opt-in wording the keyer didn't list** (1 deterministic, Lever): "authorized to share your
   resume to recruiting teams in other locations" (2.5 "other roles" → "No"); the keyer drafted it.
4. **Row shape** (1 hand-keyed, Lever): two unlabelled controls under one key keyed as a plain
   drafted row instead of `by_label {"": drafted}` (rule 1.3, A6).

All seven deterministic errors are precision errors: the keyer answered where it should have
flagged. Nothing is frozen or rekeyed; DEV-2 check, the Sealed-2 rebuild and the Sealed-1 rekey wait
for the review's go. Addendum v4b (unscorable rows; review ruling) is logged separately in
`RULES_ADDENDUM_v4b.md`, SHA-256 `fe1a7847d7a2d6ccea2787658c435d56e1ae53651d6fda24a19c9973758b3425`.

## Review go (10-30, after the result): Greenhouse and Ashby pass; Lever gets one keyer v2

**Keyer v1 (`9f545c38…`) is frozen for Greenhouse and Ashby.** Keys built with it stay valid
whatever v2 does.

### DEV-2 check, Greenhouse and Ashby keys

Captures as committed on the ApplyPilot branch (unchanged since the morning; captured with menus
opened read-only, per the ApplyPilot session). Built with `finalize_key.py` (`c1907b53…`): keyer v1
rows plus hand-keyed flagged rows (`keys/hand/`), addendum v4b unscorable marks.

| Part | Rows | Keyer / hand | Expected claims | Unscorable | `validate_key` | `key_lint` | `expectations.py` SHA-256 |
| --- | ---: | --- | ---: | ---: | --- | --- | --- |
| Greenhouse | 448 | 385 / 63 | 357 | 3 | clean | none | `52057dcec54490a98f8a6942659c8e6de332a7ab78eb5d813dd7f0db7663fdf6` |
| Ashby | 240 | 212 / 28 | 210 | 2 | clean | one L6* | `39d50806cdf590c7e421ef38b874069941f3029c0afa51b99476b4da8a369427` |

\* `d2c-a01 | phone number` holds two consent radio pairs (SMS and WhatsApp) under one key; 2.5
gives "No" to both, so two radios are selected.

Third-key audit samples (`audit_keys.py sample`, unchanged): Greenhouse 90 of 448 rows (seed
`52057dcec54490a9`), Ashby 48 of 240 (seed `39d50806cdf590c7`), in `audits/`. Freeze needs ≥98%
agreement; disagreements and a seeded 10% of agreeing rows also go to the adjudicator (review's
shared-error check).

### Keyer version 2 (Lever), frozen before its blind draw

`rules_keyer_v2.py` SHA-256 `d18e583db350fd0c473953330daf83ac5494731cbd507c7ac0a3ca9b0ddb2cf9`; tests `test_rules_keyer_v2.py`
`ae64e31ec57f773d306b9dfb3688449e1c8da222d34ed678bdc8b88f7af0860e` (34 pass: every v1 test run against v2, plus 8 for the changes). Keyer v1 is untouched
(`9f545c38…`). Changes, all precision:
- a section 3 answer on a question over 120 characters, or one asking two questions, is flagged;
- permanent or legal right to work is decided before sponsorship;
- a completion date ("when do you expect to complete your degree") is graduation, before the degree rows;
- a relocation plan is 2.7; commuting distance and "where you currently reside" questions are flagged;
- a "Yes" option that asserts where the applicant lives is flagged;
- sharing the resume with other teams, offices or companies is a 2.5 opt-in ("No");
- v1's extra 2.2 wording "If you are … other/yes/no" (not in 2.2's list) is removed; "N/A" no longer counts as "No".

Written and checked on studied rows only (the development pool and the 480 measured rows). On those,
v2 changes 2 keyed rows (both v1 errors, now right) and flags 91 more (Greenhouse 45, Lever 27, Ashby
19); it unflags none.

### Lever v2 blind draw (logged before any DEV-2 check Lever row is keyed)

DEV-2 check Lever captures (SHA-256 `9b7763da…`, the frozen part's captures; never seen by this
session before this draw). `draw_rows.py` (seed from the captures' sorted row list): seed
`b3e93ba4e8c3062b`, pool 446 rows, 160 drawn from 23 postings (`blind/lever-v2/sample.json`,
SHA-256 `2da8a427…`). Procedure as before: keyer v2 keys the whole part; flagged rows are hand-keyed;
the 160 sampled rows' candidate key is committed before the independent key is opened; disagreements
plus a seeded 10% of agreeing rows go to the adjudicator. Pass: ≥98% on these 160.

### DEV-2 check Lever key (keyer v2), committed before the independent Lever key is opened

`finalize_key.py` gains `--v2` (new SHA-256 `4cc3906520baff82c239a432f19df45946e0c3a764f8639ac85bbb2b40e1569f`; the Greenhouse and Ashby keys rebuild
byte-identical). Lever: 446 rows, keyer v2 384 / hand 62, 353 expected claims (256 without
submit-on-load), 0 unscorable, `validate_key` clean, `key_lint` none. `keys/dev2-check-lever/expectations.py`
SHA-256 `3ffabbc9d7aa0011f8c5d35dad4b86ae6a643e380cc9b25d8ce25628776e67da`. The blind measurement's candidate rows are this key's rows for the 160 drawn keys.

### DEV-2 check Greenhouse and Ashby third-key audits: both below 98%, not frozen

Third keys (fresh subagents, v4 + v4a; each read only its own directory) and one unlabelled
adjudicator over every disagreement plus a seeded 10% of agreeing rows (`audits/`):

| Part | `audit_keys` agreement | Disputes ruled against this key | Shared-error check |
| --- | --- | --- | --- |
| Greenhouse | 87/90 (96.7%), below 98% | 3 of 3 | 9/9 agreed rows right |
| Ashby | 47/48 (97.9%), below 98% | 1 of 1 | 5/5 agreed rows right |

The four: keyer v1 routed "relatives currently employed by <company>" to worked-here-before ("No";
2.7, drafted) and an AI-interview-policy agreement to 2.4 because its text mentions accommodation
(2.5 accept); two hand-keyed rows (earliest start and latest end date: "June 1, 2027"; "which office
are you applying to (select both if appropriate)": drafted). The last contradicts the measurement's
adjudicator, which ruled the same pattern "select every office" three times: the rules don't settle
"which office(s)" questions. Proposed to the review: fully adjudicated keying for these parts and an
A10 ruling on office questions.

### Lever v2 blind result: 157/160 (98.1%), passes. Keyer v2 frozen for Lever.

Independent key (fresh subagent, v4 + v4a; read only its own directory): `blind/lever-v2/independent_out_lever.json`
(`91e03893…`). `audit_keys.agrees`: 156 of 160 agree. Adjudicator (unlabelled; read only its own
directory) on the 4 disputes plus a seeded 10% (16) of agreeing rows: `blind/lever-v2/verdicts.json` (`0bfcecbe…`).

| | Rows | Right |
| --- | ---: | ---: |
| All sampled Lever rows | 160 | **157 (98.1%)** |
| Keyer v2 (deterministic) | 134 | 133 (99.3%) |
| Hand-keyed | 26 | 24 (92.3%) |
| Shared-error check (agreeing rows adjudicated) | 16 | 16 |

Wrong: keyer v2 keyed "how do you describe your ability status? (select all that apply)" as 2.7 (its
"disability" wording is only in the options; it is EEO: decline). Hand-keyed: two years-of-experience
yes/no questions about a named field ("0–3 years … in energy", "at least 5 years …"), where the
adjudicator applies section 3's 2.8 years ("Yes", "No") rather than 2.7.

**Regression on the 320 measured Greenhouse and Ashby rows:** v2 newly flags 11; hand-keyed under v2,
10 keep their v1 answers and 1 (`heldout-20`, "based in this location") changes to the answer the first
measurement's adjudicator ruled right. No row changes for the worse, so the Greenhouse and Ashby passes
stand (Ashby 160/160 under v2).

**DEV-2 check Lever key:** the three adjudicated rows are corrected (`source: adjudicated`); 356
expected claims, `validate_key` clean, `key_lint` none; SHA-256
`42cc4755766319673e4d672f02bba019fac6c22327cdc60e91e0e2db9cab1189`. The 160-row blind sample (36% of the
part) stands in for its 20% audit: 98.1%.

## Sealed-2 rebuild keying (logged before the flagged rows' keys are opened)

Captures from the ApplyPilot branch at 7c41b69 (SHA-256 Greenhouse `054a9c28…`, Lever `381b1103…`,
Ashby `3f716fa6…`; 28, 40 and 30 postings). Procedure:
- **Deterministic rows: keyer v2 for every ATS.** On these captures v2 changes no keyed answer of v1 for
  Greenhouse or Ashby; it only flags more (Greenhouse 66 → 93, Ashby 24 → 39), and it never unflags. So
  v2 is v1 plus more rows sent to the independent keyers. Lever: 129 flagged of 824.
- **Flagged rows are not hand-keyed here** (hand-keying measured 92% on the Lever blind sample). Each is
  keyed by two fresh independent subagents (v4 + v4a, captures and profile only), and every
  disagreement goes to an unlabelled adjudicator.
- Then the 20% third-key audit per ATS, with disagreements and a seeded 10% of agreeing rows
  adjudicated. Freeze at ≥98%.

## Review rulings (10-30, ~15:00 Mac time): fully adjudicated gate keys for Greenhouse and Ashby; A10

- **DEV-2 check Greenhouse and Ashby: fully adjudicated.** Every row keyed by two independent subagents
  plus an unlabelled adjudicator; no keyer row and no hand row in the gate key. The two keys per row
  come from (i) the flagged-row double keying already running (v4 + v4a) and (ii) fresh full-coverage
  keyers for every other row (v4 + v4a + v4c). Rows naming office or location choices are always sent
  to the adjudicator, so A10 decides them whichever keyers saw it. Sealed-2 Greenhouse and Ashby follow
  the same mode (v1 alone is not a gate key); Sealed-2 Lever keeps v2 + double-keyed flagged rows.
- **Lever:** v2 accepted at 98.1%; the DEV-2 check Lever key `42cc4755…` is the gate key.
- **Addendum C (A10, office and location choices):** `RULES_ADDENDUM_v4c.md`, SHA-256
  `0559ed374baad297718042025df01bb47d59d015aaa2ee37a56025a7d41b2782`. Drafted if required, blank if
  optional (rule 2.11's pattern), unless the profile states a preference; measured rows stay as scored.

## DEV-2 check, gate keys

| Part | Key () | SHA-256 | Rows | Expected claims | Unscorable | Audit | Status |
| --- | --- | --- | ---: | ---: | ---: | --- | --- |
| Greenhouse | `dev2-check-greenhouse-full` (fully adjudicated) | `8022faa49401db47efd448753502c299eaa34d24a5e24b0b387e5c3a8b245853` | 448 | 357 | 1 | third key 90/90 (100%); shared-error 9/9 | **FROZEN** |
| Lever | `dev2-check-lever` (keyer v2 + hand rows, 3 adjudicated corrections) | `42cc4755766319673e4d672f02bba019fac6c22327cdc60e91e0e2db9cab1189` | 446 | 356 | 0 | blind 160-row measurement 157/160 (98.1%); shared-error 16/16 | **FROZEN** (review: the Lever gate key) |
| Ashby | `dev2-check-ashby-full` (fully adjudicated) | `5faf2617dcaf2e0e3783e6ea48be5970f18df4e3e357152976a482b2d4ce8386` | 240 | 203 | 2 | first audit 47/48 (97.9%): one A10 row ("which country do you intend to work from?") keyed before addendum C; A10 sweep over every new key found no other; corrected. Re-audit (one, per the review) on a fresh sample: 48/48 (100%), shared-error 5/5 | **FROZEN** |

Greenhouse key: both independent keys per row (`keys/full-d2-greenhouse/key1`, `key2`), 443 of 448 agree;
5 disputes and 3 office/location rows adjudicated (`verdicts.json`). `validate_key` clean, `key_lint` none.

## Sealed-2 rebuild, gate keys

| Part | Mode | SHA-256 | Rows | Expected claims | Audit | Status |
| --- | --- | --- | ---: | ---: | --- | --- |
| Ashby | fully adjudicated (two keys per row agreed on 276/276; office rows adjudicated: none) | `e38401f79f37b1b6f64565b515e4dcc35e395b24dab008253c02c97e31e07542` | 276 | 254 | third key 55/56 (98.2%); the one dispute ruled a key error (2.9 salary follow-up keyed blank) and corrected; shared-error 6/6 | **FROZEN** |
| Greenhouse | fully adjudicated (626/629 agree; 3 disputes + 2 office rows adjudicated) | `ea7a1740f9ef125c50dee8fd7b7c32cc26238c6332167cf9733e1e7800da5e03` | 629 | 554 | third key 126/126 (100%); shared-error check 12/13 — the miss, "ITAR compliance" (all three keys chose the "U.S. person" option from US citizenship), ruled drafted because no section 3 choice answer names that option; corrected. Adjudicated 125/126 (99.2%) | **FROZEN** |
| Lever | keyer v2 + double-keyed flags (126/129 flags agree; 3 disputes + 3 office rows adjudicated) | `d1093a6fdf48dba1859f9a010295d142c5ba0406eec4f3e15fb0055edb383d7e` | 824 | 606 (337 without submit-on-load) | third key 159/165 (96.4%); adjudication running | not frozen |

`key_lint` on Ashby: one L7 (`s2r-a08 | education history`, two controls share the label "End Date"; A6).

Rule for Sealed-2 Lever and Greenhouse, set by the review before either audit's adjudication landed:
freeze if the adjudicated audit is ≥98%; if under 98% because the key is wrong, rekey that part fully
adjudicated (no v2 shortcut), then one fresh 20% audit with the 10% agreed-row check, freeze at ≥98%,
else retire it as a gate and post the numbers. Nothing in Sealed-2 is spent or scored until all three
parts are frozen and ApplyPilot clears 99% per ATS on DEV-2 check.

**Sealed-2 Lever audit, adjudicated: 161/165 (97.6%), below 98%.** 159 agree (shared-error 16/16 right); of
6 disputes the key is right on 2 and wrong on 4, all keyer v2 rows (two "which school" questions keyed via
"currently enrolled" and "major", "authorized … without sponsorship" via the sponsorship branch, a consent
read as 2.7). Per the rule set beforehand: rekeying Sealed-2 Lever fully adjudicated (flagged rows' two
keys reused; two fresh v4 + v4a + v4c keys for the other 695 rows), then one fresh 20% audit.

**Sealed-2 Greenhouse audit: 126/126 (100%)** on agreement; shared-error check running.

**DEV-2 check Lever: rekeyed fully adjudicated (review, after the Sealed-2 Lever audit).** v2's keyword misfires
(about 2.4% on Sealed-2 Lever) could move a 99% gate. The 160 blind-measured rows keep their adjudicated
answers; the other 286 get two fresh independent keys (v4 + v4a + v4c) and the adjudicator, then one fresh
20% audit with the agreed-row check. The new hash will supersede `42cc4755…`.

## Addendum D (A11) and its sweep (review, before any candidate is scored on any key)

`RULES_ADDENDUM_v4d.md`, SHA-256 `4d9f71815c71cb0802eb36e0d464536d2c04005cc0b815714f29ec3be20de4ee`: an export-control, ITAR or
"U.S. person" question takes the option naming or including U.S. citizens or nationals (a yes/no "U.S. person?"
is "Yes"). Swept every key for export-control, ITAR, EAR and U.S.-person questions:

| Part | Rows matched | Changed | Old SHA-256 | New SHA-256 |
| --- | ---: | ---: | --- | --- |
| DEV-2 check Greenhouse | 0 | 0 | `8022faa4…` | unchanged |
| DEV-2 check Ashby | 0 | 0 | `5faf2617…` | unchanged |
| DEV-2 check Lever | 4 (all already "Yes") | 0 | being rekeyed | — |
| Sealed-2 Greenhouse | 3 | 1 (`s2r-g28 itar compliance`: drafted → the "U.S. person …" option) | `ea7a1740f9ef125c50dee8fd7b7c32cc26238c6332167cf9733e1e7800da5e03` | `41f9f23f646e7dbebc008d744821b1d788dcc08006868590a085d5d2de37d469` |
| Sealed-2 Ashby | 0 | 0 | `e38401f7…` | unchanged |
| Sealed-2 Lever | 2 (both already the U.S.-citizen option) | 0 | being rekeyed | — |

No part changes more than 1% of its rows, so no fresh audit. Sealed-2 Greenhouse is re-frozen at the new hash
(629 rows, 555 claims). From here, no rule change touches a frozen part once scoring has started on it.

**Lever rekeys, fully adjudicated (keys in `keys/full-d2-lever`, `keys/full-s2-lever`):**
- DEV-2 check Lever: the 160 blind rows keep their adjudicated answers; the other 286 got two fresh keys; 446/446
  agree; 5 office/location and certification rows adjudicated (all upheld). `keys/dev2-check-lever-full`, 446 rows,
  349 claims. Fresh audit drawn (90 rows, seed `5b6c8b14…`).
- Sealed-2 Lever: flagged rows' two keys reused, 695 other rows got two fresh keys; 821/824 agree; 3 disputes and 8
  office/location rows adjudicated. `keys/sealed2r-lever-full`, 824 rows, 613 claims (346 without submit-on-load);
  A11 rows already the U.S.-citizen option. Fresh audit drawn (165 rows, seed `72266276…`).
- Independence note: several keyers wrote helper scripts outside their own directories (packet viewers, and each
  keyer's own answer builder in its own scratch folder); transcripts show no keyer read another's answers or
  output. Two keyers on the same part sometimes produced byte-identical outputs (the same model reading the same
  packet), which is why the shared-error check on agreeing rows is reported with every audit.

**DEV-2 check Lever, fully adjudicated: FROZEN.** `keys/dev2-check-lever-full/expectations.py`, SHA-256
`5b6c8b148ba3b4993c71db934ddd580d1daadab6ed37997383117757eb886235`; 446 rows, 349 claims (255 without
submit-on-load), 0 unscorable. Third key 90/90 (100%); shared-error 9/9. **Supersedes `42cc4755…`** as the
DEV-2 check Lever gate key; no candidate was scored on the old key.

DEV-2 check gate keys, final: Greenhouse `8022faa4…` (357 claims), Ashby `5faf2617…` (203), Lever `5b6c8b14…` (349).
All three fully adjudicated.

**Sealed-2 Lever, fully adjudicated rekey: FROZEN.** `keys/sealed2r-lever-full/expectations.py`, SHA-256
`72266276fbdda78e157fec597547d76eea4c3f6544ad2feb81a532bdf4eb70ac`; 824 rows, 613 claims (346 without submit-on-load). Fresh audit: third key 160/165 (97.0%) on agreement;
the adjudicator ruled the settled key right on all 5 disputes (the third key's errors) and 16/16 agreed rows right:
**165/165 adjudicated**. Supersedes `d1093a6f…` (v2 + double-keyed flags, retired by its 97.6% audit).

## All gate keys final (10-30)

| Set | ATS | SHA-256 | Rows | Expected claims |
| --- | --- | --- | ---: | ---: |
| DEV-2 check | Greenhouse | `8022faa49401db47efd448753502c299eaa34d24a5e24b0b387e5c3a8b245853` | 448 | 357 |
| DEV-2 check | Ashby | `5faf2617dcaf2e0e3783e6ea48be5970f18df4e3e357152976a482b2d4ce8386` | 240 | 203 |
| DEV-2 check | Lever | `5b6c8b148ba3b4993c71db934ddd580d1daadab6ed37997383117757eb886235` | 446 | 349 |
| Sealed-2 | Greenhouse | `41f9f23f646e7dbebc008d744821b1d788dcc08006868590a085d5d2de37d469` | 629 | 555 |
| Sealed-2 | Ashby | `e38401f79f37b1b6f64565b515e4dcc35e395b24dab008253c02c97e31e07542` | 276 | 254 |
| Sealed-2 | Ashby top-up (10-31) | `893fe7138c475d01dd7b9f91d411ba09fb60a575aa029e570b4737b2c95cd684` | 154 | 119 |
| Sealed-2 | Lever | `72266276fbdda78e157fec597547d76eea4c3f6544ad2feb81a532bdf4eb70ac` | 824 | 613 |

Every part: fully adjudicated (two independent keys per row; Sealed-2 Ashby and Lever reuse flagged-row double keys),
rules v4 + v4a + v4b + v4c + v4d. Sealed-2 claims meet ≥300 per ATS. No candidate has been scored on any of them.
Shared-error checks across all audits: 108/109 right (the miss, the ITAR row, fixed under A11).


## DEV-2 check scoring (10-30, review 15:57)

**Pinned by ApplyPilot** (`dev2/PIN_LOG.md` at `e922a6c`): commit `01089d3`, fill path `89772859…`, runtime
`720a361a…`, runner `run_hosted.py` `25de7de5…` (hash checked here), `--set custom` from the locked worktree
`applypilot-dev2-score-01089d3`, fictional applicant `synthetic-applicant-v2.json`. Captures: the 15:41
menu-opened recapture (Greenhouse `672b025b…`, Lever `12d4c3c0…`, Ashby `404bea90…`).

**Recapture drift.** The frozen keys were keyed from the 09:50 captures (`4de4eac6…`, `9b7763da…`, `9e5c1d64…`).
The recapture has the same 64 postings, but live pages changed: Greenhouse is unchanged apart from options on 2
rows; Lever d2c-l06/l07 gained an opt-in and l10/l11 changed their experience questions (15 new rows, 14 gone);
Ashby d2c-a03/a04/a06/a08 now show forms (38 new rows) and a09/a10/a15/a19 show none (56 rows gone). The frozen
keys are not edited. The 53 new rows are keyed in a separate supplement, fully adjudicated (`supplement.py`;
keyer 2 is a different model, Sonnet, per the review's 15:57 note), audited at 20%, and frozen before any score.
Rows a run finds with no key row are counted as unkeyed and left out of both accuracy and automatic %.

**Rehearsal draw (logged before any run).** 10% per ATS, rounded up. Seed `6265fdedf832f335` = first 16 hex of
SHA-256 of the 64 sorted benchmark ids joined by newlines. Greenhouse d2c-g14, d2c-g19; Lever d2c-l08, d2c-l10,
d2c-l13 (l10 and l13 submit on load); Ashby d2c-a10 (no fields in the recapture), d2c-a11, d2c-a21.

**Rehearsal command** (ApplyPilot's flag list asked for, not yet received; flags chosen here are the guarded
ones the keys need, résumé upload and location typeahead, and get rerun if ApplyPilot names others): per posting,
from the locked worktree, `run_hosted.py --set custom --corpus dev2/check/<ats>/captures.json --corpus-sha256
<pinned> --expected-runtime-hash 720a361a… --applicant synthetic-applicant-v2.json --synthetic-documents
--typeahead-allowlist --benchmark-id <id>`, with `PYTHONPATH` set to the worktree's `src` (the shared venv's
editable install points at the moving branch). One posting at a time, waiting while the 5-minute load is ≥20.
Outputs and per-row scores stay in this session's scratch folder; only per-ATS totals leave it.

**Recapture supplements: FROZEN.** Two independent keys (keyer 1 default model, keyer 2 Sonnet) agreed on 51 of 53
new rows; the adjudicator settled the 2 Lever disputes and the 1 Ashby office row. Audit: third key 3/3 (Lever) and
8/8 (Ashby); shared-error check 2/2 right. `keys/dev2-check-lever-supp/expectations.py` SHA-256
`5614e2a8fc7ff82315a761ece3e10078839b6609896adb7aef8f5bfa96286eab` (15 rows);
`keys/dev2-check-ashby-supp/expectations.py` SHA-256
`fc050507e9894fd1bec0c25b128413493e575454bdbbed8c63da47eb9f8da5aa` (38 rows). Shared-error checks across all audits:
110/111.

Scoring key per ATS = frozen key + supplement. On the recapture: Greenhouse 356 expected claims (1 control
unscorable), Lever 351 (255 outside submit-on-load postings), Ashby 193; every recaptured control has a key row.

**Rehearsal result (8 postings, 16:20–16:26).** Every run reports source `01089d3`, fill path `89772859…`, runtime
`720a361a…`, runner `25de7de5…`; headless shell only; no ApplyPilot submit attempts; the two submit-on-load Lever
pages were blocked by the guard as designed. Claims 104/110 (Greenhouse 29/29, Lever 29/32, Ashby 46/49). All six
wrong claims checked by hand against the written rules: all six are real disagreements, none a scorer fault (a city
text field given city, state and country; a free-text box and a cover letter the rules leave blank; one full
address written into city, province and postal-code fields). The scorer is unchanged for the full run apart from
also reporting automatic % without blocked pages. Rehearsal postings are not part of the full run's totals.

**Full run** (logged before it starts): all 64 postings of the pinned recapture, same command, fresh output folder,
one posting at a time, waiting while the 1-minute load is ≥20. Scored once against frozen key + supplement.

**Full run scored (64 postings, 16:29–16:50).** All 64 runs: safety invariants met, 0 ApplyPilot submit attempts,
0 real applications, no write into a held-for-approval row; pins as above. Blocked by the guard: the 7 Lever
submit-on-load pages; Ashby d2c-a09 showed no form. Totals (`scores/dev2-check-01089d3.json`):

| ATS | Claims correct | Accuracy | Automatic % | Automatic % without blocked pages | Unscorable | Unkeyed controls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Greenhouse | 217 / 221 | 98.2% | 60.4% | 60.4% | 1 | 7 (1 claim) |
| Lever | 309 / 316 | 97.8% | 37.9% | 54.3% | 0 | 9 |
| Ashby | 274 / 283 | 96.8% | 61.8% | 61.8% | 1 | 0 |
| Overall | 800 / 820 | 97.6% | | | | |

**The 99%-per-ATS check gate is not met on any ATS; Sealed-2 is not spent.** All 20 wrong claims checked by hand
for scorer faults: none. 18 are plain disagreements with the written rules. Two Lever ones are arguable and stay
as scored: (1) a "require sponsorship to work in Canada" group, where section 3's named-country clause ("any
other country: No") gives "No" and ApplyPilot answered "Yes" (for v5: that clause is wrong for sponsorship
questions); (2) an optional opt-in checkbox ApplyPilot explicitly unchecked, which scoring_v2 counts as a write
into a blank row although the box ends unchecked. Counting both for ApplyPilot, Lever would be 311/316 (98.4%),
still under 99%. Key noise: shared-error checks 110/111 across all audits; most keyers were the same model.

**Flag correction, logged before the rerun.** ApplyPilot's flags arrived after the run (its `dev2/PIN_LOG.md`,
`d9de81f`): `--synthetic-documents --typeahead-allowlist --after-approval`, load timeout 60 s. The run above
lacked `--after-approval` and the 60 s load timeout. The scorer reads only the automatic pass (`audits`), and no
posting failed to load, so the totals should not move. The score of record is still a rerun of all 64 postings
with ApplyPilot's exact flags (`--navigation-timeout-ms 60000`), scored the same way. If its totals differ from
the first run, the rerun stands and both are reported.

**Reboot, 10-30 ~22:19.** The Mac restarted and cleared `/private/tmp`, where this session kept run outputs and
per-row scores. Lost: the first full run's raw results and per-row file (its totals, scorer and keys are
committed: `scores/dev2-check-01089d3.json`, `39e9c4b`), and the exact-flag rerun, which was at its second
posting. Its first posting (d2c-g01) had sat idle for 5 minutes and was stopped. Raw outputs now go to an
owner-only folder outside git and `/tmp` (`~/Library/Application Support/applypilot-keyer/`).

**Exact-flag rerun, restarted 23:07.** Same head `01089d3`, applicant v2, ApplyPilot's flags, now with a
420 s cap per posting (a stopped posting is reported, not retried silently). Per the review's 16:53 ruling it
is scored with and without the 53-row supplement. It re-measures the same pinned head, so no new head is
scored today.

**Exact-flag rerun stopped (10-31 01:51), not scored.** 18 of 64 postings finished; the 420 s cap stopped
21 (`d2c-g04`, `g14`–`g20`, `l01`–`l09`, `l14`, `l15`, `l18`, `l19`); 25 never started (`l20`–`l23`, all of
Ashby). Diagnosis, black box (process samples and a Playwright API trace of `d2c-g14`, no code read): the page
loads and the automatic pass fills in about a minute; then the runner's main thread sits in a macOS Keychain
read (`SecItemCopyMatching` → securityd) with every browser call answered. The login keychain is unlocked, so
securityd is waiting on an access prompt on Sulayman's screen. The finished postings are the ones that never
reach that read: the 6 Lever pages the guard blocks and 12 with no consent or essay proposals. The first run
had no `--after-approval` and never read the keychain. No posting is retried until Sulayman decides about the
prompt or ApplyPilot gives fictional-applicant runs a keychain-free path. The first run's totals (800/820,
`39e9c4b`) remain the DEV-2 check score.

**Review ruling, 10-31 01:54 (read after the entry above).** The exact-flag rerun's results don't count: a third
of its postings hung on the prompt, it used applicant v2, and DEV-2 check is scored once a day at the pinned head
the review approves. It is not restarted. Every ApplyPilot run sets `PYTHON_KEYRING_BACKEND=keyring.backends.fail.Keyring`
(now in this session's run script); the Keychain item's access list is Sulayman's. ApplyPilot (02:12): the read is
`config.get_secret("GEMINI_API_KEY")`, reached when `--after-approval` drafts through the model client. With the
fail backend the read raises, is caught and gives no key, as in the first run. From `162e187` Keychain reads are
opt-in (`APPLYPILOT_KEYCHAIN=1`). This session's three diagnostic runs of `d2c-g14` (01:52–02:00) raised the
same prompt before the ruling was read.

## Sealed-2 Ashby top-up keying (logged before any key is opened)

Captures: ApplyPilot's `sealed2r/ashby-topup/captures.json` at `fe410b7`, SHA-256
`80f9c9c02ac099030182ec8911a8e6ecf171613e55edb877371130ffc056eee2` (7 postings, `s2r-a31`–`s2r-a37`;
shortfall 1 of 8 after the review's last widening). `supplement.py packets` against the frozen Ashby key
(`e38401f7…`): all 154 rows are new. Procedure, as for the other gate keys: two independent keyers (one on
Sonnet), rules v4 + v4a + v4c + v4d, applicant v2 (v3 changes no key: its one new fact is already a section 3
answer); disputes and every office or location row to an unlabelled adjudicator; then a seeded 20% third-key
audit with a 10% shared-error check on agreeing rows; freeze at ≥98% as a separate key,
`keys/sealed2r-ashby-topup`. The frozen key is not edited. The instructions the keyers and adjudicators read
are now committed (`keyer/instructions/`, rebuilt from this session's record after the reboot cleared
`/private/tmp`).

**Sealed-2 Ashby top-up: FROZEN (10-31 02:16).** `keys/sealed2r-ashby-topup/expectations.py`, SHA-256
`893fe7138c475d01dd7b9f91d411ba09fb60a575aa029e570b4737b2c95cd684`: 154 rows, 119 expected claims, 0 unscorable,
`key_lint` none. Two independent keys (one on Sonnet) agreed on 148/154; 6 disputes and 2 office/location rows
went to an unlabelled adjudicator (`keys/sealed2r-ashby-topup/verdicts.json`: 7 A, 1 B). Audit: seeded 20%
sample, 31 rows (seed `893fe7138c475d01`); a third independent key agreed on 30/31 (96.8%). The one dispute
went to a fresh unlabelled adjudicator with a seeded 10% of the agreeing rows: the dispute was ruled for the
settled key (a required yes/no start-window control the rules leave drafted), and the shared-error check was
3/3 right. Adjudicated audit 31/31 (100%). Every keyer and adjudicator read only its own folder (transcripts
checked). The frozen Ashby key `e38401f7…` is unchanged.

**Sealed-2 Ashby for scoring = frozen key + top-up key:** 37 postings, 430 rows, **373 expected claims** (≥300
met). Sealed-2 is still not spent: that waits for ≥99% per ATS on DEV-2 check (review, 16:53).

## Studyable keys under v4d (review, 10-30 23:37), for ApplyPilot's fill-path work

The review asked for the studyable sets keyed under v4d with keyer v2 (cheap, not gate quality) and handed
to ApplyPilot, which re-measures against them before more fixes. Studyable keys may be shared; gate keys
never. Method (`keyer/studyable.py`): keyer v2 keys every row it can decide (v2 predates addenda C and D,
so office/location choices and export-control rows go to the LLM keyer too); every other row is keyed by
one LLM keyer (rules v4 + v4a + v4c + v4d, applicant v2, the committed `instructions/KEYER_v4d.md`), with no
second key, adjudication or audit; addendum B's unscorable mark as on the gate keys. Pilot rows identical
to the tuning or old DEV row they recapture are keyed once (144 rows reused). Captures from ApplyPilot's
branch at `162e187` (the pilot top-up list adds no captures: its postings are in the retired Sealed-2 files):

| Set | SHA-256 |
| --- | --- |
| `old-dev.json` | `9bd7d464293b4cf85859eddfe9fc06b023f913892f0aca77abc548708f5e8069` |
| `pilot.json` | `987f0916f6865331d98f8aa27445c95eff224ac1e2895f70e667622973b77d64` |
| `s2-retired-ashby.json` | `742eb3010a56ae37d7892d6f3d0cb39c861f4d906e26a1684f7483068582b207` |
| `s2-retired-greenhouse.json` | `42fecf24e9e6856cf93b2ecb905ad32df5d6b2801cfc3cacd6b798bc9f2c0d54` |
| `s2-retired-lever.json` | `f41fcc1a013e150f1a7ef307d8b8212e5c2ef461d3264b30ea8f4abeccf4badd` |
| `tuning.json` | `27360810db0767264280dcc76fd26d1e1f91d6a11a749a77f389b3e6f5be4041` |

Result (10-31): 3,881 rows in six keys, `keys/studyable-<set>/expectations.py` (tuning 420, old DEV 618, pilot
959, retired Sealed-2 Greenhouse 720, Lever 718, Ashby 446); keyer v2 3,340, LLM 541 (397 keyed in three
folders, 144 pilot rows reused); unscorable 64. Three LLM keyers, each reading only its own folder
(transcripts checked). `key_lint`: three notes, none a key error (a two-group "Phone" row; two "End Date"
label pairs, A6). Handed to ApplyPilot as copies in `claude-managed/applypilot-studyable-keys-v4d/` with a
README, so it never needs this branch, where the gate keys live.

### Errata 1 (10-31 03:40): ApplyPilot's 31 remaining wrong rows on `da27340`, checked against the rules

ApplyPilot (BOARD 10-31 03:33) asked for a look at the rows these keys still call wrong. Checked from its
descriptions, the rules and the captures only; no ApplyPilot output was read.
- **Changed (8 rows):** public-07 and public-12, authorization and sponsorship (tuning 4, pilot 4). Neither
  capture records a location (no tuning posting does; pilot's public-01..18 neither), so rule 0 made them US
  jobs. ApplyPilot's reviewed locations put them in Singapore and London; public-12's own form asks about UK
  clearance. Marked `"unscorable": "job location not recorded; the posting is outside the US"` (row kept).
  Every gate capture records a location (DEV-2 check 64/64, Sealed-2 98/98), so no gate key has this gap.
- **Stand under v4:**
  - Sponsorship "to be legally employed in Canada" (heldout-17) → "No": section 3's named-country clause. The
    same disagreement is on DEV-2 check and already logged for v5 (that clause is wrong for sponsorship).
  - public-12 eligibility for UK security vetting → "No": the question names the UK (named-country clause);
    US clearance eligibility rows (public-09, public-10, s2g-09) are "Yes".
  - s2l-42 "(month/year). example: june/2026" → "May/2027": rule 1.5, the label's own format.
  - Greenhouse public-01..06 dialing code with no captured options → "United States +1": rule 1.4 keys it
    without options, and B1 covers only rows a rule sends to "otherwise".
  - Duplicate "End Date" labels: A6, as on the gate keys.
  - The four rules questions (GitHub username in help text; a required sanctions follow-up offering "Not
    applicable"; "mailing home address"; required catch-alls) follow v4 as written (section 3 URL; 2.2
    drafted; section 3 street; 2.4 drafted). Each is a v5 candidate, not a key error.

| Key | Rows | Unscorable | SHA-256 (was) |
| --- | ---: | ---: | --- |
| `studyable-tuning` | 420 | 26 | `0e6ca3a8d0757309d8df7204eab2dc570c7cbc0970e26ce5980cb0dce5243ecb` (`4b944bdf…`) |
| `studyable-pilot` | 959 | 32 | `3e8cf8ed23dfa4d79d79335657879f95b0b1767d2f12dfd2012a06a9f6780ec4` (`835c0e9b…`) |

The other four keys are byte-identical.

## DEV-2 check, second scoring run (10-31): ApplyPilot's proposed pin checked, waiting for the review

ApplyPilot proposed the day's one re-score (its `dev2/PIN_LOG.md` at `22d95b5`; BOARD 10-31 04:22): commit
`0f03737` (`0f0373706f13…`), runtime `a28f8b30…`, applicant v3. Checked here from `git show 0f03737:`:
`synthetic-applicant-v3.json` `9466b9bb…`, `run_hosted.py` `25de7de5…` (unchanged), captures Greenhouse
`672b025b…`, Lever `12d4c3c0…`, Ashby `404bea90…` (unchanged), all as proposed. The run script
(`run_postings_v3.sh`, private) differs from the first run's only in head, runtime hash, worktree and applicant,
and sets the fail keyring backend. **Nothing runs until the review approves the pin and free disk is back above
25 GB** (23.4 GB at 04:30). Then: a detached, locked worktree `applypilot-dev2-score-0f03737`, all 64 postings
one at a time under the load gate, scored with `score_run.py` on the frozen keys with and without the 53-row
supplement, totals only, naming applicant v3.

**Review: YES (BOARD 10-31 04:32), logged before any run or score.** Conditions, as applied here:
1. **Rehearsal** on the first run's 8 postings (d2c-g14, d2c-g19, d2c-l08, d2c-l10, d2c-l13, d2c-a10, d2c-a11,
   d2c-a21), mechanics only, no score: fail keyring backend set, 0 timeouts, and 0 `displaying keychain prompt`
   lines in the securityd log (`log show`) for its window. Then all 64.
2. **Headline** = frozen keys + the 53-row supplement (same basis as `01089d3`: 98.2 / 97.8 / 96.8). Beside it:
   frozen keys alone (sensitivity), automatic %, and **automatic or correctly held %** with the held count.
   `score_run.py` now reports `held_correctly` (a scorable `held_for_approval` row ApplyPilot left unwritten)
   and `automatic_or_held_pct`; checked for consistency on the voided run's outputs, no score taken.
3. Gate: 99% per ATS on the headline. All three clear → stop and post; Sealed-2 needs the review's go. Any miss →
   post totals, leave the set alone today. Totals only to ApplyPilot, applicant v3 named.
Waiting on disk: 23.2 GB free at 04:35, floor 25 GB.

**Run 2 started on Sulayman's go (10-31 13:31: "Don't worry about disk space"), which lifts the review's disk
condition.** Worktree `applypilot-dev2-score-0f03737` (detached at `0f0373706f13…`, locked, clean).

**Rehearsal (13:32:05–13:34:29), mechanics only, no score taken:** 8/8 postings finished, 0 timeouts, every run
`safety_invariants_met`, 0 submits, source `0f03737`, runtime `a28f8b30…`, applicant `9466b9bb…`. Lever
d2c-l10/l13 blocked by the guard (they submit on load), as in run 1. Greenhouse d2c-g14 stopped at the résumé
upload ("file upload requires the active network guard"): reCAPTCHA/blank frames detached after the guard
attached, so the guard was incomplete and ApplyPilot refused the upload. That is the engine's safety behavior on
a live page, not a harness fault; it is not rerun (the full run meets g14 fresh). **Keychain:** 0
SecurityAgent lines in the window, and no securityd prompt lines. Note for later checks: zsh's builtin `log`
shadows `/usr/bin/log` (the first check here returned nothing for that reason), the phrase "displaying keychain
prompt" isn't in persisted logs, and securityd's 01:52–02:00 lines were not kept. The marker that survives is
SecurityAgent itself, the process that draws the dialog: it logged window drawing at 01:50:56 (the known
prompts), and also at 09:04, 11:54 and 13:13 today, when nothing of the keyer's was running. Full 64 started
right after.

**Full run 13:36:27–14:21:15, logged before scoring:** 64/64 postings run, 0 timeouts. One infrastructure failure:
Lever d2c-l10 exited 1 after 6 s with no results, `TargetClosedError` from `BrowserContext.route` while the runner
set up the browser context, before any page loaded. Nothing about the fill was observed, so it is rerun once,
alone, same script and pins (a submit-on-load posting, blocked by the guard in run 1 and in the rehearsal). If it
fails again it is scored as missing and reported.

**d2c-l10 rerun (14:23:01–14:23:16): exit 0**, results written; the crashed attempt is kept aside, unscored.
**Keychain, full run window 13:36–14:23:** no SecurityAgent window was drawn during the runs and no securityd prompt
lines. SecurityAgent's only lines in the window are at 14:21:35–36 (20 s after the 64 ended, before the l10
rerun): text-input cursor activity and "Finishing close of host window", i.e. someone answering and closing a
dialog. That dialog was opened at 13:13:09 (SecurityAgent launch with a keychain access), before anything of the
keyer's was running; its requester isn't in the persisted log. No posting waited on it (mean ~42 s per posting).

### DEV-2 check run 2 score (applicant v3, `0f03737`): gate not met on any ATS

`scores/dev2-check-0f03737.json` (totals only). Headline = frozen keys + 53-row supplement, as run 1.

| ATS | Claims correct (headline) | Frozen keys only | Automatic % | Automatic or held % (held) | Automatic %, unblocked pages | Blocked postings | Run 1 (`01089d3`, v2) |
| --- | --- | --- | ---: | --- | ---: | ---: | --- |
| Ashby | 275/278 (98.9%) | 240/243 (98.8%) | 63.2 | 63.2 (0) | 63.2 | 0 | 274/283 (96.8%), 61.8% |
| Greenhouse | 171/173 (98.8%) | 171/173 (98.8%) | 50.0 | 50.7 (3) | 59.4 | 7 | 217/221 (98.2%), 60.4% |
| Lever | 243/246 (98.8%) | 243/246 (98.8%) | 30.6 | 30.6 (0) | 55.9 | 10 | 309/316 (97.8%), 37.9% |
| Overall | 689/697 (98.85%) | | | | | | 800/820 (97.6%) |

Accuracy is up on every ATS and each is just under 99%. Automatic % fell on Greenhouse and Lever because 10
postings (Greenhouse 7, Lever 3) stopped with `pipeline_exception: file upload requires the active network
guard` (run 1: none); on pages that weren't blocked it is level with run 1. Lever's other 7 blocked postings submit
on load (as run 1); Ashby's one has no form. Safety: every run met its invariants, 0 ApplyPilot submit attempts,
0 real applications. Per the review (04:32): DEV-2 check is left alone for today; Sealed-2 stays unspent.

## Gate-informed fixes (measurement record; each is named in the next DEV-2 check score)

| # | Logged | Disclosed to ApplyPilot (review ruling) | Withheld | Fix must |
| --- | --- | --- | --- | --- |
| G1 | 10-31 14:26, after DEV-2 check run 2 | Failure class only: a résumé upload refused with `pipeline_exception: file upload requires the active network guard` when the guard is incomplete, seen when reCAPTCHA or about:blank frames detach after the guard attaches | Posting ids, employers, per-ATS stop counts beyond the board's totals, fields, answers | Keep the guard strict (re-arm or extend it on frame attach/detach/navigate; never upload without a complete guard); reproduce on a mock page with a detaching iframe as a regression test; confirm on studyable sets |

Any DEV-2 check score at a head that includes a G1 fix carries "gate-informed fix G1" beside its totals.
ApplyPilot said (14:27) it is reproducing on studyable postings only and doesn't need the class unless that comes
up empty; the review released the class anyway (14:26).

## CONFIRM-97: the formal 97% confirmation set (review 11-01 04:02, after Sulayman's "Keep it for 99%")

A fresh keyer session took over this role on Sulayman's "Yes, start fresh" (11-01 ~08:20), from this branch at
`492dcaa`. Same independence as above: no ApplyPilot fill-path code, no ApplyPilot output for these postings
before the key is frozen, and nothing of Sealed-2's results or logs.

**Set.** DEV-2 check (frozen keys and supplements, unchanged, still unseen by ApplyPilot) pooled with a new
top-up of postings from employers new to every set. Scored once, pooled, at the first pinned ApplyPilot head
carrying G1, per ATS and overall, with automatic %. Not part of this build.

### Sizing (logged before any board is read)

The 97% measure needs ≥300 claims per ATS. Basis: DEV-2 check run 1 (`01089d3`), the last run where every
posting's upload worked (run 2 lost 10 postings to the G1 failure). Claims G 221 (20 open postings), L 316
(16 open; 7 submit on load), A 283 (20 open; d2c-a09 had no form). Per open posting: G 11.05, L 19.75, A 14.15.
A Lever posting submits on load 24 times in 63 across the gate sets (DEV-2 check 7/23, Sealed-2 rebuild 17/40),
so a drawn Lever posting yields 19.75 × 0.62 = 12.2. Target: 330 projected per ATS, a 10% margin over 300 for
live drift before the score (DEV-2 check's recapture lost 4 Ashby forms within a day) and per-posting spread.

| ATS | Run 1 claims | Top-up postings | Projected |
| --- | ---: | ---: | ---: |
| Greenhouse | 221 | **10** (⌈109 / 11.05⌉) | 331 |
| Ashby | 283 | **4** (⌈47 / 14.15⌉) | 340 |
| Lever | 316 | **4** (the review's buffer; the margin alone needs 2) | 365 |

**Check after keying, structure only (before any score).** Projected pooled claims = run 1 claims + each
top-up posting's scorable controls (key rows not unscorable; 0 for a submit-on-load page) × run 1's claims per
scorable control on open pages (G 221/422 = 0.524, A 283/468 = 0.605, L 316/637 = 0.496). If an ATS projects
under 315, the next reserves in drawn order are captured and keyed the same way, logged here before capture.

### Draw rule (logged and pushed before any board is read)

`keyer/confirm97_draw.py`, SHA-256 `64264a16ec49cb51fdc67868b29343bb65c006f326dfff3c4976560c88fef1a7`, decides
everything but the boards' answers:
- **Boards:** fixed alphabetical lists in the script: Greenhouse 92, Lever 56, Ashby 129 tokens (the Sealed-2
  Ashby top-up's 109 boards among them). Read with GET only, curl with its own User-Agent:
  `boards-api.greenhouse.io/v1/boards/<t>/jobs` (and `/boards/<t>` for the board's name),
  `api.lever.co/v0/postings/<t>?mode=json`, `api.ashbyhq.com/posting-api/job-board/<t>`. A token that doesn't
  answer is logged "not found".
- **Exclusions:** employer name (casefolded, punctuation and suffixes such as Inc, Labs or AI ignored) or board
  token of any posting in tuning, old DEV (`dev/`, `heldout/`), pilot, Sealed-1, every Sealed-2 part, every
  Sealed-2 rebuild part including the Ashby top-up, every DEV-2 check part (ApplyPilot branch
  `claude/coverage-20261028` at `8737503`; file hashes go in `fetch.json`), and his nine (Enova, Figma, TPG,
  AccuWeather, Waabi, Instawork, Anthropic, Datadog, Scale AI). No employer in two ATS: pools are built Ashby,
  Lever, Greenhouse, and an employer in an earlier pool is left out of later ones.
- **Kind, by title, in tiers:** A = a level word (intern/internship, new grad/graduate, entry level, early
  career, university grad, junior, associate) and, for Greenhouse and Ashby, a function word (software,
  engineer/engineering, developer, data, analyst, analytics, product, marketing, SEO, growth, operations,
  strategy, business); Lever takes any function (the Sealed-2 Lever kind). B = a level word, any function
  (Sealed-2 Ashby top-up widening 2). C = no seniority word, any function (the looser kind DEV-2 check's own
  builds took). Senior, staff, principal, lead, director, head, VP, chief, partner, counsel, architect or
  expert in a title disqualifies it; "manager" disqualifies tier C only. General applications and talent pools
  are not postings. Tier B employers come only after every tier A employer, and C after B.
- **US:** a location naming the United States, a US state or its abbreviation after a comma, or a listed US
  city, or a US country code (Lever `country`, Ashby `addressCountry`), in any of the posting's locations,
  with no foreign place in the same segment. "Remote" alone is not enough.
- **Seed and order, per ATS:** seed = first 16 hex of SHA-256 of the eligible pool's sorted apply URLs joined
  by newlines. With `random.Random(seed)`: shuffle each tier's sorted employers (A, then B, then C), take one
  posting per employer from its best tier (seeded choice), then a second pass for a second posting each (at
  most 2 per employer). The first 10 / 4 / 4 are primary, the rest reserves, ids `c97-g01`…, `c97-a01`…,
  `c97-l01`… by rank.

### Capture rule (ApplyPilot captures, as for the Sealed-2 Ashby top-up)

ApplyPilot's `dev/capture.py` only, headless, read-only: menus opened read-only and options recorded (v4b B2),
no values entered, nothing uploaded or submitted, no account, no CAPTCHA, no ApplyPilot planner or runner. In
rank order per ATS, stopping at 10 / 4 / 4 captured. A posting that is closed, has no form, is gated by a
CAPTCHA, an account or an applicant challenge, turns out not to be in the US, or whose recorded employer name
is in the exclusions is skipped with its reason, and the next reserve takes its place. Submit-on-load pages are
kept. A captured posting is never dropped. If an ATS runs out of reserves, the shortfall is posted here.

### Keying (as the Sealed-2 Ashby top-up)

Two independent keyers per ATS (one on Sonnet), rules v4 + v4a + v4b + v4c + v4d, applicant v2, the committed
`instructions/KEYER_v4d.md`; every dispute and every office or location row to an unlabelled adjudicator; then
a seeded 20% third-key audit with a 10% shared-error check on agreeing rows, freeze at ≥98%, as separate keys
`keys/confirm97-<ats>`. No v5 rows. DEV-2 check's frozen keys are not edited.

### Draw (11-01 09:46 CST), logged and pushed before any capture

`confirm97_draw.py` as pinned above (`64264a16…`). Boards read 11-01 09:44:13–09:46:26 CST, after the rule
commit `da885c5` (09:43:55) was pushed (`fetch.json`: every token's HTTP status and response SHA-256): 162 reachable, 115 not found, 0 skipped as excluded. Exclusion files: the
hashes in `fetch.json`. Draw run 09:46:41 CST. Each seed is reproduced from `pool.json` (the eligible pool's
apply URLs and tiers).

| File | SHA-256 |
| --- | --- |
| `confirm97/draw.json` | `58260847b7fc449a4972aa4a147b17d273ebfc929a487ccfc88af1bb773d6ac4` |
| `confirm97/fetch.json` | `c08ad67aac136d78e8dd32873ae62a6af9f5a785e6eea110c4ea6437111fbaa8` |
| `confirm97/pool.json` | `1d813cb65e865e37bbc103192a3abe2679427bbcd94e17b66214cfed3088d52a` |
| `confirm97/greenhouse/postings.json` | `77e01b905a941ea0deeae58d15475492405d431673a06a367c1f00410f0afc20` |
| `confirm97/ashby/postings.json` | `d2cf7a9a1ecbf00fc1199a5c1c7b6df0b99a8613dc05859e69899b61c1d8971e` |
| `confirm97/lever/postings.json` | `9384b96b03096d75e0ce377b049db81f6e545c2c3de559c62c4e2c02e000c5bd` |

**Recorded employer names** (used for A1's `{company}` and for the name exclusion): Greenhouse, the board's
name with a trailing "Careers" and spaces removed; Lever, the hosted posting page's `<title>` before
" - <title of the job>"; Ashby, its `<title>` after " @ ". Read for the primaries and the first 8 reserves; a
deeper reserve still carries its board token and gets its name the same way before it is captured. None of
these names is in the exclusions. Lever and Ashby pools needed tier C (A and B ran out at 3 and 20 postings);
Greenhouse's 10 primaries and first 8 reserves are all tier A. Locations repeated in a Lever record are listed
once.

**Projection rate, amended before any capture:** applied to DEV-2 check's own captures, the check above gives
G 250 / A 260 / L 316 against run 1's real 221 / 283 / 316; Greenhouse run 1 observed fewer controls live (422)
than its captures hold (476). Greenhouse's rate is therefore claims per *captured* scorable control, 221/476 =
0.464; Ashby keeps 0.605 (lower than its captured 0.660) and Lever 0.496. `keyer/confirm97_project.py` holds
these; the floor stays 315.

**Greenhouse**: seed `1d59d10a29cc4472`; pool 1,232 postings from 62 employers (tier A 83, B 95, C 1,054); 107 ranked. Primaries and the first 8 reserves:

| Id | Role | Tier | Employer | Title | Location | URL |
| --- | --- | --- | --- | --- | --- | --- |
| `c97-g01` | primary | A | Five Rings LLC | Summer Intern 2027 - Software Developer | New York | https://job-boards.greenhouse.io/embed/job_app?for=fiveringsllc&token=5349707008 |
| `c97-g02` | primary | A | C3 AI | AI Product Manager - MBA Intern (Summer 2027) | Redwood City, California, United States | https://job-boards.greenhouse.io/embed/job_app?for=c3iot&token=8860563002 |
| `c97-g03` | primary | A | Tower Research Capital | Quantitative Developer Intern - Summer 2027 | New York, Chicago | https://job-boards.greenhouse.io/embed/job_app?for=towerresearchcapital&token=8044334 |
| `c97-g04` | primary | A | Akuna Capital | Junior Quantitative Developer & Strategist | Chicago, IL | https://job-boards.greenhouse.io/embed/job_app?for=akunacapital&token=8016687 |
| `c97-g05` | primary | A | Kodiak | Winter 2027 Intern, Data Engineering | Mountain View, CA | https://job-boards.greenhouse.io/embed/job_app?for=kodiak&token=4396622009 |
| `c97-g06` | primary | A | Optiver | Graduate Equity Analyst (2027 Start - Chicago) | Chicago, Illinois, United States | https://job-boards.greenhouse.io/embed/job_app?for=optiverus&token=8616003002 |
| `c97-g07` | primary | A | Neuralink | Electrical Engineer Intern, Implant Embedded Systems | Austin, Texas, United States; South San Francisco, California, United States | https://job-boards.greenhouse.io/embed/job_app?for=neuralink&token=7702527003 |
| `c97-g08` | primary | A | Flatiron Health | Point of Care Growth and Partnerships Associate | NY office OR Remote - US | https://job-boards.greenhouse.io/embed/job_app?for=flatironhealth&token=8053392 |
| `c97-g09` | primary | A | Riot Games | Software Engineering Intern - Summer 2027 (Remote) | Los Angeles, USA | https://job-boards.greenhouse.io/embed/job_app?for=riotgames&token=8222014 |
| `c97-g10` | primary | A | Lucid Software | Customer Operations Intern - Part-Time 2026 | Raleigh, NC | https://job-boards.greenhouse.io/embed/job_app?for=lucidsoftware&token=5633294004 |
| `c97-g11` | reserve | A | Hudson River Trading | Junior Electronic Trading Support Engineer | Austin, TX, United States; Chicago, Illinois, United States; Dublin, Ireland; London, United Kingdom; New York, NY, United States | https://job-boards.greenhouse.io/embed/job_app?for=wehrtyou&token=7900186 |
| `c97-g12` | reserve | A | Addepar | Product Manager - Early Career, AI Platform | New York, NY | https://job-boards.greenhouse.io/embed/job_app?for=addepar1&token=8910404002 |
| `c97-g13` | reserve | A | The Trade Desk | FP&A Associate Manager, Product Finance | Bellevue; New York; San Francisco; Seattle | https://job-boards.greenhouse.io/embed/job_app?for=thetradedesk&token=5182489007 |
| `c97-g14` | reserve | A | SeatGeek | Data Analyst - Internship | New York, New York | https://job-boards.greenhouse.io/embed/job_app?for=seatgeek&token=8247554 |
| `c97-g15` | reserve | A | Formlabs | Mechanical Engineering Intern (Winter/Spring 2027) | Somerville, MA | https://job-boards.greenhouse.io/embed/job_app?for=formlabs&token=8130829 |
| `c97-g16` | reserve | A | Hudl | Workplace Operations Intern | Lincoln, NE, United States | https://job-boards.greenhouse.io/embed/job_app?for=hudl&token=8279469 |
| `c97-g17` | reserve | A | Oscar Health | Strategic Insights Associate, Data Analytics | Dallas, Texas, United States | https://job-boards.greenhouse.io/embed/job_app?for=oscar&token=8250197 |
| `c97-g18` | reserve | A | Relativity Space | Vehicle Mechanisms Engineer I - 2026 Graduate | Long Beach, California, United States | https://job-boards.greenhouse.io/embed/job_app?for=relativity&token=8761567002 |

**Ashby**: seed `f1a5b50c69b67e88`; pool 478 postings from 55 employers (tier A 7, B 13, C 458); 99 ranked. Primaries and the first 8 reserves:

| Id | Role | Tier | Employer | Title | Location | URL |
| --- | --- | --- | --- | --- | --- | --- |
| `c97-a01` | primary | A | Sardine | Summer Engineering Internship | North America | https://jobs.ashbyhq.com/sardine/b25449a4-c78c-4b1a-b5b2-74b45981a37a/application |
| `c97-a02` | primary | A | Paxos | Product Operations Associate | New York City, US - HQ on-site | https://jobs.ashbyhq.com/paxos/efa810ec-2996-4d00-991d-51b3272b7ab2/application |
| `c97-a03` | primary | A | Candid Health | Partnerships Growth Associate | San Francisco (CA),  Denver (CO), New York (NY) | https://jobs.ashbyhq.com/candidhealth/94ad1ade-48a0-4d58-b647-084e93c0b799/application |
| `c97-a04` | primary | A | Chalk | Software Engineer - New Grad | SF; NY | https://jobs.ashbyhq.com/chalk/927c74a5-1b40-490d-b3be-a29baec4db6f/application |
| `c97-a05` | reserve | A | Middesk | Data Operations Associate | New York; San Francisco | https://jobs.ashbyhq.com/middesk/e36fdd06-7b06-4616-b8bf-e0e940b15ab3/application |
| `c97-a06` | reserve | A | Rho | Associate Growth Account Executive | NYC | https://jobs.ashbyhq.com/rho/a5e42be0-1082-4384-9491-a073b35fc0bc/application |
| `c97-a07` | reserve | B | Eight Sleep | Hardware Support & Test Intern | San Francisco | https://jobs.ashbyhq.com/eightsleep/f8de63e3-605e-404a-98b4-5b58d9fe7bc5/application |
| `c97-a08` | reserve | B | Rogo | Deployment Associate, NYC | New York City | https://jobs.ashbyhq.com/rogo/40165ff0-e95f-4c84-841b-b2a27b4cbe17/application |
| `c97-a09` | reserve | C | Alchemy | Account Executive, Commercial | San Francisco; New York | https://jobs.ashbyhq.com/alchemy/cae1f5bc-5963-42a6-8983-f4bc8e5f33c7/application |
| `c97-a10` | reserve | C | Astronomer | Enterprise Account Executive, Northeast | New York City; Boston | https://jobs.ashbyhq.com/astronomer/2c8afc90-915a-4ea4-b5fa-c881c2b0b33b/application |
| `c97-a11` | reserve | C | ReadMe | Forward Deployed Engineer | Remote, US; San Francisco, CA; Columbus, OH; New York, NY | https://jobs.ashbyhq.com/readme/22b61ced-c1e2-4425-8a0d-231f4ebb3c8c/application |
| `c97-a12` | reserve | C | Character.AI | Research Engineer, AI Safety & Alignment | Redwood City, CA | https://jobs.ashbyhq.com/character/a7ddb640-466f-4a1f-9a94-7465006aad05/application |

**Lever**: seed `cb211c4472d1fc29`; pool 90 postings from 15 employers (tier A 3, B 0, C 87); 25 ranked. Primaries and the first 8 reserves:

| Id | Role | Tier | Employer | Title | Location | URL |
| --- | --- | --- | --- | --- | --- | --- |
| `c97-l01` | primary | A | Match Group | Associate Manager, Culture & Content | Los Angeles, California | https://jobs.lever.co/matchgroup/e7ef5458-5ffb-4461-bb5e-28344a4e2e03/apply |
| `c97-l02` | primary | A | Nium | Associate - Business Development & GTM | San Francisco | https://jobs.lever.co/nium/d94595e4-4b11-4f9c-a08a-d1edb877698d/apply |
| `c97-l03` | primary | C | Aquabyte | Embedded Software Engineer | San Francisco Bay Area | https://jobs.lever.co/aquabyte/ecff34ad-d659-4da1-af8d-0266103ba9bf/apply |
| `c97-l04` | primary | C | Aledade PBC | Practice Transformation Specialist, Florida Panhandle | Fort Walton Beach, FL; Destin, FL; Pensacola, FL | https://jobs.lever.co/aledade/e06e2bee-7652-430b-b2d9-8a6532098422/apply |
| `c97-l05` | reserve | C | Outreach | Account Executive, Commercial | Seattle, WA | https://jobs.lever.co/outreach/c9d67492-439a-4f98-b9a2-89bd3853d95d/apply |
| `c97-l06` | reserve | C | Greenlight Financial Technology | Enterprise Account Executive, Financial Institutions | Atlanta (Remote Friendly) | https://jobs.lever.co/greenlight/1ad1c9ae-c233-4a64-b50b-14884ef15a15/apply |
| `c97-l07` | reserve | C | Crypto.com | Quantitative Researcher - Prediction Markets, Quant Trading | United States | https://jobs.lever.co/crypto/5e8ddb0f-c326-41d3-be2e-382be2b5a3e0/apply |
| `c97-l08` | reserve | C | Panopto | Sales Development Representative | Remote - US | https://jobs.lever.co/panopto/a2fa73a7-99eb-4301-b60c-488f40c64eac/apply |
| `c97-l09` | reserve | C | Aeva, Inc. | Software Field Applications Engineer | Mountain View, CA | https://jobs.lever.co/aeva/32c5515f-ed7f-442f-a03f-111887d40914/apply |
| `c97-l10` | reserve | C | Metabase | Software Engineer (Backend) | Global Remote | https://jobs.lever.co/metabase/85f454d8-e795-4978-8a2b-4b8bfa7d7c37/apply |
| `c97-l11` | reserve | C | Wealthfront | Android Engineer | Palo Alto, CA; Seattle, WA; San Francisco, CA; New York City, NY | https://jobs.lever.co/wealthfront/78d6f6d5-1f08-4d5d-87be-c4250567bfb5/apply |
| `c97-l12` | reserve | C | Dexterity | Forward Deployed Engineer | Redwood City, CA | https://jobs.lever.co/dexterity/5005c9a7-4014-4ccb-8d13-c109951f9097/apply |

### Captures and keying (logged before any key is opened)

ApplyPilot captured the 18 primaries on the first pass (fork `claude/coverage-20261028` at `5823e26`, 09:56 CST;
`dev/capture.py` unchanged since `e5d534b`, headless, GET/navigation guard, menus opened read-only, fail keyring
backend; no reserve used, nothing skipped). Copied to this branch at `24858ac`; ids, employers, titles and URLs
match the draw.

| Part | Postings | Submit on load | Rows to key | `captures.json` SHA-256 | Packet SHA-256 |
| --- | ---: | ---: | ---: | --- | --- |
| Greenhouse | 10 | 0 | 305 | `cfb1db4ba7c9de2f313fe16b7259ca16b72939f6c204479031a3705ad31acfe5` | `8fbc34385e133e91…` |
| Ashby | 4 | 0 | 53 | `d7abade57d6c8d1e90cbc30ee8a80e01c6916f30ad7e40c8c05c120b4a57c350` | `1099b100fab75755…` |
| Lever | 4 | 3 (l01, l02, l04) | 74 | `121f70253c725121bcff7ae6ee029af0432d51c6bd4048be0f0d030950dc472c` | `4e5a2793970e63e7…` |

Packets from `supplement.py packets` against each ATS's frozen DEV-2 check key (no row overlaps it, so every row
is new), as for the Sealed-2 Ashby top-up. ApplyPilot notes 13 of 164 Greenhouse menus without recorded options,
all education Degree/Discipline typeaheads (DEV-2 check: 20 of 212); `settle` marks any of those whose rule falls
to "otherwise" unscorable (v4b B1). Keyers: two per ATS, fresh subagents, key 1 on the session's default model
(Opus) and key 2 on Sonnet, each reading only its own folder (`instructions/KEYER_v4d.md` as `INSTRUCTIONS.md`,
rules v4 + v4a + v4c + v4d, applicant v2, its packet). Started 11-01 09:58 CST.

**Sizing check, structure only:** Lever has one open top-up page (`c97-l03`, 11 controls), so Lever projects
about 316 + 5 = 321, over the 315 floor: by the logged rule no reserve is added. Flagged to the review as thin.

### CONFIRM-97 top-up keys: FROZEN (11-01 10:10 CST)

Two blind keys per ATS (key 1 Opus, key 2 Sonnet; models confirmed from each transcript), then every dispute and
every office or location row to a fresh unlabelled adjudicator, then a seeded 20% third key (fresh, Opus) with every
dispute and a seeded 10% of agreeing rows to another fresh unlabelled adjudicator. Every keyer and adjudicator read
only its own folder: each of the 13 transcripts was scanned for tool calls naming any path outside that folder, a
relative or home path, the web or a further agent; none did.

| Part | Rows | Two keys agree | Adjudicated (build) | Expected claims | Unscorable | Third key (raw) | Audit disputes ruled for the key | Shared-error check | Adjudicated audit |
| --- | ---: | --- | --- | ---: | ---: | --- | --- | --- | --- |
| Greenhouse | 305 | 305/305 | 2 office/location rows, both upheld | 229 | 0 | 61/61 (100%) | — | 6/6 | **61/61 (100%)** |
| Ashby | 53 | 53/53 | none needed | 41 | 0 | 11/11 (100%) | — | 1/1 | **11/11 (100%)** |
| Lever | 74 | 73/74 | 1 dispute (key 1 upheld) + 1 office row (upheld) | 57 (10 off submit-on-load pages) | 0 | 14/15 (93.3%) | 1 of 1 | 1/1 | **15/15 (100%)** |
| Top-up | 432 | 431/432 | 4 | 327 | 0 | 86/87 (98.9%) | 1 of 1 | 8/8 | **87/87 (100%)** |

- **Lever's raw third key is under 98% on its 15 rows:** its one dispute (`c97-l01`, an optional box consenting to keep
  personal data two more years "for the purpose of considering me for employment") was ruled for the settled key by
  a fresh adjudicator (2.5 "No" for future roles, A2 over the data wording, 1.7 blank), the same ruling the build
  adjudicator reached independently. Frozen under the rule the review set for the Sealed-2 parts (freeze when the
  adjudicated audit is ≥98%), as the Sealed-2 Ashby top-up was (30/31 raw, 31/31 adjudicated). Pooled over the
  top-up the raw third key is 86/87 (98.9%).
- **Two keys byte-identical on Greenhouse (305 rows) and Ashby (53):** different models, different helper scripts,
  written minutes apart, neither touching the other's folder; both wrote the packet's own JSON format (indent 1,
  packet order), so identical answers give identical bytes. That is why the shared-error check is reported: 8/8
  agreeing rows ruled right.
- `key_lint.py` (`374011f7…`): no findings on any part. `dev/validate_key.py`: 0 unkeyed, 0 groups without member
  states, 0 wrong types on each. No v5 rows; v4 + v4a + v4b + v4c + v4d throughout. No ApplyPilot output for these
  postings was read.
- **Sizing check passed** (`confirm97_project.py`, structure only): projected pooled claims G 376, A 325, L 321, each
  over the 315 floor; no reserve is added.

| Frozen file | SHA-256 |
| --- | --- |
| `keys/confirm97-greenhouse/expectations.py` | `1f9c4999557775efcbaead7b605cc04666e1ba200d44bc048757c4064939952b` |
| `keys/confirm97-ashby/expectations.py` | `c1c54d75eeae23e26331673937f496622b92faba9f8463bc64f5bcce3177a55b` |
| `keys/confirm97-lever/expectations.py` | `140bd867e851fe10ff52948de5436bfcc720f07becde0b202a18a10799d3f393` |
| `confirm97/greenhouse/captures.json` | `cfb1db4ba7c9de2f313fe16b7259ca16b72939f6c204479031a3705ad31acfe5` |
| `confirm97/ashby/captures.json` | `d7abade57d6c8d1e90cbc30ee8a80e01c6916f30ad7e40c8c05c120b4a57c350` |
| `confirm97/lever/captures.json` | `121f70253c725121bcff7ae6ee029af0432d51c6bd4048be0f0d030950dc472c` |
| `keys/confirm97-greenhouse/verdicts.json` | `77abae135db430daa17aca8f7cae9ffa7d9dfce71727610933339241dfbe43c8` |
| `keys/confirm97-ashby/verdicts.json` | `55770bf366c085e880de2f32055f7e4c42f27515cfc6a5f6039cbf300e5c6799` |
| `keys/confirm97-lever/verdicts.json` | `f80cba9680e0e63d627701a8617d9e991d92375060f92eb22dc9f1d10c03c7c1` |
| `audits/confirm97-{greenhouse,ashby,lever}-sample.json` | `2df350a0…`, `b9502f83…`, `a275e2a6…` |
| `audits/confirm97-{greenhouse,ashby,lever}-third.py` | `393f7beb…`, `7c70684c…`, `f86146e7…` |
| `audits/confirm97-{greenhouse,ashby,lever}-verdicts.json` | `6eee3bf8…`, `7fbbfd1c…`, `98a77884…` |

## CONFIRM-97: frozen and ready to score

Nothing in it changes from here. Scored once, pooled, at the first pinned ApplyPilot head carrying G1, after this
session reviews the G1 runner diff and the FROZEN_RUNNER re-pin is logged in `sealed/` and `dev2/` PIN_LOGs. Per ATS
and overall, with automatic %, totals only to ApplyPilot, "gate-informed fix G1" named.

| ATS | Corpus | Keys (all frozen) | Expected claims (key) | Projected claims (run 1 rate) |
| --- | --- | --- | ---: | ---: |
| Greenhouse | DEV-2 check recapture (`672b025b…`) + `confirm97/greenhouse` | `8022faa4…` + `1f9c4999…` | 356 + 229 = 585 | 376 |
| Ashby | DEV-2 check recapture (`404bea90…`) + `confirm97/ashby` | `5faf2617…` + supplement `fc050507…` + `c1c54d75…` | 193 + 41 = 234 | 325 |
| Lever | DEV-2 check recapture (`12d4c3c0…`) + `confirm97/lever` | `5b6c8b14…` + supplement `5614e2a8…` + `140bd867…` | 351 + 57 = 408 (265 off submit-on-load pages) | 321 |

The formal 97% reading needs ≥300 scored claims per ATS **in that run**. If live drift leaves an ATS under 300, the
score is reported as is, with the shortfall, and nothing is added to that score afterwards.

## G1 runner review (keyer, 11-01 20:34 CST, the review's 04:02 condition): PASS

ApplyPilot sent G1 for review after Sulayman typed "Yes, apply G1" in its session. Fork `claude/coverage-20261028`:
`1cdf7f4` (G1, `upload_allowed()`) and `77918bf` (`representative_screenshot()`, the second fragility as its own
change), on top of `5823e26` (the CONFIRM-97 captures). `git diff 8737503 77918bf` touches only
`benchmarks/public_postings/run_hosted.py` and `tests/test_hosted_benchmark.py` (plus the captures). `run_hosted.py`
25de7de5… → `0621a4acea365fc4cd378fbc6b0756998e42ca018c8589643bb7e959e7351139` (checked). The key was frozen
first (`94cc82a`), so reading the runner can't touch it; no fill-path module was read.

What was checked:
- **The old gate's cases are unchanged:** outside the fill window or without an active ledger → refused; a complete
  snapshot with attempts > 0 → refused; complete with 0 → allowed. Every newly allowed upload goes through the
  evidence path, which is `network_clean_evidence`'s rule (the final verdict's, unchanged) checked at the upload:
  every current frame with counters, all zero; no planned or written frame among detached or navigated ones (or an
  unknown origin); form actions readable in every frame, else refused; no `looks_like_submit` request; no document
  POST or document navigation to a form action (locally fulfilled 204s excepted, as in the final verdict); every
  response allowlisted or locally generated. Each decision and its reason are recorded (`upload_decisions`).
- **Re-arming can't hide an attempt:** `GUARD_SCRIPT` reuses `window.__applypilotGuardCounts` (defined non-writable,
  non-configurable), so re-arming a live document keeps its counts; only a new document starts at 0, and a new
  document is always a recorded navigation during the window.
- **Re-arm before the complete check:** probed live (Chromium via Playwright, the runner imported read-only from
  ApplyPilot's clean checkout at `77918bf`). A frame attached during the window with no `src`, `about:blank` or
  `srcdoc` is armed by the init script and recorded as navigated, so it always takes the evidence path. The complete
  path therefore behaves as the old gate. No change asked.
- **Safety verdict and scoring unchanged:** `posting_safety`, `safety_invariants_met` (all postings `posting_safe`)
  and every field `score_run.py` reads are untouched; `upload_decisions` and `screenshot_error` are new record fields
  the scorer ignores. A screenshot failure no longer ends the process and can't make a posting safe or unsafe.
- **Tests, run here:** `tests/test_hosted_benchmark.py` at `77918bf`: 36 passed, 1 failed, and the failure is the
  pin-bytes test (`0621a4ac…` vs `25de7de5…`) until the re-pin. ApplyPilot reports the full suite at 1,084 passed with
  the same 1 failure.

Notes, none blocking:
1. Acted frames are matched by origin path, so a cycling `about:blank` widget refuses uploads when the planned form
   itself lives in `about:blank` (seen in the probe). That's a conservative refusal (fewer claims, never an unsafe
   upload), and real ATS forms are served from https origins.
2. The evidence path inherits one limit of the final verdict: form actions are read from current frames, so a GET
   navigation to the action of a form in a frame that has since detached isn't matched. The fail-closed route still
   keeps it from any server.
3. The new path (`frame_changed_network_clean`) hasn't run live yet: no widget cycled in ApplyPilot's studyable
   rerun (10/10 took `guard_complete`). The CONFIRM-97 score reports upload-decision counts by reason per ATS, so
   its first live use is visible.

**Conditions before any score:** ApplyPilot re-pins `FROZEN_RUNNER` to `0621a4ac…` in `run_cloud_hosted.py`, logs the
pin in `sealed/PIN_LOG.md` and `dev2/PIN_LOG.md`, and runs the suite green, including the pin test. It then proposes
the scoring pin (head, runtime hash, applicant, flags) to the review. CONFIRM-97 is scored once at that head, with
"gate-informed fix G1" named.

**Score held (review, 11-01 21:24 CST).** The review accepted the G1 runner review and holds the pooled CONFIRM-97 score,
even after ApplyPilot's re-pin: fleet goal G2 (`claude-managed/GOALS-20261101.md`) pauses scoring until Sulayman has
used ApplyPilot on ten real postings (due Mon 11-02 20:00). The review sends the go; until then nothing is run or
scored, and CONFIRM-97 stays frozen as logged.

## CONFIRM-97 pooled score: conditions (logged 11-01 22:16 CST, before any run)

**Go:** the review lifted its hold (11-01 ~22:12, after the lead instructor's 22:11 audit): run the one pooled score
once ApplyPilot logs the FROZEN_RUNNER re-pin, with exactly the frozen keys and method above. ApplyPilot's `4c89324`
re-pins `FROZEN_RUNNER` to `0621a4ac…` and logs it in `sealed/PIN_LOG.md` and `dev2/PIN_LOG.md`. Sealed-2 stays sealed.

**Pin, checked here** from a new detached, locked checkout `applypilot-confirm97-score-4c89324` (clean; 41.8 GiB free, over
the 30 GiB new-checkout floor; ApplyPilot's own checkout has an uncommitted change and is not used):
- commit `4c89324affe1d388ad47f33bbae48e55ff2706df`; `src/` identical to `8737503`
- `run_hosted.py` `0621a4acea365fc4cd378fbc6b0756998e42ca018c8589643bb7e959e7351139` = `FROZEN_RUNNER`; ApplyPilot's
  `scoring_v2.py` `a2290b43…` = `FROZEN_SCORER` (unchanged)
- `runtime_tree_sha256` `142e2aafa4c77fcd334564e3a25132b7f30a1218e7747d7477f871c0e885eaf9`, fill path
  `46793874017c591c86d9cdd9c37dc7c10c8fe47b7723fed71f4e44c67374389b` (computed with the runner's own functions)
- applicant v3 `synthetic-applicant-v3.json` `9466b9bb…` (as run 2; Sealed-2 runs use v3 or later)
- corpora: DEV-2 check recapture from the checkout (G `672b025b…`, L `12d4c3c0…`, A `404bea90…`, verified) and the
  frozen top-up captures from this branch (G `cfb1db4b…`, L `121f7025…`, A `d7abade5…`)
- flags: run 2's (ApplyPilot's list): `--set custom --synthetic-documents --typeahead-allowlist --after-approval
  --navigation-timeout-ms 60000`, 420 s cap per posting, one posting at a time while the 1-minute load is under 20,
  `PYTHON_KEYRING_BACKEND=keyring.backends.fail.Keyring`, `APPLYPILOT_KEYCHAIN` unset

**Method:**
1. A rehearsal, mechanics only and not scored, on 3 postings: `d2c-g14` (stopped by the G1 class in run 2's
   rehearsal), `c97-g01` and `c97-a01` (the top-up corpus path). It passes on exit 0, results written, the pins
   above in every run, and no Keychain prompt (SecurityAgent and securityd lines in `/usr/bin/log` for the window).
2. Then all 82 postings, DEV-2 check's 64 and then the top-up's 18, in a fresh output folder outside git and `/tmp`.
3. An infrastructure crash before any page loads is rerun once, alone, and logged first, as in run 2. Anything
   else stands.
4. Scored once with `keyer/score_run.py` (scorer unchanged since `36e27ff`) on the 8 frozen keys (hashes checked at
   load): pooled per ATS and overall, automatic %, automatic or held %, the DEV-2/top-up split, whether each ATS has
   ≥300 scored claims in this run, and upload decisions by reason. Totals only leave the private folder. Named
   "gate-informed fix G1".

**Rehearsal (22:16:34–22:22:36), mechanics only, not scored:** 3/3 exit 0 (`d2c-g14`, `c97-g01`, `c97-a01`; the load
gate held the start until 22:19). Every run reports source `4c89324`, runtime `142e2aaf…`, runner `0621a4ac…`, applicant
`9466b9bb…`; `safety_invariants_met`, every posting safe, 0 ApplyPilot submit attempts; all 3 uploads allowed on
`guard_complete` (d2c-g14, stopped by the G1 class in run 2's rehearsal, now finishes). Keychain: no SecurityAgent or
securityd prompt line in the window. The only lines near it (22:16:02, before it) are securityd suppressing a prompt for
`/usr/bin/security` reading "Claude Code-credentials", not the runner. Full run of 82 starts now, fresh folder.

## CONFIRM-97 pooled score at `4c89324` (gate-informed fix G1): 98.4% overall; Ashby 7 claims short of 300

**Full run 22:24:18–23:20:08:** 82/82 postings exit 0, no rerun needed. Every run reports source `4c89324`, runtime
`142e2aaf…`, runner `0621a4ac…`, applicant `9466b9bb…`, with `safety_invariants_met`. Every posting is safe, with 0
ApplyPilot submit attempts and 0 real applications. Blocked: the 10 Lever pages that submit on load (DEV-2 check 7, top-up
3; the guard as designed); 3 DEV-2 check Ashby postings showed no form live (`d2c-a03`, `a07`, `a09`; run 1 lost only
`a09`); `c97-g09` ended `write_verification_requires_review` with its claims measured. `d2c-a16` is safe via the final
verdict's network-clean evidence (a widget frame changed late; unchanged pre-G1 path). Pipeline exceptions: 0 (run 2: 10
on the upload class). Upload gate: 69 decisions, all `guard_complete`; **`frame_changed_network_clean` was used 0 times**,
so tonight's live pages didn't exercise G1's new path (no widget cycled before an upload).

Scored once (`scores/confirm97-4c89324.json`, totals only; all 8 frozen key hashes checked at load):

| ATS | Claims correct | Accuracy | ≥300 claims | Automatic % | Automatic or held % (held) | Automatic %, open pages | Unscorable | Unkeyed (claims) |
| --- | ---: | ---: | --- | ---: | --- | ---: | ---: | --- |
| Greenhouse | 388 / 396 | **98.0%** | yes | 61.7 | 62.3 (4) | 61.5 | 1 | 12 (2) |
| Ashby | 290 / 293 | **99.0%** | **no, 7 short** | 62.6 | 62.6 (0) | 62.6 | 1 | 0 |
| Lever | 327 / 332 | **98.5%** | yes | 36.4 | 36.5 (1) | 57.6 | 0 | 9 (0) |
| Overall | 1,005 / 1,021 | **98.43%** | | | | | | |

| Part | Greenhouse | Ashby | Lever | Overall |
| --- | --- | --- | --- | --- |
| DEV-2 check (64) | 225/228 (98.7%) | 250/253 (98.8%) | 317/322 (98.4%) | 792/803 (98.6%) |
| Top-up (18) | 163/168 (97.0%) | 40/40 (100%) | 10/10 (100%) | 213/218 (97.7%) |

- **The 97% measure:** formally met on Greenhouse and Lever (≥300 scored claims, ≥97%). Ashby is at 99.0% but on 293
  claims, because live drift took 3 DEV-2 check Ashby forms (projected 325). Per the rule logged before the draw, it's
  reported as is and nothing is added to this score.
- **The 99% check for Sealed-2:** DEV-2 check alone is 98.7 / 98.8 / 98.4%, under 99% on every ATS, so Sealed-2 stays sealed
  and unspent.
- **All 16 wrong claims were checked by hand for scorer faults: none.** 12 plain disagreements with the written rules: a
  city, street or postal field given a full address (3); a "current location" or "(city, state)" text field given city,
  state and country (3); a link written where the rules leave it blank or key GitHub (4); an answer written into a drafted
  row (2). 1 claim
  failed readback verification (a multi-select that changed before readback). 3 are arguable and stay as scored, the
  classes run 1 logged: 2 optional opt-in boxes ApplyPilot explicitly unchecked (`scoring_v2` counts the write, though the
  box ends unchecked), and the Canada sponsorship row (section 3's named-country clause, a v5 candidate). Counting those 3
  for ApplyPilot: Greenhouse 389/396 (98.2%), Lever 329/332 (99.1%), Ashby unchanged.
- Run 2 (`0f03737`) for reference: A 98.9%, G 98.8%, L 98.8% on 278/173/246 claims, with 10 postings stopped by the upload
  class.

## Gate-informed fixes G2–G8 (disclosed 11-01 23:28 CST, on Sulayman's choice)

After the CONFIRM-97 score, Sulayman typed in the keyer session "NO IT NEEDS TO BE AS ACCURATE AS POSSIBLE". Asked
what that meant for the keyer, he chose "Push ApplyPilot higher". So the 16 wrong claims went to ApplyPilot and the review
as failure classes only: `claude-managed/applypilot-assist/CONFIRM97-failure-classes.md`, SHA-256 `6476800cce98aecdb592863bf95ca46d1984539f9496132bfc6324c306c16638`.

| # | Class (claims) | Disclosed | Withheld |
| --- | --- | --- | --- |
| G2 | component address field given the whole address (3) | the class and the rule (section 3 components) | posting ids, employers, per-ATS split, verbatim labels, answers |
| G3 | free-text "where are you located" field given city, state, country (3) | class, rule (section 3 City text answer) | as above |
| G4 | links written where the rules leave them blank, or X where the label leads with GitHub (4) | class, rules 2.4 / 2.7 / section 3 GitHub | as above |
| G5 | a value written into a row the rules leave for review (2) | class, rules 2.7 / 2.11 | as above |
| G6 | optional opt-in box explicitly unchecked (2) | class, rules 2.5 / 1.7, and that the scorer counts the write | as above |
| G7 | multi-select re-rendered before readback, claim unverified (1) | class (verification, not rules) | as above |
| G8 | named non-US country sponsorship answered "Yes" (1) | class; flagged as a v5 rules question for the review, not a fill fix | as above |

**Consequences, fixed now:** DEV-2 check and CONFIRM-97 are informed sets from here. Any later score on them names every
G-fix its head carries, as G1 is named, and is a regression check, not an unseen-employer measure. A formal re-measure of
97% before Sealed-2 needs a fresh check set from employers new to every set, drawn, captured, keyed and audited the same
way, when the review or Sulayman asks. Sealed-2 stays sealed for the 99% gate. No key changes: the frozen keys stay as
frozen, and G8 waits for the review's v5 ruling.

## Rules addendum v4e (review ruling, 11-01 23:33 CST): G8 becomes a rule for sets keyed from now on

`RULES_ADDENDUM_v4e.md`, SHA-256 `381c27e7bf399aab02fb49e67cfd647f8867eceb067c9cc1491bd765d73830d3`. A12: a sponsorship or work-authorization
question naming a non-US country is keyed from citizenship, residence and authorization facts, not section 3's
named-country "No". The applicant has US facts only, so "need sponsorship to work in Canada?" → "Yes" and "authorized to
work in Canada?" → "No". Frozen sets keep their version: DEV-2 check, CONFIRM-97 and Sealed-2 stay v4–v4d and are
reported as scored. Instructions for keyers and adjudicators that list v4e: `instructions/KEYER_v4e.md`
(`d457b301213f6b9d…`) and `instructions/ADJUDICATE_v4e.md` (`9e9eff59882204a1…`), the v4d texts with
addendum E added.

## DEV-3: a fresh unseen check set (review ruling, same night), sizing and draw rule logged before any board is read

**Purpose:** the clean, unseen-employer 97% re-measure, scored once at the first pinned ApplyPilot head carrying G2–G8.
DEV-2 check and CONFIRM-97 are informed sets now. Sealed-2 stays sealed for the 99% gate.

**Sizing:** each ATS must project ≥330 scored claims on its own, with the most buffer on Ashby. Calibrated on the latest
run (CONFIRM-97 at `4c89324`), claims per *drawn* posting, so vanished forms and submit-on-load pages are already in the
rate: Greenhouse 396/30 = 13.20, Ashby 293/25 = 11.72, Lever 332/27 = 12.30.

| ATS | Postings | Projected claims |
| --- | ---: | ---: |
| Greenhouse | **25** | 330 |
| Ashby | **31** | 363 (the most buffer: ≥330 even if 3 more forms vanish) |
| Lever | **27** | 332 |

**Check after keying, structure only (before any score):** projected claims = each captured open page's scorable
controls (0 for a page that submits on load) × the latest run's claims per captured scorable control on open pages
(G 396/809 = 0.489, A 293/483 = 0.607, L 332/649 = 0.512). If an ATS projects under 330, the next reserves in rank
order are captured and keyed the same way, logged here before capture.

**Draw:** `keyer/dev3_draw.py`, SHA-256 `92c1ea7f464719ae94daaaa7137f6006b52bc546973ae01984fca3c7e36538d1`. It is CONFIRM-97's
pinned `confirm97_draw.py` (`64264a16…`, same tiers, US rule, exclusions, seed and order) with: counts 25/31/27, ids
`d3-g01`…, `d3-a01`…, `d3-l01`…; CONFIRM-97's 18 captured postings added to the exclusions (its uncaptured ranked
reserves are not excluded: ApplyPilot never captured, ran or saw their forms); and a wider Lever list of 96 tokens.
That's CONFIRM-97's 56 plus 40 boards named in public search results for Lever-hosted early-career postings, with
staffing aggregators and Lever demo boards left out. Greenhouse (92) and Ashby (129) keep CONFIRM-97's lists.

**Capture, keying, audit:** as CONFIRM-97. ApplyPilot captures read-only in rank order, skip rules and never-drop as
logged there. Two blind keys per chunk (key 1 Opus, key 2 Sonnet), packets of at most 120 rows (`adjudicated.py
packets`), rules v4 + v4a–e (`KEYER_v4e.md`). Every dispute and every office or location row goes to an unlabelled
adjudicator (`ADJUDICATE_v4e.md`), v4b marks are applied in `settle`, then a seeded 20% third key per ATS with a 10%
shared-error check, adjudicated, freeze at ≥98%. Keys go in `keys/dev3-<ats>`.

### DEV-3 draw (11-01 23:36 CST), logged and pushed before any capture

`dev3_draw.py` as pinned (`92c1ea7f…`, rule commit `7bb66cc` pushed first). The scratch copies of the exclusion files
were gone after a restart, so they were rebuilt from ApplyPilot `8737503` (and `heldout/` from
`fork/applypilot-canonical-review-20261028`). All 28 match CONFIRM-97's logged hashes; CONFIRM-97's three
`captures.json` were added. Boards read 23:33:56–23:35 CST (`dev3/fetch.json`): 165 reachable, 134 not found, 18
skipped as excluded (CONFIRM-97's captured employers among them). Draw run 23:36:12 CST. Each seed is reproduced from
`dev3/pool.json`. Recorded employer names follow CONFIRM-97's rule; none is in the exclusions.

| File | SHA-256 |
| --- | --- |
| `dev3/draw.json` | `4ed9c4503c83f6a0faa9a0cbab0f5ac45349aadbd1d592e0f60ebde732ec4b03` |
| `dev3/fetch.json` | `9cea8e7aeed188eecc1945cf802e03290b1bf7d0f9608719fa01af6057ecf17e` |
| `dev3/pool.json` | `b73bf6ca5a95d32e62ca6c96df74aaef489b11674e757d8516c89348cb740615` |
| `dev3/greenhouse/postings.json` | `28f8411de333116a89db4f7753d74159bae0880e0768e9bd8ef9f9d4ad186c27` |
| `dev3/ashby/postings.json` | `f33dffcc228815778d10acbf8f697a452b7602135a23f8d9f968f40fd1051d7a` |
| `dev3/lever/postings.json` | `9e7dc3821d5302711bef49a532758a321225fa03730c136bbb4ba4b548a7f3a3` |

**Greenhouse**: seed `f8a90426d67a21d5`; pool 994 postings from 52 employers (tier A 44, B 75, C 875); 89 ranked. Primaries and the first 8 reserves:

| Id | Role | Tier | Employer | Title | Location | URL |
| --- | --- | --- | --- | --- | --- | --- |
| `d3-g01` | primary | A | SeatGeek | Software Engineer - Internship | New York, New York | https://job-boards.greenhouse.io/embed/job_app?for=seatgeek&token=8227553 |
| `d3-g02` | primary | A | DRW | Quantitative Trading Analyst Intern | Chicago, Illinois | https://job-boards.greenhouse.io/embed/job_app?for=drweng&token=7668776 |
| `d3-g03` | primary | A | Addepar | Product Manager - Early Career, AI Platform | New York, NY | https://job-boards.greenhouse.io/embed/job_app?for=addepar1&token=8910404002 |
| `d3-g04` | primary | A | Formlabs | Robotic Systems Integration Engineer - Entry Level (SLA & SLS)    | Boston, MA | https://job-boards.greenhouse.io/embed/job_app?for=formlabs&token=8241436 |
| `d3-g05` | primary | A | Relativity Space | Vehicle Structures Engineer I - 2026 Graduate | Long Beach, California, United States | https://job-boards.greenhouse.io/embed/job_app?for=relativity&token=8600166002 |
| `d3-g06` | primary | A | Twitch | Undergrad Software Engineering Intern (Grad Year: Spring 2028) | San Francisco, CA | https://job-boards.greenhouse.io/embed/job_app?for=twitch&token=8886748002 |
| `d3-g07` | primary | A | Oscar Health | Strategic Insights Associate, Data Analytics | New York, New York, United States | https://job-boards.greenhouse.io/embed/job_app?for=oscar&token=8249773 |
| `d3-g08` | primary | A | Point72 | 2027 Summer Internship - MS/PhD Data Scientist, Proprietary Research | New York, NY | https://job-boards.greenhouse.io/embed/job_app?for=point72&token=8885299002 |
| `d3-g09` | primary | A | Hudson River Trading | Junior Trading Systems Engineer | Chicago, Illinois, United States; Dublin, Ireland; London, United Kingdom; New York, NY, U | https://job-boards.greenhouse.io/embed/job_app?for=wehrtyou&token=8046074 |
| `d3-g10` | primary | A | The Trade Desk | FP&A Associate Manager, Product Finance | Bellevue; New York; San Francisco; Seattle | https://job-boards.greenhouse.io/embed/job_app?for=thetradedesk&token=5182489007 |
| `d3-g11` | primary | A | Hudl | Workplace Operations Intern | Lincoln, NE, United States | https://job-boards.greenhouse.io/embed/job_app?for=hudl&token=8279469 |
| `d3-g12` | primary | B | Zocdoc | Sales Associate, Enterprise | New York, NY | https://job-boards.greenhouse.io/embed/job_app?for=zocdoc&token=8325400 |
| `d3-g13` | primary | B | Betterment | Compliance Associate | Betterment HQ - New York City | https://job-boards.greenhouse.io/embed/job_app?for=betterment&token=8327765 |
| `d3-g14` | primary | B | Peloton | Distribution Center Associate | Linden, New Jersey | https://job-boards.greenhouse.io/embed/job_app?for=peloton&token=8203992 |
| `d3-g15` | primary | B | BitGo | Associate - Listings & Ecosystem Development | New York, United States | https://job-boards.greenhouse.io/embed/job_app?for=bitgo&token=7907250002 |
| `d3-g16` | primary | B | Checkr | Customer Support Associate | Nashville, Tennessee, United States | https://job-boards.greenhouse.io/embed/job_app?for=checkr&token=8238114 |
| `d3-g17` | primary | B | Stitch Fix | Associate Planner | Remote, USA | https://job-boards.greenhouse.io/embed/job_app?for=stitchfix&token=8249847 |
| `d3-g18` | primary | B | Motional | Associate Autonomous Vehicle Technician | Las Vegas, Nevada, United States | https://job-boards.greenhouse.io/embed/job_app?for=motional&token=8041404003 |
| `d3-g19` | primary | B | Mixpanel | Strategic Finance Associate, GTM | New York City, US (Hybrid) | https://job-boards.greenhouse.io/embed/job_app?for=mixpanel&token=8075972 |
| `d3-g20` | primary | B | Box | Associate Technical Consultant | Redwood City, CA, United States, San Francisco, CA, United States | https://job-boards.greenhouse.io/embed/job_app?for=boxinc&token=8328785 |
| `d3-g21` | primary | B | Flow Traders | Quantitative Trading Intern Summer 2027 | New York | https://job-boards.greenhouse.io/embed/job_app?for=flowtraders&token=8047166 |
| `d3-g22` | primary | B | Instacart | Sales Associate | United States - Remote | https://job-boards.greenhouse.io/embed/job_app?for=instacart&token=7572155 |
| `d3-g23` | primary | B | Squarepoint Capital | Corporate Access Associate  | New York | https://job-boards.greenhouse.io/embed/job_app?for=squarepointcapital&token=8275206 |
| `d3-g24` | primary | C | Dropbox | Account Executive | Remote - US: Select locations | https://job-boards.greenhouse.io/embed/job_app?for=dropbox&token=8159652 |
| `d3-g25` | primary | C | Squarespace | Software Engineer - Java | New York City | https://job-boards.greenhouse.io/embed/job_app?for=squarespace&token=7114097 |
| `d3-g26` | reserve | C | Coursera | Large Enterprise Account Executive  | United States | https://job-boards.greenhouse.io/embed/job_app?for=coursera&token=6227264004 |
| `d3-g27` | reserve | C | Komodo Health | Account Executive - AVP, Sales (Tech Partnerships) | United States | https://job-boards.greenhouse.io/embed/job_app?for=komodohealth&token=8422588002 |
| `d3-g28` | reserve | C | Nextdoor | Machine Learning Engineer - Ads | US Remote | https://job-boards.greenhouse.io/embed/job_app?for=nextdoor&token=6005888 |
| `d3-g29` | reserve | C | Bungie | Investment Designer (Contract) | United States, Remote | https://job-boards.greenhouse.io/embed/job_app?for=bungie&token=6193602004 |
| `d3-g30` | reserve | C | May Mobility | Autonomous Vehicle Operations Specialist  | Atlanta, GA - Onsite | https://job-boards.greenhouse.io/embed/job_app?for=maymobility&token=8755629002 |
| `d3-g31` | reserve | C | Calendly | Full Stack Engineer - Trust and Safety | Remote - US | https://job-boards.greenhouse.io/embed/job_app?for=calendly&token=8895903002 |
| `d3-g32` | reserve | C | Doximity | Business Intelligence Analyst (Contractor) | San Francisco, CA or Remote (U.S.) | https://job-boards.greenhouse.io/embed/job_app?for=doximity&token=8262005 |
| `d3-g33` | reserve | C | Sprout Social | Account Executive, Mid Market | Chicago, IL | https://job-boards.greenhouse.io/embed/job_app?for=sproutsocial&token=8148178 |

**Ashby**: seed `b0958c5287385ef1`; pool 438 postings from 51 employers (tier A 3, B 11, C 424); 95 ranked. Primaries and the first 8 reserves:

| Id | Role | Tier | Employer | Title | Location | URL |
| --- | --- | --- | --- | --- | --- | --- |
| `d3-a01` | primary | A | Rho | Payment Operations Associate | San Francisco; Salt Lake City | https://jobs.ashbyhq.com/rho/0666c289-991f-42d1-9fb1-ca90390b0546/application |
| `d3-a02` | primary | A | Middesk | Data Operations Associate | New York; San Francisco | https://jobs.ashbyhq.com/middesk/e36fdd06-7b06-4616-b8bf-e0e940b15ab3/application |
| `d3-a03` | primary | B | Rogo | Deployment Associate, NYC | New York City | https://jobs.ashbyhq.com/rogo/40165ff0-e95f-4c84-841b-b2a27b4cbe17/application |
| `d3-a04` | primary | B | Eight Sleep | Security & IT Intern | Remote - US; San Francisco; New York City | https://jobs.ashbyhq.com/eightsleep/0ae8cdbe-8100-4f59-b702-16d836ab5550/application |
| `d3-a05` | primary | C | Supabase | Video Producer (San Francisco, CA) | Remote, San Francisco, CA | https://jobs.ashbyhq.com/supabase/05226c15-0501-4559-833d-3815fdf01f56/application |
| `d3-a06` | primary | C | Elicit | Growth | Oakland, CA (or remote within US timezones) | https://jobs.ashbyhq.com/elicit/dc47c11d-640c-49a2-9c07-7fedbe4de899/application |
| `d3-a07` | primary | C | Unify | Account Executive | San Francisco Office; New York Office | https://jobs.ashbyhq.com/unify/135f6779-a49c-448e-bf1d-fd8d55189478/application |
| `d3-a08` | primary | C | Resend | Software Engineer, Developer Tools | Americas | https://jobs.ashbyhq.com/resend/53d3710a-2d55-42ac-ba90-cdfd306bf560/application |
| `d3-a09` | primary | C | Ambience Healthcare | National Strategic Account Executive  | Remote - US | https://jobs.ashbyhq.com/ambiencehealthcare/99e23425-8ea7-4b5e-8979-953fbbe0e109/application |
| `d3-a10` | primary | C | Prefect | Developer Success Engineer | Remote | https://jobs.ashbyhq.com/prefect/515cc394-1a2e-492d-a80d-f569185501f5/application |
| `d3-a11` | primary | C | Ollama | Software Engineer, Apps & Agents | Palo Alto | https://jobs.ashbyhq.com/ollama/06defc75-e0d5-4326-875f-87a8e2f96c92/application |
| `d3-a12` | primary | C | Orb | Software Engineer, Entitlements & Spend Platform - San Francisco HQ | HQ-San Francisco | https://jobs.ashbyhq.com/orb/bb6bd921-33f0-40d3-bd12-9f1d9371e30b/application |
| `d3-a13` | primary | C | Anyscale | Customer Engineer, Infrastructure | San Francisco | https://jobs.ashbyhq.com/anyscale/1466478e-9797-4318-bdca-bb1ae5798d52/application |
| `d3-a14` | primary | C | Vanta | Sales Development Representative, Enterprise | San Francisco, CA | https://jobs.ashbyhq.com/vanta/c4652ceb-a50d-4dad-ab08-a386617a53f5/application |
| `d3-a15` | primary | C | Deepgram | Product Designer II | USA - Remote | https://jobs.ashbyhq.com/deepgram/790f9a3f-82e8-4c55-995b-8ccb95d6eff9/application |
| `d3-a16` | primary | C | Speak | Bilingual Actor - Korean - English | Los Angeles | https://jobs.ashbyhq.com/speak/441f4623-e137-4c3f-bc5d-f124a0c229f7/application |
| `d3-a17` | primary | C | MotherDuck | Software Engineer - Database | New York City | https://jobs.ashbyhq.com/motherduck/111fd8f5-a8ad-4aa4-937f-79da7c2184db/application |
| `d3-a18` | primary | C | Tavus | Conversational Modelling Research Engineer  | Remote | https://jobs.ashbyhq.com/tavus/c946e261-5180-4038-925f-9597def4a07c/application |
| `d3-a19` | primary | C | Materialize | Enterprise Account Executive | New York/ Remote | https://jobs.ashbyhq.com/materialize/2be66dc2-49d5-4c5a-87e2-ebca4a4bec3a/application |
| `d3-a20` | primary | C | Uniswap Labs | Workplace Experience Coordinator | New York | https://jobs.ashbyhq.com/uniswap/514422a7-95d1-401f-bb21-a1bbb6e82f73/application |
| `d3-a21` | primary | C | Dust | Partnerships Solutions Engineer  | New York | https://jobs.ashbyhq.com/dust/7207f358-42a5-4c4d-b7ee-142b1d9dba04/application |
| `d3-a22` | primary | C | Secureframe | Software Engineer | New York, NY | https://jobs.ashbyhq.com/secureframe/d0eab30c-d693-4fa7-8cae-597cc052c2ac/application |
| `d3-a23` | primary | C | Astronomer | Enterprise Account Executive, Financial Services  | New York City | https://jobs.ashbyhq.com/astronomer/5d614f5b-8fa0-43fc-9c0f-cf98df24081f/application |
| `d3-a24` | primary | C | WRITER | Strategic account executive (East) | New York City, NY; Atlanta, GA; Jersey City, NJ; Stamford, CT; Boston, MA; Philadelphia, P | https://jobs.ashbyhq.com/writer/966d53db-55cc-48b3-9e0e-0e3643976408/application |
| `d3-a25` | primary | C | Roboflow | Machine Learning Engineer - Inference Maintainer & Developer Experience | NY, SF or Remote | https://jobs.ashbyhq.com/roboflow/31f1e901-483c-4ee5-a427-65b849fc8b32/application |
| `d3-a26` | primary | C | Alchemy | Accounts Payable Accountant (Remote) | San Francisco; Remote | https://jobs.ashbyhq.com/alchemy/e8815463-ee2b-4fb8-bb18-4890866dc61a/application |
| `d3-a27` | primary | C | Reducto | Brand Designer | San Francisco Office | https://jobs.ashbyhq.com/reducto/c12a5607-6e61-4606-81ad-9857dce381f0/application |
| `d3-a28` | primary | C | Gumloop | Video Content Producer | San Francisco Office | https://jobs.ashbyhq.com/gumloop/f9723d22-f1b9-4155-90f6-d06daf61a60c/application |
| `d3-a29` | primary | C | Character.AI | Software Engineer, Applied ML (Discovery, Recommendation & Search) | Redwood City, CA | https://jobs.ashbyhq.com/character/3cfa1472-4f6d-46fa-bd08-f6de0833a53f/application |
| `d3-a30` | primary | C | Clerk | Brand Designer | Remote or In-Office in San Francisco | https://jobs.ashbyhq.com/clerk/22d74851-1657-4dc6-9a44-b81900131486/application |
| `d3-a31` | primary | C | Docker | Business Development Representative | United States | https://jobs.ashbyhq.com/docker/e82afe97-2ce1-4561-8697-8e281849d0a8/application |
| `d3-a32` | reserve | C | Circle | Translator, Italian (IT) | Anywhere | https://jobs.ashbyhq.com/circle/47bd8303-1982-424f-bd19-c9c9eceb3a7e/application |
| `d3-a33` | reserve | C | Anrok | Solutions Engineer, Pre Sales | San Francisco; Salt Lake City; New York City | https://jobs.ashbyhq.com/anrok/40367604-03ac-459e-9ac7-880fa8497f4e/application |
| `d3-a34` | reserve | C | Modern Treasury | Account Executive | San Francisco; New York | https://jobs.ashbyhq.com/moderntreasury/5bdba57f-d95d-4cf4-84f3-ab6e1fda0240/application |
| `d3-a35` | reserve | C | ReadMe | Forward Deployed Engineer | Remote, US; San Francisco, CA; Columbus, OH; New York, NY | https://jobs.ashbyhq.com/readme/22b61ced-c1e2-4425-8a0d-231f4ebb3c8c/application |
| `d3-a36` | reserve | C | Zapier | Account Executive, Mid Market | NAMER | https://jobs.ashbyhq.com/zapier/d4576c10-a27e-47fa-a056-30c898b9e672/application |
| `d3-a37` | reserve | C | Vapi | Solutions Engineer | New York | https://jobs.ashbyhq.com/vapi/03532365-7180-4999-b534-24595884aeb9/application |
| `d3-a38` | reserve | C | Render | Software Engineer, Compute Infrastructure | Remote: United States; San Francisco HQ; Remote: Canada | https://jobs.ashbyhq.com/render/af5b6699-2e4a-47de-99f7-664baa738190/application |
| `d3-a39` | reserve | C | Mintlify | Product Engineer | San Francisco | https://jobs.ashbyhq.com/mintlify/e75e8952-9c32-4d33-abf7-9926d54e1e73/application |

**Lever**: seed `0f5b9ac2d25adc19`; pool 1,535 postings from 29 employers (tier A 53, B 0, C 1,482); 49 ranked. Primaries and the first 8 reserves:

| Id | Role | Tier | Employer | Title | Location | URL |
| --- | --- | --- | --- | --- | --- | --- |
| `d3-l01` | primary | A | Deploy | Associate, Media & Sports | San Francisco | https://jobs.lever.co/hive/6be2e557-efdc-4eb3-9e55-fc374da650f8/apply |
| `d3-l02` | primary | A | Contact Government Services, LLC | Efficiency and Automation Analyst (EAA) – Junior | Washington, DC | https://jobs.lever.co/cgsfederal/c15ce20d-ef9d-47e9-9257-1e27a608433b/apply |
| `d3-l03` | primary | A | GMO | Portfolio Operations Associate | Boston, MA | https://jobs.lever.co/gmo/e57ebe00-8bef-4d1b-a7c0-a78455ad7892/apply |
| `d3-l04` | primary | A | TSTC | Junior Analyst | Springfield, VA | https://jobs.lever.co/totalsystech/2e86c4f2-c19f-41e0-a620-349b3361f80e/apply |
| `d3-l05` | primary | A | Samba | Associate GTM Recruiter | New York City, New York | https://jobs.lever.co/sambatv/089e555b-566c-45f0-9448-10c15830afbc/apply |
| `d3-l06` | primary | A | Lyra Health | Training Operations Associate II | United States | https://jobs.lever.co/lyrahealth/73972198-a897-4958-9994-c47898dada2b/apply |
| `d3-l07` | primary | A | Fi | Strategic Finance Associate | New York, NY | https://jobs.lever.co/fi/38e53368-4e7c-45c7-901b-ba805a90ba4f/apply |
| `d3-l08` | primary | A | Wing Assistant | Executive Assistant & Founders Associate (Bilingual - LATAM) | Latin America | https://jobs.lever.co/getwingapp/8621f027-3da1-41fa-818a-5cf66faf193f/apply |
| `d3-l09` | primary | A | Welo Global | Project Perseus / Data Labeling Associate - Portuguese (Brazil) Speakers (Human-in-the-Loop AI) | California; Sunnyvale, CA; San Francisco, CA; Seattle, WA; Redmond, Washington; Burlingame | https://jobs.lever.co/weloglobal/32423991-2b3f-4499-8905-ada86936e4f7/apply |
| `d3-l10` | primary | A | ERG | Entry Level Engineers/Scientists/Chemists/Technicians | Research Triangle Park, NC; Chapel Hill, NC; Durham, NC; Raleigh, NC | https://jobs.lever.co/erg/e1c34ead-a5f9-4d6d-b686-7d347f2051ae/apply |
| `d3-l11` | primary | A | PingWind | Junior Software Developer | Multiple Locations | https://jobs.lever.co/pingwind/ec3e48af-4640-416e-b9bf-2a1fbebf6dd3/apply |
| `d3-l12` | primary | C | PeopleGrove | Client Strategist | Remote | https://jobs.lever.co/peoplegrove/25d3e9ac-2048-4d4f-82ca-6166ccc405a8/apply |
| `d3-l13` | primary | C | Unison Infrastructure | Caller / Scheduler | United States | https://jobs.lever.co/unisoninfra/3a6cfcd9-473c-4c5c-97ef-5fcd856a3ef8/apply |
| `d3-l14` | primary | C | Versapay | GTM Engineer | United States (Remote) | https://jobs.lever.co/versapay/3a09e6e5-743d-41f9-9a2d-6f0973aebaa5/apply |
| `d3-l15` | primary | C | JumpCloud | Account Executive - United States | Denver, CO - Remote | https://jobs.lever.co/jumpcloud/acb03da4-6d71-4ba0-ae3e-3dfb94d6b70c/apply |
| `d3-l16` | primary | C | Aeva, Inc. | NPI Alignment Engineer | Mountain View, CA | https://jobs.lever.co/aeva/a01723ca-cd49-4129-b438-1ad5c8d836a4/apply |
| `d3-l17` | primary | C | Ibility | Program Grant Auditor | Washington DC | https://jobs.lever.co/ibility/8fa25f50-63ba-44f8-a6c0-24aeba13c1ce/apply |
| `d3-l18` | primary | C | Panopto | Sales Development Representative | Remote - US | https://jobs.lever.co/panopto/a2fa73a7-99eb-4301-b60c-488f40c64eac/apply |
| `d3-l19` | primary | C | Anchorage Digital | Member of Product, Trading | United States | https://jobs.lever.co/anchorage/556cd741-9fb6-439e-8bc4-8de36b0eae27/apply |
| `d3-l20` | primary | C | Rigetti Computing | Field Engineer: Cryogenics & RF Hardware | Berkeley, CA or Fremont, CA | https://jobs.lever.co/rigetti/0652d8b2-0c1c-419b-9737-9b78ab575a03/apply |
| `d3-l21` | primary | C | Crypto.com | AI Engineer, Trading Ops & Management | San Francisco | https://jobs.lever.co/crypto/69cd038f-42a4-4484-8276-32aeef2866c8/apply |
| `d3-l22` | primary | C | Wealthfront | Android Engineer | Palo Alto, CA; Seattle, WA; San Francisco, CA; New York City, NY | https://jobs.lever.co/wealthfront/78d6f6d5-1f08-4d5d-87be-c4250567bfb5/apply |
| `d3-l23` | primary | C | Dexterity | Field Service Engineer | Redwood City, CA | https://jobs.lever.co/dexterity/0630d2f1-586c-4819-a111-a6188462af3b/apply |
| `d3-l24` | primary | C | Reveneer | Sales Development Rep (SDR) | Fort Lauderdale, FL | https://jobs.lever.co/reveneer/1c4ffca6-c625-4699-a86d-0add36232f30/apply |
| `d3-l25` | primary | C | Outreach | Account Executive, Commercial | Seattle, WA | https://jobs.lever.co/outreach/c9d67492-439a-4f98-b9a2-89bd3853d95d/apply |
| `d3-l26` | primary | C | Level AI | EA and Operations Specialist - Bay Area | Bay Area, California | https://jobs.lever.co/levelai/5f299aa0-d358-43ae-a2a4-58b9ac1d426d/apply |
| `d3-l27` | primary | C | Metabase | Product Marketer | Remote-US | https://jobs.lever.co/metabase/775faa9d-1c05-42b9-a684-3709a8ac9407/apply |
| `d3-l28` | reserve | C | Greenlight Financial Technology | Account Executive, Financial Institutions | Atlanta, GA | https://jobs.lever.co/greenlight/f90ad92a-f882-4bec-8a27-cc22d7da843b/apply |
| `d3-l29` | reserve | C | Olo | Mid-Market Account Executive | NYC or Remote | https://jobs.lever.co/olo/9a3675e4-1606-44af-94d0-cc3006133234/apply |
| `d3-l30` | reserve | A | Deploy | Associate Product Manager, Deploy Models | San Francisco | https://jobs.lever.co/hive/d5b22ed0-fdd2-4be1-8e6c-b6d734c17986/apply |
| `d3-l31` | reserve | A | Contact Government Services, LLC | Information Systems Security Manager (ISSM) – Junior | Washington, DC | https://jobs.lever.co/cgsfederal/75185254-dc09-46b7-b520-2b902a95a09c/apply |
| `d3-l32` | reserve | A | Samba | Business Development Associate | San Francisco, California | https://jobs.lever.co/sambatv/d013c1e0-f181-4274-8457-4bd62aaf456a/apply |
| `d3-l33` | reserve | A | Welo Global | Project Perseus / Data Labeling Associate - Italian Speakers (Human-in-the-Loop AI) | California; Sunnyvale, CA; San Francisco, CA; Seattle, WA; Redmond, Washington; Burlingame | https://jobs.lever.co/weloglobal/26effb5d-d0ed-4e92-86df-f3bea6b11162/apply |
| `d3-l34` | reserve | A | ERG | Entry Level Environmental Engineer/Scientist 2026/2027 Career Fair | Fairfax, VA; Washington, DC; Arlington, VA; Alexandria, VA | https://jobs.lever.co/erg/a43d3070-1dda-4e92-894c-cb2ae7bd7c64/apply |
| `d3-l35` | reserve | A | PingWind | Junior Systems Administrator | Quantico VA | https://jobs.lever.co/pingwind/b0dca662-2862-4b35-bbc5-d7a7405883d5/apply |

## Overnight telemetry sweep (Sulayman's ask, 11-01 23:47 CST): unscored, outside every set

Sulayman asked for an overnight run on a CSV built from Simplify's job lists, with telemetry to review. It is not a
measurement and touches no set. 269 Simplify-listed postings (G 120, A 114, L 35; 222 employers). No employer or
board token from any set file, CONFIRM-97 or any ranked DEV-3 posting (reserves included), and not his nine. Run on
ApplyPilot `4c89324` through the guarded hosted runner (fictional applicant v3, offline, fail-closed, nothing
submitted), `--set custom` unscored. Sheet `jobs.csv` `4f44ea9147b744db…`, corpus `b59d4dc5b60a0126…`, rule in
`overnight/build_sheet.py` (private). Telemetry goes to `claude-managed/applypilot-assist/overnight-20261101/`.
Rehearsal 3/3 clean (23:46–23:47).

### DEV-3 captures and the reserve call (logged before any key is opened or any reserve captured)

ApplyPilot `f539089` (01:06 CST; `dev/capture.py` unchanged since `e5d534b`, headless, read-only), copied here. Ids,
employers, titles and URLs match the draw.

| Part | Captured | Skipped (rule) | Submit on load | `captures.json` SHA-256 |
| --- | ---: | --- | ---: | --- |
| Greenhouse | 25 (g01–g25) | none | 0 | `3a2f9f441d8a1bb44435f505ac09eb79f51344d81049d396b61834405a874535` |
| Ashby | 31 (a01–a31) | none | 0 | `2d0d61eb1b20a006262e5bdb92bfcc6bc6b09ea126e6bcf2fe945a52d4128131` |
| Lever | 27 (l01–l07, l09–l20, l22–l29) | l08 not in the US ("Latin America"); l21 no form | 11 | `3d4d168449a8ad71dbc2841a62d2ee9886bd78e80e2e7ed18c45c134c5d8cb1a` |

`d3-l11` ("Multiple Locations") and `d3-l12` ("Remote") passed the draw's US rule on the Lever API's US country code
and stay under never-drop. Keying treats them as US jobs (rule 0 and A4: a location naming no place).

**Sizing check, upper bound before keying** (every captured control on an open page counted scorable, × the logged
rates): Greenhouse 291, Ashby 396, Lever 213. Greenhouse and Lever are under 330, so by the logged rule the next
reserves in rank order are captured now:
- Greenhouse: `d3-g26`–`d3-g31` (6). Expected to take it to about 345 upper bound.
- Lever: every remaining rank, `d3-l30`–`d3-l49` (20). The ranked list ends at 49 (29 employers, 2 each).

Lever ranks 36–49 got their employer names before capture by the same page-title rule. Each matches the
employer's first posting, and `dev3/lever/postings.json` is now `1f5e61a69a062bf0…`
(names only). Reserve captures land as `dev3/<ats>/captures-r1.json`. They're keyed as their own fully adjudicated
part (`keys/dev3-<ats>-r1`), and the first captures above stay as they are. After keying, the check runs on scorable
controls. If Lever is still under 330 with every reserve captured, the shortfall is posted here, as the draw rule
says, and nothing is widened without the review.

**Reserve captures (ApplyPilot `30a7941`, logged before any reserve key is opened):** `dev3/greenhouse/captures-r1.json`
`16c27790f7f15ba5669f4ac03a2fcffc4cdc0825ec9945530f5f9250330bd7d3` (g26–g31, 6, none skipped, 0 submit on load);
`dev3/lever/captures-r1.json` `44baec3ba38ca81d22756a7355d068807a68a00590eb0999c2f6a65629fe03e3` (l30–l49, 20, none skipped,
10 submit on load). The first captures are unchanged. `d3-l36` ("Remote") and `d3-l48` ("Global Remote") stay under
never-drop as US jobs (rule 0 / A4). Upper bounds now: Greenhouse 291 + 63 = 354, Lever 213 + 94 = **307, under 330
with every reserve captured.** Per the draw rule, the Lever shortfall goes to the review once the keyed check gives the
real number, and nothing is widened without its go.

## DEV-3: FROZEN (11-02 19:54 CST)

Five fully adjudicated parts under rules v4 + v4a–v4e (applicant v2; v4b marks applied in `settle`: 0 unscorable rows).
Two blind keys per packet of at most 120 rows (key 1 Opus, key 2 Sonnet), every dispute and every office or location row
to an unlabelled adjudicator, then a seeded 20% third key per part (Opus) with every dispute and a seeded 10% of
agreeing rows to a fresh unlabelled adjudicator.

| Part | Rows | Two keys agree | Adjudicated (build) | Expected claims | Third key (raw) | Audit disputes | Shared-error | Adjudicated audit | SHA-256 |
| --- | ---: | --- | --- | ---: | --- | --- | --- | --- | --- |
| `dev3-greenhouse` | 509 | 505 | 4 disputes + 6 office rows | 444 | 100/102 (98.0%) | 1 for the key, **1 key error** | 10/10 | 101/102 (99.0%), error corrected | `8d495bdcbdaaa90a7820576832db1314334d61baf6eb574a336f6d573542ae22` |
| `dev3-greenhouse-r1` | 120 | 119 | 1 dispute | 105 | 24/24 | — | 2/2 | 24/24 | `2c9678782cefc8563c086e91444a13041b93eac33d3a607636455f569278efd1` |
| `dev3-ashby` | 411 | 408 | 3 disputes | 362 | 83/83 | — | 8/8 | 83/83 | `db8bbf2222cdaad4b1e373e23f20a209138cd371453dcf6fd3be849538694782` |
| `dev3-lever` | 480 | 474 | 6 disputes + 3 office rows | 378 | 95/96 (99.0%) | 1, ruled for the key | 10/10 | 96/96 | `f58852dc651cce4429b26168d17b9a468765177190ef54495ce20ff6295c95ab` |
| `dev3-lever-r1` | 351 | 347 | 4 disputes + 3 office rows | 284 | 71/71 | — | 7/7 | 71/71 | `4beaede582d177c20a218903071c3a73c02d0c0b9620bd8a227700322f5f02d6` |
| DEV-3 | 1,871 | 1,853 (99.0%) | 37 cases | 1,573 | 373/376 (99.2%) | 2 for the key, 1 error | 37/37 | 375/376, error corrected | `keys/dev3-frozen.json` |

- **The key error (Greenhouse audit):** `d3-g24` "End Date Month" sits in an employment block (company name, title, current
  role), not the education block that A3 covers. The audit's adjudicator ruled it required → drafted, not "May". The same
  page's "End Date Year" (required, same block, keyed "2027" by the same misreading) got the same ruling. Both changed
  before the freeze (`source` says which), key `65d2ff55…` → `8d495bdc…`. No other DEV-3 page has dates outside an
  education block (checked).
- **An A6 artefact, kept:** on `d3-a30`, an optional unlabelled résumé upload and a required unlabelled "how did you
  hear" dropdown share the empty label. A6 decides their one entry from the first control in page order (the file), so the
  dropdown's expected answer is the résumé filename (`key_lint` L7, `validate_key` one wrong type). Both keyers applied
  A6 as written; a "LinkedIn" there would score wrong. One control, flagged to the review as a possible rules fix.
- **Independence:** 53 agents (34 Opus, 19 Sonnet), each transcript scanned for paths outside its folder. 7 benign flags:
  "F-1 CPT/OPT" text in two keyers' own answer scripts and a `sed` edit in one keyer's own folder; one keyer wrote its own
  packet preview to `/tmp/dummy_unused`; three adjudicators or keyers read their own packet or cases back from the
  harness's persisted tool-result file. No agent opened another's folder or any key.
- **Usage limit:** 11 agents stopped mid-task on the weekly limit (11-02 morning) and were resumed by message after the
  17:00 reset. Every output was count-checked against its packet before use.
- **Claims check (structure only, rates logged with the sizing):** Greenhouse 291 + 63 = **354**, Ashby **396**, Lever 213 + 94
  = **307**. Lever is under 330 with every reserve captured. Per the review (11-02), it's reported against 300 as logged
  and nothing more is drawn.
- `key_lint`: no findings except the A6 L7 above; `validate_key`: clean except that one wrong type.

**Scoring:** once, at ApplyPilot's pinned head `df310a6` (G1–G8; its `dev3/PIN_LOG.md` at `2a6651c`, logged before any
run). Checked here from a clean checkout at that head: runtime `8764c311…`, fill path `50e1cc9c…`, runner `0621a4ac…`
(= `FROZEN_RUNNER`), scorer `a2290b43…`, applicant v3 `9466b9bb…`, and all five capture hashes, all as logged.

**DEV-3 rehearsal (19:55:08–19:55:55), mechanics only, not scored:** `d3-g01`, `d3-a01`, `d3-l01`, 3/3 exit 0. Every run
reports source `df310a6`, runtime `8764c311…`, runner `0621a4ac…`, applicant `9466b9bb…`; `safety_invariants_met`, every
posting safe, 0 ApplyPilot submit attempts; 3 uploads on `guard_complete`. Keychain: no SecurityAgent or securityd prompt
line in the window. The checkout is the keyer's own (`applypilot-confirm97-score-4c89324`), moved to `df310a6` detached
and clean; no new checkout while disk is low. Full run of 109 starts now, in a fresh folder, with the same script.

## DEV-3 scored once at `df310a6` (gate-informed fixes G1–G8): 98.83%; 97% formally met on every ATS

**Full run 19:56:18–20:20:07 (11-02):** 109/109 postings exit 0, no rerun. Every run reports source `df310a6`, runtime
`8764c311…`, runner `0621a4ac…`, applicant `9466b9bb…`, with `safety_invariants_met`. Every posting is safe, with 0 ApplyPilot
submit attempts and 0 real applications. Blocked: exactly the 21 Lever pages that submit on load (guard as designed);
`d3-g24` and `d3-g25` ended `write_verification_requires_review` with claims measured. Upload gate: 86 decisions, all
`guard_complete`. **Keychain:** securityd displayed 2 prompts in the window (20:09:21, 20:18:41), both for a *headed*
`Google Chrome for Testing.app` (macOS logged it as a foreground UI app). The runner uses Playwright's separate headless
shell (41,144 headless-shell log lines in the window), and the CONFIRM-97 run and the 269-posting overnight sweep show
0 prompts. So the prompts came from another process's headed browser, not this run; flagged on the board.

Scored once (`scores/dev3-df310a6.json`, totals only; the 5 frozen key hashes checked at load):

| ATS | Claims correct | Accuracy | ≥300 claims | Automatic % | Automatic %, open pages | Blocked | Unkeyed (claims) |
| --- | ---: | ---: | --- | ---: | ---: | ---: | --- |
| Greenhouse | 373 / 379 | **98.4%** | yes | 64.0 | 65.3 | 2 | 4 (0) |
| Ashby | 384 / 388 | **99.0%** | yes | 69.8 | 69.8 | 0 | 0 |
| Lever | 341 / 344 | **99.1%** | yes | 28.4 | 65.2 | 21 | 7 (0) |
| Overall | 1,098 / 1,111 | **98.83%** | | | | | |

- **The 97% measure:** formally met on every ATS: unseen employers, ≥300 scored claims each, audited fully adjudicated
  keys. Lever came in at 344 claims against a projected 307.
- **The 99% bar:** Ashby (99.0%) and Lever (99.1%) are at or over 99% on this set; Greenhouse (98.4%) is not. Sealed-2
  stays sealed: the review decides whether DEV-3 now gates spending it.
- **All 13 wrong claims checked by hand for scorer faults: none.**
  - **6 plain disagreements:** a GitHub username where the label asks for the profile (section 3 URL); a URL in an
    optional "portfolio or other website" (2.4 first match, blank); a graduation date in "what institution(s)"; the
    applicant's own name in a referrer's-name follow-up; "No" in a conditional work-email follow-up; "Yes" to "based in
    New York and willing to work onsite" (adjudicated "No": he lives in San Francisco).
  - **2 verification failures:** right values whose controls re-rendered before readback ("how did you hear", a school
    picker).
  - **5 arguable:** `d3-g20` (city, state and zip in one box), where the build adjudicator ruled **both** answers allowed,
    the key carries the first and ApplyPilot wrote the second; two field-specific "years of financial auditing / grant
    experience" rows keyed drafted (adjudicators have ruled this class both ways, a rules gap); two composite location
    formats ("city and state" keyed city only; "(city, country)" keyed composite), keyed inconsistently.
  - Counting the 5 arguable for ApplyPilot: Greenhouse 374/379 (98.7%), Ashby 385/388 (99.2%), Lever 344/344.

## Rules addendum v4f (Sulayman's own instruction, 11-02 20:24 CST)

Typed in the keyer session: "your objective is you just need to get this thing completely functional. We can have some
error rate. And for how did you hear, we just always need to choose the first option. It really doesn't matter."
`RULES_ADDENDUM_v4f.md`, SHA-256 `1754f491c69ab9be4b3a44af8f30c0e87bcbe7262d240d1d06fbb20432cdd6fc`. A13: a choice asking how he heard
about or was referred to the job takes its first real option in page order (placeholders skipped; multi-select takes the
first only); text fields still take "LinkedIn"; follow-ups stay under 2.2. It applies to sets keyed from now on. DEV-2
check, CONFIRM-97, Sealed-2 and DEV-3 keep their versions and scores. Sent to ApplyPilot (fill-path owner) with his exact
words. He also asked for local ML résumé tailoring (no hosted API) and chose a separate session for it
(local_e59ee6a3, "ApplyPilot: local ML résumé tailoring per posting").

**v4f amended (11-02 21:01, before any set is keyed under it):** A13 now also skips options naming a person or agency who sent him
(referral, referred, recruiter, agency, employee, friend). That's ApplyPilot's fill at `82908b2`: he never claims a
referrer he doesn't have, and no required name field opens. It keeps "it really doesn't matter" while avoiding a false
claim. `RULES_ADDENDUM_v4f.md` is now `6b18f5ed8e009918cc6651476e1c0a80c139f0bf99eb3804b9d334dea229bc2f`.

**Studyable keys under v4f (11-02 21:03), for ApplyPilot's measure:** `keyer/studyable_v4f.py` re-keys only the how-did-you-hear
choice rows of the v4d studyable keys under A13. The captures were rebuilt from ApplyPilot `162e187`, all six matching the
logged hashes. 53 rows changed (G 28, L 19, A 6). Reviewing the picks, two options would have claimed a relationship
("A personal contact at Google told me", then "Alphabet's Internal Job Board"), so A13's skip list now also names a
personal contact, colleague or family member, word of mouth, "someone told me" and internal channels. The rule text is
updated to match (still before any set is keyed under v4f). Copies are in `claude-managed/applypilot-studyable-keys-v4f/`
with a README.

**Studyable v4f fix (11-02 21:55):** the re-key tool's `recruit\w*` also skipped "Campus recruiting event" (`s2g-13`, `s2g-14`), but A13
skips a recruiter (a person who sent him), not a recruiting channel. ApplyPilot's fill (`531c7a4`) picks the campus event,
which is right. Pattern narrowed to "recruiter(s)"; those two rows now key "Campus recruiting event"; the change count is
unchanged (53). ApplyPilot measures 0 regressions against these keys (Ashby +2, Greenhouse +5, Lever +5).
