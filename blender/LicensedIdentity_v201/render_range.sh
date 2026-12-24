#!/bin/bash
# render_range.sh START END  -> segments/seg_START_END.mkv (lossless FFV1, 30 fps = odd film frames START..END, 540x960)
# Preview settings identical to the director-watched preview: Cycles CPU, 540x960, 6 spp + OIDN, 4 bounces, motion blur on,
# static per-set visibility, texture limit OFF in the booth / 1024 elsewhere. One Blender process per set sub-range
# (a range that crosses sets must be split: render_frames.py activates only the sets at the ends of its range).
# Env: BLENDER (default /opt/blender/blender-5.2.2-linux-x64/blender), THREADS (default 4), BLEND (default the packed film).
set -e
S=$1; E=$2; D=$(cd "$(dirname "$0")" && pwd)
BL=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}; T=${THREADS:-4}; BLEND=${BLEND:-$D/LicensedIdentity_v201.blend}
[ $((S % 2)) -eq 1 ] || S=$((S + 1))
FR=${FRAMES:-$D/segments/frames_${S}_$E}; mkdir -p "$FR" "$D/segments"
# set ranges (film frames) and texture limits
SETS="1 316 OFF|317 703 1024|704 1630 1024|1631 1815 1024|1816 1955 1024|1956 2090 1024|2091 2502 1024|2503 6005 1024|6006 6113 OFF"
# memory creeps up inside one Blender process (office reaches the 14 GB limit after ~35 frames), so every set sub-range is
# rendered in CHUNK-frame pieces, one fresh process each, and the whole range is retried up to 3 passes for missing frames.
CH=${CHUNK:-24}
for pass in 1 2 3; do
  IFS='|'; for J in $SETS; do
    IFS=' ' read a b tl <<< "$J"
    lo=$(( S > a ? S : a )); hi=$(( E < b ? E : b ))
    [ $lo -le $hi ] || continue
    [ $((lo % 2)) -eq 1 ] || lo=$((lo + 1)); [ $lo -le $hi ] || continue
    for ((c=lo; c<=hi; c+=2*CH)); do
      ce=$(( c + 2*CH - 2 < hi ? c + 2*CH - 2 : hi ))
      need=0; for ((f=c; f<=ce; f+=2)); do [ -f "$FR/$(printf 'f_%04d.jpg' $f)" ] || { need=1; break; }; done
      [ $need -eq 1 ] || continue
      echo "== pass $pass frames $c-$ce texlim $tl"
      LI_TEXLIM=$tl LI_MB=1 LI_PERSIST=${LI_PERSIST:-1} "$BL" -b "$BLEND" -t $T --python "$D/scripts/render_frames.py" -- "$FR" 6 540 "$c-$ce" 2>&1 | grep -E "FRAME|RANGE_DONE|Error|Traceback" || true
    done
  done; unset IFS
done
# verify every odd frame exists, then encode losslessly in frame order
miss=0; for ((f=S; f<=E; f+=2)); do [ -f "$FR/$(printf 'f_%04d.jpg' $f)" ] || { echo "MISSING $f"; miss=1; }; done
[ $miss -eq 0 ] || { echo "re-run: missing frames (existing frames are skipped)"; exit 1; }
SQ=$(mktemp -d); i=0
for f in $(ls "$FR"/f_*.jpg | sort); do i=$((i+1)); ln -s "$(readlink -f "$f")" "$SQ/s_$(printf %05d $i).jpg"; done
# default: visually lossless x264 CRF 10 (a lossless FFV1 quarter is >300 MB, over GitHub's 100 MB file limit); SEG_LOSSLESS=1 for FFV1
if [ "${SEG_LOSSLESS:-0}" = 1 ]; then VC="-c:v ffv1 -level 3"; else VC="-c:v libx264 -crf 10 -preset slow -tune film"; fi
ffmpeg -v error -y -framerate 30 -i "$SQ/s_%05d.jpg" $VC -pix_fmt yuv420p "$D/segments/seg_${S}_${E}.mkv"; rm -rf "$SQ"
sz=$(stat -c %s "$D/segments/seg_${S}_${E}.mkv"); [ $sz -lt 95000000 ] || echo "WARNING segment is $((sz/1000000)) MB (GitHub limit 100 MB): split it before pushing"
echo "SEGMENT $D/segments/seg_${S}_${E}.mkv ($(ls "$FR"/f_*.jpg | wc -l) frames)"
