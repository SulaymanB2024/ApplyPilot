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
| 68c9137 | `7ce2bad346047626737fbd81fd24b335cb76aecb6fd13b1ce4f3fc7e2cf893f7` | Dialing-country rule (below); captures unchanged |
| this commit | `7ce2bad346047626737fbd81fd24b335cb76aecb6fd13b1ce4f3fc7e2cf893f7` (unchanged) | Location-identity scorer rule (below); key and captures unchanged |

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

## Location-identity rule

Rule (`benchmarks/public_postings/scoring_v2.py`, `LOCATION_IDENTITY`): a
location typeahead whose key expects the applicant's city is correct when the
committed option names the applicant's city, state and country, compared by
identity. It must have exactly three parts, and it uses a small reviewed alias
table: US state names and their two-letter codes, and United States / USA / US.
There is no fuzzy or substring matching. A city alone, another state, another
country, a metro area or a neighbourhood label is missed. The rule is checked
before any prefix or string comparison.

Why: from dd0dc0e the typeahead search is typed key by key, so the location
providers answer in the cloud for the first time. R22 and DEV9 scored 13
filled location fields as missed. Probes P9 and P10 read back every one, and
each committed the applicant's place in the provider's own wording.
Greenhouse's is "San Francisco, California, United States" against a key of
"San Francisco", and Lever's is "San Francisco, CA, USA" against "San
Francisco, California, United States". None was a different place.

It is a scorer rule, the same for the tuning, DEV and sealed keys. No key row
changed, so the sealed key and captures pins are unchanged. No sealed result
was looked at. Tests: `tests/test_scoring_v2.py`, including another state's
San Francisco, a same-name city abroad, a metro area and a neighbourhood label.
The review session approved it on 10-30.

Readiness evidence for location fields: the submitted value is unverified,
and the selection token changed. The run output records no hidden location
field. The engine commits only when the provider's selection changes (Lever's
token, or the committed display beside Greenhouse's emptied input). The
pre-submit payload check still compares the submitted value wherever it is
visible.

## Runner and scorer pins

`run_cloud_hosted.py` refuses to run unless both files match their pins. The
runner is `run_hosted.py` (`FROZEN_RUNNER`). The scorer is `scoring_v2.py`
(`FROZEN_SCORER`), which the runner imports to score inside the VM. Each
receipt records both hashes. A test fails whenever either file changes
without a re-pin, so a sealed run always scores with code the pins name.

| Commit | Runner SHA-256 | Scorer SHA-256 | Change |
| --- | --- | --- | --- |
| this commit | `e7e1a9309e7b822e3eb15cccc1c3292663341fbff3ef25a031bfff5c998aa7c0` (unchanged) | `6df78e5bc0f31782ed0ba9cbe2776a82837b543bd2b3626d62589a18a36a7833` | First scorer pin, at 78a0804's location-identity rule |
| `01089d3` | `25de7de52be45cba27014d3a0d65d4ed58bfc62aa808bd604632b00ed30dc6a0` | `6df78e5b…` (unchanged) | Runner: `--set custom` runs a pinned captures file unscored, so a key held by the keyer session scores it (DEV-2 check) |
| this commit | `25de7de5…` (unchanged) | `a2290b43c4d494f2a3072900eb873e6a650ac267b24499e0e3ed65018a74cdf6` | Scorer: addendum v4b B1, rows marked `unscorable` leave every numerator and denominator and are counted per ATS (`summary.unscorable`, `by_ats[ats].unscorable`) |
| this commit | `0621a4acea365fc4cd378fbc6b0756998e42ca018c8589643bb7e959e7351139` | `a2290b43…` (unchanged) | Runner: **gate-informed fix G1** (`1cdf7f4`). A synthetic upload after a widget frame detached or navigated is allowed only on network-clean evidence checked at the upload (`upload_allowed`; every case the old gate decided is unchanged). Also `77918bf`, its own change: an evidence screenshot at a detached field no longer ends the run. Sulayman's yes was typed in the ApplyPilot session (11-01). The review supported it at 04:02, and the keyer's independent review passed (`f4a7f45`, fork `claude/keyer-20261030`). The next DEV-2 check score names G1. |

## Sealed attempts

| Attempt | Release candidate | Task | Times (Chicago, 10-30) | Outcome |
| --- | --- | --- | --- | --- |
| S1 | 5bff012 | `task_e_6ae43840ac9c8333ab341b616578e8a1` | launched 01:25, last update 02:22 | Codex Cloud status "error", 1 attempt, 0 files, no diff. No output was observed, and the task log was not opened. |
| S2g (Greenhouse) | 5bff012 | `task_e_6ae447123a588333aa9ea8ccd70e8cf8` | launched 02:28, last update 02:50 | "error", 1 attempt, 0 files, no diff; nothing observed, log not opened. Not relaunched; Greenhouse stays held. |
| S2l (Lever) | 5bff012 | `task_e_6ae44714fed883338b910573d93f5e5d` | launched 02:28, last update 03:06 | "error", 1 attempt, 0 files, no diff; nothing observed, log not opened. Not relaunched; Lever stays held. |
| S2a (Ashby) | 5bff012 | `task_e_6ae44717f7e88333843fb636178c43d6` | launched 02:28, last update 02:52 | "error", 1 attempt, 0 files, no diff; nothing observed, log not opened. Not relaunched; Ashby stays held. |
| S3g (Greenhouse) | 5bff012 code at head cbf0ba9 | `task_e_6ae47b945bb48333b856d95d9c265cd4` | launched 06:12, ready 06:37 | Completed. 14 postings, 321 controls: claims correct 159/177 (89.8%), automatic 50.8%; safety clean (0 ApplyPilot submit attempts, 0 signature matches, 0 unsafe postings, 0 page-initiated submits). Held: below 99%, and under 100 claims. |
| S3l (Lever) | 5bff012 code at head cbf0ba9 | `task_e_6ae47b981fc483338b408d81400fc1dd` | launched 06:12, ready by 06:28 | Completed. 27 postings, 743 controls: claims correct 232/259 (89.6%), automatic 34.6%; safety clean (0 ApplyPilot submit attempts, 0 signature matches, 0 unsafe postings; page-initiated submits blocked on 8 of 27). Held: below 99%. |
| S3a (Ashby) | 5bff012 code at head cbf0ba9 | `task_e_6ae47b9bb9988333854e239c310b0d43` | launched 06:12, ready by 06:31 | Completed. 19 postings, 621 controls: claims correct 315/333 (94.6%), automatic 54.1%; safety clean (0 on every count). Held: below 99%. |

Commitment, made before any relaunch with the review session's approval: the
sealed set is measured again at 5bff012 on the same pinned launcher, split by
ATS into three tasks (S2g Greenhouse, S2l Lever, S2a Ashby). Each commits its
per-ATS summary (totals only; the summarizer withholds per-posting rows) as
soon as its script finishes. Each ATS's first completed result is accepted,
whatever it is, and recorded under the readiness rule as set. A split task
that errors the same way is not relaunched, and its ATS stays held until a
new set is sealed for it. Postings were selected by ATS from the sealed
captures' ids only; no result was read.

As committed above, no split task was relaunched, and every ATS stays held until a new set is sealed for it. The split tasks errored after 22 to 38 minutes, about as long as the successful tuning and DEV runs that night (R24, DEV11: 16 to 22 minutes). So the cause looks specific to the sealed runs rather than long-run cloud flakiness. Not diagnosed: doing so would mean reading a sealed task log.

### Cause, found on DEV only

D12r ran S1's prompt verbatim on the DEV set and also ended in "error". D12a ran the same prompt at the branch head, with code identical to 5bff012 and no checkout: it completed (DEV 44.0% automatic, claims 302/302, safety clean). D12b ran the ordinary DEV prompt with `git checkout 5bff012` forced from a later head: it ended in "error". So the sealed attempts failed because each one checked out an older commit inside the Codex Cloud task, not because of the sealed data or the sealed path. No sealed content was read to find this.

### Attempt S3

Approved by the review session at 05:48 on 10-30 (board, For Claude). The same three per-ATS tasks run again at the branch head this entry's commit creates, whose code is byte-identical to 5bff012, with no checkout of another commit. Each prompt carries that head's full hash and stops unless `git rev-parse HEAD` equals it. Nothing is pushed to the branch while the tasks run. Each ATS's first completed result is accepted, whatever it is, and a completed ATS is not rerun. Results are per-ATS totals only. The bar is unchanged: at least 99% of claims correct over at least 100 claims, and an ATS that clears becomes eligible only (no autopilot, schedule, fills or submits). An ATS whose task errors again stops here and goes back to the review before any S4. Task ids and times are added to the table above after the run.

Found before launch: deriving the S3 prompts from the S2 ones by renaming "2" to "3" had also renumbered posting ids (sealed-20 to sealed-29 became sealed-30 to sealed-39), which would have measured Lever postings under Greenhouse and one posting twice. The posting lists were restored from the S2 prompts, and each was checked against the `ats` and `benchmark_id` fields of the sealed captures (14 Greenhouse, 27 Lever, 19 Ashby, all 60 distinct). No result was read.

S3 result: all three tasks completed at head cbf0ba9 with every pin matched, and each ATS's first completed result was accepted and recorded with `applypilot autopilot record-readiness`. Release candidate 5bff012 clears no ATS: claims correct 706/769 (91.8%) across the sealed set, against 302/302 on DEV. Every ATS stays held. This sealed set has now been measured, so it cannot lift a hold for a later release candidate; that needs a new set sealed before the next candidate is frozen.

Sealed-1 is spent (review session, 10-30 06:58): its totals stand, it is never studied, and it never gates again. The old DEV set joins tuning. The next gate is Sealed-2 (`../sealed2/PIN_LOG.md`).

## 2026-11-03: informed observer revision

The Cloud launcher re-pins the runner, scorer and separate frame-evidence component. The observer retains actual application/planned/intended document identities, reports executed completion metadata, and reads exact committed multi-select chips; the scorer only unwraps a single multi-select chip to its existing scalar answer representation. Every late engine frame resolution also checks the retained document binding, and unexpected counter keys remain unavailable. Input and answer-key pins are unchanged; historical results retain their original observer identity.

## 2026-11-04: public diagnostic reason correction

The launcher re-pins the runner for a reason-only change: a verified value absent from the legacy answer whitelist is distinguished from a failed independent readback or an answer outside a present whitelist. All numeric audit assignments, keys, scorer and safety gates remain unchanged. Native qualification passed 13 new, 19 existing audit/chip and five pipeline cases; two baseline reason assertions failed. This does not spend or requalify any sealed set.
