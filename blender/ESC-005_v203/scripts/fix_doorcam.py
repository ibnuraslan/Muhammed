"""v7 patch on v6: flying out of the hall the camera crossed the doorway at z 7.93, right at the top trim (f2467)
(found by the near-geometry scan); also hides the jet token while it crosses the lens f3284-3294. Lowered LZ m (delta_location keys added to the v5 ones), zero outside F0..F1, so every
other frame is bit-identical to v6.  blender -b IN --python fix_doorcam.py -- [OUT.blend]"""
import bpy, sys, math
from mathutils import Vector
sc = bpy.context.scene; cam = sc.camera
F0, P0, P1, F1, B, LZ = 2451, 2461, 2473, 2483, 0.0, -0.9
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
# the orbiting jet token swept across the lens at f3285-3293 (white fuselage filling most of the frame, MAIN hidden);
# it is out of frame at f3283 and f3295, so it is hidden for render on f3284-3294 only (no visible pop)
tp = bpy.data.objects['TokPlane']
for o in [tp] + list(tp.children_recursive):
    for f, v in ((3283, False), (3284, True), (3294, True), (3295, False)):
        o.hide_render = v; o.keyframe_insert('hide_render', frame=f)
    o.hide_render = False
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if argv and argv[0].endswith('.blend'):
    bpy.ops.wm.save_as_mainfile(filepath=argv[0], compress=True); print('SAVED', argv[0])
