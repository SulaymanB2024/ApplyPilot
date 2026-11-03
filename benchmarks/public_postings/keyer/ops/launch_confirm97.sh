#!/bin/zsh
A="$HOME/Library/Application Support/applypilot/keyer-data"; R="$A/runs/confirm97-4c89324"
mkdir -p "$R"; date "+%Y-%m-%d %H:%M:%S" > "$R/started.txt"; rm -f "$R/ended.txt"
"$A/run_confirm97.sh" /Users/sulaymanbowles/Projects/CodexWork/applypilot-confirm97-score-4c89324 \
  4c89324affe1d388ad47f33bbae48e55ff2706df 142e2aafa4c77fcd334564e3a25132b7f30a1218e7747d7477f871c0e885eaf9 \
  benchmarks/public_postings/synthetic-applicant-v3.json "$R" > "$R/driver.log" 2>&1
echo "exit $?" > "$R/ended.txt"; date "+%Y-%m-%d %H:%M:%S" >> "$R/ended.txt"
