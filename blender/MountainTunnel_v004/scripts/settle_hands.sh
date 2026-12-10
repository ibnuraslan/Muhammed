#!/bin/bash
# settle.sh IN.blend OUT.blend : 04c, then up to 4 x (scan 450-1830 -> push) until no fingertip is inside
set -e
W=/tmp/claude-0/s/778647959496/scratchpad/work; B=/opt/blender/blender-5.2.2-linux-x64/blender; S=/home/user/Muhammed/blender/MountainTunnel_v004/scripts
cd $W
$B -b --factory-startup $1 --python $S/04c_clear_hands.py -- st_0.blend 2>&1 | grep -E "CLEAR|Error|Trace"
cur=st_0.blend
for i in 1 2 3 4; do
  $B -b --factory-startup $cur --python $S/finger_scan.py -- st_$i.json 1 450 1830 > st_$i.log 2>&1
  n=$(python3 -c "import json;print(json.load(open('st_$i.json'))['summary']['inside'])")
  echo "ROUND $i inside=$n"
  if [ "$n" = "0" ]; then break; fi
  $B -b --factory-startup $cur --python $S/04_fix_hands.py -- st_$i.json st_f$i.blend > st_f$i.log 2>&1
  grep -E "pushed" st_f$i.log | cut -c1-120
  cur=st_f$i.blend
done
cp $cur $2; echo "SETTLED -> $2 from $cur"
