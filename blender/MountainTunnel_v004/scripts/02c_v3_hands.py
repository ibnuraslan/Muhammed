"""MountainTunnel v004, step 2c: V3's hands in 3a (he laughs bent forward, hands on his thighs).
blender -b --factory-startup s2b.blend --python 02c_v3_hands.py -- <v001_03_shots.py> out.blend

In v003 his fingers sat 1-5 cm inside his trousers; pushing them out along the nearest cloth normal slid the left hand
toward the inner thigh. Here both hands are re-placed explicitly, every 2 frames of 3a (380-462), with the original
generator's hand() (place_hand + pose preset): palm on the TOP of each thigh just above the knee, palm facing down, fingers
pointing forward over the knee, elbow out to the side. finger_scan + 04_fix_hands then settle the fingertips to 0-3 mm.
"""
import ast, os, sys, math
import bpy

a = sys.argv[sys.argv.index("--") + 1:]
SHOTS_PY, OUT = os.path.abspath(a[0]), a[1]
F0, F1 = 380, 462
sc = bpy.context.scene
PIPE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "pipeline")
G = {"__name__": "v3hands", "bpy": bpy, "math": math, "sys": sys, "os": os}
exec("import random, json\nfrom mathutils import Vector, Matrix, Euler, Quaternion\nV = Vector\nrandom.seed(30)", G)
exec(open(os.path.join(PIPE, "anim_lib.py")).read(), G)
exec(open(os.path.join(PIPE, "hand_poses.py")).read(), G)
G["sc"] = sc; G["R_"] = math.radians
ALLOW = {"YF", "HY", "GZ", "CH", "RIG", "HUM", "PARK", "ACTIVE", "SOLE", "CAMS", "THIGH", "SHIN", "CUSTOM"}
tree = ast.parse(open(SHOTS_PY).read())
body = []
for node in tree.body:
    if isinstance(node, ast.FunctionDef):
        body.append(node)
    elif isinstance(node, ast.Assign):
        names = {el.id for t in node.targets for el in (t.elts if isinstance(t, ast.Tuple) else [t]) if isinstance(el, ast.Name)}
        if names and names <= ALLOW:
            body.append(node)
exec(compile(ast.Module(body=body, type_ignores=[]), SHOTS_PY, "exec"), G)
V = G["V"]

n = "V3"
rig = bpy.data.objects[n]
M = rig.matrix_world
# clear the old hand / elbow / finger keys inside 3a (values just outside the window are kept)
HAND_BONES = ("IK_hand.", "Pole_elbow.", "finger", "wrist.")
ad = rig.animation_data.action
for layer in ad.layers:
    for st in layer.strips:
        for cb in st.channelbags:
            for fc in cb.fcurves:
                if not any(f'pose.bones["{b}' in fc.data_path for b in HAND_BONES):
                    continue
                idx = [i for i, k in enumerate(fc.keyframe_points) if F0 - 0.5 < k.co.x < F1 + 0.5]
                for i in reversed(idx):
                    fc.keyframe_points.remove(fc.keyframe_points[i], fast=True)
                fc.update()
for f in list(range(F0, F1 + 1, 2)) + [F1]:
    sc.frame_set(f)
    for s in "LR":
        sx = 1 if s == "L" else -1
        hip = M @ rig.pose.bones["upperleg01." + s].head
        knee = M @ rig.pose.bones["lowerleg01." + s].head
        ank = M @ rig.pose.bones["foot." + s].head
        th = (knee - hip).normalized()
        fwd = V((th.x, th.y, 0)).normalized() if V((th.x, th.y, 0)).length > 1e-3 else V((0, -1, 0))
        side = V((-fwd.y, fwd.x, 0)) * sx          # out to his own side
        up = V((0, 0, 1))
        palm = knee - th * 0.07 + up * 0.075 + side * 0.01
        G["hand"](n, s, f, palm, -up + fwd * 0.25, fwd - up * 0.35,
                  pole=knee + side * 0.45 - fwd * 0.10 + up * 0.35, pose="relaxed")
sc.frame_set(1)
print("V3HANDS_OK", F0, F1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
