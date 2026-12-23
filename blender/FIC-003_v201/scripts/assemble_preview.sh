#!/bin/bash
# assemble_preview.sh FRAMES_DIR CAPS_DIR AUDIO.wav OUT.mp4 [W=540]
# frames f0001,f0003,... (every 2nd film frame) -> 30 fps, + fixed-style caption overlays + the CC-BY credit line
# (45.5-50.5 s = end-10 s .. end-5 s) + the DA KRAS FILMS logo (53.5-55.5 s, top band) + SFX (VO pending)
set -e
FR=$1; CAP=$2; AUD=$3; OUT=$4; W=${5:-540}
TMP=$(mktemp -d); i=0
for f in $(ls $FR/f*.jpg | sort); do i=$((i+1)); ln -s "$(readlink -f $f)" $TMP/s_$(printf %05d $i).jpg; done
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
cp $CAP/filter_$W.txt $TMP/filter.txt
echo ";[v$NC][$((NC+1)):v]overlay=0:0:enable='between(t,45.5,50.5)'[vc];[vc][$((NC+2)):v]overlay=0:0:enable='between(t,53.5,55.5)'[vout]" >> $TMP/filter.txt
ffmpeg -v error -y -framerate 30 -i $TMP/s_%05d.jpg $INP -i $CAP/credit_$W.png -i $CAP/logo_$W.png -i $AUD -filter_complex_script $TMP/filter.txt \
  -map "[vout]" -map $((NC+3)):a -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $OUT
rm -rf $TMP; echo "PREVIEW $OUT ($i frames)"
