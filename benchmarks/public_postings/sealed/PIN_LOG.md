<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# Sealed set pin log

The sealed captures and answer key are pinned in `run_hosted.py`
(`SEALED_CAPTURES_SHA256`, `SEALED_KEY_SHA256`). A pin changes only before the
set's first run, and every change is recorded here. No sealed run has happened.

| Commit | Key SHA-256 | Change |
| --- | --- | --- |
| c1bc258 | `63f7e306aad4b89452d6888550fe921e75ae1936b39bfb5c79fc86e71297b285` | First pin |
| a500ea6 | `b3792abebcffb923d836762104b4e20d642530066587c4b090fcb59bb088c227` | SB2: grown to 52 postings |
| df92e9e | `08b58d3930fe95c463dfc2560fa9c2932c4aa8ddbbb413b903f045dd6ae7412e` | SB3: Lever postings under the fixed stopping rule; captures `8521f73f…` |
| this commit | `7ce2bad346047626737fbd81fd24b335cb76aecb6fd13b1ce4f3fc7e2cf893f7` | Dialing-country rule (below); captures unchanged |

## Dialing-country rule

Rule (`benchmarks/public_postings/key_rules.py`, `DIALING_COUNTRY`): phone
dialing-country rows expect the full option text "Country +code" for the
profile's country. For the synthetic applicant that is "United States +1".

Why: on DEV 4, Greenhouse's dialing-code picker read "United States +1", and
the DEV key expected exactly "United States". Its options load only when the
picker opens, so the capture had none to copy from.

The rule was applied identically to the tuning, DEV and sealed keys, with the
review session's approval. Rows were selected by control type and label
pattern only: a custom dropdown with control id `country` under the Phone
heading. Only those rows of the sealed captures were read, and no results
were looked at. The tool checks that every other row loads back unchanged.

| Set | Rows changed | Already compliant |
| --- | ---: | ---: |
| tuning | 6 (`answer_prefix` "United States" made exact) | 0 |
| DEV | 0 (corrected by hand in 00279bd) | 9 |
| sealed | 8: sealed-22 to sealed-29, "United States" → "United States +1" | 6: sealed-01 to sealed-06 |

Sealed key `08b58d39…` → `7ce2bad3…`. The Lever "Full name" → "Name" relabel
is handled by a scorer alias (`scoring_v2.expectation_row`), not by a key edit.
