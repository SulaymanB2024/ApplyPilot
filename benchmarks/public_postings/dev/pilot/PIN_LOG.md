<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# Keying-rules pilot log

The review session approved the pilot at 10-30 09:58. Its terms:
- At least 300 keyed rows per ATS, from the old DEV set (now tuning) and the
  tuning set.
- Each rules version is hashed here before its round.
- Two independent keyers per round, keying from captures and rules only.
- A round passes at 98% or more per ATS, scored by the unchanged comparator
  (`../../audit_keys.py`, SHA-256 `8e0a6bd2…`).
- Rules are iterated only on pilot data. After a pass, the rules version is
  frozen, and any later change voids every key built under an earlier version.

Sealed-1's key (SB1 to SB3) and the old DEV key were both written under the
old prose rules, before rules version 2 existed.

## Data

`captures.json` holds the old DEV set's 28 postings plus the tuning set's 18
Greenhouse, Lever and Ashby postings, captures unchanged: 46 postings.

| ATS | Postings | Rows | Short of 300 |
| --- | ---: | ---: | ---: |
| Greenhouse | 18 | 423 | 0 |
| Lever | 12 | 282 | 18 |
| Ashby | 16 | 254 | 46 |

Old DEV and tuning together hold too few Lever and Ashby rows. Round 1 runs on
all of them. How to top up Lever and Ashby before a passing round counts is
the review session's call.

**Defect in rounds 1 and 2 (my error):** merging the two sets kept only the
old DEV set's `option_sets` table. So 289 option references in the 18 tuning
postings pointed at nothing, and keyers saw no options for those choices. The
tuning postings also carry no recorded location. From round 3, both option
tables are merged (their ids are content hashes, and the 7 shared ids hold
identical lists): 0 of 1,520 references are missing. Rules version 4 makes an
unrecorded location a US job. Rounds 1 and 2 understate the rules' agreement
for this reason.

## Top-up and unfitted check

The review session approved this at 10-30 11:00. Lever and Ashby are topped up
from the retired Sealed-2 parts by a seeded draw, logged here before any round
uses it (`topup.json`). Each draw is a seeded shuffle of benchmark ids, the seed
being the first 16 hex digits of that part's `captures.json` SHA-256, taken in
order until at least 100 rows, more than the shortfall, so the separate number
means something.

- **Lever:** 5 postings, 100 rows (seed `f41fcc1a013e150f`).
- **Ashby:** 10 postings, 105 rows (seed `742eb3010a56ae37`).

These postings enter only the round meant to pass, are reported separately as
rows the rules weren't fitted to, and count as tuning permanently from then on.
Their employers stay excluded from every future set. If the unfitted rows fall
below 98% while the fitted rows pass, the rules are overfit, and that is said
before any rebuild. Greenhouse has no unfitted check yet: its fitted rows
already exceed 300, and the review's go covered Lever and Ashby only.

## Scoring

`pilot_score.py` reports, per ATS, the share of rows (the union of both keys'
row keys) on which the two keys agree under `audit_keys.agrees`. A row only one
key has disagrees.

| File | SHA-256 |
| --- | --- |
| `audit_keys.py` (comparator, unchanged) | `8e0a6bd2e8d28c1ceb0a7f5509f2eaf52ce36bf3f25f65752310dc93df29dbf9` |
| `dev/pilot/pilot_score.py` | `de53d0023e59260663517168f1b38622c6e2ab6135890266743abe967c0802d5` |
| `dev/pilot/captures.json`, rounds 1–2 (defective, below) | `8f27a4333c66246787422aa3263f59b7914c12ced4e624d4494982aa9a979b19` |
| `dev/pilot/captures.json`, from round 3 | `987f0916f6865331d98f8aa27445c95eff224ac1e2895f70e667622973b77d64` |
| `key_lint.py`, from round 3 (part of rules version 4) | `374011f786e60e40cec68c48dd6a5c092bf4a1f7d7f896a45289fc930cb3715d` |

## Rounds

| Round | Rules version | `KEYING_RULES.md` SHA-256 | Keyer tasks | Greenhouse | Lever | Ashby | Result |
| --- | --- | --- | --- | ---: | ---: | ---: | --- |
| 1 | 2 | `4c740fa3f9cdc9c06b1ee5208197d082fda2ccd3a7e0ab493714ebbe30c594fd` | `task_e_6ae4bb5fc46c833399df74c62a3d216e`, `task_e_6ae4bb629544833387cfbb90e37d63ce` (keys in `r1/`) | 349/423 (82.5%) | 246/282 (87.2%) | 198/254 (78.0%) | Below 98%. 166 rows differ: 101 on category (25 group options handled two ways, 35 a profile fact matched by one keyer only, 26 a choice whose options weren't captured, 6 consents not listed), 65 on answers (15 from version 2's wrong last name "Morgan", the rest optional facts, group structure and files). Version 3 settles each kind. |
| 2 | 3 | `c8309d2298d191579d1d4d1d8d47a2ac5727824dfcfb41fccc8c437ad3733610` | `task_e_6ae4bd8ad6f48333b6853912d86a281a`, `task_e_6ae4bd8e32888333851f98a111cfd000` (keys in `r2/`) | 376/423 (88.9%) | 212/282 (75.2%) | 215/254 (84.6%) | Below 98% (overall 803/959, 83.7%). Most of Lever's drop is keyer error, not ambiguity: keyer 1 wrote 43 group rows with both an answer and members, every option unselected; `key_lint.py` now catches this (L2 43, L6 52 on keyer 1; L7 5 on keyer 2). Remaining splits: a typeahead with no options answered "San Francisco, California" against "San Francisco", optional stated facts left blank, and authorization flips on tuning postings with no recorded location. |
| 3 | 4 | `9ad5dd20960355ccfb5f3d1aaa47357973fce810ddc8c6e0daddae7dc75031b6` | `task_e_6ae4bfdbfe108333990617bedc9b7a46`, `task_e_6ae4bfdf23a8833388caf89e1981523f` (keys in `r3/`) | 366/423 (86.5%) | 237/282 (84.0%) | 203/254 (79.9%) | Below 98% (overall 806/959, 84.0%), on corrected captures, with both keys lint-clean. Nearly every disagreement breaks a rule that is already explicit ("Name" alone drafted, US work authorization answered "No", employer and title drafted, "worked here before" drafted, essay prefixes of different lengths). Three rounds stay at 82.7%, 83.7% and 84.0%: the limit is each keyer's error rate (about 8% of rows), not the rules' wording. |
