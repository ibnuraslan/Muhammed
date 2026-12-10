"""WeepingStatue v004, step 3b: fixes found while watching the preview (on the hand-fixed file).
  blender -b hands2.blend --python 14_polish.py -- out.blend
1. S18 trolley grip (fault inherited from v003): the case was keyed in world space and his closed fist rode 5-8 cm
   ABOVE the handle bar, so the case rolled by itself. The left hand (IK target only) is now put on the bar every
   frame: the bar runs through the closed fist. The case keeps its own path, so its wheels stay on the ground.
2. S18 last frame (v003 fault): the case jumped to its park position on frame 1724; it now holds its 1723 pose.
3. S03: CrowdW2 was cut by the left frame edge as the camera pushed in; she stands 0.35 m further right.
4. Reverse angles against the sun (S01, S02, S07, S14F): the camera-riding face fill (0 W in v003)
   lifts the believers' faces so they read (style: faces lit, shadows readable).
"""
import bpy, sys, json
from mathutils import Vector
sc = bpy.context.scene
OUT = sys.argv[sys.argv.index("--") + 1]
HERE = __file__.rsplit("/", 1)[0]
exec(open(HERE + "/lib_keys.py").read())

def fcs_of(idb, path):
    return sorted([fc for fc in chans(idb) if fc.data_path == path], key=lambda c: c.array_index)

def local_delta(rig, pb, dworld):
    M = pb.matrix.copy(); M2 = M.copy(); M2.translation += rig.matrix_world.inverted().to_3x3() @ dworld
    B1 = rig.convert_space(pose_bone=pb, matrix=M, from_space='POSE', to_space='LOCAL')
    B2 = rig.convert_space(pose_bone=pb, matrix=M2, from_space='POSE', to_space='LOCAL')
    return B2.translation - B1.translation

# ---------------------------------------------------------------- 2. the case holds its last pose on 1724
tro = bpy.data.objects["PR_Trolley"]
for path in ("location", "rotation_euler"):
    for fc in fcs_of(tro, path):
        v = fc.evaluate(1723)
        rekey(fc, 1723, 1724, {1723: v, 1724: v}, interp='CONSTANT', cut=False)
# ---------------------------------------------------------------- 1. the fist closes round the handle bar
inv = bpy.data.objects["Investigator"]; pbL = inv.pose.bones["IK_hand.L"]
top = [v.co.copy() for v in tro.data.vertices]
zmax = max(c.z for c in top); bar = [c for c in top if c.z > zmax - 0.025]
bar_local = sum(bar, Vector()) / len(bar)                                   # middle of the handle's top bar
def grip_point():
    pb = inv.pose.bones; mw = inv.matrix_world
    pts = [mw @ pb["finger3-1.L"].head, mw @ pb["finger3-2.L"].head, mw @ pb["finger3-3.L"].head, mw @ pb["finger3-3.L"].tail]
    return sum(pts, Vector()) / 4                                            # inside the curled fingers
G0, G1 = 1613, 1724
# the fully closed MPFB fist is smaller than the handle tube (fingers sank 12 mm into it): open the curl a little
from mathutils import Quaternion
for i in range(1, 6):
    for j in range(1, 4):
        bn = "finger%d-%d.L" % (i, j); fq = fcs_of(inv, 'pose.bones["%s"].rotation_quaternion' % bn)
        if len(fq) != 4: continue
        w = 0.5 if i == 1 else 0.7                                         # thumb opens more than the fingers
        qs = {f: Quaternion((1, 0, 0, 0)).slerp(Quaternion([c.evaluate(f) for c in fq]), w) for f in range(G0, G1 + 1)}
        for c in range(4): rekey(fq[c], G0, G1, {f: qs[f][c] for f in qs}, interp='LINEAR', cut=False)
fl = fcs_of(inv, 'pose.bones["IK_hand.L"].location')
for fc in fl: rekey(fc, G0, G1, {f: fc.evaluate(f) for f in range(G0, G1 + 1)}, interp='LINEAR', cut=False)
def add_world(f, d):
    sc.frame_set(f); dl = local_delta(inv, pbL, d)
    for i in range(3):
        k = min(fl[i].keyframe_points, key=lambda x: abs(x.co.x - f)); k.co.y += dl[i]; k.handle_left.y += dl[i]; k.handle_right.y += dl[i]
    for fc in fl: fc.update()
wr = inv.pose.bones["wrist.L"]
for f in range(G0, G1 + 1):                    # an out-of-reach IK target first goes where the hand already is
    sc.frame_set(f); gap = (inv.matrix_world @ wr.head) - (inv.matrix_world @ pbL.head)
    if gap.length > 0.01: add_world(f, gap)
for it in range(5):
    worst = 0
    for f in range(G0, G1 + 1):
        sc.frame_set(f)
        d = (tro.matrix_world @ bar_local) - grip_point()
        worst = max(worst, d.length)
        add_world(f, d)
    print("GRIP pass %d: worst fist-to-bar offset before the pass %.1f mm" % (it, worst * 1000))
# where the arm cannot reach (the case tilted 40 deg while he walks, handle 7 cm below his fist), the case tilts less
# (about 31 deg) so the bar comes up to the fist, and slides on the ground under it; its wheels stay down
import math
A, Bv = bar_local.z, bar_local.y; Rr = math.hypot(A, Bv); phi = math.atan2(Bv, A)
tl = fcs_of(tro, "location"); tr_ = fcs_of(tro, "rotation_euler")
for fc in tl + tr_: rekey(fc, G0, G1, {f: fc.evaluate(f) for f in range(G0, G1 + 1)}, interp='LINEAR', cut=False)
def setk(fc, f, v):
    k = min(fc.keyframe_points, key=lambda x: abs(x.co.x - f)); dv = v - k.co.y
    k.co.y = v; k.handle_left.y += dv; k.handle_right.y += dv
ntilt = 0
for f in range(G0, G1 + 1):
    sc.frame_set(f); g = grip_point(); b = tro.matrix_world @ bar_local
    if (b - g).length < 0.01: continue
    th0 = tr_[0].evaluate(f)
    th = min(th0, max(0.0, phi + math.acos(min(1.0, g.z / Rr))))
    setk(tr_[0], f, th); tr_[0].update(); sc.frame_set(f)
    b = tro.matrix_world @ bar_local
    for i in (0, 1): setk(tl[i], f, tl[i].evaluate(f) + (g - b)[i])
    for fc in tl: fc.update()
    ntilt += 1
print("GRIP case re-tilted/slid on %d frames" % ntilt)
for it in range(3):
    for f in range(G0, G1 + 1):
        sc.frame_set(f); d = (tro.matrix_world @ bar_local) - grip_point()
        if d.length > 0.002: add_world(f, d)
res = []
for f in range(G0, G1 + 1):
    sc.frame_set(f); res.append(((tro.matrix_world @ bar_local) - grip_point()).length * 1000)
print("GRIP after: fist-to-bar %.1f..%.1f mm; frames over 10 mm: %s" % (min(res), max(res), [G0 + i for i, r in enumerate(res) if r > 10][:20]))
# fingertips settle ON the handle (0-3 mm, never inside), with the contact fixer
_EV, _OUT = None, None
_src = open(HERE + "/12_hands.py").read()
_src = _src[_src.index("TARGET = 0.0015"):_src.index("events = json.load")]
_src = _src.replace('__file__.replace("scripts/12_hands.py", "beats.json")', 'HERE.replace("scripts", "beats.json")')
from mathutils.bvhtree import BVHTree
exec(_src)
fix_contact("Investigator", "L", "PR_Trolley", list(range(G0 + 1, G1 + 1)), target=TARGET)
# where a single finger still sinks into the tube, that finger alone opens a little more (per frame), until it rests on it
body = next(c for c in inv.children if c.type == 'MESH' and c.name.endswith(".body"))
gi = {g.name: g.index for g in body.vertex_groups}
def finger_sd(i, dg):
    tr = surf_bvh("PR_Trolley", dg)
    be = body.evaluated_get(dg); me = be.to_mesh(); mw = be.matrix_world; k = gi["finger%d-3.L" % i]; best = None
    for v in me.vertices:
        if not any(g.group == k and g.weight > 0.5 for g in v.groups): continue
        p = mw @ v.co; loc, nrm, idx, d = tr.find_nearest(p, 0.08)
        if loc is None: continue
        sd = d if ((p - loc).dot(nrm) >= 0 or (d > 0.004 and not enclosed(tr, p))) else -d
        best = sd if best is None else min(best, sd)
    be.to_mesh_clear(); return best
nopen = 0
for f in range(G0, G1 + 1):
    for i in range(1, 6):
        for step in range(8):
            sc.frame_set(f); sd = finger_sd(i, bpy.context.evaluated_depsgraph_get())
            if sd is None or sd >= 0: break
            for j in range(1, 4):
                fq = fcs_of(inv, 'pose.bones["finger%d-%d.L"].rotation_quaternion' % (i, j))
                if len(fq) != 4: continue
                ks = [min(c.keyframe_points, key=lambda x: abs(x.co.x - f)) for c in fq]
                q = Quaternion((1, 0, 0, 0)).slerp(Quaternion([k.co.y for k in ks]), 0.85)
                for c, k in enumerate(ks): k.co.y = q[c]; k.handle_left.y = q[c]; k.handle_right.y = q[c]
                for c in fq: c.update()
            nopen += 1
print("GRIP per-finger opening steps:", nopen)
# ---------------------------------------------------------------- 3. S03: CrowdW2 inside the frame
w2 = bpy.data.objects["CrowdW2"]
for fc in fcs_of(w2, "location"):
    if fc.array_index == 0:
        for k in fc.keyframe_points:
            if 144 - 1e-3 <= k.co.x <= 264 + 1e-3: k.co.x, k.co.y = k.co.x, k.co.y + 0.35; k.handle_left.y += 0.35; k.handle_right.y += 0.35
        fc.update()
# ---------------------------------------------------------------- 4. face fill on the reverse angles
fill = bpy.data.objects["CAM_FaceFill"].data
FILL = [(1, 143), (265, 349), (563, 626), (1213, 1350)]          # whole shots: no mid-shot light pop
FILL_W = float(__import__('os').environ.get('FILL_W', '20'))
fill.energy = 0.0; fill.keyframe_insert("energy", frame=1)
fe = fcs_of(fill, "energy")[0]
for a, b in FILL:
    rekey(fe, a, b, {a: FILL_W, b: FILL_W}, interp='CONSTANT', cut=True)
print("POLISH fill", FILL_W, "W on", FILL)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("POLISH saved", OUT)
