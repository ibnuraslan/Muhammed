#!/bin/bash
# assemble.sh SEG_DIR CAPS_DIR AUDIO.wav OUT_PREVIEW.mp4 OUT_2K.mp4
# lossless concat of seg_*.mkv (sorted by start frame) -> captions overlay (fixed style) + VO/SFX mix -> 540x960 preview and 2K
set -e
SEG=$1; CAP=$2; AUD=$3; OUT=$4; OUT2K=$5
L=$(mktemp); for f in $(ls $SEG/seg_*.mkv | sort -t_ -k2 -n); do echo "file '$(readlink -f $f)'" >> $L; done
cat $L
ffmpeg -v error -y -f concat -safe 0 -i $L -c copy /tmp/esc005_all.mkv
NF=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 /tmp/esc005_all.mkv); echo "FRAMES $NF"
for W in 540 1440; do
  INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
  NC=$(ls $CAP/$W/c_*.png | wc -l)
  O=$OUT; Q="-crf 18 -preset medium"; [ $W = 1440 ] && { O=$OUT2K; Q="-crf 20 -preset slow"; }
  ffmpeg -v error -y -i /tmp/esc005_all.mkv $INP -i $AUD -filter_complex_script $CAP/filter_$W.txt \
    -map "[v$NC]" -map $((NC+1)):a -c:v libx264 $Q -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $O
  echo "OUT $O $(du -h $O | cut -f1)"
done
