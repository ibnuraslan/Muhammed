#!/bin/bash
# frames (f_0001..f_2574.jpg, 540x960) + MIX + captions -> preview mp4 at 60 fps (no stamp)
set -e
D=$(cd "$(dirname "$0")/.." && pwd); F=${1:-/tmp/claude-0/s/267479545901/scratchpad/comp}   # sky-composited JPGs from sky_comp.py; OUT=$D/preview/HighwayHouse_v102_preview.mp4
mkdir -p $D/preview
ffmpeg -v error -y -framerate 60 -start_number 1 -i $F/f_%04d.jpg -i $D/HighwayHouse_v102_MIX.wav \
  -vf "ass=$D/captions_preview.ass" -map 0:v -map 1:a -c:v libx264 -crf 19 -preset medium -pix_fmt yuv420p -r 60 \
  -c:a aac -b:a 192k -shortest $OUT
ffmpeg -v error -y -framerate 60 -start_number 1 -i $F/f_%04d.jpg -i $D/HighwayHouse_v102_MIX.wav -map 0:v -map 1:a \
  -c:v libx264 -crf 19 -pix_fmt yuv420p -r 60 -c:a aac -b:a 192k -shortest $D/preview/HighwayHouse_v102_preview_nocaptions.mp4
ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate,nb_frames -show_entries format=duration -of compact $OUT
