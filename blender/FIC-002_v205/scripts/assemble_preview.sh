#!/bin/bash
# assemble_preview.sh FRAMES_DIR CAPS_DIR AUDIO.wav OUT.mp4 [W=540]
# frames f0001,f0003,... (every 2nd film frame) -> 30 fps, + fixed-style caption overlays + the CC-BY credit line
# (one small line over the last 2 s of the final shot; no end card) + the SFX mix (+VO when it exists)
set -e
FR=$1; CAP=$2; AUD=$3; OUT=$4; W=${5:-540}
TMP=$(mktemp -d); i=0
for f in $(ls $FR/f*.jpg | sort); do i=$((i+1)); ln -s "$(readlink -f $f)" $TMP/s_$(printf %05d $i).jpg; done
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
cp $CAP/filter_$W.txt $TMP/filter.txt
# client rule (Dec 28): NO end card / logo card / title. The film ends on the final action shot; ONE small CC-BY line
# (credit_line.py) is laid over its last 2 s only.
python3 $(dirname $0)/credit_line.py $TMP/cr > /dev/null
D=$(python3 -c "print(f'{$i/30:.3f}')"); T0=$(python3 -c "print(f'{$i/30-2:.3f}')")
echo ";[v$NC][$((NC+1)):v]overlay=0:0:enable='between(t,$T0,$D)',format=yuv420p,setsar=1[vout]" >> $TMP/filter.txt
ffmpeg -v error -y -framerate 30 -i $TMP/s_%05d.jpg $INP -loop 1 -framerate 30 -i $TMP/cr/credit_$W.png -i $AUD -filter_complex_script $TMP/filter.txt \
  -map "[vout]" -map $((NC+2)):a -af apad -c:v libx264 -crf ${CRF:-18} -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -t $D $OUT
rm -rf $TMP; echo "PREVIEW $OUT ($i frames)"
