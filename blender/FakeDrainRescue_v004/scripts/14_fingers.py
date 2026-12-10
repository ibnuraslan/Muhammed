"""FakeDrainRescue v004, step 14: fingertip contacts to 0-3 mm (the FINGER SCAN rule).

v003's clerk hands hovered 3.5-10 mm over the form and the desk (S15/S16), and the woman's
thumb and middle finger hovered 3.5-10 mm off the phone body (S19/S20). On every frame where a
fingertip is inside a surface or 3-10 mm above it, this flexes that finger's last two joints
(fingerN-2 and fingerN-3, local X = forward flex on the MPFB rig) by the smallest extra angle
that puts the fingertip skin 1.5 mm off the surface, and keys it on that frame. The tip-vertex
motion is computed analytically from the two joint rotations, then the result is re-measured.
Flex stays inside the rig's limits (0..90 deg per joint; thumb +-20 deg from its pose).

blender -b in.blend --python 14_fingers.py -- out.blend
"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finger_lib import *
from mathutils import Matrix, Quaternion

out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
TARGET = 0.0015
arms, own = owners(sc)
tips = {ar.name: (bpy.data.objects[ar.name + ".body"], tip_verts(sc, ar, bpy.data.objects[ar.name + ".body"], first_visible(sc, ar))) for ar in arms}

def flex_deg(pb):
    return math.degrees(pb.rotation_quaternion.to_euler("XYZ").x)

def rot_about(axis, pivot, ang):
    return Matrix.Translation(pivot) @ Matrix.Rotation(ang, 4, axis) @ Matrix.Translation(-pivot)

fixed = 0; unfixed = []
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    todo = []
    for ar in arms:
        if ar.hide_render: continue
        body, tv = tips[ar.name]
        tails = [ar.matrix_world @ ar.pose.bones[t].tail for t in TIPS]
        trees = surfaces_near(sc, dg, ar, own, tails)
        if not trees: continue
        eb = body.evaluated_get(dg); bm = eb.to_mesh(); bmw = eb.matrix_world
        for t, ids in tv.items():
            pts = [bmw @ bm.vertices[i].co for i in ids]
            c = clearance(trees, pts)
            if c is None or status(c[0]) in (None, "OK"): continue
            todo.append((ar, t, pts, trees, c))
        eb.to_mesh_clear()
    for ar, t, pts, trees, c in todo:
        side = t[-1]; n = t[6]
        b2 = ar.pose.bones[f"finger{n}-2.{side}"]; b3 = ar.pose.bones[f"finger{n}-3.{side}"]
        M2 = ar.matrix_world @ b2.matrix; M3 = ar.matrix_world @ b3.matrix
        ax2 = (M2.to_3x3() @ Vector((1, 0, 0))).normalized(); ax3 = (M3.to_3x3() @ Vector((1, 0, 0))).normalized()
        p2, p3 = M2.translation.copy(), M3.translation.copy()
        cur2, cur3 = flex_deg(b2), flex_deg(b3)
        best = None
        for step in range(-40, 61):                       # total extra flex -20..+30 deg, 0.5 deg steps
            tot = step * 0.5; a2, a3 = tot * 0.5, tot * 0.5
            if n != "1" and not (0 <= cur2 + a2 <= 90 and 0 <= cur3 + a3 <= 90): continue
            T = rot_about(ax2, p2, math.radians(a2)) @ rot_about(ax3, p3, math.radians(a3))
            cc = clearance(trees, [T @ p for p in pts])
            if cc is None: continue
            err = abs(cc[0] - TARGET)
            if 0.0003 <= cc[0] <= 0.0027 and (best is None or best[0] > 0.0027 or abs(tot) < abs(best[2])):
                best = (cc[0], err, tot, a2, a3)
            elif best is None or (best[0] > 0.0027 and err < best[1]):
                best = (cc[0], err, tot, a2, a3)
        if best is None or not (0 <= best[0] <= 0.003):
            unfixed.append((f, ar.name, t, round(c[0] * 1000, 1), best and round(best[0] * 1000, 1)))
            if best is None: continue
        for pb, ang in ((b2, best[3]), (b3, best[4])):
            pb.rotation_quaternion = pb.rotation_quaternion @ Quaternion((1, 0, 0), math.radians(ang))
            pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)
        fixed += 1
print("FINGERS fixed", fixed, "unfixed", len(unfixed), unfixed[:20])
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
