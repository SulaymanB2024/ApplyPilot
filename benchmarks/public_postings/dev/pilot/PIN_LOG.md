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

## Scoring

`pilot_score.py` reports, per ATS, the share of rows (the union of both keys'
row keys) on which the two keys agree under `audit_keys.agrees`. A row only one
key has disagrees.

| File | SHA-256 |
| --- | --- |
| `audit_keys.py` (comparator, unchanged) | `8e0a6bd2e8d28c1ceb0a7f5509f2eaf52ce36bf3f25f65752310dc93df29dbf9` |
| `dev/pilot/pilot_score.py` | `de53d0023e59260663517168f1b38622c6e2ab6135890266743abe967c0802d5` |
| `dev/pilot/captures.json` | `8f27a4333c66246787422aa3263f59b7914c12ced4e624d4494982aa9a979b19` |

## Rounds

| Round | Rules version | `KEYING_RULES.md` SHA-256 | Keyer tasks | Greenhouse | Lever | Ashby | Result |
| --- | --- | --- | --- | ---: | ---: | ---: | --- |
| 1 | 2 | `4c740fa3f9cdc9c06b1ee5208197d082fda2ccd3a7e0ab493714ebbe30c594fd` | `task_e_6ae4bb5fc46c833399df74c62a3d216e`, `task_e_6ae4bb629544833387cfbb90e37d63ce` (keys in `r1/`) | 349/423 (82.5%) | 246/282 (87.2%) | 198/254 (78.0%) | Below 98%. 166 rows differ: 101 on category (25 group options handled two ways, 35 a profile fact matched by one keyer only, 26 a choice whose options weren't captured, 6 consents not listed), 65 on answers (15 from version 2's wrong last name "Morgan", the rest optional facts, group structure and files). Version 3 settles each kind. |
| 2 | 3 | `c8309d2298d191579d1d4d1d8d47a2ac5727824dfcfb41fccc8c437ad3733610` | (launching) | | | | |
