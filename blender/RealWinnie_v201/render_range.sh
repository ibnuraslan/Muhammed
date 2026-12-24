#!/bin/bash
# render_range.sh START END [THREADS]
# Renders the 540x960 preview frames of film frames START..END (odd frames = 30 fps) from the packed file with the exact preview
# settings (scripts/set_render.py: 4 spp + OIDN, only the current set loaded), then encodes them losslessly to segments/seg_START_END.mkv.
# The display curve is applied later in the preview assembly, so it is switched off here (NOCURVE=1), exactly as for the build session's frames.
set -euo pipefail
START=$1; END=$2; T=${3:-$(nproc)}
D=$(cd "$(dirname "$0")" && pwd)
BL=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}
OUT="$D/segments/frames_${START}_${END}"; mkdir -p "$OUT" "$D/segments"
NOCURVE=1 "$BL" -b "$D/RealWinnie_v201_60fps_v3.blend" -t "$T" --python "$D/scripts/set_render.py" -- "$OUT" 4 "$START" "$END"
S0=$(( START % 2 == 1 ? START : START + 1 ))
ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$OUT/f_*.jpg" -c:v ffv1 -level 3 -pix_fmt yuv444p "$D/segments/seg_${START}_${END}.mkv"
N=$(ls "$OUT"/f_*.jpg | wc -l); E=$(( (END - S0) / 2 + 1 ))
echo "SEGMENT segments/seg_${START}_${END}.mkv frames=$N expected=$E first=$S0"
[ "$N" -eq "$E" ] || { echo "FRAME COUNT MISMATCH"; exit 1; }
