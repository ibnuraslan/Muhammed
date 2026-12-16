#!/bin/bash
# assemble.sh  -- after all slices: frames/f_0001..2543.png -> HighwayHouse_1080x1920_60fps.mp4
# The +25% saturation grade is applied here (the 5.2 compositor needs a GPU, so it is a post step).
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
n=$(ls $HERE/frames/f_*.png | wc -l); [ $n -ge 2543 ] || { echo "only $n/2543 frames"; exit 1; }
ffmpeg -v error -y -framerate 60 -start_number 1 -i $HERE/frames/f_%04d.png -i $HERE/C32_VO.mp3 \
  -vf "eq=saturation=1.25" -af apad -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -t 42.4 \
  $HERE/HighwayHouse_1080x1920_60fps.mp4
md5sum $HERE/HighwayHouse_1080x1920_60fps.mp4 | tee $HERE/HighwayHouse_1080x1920_60fps.md5
