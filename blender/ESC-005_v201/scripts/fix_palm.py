"""v8 patch on v7: in the open-palm gesture toward the queue (film f2093-2168) MAIN's left hand sat exactly on the screen
line of the orange belt 1.4 m behind him, so it read as gripping the rope (no contact in 3D). The IK_L target is lifted
LZ m over that window (delta_location, zero outside F0..F1), putting the palm at chest height, clear of the belt line.
Every frame outside F0..F1 is identical to v7.   blender -b IN --python fix_palm.py -- [OUT.blend]"""
import bpy, sys
from mathutils import Vector
sc = bpy.context.scene; t = bpy.data.objects['IK_L']
F0, P0, P1, F1, LZ = 2083, 2097, 2163, 2177, 0.14
def w(f):
    if f <= F0 or f >= F1: return 0.0
    if P0 <= f <= P1: return 1.0
    u = (f - F0) / (P0 - F0) if f < P0 else (F1 - f) / (F1 - P1)
    return u * u * (3 - 2 * u)
base = Vector(t.delta_location)
for f in list(range(F0 - 2, P0 + 1, 2)) + [P0 + 10, P1 - 10] + list(range(P1, F1 + 3, 2)):
    t.delta_location = base + Vector((0, 0, LZ * w(f))); t.keyframe_insert('delta_location', frame=f)
t.delta_location = base
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if argv and argv[0].endswith('.blend'):
    bpy.ops.wm.save_as_mainfile(filepath=argv[0], compress=True); print('SAVED', argv[0])
