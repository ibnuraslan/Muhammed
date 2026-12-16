"""Tripo cast GLB -> decimated, scaled, rigged character .blend (armature with IK hands/feet).
blender -b --python char_rig.py -- in.glb out.blend height_m NAME
The GLB faces +X with Z up; we turn it to face -Y (Blender convention, .L bones on +X).
Landmarks are measured from horizontal slices of the mesh (arms hang apart from the body in the cast pose).
"""
import bpy, sys, numpy as np, mathutils, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
src, out, H, NAME = a[0], a[1], float(a[2]), a[3]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
ob = [o for o in bpy.data.objects if o.type == 'MESH'][0]
for o in list(bpy.data.objects):
    if o is not ob:
        bpy.data.objects.remove(o)
ob.name = NAME + "_body"
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
n = len(ob.data.vertices)
m = ob.modifiers.new("dec", "DECIMATE"); m.ratio = min(1.0, 70000 / n)
bpy.ops.object.modifier_apply(modifier="dec")
# scale + face -Y: rotate -90 deg about Z (+X -> -Y)
co = np.zeros(len(ob.data.vertices) * 3); ob.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
z0, z1 = co[:, 2].min(), co[:, 2].max(); s = H / (z1 - z0)
ob.rotation_mode = "XYZ"; ob.scale = (s, s, s); ob.rotation_euler = (0, 0, -math.pi / 2); ob.location = (0, 0, -z0 * s)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
co = np.zeros(len(ob.data.vertices) * 3); ob.data.vertices.foreach_get('co', co); v = co.reshape(-1, 3)
cx = (v[:, 0].min() + v[:, 0].max()) / 2; v[:, 0] -= cx
cyy = np.median(v[:, 1]); v[:, 1] -= cyy
ob.data.vertices.foreach_set('co', v.ravel()); ob.data.update()
X, Y, Z = v[:, 0], v[:, 1], v[:, 2]
np.save(out + '.npy', v)

def sl(f, w=0.012):
    return v[np.abs(Z - f * H) < w * H]

def arm_cluster(f, side):
    s_ = sl(f); s_ = s_[(s_[:, 0] * side) > 0]
    if len(s_) < 20: return None
    ax = np.sort(np.abs(s_[:, 0])); g = np.diff(ax); i = int(np.argmax(g))
    if g[i] < 0.008 * H: return None
    thr = (ax[i] + ax[i + 1]) / 2
    c = s_[np.abs(s_[:, 0]) > thr]
    return c

L = {}
for side, sfx in ((1, ".L"), (-1, ".R")):
    pts = []
    for f in np.arange(0.44, 0.72, 0.02):
        c = arm_cluster(f, side)
        if c is not None and len(c) > 15:
            pts.append(c.mean(0))
    pts = np.array(pts)
    armv = v[(X * side > np.abs(pts[:, 0]).min() * 0.85) & (Z < pts[:, 2].max()) & (Z > 0.3 * H)]
    tip = armv[np.argmin(armv[:, 2])]
    # line fit of arm centre (x,y as functions of z)
    A = np.vstack([pts[:, 2], np.ones(len(pts))]).T
    kx = np.linalg.lstsq(A, pts[:, 0], rcond=None)[0]; ky = np.linalg.lstsq(A, pts[:, 1], rcond=None)[0]
    at = lambda z: Vector((kx[0] * z + kx[1], ky[0] * z + ky[1], z))
    sh_z = 0.815 * H
    torso = sl(0.80); half = np.percentile(np.abs(torso[:, 0]), 97)
    sh = Vector((side * (half - 0.03 * H), np.median(torso[:, 1]), sh_z))
    wrist_z = tip[2] + 0.105 * H
    wr = at(wrist_z)
    el = at(0.625 * H); el.y += 0.015 * H  # elbow slightly back so IK bends naturally
    L["shoulder" + sfx] = sh; L["elbow" + sfx] = el; L["wrist" + sfx] = wr
    L["tip" + sfx] = Vector(tip.tolist())
    # legs
    def leg(f):
        s_ = sl(f); s_ = s_[(s_[:, 0] * side) > 0.005 * H]
        return s_.mean(0) if len(s_) else None
    kn = leg(0.285); an = leg(0.055); hp = leg(0.42)
    L["hip" + sfx] = Vector((kn[0] * 0.8, np.median(sl(0.5)[:, 1]), 0.50 * H))
    L["knee" + sfx] = Vector((kn[0], kn[1] - 0.01 * H, 0.285 * H))
    L["ankle" + sfx] = Vector((an[0], an[1] + 0.012 * H, 0.055 * H))
    ft = v[(X * side > 0.005 * H) & (Z < 0.04 * H)]
    L["toe" + sfx] = Vector((an[0], ft[:, 1].min() + 0.03 * H, 0.02 * H))
    L["heel" + sfx] = Vector((an[0], ft[:, 1].max(), 0.0))
mid = lambda f: Vector((0, float(np.median(sl(f)[:, 1])), f * H))
print("LANDMARKS", {k: tuple(round(x, 3) for x in p) for k, p in L.items()})

arm = bpy.data.armatures.new(NAME + "_rig"); rig = bpy.data.objects.new(NAME + "_rig", arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
E = arm.edit_bones
def B(name, h, t, parent=None, conn=False, roll=0.0):
    b = E.new(name); b.head = h; b.tail = t; b.roll = roll
    if parent: b.parent = E[parent]; b.use_connect = conn
    return b
B("root", Vector((0, 0, 0)), Vector((0, 0.3 * H, 0)))
B("hips", mid(0.50), mid(0.585), "root")
B("spine", mid(0.585), mid(0.68), "hips", True)
B("chest", mid(0.68), mid(0.80), "spine", True)
B("neck", mid(0.835), mid(0.875), "chest")
B("head", mid(0.875), mid(1.0), "neck", True)
for sfx in (".L", ".R"):
    sh, el, wr, tp = L["shoulder" + sfx], L["elbow" + sfx], L["wrist" + sfx], L["tip" + sfx]
    B("clavicle" + sfx, mid(0.80) + Vector((0, 0, 0.01 * H)), sh, "chest")
    B("upper_arm" + sfx, sh, el, "clavicle" + sfx, True)
    B("forearm" + sfx, el, wr, "upper_arm" + sfx, True)
    B("hand" + sfx, wr, tp + Vector((0, 0, 0.01 * H)), "forearm" + sfx, True)
    B("thigh" + sfx, L["hip" + sfx], L["knee" + sfx], "hips")
    B("shin" + sfx, L["knee" + sfx], L["ankle" + sfx], "thigh" + sfx, True)
    B("foot" + sfx, L["ankle" + sfx], L["toe" + sfx], "shin" + sfx, True)
    # IK controls (no deform)
    t = B("IK_hand" + sfx, wr, wr + Vector((0, 0, 0.08 * H)), "root"); t.use_deform = False
    p = B("pole_arm" + sfx, el + Vector((0, 0.35 * H, 0)), el + Vector((0, 0.4 * H, 0)), "root"); p.use_deform = False
    t = B("IK_foot" + sfx, L["ankle" + sfx], L["ankle" + sfx] + Vector((0, -0.08 * H, 0)), "root"); t.use_deform = False
    p = B("pole_leg" + sfx, L["knee" + sfx] + Vector((0, -0.4 * H, 0)), L["knee" + sfx] + Vector((0, -0.45 * H, 0)), "root"); p.use_deform = False
# recalc rolls so local X = world X (side axis) for every bone
for b in E:
    b.align_roll(Vector((0, -1, 0)) if abs(b.vector.normalized().z) > 0.5 else Vector((0, 0, 1)))
bpy.ops.object.mode_set(mode='POSE')
P = rig.pose.bones
for sfx in (".L", ".R"):
    c = P["forearm" + sfx].constraints.new('IK'); c.target = rig; c.subtarget = "IK_hand" + sfx
    c.pole_target = rig; c.pole_subtarget = "pole_arm" + sfx; c.chain_count = 2; c.pole_angle = -math.pi / 2
    c = P["shin" + sfx].constraints.new('IK'); c.target = rig; c.subtarget = "IK_foot" + sfx
    c.pole_target = rig; c.pole_subtarget = "pole_leg" + sfx; c.chain_count = 2; c.pole_angle = -math.pi / 2
    c = P["hand" + sfx].constraints.new('COPY_ROTATION'); c.target = rig; c.subtarget = "IK_hand" + sfx; c.influence = 0.0
    c = P["foot" + sfx].constraints.new('COPY_ROTATION'); c.target = rig; c.subtarget = "IK_foot" + sfx; c.influence = 0.0
    P["shin" + sfx].lock_ik_y = False
bpy.ops.object.mode_set(mode='OBJECT')
# skin
bpy.ops.object.select_all(action='DESELECT')
ob.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
for b in arm.bones:
    if b.name.startswith(("IK_", "pole_", "root")): b.use_deform = False
ob.parent = rig
mod = ob.modifiers.new("Armature", 'ARMATURE'); mod.object = rig
deform = [b for b in arm.bones if b.use_deform]
segs = np.array([[list(b.head_local), list(b.tail_local)] for b in deform])
A0 = segs[:, 0][None]; D = (segs[:, 1] - segs[:, 0])[None]
t = np.clip(((v[:, None, :] - A0) * D).sum(-1) / (D * D).sum(-1), 0, 1)
d = np.linalg.norm(v[:, None, :] - (A0 + t[..., None] * D), axis=-1)
# side gating: .L bones only for x > -1cm, .R only for x < 1cm (legs/arms never cross the midline)
names = [b.name for b in deform]
for j, nm in enumerate(names):
    if nm.endswith(".L"): d[v[:, 0] < -0.01, j] = 9
    if nm.endswith(".R"): d[v[:, 0] > 0.01, j] = 9
nrm = np.zeros(len(v) * 3); ob.data.vertices.foreach_get('normal', nrm); nrm = nrm.reshape(-1, 3)
armb = [j for j, nm in enumerate(names) if nm.split(".")[0] in ("upper_arm", "forearm", "hand")]
RAD = {"upper_arm": 0.05 * H, "forearm": 0.045 * H, "hand": 0.07 * H}
inarm = np.zeros(len(v), bool); core = np.zeros(len(v), bool)
for j in armb:
    cp = A0[0, j] + t[:, j, None] * D[0, j]
    r = v - cp; rn = np.linalg.norm(r, axis=1) + 1e-9
    face_ok = (nrm * r).sum(1) / rn > -0.1
    R = RAD[names[j].split(".")[0]]
    # upper arm / forearm never take chest or back vertices (inside the shoulder width, above the elbow)
    sd = 1 if names[j].endswith(".L") else -1
    torso_ok = ~((Z > L["elbow" + names[j][-2:]].z) & (X * sd < abs(L["shoulder" + names[j][-2:]].x) * 0.85))
    inarm |= (rn < R) & face_ok & torso_ok
    core |= rn < 0.45 * R
# hands hang against the thighs: split the contact by the thigh's outer surface + normals
for side, sfx in ((1, ".L"), (-1, ".R")):
    tz = L["tip" + sfx].z
    sl_ = (Z > tz - 0.05 * H) & (Z < tz - 0.012 * H) & (X * side > 0)
    if sl_.sum() < 10: continue
    to = np.percentile(X[sl_] * side, 99.5)
    zone = (X * side > 0) & (Z < L["wrist" + sfx].z + 0.03 * H) & (Z > tz - 0.02 * H)
    ax = X * side
    inner = zone & (ax < to - 0.012)
    band_ = zone & (ax >= to - 0.012) & (ax < to + 0.012)
    inarm[inner] = False
    inarm[band_] = nrm[band_, 0] * side < -0.2
    print("THIGH SPLIT", sfx, round(float(to), 3), int(inner.sum()), int(band_.sum()))
np.save(out + '.inarm.npy', inarm)
print('INARM', inarm.sum(), core.sum())
import bmesh
bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
kill = []
for f in bm.faces:
    ids = [vv.index for vv in f.verts]; mk = inarm[ids]
    if mk.any() and not mk.all():
        if min(vv.co.z for vv in f.verts) < L['shoulder.L'].z - 0.09 * H: kill.append(f)
bmesh.ops.delete(bm, geom=kill, context='FACES_ONLY')
bnd = [e for e in bm.edges if e.is_boundary]
res = bmesh.ops.holes_fill(bm, edges=bnd, sides=0)
fill = list(res["faces"])
tri = bmesh.ops.triangulate(bm, faces=fill)
fill = set(tri["faces"])
uvl_ = bm.loops.layers.uv.active
for f in fill:
    f.smooth = True
    for l in f.loops:
        src_ = next((ol for ol in l.vert.link_loops if ol.face not in fill), None)
        if src_ is not None: l[uvl_].uv = src_[uvl_].uv.copy()
print("HOLES FILLED", len(fill))
bm.to_mesh(ob.data); bm.free(); ob.data.update()
print("WEB FACES CUT", len(kill))
for j in armb: d[~inarm, j] = 9
for j, nm in enumerate(names):
    if j not in armb: d[inarm & ((Z < L['shoulder.L'].z - 0.07 * H) | core), j] = 9
dmin = d.min(1, keepdims=True)
W = np.exp(-(d - dmin) / (0.012 * H)); W[d - dmin > 0.06 * H] = 0
W /= W.sum(1, keepdims=True)
# Laplacian smoothing over mesh edges
ed = np.array(sorted({k for p in ob.data.polygons for k in p.edge_keys}), dtype=np.int64)
deg = np.bincount(ed.ravel(), minlength=len(v)).astype(float)[:, None] + 1e-9
for it in range(12):
    acc = np.zeros_like(W); np.add.at(acc, ed[:, 0], W[ed[:, 1]]); np.add.at(acc, ed[:, 1], W[ed[:, 0]])
    W = 0.5 * W + 0.5 * acc / deg
W /= W.sum(1, keepdims=True)
for j, nm in enumerate(names):
    g = ob.vertex_groups.new(name=nm)
    idx = np.nonzero(W[:, j] > 0.01)[0]
    for i in idx: g.add([int(i)], float(W[i, j]), 'REPLACE')
rig["H"] = H
for k, p in L.items(): rig["lm_" + k] = list(p)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("SAVED", out)
