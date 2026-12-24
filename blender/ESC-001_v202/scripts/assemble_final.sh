#!/bin/bash
# assemble_final.sh CAPS_DIR AUDIO.wav OUT.mp4 [W=540]
# Joins the four lossless segments (segments/seg_*.mkv, film frames 1..3374 at 30 fps), holds the last frame 2 s as the end card
# (credit line only there, director rule), overlays the fixed-style captions, muxes the VO+SFX mix.
set -e
HERE=$(cd "$(dirname "$0")/.." && pwd); CAP=$1; AUD=$2; OUT=$3; W=${4:-540}
LIST=$(mktemp); for s in 1_843 845_1687 1689_2531 2533_3374; do echo "file '$HERE/segments/seg_$s.mkv'" >> $LIST; done
JOIN=$(mktemp --suffix=.mkv); ffmpeg -v error -y -f concat -safe 0 -i $LIST -c copy $JOIN
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
SZ=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=s=x:p=0 $JOIN)
# v202: the 2 s end card is the held last frame with a slow 6 % push-in (director: no static ending)
ZP="zoompan=z='if(gte(in_time\\,56.22)\\,1+0.06*(in_time-56.22)/2\\,1)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=$SZ:fps=30"
PRE=$(mktemp --suffix=.txt); { echo "[0:v]tpad=stop_mode=clone:stop_duration=2,$ZP[pad];"; sed 's/^\[0:v\]/[pad]/' $CAP/filter_$W.txt; } > $PRE
ffmpeg -v error -y -i $JOIN $INP -i $AUD -filter_complex_script $PRE -map "[v$NC]" -map $((NC+1)):a \
  -c:v libx264 -crf ${CRF:-16} -preset slow -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -shortest $OUT
rm -f $LIST $JOIN $PRE; echo "FINAL $OUT"
