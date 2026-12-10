"""MountainTunnel v004, step 4d: the last fingertip-frames the settle loop could not push out.
blender -b --factory-startup settled.blend --python 04d_last_fingers.py -- out.blend

- 560-564: the man's right middle fingertip brushed his trouser side at the bottom of the arm swing (4a walk)
- 1154: the wife's right index fingertip touched her own skirt for one frame (7a, inside the 6a->7a camera whip)
The man's finger curls a little more (distal +22, middle +12 deg: the tip tucks toward the palm), eased over 2 frames.
7a start (1151-1154): the wife's arms swung ~1 m across her body (the regenerated drag keyed its first pose with the
right arm on the far side), putting a fingertip into her skirt at 1154; both arms now hold their 1155 drag pose from 1151.
"""
import bpy, sys, math
from mathutils import Quaternion

OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
FIX = [("Man", "finger3", "R", 560, 564, (22.0, 12.0))]
EASE = 2

def fcurves(idb):
    out = []
    for layer in idb.animation_data.action.layers:
        for st in layer.strips:
            for cb in st.channelbags:
                out.extend(cb.fcurves)
    return out

for n, fin, s, f0, f1, (d3, d2) in FIX:
    rig = bpy.data.objects[n]
    for seg, deg in ((3, d3), (2, d2)):
        bone = f"{fin}-{seg}.{s}"
        fcs = sorted([fc for fc in fcurves(rig) if fc.data_path == f'pose.bones["{bone}"].rotation_quaternion'],
                     key=lambda f: f.array_index)
        if len(fcs) != 4:
            print("NOKEYS", n, bone)
            continue
        vals = {f: Quaternion([fc.evaluate(f) for fc in fcs]) for f in range(f0 - EASE - 1, f1 + EASE + 2)}
        for f, q in vals.items():
            w = 1.0 if f0 <= f <= f1 else max(0.0, 1.0 - min(abs(f - f0), abs(f - f1)) / (EASE + 1))
            q2 = q @ Quaternion((1, 0, 0), math.radians(deg) * w)
            for fc, v in zip(fcs, q2):
                k = fc.keyframe_points.insert(f, v, options={"FAST"}); k.interpolation = "LINEAR"
        for fc in fcs:
            fc.update()
    print("LAST", n, fin, s, f0, f1)
# 7a start: the regenerated drag (02b) keyed her lying pose at 1151 with the right arm on the far side of her body and
# swung it ~1 m across to its drag pose by 1155 (inside the 6a->7a whip; it also put a fingertip into her skirt at
# 1154). Both her hand / elbow targets now hold their 1155 drag pose from 1151, so the drag starts settled.
W = bpy.data.objects["Wife"]
paths = [f'pose.bones["{b_}.{s_}"].{ch}' for b_ in ("IK_hand", "Pole_elbow") for s_ in "LR"
         for ch in ("location", "rotation_quaternion")]
for fc in fcurves(W):
    if fc.data_path in paths:
        v = fc.evaluate(1155)
        for f in range(1151, 1155):
            k = fc.keyframe_points.insert(f, v, options={"FAST"}); k.interpolation = "LINEAR"
        fc.update()
print("LAST wife hands hold their 1155 drag pose from 1151")
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
