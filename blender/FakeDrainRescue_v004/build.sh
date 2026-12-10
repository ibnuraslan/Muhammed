#!/bin/bash
# Rebuilds FakeDrainRescue_v004_60fps.blend from the untouched v003 package.
set -e
B=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}
D=$(cd "$(dirname "$0")" && pwd); T=${TMPDIR:-/tmp}/fdr_v004_build; mkdir -p "$T"
"$B" -b "$D/../FakeDrainRescue_v003/FakeDrainRescue_v003_60fps.blend" --python "$D/scripts/10_stage.py" -- "$T/a.blend"
"$B" -b "$T/a.blend" --python "$D/scripts/11_onecam.py" -- "$T/b.blend"
"$B" -b "$T/b.blend" --python "$D/../pipeline/anim_look.py" -- "$T/c.blend" --sat 1.25 --bump 0.35
"$B" -b "$T/c.blend" --python "$D/scripts/12_look.py" -- "$T/d.blend"
"$B" -b "$T/d.blend" --python "$D/scripts/14_fingers.py" -- "$T/e.blend"
"$B" -b "$T/e.blend" --python "$D/scripts/13_package.py" -- "$D/FakeDrainRescue_v004_60fps.blend"
rm -rf "$T"
