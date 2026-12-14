#!/bin/bash
# render540_mux.sh FRAMES_DIR VO.mp3 OUT.mp4
# 30 fps H.264 from the render540.py frames (every 2nd film frame), with the VO only, padded with silence to the video length.
set -e
D=${1%/}; VO=$2; OUT=$3
N=$(ls "$D"/f_*.png | wc -l)
DUR=$(python3 -c "print(f'{$N/30:.3f}')")
ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$D/f_*.png" -i "$VO" \
  -filter_complex "[1:a]apad=whole_dur=$DUR[a]" -map 0:v -map "[a]" \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -t "$DUR" -movflags +faststart "$OUT"
echo "MUX $OUT frames $N duration $DUR s"
