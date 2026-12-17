#!/bin/bash
# sky-composited frames (f_0001..f_2574.jpg, 540x960) + MIX -> previews at 60 fps (no stamp), captions in the client's
# approved style (captions.py: Inter-ExtraBold caps, h*0.032, border 4 @0.85, y=h*0.62):
#   preview/HighwayHouse_v102_preview.mp4            540x960, captions
#   preview/HighwayHouse_v102_preview_nocaptions.mp4 540x960
#   preview/HighwayHouse_v102_preview_2K.mp4         1440x2560, lanczos + mild unsharp, captions drawn AFTER the upscale
set -e
D=$(cd "$(dirname "$0")/.." && pwd)
F=${1:-/tmp/claude-0/s/267479545901/scratchpad/comp}
OUT=$D/preview/HighwayHouse_v102_preview.mp4
mkdir -p $D/preview
python3 $D/scripts/captions.py $D/../briefs/batch3/vo/C32_VO.words.json $D/captions > /dev/null
DT=$(cat $D/captions/drawtext.txt)
TMP=$(mktemp -d)
echo "$DT" > $TMP/f540.txt
echo "scale=1440:2560:flags=lanczos,unsharp=5:5:0.5:5:5:0.0,$DT" > $TMP/f2k.txt
IN="-framerate 60 -start_number 1 -i $F/f_%04d.jpg -i $D/HighwayHouse_v102_MIX.wav"
ffmpeg -v error -y $IN -filter_script:v $TMP/f540.txt -map 0:v -map 1:a -c:v libx264 -crf 19 -preset medium -pix_fmt yuv420p -r 60 \
  -c:a aac -b:a 192k -shortest $OUT
ffmpeg -v error -y $IN -map 0:v -map 1:a -c:v libx264 -crf 19 -pix_fmt yuv420p -r 60 -c:a aac -b:a 192k -shortest \
  $D/preview/HighwayHouse_v102_preview_nocaptions.mp4
ffmpeg -v error -y $IN -filter_script:v $TMP/f2k.txt -map 0:v -map 1:a -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p -r 60 \
  -c:a aac -b:a 192k -shortest $D/preview/HighwayHouse_v102_preview_2K.mp4
for f in $OUT $D/preview/HighwayHouse_v102_preview_2K.mp4; do
  ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate,nb_frames -show_entries format=duration -of compact $f
done
