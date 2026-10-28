# ApplyPilot code-quality upgrade plan

## Purpose and constraints

This plan evolves ApplyPilot without weakening its evidence and authorization boundaries.
Application identity, profile facts, documents, answers, and submission authority remain
separate concepts. Missing authorization, sponsorship, demographic, or EEO answers must be
represented as unknown and routed to review; they must never be inferred. Filling, advancing
a page, and submitting are independently authorized operations. Development and tests use
synthetic profiles, offline fixtures, and mocked providers only.

The migration is clean-room work based on ApplyPilot's own contracts and public, read-only ATS
documentation. It does not use third-party extension code, adapters, datasets, or captured user
data. Existing AGPL-3.0-only licensing and notices remain authoritative.

## Current-state audit

### Architecture

The package currently combines two generations of workflow. Stage-oriented legacy modules
(`discovery`, `enrichment`, `scoring`, and `apply`) coexist with evidence-oriented orchestration
in `aggregation`, `autonomy`, `opportunities`, `workflow.py`, and `campaign_run.py`. This keeps
compatibility, but several responsibilities cross boundaries:

* Browser mechanics, policy, field resolution, authentication, review, and submission all live
  under `apply`, making safe reuse and per-field state difficult to reason about.
* Profile parsing and applicant facts are spread across CLI/config, `profile_cache.py`, autonomy
  context/facts, and dictionaries passed by older stages.
* Application state is split between the legacy jobs database, aggregation snapshots, campaign
  stores, telemetry, and result artifacts. There is no single typed identity joining a role,
  application URL, selected documents, answers, and field outcomes.
* Provider-specific behavior is embedded in discovery or browser paths rather than expressed as
  versioned data plus a small, validated recipe interpreter.
* `cli.py` is a broad composition root. New packages should expose services and protocols rather
  than importing the CLI or constructing providers implicitly.

The useful foundations should be retained: frozen dataclasses at policy boundaries, injected
protocols in autonomy, immutable aggregation revisions, explicit approval records, and
fail-closed submission evidence.

### Typing and error handling

Type annotations are common, but dynamic `dict` payloads and unparameterized containers remain
at browser, LLM, persistence, and artifact boundaries. Until now there was no type-checker in the
development dependencies or CI. Exceptions range from domain-specific blockers to broad
`RuntimeError`; some serialized results use free-form status strings. This makes a provider
failure, invalid input, review requirement, and policy denial harder for callers to distinguish.

The first slice adds strict mypy checking to three stable, dependency-light model/routing modules.
This is intentionally an honest ratchet, not a repository-wide configuration hidden behind
`ignore_errors`. Each migration below adds a package to `tool.mypy.files` only after it passes
strict mode. Boundary parsing should converge on typed dataclasses/enums and explicit result
unions. Exceptions should be reserved for infrastructure or invariant failures and must preserve
the causal exception; expected workflow outcomes should be typed values with stable reason codes.
Secrets and applicant values must not appear in exception messages or logs.

### Tests

The suite has strong deterministic unit coverage of policy, stores, controller behavior, and
provider adapters. Most network-facing behavior is already injectable. Gaps are distributed
contract tests across ATS recipes, schema migration tests between persisted versions, and
property/state-machine tests for rediscovery and field transitions. A freshness fixture used a
fixed 2026 date and became time-dependent; this slice makes both its fresh and stale cases
relative to the execution date.

All future provider tests must block real network access and use local HTML/JSON fixtures with
synthetic people and employers. Browser tests must use local pages; they may verify fill and
review behavior but may not exercise live Continue or Submit controls.

### Packaging and automation

`pyproject.toml` is the package source of truth and Hatch builds `src/applypilot`, including the
shipped YAML configuration. The development extra previously omitted a type checker. Packaging
checks should eventually verify sdist and wheel contents and install each artifact in a clean
environment. Integration extends the existing least-privilege CI workflow with configured
strict mypy and Chromium installation for executable offline form fixtures. The existing
Python 3.11, 3.12, and 3.13 matrix is retained; the duplicate candidate Quality workflow was
folded into it. Cloud execution evidence and GitHub billing availability remain separate.

## Target module layout

The following packages are targets for later tasks; this change deliberately does **not** create
them.

```text
src/applypilot/
  autofill/       # page snapshots, control discovery, fill engine, verification, field states
  recipes/        # validated ATS recipe schema, registry, interpreter, public-page fixtures
  answers/        # normalized questions, deterministic lookup, bounded AI batching, review queue
  tracker/        # application aggregate, identity, events, repositories, schema migrations
  profile_v2/     # versioned profile schema, provenance, validation, redacted views, migration
  decide/         # pure policy decisions, reason codes, authorization capabilities
  apply/          # compatibility facade and browser infrastructure during migration
  aggregation/    # discovery snapshots; emits role identities to tracker
  autonomy/       # workflow composition; delegates policy to decide
```

### Package responsibilities and public interfaces

#### `profile_v2`

* `Profile`, `ProfileFact[T]`, and `FactProvenance` model values separately from confidence,
  source, confirmation time, and sensitivity.
* `ProfileRepository.load(profile_id) -> Profile` and an explicit v1-to-v2 migrator own I/O.
* `ProfileView.for_purpose(...)` returns the minimum fields permitted for matching, answering, or
  filling and redacts logs by construction.
* Authorization, sponsorship, EEO, disability, veteran status, and other sensitive values support
  `unknown` and `needs_review`; no default is synthesized.

#### `decide`

* Pure functions accept typed facts and policy and return `Decision[Allowed, Denied, Review]` with
  stable reason codes and evidence references.
* `AuthorizationCapability` distinguishes `FILL`, `ADVANCE_PAGE`, `UPLOAD_DOCUMENT`, and `SUBMIT`.
  A capability is bound to application identity, actor, scope, expiry, and fact/profile digest.
* This package has no browser, network, CLI, or database imports.

#### `autofill`

* `PageAdapter.snapshot() -> PageSnapshot` discovers controls without mutating the page.
* `FieldMapper.map(snapshot, profile_view, answer_set) -> FieldPlan` produces typed proposed
  actions and never reads unrestricted profile data.
* `FillEngine.execute(plan, capability) -> FillReport` rediscovers controls after page changes,
  writes through an injected control driver, reads values back, and records one of `filled`,
  `skipped`, `failed`, or `needs_review` per field.
* `advance_page` and `submit` are absent from the fill engine. Separate commands require separate
  capabilities, so enabling multipage fill cannot imply submission.

#### `recipes`

* `RecipeSchema` is a versioned, validated data model describing site detection, control locators,
  ordered actions, repeated education/experience groups, dropdowns, file inputs, bounded waits,
  and explicit exceptions.
* `RecipeRegistry.match(page_metadata) -> RecipeMatch | None` records why and which version
  matched. Ambiguous matches require review.
* `RecipeInterpreter.plan(recipe, snapshot) -> list[RecipeAction]` is deterministic. Browser I/O is
  performed only by injected `autofill` drivers.
* Recipes are derived only from public, read-only ATS research and repository-owned fixtures.

#### `answers`

* `QuestionNormalizer` produces a canonical question plus exact context; it must not collapse
  materially different authorization or EEO questions.
* `AnswerResolver.resolve(questions, context, profile_view) -> AnswerBatchResult` checks confirmed
  deterministic answers first, then optionally calls an injected provider in batches of at most
  20. Job and form context is minimized and typed.
* Every answer carries provenance and a disposition: `answered`, `unknown`, `needs_review`, or
  `prohibited`. Providers cannot invent profile facts. Gated/unavailable models return an explicit
  unavailable result rather than fabricated output.

#### `tracker`

* `ApplicationId` is stable across page URLs and joins role identity, canonical URL, ATS/provider
  identifiers, chosen document digests, captured Q&A, field reports, approvals, and receipts.
* `ApplicationRepository` offers transactional append/load operations over versioned events;
  projections provide current state without overwriting evidence.
* Documents are referenced by digest and controlled local path, not embedded in events. Sensitive
  answer values are encrypted or kept in the private profile store; tracker events retain only
  permitted references/redacted summaries.
* Submission becomes confirmed only from authoritative durable evidence. An attempted click is an
  event, never a receipt.

### Dependency direction

```text
CLI / workflow composition
  -> aggregation -> tracker contracts
  -> answers -> profile_v2
  -> recipes -> autofill contracts
  -> autofill -> decide + profile_v2 views + tracker contracts
  -> decide -> profile_v2 value/provenance types
  -> tracker -> shared identifiers (no browser/provider imports)
```

Cross-package calls use protocols and immutable request/result objects. Provider implementations
sit at the outer edge and are injected by the composition root. `profile_v2`, `decide`, recipe
schemas, and tracker domain models must not import Playwright, HTTP clients, LLM clients, CLI, or
concrete databases. No package imports from tests or from a compatibility facade.

## Ordered migration

1. **Establish the quality ratchet (this slice).** Keep Ruff and pytest green, add strict mypy for
   stable boundary modules, run all three in CI, and remove calendar-dependent fixtures.
2. **Record characterization contracts.** Add offline golden tests for current profile loading,
   approval/freshness decisions, field result serialization, and application identity. Scrub all
   fixtures for real people, employers, secrets, documents, and external URLs that trigger I/O.
3. **Introduce shared identifiers and `profile_v2`.** Define a versioned schema and provenance,
   migrate `profile.example.json`, and provide read-only compatibility views. Unknown sensitive
   facts remain unknown. Add strict mypy coverage for the package before consumers migrate.
4. **Extract `decide`.** Move pure gates behind typed decisions and capability checks while keeping
   compatibility wrappers in autonomy/apply. Prove with parity tests that no authorization is
   broadened. Add strict checking for the migrated autonomy policy boundary.
5. **Create tracker domain and repository.** Define events, application identity, schema versioning,
   and SQLite migration tests. Dual-write behind a disabled-by-default migration flag, compare
   projections in tests, then make tracker authoritative before deleting legacy writes.
6. **Define recipes from public evidence.** Add schema validation and an interpreter using local
   synthetic ATS pages. Start with one minimal recipe; do not download corpora or copy extension
   adapters/data. Unknown controls fall back to generic discovery or review.
7. **Extract autofill.** Separate snapshot, mapping, mutation, read-back verification, and field
   state. Adapt existing browser code behind protocols. Add local-page tests for rerendered controls,
   repeated groups, dropdowns, uploads using tiny synthetic text files, and bounded waits. Keep page
   advance and submission disabled in these tests.
8. **Extract answers.** Move exact cached-answer behavior first, then add an injected optional batch
   provider with a hard maximum of 20 questions. Contract tests cover unavailable/gated providers,
   malformed responses, prohibited questions, and partial batches without network or paid APIs.
9. **Recompose multipage workflows.** Use tracker checkpoints and rediscovery after each navigation.
   Require an `ADVANCE_PAGE` capability separately; stop on unknowns, navigation ambiguity, auth,
   CAPTCHA, or changed fact digests.
10. **Migrate submission last.** Require an independently issued `SUBMIT` capability and durable
    receipt evidence. Preserve old entry points as deprecation facades until parity and rollback
    tests pass; never auto-enable submission during migration.
11. **Finish typing and packaging.** Expand strict mypy package by package, eliminating dynamic
    payloads at parse boundaries. Add build/install checks and supported-Python CI matrix without
    lockfile churn. Remove compatibility code only in separately reviewed changes.

## Definition of done for each migration step

A step is complete only when its public contracts are documented, strict-typed, covered by offline
unit and integration tests, and observable without logging sensitive values. Persistence changes
need forward migration, rollback/recovery instructions, and fixture compatibility tests. Browser or
provider work needs deterministic timeout/error mapping and proof that no test can contact a live
service. Any missing official model, licence, dataset, or gated access is reported as unavailable;
benchmark tables contain only reproducible runs against genuinely available candidates and never
substitute invented scores.
