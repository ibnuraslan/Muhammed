#!/bin/bash
# assemble_final.sh SEG_DIR CAPS_DIR MIX.wav OUT_DIR [NAME_SUFFIX]
# Lossless concat of SEG_DIR/seg_*.mkv (sorted by start frame) -> preview 540x960 and 2K 1440x2560 (30 fps), fixed-style captions,
# the VO + SFX mix, and the 2 s credit end card appended (director rule: credits only on the end card).
set -e
SEG=$1; CAP=$2; AUD=$3; OUT=$4; SUF=${5:-}; mkdir -p "$OUT"
L=$(mktemp); for f in $(ls "$SEG"/seg_*.mkv | sort -t_ -k2,2n); do echo "file '$(readlink -f $f)'" >> $L; done
ffmpeg -v error -y -f concat -safe 0 -i $L -c copy "$OUT/full_lossless$SUF.mkv"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT/full_lossless$SUF.mkv")
for W in 540 1440; do
  H=$((W * 16 / 9)); INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done; NC=$(ls $CAP/$W/c_*.png | wc -l)
  NAME=$([ $W = 540 ] && echo ESC-002_v201_preview$SUF.mp4 || echo ESC-002_v201_2K$SUF.mp4)
  F=$(mktemp); cat $CAP/filter_$W.txt > $F
  printf ";\n[%d:v]loop=loop=-1:size=1:start=0,trim=duration=2,fps=30,scale=%d:%d,setsar=1,format=yuv420p[ec];[v%d]fps=30,format=yuv420p,setsar=1[vm];[vm][ec]concat=n=2:v=1:a=0[vout];[%d:a]apad,atrim=duration=%.3f[aout]" \
    $((NC + 1)) $W $H $NC $((NC + 2)) $(echo "$DUR + 2" | bc) >> $F
  ffmpeg -v error -y -i "$OUT/full_lossless$SUF.mkv" $INP -loop 1 -i $CAP/endcard_$W.png -i "$AUD" -filter_complex_script $F \
    -map "[vout]" -map "[aout]" -c:v libx264 -crf $([ $W = 540 ] && echo 18 || echo ${CRF2K:-17}) -preset slow -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k "$OUT/$NAME"
  rm -f $F; echo "BUILT $OUT/$NAME $(du -h "$OUT/$NAME" | cut -f1)"
done
rm -f $L
