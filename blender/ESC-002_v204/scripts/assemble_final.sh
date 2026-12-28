#!/bin/bash
# assemble_final.sh SEG_DIR CAPS_DIR MIX.wav OUT_DIR [NAME_SUFFIX]
# Lossless concat of SEG_DIR/seg_*.mkv (sorted by start frame) -> preview 540x960 and 2K 1440x2560 (30 fps), fixed-style captions,
# the VO + SFX mix. NO end card (client rule, Dec 28): the film ends on the final action shot, with the one small CC-BY
# line (CAPS_DIR/credit_W.png from credit_line.py) over its last 2 s.
set -e
SEG=$1; CAP=$2; AUD=$3; OUT=$4; SUF=${5:-}; mkdir -p "$OUT"
L=$(mktemp); for f in $(ls "$SEG"/seg_*.mkv | sort -t_ -k2,2n); do echo "file '$(readlink -f $f)'" >> $L; done
ffmpeg -v error -y -f concat -safe 0 -i $L -c copy "$OUT/full_lossless$SUF.mkv"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT/full_lossless$SUF.mkv")
for W in 540 1440; do
  H=$((W * 16 / 9)); INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done; NC=$(ls $CAP/$W/c_*.png | wc -l)
  NAME=$([ $W = 540 ] && echo ESC-002_v204_preview$SUF.mp4 || echo ESC-002_v204_2K$SUF.mp4)
  F=$(mktemp); cat $CAP/filter_$W.txt > $F
  printf ";\n[v%d][%d:v]overlay=0:0:enable='between(t,%.3f,%.3f)',fps=30,format=yuv420p,setsar=1[vout];[%d:a]apad,atrim=duration=%.3f[aout]" \
    $NC $((NC + 1)) $(echo "$DUR - 2" | bc) $DUR $((NC + 2)) $DUR >> $F
  ffmpeg -v error -y -i "$OUT/full_lossless$SUF.mkv" $INP -i $CAP/credit_$W.png -i "$AUD" -filter_complex_script $F \
    -map "[vout]" -map "[aout]" -c:v libx264 -crf $([ $W = 540 ] && echo 18 || echo ${CRF2K:-17}) -preset slow -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k "$OUT/$NAME"
  rm -f $F; echo "BUILT $OUT/$NAME $(du -h "$OUT/$NAME" | cut -f1)"
done
rm -f $L
