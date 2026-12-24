#!/bin/bash
# (from C27, + CC-BY credit overlay) assemble_preview.sh FRAMES_DIR CAPS_DIR AUDIO.wav OUT.mp4 [W=540]
# frames f_0001,f_0003,... (every 2nd film frame) -> 30 fps, + fixed-style caption overlays + credit line + VO/SFX mix
# Credit window: default end-10 s..end-5 s; override with CREDIT_T0/CREDIT_T1 (seconds, e.g. an end card), or CREDIT=none to drop it.
set -e
FR=$1; CAP=$2; AUD=$3; OUT=$4; W=${5:-540}
TMP=$(mktemp -d); i=0
for f in $(ls $FR/f_*.jpg | sort); do i=$((i+1)); ln -s "$(readlink -f $f)" $TMP/s_$(printf %05d $i).jpg; done
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
DUR=$(python3 -c "print($i/30)"); C0=${CREDIT_T0:-$(python3 -c "print(round($i/30-10,3))")}; C1=${CREDIT_T1:-$(python3 -c "print(round($i/30-5,3))")}
[ "${CREDIT:-on}" = "none" ] && { C0=-2; C1=-1; }
cp $CAP/filter_$W.txt $TMP/filter.txt
echo ";[v$NC][$((NC+1)):v]overlay=0:0:enable='between(t,$C0,$C1)'[vout]" >> $TMP/filter.txt
ffmpeg -v error -y -framerate 30 -i $TMP/s_%05d.jpg $INP -i $CAP/credit_$W.png -i $AUD -filter_complex_script $TMP/filter.txt \
  -map "[vout]" -map $((NC+2)):a -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $OUT
rm -rf $TMP; echo "PREVIEW $OUT ($i frames, ${DUR}s, credit $C0-$C1 s)"
