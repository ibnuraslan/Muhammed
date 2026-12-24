#!/bin/bash
# Renders ranges 1-4 here in order, skipping any range whose segment already exists (pushed by a helper and pulled).
HERE="$(cd "$(dirname "$0")/.." && pwd)"
for R in "1 463" "465 927" "929 1391" "1393 1855"; do
  set -- $R
  cd /home/user/Muhammed && git pull -q --no-rebase origin claude/wtf-019-v201 2>/dev/null || true
  if [ -f "$HERE/segments/seg_$1_$2.mkv" ]; then echo "SKIP $1-$2 (segment present)"; continue; fi
  "$HERE/render_range.sh" $1 $2
done
echo QUEUE_DONE
