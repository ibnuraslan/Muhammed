#!/bin/bash
# Fallback when no helper sessions start: render ranges 2-4 here in sequence, skipping any range whose segment a helper already pushed.
HERE="$(cd "$(dirname "$0")/.." && pwd)"
for R in ${RANGES:-"699 1395" "1397 2093" "2095 2791"}; do
  set -- $R
  if gh api "repos/ibnuraslan/muhammed/contents/blender/WTF-015_v201/segments/seg_$1_$2.mkv?ref=claude/wtf-015-v201" --jq .name >/dev/null 2>&1; then
    echo "SKIP $1-$2 (pushed by a helper)"; continue; fi
  [ -f "$HERE/segments/seg_$1_$2.mkv" ] && { echo "HAVE $1-$2"; continue; }
  THREADS=4 "$HERE/render_range.sh" $1 $2
done
echo QUEUE_DONE
