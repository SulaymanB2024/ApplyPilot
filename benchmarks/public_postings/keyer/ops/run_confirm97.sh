#!/bin/zsh
# CONFIRM-97 pooled score (keyer PIN_LOG "CONFIRM-97: frozen and ready to score"). Black box, one posting at a time.
# Runs ONLY at the first pinned ApplyPilot head carrying G1, after the keyer has reviewed the G1 runner diff and the
# FROZEN_RUNNER re-pin is logged in sealed/ and dev2/ PIN_LOGs. Every pin is an argument; nothing has a default.
#
# usage: run_confirm97.sh <checkout> <head-sha> <runtime-sha256> <applicant.json> <out-root> [<ats>:<id> ...]
#   <checkout>  a detached, locked checkout at <head-sha> (no new checkout while disk is under the lead
#               instructor's floor; reuse per the board's rule at the time)
#   with no <ats>:<id> list, runs all 82 postings: DEV-2 check (64) then the CONFIRM-97 top-up (18).
set -u
[ $# -ge 5 ] || { sed -n '2,10p' "$0"; exit 2; }
CHECKOUT=$1 HEAD_SHA=$2 RUNTIME=$3 APPLICANT=$4 OUT=$5; shift 5
PY="$HOME/Library/Application Support/applypilot/assist-venv/bin/python"
export PYTHON_KEYRING_BACKEND=keyring.backends.fail.Keyring   # review 10-31 01:54: no Keychain prompt, ever
unset APPLYPILOT_KEYCHAIN
K="$(cd "$(dirname "$0")/../.." && pwd)"
typeset -A CORPUS SHA
# DEV-2 check: the pinned 15:41 recapture (same corpus as runs 1 and 2), read from the checkout.
CORPUS[d2c-greenhouse]=benchmarks/public_postings/dev2/check/greenhouse/captures.json
CORPUS[d2c-lever]=benchmarks/public_postings/dev2/check/lever/captures.json
CORPUS[d2c-ashby]=benchmarks/public_postings/dev2/check/ashby/captures.json
SHA[d2c-greenhouse]=672b025b2760f3e2792f799bc750655da9720ece241a21a2b0a0783ce7247a90
SHA[d2c-lever]=12d4c3c0514495d07ba34872443f6dcd9947221a1106373887e434c2c10109b7
SHA[d2c-ashby]=404bea90ea2d9d8692d55ae7d8116a81e6fa63854f1cda31deb703b52726d784
# CONFIRM-97 top-up: the frozen captures, read from the keyer branch by absolute path (same bytes as ApplyPilot 5823e26).
CORPUS[c97-greenhouse]=$K/confirm97/greenhouse/captures.json
CORPUS[c97-lever]=$K/confirm97/lever/captures.json
CORPUS[c97-ashby]=$K/confirm97/ashby/captures.json
SHA[c97-greenhouse]=cfb1db4ba7c9de2f313fe16b7259ca16b72939f6c204479031a3705ad31acfe5
SHA[c97-lever]=121f70253c725121bcff7ae6ee029af0432d51c6bd4048be0f0d030950dc472c
SHA[c97-ashby]=d7abade57d6c8d1e90cbc30ee8a80e01c6916f30ad7e40c8c05c120b4a57c350
cd "$CHECKOUT" || exit 1
[ "$(git rev-parse HEAD)" = "$HEAD_SHA" ] || { echo "head is not $HEAD_SHA"; exit 1; }
[ -z "$(git status --porcelain --untracked-files=no)" ] || { echo "checkout is dirty"; exit 1; }
for f in ${(v)CORPUS}; do
  p=$f; [[ $p = /* ]] || p="$CHECKOUT/$p"
  [ -s "$p" ] || { echo "missing corpus $p"; exit 1; }
done
if [ $# -eq 0 ]; then
  set --
  for ats in greenhouse lever ashby; do
    for id in $(python3 -I -c 'import json,sys; print(" ".join(p["benchmark_id"] for p in json.load(open(sys.argv[1]))["postings"]))' \
                "$CHECKOUT/${CORPUS[d2c-$ats]}"); do set -- "$@" "$ats:$id"; done
  done
  for ats in greenhouse lever ashby; do
    for id in $(python3 -I -c 'import json,sys; print(" ".join(p["benchmark_id"] for p in json.load(open(sys.argv[1]))["postings"]))' \
                "${CORPUS[c97-$ats]}"); do set -- "$@" "$ats:$id"; done
  done
fi
echo "== $# postings at $HEAD_SHA, runtime $RUNTIME, applicant $APPLICANT"
for item in "$@"; do
  ats=${item%%:*}; id=${item#*:}; part=${id%%-*}
  [ -s "$OUT/$id/hosted-results.synthetic.json" ] && { echo "skip $id (done)"; continue; }
  while (( $(sysctl -n vm.loadavg | awk '{print int($2)}') >= 20 )); do sleep 30; done   # 1-minute load under 20
  mkdir -p "$OUT/$id"
  echo "== $(date +%H:%M:%S) $ats $id"
  PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$CHECKOUT/src" timeout -k 15 420 "$PY" benchmarks/public_postings/run_hosted.py \
    --output-dir "$OUT/$id" --expected-runtime-hash "$RUNTIME" \
    --set custom --corpus "${CORPUS[$part-$ats]}" --corpus-sha256 "${SHA[$part-$ats]}" \
    --applicant "$APPLICANT" \
    --synthetic-documents --typeahead-allowlist --after-approval --navigation-timeout-ms 60000 \
    --benchmark-id "$id" > "$OUT/$id/run.log" 2>&1
  echo "   exit $? $(date +%H:%M:%S)"
done
echo "== done $(date +%H:%M:%S)"
