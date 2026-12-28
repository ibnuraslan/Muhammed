#!/bin/bash
# assemble_final.sh FRAMES_DIR CAPS_DIR CREDIT_DIR AUDIO.wav OUT.mp4 [W=540] [CRF=18]
# every-2nd-frame preview (f_0001, f_0003, ...) -> 30 fps + fixed-style captions + the ONE-line CC-BY credit over the LAST 2 s.
# No end card, no logo card (client, Dec 28 2026). Audio is cut to the picture (-shortest).
set -e
FR=$1; CAP=$2; CRD=$3; AUD=$4; OUT=$5; W=${6:-540}; CRF=${7:-18}
TMP=$(mktemp -d); i=0
for f in $(ls $FR/f_*.jpg | sort); do i=$((i+1)); ln -s "$(readlink -f $f)" $TMP/s_$(printf %05d $i).jpg; done
DUR=$(python3 -c "print($i/30)"); T0=$(python3 -c "print(round($i/30-2,3))")
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
cp $CAP/filter_$W.txt $TMP/f.txt
echo ";[v$NC][$((NC+1)):v]overlay=0:0:enable='gte(t,$T0)'[vout]" >> $TMP/f.txt
ffmpeg -v error -y -framerate 30 -i $TMP/s_%05d.jpg $INP -i $CRD/credit_$W.png -i $AUD -filter_complex_script $TMP/f.txt \
  -map "[vout]" -map $((NC+2)):a -c:v libx264 -crf $CRF -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $OUT
rm -rf $TMP; echo "FINAL $OUT ($i frames, ${DUR}s, credit from ${T0}s)"
