#!/bin/zsh
# DEV-3 score run (ApplyPilot dev3/PIN_LOG.md at 2a6651c; keyer PIN_LOG). Black box, one posting at a time, under the
# load gate, fail keyring backend, 420 s cap. Every pin is an argument and is checked; nothing has a default.
#
# usage: run_dev3.sh <checkout> <head-sha> <runtime-sha256> <out-root> [<ats>:<file>:<id> ...]
#   with no list, runs every posting of the five DEV-3 capture files (G 31, A 31, L 47).
set -u
[ $# -ge 4 ] || { sed -n '2,6p' "$0"; exit 2; }
CHECKOUT=$1 HEAD_SHA=$2 RUNTIME=$3 OUT=$4; shift 4
PY="$HOME/Library/Application Support/applypilot/assist-venv/bin/python"
export PYTHON_KEYRING_BACKEND=keyring.backends.fail.Keyring
unset APPLYPILOT_KEYCHAIN
typeset -A SHA
SHA[greenhouse/captures.json]=3a2f9f441d8a1bb44435f505ac09eb79f51344d81049d396b61834405a874535
SHA[greenhouse/captures-r1.json]=16c27790f7f15ba5669f4ac03a2fcffc4cdc0825ec9945530f5f9250330bd7d3
SHA[ashby/captures.json]=2d0d61eb1b20a006262e5bdb92bfcc6bc6b09ea126e6bcf2fe945a52d4128131
SHA[lever/captures.json]=3d4d168449a8ad71dbc2841a62d2ee9886bd78e80e2e7ed18c45c134c5d8cb1a
SHA[lever/captures-r1.json]=44baec3ba38ca81d22756a7355d068807a68a00590eb0999c2f6a65629fe03e3
cd "$CHECKOUT" || exit 1
[ "$(git rev-parse HEAD)" = "$HEAD_SHA" ] || { echo "head is not $HEAD_SHA"; exit 1; }
[ -z "$(git status --porcelain --untracked-files=no)" ] || { echo "checkout is dirty"; exit 1; }
for f in ${(k)SHA}; do
  [ "$(shasum -a 256 benchmarks/public_postings/dev3/$f | cut -c1-64)" = "${SHA[$f]}" ] || { echo "corpus $f does not match its pin"; exit 1; }
done
if [ $# -eq 0 ]; then
  for f in greenhouse/captures.json greenhouse/captures-r1.json ashby/captures.json lever/captures.json lever/captures-r1.json; do
    for id in $(python3 -I -c 'import json,sys; print(" ".join(p["benchmark_id"] for p in json.load(open(sys.argv[1]))["postings"]))' \
                "benchmarks/public_postings/dev3/$f"); do set -- "$@" "$f:$id"; done
  done
fi
echo "== $# postings at $HEAD_SHA, runtime $RUNTIME, $(date '+%Y-%m-%d %H:%M:%S')"
for item in "$@"; do
  f=${item%:*}; id=${item##*:}
  [ -s "$OUT/$id/hosted-results.synthetic.json" ] && { echo "skip $id (done)"; continue; }
  while (( $(sysctl -n vm.loadavg | awk '{print int($2)}') >= 20 )); do sleep 30; done   # 1-minute load under 20
  mkdir -p "$OUT/$id"
  echo "== $(date +%H:%M:%S) $f $id"
  PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$CHECKOUT/src" timeout -k 15 420 "$PY" benchmarks/public_postings/run_hosted.py \
    --output-dir "$OUT/$id" --expected-runtime-hash "$RUNTIME" \
    --set custom --corpus "benchmarks/public_postings/dev3/$f" --corpus-sha256 "${SHA[$f]}" \
    --applicant benchmarks/public_postings/synthetic-applicant-v3.json \
    --synthetic-documents --typeahead-allowlist --after-approval --navigation-timeout-ms 60000 \
    --benchmark-id "$id" > "$OUT/$id/run.log" 2>&1
  echo "   exit $? $(date +%H:%M:%S)"
done
echo "== done $(date +%H:%M:%S)"
