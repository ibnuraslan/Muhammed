#!/bin/bash
# assemble_final.sh CAPS_DIR AUDIO.wav OUT.mp4 [W=540]
# Joins the four lossless segments (segments/seg_*.mkv, film frames 1..3374 at 30 fps), overlays the fixed-style captions and the
# small CC-BY credit line (last 2 s of the final shot), muxes the VO+SFX mix. No end card.
set -e
HERE=$(cd "$(dirname "$0")/.." && pwd); CAP=$1; AUD=$2; OUT=$3; W=${4:-540}
LIST=$(mktemp); for s in 1_843 845_1687 1689_2531 2533_3374; do echo "file '$HERE/segments/seg_$s.mkv'" >> $LIST; done
JOIN=$(mktemp --suffix=.mkv); ffmpeg -v error -y -f concat -safe 0 -i $LIST -c copy $JOIN
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
# client rule (Dec 28): no end card, the film ends on the final action shot (camera still pushing in)
PRE=$(mktemp --suffix=.txt); cp $CAP/filter_$W.txt $PRE
ffmpeg -v error -y -i $JOIN $INP -i $AUD -filter_complex_script $PRE -map "[v$NC]" -map $((NC+1)):a \
  -c:v libx264 -crf ${CRF:-16} -preset slow -pix_fmt yuv420p -fps_mode passthrough -c:a aac -b:a 192k -shortest $OUT
rm -f $LIST $JOIN $PRE; echo "FINAL $OUT"
