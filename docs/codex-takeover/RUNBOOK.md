# Running ApplyPilot's measurements

Paths are relative to the repo root unless they start with `~`. `PY` is the runners' Python, which has the
dependencies and the local résumé model:

```bash
PY="$HOME/Library/Application Support/applypilot/assist-venv/bin/python"
```

## Before any run

- **Environment:**
  ```bash
  export PYTHON_KEYRING_BACKEND=keyring.backends.fail.Keyring
  unset APPLYPILOT_KEYCHAIN
  ```
  Every Chrome or Playwright launch, including any you add, passes `--use-mock-keychain --password-store=basic`.
  Otherwise a macOS Keychain dialog pops up on Sulayman's screen. Find the culprit with:
  ```bash
  /usr/bin/log show --last 3h --predicate 'subsystem == "com.apple.securityd" AND eventMessage CONTAINS "displaying keychain prompt"'
  ```
- **Headless only.** The guarded runner uses Playwright's headless shell. Never bring a window forward.
- **A clean checkout at the pinned head.** Make a temporary worktree:
  ```bash
  git worktree add --detach <dir> <sha>
  ```
  The run scripts refuse a dirty tree or a different HEAD. Remove the worktree after the run.
- **Load and disk.** One posting at a time, only while the 1-minute load average is under 20 (the scripts wait for
  it). Each posting is capped at 420 s. Check `df -h ~` first: a sweep writes about 70 MB.

## The guarded runner (one posting)

`benchmarks/public_postings/run_hosted.py` is pinned as FROZEN_RUNNER `0621a4ac…`. For each posting, it opens the
application page in a headless browser and plans and fills it as the fictional applicant. It runs offline behind a
fail-closed route, so nothing typed reaches an employer. A page that tries to submit itself is blocked and reported
`guard_not_verified`.

```bash
cd <clean checkout>
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD/src" timeout -k 15 420 "$PY" benchmarks/public_postings/run_hosted.py \
  --output-dir <out>/<id> --expected-runtime-hash <runtime_tree_sha256> \
  --set custom --corpus <captures.json> --corpus-sha256 <sha256 of it> \
  --applicant benchmarks/public_postings/synthetic-applicant-v3.json \
  --synthetic-documents --typeahead-allowlist --after-approval --navigation-timeout-ms 60000 \
  --benchmark-id <id>
```

- `--expected-runtime-hash` makes the runner refuse any other source tree. The hash for a head is in that head's
  pin entry (for example `benchmarks/public_postings/dev3/PIN_LOG.md`). If you leave the flag out, the runner records
  the hash it computed in its results.
- Output: `<out>/<id>/hosted-results.synthetic.json`. It holds the plan states (keyed by `field_id_sha256` → [state,
  reason]), attempts, upload decisions, timing and safety invariants.
- The applicant is fictional, v3 (`9466b9bb…`). Never run his real profile through this runner.

## Score a frozen set

`keyer/ops/run_dev3.sh` and `keyer/ops/score_dev3.py` are the pattern; `run_confirm97.sh` and `score_confirm97.py`
are the same for CONFIRM-97.

```bash
benchmarks/public_postings/keyer/ops/run_dev3.sh <clean checkout> <head sha> <runtime sha256> <out-root>
python3 -I benchmarks/public_postings/keyer/ops/score_dev3.py <out-root> <head short sha>
```

- The run script checks the head, a clean tree and each capture file's pinned hash, then runs every posting.
- The scorer checks each key against `keyer/keys/dev3-frozen.json` and refuses a mismatch. It also refuses to score
  the same head twice.
- It writes per-ATS totals to `keyer/scores/dev3-<head>.json` and per-row results to `<out-root>/rows.private.json`.
  Keep the row results out of git, and out of the fill-path writer's view when the set is meant to stay unseen.
- `keyer/ops/check_mechanics.py` and `check_and_collect.py` are the pre-score mechanical checks used on DEV-3.
- For a new set, copy both scripts, change the key list and the hash file, and log the pin before the run.

## Overnight sweep

This measures coverage on real postings. It's unscored (no key), and nothing is submitted.

1. **Build the sheet** with `keyer/ops/build_sheet.py <out-dir>`. It reads SimplifyJobs' public
   `listings.json` files for Summer2027-Internships and New-Grad-Positions. It keeps active Greenhouse, Lever and
   Ashby postings in the US from the last 45 days, at most 2 per employer and a seeded 120 per ATS. It excludes every
   benchmark set's employers. It writes `jobs.csv` and the runner corpus `corpus.json`. Keep both outside git, in
   `~/Library/Application Support/applypilot/keyer-data/overnight/`.
2. **Run** with `keyer/ops/overnight_run.sh <clean checkout> <head sha> <runtime sha256> <out-root>`. It works like
   `run_dev3.sh`, over `corpus.json`. `keyer/ops/launch_overnight.sh` is the Nov 1 launcher. Start it with `nohup … &`
   so it outlives your shell. It writes `started.txt` and `ended.txt`, and runs the telemetry step at the end. Edit
   its head, hash and checkout before you reuse it.
3. **Telemetry** with `python3 -I keyer/ops/telemetry.py <out-root> [<publish-dir>]`. It writes `telemetry.csv` (one
   row per posting), `telemetry.json` and `summary.md`. Those cover outcomes, fields verified per ATS, why fields
   were left for review, writes that didn't verify, and pipeline errors.

The Nov 1 baseline (head `4c89324`) is in `docs/codex-takeover/overnight-20261101/summary.md`, and its raw rows are
in `keyer-data/overnight/runs/sweep-4c89324/`. For a before-and-after, rerun the same `corpus.json` at the new head.
Some postings will have closed since, so compare per-ATS rates on the postings that loaded both times.

## The real applicant (not a measurement)

His ten staged real postings and the helper the ApplyPilot session used to fill them in his Chrome are in
`CodexWork/claude-managed/applypilot-assist/` (`STAGED-20261102.md`, `assist.py`). A real fill uses his profile and
his tailored résumé. Submitting stays off until he types his go in the session doing it.

## Older scripts

`keyer/ops/run_postings*.sh`, `score_v3.py`, `rehearse_v3.sh`, `wait_*.sh` and `watch_mock.sh` are from the DEV-2
runs (Oct 30–31). They're kept for the record. Some still name the old worktree paths.
