#!/bin/bash
# b.blend -> monitor pictures -> retime to VO -> NLA strips -> package into SpiderBiteShot_v002
set -e
W=/tmp/claude-0/s/940746077055/scratchpad/work2; B=/opt/blender/blender-5.2.2-linux-x64/blender; P=/home/user/Muhammed/blender/SpiderBiteShot_v002
cd $W
$B -b b.blend --python $P/scripts/04_monitor.py -- $W/tex $W/c.blend > mon.log 2>&1; grep -q MONITOR_DONE mon.log || { echo MON_FAIL; exit 1; }
$B -b c.blend --python /home/user/Muhammed/blender/pipeline/retime_to_vo.py -- $P/SpiderBiteShot_v002.anchors.json $P/SpiderBiteShot_v002_VO.mp3 $W/d.blend > rt.log 2>&1; ls -la d.blend
$B -b d.blend --python $P/scripts/06_retime.py -- $P/SpiderBiteShot_v002.anchors.json $W/e.blend > rt2.log 2>&1; ls -la e.blend
$B -b e.blend --python $P/scripts/07_repair.py -- $W/e2.blend > rep2.log 2>&1; grep -q REPAIR_DONE rep2.log || { echo REPAIR_FAIL; exit 1; }; grep REPAIR rep2.log
cd $P && $B -b $W/e2.blend --python scripts/03_package.py -- $P > $W/pk.log 2>&1; grep -E "PACKED" $W/pk.log; ls -la $P/*.blend
echo FINISH_OK
