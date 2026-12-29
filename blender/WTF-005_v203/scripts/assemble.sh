#!/bin/bash
# WTF-005 assembly: assemble.sh SEG_DIR OUT.mp4 [W=540]
# Concatenates segments/seg_A_B.mkv in film order (lossless), applies the per-shot grade (lab shots: gamma 0.75, contrast 1.15,
# saturation 1.7; micro shots: contrast 1.25, saturation 1.05; both measured to pass blender/style/style_check.py), overlays the
# captions + the small CC-BY line over the last 2 s (no logo, no end card: client rule Dec 28) from timing/captions, muxes timing/mix.wav (VO + SFX). W=1440 = the 2K.
set -e
HERE="$(cd "$(dirname "$0")/.." && pwd)"
SEG=$1; OUT=$2; W=${3:-540}; CAP=$HERE/timing/captions; AUD=$HERE/timing/mix.wav
LAB="between(t,0,2.016)+between(t,3.800,5.266)+between(t,7.300,8.783)+between(t,10.766,13.183)+between(t,15.083,16.099)+between(t,17.050,19.083)+between(t,22.250,23.333)+between(t,25.933,29.1)"
G="eq=gamma=0.75:contrast=1.15:saturation=1.7:enable='$LAB',eq=contrast=1.25:saturation=1.05:enable='not($LAB)'"
L=$(mktemp); for f in $(ls $SEG/seg_*.mkv | sort -t_ -k2 -n); do echo "file '$(readlink -f $f)'" >> $L; done
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
F=$(mktemp); sed "1s#^\[0:v\]\(.*\)\[v0\]#[0:v]$G,\1[v0]#" $CAP/filter_$W.txt > $F
CRF=18; [ "$W" = "1440" ] && CRF=${CRF2K:-20}
ffmpeg -v error -y -f concat -safe 0 -i $L $INP -i $AUD -filter_complex_script $F \
  -map "[v$NC]" -map $((NC+1)):a -c:v libx264 -crf $CRF -preset medium -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -shortest $OUT
rm -f $L $F; echo "ASSEMBLED $OUT"
