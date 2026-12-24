#!/bin/bash
# WTF-020 assembly: assemble.sh SEG_DIR OUT.mp4 [W=540]
# Concatenates segments/seg_A_B.mkv in film order (lossless), overlays the captions + logo (31.7-33.0 s) from timing/captions,
# appends a 2 s end card (credit line, director rule: credits on the end card only), muxes timing/mix.wav (VO + SFX). W=1440 = the 2K.
set -e
HERE="$(cd "$(dirname "$0")/.." && pwd)"
SEG=$1; OUT=$2; W=${3:-540}; CAP=$HERE/timing/captions; AUD=$HERE/timing/mix.wav
DECK="between(t,0,3.34)+between(t,16.16,17.10)+between(t,23.66,25.42)+between(t,31.32,33.1)"
G=${GRADE:-"eq=gamma=1.4:contrast=1.2:saturation=1.9:enable='$DECK',eq=gamma=1.1:contrast=1.45:saturation=2.6:enable='not($DECK)'"}
L=$(mktemp); for f in $(ls $SEG/seg_*.mkv | sort -t_ -k2 -n); do echo "file '$(readlink -f $f)'" >> $L; done
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
F=$(mktemp); sed "1s#^\[0:v\]\(.*\)\[v0\]#[0:v]$G,\1[v0]#" $CAP/filter_$W.txt > $F
CRF=18; [ "$W" = "1440" ] && CRF=${CRF2K:-20}
H=$((W * 16 / 9)); echo ";
[v$NC]setsar=1,format=yuv420p[vf];[$((NC+2)):v]scale=$W:$H,setsar=1,format=yuv420p,fps=30[card];[vf][card]concat=n=2:v=1:a=0[vout]" >> $F
ffmpeg -v error -y -f concat -safe 0 -i $L $INP -i $AUD -loop 1 -framerate 30 -t 2 -i $CAP/endcard_$W.png -filter_complex_script $F \
  -map "[vout]" -map $((NC+1)):a -c:v libx264 -crf $CRF -preset medium -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k $OUT
rm -f $L $F; echo "ASSEMBLED $OUT"
