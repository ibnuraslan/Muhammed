#!/usr/bin/env bash
# usage: queue_ranges.sh "A B" "C D" ...  render each split range here with 2 threads unless a helper already pushed its segment.
cd "$(dirname "$0")/.."
for R in "$@"; do
  set -- $R
  git -C /home/user/Muhammed fetch -q origin claude/wtf-004-v201 2>/dev/null
  if git -C /home/user/Muhammed cat-file -e FETCH_HEAD:blender/WTF-004_v203/segments/seg_$1_$2.mkv 2>/dev/null; then echo "SKIP $1-$2 (helper)"; continue; fi
  [ -f segments/seg_$1_$2.mkv ] && { echo "HAVE $1-$2"; continue; }
  [ -d segments/frames_$1_$2 ] && [ -f segments/frames_$1_$2/.claimed ] && { echo "CLAIMED $1-$2"; continue; }
  mkdir -p segments/frames_$1_$2 && touch segments/frames_$1_$2/.claimed
  echo "RENDER $1-$2 $(date -u +%H:%M)"; THREADS=2 bash render_range.sh $1 $2
done
echo QUEUE_DONE $(date -u +%H:%M)
