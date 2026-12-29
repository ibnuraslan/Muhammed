"""v205: ending camera from her feet side (her face toward camera, MAIN beside the bed beyond her); MAIN's eyes_wide softer."""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v204_lib import *
from mathutils import Vector as V
cam = Cam()
mb = bpy.data.objects['Main_Body']; sk = mb.data.shape_keys
for fc in fcurves(sk):
    if 'eyes_wide' in fc.data_path:
        for k in fc.keyframe_points:
            if F(33.2) <= k.co.x <= F(34.1): k.co.y *= 1.0
sc.frame_set(F(45.0)); upd()
wh = world_bone('Woman_Rig', 'Head'); wp = world_bone('Woman_Rig', 'Hips'); mh = world_bone('Main_Rig', 'Head'); mhip = world_bone('Main_Rig', 'Hips')
foot = V((wp.x - wh.x, wp.y - wh.y, 0)).normalized()
away = V((wh.x - mhip.x, wh.y - mhip.y, 0)); away = (away - foot * away.dot(foot)).normalized()
for idb in (cam.cam, cam.aim, cam.cam.data): clear_keys(idb, F(43.0), F(46.6))
face = wh + V((0, 0, 0.06))
c0 = V((239.75, -0.35, 1.95)); c1 = V((239.50, 0.05, 1.68))
a0 = V((239.45, 1.15, 1.05)); a1 = V((239.40, 1.12, 1.12))
cam.shot(43.0, 46.53, c0, c1, a0, a1, 30, 27, last=True)
cam.linear()
bpy.ops.wm.save_mainfile(compress=True); print('PATCH11B DONE', foot, away)
