#!/bin/zsh
# Exit once free disk is at least 25.3 GB (the 25 GB floor plus room for the worktree and run outputs), or after 6 hours.
set -u
for i in {1..180}; do
  free=$(df -k / | tail -1 | awk '{printf "%.1f", $4/1024/1024}')
  (( free >= 25.3 )) && { echo "free disk $free GB at $(date +%H:%M)"; exit 0; }
  sleep 120
done
echo "still under the floor after 6 hours: $free GB"
