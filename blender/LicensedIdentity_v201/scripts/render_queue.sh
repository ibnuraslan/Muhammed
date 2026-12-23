#!/bin/bash
# render_queue.sh OUTDIR SPP "RANGE|BLEND|TEXLIM" ... : one process per range (memory), 4 threads, skips existing frames
OUT=$1; SPP=$2; shift 2; mkdir -p $OUT
for JOB in "$@"; do
  IFS='|' read R B T <<< "$JOB"
  LI_TEXLIM=$T /opt/blender/blender-5.2.2-linux-x64/blender -b $B -t 4 --python $(dirname $0)/render_frames.py -- $OUT $SPP ${LI_RES:-540} $R >> $OUT/render.log 2>&1
done
echo QUEUE_ALL_DONE >> $OUT/render.log
