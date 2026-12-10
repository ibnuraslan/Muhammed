#!/bin/bash
# settle_hands.sh IN.blend OUT.blend [WORKDIR]
# 04c_clear_hands, then up to 4 x (finger_scan 450-1830 -> 04_fix_hands push) until no fingertip is inside.
# OUT is always a file that was SCANNED: the loop keeps the best scanned file and stops when a round gets worse.
set -e
W=${3:-$(pwd)}; B=/opt/blender/blender-5.2.2-linux-x64/blender; S=$(cd "$(dirname "$0")" && pwd)
cd $W
$B -b --factory-startup $1 --python $S/04c_clear_hands.py -- st_0.blend 2>&1 | grep -E "CLEAR|Error|Trace"
cur=st_0.blend; best=""; bestn=999999
for i in 1 2 3 4; do
  $B -b --factory-startup $cur --python $S/finger_scan.py -- st_$i.json 1 450 1830 > st_$i.log 2>&1
  n=$(python3 -c "import json;print(json.load(open('st_$i.json'))['summary']['inside'])")
  echo "ROUND $i $cur inside=$n"
  if [ "$n" -lt "$bestn" ]; then best=$cur; bestn=$n; else break; fi
  if [ "$n" = "0" ]; then break; fi
  $B -b --factory-startup $cur --python $S/04_fix_hands.py -- st_$i.json st_f$i.blend > st_f$i.log 2>&1
  cur=st_f$i.blend
done
cp $best $2; echo "SETTLED -> $2 from $best (inside $bestn)"
