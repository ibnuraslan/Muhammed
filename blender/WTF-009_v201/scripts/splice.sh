#!/bin/bash
# splice.sh BASE.mkv BASE_START PATCH.mkv PATCH_START OUT.mkv  -- replace the frames of a lossless segment with a re-rendered range
# (film frames, odd frames only at 30 fps: preview index = (frame - start)/2). Lossless in and out (ffv1).
set -e
B=$1; BS=$2; P=$3; PS=$4; O=$5; T=$(mktemp -d)
ffmpeg -v error -i $B -start_number 0 $T/b_%05d.png; ffmpeg -v error -i $P -start_number 0 $T/p_%05d.png
off=$(( (PS - BS) / 2 )); for f in $T/p_*.png; do i=$(basename $f .png); i=$((10#${i#p_})); t=$((i + off)); [ $t -ge 0 ] && [ -f $T/b_$(printf %05d $t).png ] && cp $f $T/b_$(printf %05d $t).png; true; done
ffmpeg -v error -y -framerate 30 -start_number 0 -i $T/b_%05d.png -c:v ffv1 -level 3 -pix_fmt yuv420p $O; rm -rf $T; echo "SPLICED $O"
