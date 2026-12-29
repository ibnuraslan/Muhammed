#!/bin/bash
# render_preview.sh FILM.blend OUT_DIR F0 F1 [WORKERS=2]: 540x960, every 2nd frame (30 fps), 6 spp + OIDN, split over workers x 2 threads
B=/opt/blender/blender-5.2.2-linux-x64/blender; F=$1; OUT=$2; F0=$3; F1=$4; NW=${5:-2}
mkdir -p $OUT; N=$(( (F1 - F0) / NW ))
for w in $(seq 0 $((NW-1))); do
  a=$((F0 + w*N)); a=$(( a + ((a - F0) % 2) )); b=$(( w == NW-1 ? F1 : F0 + (w+1)*N - 1 ))
  $B -b $F --python $(dirname $0)/nomb.py --python $(dirname $0)/fastprev.py --python $(dirname $0)/range_render.py -- $OUT $a $b 2 540 ${SPP:-4} $((4 / NW)) >> $OUT/render_$w.log 2>&1 &
done
wait; echo RENDER_DONE $OUT
