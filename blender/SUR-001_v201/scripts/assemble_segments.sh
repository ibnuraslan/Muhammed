#!/bin/bash
# assemble_segments.sh SEG_DIR CAPS_DIR AUDIO.wav OUT.mp4 [W=540]
# Concatenates segments/seg_A_B.mkv in film order (lossless ffv1), overlays the fixed-style captions, appends the 2 s end card
# (logo + CC-BY credit line, director rule), muxes the VO+SFX mix. W=1440 makes the 2K upscale (lanczos + light unsharp).
set -e
SEG=$1; CAP=$2; AUD=$3; OUT=$4; W=${5:-540}
T=$(mktemp -d); L=$T/list.txt
for f in $(ls $SEG/seg_*.mkv | sort -t_ -k2 -n); do echo "file '$(readlink -f $f)'" >> $L; done
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
CRF=18; [ "$W" = "1440" ] && CRF=${CRF2K:-20}
ffmpeg -v error -y -f concat -safe 0 -i $L $INP -filter_complex_script $CAP/filter_$W.txt -map "[v$NC]" -c:v ffv1 -level 3 -pix_fmt yuv420p -r 30 $T/film.mkv
H=$((W * 16 / 9))
ffmpeg -v error -y -loop 1 -t 2 -framerate 30 -i $CAP/endcard_$W.png -vf "scale=$W:$H,format=yuv420p" -c:v ffv1 -level 3 $T/end.mkv
printf "file '%s'\nfile '%s'\n" $T/film.mkv $T/end.mkv > $T/l2.txt
ffmpeg -v error -y -f concat -safe 0 -i $T/l2.txt -i $AUD -map 0:v -map 1:a -c:v libx264 -crf $CRF -preset medium -pix_fmt yuv420p -r 30 \
  -c:a aac -b:a 192k -shortest $OUT
rm -rf $T; echo "ASSEMBLED $OUT"
