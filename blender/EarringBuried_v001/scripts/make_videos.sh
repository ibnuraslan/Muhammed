#!/bin/bash
# make_videos.sh PREVIEW_FRAMES_DIR OUT_DIR
# 1) preview: 540x960 30 fps, fixed-style captions burned, no audio  -> EarringBuried_v001_preview_540x960_30fps.mp4
# 2) 2K upscale: frames lanczos-upscaled to 1440x2560 + light unsharp, captions burned at 2K (x2.667) -> ..._2K_upscale.mp4 (<= 95 MB)
set -e
P=${1%/}; OUT=${2%/}; HERE=$(cd "$(dirname "$0")" && pwd); CAP=$HERE/../captions.json; VO=$HERE/../vo/EarringBuried_VO.mp3
T=$(mktemp -d)
python3 "$HERE/burn_captions.py" "$CAP" "$P" "$T/cap540"
ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$T/cap540/f_*.jpg" -i "$VO" -c:a aac -b:a 160k -shortest -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p \
  -movflags +faststart "$OUT/full_v1.mp4"
mkdir -p "$T/up"
for f in "$P"/f_*.jpg; do
  convert "$f" -filter Lanczos -resize 1440x2560! -unsharp 0x1.2+0.6+0.02 -quality 95 "$T/up/$(basename "$f")"
done
python3 "$HERE/burn_captions.py" "$CAP" "$T/up" "$T/cap2k"
ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$T/cap2k/f_*.jpg" -i "$VO" -c:a aac -b:a 160k -shortest -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p \
  -movflags +faststart "$OUT/EarringBuried_v001_2K_upscale_1440x2560_30fps.mp4"
ls -la "$OUT"/*.mp4
rm -rf "$T"
