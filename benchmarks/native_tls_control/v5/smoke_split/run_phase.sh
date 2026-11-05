#!/bin/bash
set -euo pipefail
unset APPLYPILOT_KEYCHAIN APPLYPILOT_HOME APPLYPILOT_PROFILE CHROME_USER_DATA_DIR
unset OPENAI_API_KEY ANTHROPIC_API_KEY GOOGLE_API_KEY GEMINI_API_KEY MISTRAL_API_KEY
unset COHERE_API_KEY GROQ_API_KEY TOGETHER_API_KEY CAPSOLVER_API_KEY
export PYTHON_KEYRING_BACKEND=keyring.backends.fail.Keyring
CAPTURE_PACKAGE_DIR=/tmp/unseen97-v5-private
case "${1:-}" in
  smoke)
    exec python3.11 -I "$CAPTURE_PACKAGE_DIR/capture_readonly.py" \
      --cohort "$CAPTURE_PACKAGE_DIR/cohort.json" \
      --authorization "$CAPTURE_PACKAGE_DIR/authorization.json" \
      --phase smoke --out "$CAPTURE_PACKAGE_DIR/smoke"
    ;;
  full)
    exec python3.11 -I "$CAPTURE_PACKAGE_DIR/capture_readonly.py" \
      --cohort "$CAPTURE_PACKAGE_DIR/cohort.json" \
      --authorization "$CAPTURE_PACKAGE_DIR/authorization-full-approved.json" \
      --phase full --continue-from "$CAPTURE_PACKAGE_DIR/smoke" \
      --out "$CAPTURE_PACKAGE_DIR/continuation"
    ;;
  *) exit 64 ;;
esac
