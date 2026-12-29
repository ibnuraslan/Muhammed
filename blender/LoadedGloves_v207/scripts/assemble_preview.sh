#!/bin/bash
# assemble_preview.sh FRAMES_DIR CAPS_DIR AUDIO.wav OUT.mp4 [W=540]
# frames f_0001,f_0003,... (every 2nd film frame) -> 30 fps, + fixed-style caption overlays + VO/SFX mix
set -e
FR=$1; CAP=$2; AUD=$3; OUT=$4; W=${5:-540}
TMP=$(mktemp -d); i=0
for f in $(ls $FR/f_*.jpg | sort); do i=$((i+1)); ln -s "$(readlink -f $f)" $TMP/s_$(printf %05d $i).jpg; done
INP=""; for p in $(ls $CAP/$W/c_*.png | sort) $(ls $CAP/$W/z_*.png 2>/dev/null); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png $CAP/$W/z_*.png 2>/dev/null | wc -l)
ffmpeg -v error -y -framerate 30 -i $TMP/s_%05d.jpg $INP -i $AUD -filter_complex_script $CAP/filter_$W.txt \
  -map "[v$NC]" -map $((NC+1)):a -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $OUT
rm -rf $TMP; echo "PREVIEW $OUT ($i frames)"
