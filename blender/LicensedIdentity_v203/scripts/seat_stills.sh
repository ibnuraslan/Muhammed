#!/bin/bash
# seat_stills.sh BLEND OUT "SET RIG:ROOT:F" ... : one Blender process per job (memory grows per render inside one process)
B=$1; O=$2; shift 2
for J in "$@"; do set -- $J; timeout 900 /opt/blender/blender-5.2.2-linux-x64/blender -b $B -t 4 --python $(dirname $0)/seat_stills.py -- $O $1 $2 > /dev/null 2>&1 || echo "FAIL $J"; done
echo STILLS_DONE
