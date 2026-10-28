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

## Follow-up result under the coverage lead

Checkpoint `557c381` was pushed to `fork/codex/applypilot-workday-sr-20261028`
before follow-up work. `output/` was excluded. Read the complete coverage plan
from `fork/claude/coverage-20261028` at `88986e1` (PR 14), without merging it or
editing its owned files. No further local browsers were launched.

### SmartRecruiters diagnosis and correction

All six accepted hosted records retain an exact
`https://geo.captcha-delivery.com/captcha/` child-frame origin and zero controls,
with public discovery lasting 30,579–30,827 ms. The runner waits for visible
fields for 30 seconds before installing its HTTP/offline guard, so that guard
did not cause the initial empty result. Its `visible_gate` recognizes account
headings and text challenges, but not this provider frame. This explains why
the observation was labelled `no_visible_application_controls`.

The base discovery script already recursively visits open shadow roots. The
earlier read-only capture contains 85 controls, including repeated IDs and two
shadow boundaries around the shared phone/country-code host. A general missing
shadow traversal is therefore unsupported as the explanation for the hosted
zero. A provider challenge is the strongest explanation in the retained
evidence; no retained raw DOM/SmartRecruiters screenshot proves iframe visibility
or the provider's exact decision. The later public GET also returned 403; it
was not bypassed or repeatedly retried.

The adapter now distinguishes a visible challenge or an empty surface with the
exact provider iframe from a rendered form. It exposes a review gate and does
not solve it. Separate authored fixtures model the blocked surface and the
captured nested shadow structure. Expanded selectors match the actual native
input IDs, including confirm email; row/label guards prevent a telephone fallback
from writing another person's number. Avatar and parse-upload controls are not
generic resume fallbacks. Typed city text without a committed provider selection
never earns a successful write.

### Workday and multipage boundaries

All six public Workday URLs stop at an account gate. Each now carries a
machine-readable `account_required` code, tenant `nvidia`, and the exact plan
message **`account required at nvidia`**. `AtsAdapter.plan_gate()` and recipe
`plan_gate` outcomes expose that state without any account operation. Public
Workday fill accuracy/coverage remain N/A. Synthetic later-page tests and the
two-record 41-control gold flow remain explicitly separate from public evidence.

The standalone engine/recipe adapter supports bounded navigation, repeated
histories and current-value audits. The lead still owns queue display and
composed copilot integration: `copilot/service.py` is byte-identical to base.
In particular, its body-text-only page-change wait can miss a same-heading
shadow transition; the experimental fix was removed as instructed. All adapter
behavior lives in `autofill/adapters.py`; `engine.py` has only 29 added hook lines,
and its shared discovery JavaScript and existing widget/file branches are intact.

### Measured evidence and current checks

[Browser-free measurement](ats2-coverage.json) compares base `2b0e2655` with the
current recipes on the same public metadata projections using an independent
CSS matcher. Its explicit metric is **selector readiness**, not browser filling:

| ATS / surface | Before | After |
| --- | ---: | ---: |
| SmartRecruiters public metadata, eligible selectors / all 85 controls | 0 / 85 (0%) | 42 / 85 (49.41%) |
| SmartRecruiters eligible selectors / 42 explicit profile controls | 0 / 42 | 42 / 42 |
| Workday public application controls | N/A, six account gates | N/A, six tenant-named account gates |

The initial real offline checks independently read back all 42 claimed
SmartRecruiters values and 36 synthetic Workday values correctly, before the
lead's no-browser instruction. Those are prior local fixture results, not a
post-follow-up or hosted measurement. No new filled-correct rate is claimed.

Current browser-free command:

```sh
PYTHONPATH=src .venv/bin/python -m pytest -q tests/test_ats2_offline.py tests/test_ats2_adapters.py tests/test_recipes.py -k 'not browser and not executor'
PYTHONPATH=src .venv/bin/python scripts/measure_ats2.py
```

**74 passed, 33 deselected in 12.21s** on the final focused run. The earlier
browser-free run passed 74 checks in 1.95s. Deselected browser/legacy executor tests
were intentionally not executed. Focused Ruff and `git diff --check` pass.
The default measurement command is browser-free; `--browser` is reserved for
an authorized Cloud run. No full suite, account creation, application submission,
employer contact or current hosted write was performed.

## Delivery and next owner

- Checkpoint `557c381` and diagnosis/gate implementation `10326a2` are pushed to
  `fork/codex/applypilot-workday-sr-20261028`.
- [Draft fork PR 15](https://github.com/SulaymanB2024/ApplyPilot/pull/15) was
  created and read back as OPEN/draft, targeting `claude/base-20261027` with the
  requested before/after numbers and their metric boundary. No merge.
- Exactly three plain lines were inserted at the top of `For Claude` in
  `claude-managed/BOARD.md` and read back. They include the commits/PR, provider
  challenge evidence, selector numbers, tenant gate, checks and file boundaries.
- Added deferred browser regressions for the nested captured shadow paths and
  provider gate; these remain unexecuted under the no-local-browser direction.
- `output/` is not tracked. `copilot/service.py` matches base Git blob
  `a0ca52bed863d3ff023ab4f89c8f70aace84f22f`. The original primary checkout and
  APPLYPILOT/Cloud lanes were preserved.

The ApplyPilot lead owns integration with the coverage tasks, approval-queue
presentation of `PlanGate`, composed copilot navigation, and fresh Cloud
hydration/JavaScript/hosted qualification. Do not convert selector readiness,
prior synthetic readbacks or provider/account gates into live coverage claims.
No account, application or employer communication is authorized by this work.
