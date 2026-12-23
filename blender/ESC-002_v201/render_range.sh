#!/bin/bash
# render_range.sh START END  -> segments/seg_START_END.mkv (lossless FFV1, 30 fps = every 2nd film frame, odd frames START..END)
# Exact preview settings: 540x960, 6 spp + OpenImageDenoise, motion blur on, compositor on (labels + grade), bounces 4/2/2, transparent 8.
# Needs Blender 5.2.2 (blender/pipeline/setup_env.sh installs it at /opt/blender). Run from the repo root or this folder.
set -e
START=$1; END=$2; HERE="$(cd "$(dirname "$0")" && pwd)"
BL=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}
FR="$HERE/frames_${START}_${END}"; mkdir -p "$FR" "$HERE/segments"
"$BL" -b "$HERE/ESC-002_v201_60fps.blend" -t ${THREADS:-0} --python "$HERE/scripts/range_render.py" -- "$FR" 6 "$START-$END"
S=$START; [ $((S % 2)) -eq 0 ] && S=$((S + 1))
ffmpeg -v error -y -framerate 30 -start_number $S -i "$FR/f_%04d.jpg" -c:v ffv1 -level 3 -pix_fmt yuv444p "$HERE/segments/seg_${START}_${END}.mkv"
echo "SEGMENT $HERE/segments/seg_${START}_${END}.mkv $(ls "$FR"/f_*.jpg | wc -l) frames"
