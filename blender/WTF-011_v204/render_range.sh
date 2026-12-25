#!/bin/bash
# WTF-011 v201 split preview render (director protocol, Dec 24). Run from the repo root on branch claude/wtf-011-v201:
#   bash blender/WTF-011_v204/render_range.sh START END
# Renders the ODD film frames START..END (START must be odd) of the packed file at 540x960, exactly the preview settings
# (3 spp + OIDN, no motion blur, preview bounces, compositor devices + grade on), then encodes them losslessly at 30 fps to
# blender/WTF-011_v204/segments/seg_START_END.mkv (ffv1). Push only that .mkv.
set -e
S=$1; E=$2; D=$(cd "$(dirname "$0")" && pwd)
B=/opt/blender/blender-5.2.2-linux-x64/blender
if [ ! -x "$B" ]; then mkdir -p /opt/blender && curl -fsSL --retry 4 https://download.blender.org/release/Blender5.2/blender-5.2.2-linux-x64.tar.xz | tar -xJ -C /opt/blender; fi
OUT=/tmp/wtf011v4_frames_${S}_${E}; mkdir -p $OUT "$D/segments"
# the packed .blend is stored as 2 parts (GitHub's 100 MB file limit): reassemble + verify
BL=/tmp/WTF-011_v204_60fps.blend
if [ ! -f $BL ] || ! (cd /tmp && sed "s#  .*#  WTF-011_v204_60fps.blend#" "$D/WTF-011_v204_60fps.blend.sha256" | sha256sum -c --status); then
  cat "$D"/WTF-011_v204_60fps.blend.part* > $BL
  (cd /tmp && sed "s#  .*#  WTF-011_v204_60fps.blend#" "$D/WTF-011_v204_60fps.blend.sha256" | sha256sum -c) || { echo "BLEND CHECKSUM FAILED"; exit 1; }
fi
NC=$(nproc); W=${RW:-1}; T=$(( NC / W > 0 ? NC / W : 1 )); N=$(( (E - S) / W ))
for w in $(seq 0 $((W-1))); do
  a=$(( S + w*N )); a=$(( a + ((a - S) % 2) )); b=$(( w == W-1 ? E : S + (w+1)*N - 1 ))
  "$B" --factory-startup -b $BL --python "$D/scripts/nomb.py" --python "$D/scripts/fastprev.py" \
       --python "$D/scripts/range_render.py" -- $OUT $a $b 2 540 3 $T > $OUT/render_$w.log 2>&1 &
done
wait
n=$(ls $OUT/f*.jpg | wc -l); exp=$(( (E - S) / 2 + 1 ))
echo "rendered $n of $exp frames"; [ "$n" -eq "$exp" ] || { echo "MISSING FRAMES"; exit 1; }
TMP=$(mktemp -d); i=0
for f in $(ls $OUT/f*.jpg | sort); do i=$((i+1)); ln -s "$f" $TMP/s_$(printf %05d $i).jpg; done
ffmpeg -v error -y -framerate 30 -i $TMP/s_%05d.jpg -c:v ffv1 -level 3 -pix_fmt yuv444p "$D/segments/seg_${S}_${E}.mkv"
echo "SEGMENT $D/segments/seg_${S}_${E}.mkv ($i frames)"
