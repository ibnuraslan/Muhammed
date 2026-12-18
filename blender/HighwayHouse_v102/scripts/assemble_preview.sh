#!/bin/bash
# sky-composited frames (f_0001..f_2574.jpg, 540x960) + MIX -> previews at 60 fps (no stamp), captions in the client's
# approved C21 EagleBeak style (captions.py: DejaVuSans-Bold W*0.052, sentence case, stroke, 86% wrap, top y=H*0.62):
#   preview/HighwayHouse_v102_preview.mp4            540x960, captions
#   preview/HighwayHouse_v102_preview_nocaptions.mp4 540x960
#   preview/HighwayHouse_v102_preview_2K.mp4         1440x2560, lanczos + mild unsharp, captions drawn AFTER the upscale
set -e
D=$(cd "$(dirname "$0")/.." && pwd)
F=${1:-/tmp/claude-0/s/267479545901/scratchpad/comp}
P=${P:-$D/preview}
OUT=$P/HighwayHouse_v102_preview.mp4
mkdir -p $P
python3 $D/scripts/captions.py $D/../briefs/batch3/vo/C32_VO.words.json $D/captions > /dev/null
IN="-framerate 60 -start_number 1 -i $F/f_%04d.jpg"
C540=""; C2K=""
for p in $D/captions/540/c_*.png; do C540="$C540 -i $p"; done
for p in $D/captions/1440/c_*.png; do C2K="$C2K -i $p"; done
NC=$(ls $D/captions/540/c_*.png | wc -l); A=$((NC + 1))
ffmpeg -v error -y $IN $C540 -i $D/HighwayHouse_v102_MIX.wav -filter_complex_script $D/captions/filter_540.txt \
  -map "[v$NC]" -map $A:a -c:v libx264 -crf 19 -preset medium -pix_fmt yuv420p -r 60 -c:a aac -b:a 192k -shortest $OUT
ffmpeg -v error -y $IN -i $D/HighwayHouse_v102_MIX.wav -map 0:v -map 1:a -c:v libx264 -crf 19 -pix_fmt yuv420p -r 60 \
  -c:a aac -b:a 192k -shortest $P/HighwayHouse_v102_preview_nocaptions.mp4
ffmpeg -v error -y $IN $C2K -i $D/HighwayHouse_v102_MIX.wav -filter_complex_script $D/captions/filter_1440.txt \
  -map "[v$NC]" -map $A:a -c:v libx264 -preset medium -b:v 15M -maxrate 20M -bufsize 30M -pix_fmt yuv420p -r 60 -c:a aac -b:a 192k -shortest \
  $P/HighwayHouse_v102_preview_2K.mp4   # CRF 16 = 235 MB > GitHub's 100 MB file limit; 15 Mb/s keeps it ~85 MB
for f in $OUT $P/HighwayHouse_v102_preview_2K.mp4; do
  ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate,nb_frames -show_entries format=duration -of compact $f
done
