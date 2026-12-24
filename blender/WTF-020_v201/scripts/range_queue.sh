#!/bin/bash
# Render the remaining split ranges here, one after another, skipping a range whose segment a helper already pushed.
HERE="$(cd "$(dirname "$0")/.." && pwd)"
for R in "1489 1980" "993 1487" "497 991"; do
  set -- $R
  if gh api "repos/ibnuraslan/muhammed/contents/blender/WTF-020_v201/segments/seg_$1_$2.mkv?ref=claude/wtf-020-v201" --jq .size >/dev/null 2>&1; then
    echo "SKIP $1-$2 (helper pushed it)"; continue; fi
  echo "RANGE $1-$2 start $(date -u +%H:%M)"; "$HERE/render_range.sh" $1 $2
done
echo QUEUE_DONE
