"""v5 patch on v4: the camera grazed the checkpoint arch's left leg at f1083-1113 (leg face filled ~60% of the frame for
0.4 s). Smooth dolly-back along the horizontal view direction (delta_location, peak B m), zero outside F0..F1, so every
other frame is bit-identical to v4.  blender -b IN --python fix_archcam.py -- [OUT.blend]"""
import bpy, sys, math
from mathutils import Vector
sc = bpy.context.scene; cam = sc.camera
F0, P0, P1, F1, B = 1073, 1091, 1103, 1123, 1.7
def w(f):
    if f <= F0 or f >= F1: return 0.0
    if P0 <= f <= P1: return 1.0
    t = (f - F0) / (P0 - F0) if f < P0 else (F1 - f) / (F1 - P1)
    return t * t * (3 - 2 * t)
cam.delta_location = (0, 0, 0)
offs = {}
for f in range(F0 - 2, F1 + 3, 2):
    sc.frame_set(f); d = -cam.matrix_world.col[2].xyz; d.z = 0; d.normalize()
    offs[f] = -d * B * w(f)
for f, o in offs.items():
    cam.delta_location = o; cam.keyframe_insert('delta_location', frame=f)
cam.delta_location = (0, 0, 0)
sc.frame_set(1)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if argv and argv[0].endswith('.blend'):
    bpy.ops.wm.save_as_mainfile(filepath=argv[0], compress=True); print('SAVED', argv[0])
