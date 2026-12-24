#!/bin/bash
# assemble_v2.sh FRAMES_DIR CAPS_DIR AUDIO.wav OUT.mp4 W CRF ENDCARD.png
# v202: frames (every 2nd film frame, 30 fps) + caption overlays (no credit overlay) + a 2 s end card (60 frames) + limited mix
set -e
FR=$1; CAP=$2; AUD=$3; OUT=$4; W=$5; CRF=${6:-18}; EC=$7
TMP=$(mktemp -d); i=0
for f in $(ls $FR/f_*.jpg | sort); do i=$((i+1)); ln -s "$(readlink -f $f)" $TMP/s_$(printf %05d $i).jpg; done
NF=$i
ffmpeg -v error -y -i "$EC" -q:v 1 $TMP/ec.jpg
for n in $(seq 1 60); do i=$((i+1)); ln -s $TMP/ec.jpg $TMP/s_$(printf %05d $i).jpg; done
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
ffmpeg -v error -y -framerate 30 -i $TMP/s_%05d.jpg $INP -i $AUD -filter_complex_script $CAP/filter_$W.txt \
  -map "[v$NC]" -map $((NC+1)):a -c:v libx264 -crf $CRF -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $OUT
rm -rf $TMP; echo "PREVIEW $OUT ($NF film frames + 60 end-card frames)"
