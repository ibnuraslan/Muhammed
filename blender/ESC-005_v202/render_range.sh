#!/bin/bash
# ESC-005 split rendering: render_range.sh START END
# Renders the 540x960 preview frames START..END (odd frames only = the 30 fps preview; START must be odd) from the packed
# file with the exact preview settings (5 spp + OIDN, simplify 1024, compositor grade on, no motion blur), as PNG, then
# encodes them losslessly to segments/seg_START_END.mkv (ffv1, 30 fps). Re-running resumes (finished frames are skipped).
set -e
D=$(cd "$(dirname "$0")" && pwd)
S=$1; E=$2
[ $((S % 2)) -eq 1 ] || { echo "START must be odd"; exit 1; }
B=$D/ESC-005_v202_60fps.blend
if [ ! -f "$B" ]; then cat "$D"/pack/ESC-005_v202_60fps.blend.part_* > "$B"; fi
( cd "$D" && sha256sum -c pack_full.sha256 ) || { echo "reassembled blend checksum mismatch"; exit 1; }
BL=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}
OUT=$D/segments/frames_${S}_${E}; mkdir -p "$OUT"
rm -f "$OUT"/*.lock   # stale locks from a killed run (one process per range)
QR_FMT=PNG "$BL" --factory-startup -b "$B" -t 0 --python "$D/scripts/qrender.py" -- "$OUT" 2 5 540 0 ${S}-${E}
N=$(ls "$OUT"/f_*.png | wc -l); X=$(( (E - S) / 2 + 1 ))
[ "$N" -eq "$X" ] || { echo "only $N of $X frames"; exit 1; }
ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$OUT/f_*.png" -c:v ffv1 -level 3 -pix_fmt yuv444p "$D/segments/seg_${S}_${E}.mkv"
echo "SEGMENT $D/segments/seg_${S}_${E}.mkv ($N frames)"
