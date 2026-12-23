#!/bin/bash
# assemble_final.sh SEG_DIR CAPS_DIR MIX.wav OUT_DIR
# Lossless concat of segments/seg_*.mkv (sorted by start frame) -> preview 540x960 30 fps and 2K 1440x2560, with the fixed-style
# captions (+ the 5 s CC-BY credit line) and the VO + SFX mix.
set -e
SEG=$1; CAP=$2; AUD=$3; OUT=$4; mkdir -p "$OUT"
L=$(mktemp); for f in $(ls "$SEG"/seg_*.mkv | sort -t_ -k2,2n); do echo "file '$(readlink -f $f)'" >> $L; done
ffmpeg -v error -y -f concat -safe 0 -i $L -c copy "$OUT/full_lossless.mkv"
for W in 540 1440; do
  INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done; NC=$(ls $CAP/$W/c_*.png | wc -l)
  NAME=$([ $W = 540 ] && echo ESC-002_v201_preview.mp4 || echo ESC-002_v201_2K.mp4)
  CRF=$([ $W = 540 ] && echo 18 || echo 17)
  ffmpeg -v error -y -i "$OUT/full_lossless.mkv" $INP -i "$AUD" -filter_complex_script $CAP/filter_$W.txt \
    -map "[v$NC]" -map $((NC+1)):a -c:v libx264 -crf $CRF -preset slow -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -shortest "$OUT/$NAME"
  echo "BUILT $OUT/$NAME $(du -h "$OUT/$NAME" | cut -f1)"
done
rm -f $L
