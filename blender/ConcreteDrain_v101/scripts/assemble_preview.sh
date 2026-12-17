#!/bin/bash
# assemble_preview.sh FRAMES_DIR OUT_DIR : watch MP4 (30 fps, VO+SFX), contact pages, and the captioned client preview.
set -e
F=${1%/}; O=${2%/}; H=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$O"
python3 "$H/scripts/mix_audio.py" "$O/mix.wav"
bash "$H/../pipeline/watch_pages.sh" "$F" 2 "$O/mix.wav"
cp "$F/preview.mp4" "$O/watch_nocaptions.mp4"; rm -rf "$O/pages"; cp -r "$F/pages" "$O/pages"
ffmpeg -v error -y -i "$F/preview.mp4" -vf "crop=iw*0.97:ih*0.97:0:0,scale=540:960,ass=$H/captions.ass" -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -b:a 160k "$O/ConcreteDrain_v101_preview.mp4"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$O/ConcreteDrain_v101_preview.mp4"
