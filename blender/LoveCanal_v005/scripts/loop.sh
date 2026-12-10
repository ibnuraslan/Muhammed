#!/bin/bash
# local finger loop: scan only the current on-screen fault frames (+-8, step 1), fix hands, then curl fingers.
# usage: loop.sh IN.blend SCAN.json ROUNDS   (run from LoveCanal_v005)
B=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}; IN=$1; SCAN=$2; N=${3:-3}; W=work
for r in $(seq 1 $N); do
  python3 - "$SCAN" $W/frames_$r.json <<'PY'
import json, sys
d = json.load(open(sys.argv[1])); fr = set()
for x in d["records"]:
    if x["onscreen"] and x["status"] != "OK":
        fr.update(range(x["frame"] - 8, x["frame"] + 9))
json.dump(sorted(f for f in fr if 1 <= f <= 1966), open(sys.argv[2], "w")); print("round frames", len(fr))
PY
  $B -b $IN -P scripts/finger_scan.py -- $W/lscan_$r.json 1 frames=$W/frames_$r.json 2>&1 | grep FINGER_SCAN
  $B -b $IN -P scripts/12_finger_fix.py -- $W/lscan_$r.json $W/loop_h$r.blend 3 keep_contact 2>&1 | grep -E "saved|Trace"
  $B -b $W/loop_h$r.blend -P scripts/23_finger_curl.py -- $W/lscan_$r.json $W/loop_c$r.blend 2>&1 | grep -E "saved|Trace"
  $B -b $W/loop_c$r.blend -P scripts/finger_scan.py -- $W/lscan_after_$r.json 1 frames=$W/frames_$r.json 2>&1 | grep FINGER_SCAN
  IN=$W/loop_c$r.blend; SCAN=$W/lscan_after_$r.json
done
echo "LOOP_DONE $IN"
