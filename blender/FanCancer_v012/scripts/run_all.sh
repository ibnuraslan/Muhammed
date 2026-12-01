#!/bin/bash
# Full rebuild of the FanCancer v012 package: textures -> build -> animate -> call screen -> package.
# bash run_all.sh <scratch_dir>   (Poly Haven CC0 models expected in /opt/assets/ph, see CREDITS.md)
set -e
B=/opt/blender/blender-5.2.2-linux-x64/blender; PKG=$(cd "$(dirname "$0")/.." && pwd); S=${1:-/tmp/fc12}; mkdir -p "$S"
python3 "$PKG/scripts/00_textures.py" "$PKG/assets/tex"
$B -b --python "$PKG/scripts/01_build.py" -- /opt/assets/ph "$S/a.blend" > "$S/build.log" 2>&1
$B -b "$S/a.blend" --python "$PKG/scripts/02_animate.py" -- "$PKG/FanCancer_v012_VO.mp3" "$S/b.blend" > "$S/anim.log" 2>&1
$B -b "$S/b.blend" --python "$PKG/scripts/02b_call_screen.py" -- "$PKG/assets/tex/phone_call.png" "$S/c.blend" > "$S/call.log" 2>&1
cp "$S/c.blend" "$PKG/FanCancer_v012_60fps.blend"
$B -b "$PKG/FanCancer_v012_60fps.blend" --python "$PKG/scripts/03_package.py" -- "$PKG" > "$S/pack.log" 2>&1
grep -h -E "Traceback|BUILD_DONE|ANIM_DONE|CALL_DONE|PACKED" "$S"/build.log "$S"/anim.log "$S"/call.log "$S"/pack.log
