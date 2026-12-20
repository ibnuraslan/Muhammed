#!/bin/bash
# Decode a raw Tripo GLB (meshopt) and write a small tracked copy:  ./process_props.sh <name> [simplify_ratio] [tex_px]
# raw/<name>.glb (gitignored) -> raw/<name>_dec.glb -> props_tracked/<name>.glb (simplified, textures <=tex_px, webp)
set -e
cd "$(dirname "$0")"
N=$1; R=${2:-0.25}; PX=${3:-1024}
GT="npx -y @gltf-transform/cli"
$GT copy raw/$N.glb raw/${N}_dec.glb >/dev/null
$GT weld raw/${N}_dec.glb /tmp/${N}_w.glb >/dev/null
$GT simplify /tmp/${N}_w.glb /tmp/${N}_s.glb --ratio $R --error 0.001 >/dev/null
$GT resize /tmp/${N}_s.glb /tmp/${N}_r.glb --width $PX --height $PX >/dev/null
$GT webp /tmp/${N}_r.glb props_tracked/$N.glb --quality 85 >/dev/null
rm -f /tmp/${N}_w.glb /tmp/${N}_s.glb /tmp/${N}_r.glb
ls -la props_tracked/$N.glb | awk '{print $5, $9}'
