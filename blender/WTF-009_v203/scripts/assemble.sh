#!/bin/bash
# WTF-009 assembly: assemble.sh SEG_DIR OUT.mp4 [W=540]
# Concatenates segments/seg_A_B.mkv in film order (lossless), applies the grade, overlays the captions and the ONE small CC-BY credit
# line over the last 2 s of the final shot (client rule Dec 28: no logo card, no end card); muxes timing/mix.wav.
# W=1440 = the 2K (lanczos + light unsharp).
set -e
HERE="$(cd "$(dirname "$0")/.." && pwd)"
SEG=$1; OUT=$2; W=${3:-540}; CAP=$HERE/timing/captions; AUD=$HERE/timing/mix.wav
LAB="between(t,0,2.61)+between(t,5.60,8.21)+between(t,11.66,12.94)+between(t,14.44,16.96)+between(t,25.16,34)"   # lab/clinic shots; the rest is the artery
G=${GRADE:-"eq=contrast=1.12:saturation=1.45:enable='$LAB',eq=contrast=1.18:saturation=1.12:enable='not($LAB)'"}   # v202 (lab exposure -0.45): style_check PASS 4/5, whites not blown
L=$(mktemp); for f in $(ls $SEG/seg_*.mkv | sort -t_ -k2 -n); do echo "file '$(readlink -f $f)'" >> $L; done
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
F=$(mktemp); sed "1s#^\[0:v\]\(.*\)\[v0\]#[0:v]$G,\1[v0]#" $CAP/filter_$W.txt > $F
echo ";
[v$NC][$((NC+2)):v]overlay=0:0:enable='gte(t,31.560)'[vout]" >> $F
CRF=18; [ "$W" = "1440" ] && CRF=${CRF2K:-20}
ffmpeg -v error -y -f concat -safe 0 -i $L $INP -i $AUD -i $CAP/credit_$W.png -filter_complex_script $F \
  -map "[vout]" -map $((NC+1)):a -c:v libx264 -crf $CRF -preset medium -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -shortest $OUT
rm -f $L $F; echo "ASSEMBLED $OUT"
