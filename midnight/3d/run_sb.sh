#!/bin/bash
# Render storyboard key frames, one Blender process per shot (a failing shot doesn't stop the batch).
#   OUT=... ./run_sb.sh sb_p1.py P1-01 P1-02 ...   (no IDs = every shot in the file)
SCRIPT=$1; shift
cd "$(dirname "$0")"
IDS="$@"
if [ -z "$IDS" ]; then IDS=$(python3 -c "import re;print(' '.join(sorted(set(re.findall(r'\"(P\d-\d\d)\": ', open('$SCRIPT').read())))))"); fi
mkdir -p "$OUT"
for s in $IDS; do
  SHOT=$s blender -b --python $SCRIPT > "$OUT/$s.log" 2>&1
  r=$(grep -E "^LUMA" "$OUT/$s.log" || grep -E "Error|rror:" "$OUT/$s.log" | grep -vE "CUEW|EGL" | tail -1)
  echo "$s: ${r:-done}"
done
