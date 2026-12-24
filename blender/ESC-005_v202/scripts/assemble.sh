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
  if [ $W = 540 ]; then
    ffmpeg -v error -y -i /tmp/esc005_all.mkv $INP -i $AUD -filter_complex_script $CAP/filter_$W.txt \
      -map "[v$NC]" -map $((NC+1)):a -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $OUT
    echo "OUT $OUT $(du -h $OUT | cut -f1)"
  else   # 2K: two-pass at a fixed bitrate so the file stays <= 95 MB (11.2 Mbit/s video + 192k audio for 62.8 s ~ 89 MB)
    for P in 1 2; do
      if [ $P = 1 ]; then A="-an -f null /dev/null"; else A="-map $((NC+1)):a -c:a aac -b:a 192k -shortest -movflags +faststart $OUT2K"; fi
      ffmpeg -v error -y -i /tmp/esc005_all.mkv $INP -i $AUD -filter_complex_script $CAP/filter_$W.txt -map "[v$NC]" \
        -c:v libx264 -preset slow -b:v 11200k -pass $P -passlogfile /tmp/esc005_2k -pix_fmt yuv420p $A
    done
    echo "OUT $OUT2K $(du -h $OUT2K | cut -f1)"
  fi
done
