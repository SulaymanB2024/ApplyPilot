#!/bin/zsh
# DEV-2 check run 2 rehearsal (review 10-31 04:32): mechanics only, no score. Then the securityd log for its window.
set -u
P="$HOME/Library/Application Support/applypilot/keyer-data"
OUT="$P/runs/dev2-check-0f03737-rehearsal"; mkdir -p "$OUT"
START=$(date "+%Y-%m-%d %H:%M:%S"); echo "start $START"
"$P/run_postings_v3.sh" "$OUT" greenhouse:d2c-g14 greenhouse:d2c-g19 lever:d2c-l08 lever:d2c-l10 lever:d2c-l13 ashby:d2c-a10 ashby:d2c-a11 ashby:d2c-a21 | tee "$OUT/driver.log"
END=$(date "+%Y-%m-%d %H:%M:%S"); echo "end $END"
echo "postings finished: $(grep -c '^   exit ' "$OUT/driver.log"); timeouts (exit 124/137): $(grep -cE '^   exit (124|137) ' "$OUT/driver.log" || true)"
log show --start "$START" --end "$END" --predicate 'process == "securityd" OR process == "SecurityAgent"' 2>/dev/null > "$OUT/securityd.log"
echo "securityd/SecurityAgent lines: $(wc -l < "$OUT/securityd.log"); 'keychain prompt' lines: $(grep -ci 'keychain prompt' "$OUT/securityd.log")"
