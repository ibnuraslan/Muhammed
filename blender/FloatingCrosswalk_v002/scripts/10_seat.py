"""Seat height (render-check round 2): the drivers' thighs ran through the bottom of their steering-wheel rims.

blender -b in.blend --python 10_seat.py -- out.blend

Each driver rig is parented to its car body with no object animation, so the whole rig is lowered in the seat
(world -Z, converted to the parent's space). Measured with body_prop_cross's edge test on the rendered meshes:
Driver1 (POV car) 20 crossing edges at 0 cm, 0 at 2 cm (only Mask-hidden helper-skirt edges remain);
Driver (red car) 11 at 0 cm, 0 at 2 cm. Run after 09_pole_clear.py and before 07_tube_grip.py (07 re-grips the
hands on the rims and re-reaches the red driver's root).
"""
import bpy, sys
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1:][0]
DROP = {"Driver1": 0.025, "Driver": 0.02}
for n, dz in DROP.items():
    r = bpy.data.objects[n]
    assert r.parent is not None and not (r.animation_data and r.animation_data.action and any(
        not fc.data_path.startswith("pose.") for l in r.animation_data.action.layers for st in l.strips
        for cb in st.channelbags for fc in cb.fcurves)), n
    r.location = r.location + r.parent.matrix_world.to_3x3().inverted() @ Vector((0, 0, -dz))
    print("SEAT", n, "lowered mm", dz * 1000)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
