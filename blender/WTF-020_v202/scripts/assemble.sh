#!/bin/bash
# WTF-020 assembly: assemble.sh SEG_DIR OUT.mp4 [W=540]
# Concatenates segments/seg_A_B.mkv in film order (lossless), overlays the captions + logo (31.7-33.0 s) from timing/captions,
# NO end card / logo (client, Dec 28): the small credit line is a caption-dir overlay over the last 2 s; muxes timing/mix.wav (VO + SFX). W=1440 = the 2K.
set -e
HERE="$(cd "$(dirname "$0")/.." && pwd)"
SEG=$1; OUT=$2; W=${3:-540}; CAP=$HERE/timing/captions; AUD=$HERE/timing/mix.wav
DECK="between(t,0.000,3.333)+between(t,4.983,5.833)+between(t,6.567,7.333)+between(t,9.067,9.750)+between(t,10.650,11.500)+between(t,13.317,14.167)+between(t,16.000,17.100)+between(t,18.650,19.333)+between(t,20.833,21.667)+between(t,22.667,25.417)+between(t,26.483,27.083)+between(t,30.833,33.017)"
G=${GRADE:-"eq=gamma=1.4:contrast=1.2:saturation=1.9:enable='$DECK',eq=gamma=1.1:contrast=1.45:saturation=2.6:enable='not($DECK)'"}
L=$(mktemp); for f in $(ls $SEG/seg_*.mkv | sort -t_ -k2 -n); do echo "file '$(readlink -f $f)'" >> $L; done
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
F=$(mktemp); sed "1s#^\[0:v\]\(.*\)\[v0\]#[0:v]$G,\1[v0]#" $CAP/filter_$W.txt > $F
CRF=18; [ "$W" = "1440" ] && CRF=${CRF2K:-20}
echo ";
[v$NC]setsar=1,format=yuv420p[vout]" >> $F
ffmpeg -v error -y -f concat -safe 0 -i $L $INP -i $AUD -filter_complex_script $F \
  -map "[vout]" -map $((NC+1)):a -c:v libx264 -crf $CRF -preset medium -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -shortest $OUT
rm -f $L $F; echo "ASSEMBLED $OUT"
