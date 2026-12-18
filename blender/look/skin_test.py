"""Skin macro test: face and hand at 75 mm, key 40 W / 1 m.
  blender -b char.blend --python skin_test.py -- face|hand out.png [--res WxH] [--samples N] [--before]"""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import look_scene as LS, zack_look as ZL
argv = sys.argv[sys.argv.index('--') + 1:]; shot, out = argv[0], argv[1]
def opt(k, d): return type(d)(argv[argv.index(k) + 1]) if k in argv else d
res = tuple(int(x) for x in opt('--res', '1080x1920').split('x'))
P = ZL.detect_prefix()
if '--before' not in argv: ZL.upgrade(P, False)
fr = ZL.face_frame(P); E = fr['E']
LS.render_settings(res, opt('--samples', 160), True); LS.world_soft()
if shot == 'face':
    tgt = E + Vector((0.0, 0.0, -0.045))
    a = math.radians(25); loc = tgt + Vector((math.cos(a), math.sin(a), 0.03)) * 0.50
    LS.camera(loc, tgt, 75); LS.light_rig(E, key_az=35, key_el=26)
else:
    body = bpy.data.objects[f'{P}_Body']
    co = np.array([tuple(body.matrix_world @ v.co) for v in body.data.vertices])
    side = co[:, 1] < -0.15                               # character's right hand (camera side -Y? pick farthest)
    sel = co[side & (co[:, 2] < 1.1) & (co[:, 2] > 0.55)]
    h = Vector(sel[np.argmin(sel[:, 2])]) + Vector((0, 0, 0.07))   # fingertips + 7 cm = mid hand
    tgt = h
    a = math.radians(-35); loc = tgt + Vector((math.cos(a), math.sin(a), 0.12)) * 0.40
    LS.camera(loc, tgt, 75); LS.light_rig(tgt, key_az=-20, key_el=30)
LS.compositor(True, res)
s = bpy.context.scene; s.render.filepath = out; s.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True); print('[skin_test] wrote', out)
