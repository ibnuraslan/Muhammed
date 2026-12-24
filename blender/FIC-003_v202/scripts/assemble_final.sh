#!/bin/bash
# assemble_final.sh CAPS_DIR AUDIO.wav OUT_PREVIEW.mp4 OUT_2K.mp4 SEG1.mkv [SEG2.mkv ...]
# lossless concat of the ffv1 segments (30 fps, every 2nd film frame) -> + fixed-style captions + CC-BY credit line
# + DA KRAS FILMS logo together on the 2 s end card (50.4-52.4 s; director rule: credit only on the end card) + VO/SFX -> 540x960 preview (x264 crf 18) and a 1440x2560 2K (<= 95 MB)
set -e
CAP=$1; AUD=$2; OUT=$3; OUT2K=$4; shift 4
TMP=$(mktemp -d); : > $TMP/list.txt
for s in "$@"; do echo "file '$(readlink -f $s)'" >> $TMP/list.txt; done
ffmpeg -v error -y -f concat -safe 0 -i $TMP/list.txt -c copy $TMP/all.mkv
mk() {  # W OUT extra-encoder-args
  W=$1; O=$2; shift 2
  INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
  NC=$(ls $CAP/$W/c_*.png | wc -l)
  cp $CAP/filter_$W.txt $TMP/f.txt
  { cat $TMP/f.txt; echo ";[v$NC][$((NC+1)):v]overlay=0:0:enable='between(t,50.4,52.4)'[vc];[vc][$((NC+2)):v]overlay=0:0:enable='between(t,50.4,52.4)'[vout]"; } > $TMP/filter_$W.txt
  ffmpeg -v error -y -i $TMP/all.mkv $INP -i $CAP/credit_$W.png -i $CAP/logo_$W.png -i $AUD -filter_complex_script $TMP/filter_$W.txt \
    -map "[vout]" -map $((NC+3)):a -pix_fmt yuv420p -c:a aac -b:a 192k -shortest "$@" $O
}
mk 540 $OUT -c:v libx264 -crf 18 -preset medium
mk 1440 $OUT2K -c:v libx264 -b:v 11M -maxrate 13M -bufsize 22M -preset medium
rm -rf $TMP; ls -la $OUT $OUT2K
