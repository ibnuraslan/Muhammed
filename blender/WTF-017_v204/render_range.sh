#!/bin/bash
# WTF-017 v204 split rendering: ./render_range.sh START END   (run from blender/WTF-017_v204; START odd)
# Renders the odd film frames START..END at 540x960 (30 fps preview, exact preview settings) with WORKERS x THREADS,
# then encodes them losslessly: segments/seg_START_END.mkv (ffv1). Env: BLENDER, WORKERS (2), THREADS (2), SPP (6).
set -e
HERE=$(cd "$(dirname "$0")" && pwd); A=$1; B=$2
BL=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}; W=${WORKERS:-2}; T=${THREADS:-2}; SPP=${SPP:-6}
OUT="$HERE/segments/frames_${A}_${B}"; mkdir -p "$OUT"
for i in $(seq 1 $W); do
  "$BL" -b --factory-startup "$HERE/WTF-017_v204_60fps.blend" -t $T --python "$HERE/scripts/range_queue.py" -- "$OUT" $A $B $SPP > "$OUT/worker_$i.log" 2>&1 &
done
wait
N=$(ls "$OUT"/f_*.png | wc -l); E=$(( (B - A) / 2 + 1 )); [ $((B % 2)) -eq 0 ] && E=$(( (B - A + 1) / 2 ))
echo "frames rendered: $N (expected $E)"; [ "$N" -eq "$E" ] || { echo "MISSING FRAMES"; exit 1; }
ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$OUT/f_*.png" -c:v ffv1 -level 3 -pix_fmt bgr0 "$HERE/segments/seg_${A}_${B}.mkv"
echo "SEGMENT $HERE/segments/seg_${A}_${B}.mkv"
