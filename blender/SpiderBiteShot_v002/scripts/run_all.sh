#!/bin/bash
# full rebuild: build -> animate (+CG, camera) -> monitor pictures. Usage: run_all.sh <work_dir> <vo.mp3|none>
set -e
S=$(cd "$(dirname "$0")" && pwd); W=$1; VO=${2:-none}
B=/opt/blender/blender-5.2.2-linux-x64/blender
A=/tmp/claude-0/s/940746077055/scratchpad
$B -b --python $S/01_build.py -- $A/models/glb $A/ph $W/a.blend > $W/build.log 2>&1
grep -q BUILD_DONE $W/build.log || { grep -E "Traceback|Error" -A3 $W/build.log | head -20; exit 1; }
$B -b $W/a.blend --python $S/02_animate.py -- $VO $W/b.blend > $W/anim.log 2>&1
grep -q ANIM_DONE $W/anim.log || { grep -E "Traceback|Error" -A3 $W/anim.log | grep -v GRIP | head -20; exit 1; }
mkdir -p $W/tex
$B -b $W/b.blend --python $S/04_monitor.py -- $W/tex $W/c.blend > $W/mon.log 2>&1
grep -q MONITOR_DONE $W/mon.log || { grep -E "Traceback|Error" -A3 $W/mon.log | head -20; exit 1; }
echo RUN_ALL_OK
