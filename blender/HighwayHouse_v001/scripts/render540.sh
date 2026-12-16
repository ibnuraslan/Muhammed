#!/bin/bash
# Resumable final render + assembly.  render540.sh FILM.blend [samples]
# Frames -> render540/frames/f_NNNN.png (every 2nd frame), MP4 -> render540/HighwayHouse_540x960_30fps.mp4 (VO only, padded).
set -u
HERE=$(cd "$(dirname "$0")/.." && pwd); B=/opt/blender/blender-5.2.2-linux-x64/blender
BLEND=$1; SPP=${2:-32}; OUT=$HERE/render540; mkdir -p $OUT/frames
VO=$HERE/../briefs/batch3/vo/C32_VO.mp3
# clear zero-byte placeholders from an interrupted run so they get rendered again
find $OUT/frames -name 'f_*.png' -size 0 -delete
until [ "$(ls $OUT/frames/f_*.png 2>/dev/null | wc -l)" -ge 1272 ]; do
  $B -b "$BLEND" --python $HERE/scripts/render540.py -- $OUT/frames $SPP >> $OUT/render.log 2>&1
  find $OUT/frames -name 'f_*.png' -size 0 -delete
done
ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$OUT/frames/f_*.png" -i "$VO" \
  -af "apad" -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -t 42.4 \
  $OUT/HighwayHouse_540x960_30fps.mp4
md5sum $OUT/HighwayHouse_540x960_30fps.mp4 | tee $OUT/HighwayHouse_540x960_30fps.md5
echo RENDER540_ALL_DONE
