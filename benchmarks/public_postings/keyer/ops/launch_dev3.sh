#!/bin/zsh
A="$HOME/Library/Application Support/applypilot/keyer-data"; R="$A/runs/dev3-df310a6"
mkdir -p "$R"; date "+%Y-%m-%d %H:%M:%S" > "$R/started.txt"; rm -f "$R/ended.txt"
"$A/run_dev3.sh" /Users/sulaymanbowles/Projects/CodexWork/applypilot-confirm97-score-4c89324 \
  df310a6915828e9c8dd86ed7820eb1e735b2291f 8764c311f4810d4d2f63daf0d583c8dc5ab7527f55dd09459ddbf5823f3f96a3 "$R" > "$R/driver.log" 2>&1
echo "exit $?" > "$R/ended.txt"; date "+%Y-%m-%d %H:%M:%S" >> "$R/ended.txt"
