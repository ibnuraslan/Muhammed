#!/bin/bash
# assemble_segments.sh SEG_DIR CAPS_DIR AUDIO.wav OUT.mp4 [W=540]  (from SUR-001 v201)
# Concatenates segments/seg_A_B.mkv in film order (lossless ffv1), overlays the captions + the CC-BY credit line, muxes VO+SFX.
# W=1440 makes the 2K upscale (lanczos + light unsharp).
set -e
SEG=$1; CAP=$2; AUD=$3; OUT=$4; W=${5:-540}
L=$(mktemp); for f in $(ls $SEG/seg_*.mkv | sort -t_ -k2 -n); do echo "file '$(readlink -f $f)'" >> $L; done
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
CRF=18; [ "$W" = "1440" ] && CRF=${CRF2K:-20}
ffmpeg -v error -y -f concat -safe 0 -i $L $INP -i $AUD -filter_complex_script $CAP/filter_$W.txt \
  -map "[v$NC]" -map $((NC+1)):a -c:v libx264 -crf $CRF -preset medium -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -shortest $OUT
rm -f $L; echo "ASSEMBLED $OUT"
# director rule (Dec 24): the CC-BY credit line only on a 2 s end card (aqua), appended after the film
if [ -f $CAP/credit_$W.png ]; then
  H=$(( W * 16 / 9 )); CARD=$(mktemp --suffix=.mp4); FULL=$(mktemp --suffix=.mp4)
  ffmpeg -v error -y -f lavfi -i color=c=0x3FC1D9:s=${W}x${H}:r=30:d=2 -i $CAP/credit_$W.png -f lavfi -i anullsrc=r=48000:cl=stereo \
    -filter_complex "[0:v][1:v]overlay=0:-$(( H * 40 / 100 )):format=auto[v]" -map "[v]" -map 2:a -t 2 -c:v libx264 -crf $CRF -pix_fmt yuv420p -c:a aac -b:a 192k $CARD
  L2=$(mktemp); echo "file '$(readlink -f $OUT)'" > $L2; echo "file '$CARD'" >> $L2
  ffmpeg -v error -y -f concat -safe 0 -i $L2 -c:v libx264 -crf $CRF -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k $FULL && mv $FULL $OUT
  rm -f $CARD $L2; echo "END CARD added"
fi
