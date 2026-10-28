# APPLYPILOT-ATS2 — Workday and SmartRecruiters

## Contract and current checkpoint

- Owner: APPLYPILOT-ATS2; worktree `applypilot-ats2-20261028`, branch
  `codex/applypilot-workday-sr-20261028`, starting at `2b0e2655` from
  `fork/claude/base-20261027`. Common Git owner is `Projects/ApplyPilot`;
  preserve the dirty primary checkout and the separate APPLYPILOT lane.
- Requested result: 5–8 public application fixtures per ATS, a control inventory
  including page boundaries, working detection/fill adapters, focused tests
  measuring correct controls, a pushed commit and draft fork PR against
  `claude/base-20261027`, then three plain lines under the shared board's
  `For Claude` heading. No merge requested.
- Boundaries: no live applicant values, uploads, accounts, application submission
  or employer contact. Offline synthetic writes only. No broad suite or browser
  batch on the loaded Mac.
- Read: `APPLYPILOT_FINAL_ACCEPTANCE.md`, the current code receipt, retained
  public capture metadata, recipe/executor/engine contracts, and roadmap
  milestone 7 (ideas only). Preserve exact reviewed facts, explicit upload and
  navigation permissions, independent readback, and account/challenge gates.
- Accepted prior evidence: six SmartRecruiters public first-page captures and
  six Workday account gates. The final hosted run had zero supported visible
  controls for these ATSs; accuracy and coverage were N/A. Do not overwrite or
  reinterpret that receipt.
- Acceptance: public fixture provenance and hashes; every observed control
  classified; synthetic later pages explicitly distinguished; measured baseline
  and candidate on identical offline fixtures; negative cases for account gates,
  ambiguous widgets, stale selections, multipage bounds and submission controls.
- Resource check: 8 logical CPUs, one-minute load 47.62, free memory 35%.
  Browser execution deferred while load exceeds 16. HTTP fixture collection and
  source work can proceed. Focused validation remains required.

## Checkpoint at lead handoff

Implemented adapters, expanded both recipes, projected six public metadata
fixtures per ATS, inventoried every observed control and authored separate
synthetic multipage flows. Before the new no-browser direction arrived, the
focused serial run completed 83 tests with zero failures/skips in 117.177s.
That receipt includes a copilot navigation experiment now removed in deference
to the lead's ownership; it is not validation of subsequent changes.

New direction: first commit/push the adapter checkpoint, exclude `output/`,
leave `copilot/service.py` exactly at base, keep engine hooks minimal, then read
`docs/COVERAGE_PLAN.md` from `fork/claude/coverage-20261028` (PR 14). Investigate
SmartRecruiters' hosted zero-control observation with local fixtures and focused
browser-free pytest. Workday must expose `account required at <tenant>` as a
plan gate. No further local browsers or heavy tests. No accounts or submissions.

Next: push this checkpoint; inspect the coverage plan and hosted capture/runtime
evidence; implement/verify the discovery correction without a local browser,
then update this record, open the requested draft PR, and post three board lines.
