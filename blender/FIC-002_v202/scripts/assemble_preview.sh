#!/bin/bash
# assemble_preview.sh FRAMES_DIR CAPS_DIR AUDIO.wav OUT.mp4 [W=540]
# frames f0001,f0003,... (every 2nd film frame) -> 30 fps, + fixed-style caption overlays + the CC-BY credit line
# (end-10 s .. end-5 s; VO-timed film 46.35 s -> 36.35-41.35) + the SFX mix (+VO when it exists)
set -e
FR=$1; CAP=$2; AUD=$3; OUT=$4; W=${5:-540}
TMP=$(mktemp -d); i=0
for f in $(ls $FR/f*.jpg | sort); do i=$((i+1)); ln -s "$(readlink -f $f)" $TMP/s_$(printf %05d $i).jpg; done
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
cp $CAP/filter_$W.txt $TMP/filter.txt
# director rule: no credit line over the film; a 2 s end card (blurred last frame + credits) is appended
python3 $(dirname $0)/endcard.py "$(ls $FR/f*.jpg | sort | tail -1)" $TMP/card > /dev/null
echo ";[$((NC+1)):v]scale=iw:ih,setsar=1,format=yuv420p[card];[v$NC]format=yuv420p,setsar=1[film];[film][card]concat=n=2:v=1:a=0[vout]" >> $TMP/filter.txt
ffmpeg -v error -y -framerate 30 -i $TMP/s_%05d.jpg $INP -loop 1 -framerate 30 -t 2 -i $TMP/card/endcard_$W.png -i $AUD -filter_complex_script $TMP/filter.txt \
  -map "[vout]" -map $((NC+2)):a -af apad -c:v libx264 -crf ${CRF:-18} -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $OUT
rm -rf $TMP; echo "PREVIEW $OUT ($i frames)"
