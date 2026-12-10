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
$B -b $W/h3.blend --python $V/hand_restage2.py -- $W/h4.blend  # grandma steadies the toddler by his upper arms (S25-S26)
$B -b $W/h4.blend --python $V/finger_scan.py -- $W/fs_g1.json 1 1490 1751 Grandma
$B -b $W/h4.blend --python $V/hand_fix.py -- $W/fs_g1.json $W/h5.blend
$V/scan_par.sh $W/h5.blend $W/fs_h5.json
$B -b $W/h5.blend --python $V/finger_fix.py -- $W/fs_h5.json $W/n.blend --inside-only
$B -b $W/n.blend --python $V/07_touchup.py -- $W/p.blend        # lady's pointing hand clear of her hair
$B -b $W/p.blend --python $V/grip_legs.py -- $W/q.blend         # man's grip on the legs, built and seated
$B -b $W/q.blend --python $V/finger_scan.py -- $W/fs_m1.json 1 850 1412 Man
$B -b $W/q.blend --python $V/hand_fix.py -- $W/fs_m1.json $W/q2.blend
$B -b $W/q2.blend --python $V/finger_scan.py -- $W/fs_m2.json 1 850 1412 Man
$B -b $W/q2.blend --python $V/finger_fix.py -- $W/fs_m2.json $W/q3.blend --inside-only
$V/scan_par.sh $W/q3.blend $W/fs_final.json                    # the FINGER SCAN result reported in README
$B -b $W/q3.blend --python $V/08_head.py -- $W/q4.blend         # preview fix: man's head clear of the boy's shoe (f866)
$B -b $W/q4.blend --python $V/09_cam_detour.py -- $W/q5.blend   # preview fix: crane-up clears the man's head (f1000-1030)
$B -b $W/q5.blend --python $V/05_render_settings.py -- $W/i.blend
$B -b $W/i.blend --python $R/blender/pipeline/package_for_farm.py -- $R/blender/BalconyToddler_v004/BalconyToddler_v004_60fps.blend
