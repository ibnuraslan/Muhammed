#!/usr/bin/env bash
# Lossless join of the 4 split segments (ffv1) -> frames for assembly. usage: join_segments.sh OUT_FRAMES_DIR
set -e; cd "$(dirname "$0")/.."; OUT=$1; mkdir -p "$OUT"; L=$(mktemp)
for s in 1_503 505_1005 1007_1507 1509_2010; do echo "file '$PWD/segments/seg_$s.mkv'" >> $L; done
ffmpeg -v error -y -f concat -safe 0 -i $L -c copy segments/joined.mkv
ffmpeg -v error -y -i segments/joined.mkv -q:v 2 "$OUT/f_%04d.jpg"
N=$(ls "$OUT"/f_*.jpg | wc -l); echo "JOINED $N frames (expect 1005)"
