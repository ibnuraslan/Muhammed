#!/bin/bash
# full rebuild chain; stops on the first failing step
S=/tmp/claude-0/s/802993721882/scratchpad; B=/opt/blender/blender-5.2.2-linux-x64/blender; cd /home/user/Muhammed/blender/EagleBeak_v001/scripts
$B -b $S/eagle_base.blend --python 02_rig_eagle.py -- $S/eagle_rig.blend 2>&1 | grep -E "^CAP|RIG_DONE|Traceback|Error:" -A3 | cut -c1-160
$B -b $S/eagle_rig.blend --python 03_build_scene.py -- $S/rescuer.blend /home/user/Muhammed/blender/ToucanBeak_v009/ToucanBeak_v009_60fps.blend $S/ph $S/scene.blend 2>&1 | grep -E "SCENE_DONE|Traceback" -A3
$B -b $S/scene.blend --python 04_animate.py -- $S/anim.blend 2>&1 | grep -E "ANIM_A_DONE|Traceback" -A3
$B -b $S/anim.blend --python 05_rescuer.py -- $S/resc.blend 2>&1 | grep -E "RESCUER_DONE|Traceback" -A3
$B -b $S/resc.blend --python 06_camera.py -- $S/cam2.blend 2>&1 | grep -E "CAMERA_DONE|Traceback" -A3
