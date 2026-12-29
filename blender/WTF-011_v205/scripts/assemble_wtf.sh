#!/bin/bash
# assemble_wtf.sh SEG_DIR CAPS_DIR AUDIO.wav OUT.mp4 [W=540]
# concatenates the lossless segments (seg_START_END.mkv, in START order) -> 30 fps, + caption overlays (fixed client style) + the SFX/VO mix.
# W=1440: lanczos upscale + light unsharp (the 2K), captions drawn at 1440.
set -e
SEG=$1; CAP=$2; AUD=$3; OUT=$4; W=${5:-540}
TMP=$(mktemp -d)
for f in $(ls $SEG/seg_*.mkv | sort -t_ -k2,2n); do echo "file '$(readlink -f $f)'" >> $TMP/list.txt; done
cat $TMP/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $TMP/list.txt -c copy $TMP/all.mkv
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
cp $CAP/filter_$W.txt $TMP/filter.txt
echo ";[v$NC][$((NC+1)):v]overlay=0:0:enable='between(t,${CRED_A:-34.2},${CRED_B:-36.2})'[vout]" >> $TMP/filter.txt
ffmpeg -v error -y -i $TMP/all.mkv $INP -i $CAP/credit_$W.png -i $AUD -filter_complex_script $TMP/filter.txt \
  -map "[vout]" -map $((NC+2)):a -c:v libx264 -crf ${CRF:-18} -preset medium -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -shortest $OUT
n=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $OUT)
rm -rf $TMP; echo "PREVIEW $OUT ($n frames)"
