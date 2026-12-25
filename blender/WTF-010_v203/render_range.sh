#!/bin/bash
# render_range.sh START END  ->  segments/seg_START_END.mkv (lossless FFV1, 540x960, 30 fps = odd film frames START..END)
# Run from anywhere; needs Blender 5.2.2 at $BLENDER (default /opt/blender/blender-5.2.2-linux-x64/blender) and ffmpeg.
set -e
S=$1; E=$2; D=$(cd "$(dirname "$0")" && pwd); BL=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}
OUT=${OUTDIR:-$D/frames}; mkdir -p "$OUT" "$D/segments"
"$BL" -b "$D/WTF-010_v203_60fps.blend" -t ${THREADS:-4} --python "$D/scripts/render_range.py" -- "$OUT" $S $E
TMP=$(mktemp -d); i=0
for f in $(seq $S $E); do [ $((f % 2)) -eq 1 ] || continue; i=$((i+1)); ln -s "$OUT/f_$(printf %04d $f).png" $TMP/s_$(printf %05d $i).png; done
ffmpeg -v error -y -framerate 30 -i $TMP/s_%05d.png -c:v ffv1 -level 3 -pix_fmt yuv444p "$D/segments/seg_${S}_${E}.mkv"
rm -rf $TMP; echo "SEGMENT $D/segments/seg_${S}_${E}.mkv ($i frames)"
