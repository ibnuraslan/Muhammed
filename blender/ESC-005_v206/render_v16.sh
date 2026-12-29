#!/bin/bash
# v206: renders the frames missing from segments/frames_all (the ranges v16 changes); resumable.
set -e
D=$(cd "$(dirname "$0")" && pwd); B=$D/ESC-005_v206_60fps.blend
[ -f "$B" ] || cat "$D"/pack/ESC-005_v206_60fps.blend.part_* > "$B"
( cd "$D" && sha256sum -c pack_full.sha256 )
OUT=$D/segments/frames_all; mkdir -p "$OUT"; rm -f "$OUT"/*.lock
BL=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}
QR_FMT=PNG "$BL" --factory-startup -b "$B" -t 0 --python "$D/scripts/qrender.py" -- "$OUT" 2 5 540 0 1-3647   # resumable: only missing frames render
echo RENDER_V16_DONE $(ls "$OUT"/f_*.png | wc -l)
