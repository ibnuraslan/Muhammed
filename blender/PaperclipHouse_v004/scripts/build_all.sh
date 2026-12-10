#!/bin/bash
# PaperclipHouse_v004 full rebuild from the packed v003 file (v003 stays untouched).
#   bash build_all.sh /path/to/PaperclipHouse_v003_60fps.blend WORKDIR
# 11 hand re-stage -> 12 look -> 13 transitions -> 15 logos -> 14 package (writes ../PaperclipHouse_v004_60fps.blend)
set -e
B=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}; D=$(cd "$(dirname "$0")" && pwd); V=$(dirname "$D")
SRC=$1; W=${2:-/tmp/pch_v004}; mkdir -p "$W"
run() { "$B" -b "$1" --python "$2" -- "${@:3}" 2>&1 | grep -E "RESTAGE|LOOK saved|WHIP|FLASH|TRANSITIONS|LOGO|PACKAGE|PROBLEMS|SAVED|Error:|Traceback" || true; }
run "$SRC"        "$D/11_restage.py"     "$W/r.blend"
run "$W/r.blend"  "$D/12_look.py"        "$W/l.blend"
run "$W/l.blend"  "$D/13_transitions.py" "$V/timing.json" "$W/t.blend"
run "$W/t.blend"  "$D/15_logos.py"       "$V/../assets/brand/DaKrasFilms_logo_white.png" "$W/g.blend"
run "$W/g.blend"  "$D/14_package.py"     "$V/PaperclipHouse_v004_VO.mp3" "$V/PaperclipHouse_v004_60fps.blend"
