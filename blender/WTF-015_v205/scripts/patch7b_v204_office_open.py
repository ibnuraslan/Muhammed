import bpy, sys, os
sys.path.insert(0, '/home/user/Muhammed/blender/WTF-015_v204/scripts')
from v204_lib import *
cam = Cam()
sc.frame_set(F(7.0)); upd(); WOH = world_bone('Woman_Rig', 'Head') + V((0, 0, 0.07))
for idb in (cam.cam, cam.aim, cam.cam.data): clear_keys(idb, F(6.30), F(7.50) - 1)
cam.shot(6.30, 7.50, WOH + V((-0.55, 0.62, -0.02)), WOH + V((-0.48, 0.55, -0.02)), WOH + V((0, 0, -0.03)), WOH + V((0, 0, -0.02)), 46, 52)
cam.linear(); bpy.ops.wm.save_mainfile(compress=True); print('P7B', WOH)
