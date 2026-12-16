"""Auto-rig a Tripo cast GLB (textured, unrigged, A/I-pose) for Batch 3 HQ v2.

blender -b --python rig_tripo.py -- in.glb out.blend NAME HEIGHT_M [target_verts=180000]

- faces the character toward -Y, feet on z=0, scaled to HEIGHT_M
- decimates to ~target verts (brief: ~180k)
- finds landmarks from the mesh itself (arm clusters per height slice, leg centres)
- builds a plain humanoid armature (no fingers) and skins it with bone-heat weights,
  falling back to distance weights for any vertex the heat solver leaves empty.
"""
import bpy, bmesh, sys, math
import numpy as np
from mathutils import Vector, Matrix

a = sys.argv[sys.argv.index("--") + 1:]
src, out, NAME, H = a[0], a[1], a[2], float(a[3])
TARGET = int(a[4]) if len(a) > 4 else 180000

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
for o in bpy.data.objects:
    o.select_set(o.type == 'MESH')
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1:
    bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
# drop empties/parents
ob.parent = None
for o in list(bpy.data.objects):
    if o != ob:
        bpy.data.objects.remove(o)
ob.matrix_world = ob.matrix_world.copy()
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def verts():
    n = len(ob.data.vertices)
    co = np.empty(n * 3)
    ob.data.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)


V = verts()
mn, mx = V.min(0), V.max(0)
h0 = mx[2] - mn[2]
# width axis = the wider horizontal extent (arms out) ; face direction = nose side at head height
wide_is_y = (mx[1] - mn[1]) > (mx[0] - mn[0])
rot = Matrix.Identity(4)
c = (mn + mx) / 2
head = V[V[:, 2] > mn[2] + 0.90 * h0]
if wide_is_y:
    # depth along X: front = side where head protrudes most from the head centre
    hc = np.median(head[:, 0])
    front_pos = (head[:, 0].max() - hc) > (hc - head[:, 0].min())
    # rotate so the front points to -Y
    ang = -math.pi / 2 if front_pos else math.pi / 2   # +X -> -Y is -90 deg about Z
    rot = Matrix.Rotation(ang, 4, 'Z')
else:
    hc = np.median(head[:, 1])
    front_pos = (head[:, 1].max() - hc) > (hc - head[:, 1].min())
    if front_pos:
        rot = Matrix.Rotation(math.pi, 4, 'Z')
s = H / h0
ob.data.transform(Matrix.Translation((0, 0, 0)) @ Matrix.Scale(s, 4) @ rot @ Matrix.Translation((-c[0], -c[1], -mn[2])))
ob.data.update()
# facing check by the feet: the foot mass sits in front of the ankle column. Must face -Y.
_V = np.array([v.co[:] for v in ob.data.vertices])
_f = _V[_V[:, 2] < 0.025 * H][:, 1].mean() - _V[(_V[:, 2] > 0.06 * H) & (_V[:, 2] < 0.09 * H)][:, 1].mean()
print("FOOT_FWD_Y", round(float(_f), 4))
if _f > 0:
    ob.data.transform(Matrix.Rotation(math.pi, 4, 'Z'))
    ob.data.update()
    print("ROTATED_180")
del _V

# decimate
n0 = len(ob.data.vertices)
if n0 > TARGET:
    m = ob.modifiers.new("dec", 'DECIMATE')
    m.ratio = TARGET / n0
    m.use_collapse_triangulate = False
    bpy.ops.object.modifier_apply(modifier="dec")
print("VERTS", n0, "->", len(ob.data.vertices))
ob.name = NAME + "_body"
ob.data.name = NAME + "_mesh"
for p in ob.data.polygons:
    p.use_smooth = True

V = verts()
X, Y, Z = V[:, 0], V[:, 1], V[:, 2]


def arm_cluster(z0, z1, side):
    """outermost cluster of vertices in a height slice on one side (x*side > 0): returns centre or None."""
    sel = (Z > z0) & (Z < z1) & (X * side > 0.02 * H)
    xs = np.sort(np.abs(X[sel]))
    if len(xs) < 30:
        return None
    gaps = np.diff(xs)
    i = np.argmax(gaps)
    if gaps[i] < 0.008 * H:   # no gap: arm touches torso, use the outer 30 %
        thr = np.quantile(xs, 0.80)
    else:
        thr = xs[i + 1]
    m = sel & (np.abs(X) >= thr - 1e-6)
    return np.array([np.mean(X[m]), np.mean(Y[m]), (z0 + z1) / 2]), m


# arm landmarks: fixed proportional heights, x/y from the outermost cluster at that height
L = {}
for side, tag in ((1, "L"), (-1, "R")):
    def at(z, w=0.012):
        r = arm_cluster(z - w * H, z + w * H, side)
        return r[0] if r is not None else None
    sh = at(0.79 * H)
    sh = np.array([side * min(abs(sh[0]) * 0.92, 0.13 * H), sh[1], 0.81 * H])
    el = at(0.635 * H)
    wr = at(0.505 * H)
    near = (np.abs(X - wr[0]) < 0.05 * H) & (np.abs(Y - wr[1]) < 0.06 * H) & (Z < wr[2]) & (Z > 0.33 * H) & (X * side > abs(wr[0]) - 0.04 * H)
    dv = (wr - el) / np.linalg.norm(wr - el)
    tip = wr + dv * 0.105 * H
    L[tag] = dict(sh=sh, el=el, wr=wr, tip=np.array(tip))
    def leg(z):
        sel = (Z > z - 0.01 * H) & (Z < z + 0.01 * H) & (X * side > 0.005 * H) & (np.abs(X) < 0.16 * H)
        return np.array([np.mean(X[sel]), np.mean(Y[sel]), z])
    L[tag].update(hip=leg(0.50 * H) * np.array([1, 1, 0]) + np.array([0, 0, 0.515 * H]),
                  knee=leg(0.285 * H), ankle=leg(0.055 * H))
    ft = (Z < 0.03 * H) & (X * side > 0)
    L[tag]["toe"] = np.array([np.mean(X[ft]), np.min(Y[ft]) + 0.03 * H, 0.015 * H])
for k, v in L.items():
    print("LM", k, {kk: tuple(np.round(vv, 3)) for kk, vv in v.items()})

cy = lambda z0, z1: float(np.mean(Y[(Z > z0 * H) & (Z < z1 * H) & (np.abs(X) < 0.08 * H)]))
arm = bpy.data.armatures.new(NAME + "_arm")
rig = bpy.data.objects.new(NAME + "_rig", arm)
bpy.context.scene.collection.objects.link(rig)
rig.show_in_front = True
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
E = arm.edit_bones


def bone(n, h, t, par=None, roll_up=(0, 0, 1)):
    b = E.new(n)
    b.head, b.tail = Vector(h), Vector(t)
    if par:
        b.parent = E[par]
        b.use_connect = (Vector(h) - E[par].tail).length < 1e-4
    b.align_roll(Vector(roll_up))
    return b


pel = (0, cy(0.48, 0.56), 0.53 * H)
bone("root", (0, 0, 0), (0, 0.25 * H, 0))
bone("hips", pel, (0, pel[1], 0.60 * H), "root", (0, -1, 0))
bone("spine", (0, pel[1], 0.60 * H), (0, cy(0.66, 0.70), 0.68 * H), "hips", (0, -1, 0))
bone("chest", (0, cy(0.66, 0.70), 0.68 * H), (0, cy(0.78, 0.82), 0.815 * H), "spine", (0, -1, 0))
bone("neck", (0, cy(0.78, 0.82), 0.815 * H), (0, cy(0.86, 0.88), 0.87 * H), "chest", (0, -1, 0))
bone("head", (0, cy(0.86, 0.88), 0.87 * H), (0, cy(0.86, 0.88), 1.0 * H), "neck", (0, -1, 0))
for tag, sd in (("L", 1), ("R", -1)):
    d = L[tag]
    bone("shoulder." + tag, (sd * 0.02 * H, d["sh"][1], 0.80 * H), tuple(d["sh"]), "chest", (0, -1, 0))
    bone("upperarm." + tag, tuple(d["sh"]), tuple(d["el"]), "shoulder." + tag, (0, 1, 0))
    bone("forearm." + tag, tuple(d["el"]), tuple(d["wr"]), "upperarm." + tag, (0, 1, 0))
    bone("hand." + tag, tuple(d["wr"]), tuple(d["tip"]), "forearm." + tag, (0, 1, 0))
    bone("thigh." + tag, tuple(d["hip"]), tuple(d["knee"]), "hips", (0, -1, 0))
    bone("shin." + tag, tuple(d["knee"]), tuple(d["ankle"]), "thigh." + tag, (0, -1, 0))
    bone("foot." + tag, tuple(d["ankle"]), tuple(d["toe"]), "shin." + tag, (0, 0, 1))
bpy.ops.object.mode_set(mode='OBJECT')

# skin
for o in bpy.data.objects:
    o.select_set(False)
ob.select_set(True)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
prx = ob.copy(); prx.data = ob.data.copy(); prx.name = "proxy"
bpy.context.scene.collection.objects.link(prx)
for o in bpy.data.objects: o.select_set(False)
bpy.context.view_layer.objects.active = prx; prx.select_set(True)
m = prx.modifiers.new("vx", 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = 0.009
bpy.ops.object.modifier_apply(modifier="vx")
m = prx.modifiers.new("dc", 'DECIMATE'); m.ratio = min(1.0, 40000 / len(prx.data.vertices))
bpy.ops.object.modifier_apply(modifier="dc")
print("PROXY", len(prx.data.vertices))
prx.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
print("PROXY_GROUPS", len(prx.vertex_groups), sum(1 for v in prx.data.vertices if v.groups))
for o in bpy.data.objects: o.select_set(False)
ob.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_NAME')
for g in prx.vertex_groups:
    if g.name not in ob.vertex_groups: ob.vertex_groups.new(name=g.name)
dt = ob.modifiers.new("dt", 'DATA_TRANSFER'); dt.object = prx
dt.use_vert_data = True; dt.data_types_verts = {'VGROUP_WEIGHTS'}; dt.vert_mapping = 'POLYINTERP_NEAREST'
dt.layers_vgroup_select_src = 'ALL'; dt.layers_vgroup_select_dst = 'NAME'
bpy.context.view_layer.objects.active = ob
bpy.ops.object.modifier_move_to_index(modifier="dt", index=0)
bpy.ops.object.modifier_apply(modifier="dt")
bpy.data.objects.remove(prx)

# empty-weight fallback: nearest bone segment
vg_names = [g.name for g in ob.vertex_groups]
W = np.zeros((len(ob.data.vertices), len(vg_names)))
for v in ob.data.vertices:
    for g in v.groups:
        W[v.index, g.group] = g.weight
empty = np.where(W.sum(1) < 1e-3)[0]
print("EMPTY_WEIGHT_VERTS", len(empty), "of", len(W))
if len(empty):
    segs = []
    for b in arm.bones:
        if b.name == "root":
            continue
        segs.append((b.name, np.array(b.head_local), np.array(b.tail_local)))
    P = V[empty]
    best = np.full(len(P), 1e9)
    bi = np.zeros(len(P), int)
    for j, (n, h, t) in enumerate(segs):
        d = t - h
        u = np.clip(((P - h) @ d) / (d @ d), 0, 1)
        dist = np.linalg.norm(P - (h + u[:, None] * d), axis=1)
        m = dist < best
        best[m] = dist[m]
        bi[m] = j
    for j, (n, h, t) in enumerate(segs):
        idx = empty[bi == j].tolist()
        if idx:
            g = ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)
            g.add(idx, 1.0, 'REPLACE')
rig["tripo_landmarks"] = str({k: {kk: [float(x) for x in vv] for kk, vv in v.items()} for k, v in L.items()})
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("RIG_SAVED", out)
