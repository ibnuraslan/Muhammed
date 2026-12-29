#!/bin/bash
# WTF-018 assembly: assemble.sh SEG_DIR OUT.mp4 [W=540]
# Concatenates segments/seg_A_B.mkv in film order (lossless), applies the per-set grade (boat: contrast 1.45, brightness +0.05,
# saturation 1.75; reef: gamma 0.8, contrast 1.55, saturation 2.15 - both measured to pass blender/style/style_check.py 4/5),
# overlays the captions + the end card (logo + CC-BY line, 27.4 s-end, over the moving film) and muxes timing/mix.wav (VO + SFX).
# W=1440 = the 2K (lanczos + light unsharp).
set -e
HERE="$(cd "$(dirname "$0")/.." && pwd)"
SEG=$1; OUT=$2; W=${3:-540}; CAP=$HERE/timing/captions; AUD=$HERE/timing/mix.wav
BOAT="between(t,0,1.39)+between(t,16.6,21.71)+between(t,27.4,29.6)"
G="eq=gamma=1.0:contrast=1.45:brightness=0.05:saturation=1.75:enable='$BOAT',eq=gamma=0.8:contrast=1.55:saturation=2.15:enable='not($BOAT)'"
L=$(mktemp); for f in $(ls $SEG/seg_*.mkv | sort -t_ -k2 -n); do echo "file '$(readlink -f $f)'" >> $L; done
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
F=$(mktemp); sed "1s#^\[0:v\]\(.*\)\[v0\]#[0:v]$G,\1[v0]#" $CAP/filter_$W.txt > $F
CRF=18; [ "$W" = "1440" ] && CRF=${CRF2K:-20}
ffmpeg -v error -y -f concat -safe 0 -i $L $INP -i $AUD -filter_complex_script $F \
  -map "[v$NC]" -map $((NC+1)):a -c:v libx264 -crf $CRF -preset medium -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -shortest $OUT
rm -f $L $F; echo "ASSEMBLED $OUT"
