# Autonomous tracker projection qualification
- Source: `codex/autonomous-tracker-projection-20261105` at frozen `094613433c8d03caa01c6575b82a1cfc14077dea` (source validation only; no Mac/app admission or transaction authority).
- Environment: Python 3.11.15; cryptography 50.0.2; Playwright 1.64.1; pytest 9.0.3; Ruff 0.15.12; isolated fictional `APPLYPILOT_DIR`, bytecode disabled, failing keyring, `APPLYPILOT_KEYCHAIN` unset, root and `src` on `PYTHONPATH`.
- Pytest command: `python3.11 -m pytest -q tests/test_autonomous_response_planning.py::test_tracker_keeps_autonomous_value_in_plan_without_confirming_it tests/test_copilot.py::test_plan_binds_facts_tracks_only_drafts_and_requires_review tests/test_copilot.py::test_tracking_preserves_unlabelled_control_identity`.
- Pytest result: 3 collected, 3 passed in 2.51s; 2026-11-05T05:18:09Z–05:18:13Z UTC.
- Ruff: `python3.11 -m ruff check --select E4,E7,E9,F src/applypilot/copilot/service.py` and `python3.11 -m ruff check tests/test_autonomous_response_planning.py`; both passed.
- Whitespace: `git diff --check` passed.
- Assertions: draft plus unconfirmed no-value placeholder persisted; immutable plan bytes/provenance retained; repeat tracking returned one canonical record.
- Material failure history: original 30-case Cloud C2 passed strict TLS, then stopped at posting 13 with `CapturedAnswer` `ValueError` for an unconfirmed supplied value; this focused qualification had no material failures.
