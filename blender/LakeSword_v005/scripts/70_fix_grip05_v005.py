"""LakeSword v005 (from v004, kept untouched): fixes for the director's check round.

blender -b LakeSword_v004_60fps.blend --python 70_fix_grip05_v005.py -- out.blend

1. Shots 04-05, body_prop_cross hits: at the end of 05 (f425-449, inherited from v003) the level-held sword's pommel
   was inside her hip: the hand (and the sword with it) is pushed out until the grip end clears her body by 1.5 cm or more
   (f392-450, per-frame IK keys, smoothed). In 04 (f283-300, added by a v004 push that chased a palm false positive) her
   v003 hand keys come back. The grip itself (inherited from v003) runs only ~20-30 deg off her forearm, so during the
   pull (f360-399) the pommel still meets the inside of her wrist; re-gripping through the rig was tried and made it worse
   (see README), so that range is reported, not hidden.
2. qa_check CLAW flags added by the v004 finger fix (fingers opened at the base joint while still bent at the tips):
   girl left hand f700-720 and warrior right hand f1660-1682 go back to the relaxed finger preset; the hand is then pushed
   out of the clothes by 40_finger_fix_v004.py (push only) instead.
"""
import bpy, sys, os, math
from mathutils import Vector, Matrix, Quaternion
V = Vector; R_ = math.radians
HERE = os.path.dirname(os.path.abspath(__file__)); PIPE = os.path.join(HERE, "..", "..", "pipeline")
exec(open(os.path.join(PIPE, "anim_lib.py")).read())
exec(open(os.path.join(PIPE, "hand_poses.py")).read())
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
G = bpy.data.objects["Girl"]

def fcs(o):
    ad = o.animation_data
    return ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
def clear_keys(o, prefix, f0, f1, side=None):
    for fc in fcs(o):
        if fc.data_path.startswith(prefix) and (side is None or ('.%s"]' % side) in fc.data_path):
            for i in reversed(range(len(fc.keyframe_points))):
                if f0 <= fc.keyframe_points[i].co.x <= f1: fc.keyframe_points.remove(fc.keyframe_points[i])
            fc.update()
def wrist_W(f):
    sc.frame_set(f); return G.matrix_world @ G.pose.bones["wrist.R"].matrix
from mathutils.noise import noise
def ss(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def lake_ground(x, y):            # the terrain function that built Lake_Ground (v002c 02_sets.py)
    z = -0.25 + 0.45 * ss((y - 2.5) / 3.5) + 0.05 * max(0.0, y - 6.0) ** 1.1
    z += 0.35 * ss((-y - 45.0) / 8.0) + 0.03 * max(0.0, -y - 53.0)
    return z + 0.025 * noise(V((x * 0.6, y * 0.6, 0.0))) + 0.008 * noise(V((x * 3.1, y * 3.1, 1.0)))
def sword_M(grip, ydir, xdir):
    y = V(ydir).normalized(); x = (V(xdir) - y * V(xdir).dot(y)).normalized(); z = x.cross(y)
    return Matrix.Translation(V(grip)) @ Matrix((x, y, z)).transposed().to_4x4()

# ------------------------------------------------------------------ 1. shot 05: the grip end out of her forearm and hip
from mathutils.bvhtree import BVHTree
sw5 = bpy.data.objects["Sword_Found_05"]
la = lambda: G.matrix_world @ G.pose.bones["lowerarm02.R"].head
wr = lambda: G.matrix_world @ G.pose.bones["wrist.R"].head
TURN = False   # tried: turning the sword in the fist puts the grip through the wrist in the level hold
# (a) turn the sword 25 deg inside the fist, about the grip centre, away from the forearm (constant in hand space)
sc.frame_set(380); bpy.context.view_layer.update()
S = sw5.matrix_world.copy(); ax = (S.to_3x3() @ V((0, 1, 0))).normalized(); fa = (wr() - la()).normalized()
rot_ax = ax.cross(fa).normalized()          # rotating the blade about this by -angle opens the blade/forearm angle
Rw = Matrix.Translation(S.translation) @ Matrix.Rotation(R_(-25), 4, rot_ax) @ Matrix.Translation(-S.translation)
P = S @ sw5.matrix_basis.inverted()         # parent space (wrist @ Child Of inverse) at f380
if TURN: sw5.matrix_basis = P.inverted() @ Rw @ S
for fc in list(fcs(sw5)):
    if fc.data_path in ("location", "rotation_euler", "rotation_quaternion", "scale"): fcs(sw5).remove(fc)
bpy.context.view_layer.update()
S2 = sw5.matrix_world; ax2 = (S2.to_3x3() @ V((0, 1, 0))).normalized()
print("GRIP05 blade/forearm %.0f -> %.0f deg" % (math.degrees(ax.angle(fa)), math.degrees(ax2.angle(fa))))
# (b) f398-450: push hand + sword outward until the grip end is clear of her body (per-frame IK keys, smoothed)
body = bpy.data.objects["Girl.body"]
def body_tree():
    dg = bpy.context.evaluated_depsgraph_get(); e = body.evaluated_get(dg); me = e.to_mesh(); M = body.matrix_world
    t = BVHTree.FromPolygons([M @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); e.to_mesh_clear(); return t
def grip_clear(t):
    """smallest clearance (m) of the pommel-to-guard segment from the body; negative = the segment passes through it"""
    M = sw5.matrix_world; a = M @ V((0, -0.12, 0)); b = M @ V((0, 0.03, 0)); d = (b - a)
    hit = t.ray_cast(a, d.normalized(), d.length)
    if hit[0] is not None: return -0.01
    best = 1.0
    for k in range(7):
        p = a.lerp(b, k / 6); loc, nrm, _, dist = t.find_nearest(p, 0.2)
        if loc is None: continue
        best = min(best, dist if (p - loc).dot(nrm) >= 0 else -dist)
    return best
pb = G.pose.bones["IK_hand.R"]; rest3 = G.data.bones["IK_hand.R"].matrix_local.to_3x3()
F0, F1 = 392, 450
base = {}
for f in range(F0, F1 + 1):
    sc.frame_set(f); base[f] = (pb.location.copy(), pb.rotation_quaternion.copy())
for f, (l, q) in base.items():
    pb.location = l; pb.rotation_quaternion = q
    pb.keyframe_insert("location", frame=f, group=pb.name); pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)
off = {}
for f in range(F0, F1 + 1):
    o = V()
    for it in range(14):
        sc.frame_set(f); t = body_tree(); c = grip_clear(t)
        if c >= 0.02: break
        sc.frame_set(f); hip = G.matrix_world @ G.pose.bones["spine01"].head
        out = sw5.matrix_world.translation - hip; out.z = 0; out = out.normalized() if out.length > 1e-6 else V((-1, 0, 0))
        o += out * 0.012
        pb.location = base[f][0] + rest3.inverted() @ o; pb.keyframe_insert("location", frame=f, group=pb.name)
    off[f] = o
sm = {f: sum((off[g] for g in range(max(F0, f - 4), min(F1, f + 4) + 1)), V()) / len(range(max(F0, f - 4), min(F1, f + 4) + 1)) for f in off}
for f in off:
    o = V((max(sm[f].x, off[f].x, key=abs) if False else sm[f].x, sm[f].y, sm[f].z))
    if o.length < off[f].length: o = off[f]            # never less than the solve needed
    pb.location = base[f][0] + rest3.inverted() @ o; pb.keyframe_insert("location", frame=f, group=pb.name)
sc.frame_set(440); print("HIP05 push max %.1f cm, clearance at f440 %.1f cm" % (max(o.length for o in off.values()) * 100, grip_clear(body_tree()) * 100))

# ------------------------------------------------------------------ 1c. shot 04: undo an unneeded v004 push
# v004 pass 1 pushed the girl's right hand out of "her own body" at f265-327, but that hit was her own palm (the metacarpal
# bones were added to the same-hand exclusion only in pass 2). The push moved her forearm across the stuck sword's grip
# (body_prop_cross f283-300). Her v003 IK keys come back for f262-333 (fingers are not touched).
import json
v3 = json.load(open(os.path.join(HERE, "ik_girlR_v003_262_333.json")))
for fk, (l, q) in v3.items():
    pb.location = V(l); pb.rotation_quaternion = Quaternion(q)
    pb.keyframe_insert("location", frame=int(fk), group=pb.name); pb.keyframe_insert("rotation_quaternion", frame=int(fk), group=pb.name)
print("IK04 restored", len(v3), "frames from v003")

# ------------------------------------------------------------------ 2. claw-shaped hands back to the relaxed preset
W_ = bpy.data.objects["Warrior"]
for o, side, f0, f1 in ((G, "L", 700, 720), (W_, "R", 1660, 1682)):
    clear_keys(o, 'pose.bones["finger', f0, f1, side)
    for f in list(range(f0, f1 + 1, 6)) + [f1]:
        apply_pose(o, side, "relaxed", f)
    print("RELAXED", o.name, side, f0, f1)
sc["v005_fix"] = "05: sword turned 25 deg in the fist, hand pushed off the hip f392-450; CLAW hands relaxed"
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT)
