#!/usr/bin/env bash
# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
#
# One-command guarded re-measure for the personal Codex Cloud VM:
#   bash benchmarks/public_postings/remeasure_cloud.sh <number> <expected-runtime-sha256> [tuning|dev|sealed]
# A sealed run publishes per-ATS totals only; its per-control results stay in the VM.
# Installs prerequisites, verifies them, runs the strict-TLS launcher once with
# the v2 applicant and expectations, then writes a compact summary and report.
# Never run on the Mac. Nothing is submitted; see run_cloud_hosted.py.
set -euo pipefail
N=${1:?re-measure number}
EXPECTED=${2:?expected runtime tree sha256}
SET=${3:-tuning}
case "$SET" in tuning) PREFIX=remeasure; LABEL=REMEASURE ;; dev) PREFIX=dev; LABEL=DEV ;; sealed) PREFIX=sealed; LABEL=SEALED ;; *) echo "unknown set $SET" >&2; exit 2 ;; esac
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
OUT=/tmp/applypilot-$PREFIX-$N
TRANSFER=docs/validation/$PREFIX-$N-transfer
REPORT=docs/validation/APPLYPILOT_${LABEL}_$N.md
set +e
python benchmarks/public_postings/run_cloud_hosted.py --output-dir "$OUT" --transfer-dir "$TRANSFER" \
  --expected-runtime-hash "$EXPECTED" --applicant benchmarks/public_postings/synthetic-applicant-v2.json \
  --expectations v2 --synthetic-documents --typeahead-allowlist --after-approval --set "$SET"
CODE=$?
set -e
# Keep the Git export small: the lossless bundle stays in the VM, recorded by hash.
for big in "$TRANSFER"/hosted-evidence.tar.xz.base64; do
  [ -f "$big" ] && [ "$(stat -c %s "$big")" -gt 400000 ] && mv "$big" "$OUT/" || true
done
(cd benchmarks/public_postings && python summarize_remeasure.py --number "$N" --output-dir "$OUT" \
  --transfer-dir "../../$TRANSFER" --report "../../$REPORT" --exit-code "$CODE")
# The launcher's status is the result: a failed TLS, safety or correctness gate is a failed re-measure.
exit "$CODE"
