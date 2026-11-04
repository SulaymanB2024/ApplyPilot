# Consent integration negative baseline
- Start: `3b90b6f82a134d43969ae9b40f18aaffd4dcf3ed`; checkout `/workspace/ApplyPilot`, imported `applypilot` from `/workspace/ApplyPilot/src`.
- Node: `tests/test_code_sample_scope.py::test_legacy_consent_choices_do_not_authorize_a_code_sample_or_submission`.
- Result: expected meaningful failure (`1 failed in 1.01s`; 2.221 wall seconds).
- Reason: legacy consent choices were preserved, but the code-sample field was incorrectly planned as ready with the generic GitHub profile instead of `needs_review` with no value.
- Isolation: Python 3.11, fake `APPLYPILOT_DIR`, fail-keyring, provider keys and `APPLYPILOT_KEYCHAIN` unset; no browser, model/CLI, real data/state, accounts, keys, or submission actions.
