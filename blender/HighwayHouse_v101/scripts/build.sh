#!/bin/bash
# Rebuild HighwayHouse_v101 from scratch.  scripts/build.sh WORKDIR ASSETS_DIR
#   ASSETS_DIR: the free assets listed in CREDITS.md (Sketchfab glb + Poly Haven), one folder per key + MANIFEST.json
set -e
W=$1; AS=$2; S=$(cd "$(dirname "$0")" && pwd); B="/opt/blender/blender-5.2.2-linux-x64/blender -b --factory-startup"
mkdir -p "$W"; cd "$W"
$B --python $S/00_prep_cast.py -- leo_hartley 1.88 $W/leo.blend
$B --python $S/00_prep_cast.py -- benny_walsh_suit 1.75 $W/benny.blend
$B leo.blend --python $S/01_rig.py -- leo 1 $W/leo_rig.blend
$B benny.blend --python $S/01_rig.py -- benny 0 $W/benny_rig.blend
$B --python $S/02_set.py -- $AS $W/set.blend
$B set.blend --python $S/02b_assets.py -- $AS $W/set2.blend
$B set2.blend --python $S/02c_kitchen.py -- $AS $W/set3.blend
$B set3.blend --python $S/03_anim.py -- $W $W/anim.blend
python3 -I $S/../sfx/synth_kit.py   # writes sfx/kit (git-ignored)
python3 -I $S/../sfx/mix.py $S/../sfx/cues.json mix.wav 42.4 --vo $S/../../briefs/batch3/vo/C32_VO.mp3 --vo_db 0
ffmpeg -v error -y -i mix.wav -c:a libmp3lame -b:a 192k mix.mp3
$B anim.blend --python $S/05_package.py -- $W/mix.mp3 $W/HighwayHouse_v101_60fps.blend 2048
