"""MountainTunnel v004, step 4b: in 8a/8b (1379-1501) the wife lies on the stretcher with her right arm out, and the
man kneels at that side: her fingertips sat ~7 mm inside his trousers at the knee. Pushing along the cloth normal did
not free them (the hand sits between his shin and thigh), so her right hand is tucked 7 cm in toward her own hip,
eased in/out over 4 frames either side. She never touches him.
blender -b --factory-startup in.blend --python 04b_wife_hand.py -- out.blend
"""
import bpy, sys
from mathutils import Vector as V

OUT = sys.argv[sys.argv.index("--") + 1]
F0, F1, EASE, DIST = 1379, 1501, 4, 0.07
sc = bpy.context.scene
rig = bpy.data.objects["Wife"]
pb = rig.pose.bones["IK_hand.R"]

def fcurves(idb):
    out = []
    for layer in idb.animation_data.action.layers:
        for st in layer.strips:
            for cb in st.channelbags:
                out.extend(cb.fcurves)
    return out
fcs = sorted([fc for fc in fcurves(rig) if fc.data_path == 'pose.bones["IK_hand.R"].location'], key=lambda f: f.array_index)
new = {}
for f in range(F0 - EASE, F1 + EASE + 1):
    w = 1.0 if F0 <= f <= F1 else 1.0 - (min(abs(f - F0), abs(f - F1)) / (EASE + 1))
    sc.frame_set(f)
    M = rig.matrix_world
    hand = M @ pb.head
    hip = M @ rig.pose.bones["pelvis.R"].head if "pelvis.R" in rig.pose.bones else M @ rig.pose.bones["root"].head
    d = hip - hand; d.z = 0
    d = d.normalized() * DIST * w
    base = pb.location.copy(); M0 = pb.matrix.copy()
    Mn = M0.copy(); Mn.translation = M0.translation + M.inverted().to_3x3() @ d
    pb.matrix = Mn
    new[f] = pb.location.copy()
    pb.location = base
for f, v in new.items():
    for fc, x in zip(fcs, v):
        k = fc.keyframe_points.insert(f, x, options={"FAST"}); k.interpolation = "LINEAR"
for fc in fcs:
    fc.update()
sc.frame_set(1)
print("WIFEHAND_OK", F0, F1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
