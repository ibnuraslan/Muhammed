#!/bin/bash
# v203 re-render: only the shot windows the v13 patch changes (all other frames are identical to v202 and reused).
set -e
D=$(cd "$(dirname "$0")" && pwd); B=$D/ESC-005_v203_60fps.blend
[ -f "$B" ] || cat "$D"/pack/ESC-005_v203_60fps.blend.part_* > "$B"
( cd "$D" && sha256sum -c pack_full.sha256 )
OUT=$D/segments/frames_all; mkdir -p "$OUT"; rm -f "$OUT"/*.lock
BL=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}
L=$(for r in 391-435 793-828 920-998 1373-1545 2501-2575 2859-2950 3101-3173 3246-3305 3377-3647; do a=${r%-*}; b=${r#*-}; seq $((a + (1 - a % 2))) 2 $b; done | paste -sd,)
QR_FMT=PNG "$BL" --factory-startup -b "$B" -t 0 --python "$D/scripts/qrender.py" -- "$OUT" 2 5 540 0 "$L"
echo RENDER_V13_DONE $(ls "$OUT"/f_*.png | wc -l)
