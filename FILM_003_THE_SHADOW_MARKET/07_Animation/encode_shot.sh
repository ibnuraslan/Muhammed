#!/bin/bash
# Encode a rendered shot (frames on twos: review/film/frames/<shot>/f_0001, f_0003, ...) to review/film/shots/<shot>.mp4
# h264 crf 16, 24 fps, each drawing held for 2 frames (on twos). Refuses black / missing frames.
#   07_Animation/encode_shot.sh <shot>
set -e
cd "$(dirname "$0")/.."
s=$1; F=review/film/frames/$s; O=review/film/shots; mkdir -p $O
n=$(ls $F/f_*.png | wc -l); [ "$n" -gt 0 ] || { echo "no frames for $s"; exit 1; }
for f in $F/f_*.png; do
  m=$(ffmpeg -v error -i "$f" -vf "scale=64:36,format=gray" -f rawvideo - | od -An -tu1 -v | awk '{for(i=1;i<=NF;i++)s+=$i; c+=NF} END{print int(s/c)}')
  [ "$m" -ge 6 ] || { echo "black frame $f (mean $m)"; exit 1; }
done
ffmpeg -v error -y -framerate 12 -pattern_type glob -i "$F/f_*.png" -vf "fps=24,format=yuv420p" \
  -c:v libx264 -preset slow -crf 16 -r 24 -movflags +faststart $O/$s.mp4
echo "$s: $n drawings -> $(ffprobe -v error -show_entries format=duration -of csv=p=0 $O/$s.mp4)s $O/$s.mp4"
