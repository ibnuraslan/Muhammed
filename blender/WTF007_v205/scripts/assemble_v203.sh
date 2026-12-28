#!/bin/bash
# assemble_v203.sh FRAMES_DIR CAPS_DIR AUDIO.wav CARD.png OUT.mp4 [W=540]
# film (captions, NO mid-film credit) + a 2 s end card with the CC-BY credit (director review, v203); audio padded with 2 s silence
set -e
FR=$1; CAP=$2; AUD=$3; CARD=$4; OUT=$5; W=${6:-540}
TMP=$(mktemp -d); i=0
for f in $(ls $FR/f_*.jpg | sort); do i=$((i+1)); ln -s "$(readlink -f $f)" $TMP/s_$(printf %05d $i).jpg; done
for k in $(seq 1 60); do i=$((i+1)); ln -s "$(readlink -f $CARD)" $TMP/s_$(printf %05d $i).jpg 2>/dev/null || true; done
# card frames are PNG: convert once to jpg at the frame size
H=$(( W * 16 / 9 )); ffmpeg -v error -y -i $CARD -vf scale=540:960 -q:v 2 $TMP/card.jpg
for k in $(seq $((i-59)) $i); do rm -f $TMP/s_$(printf %05d $k).jpg; ln -s $TMP/card.jpg $TMP/s_$(printf %05d $k).jpg; done
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
sed -E "s/between\(t,([0-9.]+),(30\.[0-9]+)\)/between(t,\1,29.999)/" $CAP/filter_$W.txt > $TMP/filter.txt
if [ "$W" != "540" ]; then
  # 2K: the card frames would be upscaled from 540; overlay the native 1440 card for the last 2 s instead
  echo ";[v$NC][$((NC+1)):v]overlay=0:0:enable='gte(t,30.0)'[vout]" >> $TMP/filter.txt; CARDIN="-loop 1 -i $CARD"
else
  echo ";[v$NC]null[vout]" >> $TMP/filter.txt; CARDIN="-loop 1 -i $CARD"
fi
ffmpeg -v error -y -f s16le -ar 48000 -ac 2 -t 2 -i /dev/zero $TMP/sil.wav
ffmpeg -v error -y -i $AUD -i $TMP/sil.wav -filter_complex "[0:a]atrim=0:30,asetpts=N/SR/TB[a0];[a0][1:a]concat=n=2:v=0:a=1[a]" -map "[a]" $TMP/aud.wav
ffmpeg -v error -y -framerate 30 -i $TMP/s_%05d.jpg $INP $CARDIN -i $TMP/aud.wav -filter_complex_script $TMP/filter.txt \
  -map "[vout]" -map $((NC+2)):a -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -t 32 $OUT
rm -rf $TMP; echo "ASSEMBLED $OUT ($i frames incl. 60-frame end card)"
