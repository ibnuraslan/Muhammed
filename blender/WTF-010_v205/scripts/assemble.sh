#!/bin/bash
# assemble.sh FRAMES_DIR WORK_DIR [SFX_DIR]
#   FRAMES_DIR: preview frames f_0001.png, f_0003.png ... f_2085.png (odd film frames = 30 fps), from render_range.sh / render_range.py
#   -> WTF-010_v205_preview.mp4 (540x960 30 fps) + WTF-010_v205_2K.mp4 (1440x2560), fixed-style captions + VO/SFX mix
set -e
D=$(cd "$(dirname "$0")/.." && pwd); FR=$1; W=$2; SFX=${3:-$W/sfx}; mkdir -p $W
[ -f $W/caps/filter_540.txt ] || python3 $D/scripts/captions.py $D/scripts/vo.words.json $W/caps > /dev/null
[ -f $W/mix.wav ] || python3 $D/scripts/mix_sfx.py $SFX $D/WTF-010_v205_VO.mp3 $W/mix.wav
rm -rf $W/seq; mkdir -p $W/seq; i=0; miss=0
for f in $(seq 1 2 2085); do p=$FR/f_$(printf %04d $f).png; [ -f $p ] || { miss=$((miss+1)); echo "MISSING $p"; }
  i=$((i+1)); ln -s "$p" $W/seq/s_$(printf %05d $i).png; done
[ $miss -eq 0 ] || { echo "$miss frames missing"; exit 1; }
# credit line over the last 2 s of the final shot (client rule, Dec 28); NO end card
python3 $D/scripts/credit.py $W/credit > /dev/null
for R in 540 1440; do
  INP=""; for p in $(ls $W/caps/$R/c_*.png | sort); do INP="$INP -i $p"; done; NC=$(ls $W/caps/$R/c_*.png | wc -l)
  OUT=$D/WTF-010_v205_preview.mp4; CRF=18; [ $R = 1440 ] && OUT=$D/WTF-010_v205_2K.mp4 && CRF=${CRF2K:-23}
  cp $W/caps/filter_$R.txt $W/filter_cr_$R.txt
  printf ';\n[v%d][%d:v]overlay=0:0:enable=%s[vcr]' $NC $((NC+2)) "'between(t,32.75,34.80)'" >> $W/filter_cr_$R.txt
  ffmpeg -v error -y -framerate 30 -i $W/seq/s_%05d.png $INP -i $W/mix.wav -i $W/credit/credit_$R.png -filter_complex_script $W/filter_cr_$R.txt \
    -map "[vcr]" -map $((NC+1)):a -c:v libx264 -crf $CRF -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $OUT
  ls -la $OUT
done
