#!/bin/bash
# Fallback when no helper sessions start: render ranges 2-4 here in sequence, skipping any range whose segment a helper already pushed.
HERE="$(cd "$(dirname "$0")/.." && pwd)"
for R in ${RANGES:-"521 1039" "1041 1559" "1561 2077"}; do
  set -- $R
  if gh api "repos/ibnuraslan/muhammed/contents/blender/WTF-012_v201/segments/seg_$1_$2.mkv?ref=claude/wtf-012-v201" --jq .name >/dev/null 2>&1; then
    echo "SKIP $1-$2 (pushed by a helper)"; continue; fi
  THREADS=4 "$HERE/render_range.sh" $1 $2
done
echo QUEUE_DONE
