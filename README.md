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

The [current release record](docs/codex-takeover/README.md) tracks the installed
runtime, focused Cloud checks and remaining completion work. The latest broad
Cloud suite at `927667f` passed 1,244 tests with one optional ONNX-model skip.
Subsequent field changes use the affected Cloud checks recorded there.

Accuracy and coverage are measured separately. Historical DEV-3 at `df310a6`
scored **1,098/1,111 claimed fills correct (98.83%)**: Greenhouse 98.4%, Ashby
99.0%, Lever 99.1%. The older overnight sweep at `4c89324` verified 63%, 52%
and 49% of exposed controls respectively. Unsubmitted unattended fills now
persist in the canonical review queue and tracker; current public completion
measurements and remaining form fixes are in the release record.

The [original 30-posting baseline](docs/validation/APPLYPILOT_FINAL_ACCEPTANCE.md)
verified **124/124 filled fields**, with **19.31% coverage** and **78.82% requiring
review**. Its [hosted evidence](docs/validation/APPLYPILOT_HOSTED_PUBLIC.md)
records native TLS, blocked transport and final readbacks.

The latest public replay on `d271a35` verified **273/461 controls (59.22%)**
and sent **99/461 (21.48%)** to review. All 30 postings passed the safety
checks with zero consent or submit attempts. Studyable accuracy among filled
controls was Greenhouse 96.83%, Lever 97.16%, and Ashby 95.65%. The independent
97% qualification is held at the smoke check.
[Cloud replay](https://chatgpt.com/codex/tasks/task_e_6aed5f51cd4c8333b8fa075b9ad1d2cc)

Public benchmarks and intercepted fixtures use fictional applicants. They
never create a real employer application. Account/challenge boundaries and
the per-ATS submission hold remain separate from field checks.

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
