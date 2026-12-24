#!/bin/bash
# WTF-009 assembly: assemble.sh SEG_DIR OUT.mp4 [W=540]
# Concatenates segments/seg_A_B.mkv in film order (lossless), applies the grade, overlays the captions and, on the moving tail
# after the VO (31.57 s to the end), the end card (logo + CC-BY credit line, the only credits in the film); muxes timing/mix.wav.
# W=1440 = the 2K (lanczos + light unsharp).
set -e
HERE="$(cd "$(dirname "$0")/.." && pwd)"
SEG=$1; OUT=$2; W=${3:-540}; CAP=$HERE/timing/captions; AUD=$HERE/timing/mix.wav
LAB="between(t,0,2.61)+between(t,14.44,16.96)+between(t,25.16,34)"     # lab shots (S1, S5, S7); the rest is the artery
G=${GRADE:-"eq=gamma=0.78:contrast=1.22:saturation=1.75:enable='$LAB',eq=contrast=1.18:saturation=1.12:enable='not($LAB)'"}   # style_check PASS 4/5 on the proxy
L=$(mktemp); for f in $(ls $SEG/seg_*.mkv | sort -t_ -k2 -n); do echo "file '$(readlink -f $f)'" >> $L; done
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
F=$(mktemp); sed "1s#^\[0:v\]\(.*\)\[v0\]#[0:v]$G,\1[v0]#" $CAP/filter_$W.txt > $F
echo ";
[v$NC][$((NC+2)):v]overlay=0:0:enable='gte(t,31.570)'[vout]" >> $F
CRF=18; [ "$W" = "1440" ] && CRF=${CRF2K:-20}
ffmpeg -v error -y -f concat -safe 0 -i $L $INP -i $AUD -i $CAP/endcard_$W.png -filter_complex_script $F \
  -map "[vout]" -map $((NC+1)):a -c:v libx264 -crf $CRF -preset medium -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -shortest $OUT
rm -f $L $F; echo "ASSEMBLED $OUT"
