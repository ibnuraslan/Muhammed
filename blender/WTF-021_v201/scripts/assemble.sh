#!/bin/bash
# assemble.sh SEG_DIR CAPS_DIR AUDIO.wav OUT.mp4 [W=540] [CRF=18]
# lossless segments (seg_S_E.mkv, sorted by S) -> one 30 fps stream + caption overlays (captions.py) + the VO/SFX mix
set -e
SEG=$1; CAP=$2; AUD=$3; OUT=$4; W=${5:-540}; CRF=${6:-18}
L=$(mktemp); for s in $(ls $SEG/seg_*.mkv | sort -t_ -k2 -n); do echo "file '$(readlink -f $s)'" >> $L; done
FULL=$(mktemp --suffix=.mkv); ffmpeg -v error -y -f concat -safe 0 -i $L -c copy $FULL
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
ffmpeg -v error -y -i $FULL $INP -i $AUD -filter_complex_script $CAP/filter_$W.txt \
  -map "[v$NC]" -map $((NC+1)):a -c:v libx264 -crf $CRF -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $OUT
echo "PREVIEW $OUT ($(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 $FULL) frames)"; rm -f $L $FULL
