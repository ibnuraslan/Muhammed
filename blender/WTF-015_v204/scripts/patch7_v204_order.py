"""v204 story order (client rule Dec 28: never show a character before the VO introduces it):
- OLDER first seen on "visited a psychiatrist" (7.52): 6.30-7.50 is now her terrified face; the over-the-shoulder two-shot moves to 7.50-8.55.
- MAIN is off the balcony until 16.20 (first on screen with the suitcases, the director's 'couple hurrying'); 11.70-16.20 cameras stay on her.
- The doctor (SECOND) appears on "doctors" (30.84)."""
import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v204_lib import *
cam = Cam()
FAR = V((0, -300, -300))
def rekey(t0, t1):
    for idb in (cam.cam, cam.aim, cam.cam.data): clear_keys(idb, F(t0), F(t1) - 1)
# office
sc.frame_set(F(8.0)); upd(); WOH = world_bone('Woman_Rig', 'Head') + V((0, 0, 0.07))
rekey(6.30, 8.55)
cam.shot(6.30, 7.50, V((40.80, 0.90, 1.24)), V((40.72, 0.80, 1.23)), WOH + V((0, 0, -0.05)), WOH + V((0, 0, -0.03)), 46, 52)
cam.shot(7.50, 8.55, V((40.68, -1.05, 1.55)), V((40.58, -0.85, 1.50)), V((40.38, 1.40, 1.00)), V((40.38, 1.40, 1.02)), 30, 32)
# balcony: MAIN off until 16.20
mr = bpy.data.objects['MAIN_ROOT.001']
B0, B1 = F(11.70), F(16.20)
sc.frame_set(B1); upd(); keep_l = mr.location.copy(); keep_r = mr.rotation_euler.copy()
clear_keys(mr, B0, B1)
mr.location = FAR; mr.keyframe_insert('location', frame=B0); mr.keyframe_insert('rotation_euler', frame=B0)
mr.location = keep_l; mr.rotation_euler = keep_r; mr.keyframe_insert('location', frame=B1); mr.keyframe_insert('rotation_euler', frame=B1)
interp_all(mr, 'CONSTANT')
sc.frame_set(F(14.0)); upd(); bh = world_bone('Woman_Rig', 'Head') + V((0, 0, 0.07))
rekey(11.70, 16.20)
cam.shot(11.70, 13.70, V((79.95, -2.30, 2.20)), V((79.75, -1.30, 1.70)), bh + V((0.1, 0.6, -0.35)), bh + V((0.0, 0.1, -0.12)), 24, 30)
cam.shot(13.70, 14.70, V((79.05, -0.95, 1.68)), V((79.10, -0.85, 1.67)), bh + V((0, 0, -0.04)), bh + V((0, 0, -0.03)), 34, 38)
cam.shot(14.70, 16.20, V((79.95, -0.85, 1.66)), V((79.85, -0.70, 1.64)), bh + V((0.05, 0, -0.04)), bh + V((0.03, 0, -0.03)), 36, 42)
# doctor on "doctors"
sr = bpy.data.objects['SECOND_ROOT']
sc.frame_set(F(31.0)); upd(); sl = sr.location.copy(); srot = sr.rotation_euler.copy()
clear_keys(sr, F(30.0), F(30.84))
sr.location = FAR; sr.keyframe_insert('location', frame=F(30.40)); sr.keyframe_insert('rotation_euler', frame=F(30.40))
sr.location = sl; sr.rotation_euler = srot; sr.keyframe_insert('location', frame=F(30.84)); sr.keyframe_insert('rotation_euler', frame=F(30.84))
interp_all(sr, 'CONSTANT')
cam.linear()
bpy.ops.wm.save_mainfile(compress=True)
print('PATCH7 DONE')
