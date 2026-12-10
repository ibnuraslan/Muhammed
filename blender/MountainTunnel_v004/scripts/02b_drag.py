"""MountainTunnel v004, step 2b: the stretcher drag runs on through 7b.
blender -b --factory-startup s2_restage.blend --python 02b_drag.py -- <v001_03_shots.py> out.blend

v003 shows the drag only in 7a (1151-1231); 7b was a 600 m-high map with nobody on screen. v004 follows the man
along the road for 7b, so the drag must continue. Its gait cycle is 86 frames (stride 0.52 m at 0.012 m/frame), longer
than 7a itself, so it cannot be looped from 7a. Instead the ORIGINAL generator (`drag()` from
MountainTunnel_v001/scripts/03_shots.py, same start point x0 = 10 m, same speed and pose presets) is run once over
1151-1378: 1x, one continuous walk, no time warp. Only the function definitions and the constants drag() needs are
loaded from 03_shots.py (its module-level side effects, e.g. re-centring the hammer mesh or adding slabs, are skipped).
"""
import ast, os, sys, math
import bpy

a = sys.argv[sys.argv.index("--") + 1:]
SHOTS_PY, OUT = os.path.abspath(a[0]), a[1]
F0, F1 = 1151, 1378
sc = bpy.context.scene

PIPE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "pipeline")
G = {"__name__": "drag_gen", "bpy": bpy, "math": math, "sys": sys, "os": os}
exec("import random, json\nfrom mathutils import Vector, Matrix, Euler, Quaternion\nV = Vector\nrandom.seed(30)", G)
exec(open(os.path.join(PIPE, "anim_lib.py")).read(), G)
exec(open(os.path.join(PIPE, "hand_poses.py")).read(), G)
G["sc"] = sc
G["R_"] = math.radians

ALLOW = {"YF", "HY", "GZ", "CH", "RIG", "HUM", "PARK", "ACTIVE", "SOLE", "CAMS", "THIGH", "SHIN", "CUSTOM", "AGE_NT",
         "AGE_MATS", "BEARD", "OLDHAIR", "MESHHAIR", "ROAD", "CUT", "CUTFACE"}
tree = ast.parse(open(SHOTS_PY).read())
body = []
for node in tree.body:
    if isinstance(node, ast.FunctionDef):
        body.append(node)
    elif isinstance(node, ast.Assign):
        names = set()
        for t in node.targets:
            for el in (t.elts if isinstance(t, ast.Tuple) else [t]):
                if isinstance(el, ast.Name):
                    names.add(el.id)
        if names and names <= ALLOW:
            body.append(node)
# keep source order: assignments reference functions/classes defined earlier (Rig, Human from anim_lib)
exec(compile(ast.Module(body=body, type_ignores=[]), SHOTS_PY, "exec"), G)

def fcurves(idb):
    ad = getattr(idb, "animation_data", None)
    if not ad or not ad.action:
        return []
    out = []
    for layer in ad.action.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                out.extend(cb.fcurves)
    return out

# 1) clear the old 7a / 7b keys of the two characters inside the window, keep the values just outside it
for n in ("Man", "Wife"):
    for fc in fcurves(bpy.data.objects[n]):
        idx = [i for i, k in enumerate(fc.keyframe_points) if F0 - 0.5 < k.co.x < F1 + 0.5]
        for i in reversed(idx):
            fc.keyframe_points.remove(fc.keyframe_points[i], fast=True)
        fc.update()
# 2) remove the old Stretcher_7a copy (drag() makes a fresh one with the same names)
for o in [o for o in bpy.data.objects if o.name == "Stretcher_7a" or o.name.startswith("Stretcher_7a_")]:
    bpy.data.objects.remove(o, do_unlink=True)

# 3) the drag, 1x, one piece
man = bpy.data.objects["Man"]
G["key_obj"](man, F0, (0, 0, 0), (0, 0, 0)); G["key_obj"](man, F1, (0, 0, 0), (0, 0, 0))
path, d, yaw, st = G["drag"]("7a", F0, F1 - F0 + 1, 10.0)

# rig object transforms: Man constant (0); Wife follows the stretcher smoothly inside the window
for n in ("Man", "Wife"):
    for fc in fcurves(bpy.data.objects[n]):
        if fc.data_path in ("location", "rotation_euler"):
            for k in fc.keyframe_points:
                if F0 - 0.5 < k.co.x < F1 - 0.5:
                    k.interpolation = "LINEAR" if n == "Wife" else "CONSTANT"
                elif abs(k.co.x - F1) < 0.5:
                    k.interpolation = "CONSTANT"
            fc.update()
p0, p1 = path(F0), path(F1)
print("DRAG_OK", "from", [round(x, 2) for x in p0], "to", [round(x, 2) for x in p1], "stretcher", st.name)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
