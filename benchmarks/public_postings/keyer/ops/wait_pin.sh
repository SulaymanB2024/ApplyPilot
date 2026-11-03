#!/bin/zsh
# Exit when the review session posts about the 0f03737 pin, or ApplyPilot's head moves (mock rerun), or after 4 hours.
set -u
B=/Users/sulaymanbowles/Projects/CodexWork/claude-managed/BOARD.md
C=/Users/sulaymanbowles/Projects/CodexWork/applypilot-coverage-20261028
seen() { grep -E '^- 10-31 .*Review session' $B | grep -E '0f03737|DEV-2 check' | shasum | cut -c1-12; }
S0=$(seen); H0=$(git -C $C rev-parse --short HEAD); echo "waiting from $(date +%H:%M), head $H0"
for i in {1..80}; do
  sleep 180
  free=$(df -k / | tail -1 | awk '{printf "%.1f", $4/1024/1024}')
  [ "$(seen)" != "$S0" ] && { echo "review posted about the pin at $(date +%H:%M); free disk $free GB"; exit 0; }
  H=$(git -C $C rev-parse --short HEAD)
  [ "$H" != "$H0" ] && { echo "head moved to $H at $(date +%H:%M); free disk $free GB"; exit 0; }
done
echo "nothing in 4 hours; free disk $free GB"
