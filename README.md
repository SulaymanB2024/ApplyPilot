# ApplyPilot

A local application assistant with an exact-job approval queue. This private
fork builds on [Pickle-Pixel/ApplyPilot](https://github.com/Pickle-Pixel/ApplyPilot)
and retains its [AGPL-3.0 license](LICENSE).

ApplyPilot discovers public postings, prepares source-bound materials, reads
application forms, proposes values from confirmed facts and saves a reviewable
plan. It leaves unknown personal facts, narratives, consent and sensitive
answers for the applicant. No application may be submitted without approval of
that exact job and plan.

## Start here

[Install and use Copilot](docs/COPILOT_QUICKSTART.md). The resumable entry point is:

```sh
applypilot copilot run --query 'paid product internships in Austin' \
  --term 'product intern' --location 'Austin, TX'
```

The workflow pauses at explicit material/browser handoffs and at the applicant's
review queue. `copilot fields`, `answer`, `dry-run`, `queue`, `approve` and
`execute` operate on the same canonical run and candidate identifiers. The
[canonical workflow contract](docs/CANONICAL_WORKFLOW.md) defines evidence,
confirmed facts, resumability and submission outcomes.

## Integrated capabilities

| Package | Behavior |
| --- | --- |
| `autofill` | Current-DOM discovery across frames/Shadow DOM; controlled-input writes with readback; dry-run defaults; no Submit operation |
| `recipes` | Ten source-reviewed ATS recipe definitions, validation and a bounded executor for observed safe controls |
| `answers` | Job/field/choice-scoped approved answers; batched optional LLM proposals that require review |
| `profile_v2` | Typed profile, review-first resume proposals, legacy migration and reviewed document selection |
| `tracker` | SQLite drafts, URL aliases, status history and immutable submitted snapshots |
| `decide` | Typed local profile/option/evidence decisions and a small field classifier with conservative fact guards |
| `copilot` | Composition over discovery, material review, form plans, the queue and existing canonical execution |

Recipe definitions are candidates for vendor-specific behavior, not proof that
every current vendor flow works. Local model outputs do not authorize applicant
facts or submissions. Model research and failures are recorded under
[`ml/decision`](ml/decision/REPORT-v3.md).

## Verification and current limits

The latest full code report is
[507 passing tests, zero skips](docs/validation/APPLYPILOT_ACCEPTANCE.md)
at its named source snapshot. Later changes require the report associated with
their own commit. Focused browser tests cover controlled rerenders, dependent
fields, duplicate IDs in Shadow DOM, multiple iframes, native choices, safe
recipe actions and approval invalidation.

[Thirty real public postings](docs/validation/APPLYPILOT_ACCEPTANCE.md) were
inspected in personal Chrome, six per ATS. The final dry-run produced 204/204
correct proposals for known facts and 185/185 correct offline writes with final
readback. Ready coverage was 27.42% of 744 observed controls; 71.51% remained for
review. Seven postings were gated. Hosted inspection, local proposals and
isolated control replay are separate evidence.

Six Workday jobs require accounts, SmartRecruiters later pages were not traversed,
and Ramp has an applicant challenge. No live ATS values, uploads, accounts or
applications were sent during this build. The report does not establish 90%
live-fill coverage or Simplify parity.

Real profiles and resumes stay local and outside Git. Optional remote answer
providers receive only explicitly requested context. Consult the quick-start
before entering any real data: a site may autosave before final submission.

## Development

Python 3.11+:

```sh
python -m pip install -e '.[dev]'
python -m playwright install --with-deps chromium
pytest -q
ruff check src tests ml/decision ml/data/collect.py benchmarks/public_postings
mypy
```

The strict typing scope is intentionally limited to three stable boundary
modules; see [the upgrade plan](docs/UPGRADE_PLAN.md). Heavy builds, model
benchmarks and full browser tests for this lane run in personal Codex Cloud.
The original legacy `run`/`apply` commands remain compatibility surfaces. Use
`copilot` and the canonical contract for this fork's approval-bound workflow.
