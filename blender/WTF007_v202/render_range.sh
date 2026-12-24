#!/usr/bin/env bash
# WTF007_v202 split rendering (director protocol). Usage: bash render_range.sh START END
# Renders the 30 fps preview frames (ODD film frames START..END) of WTF007_v202_60fps.blend at 540x960, 5 spp + OIDN,
# no motion blur, compositor on CPU (the exact settings of this session's preview, via scripts/range_render.py), then encodes
# them losslessly in order to segments/seg_START_END.mkv (ffv1, 30 fps). Segment frame i = film frame (first odd >= START) + 2*i.
set -euo pipefail
START=$1; END=$2
HERE="$(cd "$(dirname "$0")" && pwd)"
BL=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}
OUT="$HERE/segments/frames_${START}_${END}"; mkdir -p "$OUT" "$HERE/segments"
THREADS=${THREADS:-$(nproc)}
"$BL" -b --factory-startup "$HERE/WTF007_v202_60fps.blend" -t "$THREADS" --python "$HERE/scripts/range_render.py" -- "$OUT" 5 "${START}-${END}"
FIRST=$(( START % 2 == 1 ? START : START + 1 ))
N=$(ls "$OUT"/f_*.jpg | wc -l); EXP=$(( (END - FIRST) / 2 + 1 ))
[ "$N" -eq "$EXP" ] || { echo "ERROR: $N frames rendered, expected $EXP"; exit 1; }
ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$OUT/f_*.jpg" -c:v ffv1 -pix_fmt yuv444p "$HERE/segments/seg_${START}_${END}.mkv"
echo "SEGMENT $HERE/segments/seg_${START}_${END}.mkv ($N frames)"
