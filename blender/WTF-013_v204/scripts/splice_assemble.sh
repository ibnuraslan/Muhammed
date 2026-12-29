#!/bin/bash
# v202 splice_assemble.sh CAPS MIX : (run from blender/WTF-013_v202) frames from segments/frames_redo_361_1313 (v202 re-render of
# the changed span) and, everywhere else, the v201 frames (bit-identical outside f361-1313), then the 540 preview + 1440 2K.
set -e
CAPS=$1; MIX=$2; HERE=$(pwd); V1=../WTF-013_v201/segments
pick() { local n=$(printf %04d $1); for d in segments/frames_redo_361_1313 $V1/frames_redo_803_1619 $V1/frames_1_425 $V1/frames_427_851 $V1/frames_853_1275 $V1/frames_1277_1700; do
  [ -f $d/f_$n.png ] && { echo $d/f_$n.png; return; }; done; echo MISSING_$n; }
mkdir -p segments
for R in "1 425" "427 851" "853 1275" "1277 1700"; do set -- $R; T=$(mktemp -d); i=0
  for f in $(seq $1 2 $2); do p=$(pick $f); [ -f "$p" ] || { echo "missing $f"; exit 1; }; i=$((i+1)); ln -s $(readlink -f $p) $T/s_$(printf %05d $i).png; done
  ffmpeg -v error -y -framerate 30 -i $T/s_%05d.png -c:v ffv1 -level 3 -pix_fmt bgr0 segments/seg_$1_$2.mkv; rm -rf $T; echo "SEG $1-$2 $i frames"; done
bash scripts/assemble_segments.sh WTF-013_v202_preview.mp4 $CAPS $MIX 540 segments/seg_1_425.mkv segments/seg_427_851.mkv segments/seg_853_1275.mkv segments/seg_1277_1700.mkv
bash scripts/assemble_segments.sh WTF-013_v202_2K.mp4 $CAPS $MIX 1440 segments/seg_1_425.mkv segments/seg_427_851.mkv segments/seg_853_1275.mkv segments/seg_1277_1700.mkv
