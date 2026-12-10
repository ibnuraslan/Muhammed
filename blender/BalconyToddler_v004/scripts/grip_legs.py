"""Re-built grip (S17-S20, f866-1404): the climbing man holds the toddler's shins, one hand per leg at different
heights (left hand near the knee, right hand near the ankle), so the two hands never meet. Every frame:
the palm is placed 12 mm off the pyjama on the side of the shin facing the man, fingers wrapping round the
leg; then each finger (and the opposing thumb) closes joint by joint from flat until its pad sits 0.5-2.5 mm
above the toddler (pyjama, skin or shoe, whichever it meets first) (the distal skin moves rigidly with the bones, so the solve is exact for the pad).
Replaces v003's grip, whose fingertips met behind the legs and floated 3-8 mm off them.
blender -b in.blend --python grip_legs.py -- out.blend"""
import bpy, sys, math
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
from bpy_extras.anim_utils import action_get_channelbag_for_slot
OUT = sys.argv[sys.argv.index("--") + 1]
exec(open("/home/user/Muhammed/blender/pipeline/hand_poses.py").read())
sc = bpy.context.scene
MAN = bpy.data.objects["Man"]; TD = bpy.data.objects["Toddler"]; PJ = bpy.data.objects["Toddler.male_casualsuit04"]
BODY = bpy.data.objects["Man.body"]
F0, F1 = 866, 1404
for o in (BODY, PJ):
    for m in o.modifiers:
        if m.type == 'SUBSURF': m.levels = m.render_levels
ad = MAN.animation_data; cb = action_get_channelbag_for_slot(ad.action, ad.action_slot)
for fc in cb.fcurves:
    if any(t in fc.data_path for t in ('"IK_hand.', '"Pole_elbow.', '"finger', '"metacarpal')):
        for k in [k for k in fc.keyframe_points if F0 <= k.co[0] <= F1][::-1]: fc.keyframe_points.remove(k, fast=True)
        fc.update()
# each hand holds the toddler's leg on its own side (the nearest-leg pairing crossed the forearms)
LEG = {"L": "R", "R": "L"} if "--swap" in sys.argv else {"L": "L", "R": "R"}
HEIGHT = {"L": 0.25, "R": 0.78}                     # along the shin: knee -> ankle
gi = {g.index: g.name for g in BODY.vertex_groups}
TARGET, LO, HI = 0.0015, 0.0005, 0.0025
def sd(bvh, P):
    loc, nor, i, d = bvh.find_nearest(P, 0.08)
    if loc is None: return 0.08
    return d if (P - loc).dot(nor) >= 0 else -d
stats = {"ok": 0, "open": 0}
for f in range(F0, F1 + 1):
    sc.frame_set(f); T = TD.matrix_world; W = MAN.matrix_world
    chest = W @ MAN.pose.bones["spine03"].head
    for s in "LR":
        t = LEG[s]; kn = T @ TD.pose.bones["lowerleg01." + t].head; an = T @ TD.pose.bones["foot." + t].head
        axis = (an - kn).normalized(); C = kn.lerp(an, HEIGHT[s])
        tw = chest - C; tw = (tw - axis * tw.dot(axis)).normalized()          # toward the man, across the shin
        other = T @ TD.pose.bones["lowerleg01." + ("R" if t == "L" else "L")].head
        away = C - other; away = (away - axis * away.dot(axis) - tw * away.dot(tw)).normalized()
        dg = bpy.context.evaluated_depsgraph_get(); ev = PJ.evaluated_get(dg); me = ev.to_mesh(); Mp = PJ.matrix_world
        bvh = BVHTree.FromPolygons([Mp @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); ev.to_mesh_clear()
        hit = bvh.ray_cast(C + tw * 0.2, -tw, 0.3)
        surf = hit[0] if hit[0] is not None else C + tw * 0.03
        place_hand(MAN, s, f, surf, -tw, away, skin=0.012)
        sh = W @ MAN.pose.bones["upperarm01." + s].head
        pole = sh.lerp(surf, 0.5) + (away * 0.4) - Vector((0, 0, 0.3))
        nm = "Pole_elbow." + s; pb = MAN.pose.bones[nm]
        pb.location = MAN.data.bones[nm].matrix_local.to_3x3().inverted() @ (W.inverted() @ pole - MAN.data.bones[nm].head_local)
        pb.keyframe_insert("location", frame=f, group=nm)
        apply_pose(MAN, s, "flat_palm", f, 1.0)
    # close every finger onto the toddler (skin, pyjama and shoes together: stop at the first surface)
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); W = MAN.matrix_world
    tod = []
    for o in (PJ, bpy.data.objects["Toddler.body"], bpy.data.objects["Toddler.shoes01"]):
        ev = o.evaluated_get(dg); me = ev.to_mesh(); Mo = o.matrix_world
        tod.append(BVHTree.FromPolygons([Mo @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])); ev.to_mesh_clear()
    evb = BODY.evaluated_get(dg); mb = evb.to_mesh(); Mb = BODY.matrix_world
    tipv = {}
    for v in mb.vertices:
        for g in v.groups:
            n = gi.get(g.group)
            if n and n.endswith("-3." + n[-1]) and n.startswith("finger") and g.weight > 0.5: tipv.setdefault(n, []).append(Mb @ v.co)
    evb.to_mesh_clear()
    for s in "LR":
        for i in range(1, 6):
            b1, b2, b3 = [MAN.pose.bones["finger%d-%d.%s" % (i, j, s)] for j in (1, 2, 3)]
            pts = tipv.get("finger%d-3.%s" % (i, s), [])
            if not pts: continue
            M1, M2, M3 = W @ b1.matrix, W @ b2.matrix, W @ b3.matrix
            R12, R23 = M1.inverted() @ M2, M2.inverted() @ M3; L3 = [M3.inverted() @ p for p in pts]
            def dmin(a):
                Rx = Matrix.Rotation(math.radians(a), 4, 'X')
                m1 = M1 @ Rx; m2 = m1 @ R12 @ Rx; m3 = m2 @ R23 @ Rx
                return min(sd(b_, m3 @ l) for l in L3 for b_ in tod)
            # smallest change from flat (closing, or opening if flat is already inside) that seats the pad
            best = None
            for a_ in sorted([k * 2.0 for k in range(-20, 41)], key=abs):
                d_ = dmin(a_)
                if LO <= d_ <= HI: best = (a_, d_); break
                if d_ >= LO and (best is None or abs(d_ - TARGET) < abs(best[1] - TARGET)): best = (a_, d_)
            prev = dmin(0.0)
            a, d = best if best else (0.0, prev)
            stats["ok" if LO <= d <= HI else "open"] += 1
            for b in (b1, b2, b3):
                b.rotation_quaternion = b.rotation_quaternion @ Quaternion((1, 0, 0), math.radians(a))
                b.keyframe_insert("rotation_quaternion", frame=f, group=b.name)
print("[grip] legs", LEG, "fingers seated", stats)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("[grip] saved", OUT)
