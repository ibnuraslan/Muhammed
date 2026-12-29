"""v204: ending camera fix - the v204 move slid MAIN's face out of frame at 46 s; now a gentle push-in centred on the couple."""
import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v204_lib import *
cam = Cam()
sc.frame_set(F(45.0)); upd()
wf = world_bone('Woman_Rig', 'Head') + V((0.05, 0, 0.06)); mh = world_bone('Main_Rig', 'Head'); hh = world_bone('Woman_Rig', 'LeftHand')
A = wf * 0.35 + mh * 0.42 + hh * 0.23
for idb in (cam.cam, cam.aim, cam.cam.data): clear_keys(idb, F(44.30), F(46.50))
cam.shot(44.30, 46.50, V((240.72, -0.12, 1.62)), V((240.60, 0.04, 1.56)), A, A + V((0.0, 0.0, 0.01)), 25, 27, last=True)
cam.linear()
bpy.ops.wm.save_mainfile(compress=True)
print('PATCH9 DONE', A)
