#!/bin/bash
# render_range.sh START END  — FIC-003_v201 preview segment (exact preview settings: 540x960, every 2nd film frame from an
# odd START, 8 spp + OIDN, motion blur 0.35, from the packed FIC-003_v201_60fps.blend), encoded lossless to
# segments/seg_START_END.mkv (ffv1, 30 fps). Runs 2 Blender workers x 2 threads on the same range (placeholders, no overlap).
# Needs Blender 5.2.2 at /opt/blender/blender-5.2.2-linux-x64/blender (or BLENDER=...). Run from this folder.
set -e
S=$1; E=$2; D=$(cd "$(dirname "$0")" && pwd); B=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}
OUT=$D/segments/frames_${S}_${E}; mkdir -p $OUT $D/segments
for w in 1 2; do
  "$B" -b "$D/FIC-003_v201_60fps.blend" --python "$D/scripts/range_render.py" -- "$OUT" $S $E 2 540 8 2 > "$OUT/w$w.log" 2>&1 &
  sleep 15
done
wait
n=$(find $OUT -name "f*.jpg" -size +0 | wc -l); exp=$(( (E - S) / 2 + 1 ))
[ "$n" -eq "$exp" ] || { echo "MISSING FRAMES: $n of $exp"; exit 1; }
ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$OUT/f*.jpg" -c:v ffv1 -level 3 -pix_fmt yuv444p "$D/segments/seg_${S}_${E}.mkv"
echo "SEGMENT $D/segments/seg_${S}_${E}.mkv ($n frames, film frames $S-$E step 2)"
