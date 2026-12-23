#!/bin/bash
# chain from a stage: key Prefix start(s3|s4|s5|s6)
S=/tmp/claude-0/s/115549059715/scratchpad; B="/opt/blender/blender-5.2.2-linux-x64/blender -b --python-exit-code 1"; k=$1; P=$2; st=$3; W=$S/work/$k; cd $W
run() { $B -P $S/pipe/$1 -- "${@:2}" > ${1%.py}.log 2>&1 || { echo "$k $1 FAIL"; exit 1; }; }
case $st in
 s3) run s3_rig.py $W/sface_c.blend $W/s3.blend $P $W/char.json $W/s2.blend ;&
 s4) run s4_unfuse.py $W/s3.blend $W/s4.blend $P $W/char.json ;&
 s5) run s5_final.py $W/s4.blend $W/s5.blend $P $W/char.json ;&
 s6) run s6_tools.py $W/s5.blend $W/${P}_rig.blend $P $W/char.json ;;
esac
echo "$k CHAIN OK from $st"
