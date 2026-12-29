#!/bin/bash
# assemble.sh OUT.mp4 CAPS_DIR AUDIO.wav [W=540] [CRF=18] -- SEG1.mkv SEG2.mkv ...
# Lossless concat of the preview segments (30 fps), fixed-style caption overlays, VO+SFX mix.
set -e
OUT=$1; CAP=$2; AUD=$3; W=${4:-540}; CRF=${5:-18}; shift 5; [ "$1" = "--" ] && shift
L=$(mktemp); for s in "$@"; do echo "file '$(readlink -f $s)'" >> $L; done
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
ffmpeg -v error -y -f concat -safe 0 -i $L $INP -i $AUD -filter_complex_script $CAP/filter_$W.txt \
  -map "[v$NC]" -map $((NC+1)):a -c:v libx264 -crf $CRF -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $OUT
rm -f $L; echo "ASSEMBLED $OUT"
