#!/bin/bash
# assemble_segments.sh SEG_DIR CAPS_DIR AUDIO.wav OUT.mp4 [W=540]
# Concatenates segments/seg_A_B.mkv in film order (lossless ffv1), overlays the fixed-style captions + the CC-BY credit line,
# muxes the VO+SFX mix. W=1440 makes the 2K upscale (lanczos + light unsharp, as C27/C32).
set -e
SEG=$1; CAP=$2; AUD=$3; OUT=$4; W=${5:-540}
L=$(mktemp); for f in $(ls $SEG/seg_*.mkv | sort -t_ -k2 -n); do echo "file '$(readlink -f $f)'" >> $L; done
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
CRF=18; [ "$W" = "1440" ] && CRF=${CRF2K:-20}
ffmpeg -v error -y -f concat -safe 0 -i $L $INP -i $AUD -filter_complex_script $CAP/filter_$W.txt \
  -map "[v$NC]" -map $((NC+1)):a -c:v libx264 -crf $CRF -preset medium -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -shortest $OUT
rm -f $L; echo "ASSEMBLED $OUT"
