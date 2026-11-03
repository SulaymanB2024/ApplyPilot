#!/bin/zsh
O="$HOME/Library/Application Support/applypilot/keyer-data/overnight"; R="$O/runs/sweep-4c89324"; PUB=/Users/sulaymanbowles/Projects/CodexWork/claude-managed/applypilot-assist/overnight-20261101
mkdir -p "$R"; date "+%Y-%m-%d %H:%M:%S" > "$R/started.txt"; rm -f "$R/ended.txt"
"$O/overnight_run.sh" /Users/sulaymanbowles/Projects/CodexWork/applypilot-confirm97-score-4c89324 \
  4c89324affe1d388ad47f33bbae48e55ff2706df 142e2aafa4c77fcd334564e3a25132b7f30a1218e7747d7477f871c0e885eaf9 "$R" > "$R/driver.log" 2>&1
code=$?
python3 -I "$O/telemetry.py" "$R" "$PUB" > "$R/telemetry.log" 2>&1
echo "exit $code" > "$R/ended.txt"; date "+%Y-%m-%d %H:%M:%S" >> "$R/ended.txt"
