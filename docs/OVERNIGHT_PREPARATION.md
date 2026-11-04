# One overnight preparation session

Run this with the accepted installed Python in an already authorized execution
environment. Cloud system qualification uses its fictional applicant and isolated
data directory. The real private profile and résumé stay on the Mac.

```sh
python scripts/overnight_prepare.py start --hours 8 --app-dir /private/applypilot-session
python scripts/overnight_prepare.py status --session /private/applypilot-session/overnight/SESSION
python scripts/overnight_prepare.py stop --session /private/applypilot-session/overnight/SESSION
```

For Cloud qualification, add `--foreground` and keep the Cloud task active for
the entire session. Detachment cannot keep a container alive after its host task
ends. Verify the host's actual lifetime before using it for an overnight run.

The command detaches one finite session; it installs no recurring schedule.
Each child invokes only `autopilot run --prepare-only`, using the same installed
Python. Saved settings are preserved, account helpers are absent and submission
is disabled. The existing queue, tracker, per-job checkpoints and cycle lock
remain responsible for job identity and recovery.

The session ends after eight hours by default, or at its original deadline when
resumed with `start --session PATH`. It waits for normal memory pressure, load at
most twice the CPU count and five GiB free before starting a cycle. Completed
cycles refresh at most hourly by default. Failed cycles have three restart
attempts with bounded backoff. Status and private child logs survive the terminal
and chat. A child retains the session lock and its own wall-clock deadline if the
supervisor is killed. `stop` affects only that session's child process group.
An explicitly stopped or expired session cannot be revived by `--session`.

When Sulayman explicitly requests ignoring memory pressure, add
`--ignore-memory-pressure` to a **new** finite `start` window. This skips only
memory admission; disk, load, deadline, restart and preparation-only limits still
apply. The setting is stored in that window's `session.json` and inherited by its
resumption or exact-bound continuation. It cannot be added to an existing window
with `--session` or `--continue-stopped-session`; neither command extends an
expired deadline. The default still waits for normal memory pressure.

Inspect `status.json` for `running`, `waiting_for_resources`, `failed`, `stopped`
or `finished`. `finished` marks the bounded session's end; application completion
is established by the canonical queue/tracker and reviewed submission outcomes.
