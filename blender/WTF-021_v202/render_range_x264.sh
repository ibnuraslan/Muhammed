#!/bin/bash
# render_range.sh START END  -> segments/seg_START_END.mkv (near-lossless H.264 CRF 10, small for the repo quota, 30 fps = every odd film frame in START..END)
# Run from blender/WTF-021_v202/. Uses two 2-thread Blender workers on a 4-core box. Blender: $BLENDER or /opt/blender/blender-5.2.2-linux-x64/blender
set -e
S=$1; E=$2; BL=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}
D=$(cd "$(dirname "$0")" && pwd); OUT=$D/frames_${S}_${E}; mkdir -p $OUT $D/segments
for k in 0 1; do
  $BL -b -noaudio $D/WTF-021_v202_60fps.blend -t 2 --python $D/scripts/preview_render.py -- $OUT $S $E $k 2 > $OUT/log_$k.txt 2>&1 &
done
wait
n=$(ls $OUT/f_*.jpg | wc -l); want=$(( (E - S) / 2 + 1 )); [ $((S % 2)) -eq 0 ] && want=$(( (E - S + 1) / 2 ))
echo "frames rendered: $n (expected $want)"
ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$OUT/f_*.jpg" -c:v libx264 -crf 10 -preset slow -pix_fmt yuv420p $D/segments/seg_${S}_${E}.mkv
echo "SEGMENT $D/segments/seg_${S}_${E}.mkv"
