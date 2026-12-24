#!/bin/bash
# ESC-003 v203 split preview render: ./render_range.sh START END [THREADS]
# Renders the odd film frames START..END (30 fps preview) at 540x960 with the exact preview settings from the packed file,
# then encodes them losslessly to segments/seg_START_END.mkv (ffv1). Needs Blender 5.2.2 (blender/pipeline/setup_env.sh) and ffmpeg.
set -e
S=$1; E=$2; T=${3:-0}
BL=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}
DIR=$(cd "$(dirname "$0")" && pwd)
OUT=$DIR/segments/frames_${S}_${E}; mkdir -p "$OUT"
"$BL" -b --factory-startup "$DIR/ESC-003_v203_60fps.blend" -t $T --python "$DIR/scripts/range_render_preview.py" -- "$OUT" $S $E
ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$OUT/f_*.png" -c:v ffv1 -pix_fmt bgr0 "$DIR/segments/seg_${S}_${E}.mkv"
echo "SEGMENT $DIR/segments/seg_${S}_${E}.mkv ($(ls "$OUT"/f_*.png | wc -l) frames)"
