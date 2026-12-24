#!/bin/bash
# assemble.sh SEG_DIR WORK_DIR  -> WTF-010_v201_preview.mp4 (540x960 30 fps) + WTF-010_v201_2K.mp4 (1440x2560), captions + VO/SFX mix
set -e
D=$(cd "$(dirname "$0")/.." && pwd); SEG=$1; W=$2; mkdir -p $W
python3 $D/scripts/captions.py $D/scripts/vo.words.json $W/caps > /dev/null
python3 $D/scripts/mix_sfx.py ${SFX_DIR:-$W/sfx} $D/WTF-010_v201_VO.mp3 $W/mix.wav
ls $SEG/seg_*.mkv | sort -t_ -k2 -n | sed "s|^|file '|; s|$|'|" > $W/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $W/list.txt -c copy $W/full.mkv
N=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $W/full.mkv); echo "FRAMES $N (expect 1043)"
for R in 540 1440; do
  INP=""; for p in $(ls $W/caps/$R/c_*.png | sort); do INP="$INP -i $p"; done; NC=$(ls $W/caps/$R/c_*.png | wc -l)
  OUT=$D/WTF-010_v201_preview.mp4; CRF=18; [ $R = 1440 ] && OUT=$D/WTF-010_v201_2K.mp4 && CRF=${CRF2K:-24}
  ffmpeg -v error -y -i $W/full.mkv $INP -i $W/mix.wav -filter_complex_script $W/caps/filter_$R.txt \
    -map "[v$NC]" -map $((NC+1)):a -c:v libx264 -crf $CRF -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $OUT
  ls -la $OUT
done
