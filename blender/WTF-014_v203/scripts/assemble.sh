#!/bin/bash
# assemble.sh FRAMES_DIR WORK_DIR [SFX_DIR]
#   FRAMES_DIR: preview frames f_0001.png, f_0003.png ... f_2085.png (odd film frames = 30 fps), from render_range.sh / render_range.py
#   -> WTF-014_v203_preview.mp4 (540x960 30 fps) + WTF-014_v203_2K.mp4 (1440x2560), fixed-style captions + VO/SFX mix
set -e
D=$(cd "$(dirname "$0")/.." && pwd); FR=$1; W=$2; SFX=${3:-$W/sfx}; mkdir -p $W
[ -f $W/caps/filter_540.txt ] || python3 $D/scripts/captions.py $D/scripts/vo.words.json $W/caps > /dev/null
[ -f $W/mix.wav ] || python3 $D/scripts/mix_sfx.py $SFX $D/WTF-014_v203_VO.mp3 $W/mix.wav
rm -rf $W/seq; mkdir -p $W/seq; i=0; miss=0
for f in $(seq 1 2 2229); do p=$FR/f_$(printf %04d $f).png; [ -f $p ] || { miss=$((miss+1)); echo "MISSING $p"; }
  i=$((i+1)); ln -s "$p" $W/seq/s_$(printf %05d $i).png; done
[ $miss -eq 0 ] || { echo "$miss frames missing"; exit 1; }
for R in 540 1440; do
  INP=""; for p in $(ls $W/caps/$R/c_*.png | sort); do INP="$INP -i $p"; done; NC=$(ls $W/caps/$R/c_*.png | wc -l)
  OUT=$D/WTF-014_v203_preview.mp4; CRF=18; [ $R = 1440 ] && OUT=$D/WTF-014_v203_2K.mp4 && CRF=${CRF2K:-23}
  ffmpeg -v error -y -framerate 30 -i $W/seq/s_%05d.png $INP -i $W/mix.wav -filter_complex_script $W/caps/filter_$R.txt \
    -map "[v$NC]" -map $((NC+1)):a -c:v libx264 -crf $CRF -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $OUT
  # v202: 2 s credit end card (film 35.18-37.17 s), overlaid on the moving final push-in
  [ -f $W/endcard_$R.png ] || python3 $D/scripts/endcard.py $R $W/endcard_$R.png
  ffmpeg -v error -y -i $OUT -i $W/endcard_$R.png -filter_complex "[0:v][1:v]overlay=0:0:enable='gte(t,35.18)'[v]" -map "[v]" -map 0:a \
    -c:v libx264 -crf $CRF -preset medium -pix_fmt yuv420p -c:a copy $W/ec_tmp.mp4 && mv $W/ec_tmp.mp4 $OUT
  ls -la $OUT
done
