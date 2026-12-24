#!/bin/bash
# render_preview.sh FILM.blend OUTDIR [SPP=6] : 30 fps preview (odd film frames) at 540x960, one 4-thread process (memory)
B=$1; OUT=$2; SPP=${3:-6}; mkdir -p $OUT
/opt/blender/blender-5.2.2-linux-x64/blender -b $B -t 4 --python $(dirname $0)/queue_render.py -- $OUT 2 $SPP 0 >> $OUT/render.log 2>&1
echo PREVIEW_ALL_DONE >> $OUT/render.log
