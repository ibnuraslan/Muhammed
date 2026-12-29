#!/bin/bash
# v202 = v201 preview frames with ONLY the two director-review windows re-rendered (f733-1015, f1639-1855; camera verified identical elsewhere).
# usage: splice_v202.sh V201_DIR   -> segments/seg_full_v202.mkv (ffv1), then assemble with captions + mix
set -e
V1=$1; HERE="$(cd "$(dirname "$0")/.." && pwd)"; ALL="$HERE/segments/frames_all"; rm -rf "$ALL"; mkdir -p "$ALL"
for d in "$V1"/segments/frames_*; do cp "$d"/f_*.jpg "$ALL"/; done
for d in "$HERE"/segments/frames_733_1015 "$HERE"/segments/frames_1639_1855; do cp -f "$d"/f_*.jpg "$ALL"/; done
echo "frames: $(ls "$ALL" | wc -l)"
mkdir -p "$HERE/segments/full"; ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$ALL/f_*.jpg" -c:v ffv1 -level 3 -pix_fmt yuv420p "$HERE/segments/full/seg_1_1855.mkv"
