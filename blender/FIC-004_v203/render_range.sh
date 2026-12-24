#!/bin/bash
# render_range.sh START END  -> segments/seg_START_END_pNN.mkv (lossless FFV1 parts of 180 frames, 30 fps = odd film frames START..END, 540x960)
# Exact preview settings: 6 spp + OIDN, motion blur, max bounces 4, compositor grade (see scripts/range_render_png.py).
# Run from this folder (blender/FIC-004_v203). Needs Blender 5.2.2 at /opt/blender/blender-5.2.2-linux-x64/blender.
set -e
S=$1; E=$2; D=$(cd "$(dirname "$0")" && pwd); B=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}
FR=$D/frames_${S}_${E}; mkdir -p "$FR" "$D/segments"
"$B" -b --factory-startup "$D/FIC-004_v203_60fps.blend" -t ${THREADS:-$(nproc)} --python "$D/scripts/range_render_png.py" -- "$FR" 6 "$S-$E" 2>&1 | grep -E "FRAME|RANGE_DONE|Error"
# GitHub rejects files > 100 MB, so the lossless segment is written as parts of 180 frames (6 s): seg_START_END_pNN.mkv
ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$FR/f_*.png" -c:v ffv1 -level 3 -pix_fmt bgr0 -g 1 \
  -f segment -segment_frames 180,360,540,720 -reset_timestamps 1 "$D/segments/seg_${S}_${E}_p%02d.mkv"
ls -la "$D"/segments/seg_${S}_${E}_p*.mkv; echo "SEGMENT parts for $S-$E ($(ls $FR/f_*.png | wc -l) frames)"
