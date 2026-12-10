#!/bin/bash
# BalconyToddler v004 build, from the untouched v003 package (all steps headless, Blender 5.2.2).
#   build.sh WORK_DIR
set -e
W=${1:?work dir}; mkdir -p "$W"
B=/opt/bin/blender; R=$(cd "$(dirname "$0")/../../.." && pwd); V=$R/blender/BalconyToddler_v004/scripts
$B -b $R/blender/BalconyToddler_v003/BalconyToddler_v003_60fps.blend --python $R/blender/pipeline/anim_look.py -- $W/a.blend --sat 1.25
$B -b $W/a.blend --python $V/01_look.py -- $W/b.blend            # v004 colour, light, wardrobe
$B -b $W/b.blend --python $V/03_anim.py -- $W/c.blend            # continuity for one camera (1x)
$B -b $W/c.blend --python $V/02_camera.py -- $V/cam_plan.json $W/d.blend   # CAM_Film, shot cams + markers removed
$B -b $W/d.blend --python $V/04_logo.py -- $W/e.blend            # 2nd DA KRAS FILMS placement
# hands: scan -> push out -> re-stage -> scan -> push out -> scan -> finger curl -> re-stage (hands off) -> scan -> curl (inside only) -> touch-up -> scan
$V/scan_par.sh $W/e.blend $W/fs_e.json
$B -b $W/e.blend --python $V/hand_fix.py -- $W/fs_e.json $W/f.blend
$B -b $W/f.blend --python $V/hand_restage.py -- $W/f2.blend
$V/scan_par.sh $W/f2.blend $W/fs_f2.json
$B -b $W/f2.blend --python $V/hand_fix.py -- $W/fs_f2.json $W/g.blend
$V/scan_par.sh $W/g.blend $W/fs_g.json
$B -b $W/g.blend --python $V/finger_fix.py -- $W/fs_g.json $W/h.blend
$B -b $W/h.blend --python $V/06_finish.py -- $W/h3.blend       # toddler arms relaxed again, softer face fills
$B -b $W/h3.blend --python $V/hand_restage2.py -- $W/h4.blend  # grandma's hands held behind the toddler, no contact (S25-S26)
$V/scan_par.sh $W/h4.blend $W/fs_h4.json
$B -b $W/h4.blend --python $V/finger_fix.py -- $W/fs_h4.json $W/n.blend --inside-only
$B -b $W/n.blend --python $V/07_touchup.py -- $W/p.blend        # lady's pointing hand clear of her hair
$V/scan_par.sh $W/p.blend $W/fs_p.json                         # the FINGER SCAN result reported in README
$B -b $W/p.blend --python $V/05_render_settings.py -- $W/i.blend
$B -b $W/i.blend --python $R/blender/pipeline/package_for_farm.py -- $R/blender/BalconyToddler_v004/BalconyToddler_v004_60fps.blend
