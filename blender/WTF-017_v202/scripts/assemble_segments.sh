#!/bin/bash
# assemble_segments.sh OUT.mp4 CAPS_DIR AUDIO.wav W seg1.mkv seg2.mkv ...   (lossless ffv1 segments, in film order)
# concat (lossless) -> + fixed-style caption overlays (filter_W.txt) + VO/SFX mix -> H.264 preview
set -e
OUT=$1; CAP=$2; AUD=$3; W=$4; shift 4
TMP=$(mktemp -d); for s in "$@"; do echo "file '$(readlink -f $s)'" >> $TMP/list.txt; done
ffmpeg -v error -y -f concat -safe 0 -i $TMP/list.txt -c copy $TMP/all.mkv
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
ffmpeg -v error -y -i $TMP/all.mkv $INP -i $AUD -filter_complex_script $CAP/filter_$W.txt \
  -map "[v$NC]" -map $((NC+1)):a -c:v libx264 -crf ${CRF:-18} -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $OUT
N=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $TMP/all.mkv)
rm -rf $TMP; echo "PREVIEW $OUT ($N frames)"
