#!/bin/bash
# v205: full re-render (MAIN's tee changed in every shot). Resumable.
set -e
D=$(cd "$(dirname "$0")" && pwd); B=$D/ESC-005_v205_60fps.blend
[ -f "$B" ] || cat "$D"/pack/ESC-005_v205_60fps.blend.part_* > "$B"
( cd "$D" && sha256sum -c pack_full.sha256 )
OUT=$D/segments/frames_all; mkdir -p "$OUT"; rm -f "$OUT"/*.lock
BL=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}
QR_FMT=PNG "$BL" --factory-startup -b "$B" -t 0 --python "$D/scripts/qrender.py" -- "$OUT" 2 5 540 0 1-3647
echo RENDER_V15_DONE $(ls "$OUT"/f_*.png | wc -l)
