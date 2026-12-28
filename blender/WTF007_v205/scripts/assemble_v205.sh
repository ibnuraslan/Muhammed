#!/bin/bash
# assemble_v205.sh FRAMES_DIR CAPS_DIR AUDIO.wav CREDIT_DIR OUT.mp4 [W=540]
# 30.0 s film, ends on the final action shot (NO end card, client Dec 28); captions clamped to 30.0 s;
# the small CC-BY credit line over the last 2 s (28.0-30.0 s) only.
set -e
FR=$1; CAP=$2; AUD=$3; CRD=$4; OUT=$5; W=${6:-540}
TMP=$(mktemp -d); i=0
for f in $(ls $FR/f_*.jpg | sort); do i=$((i+1)); ln -s "$(readlink -f $f)" $TMP/s_$(printf %05d $i).jpg; done
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
sed -E "s/between\(t,([0-9.]+),(30\.[0-9]+)\)/between(t,\1,29.999)/" $CAP/filter_$W.txt > $TMP/filter.txt
echo ";[v$NC][$((NC+1)):v]overlay=0:0:enable='between(t,28.0,30.0)'[vout]" >> $TMP/filter.txt
ffmpeg -v error -y -framerate 30 -i $TMP/s_%05d.jpg $INP -i $CRD/credit_$W.png -i $AUD -filter_complex_script $TMP/filter.txt \
  -map "[vout]" -map $((NC+2)):a -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -t 30 $OUT
rm -rf $TMP; echo "ASSEMBLED $OUT ($i frames, 30.0 s, credit 28.0-30.0 s)"
