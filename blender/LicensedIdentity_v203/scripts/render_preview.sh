#!/bin/bash
# render_preview.sh FILM.blend OUTDIR [SPP=6] : the whole 30 fps preview, one set range per process (memory), 4 threads
B=$1; OUT=$2; SPP=${3:-6}; mkdir -p $OUT; export LI_TEXLIM=${LI_TEXLIM:-OFF}
for R in 1-316 317-703 704-1630 1631-1815 1816-1955 1956-2090 2091-2502 2503-4100 4101-6005 6006-6113; do
  /opt/blender/blender-5.2.2-linux-x64/blender -b $B -t 4 --python $(dirname $0)/render_frames.py -- $OUT $SPP 540 $R >> $OUT/render.log 2>&1
done
echo PREVIEW_ALL_DONE >> $OUT/render.log
