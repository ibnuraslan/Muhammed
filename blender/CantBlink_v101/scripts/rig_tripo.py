"""Rig a Tripo cast GLB (A-pose, fused clothes, faces +X, ~0.98 tall) with a hand-built armature and computed weights.

blender -b --python rig_tripo.py -- in.glb out.blend NAME HEIGHT_M [target_verts=180000]

Result: armature RIG_<NAME> (MPFB-style bone names so the studio checks work) and mesh <NAME>_body,
facing -Y, feet on z=0, origin between the feet. Arms are found from the mesh (outermost cluster per slice).
Weights: each vertex is classified to a region (arm L/R, leg L/R, torso/head) and weighted by inverse
distance to the bone segments of that region only, so arms never pull the torso and vice versa.
"""
import bpy, bmesh, sys, math
import numpy as np
from mathutils import Vector, Matrix

a = sys.argv[sys.argv.index("--") + 1:]
SRC, OUT, NAME, HEIGHT = a[0], a[1], a[2], float(a[3])
TARGET = int(a[4]) if len(a) > 4 else 180000

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
ob = [o for o in bpy.data.objects if o.type == "MESH"][0]
for o in list(bpy.data.objects):
    if o is not ob:
        bpy.data.objects.remove(o)
ob.name = NAME + "_body"
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
# decimate
r = TARGET / len(ob.data.vertices)
if r < 1:
    d = ob.modifiers.new("dec", "DECIMATE"); d.ratio = r
    bpy.ops.object.modifier_apply(modifier="dec")
# orient: faces +X -> -Y ; scale to height
ob.rotation_mode = "XYZ"; ob.rotation_euler = (0, 0, -math.pi / 2)
bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
co = np.array([v.co[:] for v in ob.data.vertices])
h = co[:, 2].max() - co[:, 2].min()
s = HEIGHT / h
ob.scale = (s, s, s)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
co = np.array([v.co[:] for v in ob.data.vertices])
cx, cy = (co[:, 0].max() + co[:, 0].min()) / 2, (co[:, 1].max() + co[:, 1].min()) / 2
for v in ob.data.vertices:
    v.co.x -= cx; v.co.y -= cy; v.co.z -= co[:, 2].min()
co = np.array([v.co[:] for v in ob.data.vertices])
H = HEIGHT
print("verts", len(co), "dims", co.max(0) - co.min(0))

# ---- find the arms: per slice, the outermost x cluster separated by a gap
arm_pts = {1: [], -1: []}
thr_tab = {1: [], -1: []}
arm_mask = np.zeros(len(co), bool)
side_of = np.zeros(len(co), int)
for zc in np.arange(0.38 * H, 0.80 * H, 0.008 * H):
    sl = np.where(np.abs(co[:, 2] - zc) < 0.004 * H)[0]
    if len(sl) < 20:
        continue
    for sd in (1, -1):
        xs = co[sl, 0] * sd
        idx = sl[xs > 0.02 * H]
        if len(idx) < 10:
            continue
        x = np.sort(co[idx, 0] * sd)
        gaps = np.diff(x)
        g = np.argmax(gaps)
        if gaps[g] > 0.006 * H:
            thr = (x[g] + x[g + 1]) / 2
            arm = idx[co[idx, 0] * sd > thr]
            if len(arm) > 8:
                arm_pts[sd].append((zc, co[arm].mean(0)))
                thr_tab[sd].append((zc, thr))
for sd in (1, -1):
    print("arm slices", sd, len(arm_pts[sd]), arm_pts[sd][0][0] / H if arm_pts[sd] else None, arm_pts[sd][-1][0] / H if arm_pts[sd] else None)

def joints(sd):
    pts = arm_pts[sd]
    zs = np.array([p[0] for p in pts]); cs = np.array([p[1] for p in pts])
    # the arm separates from the torso below the armpit; the shoulder joint is above that
    top = cs[np.argmax(zs)]
    sh = Vector((sd * 0.118 * H if NAME != "mia" else sd * 0.105 * H, top[1] + 0.004 * H, 0.815 * H))
    sh.x = sd * max(abs(sh.x), abs(top[0]) - 0.02 * H)
    # hand tip: lowest arm point
    low = cs[np.argmin(zs)]
    m = (np.abs(co[:, 0] - low[0]) < 0.03 * H) & (np.abs(co[:, 1] - low[1]) < 0.04 * H) & (co[:, 2] > 0.30 * H) & (co[:, 2] < zs.min() + 0.01 * H)
    tip_z = co[m, 2].min() if m.any() else zs.min() - 0.01 * H
    def at(z):
        i = np.argmin(np.abs(zs - z)); return Vector(cs[i])
    wr_z = tip_z + 0.105 * H
    wr = at(wr_z); wr.z = wr_z
    el_z = (sh.z + wr_z) / 2 + 0.01 * H
    el = at(el_z); el.z = el_z
    el.y += 0.012 * H     # elbow sits slightly back
    tip = at(tip_z + 0.02 * H); tip.z = tip_z
    return sh, el, wr, tip

J = {}
for sd, sfx in ((1, "L"), (-1, "R")):
    J[sfx] = joints(sd)
    print(sfx, [tuple(round(c, 3) for c in p) for p in J[sfx]])

# ---- legs: centroid of each side at knee / ankle heights
def leg_c(z, sd):
    m = (np.abs(co[:, 2] - z) < 0.01 * H) & (co[:, 0] * sd > 0.0) & (np.abs(co[:, 0]) < 0.12 * H)
    return Vector(co[m].mean(0)) if m.any() else Vector((sd * 0.05 * H, 0, z))

# ---- armature
arm_d = bpy.data.armatures.new("RIG_" + NAME)
rig = bpy.data.objects.new("RIG_" + NAME, arm_d)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
E = arm_d.edit_bones
def bone(n, hd, tl, par=None, conn=False, roll=0.0):
    b = E.new(n); b.head = hd; b.tail = tl; b.roll = roll
    if par:
        b.parent = E[par]; b.use_connect = conn
    return b
ymid = float(np.median(co[(co[:, 2] > 0.5 * H) & (co[:, 2] < 0.7 * H), 1]))
hip = Vector((0, ymid, 0.52 * H))
bone("root", Vector((0, ymid, 0.47 * H)), hip)
bone("spine05", hip, Vector((0, ymid, 0.60 * H)), "root", True)
bone("spine03", Vector((0, ymid, 0.60 * H)), Vector((0, ymid - 0.005 * H, 0.70 * H)), "spine05", True)
bone("spine01", Vector((0, ymid - 0.005 * H, 0.70 * H)), Vector((0, ymid, 0.815 * H)), "spine03", True)
hc = co[co[:, 2] > 0.88 * H].mean(0)
bone("neck01", Vector((0, ymid + 0.005 * H, 0.83 * H)), Vector((0, hc[1] + 0.005 * H, 0.875 * H)), "spine01")
bone("head", Vector((0, hc[1] + 0.005 * H, 0.875 * H)), Vector((0, hc[1], 0.99 * H)), "neck01", True)
for sfx, sd in (("L", 1), ("R", -1)):
    sh, el, wr, tip = J[sfx]
    bone("clavicle." + sfx, Vector((sd * 0.02 * H, ymid, 0.80 * H)), sh, "spine01")
    mid1 = sh.lerp(el, 0.5); mid2 = el.lerp(wr, 0.5)
    bone("upperarm01." + sfx, sh, mid1, "clavicle." + sfx, True)
    bone("upperarm02." + sfx, mid1, el, "upperarm01." + sfx, True)
    bone("lowerarm01." + sfx, el, mid2, "upperarm02." + sfx, True)
    bone("lowerarm02." + sfx, mid2, wr, "lowerarm01." + sfx, True)
    bone("wrist." + sfx, wr, tip, "lowerarm02." + sfx, True)
    kn = leg_c(0.28 * H, sd); an = leg_c(0.06 * H, sd)
    th = Vector((sd * 0.055 * H, ymid, 0.50 * H))
    kn.y -= 0.01 * H
    bone("upperleg01." + sfx, th, kn, "root")
    bone("lowerleg01." + sfx, kn, Vector((an.x, an.y + 0.01 * H, 0.05 * H)), "upperleg01." + sfx, True)
    bone("foot." + sfx, Vector((an.x, an.y + 0.01 * H, 0.05 * H)), Vector((an.x, an.y - 0.11 * H, 0.012 * H)), "lowerleg01." + sfx, True)
# rolls: recalc so local X is consistent
bpy.ops.armature.select_all(action="SELECT")
bpy.ops.armature.calculate_roll(type="GLOBAL_POS_Y")
bpy.ops.object.mode_set(mode="OBJECT")

# ---- weights
B = {b.name: (np.array(b.head_local[:]), np.array(b.tail_local[:])) for b in arm_d.bones}
def segdist(P, a_, b_):
    ab = b_ - a_; t = np.clip(((P - a_) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(P - (a_ + t[:, None] * ab), axis=1)

# region classification
region = np.full(len(co), "T", dtype=object)
for sd, sfx in ((1, "L"), (-1, "R")):
    sh, el, wr, tip = J[sfx]
    # arm: near the arm chain AND further from the torso centre line than the chain's inner edge
    dch = np.min([segdist(co, B[n][0], B[n][1]) for n in ("upperarm01." + sfx, "upperarm02." + sfx, "lowerarm01." + sfx, "lowerarm02." + sfx, "wrist." + sfx)], axis=0)
    dtor = np.min([segdist(co, B[n][0], B[n][1]) for n in ("spine05", "spine03", "spine01")], axis=0)
    dleg = segdist(co, B["upperleg01." + sfx][0], B["upperleg01." + sfx][1])
    tz = np.array([t[0] for t in thr_tab[sd]]); tv = np.array([t[1] for t in thr_tab[sd]])
    o = np.argsort(tz); tz, tv = tz[o], tv[o]
    armpit = tz.max()
    thr_v = np.interp(co[:, 2], tz, tv)
    below = (co[:, 2] <= armpit) & (co[:, 0] * sd > thr_v) & (co[:, 2] > tz.min() - 0.12 * H) & (dch < 0.09 * H)
    cap = (co[:, 2] > armpit) & (co[:, 2] < sh.z + 0.05 * H) & (co[:, 0] * sd > abs(sh.x) - 0.035 * H) & (dch < dtor)
    isarm = below | cap
    region[isarm] = "A" + sfx
    isleg = (~isarm) & (co[:, 2] < 0.53 * H) & (co[:, 0] * sd >= 0) & (region == "T")
    region[isleg] = "G" + sfx
GROUPS = {
    "T": ["root", "spine05", "spine03", "spine01", "neck01", "head", "clavicle.L", "clavicle.R", "upperleg01.L", "upperleg01.R"],
}
for sfx in ("L", "R"):
    GROUPS["A" + sfx] = ["clavicle." + sfx, "upperarm01." + sfx, "upperarm02." + sfx, "lowerarm01." + sfx, "lowerarm02." + sfx, "wrist." + sfx, "spine01"]
    GROUPS["G" + sfx] = ["root", "spine05", "upperleg01." + sfx, "lowerleg01." + sfx, "foot." + sfx]
for n in arm_d.bones.keys():
    ob.vertex_groups.new(name=n)
W = {n: np.zeros(len(co)) for n in arm_d.bones.keys()}
for reg, names in GROUPS.items():
    m = region == reg
    if not m.any():
        continue
    P = co[m]
    D = np.stack([segdist(P, B[n][0], B[n][1]) for n in names], 1) + 0.004 * H
    w = 1.0 / D ** 6
    # torso: head/neck only above the shoulders, legs only below the hips
    if reg == "T":
        for j, n in enumerate(names):
            if n in ("head", "neck01"):
                w[:, j] *= (P[:, 2] > 0.80 * H)
            if n.startswith("upperleg"):
                w[:, j] *= (P[:, 2] < 0.54 * H) * (np.sign(P[:, 0]) == (1 if n.endswith("L") else -1))
            if n.startswith("clavicle"):
                w[:, j] *= (P[:, 0] * (1 if n.endswith("L") else -1) > 0.03 * H) * 0.5
    if reg[0] == "A":
        j = names.index("spine01"); w[:, j] *= 0.15
    w = w / np.maximum(w.sum(1, keepdims=True), 1e-12)
    idx = np.where(m)[0]
    for j, n in enumerate(names):
        W[n][idx] += w[:, j]
# smooth weights over the mesh a little (2 passes of neighbour averaging)
bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table()
nb = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
bm.free()
names = list(W.keys())
M = np.stack([W[n] for n in names], 1)
for _ in range(3):
    M2 = M.copy()
    for i, ns in enumerate(nb):
        if ns:
            M2[i] = 0.5 * M[i] + 0.5 * M[ns].mean(0)
    M = M2
M /= np.maximum(M.sum(1, keepdims=True), 1e-9)
for j, n in enumerate(names):
    vg = ob.vertex_groups[n]
    col = M[:, j]
    nz = np.where(col > 0.01)[0]
    for i in nz:
        vg.add([int(i)], float(col[i]), "REPLACE")
ob.parent = rig
md = ob.modifiers.new("Armature", "ARMATURE"); md.object = rig
rig.show_in_front = True
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("RIG_DONE", OUT)
