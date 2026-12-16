#!/bin/bash
# render_slice.sh K [N=10] [samples=48]   -- run in this folder; restartable (skips finished frames)
set -u
HERE=$(cd "$(dirname "$0")" && pwd); B=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}
K=$1; N=${2:-10}; SPP=${3:-48}
BLEND=$HERE/HighwayHouse_v001_60fps.blend
[ -f "$BLEND" ] || { cat $HERE/HighwayHouse_v001_60fps.blend.part_* > "$BLEND"; md5sum -c $HERE/blend.md5 || exit 1; }
PER=$(( (2543 + N - 1) / N )); S0=$(( 1 + (K-1)*PER )); S1=$(( S0 + PER - 1 )); [ $S1 -gt 2543 ] && S1=2543
want=$(( S1 - S0 + 1 ))
have() { c=0; for f in $(seq $S0 $S1); do [ -s $(printf "$HERE/frames/f_%04d.png" $f) ] && c=$((c+1)); done; echo $c; }
find $HERE/frames -name 'f_*.png' -size 0 -delete 2>/dev/null
until [ "$(have)" -ge $want ]; do
  $B -b "$BLEND" --python $HERE/render_slice.py -- $K $N $HERE/frames $SPP >> $HERE/slice_$K.log 2>&1
  find $HERE/frames -name 'f_*.png' -size 0 -delete
done
echo SLICE_ALL_DONE $K $S0 $S1
