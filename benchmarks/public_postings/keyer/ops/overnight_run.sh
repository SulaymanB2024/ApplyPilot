#!/bin/zsh
# Overnight telemetry sweep (Sulayman, 11-01 night). ApplyPilot's guarded hosted runner over the Simplify-built corpus:
# fictional applicant, headless, offline behind the fail-closed route, nothing typed reaches an employer, nothing is
# submitted, no accounts. Unscored (no key exists for these postings). One posting at a time under the load gate.
#
# usage: overnight_run.sh <checkout> <head-sha> <runtime-sha256> <out-root> [<id> ...]
set -u
[ $# -ge 4 ] || { sed -n '2,7p' "$0"; exit 2; }
CHECKOUT=$1 HEAD_SHA=$2 RUNTIME=$3 OUT=$4; shift 4
O="$HOME/Library/Application Support/applypilot/keyer-data/overnight"
CORPUS="$O/corpus.json"
CORPUS_SHA=$(shasum -a 256 "$CORPUS" | cut -c1-64)
PY="$HOME/Library/Application Support/applypilot/assist-venv/bin/python"
export PYTHON_KEYRING_BACKEND=keyring.backends.fail.Keyring   # no Keychain prompt, ever
unset APPLYPILOT_KEYCHAIN
cd "$CHECKOUT" || exit 1
[ "$(git rev-parse HEAD)" = "$HEAD_SHA" ] || { echo "head is not $HEAD_SHA"; exit 1; }
[ -z "$(git status --porcelain --untracked-files=no)" ] || { echo "checkout is dirty"; exit 1; }
if [ $# -eq 0 ]; then
  set -- $(python3 -I -c 'import json,sys; print(" ".join(p["benchmark_id"] for p in json.load(open(sys.argv[1]))["postings"]))' "$CORPUS")
fi
mkdir -p "$OUT"
echo "== $# postings at $HEAD_SHA, runtime $RUNTIME, corpus $CORPUS_SHA, $(date '+%Y-%m-%d %H:%M:%S')"
for id in "$@"; do
  [ -s "$OUT/$id/hosted-results.synthetic.json" ] && { echo "skip $id (done)"; continue; }
  while (( $(sysctl -n vm.loadavg | awk '{print int($2)}') >= 20 )); do sleep 30; done   # 1-minute load under 20
  mkdir -p "$OUT/$id"
  start=$(date +%s)
  echo "== $(date +%H:%M:%S) $id"
  PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$CHECKOUT/src" timeout -k 15 420 "$PY" benchmarks/public_postings/run_hosted.py \
    --output-dir "$OUT/$id" --expected-runtime-hash "$RUNTIME" \
    --set custom --corpus "$CORPUS" --corpus-sha256 "$CORPUS_SHA" \
    --applicant benchmarks/public_postings/synthetic-applicant-v3.json \
    --synthetic-documents --typeahead-allowlist --after-approval --navigation-timeout-ms 60000 \
    --benchmark-id "$id" > "$OUT/$id/run.log" 2>&1
  code=$?
  printf '{"exit": %d, "wall_s": %d, "started": %d}\n' $code $(( $(date +%s) - start )) $start > "$OUT/$id/meta.json"
  echo "   exit $code $(date +%H:%M:%S)"
done
echo "== done $(date +%H:%M:%S)"
