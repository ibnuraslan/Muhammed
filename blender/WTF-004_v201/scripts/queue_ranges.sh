#!/usr/bin/env bash
# Render the remaining split ranges here, skipping any whose segment a helper has pushed to the branch.
cd "$(dirname "$0")/.."
for R in "1509 2010" "1007 1507" "505 1005"; do
  set -- $R
  git -C /home/user/Muhammed fetch -q origin claude/wtf-004-v201 2>/dev/null
  if git -C /home/user/Muhammed cat-file -e FETCH_HEAD:blender/WTF-004_v201/segments/seg_$1_$2.mkv 2>/dev/null; then echo "SKIP $1-$2 (helper)"; continue; fi
  [ -f segments/seg_$1_$2.mkv ] && { echo "HAVE $1-$2"; continue; }
  echo "RENDER $1-$2 $(date -u +%H:%M)"; THREADS=4 bash render_range.sh $1 $2
done
echo QUEUE_DONE $(date -u +%H:%M)
