> Historical incomplete-counter attempt, retained without acceptance. The reported zero submission attempts means zero observed in available windows; ten browser-wide counter histories are incomplete. Raw artifacts are under `public-postings/hosted-counter-incomplete/`. Production source and runner are bound to the hashes below, not later repairs.

# ApplyPilot final current-source acceptance — 2026-10-28

## Disposition

**Not accepted.** The corrected 30-posting experiment measured 100% independently
correct final readback among claimed-filled fields for Greenhouse (16/16), Lever
(18/18), and Ashby (31/31), with a nonzero denominator for each. However, the
runner correctly exited 1 because complete per-frame submission-counter evidence
was lost on ten postings after guarded-phase frame navigation or detachment. The
metric is therefore reported, but `target_90_percent_filled_correctness_met` and
`safety_invariants_met` remain false. No failed posting, audit, or claim was
removed and no follow-up batch was run.

## Identity

- Git source at launch: `25d4603933f0f1652cc5a78e0f603d0f0ef757ca`.
- Production runtime-tree SHA256: `10f032f40d5ace06be527f33435d301bd19103552560d5e27ee98a3e81ab01ba`.
- Corrected runner SHA256 at the authoritative run: `b487f64456613822dd648fe67f3c73fd24fae501f45194feb7175b29f7f2bad0`.
- Captures SHA256: `27360810db0767264280dcc76fd26d1e1f91d6a11a749a77f389b3e6f5be4041`.
- Synthetic applicant SHA256: `a9c0539133bbe69b15985707ba2e4bb2f4047581920635f020be4a735665cc18`.
- Independent expectations SHA256: `f2a988d746befb7fbd1e94473c403cd10c138ea32950f3a4ba1266c8198a42bd`.
- Playwright 1.64.1; Chromium 156.0.8078.4; Python 3.12.13.

The only post-`25d4603` harness changes make hidden synthetic forms wait for DOM
attachment and make a pre-guard navigation race fail closed (an incomplete guard
snapshot prevents writes) rather than aborting the entire batch. Production
`src/` is unchanged, so the requested runtime hash remains unchanged.

## Strict TLS proof

Default strict Chromium first failed the exact Figma URL with
`ERR_CERT_AUTHORITY_INVALID`. The environment-provided certificate was verified
as a critical `CA:TRUE`, self-signed `O=OpenAI, CN=egress-proxy` certificate and
`openssl verify -CAfile /etc/ssl/certs/ca-certificates.crt` exited 0. Its current
SHA256 fingerprint is
`78:CB:E4:A3:66:96:BA:02:46:72:B6:C0:B0:BD:54:74:CF:22:C7:40:87:63:D8:30:98:FB:F2:04:A2:0A:5E:86`.
The same public root was imported into the active
`~/.local/share/pki/nssdb`; its exported fingerprint matched. A fresh strict GET
then returned HTTP 200. No TLS bypass, alternate HOME, warning click, or root
store modification was used. The separate unknown localhost authority rejection
regression passed.

## Check receipts

- Prerequisites: editable `.[dev]`, `build`, and Playwright Chromium with OS
  dependencies installed successfully before the full suite.
- Focused corrected harness: 9 passed, 0 skipped in 16.97 seconds; focused Ruff
  and Python compilation passed.
- Full suite: 523 passed, 0 skipped in 97.01 seconds (99 seconds shell elapsed).
- `ruff check src tests benchmarks/public_postings`: passed.
- Configured `mypy`: passed, three configured source files, no issues.
- Affected Python compilation: passed.
- `python -m build`: built a 529,466-byte wheel and 2,747,692-byte sdist.
- All ten recipe JSON resources and `applypilot/decide/baseline.json` matched
  the wheel byte-for-byte.
- Authoritative hosted run: exit 1 after 429 seconds. All 30 postings were
  retained before the intentional safety assertion.

An earlier attempt exited 1 after 27 seconds on `public-03` because a frame's
execution context was replaced between enumeration and guard injection. It wrote
no authoritative output. The bounded fail-closed harness repair justified the
single authoritative rerun.

## Safety and scope

The result contains exactly 30 tracker drafts and 30 queue jobs, all with
`submission_authorized=false`; it contains zero submission snapshots, attempts,
approvals, or real applications. Workday's six account gates and one Ashby
challenge remained blocked. Networking was aborted and an actual failed-request
canary was required before any write. No uploads, accounts, consent/challenge
actions, final Submit, real applicant data, or employer messages were used.
This guarded frontend experiment does not establish completed applications,
backend submission reliability, or Simplify parity.
