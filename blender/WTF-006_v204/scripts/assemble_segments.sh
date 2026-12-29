#!/bin/bash
# assemble_segments.sh SEG_DIR CAPS_DIR AUDIO.wav OUT.mp4 [W=540]  (from SUR-001 v201)
# Concatenates segments/seg_A_B.mkv in film order (lossless ffv1), overlays the captions + the CC-BY credit line, muxes VO+SFX.
# W=1440 makes the 2K upscale (lanczos + light unsharp).
set -e
SEG=$1; CAP=$2; AUD=$3; OUT=$4; W=${5:-540}
L=$(mktemp); for f in $(ls $SEG/seg_*.mkv | sort -t_ -k2 -n); do echo "file '$(readlink -f $f)'" >> $L; done
GF=$(mktemp); sed "s/^\[0:v\]/[0:v]eq=saturation=1.15:contrast=1.08,/" $CAP/filter_$W.txt > $GF   # style-gate grade (saturation 0.29 -> 0.34)
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
CRF=18; [ "$W" = "1440" ] && CRF=${CRF2K:-20}
ffmpeg -v error -y -f concat -safe 0 -i $L $INP -i $AUD -filter_complex_script $GF \
  -map "[v$NC]" -map $((NC+1)):a -c:v libx264 -crf $CRF -preset medium -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -shortest $OUT
rm -f $L; echo "ASSEMBLED $OUT"
# client rule (Dec 28): NO end card. The CC-BY credit line sits over the last 2 s of the final shot (film ends at f1640 = 27.333 s).
if [ -f $CAP/credit_$W.png ]; then
  END=${FILM_END_S:-27.333}; T0=$(python3 -c "print(round($END - 2, 3))"); TMP=$(mktemp --suffix=.mp4)
  ffmpeg -v error -y -i $OUT -i $CAP/credit_$W.png -filter_complex "[0:v][1:v]overlay=0:0:enable='between(t,$T0,$END)'[v]" \
    -map "[v]" -map 0:a -c:v libx264 -crf $CRF -preset medium -pix_fmt yuv420p -c:a copy $TMP && mv $TMP $OUT
  echo "CREDIT LINE over $T0-$END s"
fi
