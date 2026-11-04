# Employer application coverage — November 4, 2026

Owner: chat `01a1a81d`; source branch `codex/employer-site-support-20261104`, based on frozen `72a01cf`.
Publisher remains `01a1800d`; active operations `01a1a44e` and Terra/qualification `01a1a773` are separate.

## Accepted implementation

- Target ≥95% automatic fields; retain ≥97% unseen correctness per ATS/300 claims and the separate 99% submission gate.
- Cover employer applications, including accounts; exclude LinkedIn/Indeed native applications. Skip CAPTCHA barriers.
- Use shared platform bindings and bounded navigation for every entrypoint, with verified native writes and exact job identity.
- Add noninteractive encrypted credentials, direct runtime mailbox verification and restored tenant sessions; no Keychain prompts.
- Account steps permit two attempts; verification waits at most 120 seconds and never past the run deadline.
- Required narratives may use confirmed facts/approved examples; new personal claims, consent and exact-job code samples remain held.
- Keep existing model budgets. Do not alter the active runtime, profile, policy, deadlines or frozen qualification candidate.

## Ownership and integration

- Root: shared traversal/submit guard, composed assistant, grounded narrative integration and runtime assembly.
- Helper accounts: `accounts/*`, focused account tests and required dependency declaration.
- Helper platforms: platform registry, adapters and narrow classification integrations/tests.
- Preserve `TerraFormAssistant` signatures, cache-only planning, per-job budget and completed-call metadata.
- Focused pure checks locally; native browser checks in Cloud, with no GitHub Actions. Publish through the existing owner when idle.

## Checkpoint

- Isolated source implements registry (12 families), shared traversal, account-only submit guard, encrypted namespaced accounts/mail/session providers, repeated-record mapping and opt-in grounded narratives.
- Focused results before interruption: registry/routing 237 pure PASS; accounts 41 pure PASS; filling/navigation 70 PASS; account guard 9 PASS. Native checks remain Cloud-only and unexecuted for this candidate.
- Head `d37b0ec` imports the reviewed date helper; other implementation is uncommitted. Widget mask metadata/readback hooks are added; ambiguous dates stay held.
- Runtime/policy, grounding proof and cancellation checks: 62 PASS; existing factory compatibility: 17 PASS/3 native deselected. Strict `prepare_only` always keeps accounts absent/submit off/cap 0.
- Required-upload disappearance/recovery/conditional regressions independently passed 3 cases. Native upload lifecycle helper: 46 pure PASS; foreign chooser and stale completion marker regressions are included.
- Future pin hook: `autopilot.employer_policy.execution_policy_fingerprint(app_dir)` must be included by owner773 before readiness can qualify opt-ins. `answers.grounded.validate_grounded_narrative` recomputes exact prose from authoritative typed facts/native context; new `narrative_fact_digest` preserves the separate raw-ledger `source_fact_digest` meaning.
- Publisher181 retains release authority; routing failed without active turn id, so use shared board/ops44e for delivery. Production and frozen72a remain unchanged.
- No real accounts/inbox/profile edits or improved coverage measurements. Setup still requires private mailbox credentials and reviewed tenant verification policy.
- 85 new native cases collected (24 platform, 6 accounts, 10 composed execution, 45 uploads); none run locally. New-source Ruff, targeted legacy Ruff, diff check and six production JS syntax checks PASS.
- Next: freeze/push candidate, run Cloud native qualification, integrate owner's future proof/pin hooks, then coordinate installation and a normal-gated preparation check. Coverage target remains unmeasured for this source.
