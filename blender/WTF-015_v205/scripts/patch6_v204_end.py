"""v204: ending camera (44.30-46.50) reframed on her face and MAIN holding her hand, slow push-in (applied after patch5 + slim passes)."""
import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v204_lib import *
cam = Cam()
sc.frame_set(F(45.0)); upd()
wf = world_bone('Woman_Rig', 'Head') + V((0.05, 0, 0.06)); mh = world_bone('Main_Rig', 'Head'); hh = world_bone('Woman_Rig', 'LeftHand')
A = wf * 0.45 + mh * 0.30 + hh * 0.25
clear_keys(cam.cam, F(44.30), F(46.50)); clear_keys(cam.aim, F(44.30), F(46.50)); clear_keys(cam.cam.data, F(44.30), F(46.50))
cam.shot(44.30, 46.50, V((240.75, -0.15, 1.62)), V((240.40, 0.12, 1.50)), A, A + V((-0.03, 0.01, 0.01)), 25, 29, last=True)
cam.linear()
bpy.ops.wm.save_mainfile(compress=True)
print('PATCH6 DONE', A)
