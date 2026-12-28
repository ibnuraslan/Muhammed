#!/bin/bash
# assemble_preview.sh FRAMES_DIR CAPS_DIR AUDIO.wav OUT.mp4 [W=540]
# frames f_0001,f_0003,... (every 2nd film frame) -> 30 fps, + fixed-style caption overlays + VO/SFX mix
set -e
FR=$1; CAP=$2; AUD=$3; OUT=$4; W=${5:-540}
TMP=$(mktemp -d); i=0
for f in $(ls $FR/f_*.jpg | sort); do i=$((i+1)); ln -s "$(readlink -f $f)" $TMP/s_$(printf %05d $i).jpg; done
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
# CC-BY credit (client rule Dec 28): ONE small line ($CAP/$W/credit.png from credit.py) over the final action shot only
# (f2701-2820 = t 45.0-47.0 s, the last 2 s). No logo card, no end card.
T0=${CREDIT_T0:-45.0}
FS=$TMP/filter.txt; cp $CAP/filter_$W.txt $FS
printf ';\n[v%d][%d:v]overlay=0:0:enable=%sgte(t,%s)%s[vc]' $NC $((NC+1)) "'" $T0 "'" >> $FS
ffmpeg -v error -y -framerate 30 -i $TMP/s_%05d.jpg $INP -i $CAP/$W/credit.png -i $AUD -filter_complex_script $FS \
  -map "[vc]" -map $((NC+2)):a -c:v libx264 -crf ${CRF:-18} -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $OUT
rm -rf $TMP; echo "PREVIEW $OUT ($i frames)"
