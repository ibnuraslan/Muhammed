#!/bin/bash
# render_range.sh START END [STEP=2]  -> segments/seg_START_END.mkv (lossless FFV1, 30 fps = every odd film frame in [START, END])
# Run from blender/ESC-004_v204/. Needs Blender 5.2.2 (downloaded if missing) and ffmpeg. Uses 2 Blender processes x 2 threads.
set -e
START=$1; END=$2; STEP=${3:-2}; HERE=$(cd "$(dirname "$0")" && pwd)
BL=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}
if [ ! -x "$BL" ]; then mkdir -p /opt/blender && curl -fsSL --retry 4 https://download.blender.org/release/Blender5.2/blender-5.2.2-linux-x64.tar.xz | tar -xJ -C /opt/blender; fi
OUT=$HERE/segments/frames_${START}_${END}; mkdir -p $OUT
for P in 0 1; do
  "$BL" -b "$HERE/ESC-004_v204_60fps.blend" -t 2 --python "$HERE/scripts/render_range.py" -- "$OUT" $START $END $P 2 $STEP > "$OUT/log_$P.txt" 2>&1 &
done
wait
N=$(ls $OUT/f_*.png | wc -l); EXP=$(python3 -c "print(len([f for f in range($START, $END+1) if f % $STEP == 1]))")
[ "$N" = "$EXP" ] || { echo "only $N of $EXP frames rendered"; exit 1; }
ffmpeg -v error -y -framerate $((60 / STEP)) -pattern_type glob -i "$OUT/f_*.png" -c:v ffv1 -level 3 -pix_fmt yuv420p "$HERE/segments/seg_${START}_${END}.mkv"
echo "SEGMENT $HERE/segments/seg_${START}_${END}.mkv ($N frames)"
