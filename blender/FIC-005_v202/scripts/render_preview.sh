#!/bin/bash
# render_preview.sh FILM.blend OUTDIR [SPP=4] : 30 fps preview (odd frames) at 540x960, chunks of ~300 frames per process
B=$1; OUT=$2; SPP=${3:-4}; mkdir -p $OUT; H=$(dirname $(readlink -f $0))
for R in ${RANGES:-1-599 601-1199 1201-1799 1801-2399 2401-2999 3001-3138}; do
  a=${R%-*}; b=${R#*-}; L=""; for ((f=a; f<=b; f+=2)); do L="$L,$f"; done
  blender -b $B -t 4 --python $H/render_frames_fic.py -- $OUT $SPP 540 ${L#,} >> $OUT/render.log 2>&1
done
echo PREVIEW_ALL_DONE >> $OUT/render.log
