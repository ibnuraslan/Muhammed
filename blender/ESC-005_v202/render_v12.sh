#!/bin/bash
# v202 re-render: only the frames the v12 sky/hold patch changes; unchanged globe-stage frames are copied from v201.
# Resumable: finished frames are skipped (stale locks cleared first). Frames land in segments/frames_all/.
set -e
D=$(cd "$(dirname "$0")" && pwd); B=$D/ESC-005_v202_60fps.blend
[ -f "$B" ] || cat "$D"/pack/ESC-005_v202_60fps.blend.part_* > "$B"
( cd "$D" && sha256sum -c pack_full.sha256 )
OUT=$D/segments/frames_all; mkdir -p "$OUT"; rm -f "$OUT"/*.lock
BL=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}
for R in 1-838 985-2769 3373-3647; do
  QR_FMT=PNG "$BL" --factory-startup -b "$B" -t 0 --python "$D/scripts/qrender.py" -- "$OUT" 2 5 540 0 $R
done
echo RENDER_V12_DONE $(ls "$OUT"/f_*.png | wc -l)
