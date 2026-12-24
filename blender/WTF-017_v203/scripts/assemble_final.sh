#!/bin/bash
# assemble_final.sh OUT_PREFIX FIX_DIR CAPS_DIR AUDIO.wav   (run from blender/WTF-017_v201)
# Decodes the lossless segments (explicit list, film order) to frames named by film frame, overlays the re-rendered fix frames
# (FIX_DIR/f_NNNN.png from the final package), checks every odd frame 1..2139 is present (1070), re-encodes all.mkv (ffv1),
# then builds OUT_PREFIX_preview.mp4 (540x960) and OUT_PREFIX_2K.mp4 (1440x2560) with captions + end card + mix.
set -e
OUT=$1; FIX=$2; CAP=$3; AUD=$4
HERE=$(cd "$(dirname "$0")/.." && pwd); T=$(mktemp -d)
for s in "1 535" "537 803" "805 1071" "1073 1607" "1609 2140"; do
  set -- $s; ffmpeg -v error -i "$HERE/segments/seg_$1_$2.mkv" "$T/tmp_%05d.png"
  k=0; for p in $(ls $T/tmp_*.png | sort); do mv "$p" "$T/f_$(printf %04d $(( $1 + 2 * k ))).png"; k=$((k+1)); done
done
n_fix=0; for p in "$FIX"/f_*.png; do [ -f "$p" ] && cp "$p" "$T/" && n_fix=$((n_fix+1)); done
N=$(ls $T/f_*.png | wc -l); echo "frames $N (fix frames $n_fix)"
for f in $(seq 1 2 2139); do [ -f "$T/f_$(printf %04d $f).png" ] || { echo "MISSING $f"; exit 1; }; done
[ "$N" -eq 1070 ] || { echo "UNEXPECTED COUNT"; exit 1; }
ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$T/f_*.png" -c:v ffv1 -level 3 -pix_fmt bgr0 "$T/all.mkv"
bash "$HERE/scripts/assemble_segments.sh" "${OUT}_preview.mp4" "$CAP" "$AUD" 540 "$T/all.mkv"
CRF=21 bash "$HERE/scripts/assemble_segments.sh" "${OUT}_2K.mp4" "$CAP" "$AUD" 1440 "$T/all.mkv"
echo "FRAMES_DIR $T"
