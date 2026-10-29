#!/usr/bin/env bash
# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
#
# One-command guarded re-measure for the personal Codex Cloud VM:
#   bash benchmarks/public_postings/remeasure_cloud.sh <number> <expected-runtime-sha256>
# Installs prerequisites, verifies them, runs the strict-TLS launcher once with
# the original v1 applicant/expectations by default. Pass v2 as the third
# argument for the richer fixture; network/uploads still remain disabled.
# Never run on the Mac. Nothing is submitted; see run_cloud_hosted.py.
set -euo pipefail
N=${1:?re-measure number}
EXPECTED=${2:?expected runtime tree sha256}
MODE=${3:-v1}
RUNNER_OPTIONS=()
if [ "$MODE" = v2 ]; then
  RUNNER_OPTIONS=(--applicant benchmarks/public_postings/synthetic-applicant-v2.json --expectations v2)
elif [ "$MODE" != v1 ]; then
  echo "measurement must be v1 or v2" >&2; exit 2
fi
cd "$(git rev-parse --show-toplevel)"
[ "$(uname -s)" = Linux ] || { echo "Cloud VM only" >&2; exit 2; }
SUDO=""; [ "$(id -u)" -ne 0 ] && SUDO=sudo
$SUDO apt-get update -qq
$SUDO apt-get install -y -qq libnss3-tools
command -v certutil >/dev/null || { echo "certutil missing after install" >&2; exit 3; }
python -m pip install -q -e '.[dev]'
python -m playwright install --with-deps chromium
python - <<'PY'
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    print("chromium", browser.version)
    browser.close()
PY
OUT=/tmp/applypilot-remeasure-$N
TRANSFER=docs/validation/remeasure-$N-transfer
REPORT=docs/validation/APPLYPILOT_REMEASURE_$N.md
set +e
python benchmarks/public_postings/run_cloud_hosted.py --output-dir "$OUT" --transfer-dir "$TRANSFER" \
  --expected-runtime-hash "$EXPECTED" "${RUNNER_OPTIONS[@]}"
CODE=$?
set -e
# Retain the complete lossless bundle in the export. package_hosted enforces
# the reviewed 800KB cap; hashes without recoverable rows are not acceptance.
(cd benchmarks/public_postings && python summarize_remeasure.py --number "$N" --output-dir "$OUT" \
  --transfer-dir "../../$TRANSFER" --report "../../$REPORT" --exit-code "$CODE")
# The launcher's status is the result: a failed TLS, safety or correctness gate is a failed re-measure.
exit "$CODE"
