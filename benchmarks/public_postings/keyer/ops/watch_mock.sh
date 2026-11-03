#!/bin/zsh
# Rerun ApplyPilot's engine on the mock ATS once its branch head moves; exit after one run (or after 6 hours).
set -u
export PYTHON_KEYRING_BACKEND=keyring.backends.fail.Keyring   # review 10-31 01:54, ruling 3
C=/Users/sulaymanbowles/Projects/CodexWork/applypilot-coverage-20261028
W=/Users/sulaymanbowles/Projects/CodexWork/applypilot-keyer-20261030
PY="$HOME/Library/Application Support/applypilot/assist-venv/bin/python"
A=/Users/sulaymanbowles/Projects/CodexWork/claude-managed/applypilot-assist/assist.py
START=$(git -C $C rev-parse --short HEAD); echo "watching from $START at $(date +%H:%M)"
for i in {1..72}; do
  sleep 300
  H=$(git -C $C rev-parse --short HEAD)
  [ "$H" = "$START" ] && continue
  sleep 120   # let a burst of commits land
  H=$(git -C $C rev-parse --short HEAD)
  while (( $(sysctl -n vm.loadavg | awk '{print int($2)}') >= 20 )); do sleep 30; done
  M="$HOME/Library/Application Support/applypilot/keyer-data/runs/mock-$H"; mkdir -p "$M"
  echo "head moved to $H at $(date +%H:%M); running mock"
  cd $W && "$PY" batch/mock_ats/e2e_demo.py --job-pages --no-submit --out "$M" --fill-cmd "'$PY' '$A' afill-url {url} --employer {employer} --title {title} --location {location} offline --fictional --headless --result {out}" > "$M/demo.log" 2>&1 < /dev/null
  echo "head after run: $(git -C $C rev-parse --short HEAD)"; grep -E "right|automatic:|should" "$M/demo.log"
  exit 0
done
echo "no new head in 6 hours"
