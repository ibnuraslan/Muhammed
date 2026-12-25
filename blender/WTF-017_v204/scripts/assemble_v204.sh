#!/bin/bash
# assemble_v204.sh OUT_PREFIX BASE_MASTER.mkv FIX_DIR CAPS_DIR AUDIO.wav   (run from blender/WTF-017_v204)
# BASE_MASTER = the v203 lossless master (1070 odd frames 1..2139, built by ../WTF-017_v203/scripts/assemble_v203.sh
# ). FIX_DIR = frames re-rendered from WTF-017_v204_60fps.blend (incl. the new end shot 2141..2259) (f_NNNN.png). Overlays them, checks 1130 frames,
# writes segments/seg_v204_fixes.mkv (+ list) and builds OUT_PREFIX_preview.mp4 (540) and OUT_PREFIX_2K.mp4 (1440, CRF 21).
set -e
OUT=$1; BASE=$2; FIX=$3; CAP=$4; AUD=$5
HERE=$(cd "$(dirname "$0")/.." && pwd); T=$(mktemp -d)
ffmpeg -v error -i "$BASE" "$T/tmp_%05d.png"
k=0; for p in $(ls $T/tmp_*.png | sort); do mv "$p" "$T/f_$(printf %04d $(( 1 + 2 * k ))).png"; k=$((k+1)); done
ls "$FIX"/f_*.png | xargs -n1 basename | sed 's/f_0*\([0-9]*\).png/\1/' > "$HERE/segments/seg_v204_fixes_frames.txt"
ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$FIX/f_*.png" -c:v ffv1 -level 3 -pix_fmt bgr0 "$HERE/segments/seg_v204_fixes.mkv"
cp "$FIX"/f_*.png "$T/"
N=$(ls $T/f_*.png | wc -l); echo "frames $N (v204 fix frames $(wc -l < $HERE/segments/seg_v204_fixes_frames.txt))"
for f in $(seq 1 2 2259); do [ -f "$T/f_$(printf %04d $f).png" ] || { echo "MISSING $f"; exit 1; }; done
[ "$N" -eq 1130 ] || { echo "UNEXPECTED COUNT"; exit 1; }
ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$T/f_*.png" -c:v ffv1 -level 3 -pix_fmt bgr0 "$T/all.mkv"
bash "$HERE/scripts/assemble_segments.sh" "${OUT}_preview.mp4" "$CAP" "$AUD" 540 "$T/all.mkv"
CRF=21 bash "$HERE/scripts/assemble_segments.sh" "${OUT}_2K.mp4" "$CAP" "$AUD" 1440 "$T/all.mkv"
echo "FRAMES_DIR $T"
