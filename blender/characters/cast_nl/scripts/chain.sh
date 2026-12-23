#!/bin/bash
# chain: s_face -> hairclean -> s3 -> s4 -> s5 -> s6   args: key Prefix
S=/tmp/claude-0/s/115549059715/scratchpad; B=/opt/blender/blender-5.2.2-linux-x64/blender; k=$1; P=$2; W=$S/work/$k; cd $W
$B -b --python-exit-code 1 -P $S/pipe/s_face.py -- $W/s2.blend $W/sface.blend $P $W/feat.json $W/char.json > sface.log 2>&1 || { echo "$k sface FAIL"; exit 1; }
$B -b --python-exit-code 1 -P $S/pipe/s2b_hairclean.py -- $W/sface.blend $W/sface_c.blend $P 3 > hc.log 2>&1 || { echo "$k hc FAIL"; exit 1; }
$B -b --python-exit-code 1 -P $S/pipe/s3_rig.py -- $W/sface_c.blend $W/s3.blend $P $W/char.json $W/s2.blend > s3.log 2>&1 || { echo "$k s3 FAIL"; exit 1; }
$B -b --python-exit-code 1 -P $S/pipe/s4_unfuse.py -- $W/s3.blend $W/s4.blend $P $W/char.json > s4.log 2>&1 || { echo "$k s4 FAIL"; exit 1; }
$B -b --python-exit-code 1 -P $S/pipe/s5_final.py -- $W/s4.blend $W/s5.blend $P $W/char.json > s5.log 2>&1 || { echo "$k s5 FAIL"; exit 1; }
$B -b --python-exit-code 1 -P $S/pipe/s6_tools.py -- $W/s5.blend $W/${P}_rig.blend $P $W/char.json > s6.log 2>&1 || { echo "$k s6 FAIL"; exit 1; }
echo "$k CHAIN OK"
