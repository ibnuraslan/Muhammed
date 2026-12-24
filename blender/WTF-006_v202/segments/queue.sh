#!/bin/bash
# render ranges here in order 1,4,3,2; skip a range a helper already pushed (segments/seg_A_B.mkv on the remote branch)
cd "$(dirname "$0")/.."
for R in "1 409" "1231 1640" "821 1229" "411 819"; do
  set -- $R; A=$1; Z=$2; [ $((A % 2)) -eq 0 ] && A=$((A + 1))
  git fetch -q origin claude/wtf-006-v201 2>/dev/null
  if git cat-file -e FETCH_HEAD:blender/WTF-006_v201/segments/seg_${A}_${Z}.mkv 2>/dev/null; then echo "SKIP $A $Z (helper pushed)"; continue; fi
  echo "START $A $Z $(date -u +%H:%M)"; ./render_range.sh $1 $2; echo "DONE $A $Z $(date -u +%H:%M)"
done
echo ALLDONE
