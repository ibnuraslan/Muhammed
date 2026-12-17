#!/bin/bash
# Rebuild the environment chain: set -> roadtime -> assemble -> interior -> lookdev -> camera
set -e
B=/opt/blender/blender-5.2.2-linux-x64/blender
D=$(cd "$(dirname "$0")" && pwd)
W=${1:-/tmp/claude-0/s/267479545901/scratchpad/build}
A=${2:-$D/../assets/assets_v102.blend}
T=${T:-3}
cd $D
$B -b --factory-startup -t $T --python 01_set.py -- $W/set.blend 2>&1 | grep -E "_OK|Error|Traceback" 
$B -b $W/set.blend -t $T --python 02_roadtime.py -- $W/rt.blend 2>&1 | grep -E "_OK|Error|Traceback"
$B -b $W/rt.blend -t $T --python 03_assemble.py -- $A $W/asm.blend 2>&1 | grep -E "_OK|TRAFFIC|Error|Traceback|MISSING"
$B -b $W/asm.blend -t $T --python 03c_dress.py -- $D/../assets/assets_dress.blend $W/dress.blend 2>&1 | grep -E "_OK|DRESS have|Error|Traceback"
$B -b $W/dress.blend -t $T --python 04_interior.py -- $W/int.blend 2>&1 | grep -E "_OK|Error|Traceback"
$B -b $W/int.blend -t $T --python 05_lookdev.py -- $W/look.blend 2>&1 | grep -E "_OK|Error|Traceback"
$B -b $W/look.blend -t $T --python 06_camera.py -- $W/env.blend 2>&1 | grep -E "_OK|Error|Traceback"
