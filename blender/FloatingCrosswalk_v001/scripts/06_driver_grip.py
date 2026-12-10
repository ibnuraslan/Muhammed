"""Steering-wheel fix (render-check round): the steering wheels stay still in the car and no finger passes through a rim.

blender -b in.blend --python 06_driver_grip.py -- out.blend

1. 01_set collected every object whose name holds "wheel_" as a road wheel, so the steering wheels got a pivot
   under the car ROOT and 03_animate spun them about the axle like tyres (up to 77 degrees at frame 13), and the
   body's pitch did not move them. Here each steering pivot loses its animation and is parented to the car BODY
   at its frame-1 pose (rotation 0: the pose seat_driver measured the rim from).
2. The tyres spun about twice too fast (rolling radius taken from the steering wheel): their spin is scaled
   to the real tyre radius. The hands on the rims are solved in 07_tube_grip.py.
"""
import bpy, sys, os, math
from mathutils import Matrix, Vector, Quaternion
from mathutils.bvhtree import BVHTree

OUT = sys.argv[sys.argv.index("--") + 1]
PIPE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "pipeline")
O = bpy.data.objects
sc = bpy.context.scene
PAIRS = (("Driver1", "Car1"), ("Driver", "Car2"))
MOD_OFF = []
for o in O:
    for m in getattr(o, "modifiers", []):
        if m.type in ("SUBSURF", "MULTIRES", "MASK") and m.show_viewport: m.show_viewport = False; MOD_OFF.append(m)

def fcurves(obj):
    out = []
    for l in obj.animation_data.action.layers:
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out

# 1. steering pivots ------------------------------------------------------------------
sc.frame_set(1)
for _, car in PAIRS:
    piv = O[car + "_Steering_wheel_GEN4DR_INTERIOR_0_piv"]; body = O[car + "_body"]
    piv.animation_data_clear(); piv.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
    rel = body.matrix_world.inverted() @ piv.matrix_world
    piv.parent = body; piv.matrix_parent_inverse = Matrix.Identity(4); piv.matrix_basis = rel
    print("DRVGRIP", piv.name, "-> parent", body.name, "local", [round(x, 3) for x in rel.translation])

# 2. (the grips are solved in 07_tube_grip.py)

# 4. the road wheels: 01_set took the rolling radius from the first "wheel_" object, the steering wheel
#    (0.151 m), so the tyres spun about twice too fast. Scale their spin to the tyre radius.
sc.frame_set(1)
for _, car in PAIRS:
    root = O[car]; r_old = root["wheel_r"]
    tyre = O[car + "_Wheel_FL_RIMSTOCK_02_1_0"]
    zs = [(tyre.matrix_world @ v.co).z for v in tyre.data.vertices]
    r_new = (max(zs) - min(zs)) / 2
    for p in root.children:
        if p.name.endswith("_piv") and "Steering" not in p.name and p.animation_data and p.animation_data.action:
            for fc in fcurves(p):
                if fc.data_path == "rotation_euler":
                    for kp in fc.keyframe_points:
                        for attr in ("co", "handle_left", "handle_right"):
                            v = getattr(kp, attr); v.y *= r_old / r_new
                    fc.update()
    root["wheel_r"] = r_new
    print("DRVGRIP", car, "tyre radius", round(r_new, 3), "spin scaled by", round(r_old / r_new, 3))

for m in MOD_OFF: m.show_viewport = True
bpy.ops.wm.save_as_mainfile(filepath=OUT)
