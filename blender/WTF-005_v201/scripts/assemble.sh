#!/bin/bash
# WTF-005 assembly: assemble.sh SEG_DIR OUT.mp4 [W=540]
# Concatenates segments/seg_A_B.mkv in film order (lossless), applies the per-shot grade (lab shots: gamma 0.75, contrast 1.15,
# saturation 1.7; micro shots: contrast 1.25, saturation 1.05; both measured to pass blender/style/style_check.py), overlays the
# captions + logo (26.6-28.5 s) + a 2 s end card with the CC-BY line from timing/captions, muxes timing/mix.wav (VO + SFX). W=1440 = the 2K.
set -e
HERE="$(cd "$(dirname "$0")/.." && pwd)"
SEG=$1; OUT=$2; W=${3:-540}; CAP=$HERE/timing/captions; AUD=$HERE/timing/mix.wav
LAB="between(t,0,2.016)+between(t,10.766,13.183)+between(t,17.050,19.083)+between(t,25.933,29.1)"
G="eq=gamma=0.75:contrast=1.15:saturation=1.7:enable='$LAB',eq=contrast=1.25:saturation=1.05:enable='not($LAB)'"
L=$(mktemp); for f in $(ls $SEG/seg_*.mkv | sort -t_ -k2 -n); do echo "file '$(readlink -f $f)'" >> $L; done
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
F=$(mktemp); sed "1s#^\[0:v\]\(.*\)\[v0\]#[0:v]$G,\1[v0]#" $CAP/filter_$W.txt > $F
CRF=18; [ "$W" = "1440" ] && CRF=${CRF2K:-20}
# 2 s end card (credit line, director rule) after the film
H=$((W * 16 / 9)); echo ";
[v$NC]setsar=1,format=yuv420p[vf];[$((NC+2)):v]scale=$((W*2)):$((H*2)),zoompan=z='1+0.0012*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=60:s=${W}x${H}:fps=30,setsar=1,format=yuv420p[card];[vf][card]concat=n=2:v=1:a=0[vout]" >> $F
ffmpeg -v error -y -f concat -safe 0 -i $L $INP -i $AUD -i $CAP/endcard_$W.png -filter_complex_script $F \
  -map "[vout]" -map $((NC+1)):a -c:v libx264 -crf $CRF -preset medium -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -shortest $OUT
rm -f $L $F; echo "ASSEMBLED $OUT"
