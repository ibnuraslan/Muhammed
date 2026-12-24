#!/bin/bash
# assemble_preview.sh FRAMES_DIR CAPS_DIR AUDIO.wav OUT.mp4 [W=540] [CRF=18]
# frames f_0001,f_0003,... (every 2nd film frame) -> 30 fps, + fixed-style caption overlays + VO/SFX mix
set -e
FR=$1; CAP=$2; AUD=$3; OUT=$4; W=${5:-540}; CRF=${6:-18}
TMP=$(mktemp -d); i=0; EXT=png; ls $FR/f_*.jpg >/dev/null 2>&1 && EXT=jpg
for f in $(ls $FR/f_*.jpg $FR/f_*.png 2>/dev/null | sort); do i=$((i+1)); ln -s "$(readlink -f $f)" $TMP/s_$(printf %05d $i).${f##*.}; done
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
ffmpeg -v error -y -framerate 30 -i $TMP/s_%05d.$EXT $INP -i $AUD -filter_complex_script $CAP/filter_$W.txt \
  -map "[v$NC]" -map $((NC+1)):a -c:v libx264 -crf $CRF -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $OUT
rm -rf $TMP; echo "PREVIEW $OUT ($i frames)"
