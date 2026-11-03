#!/bin/zsh
# Black-box DEV-2 check run at ApplyPilot's pinned head, one posting at a time, ApplyPilot's exact flags.
# usage: run_postings.sh <out-root> <ats>:<benchmark_id> ...
set -u
PY="$HOME/Library/Application Support/applypilot/assist-venv/bin/python"
# Review 10-31 01:54, ruling 3: no ApplyPilot run touches the Keychain (no prompt on his screen; no key, as before).
export PYTHON_KEYRING_BACKEND=keyring.backends.fail.Keyring
S=/Users/sulaymanbowles/Projects/CodexWork/applypilot-dev2-score-01089d3
RUNTIME=720a361a7ba76f03129e1b6455bdf569837abd5cfd98759760518bc2a06aa6d5
typeset -A SHA
SHA[greenhouse]=672b025b2760f3e2792f799bc750655da9720ece241a21a2b0a0783ce7247a90
SHA[lever]=12d4c3c0514495d07ba34872443f6dcd9947221a1106373887e434c2c10109b7
SHA[ashby]=404bea90ea2d9d8692d55ae7d8116a81e6fa63854f1cda31deb703b52726d784
OUT=$1; shift
cd "$S" || exit 1
[ "$(git rev-parse HEAD)" = 01089d375329988875e90feef7156bc0dc2d8974 ] || { echo "head moved"; exit 1; }
for item in "$@"; do
  ats=${item%%:*}; id=${item#*:}
  [ -s "$OUT/$id/hosted-results.synthetic.json" ] && { echo "skip $id (done)"; continue; }
  while (( $(sysctl -n vm.loadavg | awk '{print int($2)}') >= 20 )); do sleep 30; done   # 1-minute load under 20
  mkdir -p "$OUT/$id"
  echo "== $(date +%H:%M:%S) $ats $id"
  PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$S/src" timeout -k 15 420 "$PY" benchmarks/public_postings/run_hosted.py \
    --output-dir "$OUT/$id" --expected-runtime-hash $RUNTIME \
    --set custom --corpus "benchmarks/public_postings/dev2/check/$ats/captures.json" --corpus-sha256 ${SHA[$ats]} \
    --applicant benchmarks/public_postings/synthetic-applicant-v2.json \
    --synthetic-documents --typeahead-allowlist --after-approval --navigation-timeout-ms 60000 \
    --benchmark-id "$id" > "$OUT/$id/run.log" 2>&1
  echo "   exit $? $(date +%H:%M:%S)"
done
echo "== done $(date +%H:%M:%S)"
