"""v11 patch on v10: body_prop_cross + a depth probe found MAIN's right fingertips sinking into the green button domes during
the presses: up to 1.1 cm at f1063-1073 (button 1) and up to 4.4 cm at f2220-2228 (concourse button 2). The right-hand
IK target is lifted over each press window (delta_location z, smooth ramps, zero outside), so the fingers rest on the dome.
blender -b IN --python fix_press.py -- [OUT.blend]"""
import bpy, sys
from mathutils import Vector
sc = bpy.context.scene; t = bpy.data.objects['IK_R']
WIN = [(1057, 1062, 1072, 1077, 0.015), (2212, 2218, 2229, 2234, 0.055)]
def w(f, F0, P0, P1, F1):
    if f <= F0 or f >= F1: return 0.0
    if P0 <= f <= P1: return 1.0
    u = (f - F0) / (P0 - F0) if f < P0 else (F1 - f) / (F1 - P1)
    return u * u * (3 - 2 * u)
assert tuple(t.delta_location) == (0.0, 0.0, 0.0)
for F0, P0, P1, F1, LZ in WIN:
    for f in range(F0 - 1, F1 + 2):
        t.delta_location = (0, 0, LZ * w(f, F0, P0, P1, F1)); t.keyframe_insert('delta_location', frame=f)
t.delta_location = (0, 0, 0)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if argv and argv[0].endswith('.blend'):
    bpy.ops.wm.save_as_mainfile(filepath=argv[0], compress=True); print('SAVED', argv[0])
