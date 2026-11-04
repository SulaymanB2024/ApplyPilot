# ApplyPilot: notes for agents

Codex owns this project as of Nov 3, 2026. Start with [docs/codex-takeover/README.md](docs/codex-takeover/README.md):
it covers where everything is, Sulayman's standing decisions, the measurement, the runbook and the problem list in fix
order.

Rules that apply to every change:
- Push to the `fork` remote (SulaymanB2024/ApplyPilot) only, never `origin` (upstream, AGPL-3.0).
- A real application is submitted only after Sulayman's go, typed by him in the session that submits. No accounts,
  logins or inbox access without his OK. Never solve a CAPTCHA.
- Browsers run headless. Every Chrome or Playwright launch passes `--use-mock-keychain --password-store=basic`. Runs
  set `PYTHON_KEYRING_BACKEND=keyring.backends.fail.Keyring` and unset `APPLYPILOT_KEYCHAIN`.
- His profile, answers and résumé stay out of git. So does Simplify's data.
- Whoever writes the fill path doesn't open the Sealed-2 keys. They live only on `claude/keyer-20261030`
  ([docs/codex-takeover/MEASUREMENT.md](docs/codex-takeover/MEASUREMENT.md#sealed-2)).
- Browser and full-suite checks run in Codex Cloud, using Python 3.11 to match
  `~/Library/Application Support/applypilot/assist-venv`; keep local work light.
- Cloud entrypoint: `python3.11 scripts/cloud_release_check.py --bootstrap -- -q`.
  Append focused pytest paths after `--`, or use `--preflight-only` for setup alone.
- On Linux, provision Chromium with its system libraries:
  `python -m playwright install --with-deps chromium`. Prove a headless launch
  with the required keychain/password flags before starting browser tests.
- Run tests from the checkout root with both it and `src` importable:
  `PYTHONPATH="$PWD:$PWD/src${PYTHONPATH:+:$PYTHONPATH}" python -m pytest -q`.
  Preserve the original assertions and any external launch-safety plugin.
- Public Cloud runs also preflight native HTTPS on an ATS host before a batch.
  If only Chromium rejects the platform's already-trusted managed CA, verify
  its origin and `CA:TRUE`, then import it into the disposable Linux NSS store
  with `certutil` SSL-CA trust `C,,`. Chromium 146+ uses
  `~/.local/share/pki/nssdb`, with an existing `~/.pki/nssdb` taking precedence.
  Preserve existing databases; never change the Mac's trust store or bypass
  certificate errors. An untrusted loopback certificate must still be rejected.
  Follow [Chromium's NSS guidance](https://chromium.googlesource.com/chromium/src/+/main/docs/linux/cert_management.md).
