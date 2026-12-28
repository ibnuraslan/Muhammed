#!/bin/bash
# assemble.sh CAPS_DIR AUDIO.wav OUT.mp4 W(540|1440) seg1.mkv seg2.mkv ...   (segments in film order, 30 fps)
# Lossless concat of the range segments -> fixed-style caption overlays + the VO/SFX mix -> H.264 MP4.
set -e
CAP=$1; AUD=$2; OUT=$3; W=$4; shift 4
L=$(mktemp); for s in "$@"; do echo "file '$(readlink -f $s)'" >> $L; done
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
ffmpeg -v error -y -f concat -safe 0 -r 30 -i $L $INP -i $AUD -filter_complex_script $CAP/filter_$W.txt \
  -map "[v$NC]" -map $((NC+1)):a -c:v libx264 -crf ${CRF:-18} -preset medium -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -shortest $OUT
rm -f $L; echo "ASSEMBLED $OUT"
