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

The [accepted build report](docs/validation/APPLYPILOT_FINAL_ACCEPTANCE.md)
records 528 passing tests with zero skips and the exact tested runtime hashes.
The guarded public run evaluated 30 real postings: **124/124 filled fields were
independently verified**, with **19.31% coverage** and **78.82% requiring review**.
Greenhouse, Lever and Ashby each met the agreed 90% accuracy target among filled
fields. Seven postings were gated and seven exposed no supported controls.
All 30 synthetic queue entries remain unapproved. Native TLS, frame counters,
blocked transport and final readbacks are retained in the
[hosted evidence](docs/validation/APPLYPILOT_HOSTED_PUBLIC.md).

Cloud checks passed; GitHub Actions could not start because of the account's
billing/spending limit. The test receipt does not claim a passing Actions matrix.

The historical [offline acceptance](docs/validation/APPLYPILOT_ACCEPTANCE.md)
used 30 real public captures and verified 185/185 isolated control writes.
Its 27.42% ready coverage describes 744 captured controls, not live fills.
A separate personal-Chrome Lever pilot verified and cleared nine synthetic
fields; location remained in review. The preliminary Cloud batch is
[rejected diagnostic evidence](docs/validation/APPLYPILOT_HOSTED_PRELIMINARY.md)
because its TLS, timing and final-audit method was unsuitable for acceptance.

Account/challenge boundaries remain blocked. Synthetic field experiments do not establish
completed applications, backend submission reliability or Simplify parity.
No real application has been submitted during this build.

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
