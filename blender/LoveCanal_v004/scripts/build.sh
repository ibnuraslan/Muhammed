#!/bin/bash
# LoveCanal v004: full rebuild from the untouched v003 package (run from blender/LoveCanal_v004).
# Scratch files go to work/ (git-ignored). Long steps: finger scans and the finger fix (~1 h each on 4 cores).
set -e
B=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}
mkdir -p work review
$B -b ../LoveCanal_v003/LoveCanal_v003_60fps.blend -P scripts/10_restyle.py -- work/a_restyle.blend      # look
$B -b work/a_restyle.blend -P scripts/11_people.py -- work/b3_people.blend                             # a person in every shot
$B -b work/b3_people.blend -P scripts/finger_scan.py -- work/scan_before.json 3                        # find fingertip faults
$B -b work/b3_people.blend -P scripts/12_finger_fix.py -- work/scan_before.json work/c_fix.blend 8     # fix on-screen faults
$B -b work/c_fix.blend -P scripts/13_polish.py -- work/d_polish.blend                                  # late look tweaks
$B -b work/d_polish.blend -P scripts/14_patch.py -- work/e_final.blend                                 # staging patches
$B -b work/e_final.blend -P scripts/finger_scan.py -- review/finger_scan.json 3                        # verify fingers
$B -b work/e_final.blend -P scripts/15_render_opt.py -- work/f_opt.blend                               # render time
$B -b work/f_opt.blend -P ../pipeline/package_for_farm.py -- LoveCanal_v004_60fps.blend                # pack
$B -b LoveCanal_v004_60fps.blend -P scripts/person_check.py -- review/person_check.json 3              # no empty stretch
$B -b LoveCanal_v004_60fps.blend -P ../pipeline/preview.py -- review/preview 5                         # moving preview
bash ../pipeline/watch_pages.sh review/preview 5 LoveCanal_v004_VO.mp3
$B --factory-startup -b LoveCanal_v004_60fps.blend -P scripts/render_check.py -- review/render_check 1,983,1966
# Notes for the delivered package: after the full fix pass, S9 (Worker R 925-991) was restored from b3_people with
# restore_range.py and re-fixed with "keep_contact"; a final targeted pass ran on the remaining on-screen faults
# (bike grips with keep_contact, the rest without) before 15_render_opt.py.
