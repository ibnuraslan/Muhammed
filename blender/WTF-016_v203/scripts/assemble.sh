#!/bin/bash
# WTF-016 assembly: assemble.sh SEG_DIR OUT.mp4 [W=540]
# Concatenates segments/seg_A_B.mkv in film order (lossless), overlays the captions and the ONE small CC-BY credit line
# (35.0-37.0 s, over the still-moving final action shot; no end card / logo, client rule Dec 28) from timing/captions, muxes timing/mix.wav (VO + SFX). W=1440 = the 2K.
set -e
HERE="$(cd "$(dirname "$0")/.." && pwd)"
SEG=$1; OUT=$2; W=${3:-540}; CAP=$HERE/timing/captions; AUD=$HERE/timing/mix.wav
G=${GRADE:-eq=contrast=1.36:saturation=1.75:gamma=0.86}   # style gate on the v203 preview: 1.3/1.6/0.85 = 3/5, this = PASS 5/5
L=$(mktemp); for f in $(ls $SEG/seg_*.mkv | sort -t_ -k2 -n); do echo "file '$(readlink -f $f)'" >> $L; done
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
F=$(mktemp); sed "1s#^\[0:v\]\(.*\)\[v0\]#[0:v]$G,\1[v0]#" $CAP/filter_$W.txt > $F
CRF=18; [ "$W" = "1440" ] && CRF=${CRF2K:-20}
echo ";
[v$NC][$((NC+2)):v]overlay=0:0:enable='between(t,35.0,37.1)',format=yuv420p[vout]" >> $F
ffmpeg -v error -y -f concat -safe 0 -i $L $INP -i $AUD -loop 1 -framerate 30 -t 37.2 -i $CAP/credit_$W.png -filter_complex_script $F \
  -map "[vout]" -map $((NC+1)):a -c:v libx264 -crf $CRF -preset medium -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -t 37.0 $OUT
rm -f $L $F; echo "ASSEMBLED $OUT"
