"""v6 patch on v5: the camera skimmed the x-ray housing top at f1347-1365 (housing filled half the frame for
~0.5 s). Dolly-back B m + lift LZ m (delta_location keys added to the v5 ones), zero outside F0..F1, so every
other frame is bit-identical to v5.  blender -b IN --python fix_xraycam.py -- [OUT.blend]"""
import bpy, sys, math
from mathutils import Vector
sc = bpy.context.scene; cam = sc.camera
F0, P0, P1, F1, B, LZ = 1337, 1349, 1363, 1377, 1.2, 0.4
def w(f):
    if f <= F0 or f >= F1: return 0.0
    if P0 <= f <= P1: return 1.0
    t = (f - F0) / (P0 - F0) if f < P0 else (F1 - f) / (F1 - P1)
    return t * t * (3 - 2 * t)
cam.delta_location = (0, 0, 0)
offs = {}
for f in range(F0 - 2, F1 + 3, 2):
    sc.frame_set(f); d = -cam.matrix_world.col[2].xyz; d.z = 0; d.normalize()
    offs[f] = (-d * B + Vector((0, 0, LZ))) * w(f)
for f, o in offs.items():
    cam.delta_location = o; cam.keyframe_insert('delta_location', frame=f)
cam.delta_location = (0, 0, 0)
sc.frame_set(1)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if argv and argv[0].endswith('.blend'):
    bpy.ops.wm.save_as_mainfile(filepath=argv[0], compress=True); print('SAVED', argv[0])
