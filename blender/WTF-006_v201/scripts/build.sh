#!/bin/bash
# WTF-006 v201 build: SUR-001 base -> film -> portal stills -> packed 60 fps blend.  build.sh SUR_BLEND WORKDIR
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"; FILM="$(dirname "$HERE")"; B=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}
SUR=$1; W=$2; mkdir -p $W
[ -f $W/base.blend ] || $B -b --factory-startup $SUR --python $HERE/clean.py -- $W/base.blend | grep BASE_SAVED
$B -b --factory-startup $W/base.blend --python $HERE/film.py -- $W/film.blend 2>&1 | grep -E "Traceback|Error:|FILM_SAVED|CAMERA_CUTS"
$B -b --factory-startup $W/film.blend --python $HERE/portal.py -- $FILM/portal 720 24 $W/film_p.blend 367 1216 2>&1 | grep -E "Traceback|Error:|PORTAL_DONE"
$B -b --factory-startup $W/film_p.blend --python $HERE/pack.py -- $FILM/WTF-006_v201_60fps.blend $FILM/WTF-006_v201_VO.mp3 2>&1 | grep -E "Traceback|Error:|PACKED|WARN"
