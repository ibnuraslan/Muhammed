#!/bin/bash
# render_range.sh START END [THREADS=4]  -> segments/seg_START_END.mkv (lossless FFV1, 540x960, 30 fps = odd film frames)
# Renders the packed WTF-022_v201_60fps.blend with the exact preview settings (8 spp + OIDN, 4 bounces).
set -e
cd "$(dirname "$0")"
S=$1; E=$2; T=${3:-4}
B=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}
OUT=frames_${S}_${E}; mkdir -p $OUT segments
$B --factory-startup -b WTF-022_v201_60fps.blend -t $T --python scripts/range_render.py -- $PWD/$OUT 8 $S $E
TMP=$(mktemp -d); i=0
for f in $(ls $OUT/f_*.jpg | sort); do i=$((i+1)); ln -s "$(readlink -f $f)" $TMP/s_$(printf %05d $i).jpg; done
ffmpeg -v error -y -framerate 30 -i $TMP/s_%05d.jpg -c:v ffv1 -level 3 -pix_fmt yuv444p segments/seg_${S}_${E}.mkv
rm -rf $TMP; echo "SEGMENT segments/seg_${S}_${E}.mkv ($i frames)"
