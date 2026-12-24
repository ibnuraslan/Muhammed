#!/bin/bash
# assemble_segments.sh SEG_DIR CAPS_DIR AUDIO.wav OUT_preview.mp4 OUT_2K.mp4
# lossless FFV1 segments (seg_START_END.mkv, 30 fps) -> concat -> fixed-style caption overlays + VO/SFX mix -> 540x960 preview
# -> 1440x2560 upscale (lanczos) of the same preview.
set -e
SEG=$1; CAP=$2; AUD=$3; OUT=$4; OUT2=$5
L=$(mktemp); for f in $(ls $SEG/seg_*.mkv | sort -t_ -k2 -n); do echo "file '$(readlink -f $f)'" >> $L; done; cat $L
INP=""; for p in $(ls $CAP/540/c_*.png | sort); do INP="$INP -i $p"; done; NC=$(ls $CAP/540/c_*.png | wc -l)
ffmpeg -v error -y -f concat -safe 0 -i $L $INP -i $AUD -filter_complex_script $CAP/filter_540.txt \
  -map "[v$NC]" -map $((NC+1)):a -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $OUT
ffmpeg -v error -y -i $OUT -vf scale=1440:2560:flags=lanczos -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -c:a copy $OUT2
ls -la $OUT $OUT2; rm -f $L
