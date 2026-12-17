"""Stage 2: skeleton + skinning for a cast base mesh.

blender -b <name>_base.blend --python build_rig.py -- joints.json joints_handlabels.npz out.blend

- Deform skeleton (Mixamo-style hierarchy, Blender .L/.R names; see README for the Mixamo name map):
  root > Hips > Spine > Spine1 > Spine2 > Neck > Head, Shoulder > Arm > ForeArm > ForeArmTwist(child) > Hand >
  Thumb1-3 / Index1-3 / Middle1-3 / Ring1-3 / Pinky1-3, UpLeg > Leg > Foot > Toe.
- Control bones (no deform): root, IK_Foot.L/R, Pole_Knee.L/R, IK_Hand.L/R, Pole_Elbow.L/R. IK constraints are
  on Leg and ForeArm with influence 0 by default (FK/mocap first, then key the influence for foot lock or reach).
- Rolls: every bone's local X is its main bend axis (spine and legs bend forward about X; fingers curl about X).
- Weights: bone heat on the whole body, then hands are re-weighted from the geodesic finger labels
  (each finger's vertices only follow that finger, so neighbouring fingers never drag each other),
  wrists get a soft ForeArm/ForeArmTwist/Hand blend, head and hair are locked to Head/Neck.
"""
import json
import sys
import time

import bpy
import numpy as np
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
jfile, labfile, out = a[0], a[1], a[2]
JS = json.load(open(jfile))
J = {k: Vector(v) for k, v in JS["joints"].items()}
H = JS["H"]
lab = np.load(labfile)
mesh = next(o for o in bpy.data.objects if o.type == "MESH")
name = mesh.name.replace("_mesh", "")

arm_data = bpy.data.armatures.new(f"{name}_rig")
rig = bpy.data.objects.new(f"{name}_rig", arm_data)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.show_in_front = True
arm_data.display_type = "STICK"
bpy.ops.object.mode_set(mode="EDIT")
eb = arm_data.edit_bones
FWD = Vector((0, -1, 0))


def bone(nm, head, tail, parent=None, roll_z=None, deform=True, connect=False):
    b = eb.new(nm)
    b.head, b.tail = Vector(head), Vector(tail)
    if roll_z is not None:
        b.align_roll(Vector(roll_z))
    if parent:
        b.parent = eb[parent]
        b.use_connect = connect
    b.use_deform = deform
    return b


bone("root", (0, 0, 0), (0, 0.3, 0), deform=False, roll_z=(0, 0, 1))
bone("Hips", J["Hips"], J["Spine"], "root", FWD)
bone("Spine", J["Spine"], J["Spine1"], "Hips", FWD, connect=True)
bone("Spine1", J["Spine1"], J["Spine2"], "Spine", FWD, connect=True)
bone("Spine2", J["Spine2"], J["Neck"], "Spine1", FWD, connect=True)
bone("Neck", J["Neck"], J["Head"], "Spine2", FWD, connect=True)
bone("Head", J["Head"], J["HeadTop"], "Neck", FWD, connect=True)
for s, sg in (("L", 1), ("R", -1)):
    pn = Vector(J[f"PalmNormal.{s}"])
    back = -pn
    bone(f"Shoulder.{s}", J[f"Shoulder.{s}"], J[f"Arm.{s}"], "Spine2", FWD)
    bone(f"Arm.{s}", J[f"Arm.{s}"], J[f"ForeArm.{s}"], f"Shoulder.{s}", FWD, connect=True)
    # elbow bends about local X: Z = forward-ish perpendicular
    bone(f"ForeArm.{s}", J[f"ForeArm.{s}"], J[f"Hand.{s}"], f"Arm.{s}", FWD, connect=True)
    fa = J[f"Hand.{s}"] - J[f"ForeArm.{s}"]
    bone(f"ForeArmTwist.{s}", J[f"ForeArm.{s}"] + 0.5 * fa, J[f"Hand.{s}"], f"ForeArm.{s}", back)
    hand_tail = J[f"Middle1.{s}"]
    bone(f"Hand.{s}", J[f"Hand.{s}"], hand_tail, f"ForeArm.{s}", back, connect=True)
    for f in ("Thumb", "Index", "Middle", "Ring", "Pinky"):
        pts = [J[f"{f}1.{s}"], J[f"{f}2.{s}"], J[f"{f}3.{s}"], J[f"{f}End.{s}"]]
        par = f"Hand.{s}"
        for i in range(3):
            # curl axis = local X: put local Z on the back of the hand (thumb: away from the palm centre)
            rz = back
            if f == "Thumb":
                palm_c = 0.5 * (J[f"Hand.{s}"] + J[f"Middle1.{s}"])
                rz = (pts[i] - palm_c).normalized().cross(pts[i + 1] - pts[i]).cross(pts[i + 1] - pts[i])
                rz = -rz if rz.dot(back) < 0 else rz
            bone(f"{f}{i + 1}.{s}", pts[i], pts[i + 1], par, rz, connect=(i > 0))
            par = f"{f}{i + 1}.{s}"
    bone(f"UpLeg.{s}", J[f"UpLeg.{s}"], J[f"Leg.{s}"], "Hips", FWD)
    bone(f"Leg.{s}", J[f"Leg.{s}"], J[f"Foot.{s}"], f"UpLeg.{s}", FWD, connect=True)
    bone(f"Foot.{s}", J[f"Foot.{s}"], J[f"Toe.{s}"], f"Leg.{s}", (0, 0, 1))
    bone(f"Toe.{s}", J[f"Toe.{s}"], J[f"ToeEnd.{s}"], f"Foot.{s}", (0, 0, 1), connect=True)
    # controls
    ft = J[f"Foot.{s}"]
    bone(f"IK_Foot.{s}", ft, ft + Vector((0, -0.12, 0)), "root", (0, 0, 1), deform=False)
    kn = J[f"Leg.{s}"]
    bone(f"Pole_Knee.{s}", kn + Vector((0, -0.5, 0)), kn + Vector((0, -0.55, 0)), "root", (0, 0, 1), deform=False)
    wr = J[f"Hand.{s}"]
    bone(f"IK_Hand.{s}", wr, wr + (J[f"Middle1.{s}"] - wr), "root", back, deform=False)
    el = J[f"ForeArm.{s}"]
    bone(f"Pole_Elbow.{s}", el + Vector((0, 0.45, 0)), el + Vector((0, 0.5, 0)), "root", (0, 0, 1), deform=False)
bpy.ops.object.mode_set(mode="POSE")
pb = rig.pose.bones
for s in ("L", "R"):
    c = pb[f"Leg.{s}"].constraints.new("IK")
    c.name = "IK_leg"
    c.target, c.subtarget = rig, f"IK_Foot.{s}"
    c.pole_target, c.pole_subtarget = rig, f"Pole_Knee.{s}"
    c.pole_angle = -np.pi / 2
    c.chain_count = 2
    c.influence = 0.0
    c = pb[f"ForeArm.{s}"].constraints.new("IK")
    c.name = "IK_arm"
    c.target, c.subtarget = rig, f"IK_Hand.{s}"
    c.pole_target, c.pole_subtarget = rig, f"Pole_Elbow.{s}"
    c.pole_angle = -np.pi / 2
    c.chain_count = 2
    c.influence = 0.0
    # forearm twist follows half the hand's twist about the forearm axis
    c = pb[f"ForeArmTwist.{s}"].constraints.new("COPY_ROTATION")
    c.target, c.subtarget = rig, f"Hand.{s}"
    c.use_x = c.use_z = False
    c.target_space = c.owner_space = "LOCAL"
    c.influence = 0.5
    # finger limits: curl = NEGATIVE local X (0..-105 deg), small spread
    for f in ("Index", "Middle", "Ring", "Pinky"):
        for i in (1, 2, 3):
            b = pb[f"{f}{i}.{s}"]
            lc = b.constraints.new("LIMIT_ROTATION")
            lc.owner_space = "LOCAL"
            lc.use_limit_x = lc.use_limit_y = lc.use_limit_z = True
            lc.min_x, lc.max_x = np.radians(-105), np.radians(15)
            lc.min_y = lc.max_y = 0.0
            lc.min_z, lc.max_z = (np.radians(-14), np.radians(14)) if i == 1 else (0.0, 0.0)
for b in pb:
    b.rotation_mode = "QUATERNION"
bpy.ops.object.mode_set(mode="OBJECT")

# every face key rests at 0 (neutral)
if mesh.data.shape_keys:
    for kb in mesh.data.shape_keys.key_blocks[1:]:
        kb.value = 0.0

# ------------------------------------------------------------------ skinning
# bone heat on a watertight voxel proxy (Tripo meshes are not manifold, heat fails on them), then transfer
t0 = time.time()
proxy = mesh.copy()
proxy.data = mesh.data.copy()
proxy.name = "_heat_proxy"
bpy.context.scene.collection.objects.link(proxy)
proxy.parent = None
proxy.matrix_world = mesh.matrix_world
for m in list(proxy.modifiers):
    proxy.modifiers.remove(m)
if proxy.data.shape_keys:
    proxy.shape_key_clear()
proxy.vertex_groups.clear()
proxy.data.remesh_voxel_size = 0.007
proxy.data.use_remesh_preserve_volume = True
with bpy.context.temp_override(object=proxy, active_object=proxy):
    bpy.ops.object.voxel_remesh()
# (no decimation: a decimated proxy makes the heat solver fail)
print("proxy faces", len(proxy.data.polygons))
bpy.ops.object.select_all(action="DESELECT")
proxy.select_set(True)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type="ARMATURE_AUTO")
print("HEAT on proxy %.0fs, groups %d" % (time.time() - t0, len(proxy.vertex_groups)))
# transfer to the real mesh
dt = mesh.modifiers.new("dt", "DATA_TRANSFER")
dt.object = proxy
dt.use_vert_data = True
dt.data_types_verts = {"VGROUP_WEIGHTS"}
dt.vert_mapping = "POLYINTERP_NEAREST"
dt.layers_vgroup_select_src = "ALL"
dt.layers_vgroup_select_dst = "NAME"
for nm in [b.name for b in arm_data.bones if b.use_deform]:
    mesh.vertex_groups.new(name=nm)
bpy.context.view_layer.objects.active = mesh
with bpy.context.temp_override(object=mesh, active_object=mesh):
    bpy.ops.object.datalayout_transfer(modifier="dt")
    # shape keys block applying modifiers: transfer through a temporary copy without keys
mesh_nokeys = mesh.data.copy()
tmp = bpy.data.objects.new("_tmp", mesh_nokeys)
bpy.context.scene.collection.objects.link(tmp)
if mesh_nokeys.shape_keys:
    tmp.shape_key_clear()
for g in mesh.vertex_groups:
    if g.name not in tmp.vertex_groups:
        tmp.vertex_groups.new(name=g.name)
dt2 = tmp.modifiers.new("dt", "DATA_TRANSFER")
dt2.object = proxy
dt2.use_vert_data = True
dt2.data_types_verts = {"VGROUP_WEIGHTS"}
dt2.vert_mapping = "POLYINTERP_NEAREST"
dt2.layers_vgroup_select_src = "ALL"
dt2.layers_vgroup_select_dst = "NAME"
with bpy.context.temp_override(object=tmp, active_object=tmp):
    bpy.ops.object.modifier_apply(modifier="dt")
mesh.modifiers.remove(dt)
print("transfer done %.0fs" % (time.time() - t0))
me = mesh.data
n = len(me.vertices)
co = np.empty(n * 3, np.float32)
me.vertices.foreach_get("co", co)
co = co.reshape(-1, 3).astype(np.float64)
deform = [b.name for b in arm_data.bones if b.use_deform]
VG = {nm: (mesh.vertex_groups.get(nm) or mesh.vertex_groups.new(name=nm)) for nm in deform}
W = np.zeros((n, len(deform)))
col = {nm: i for i, nm in enumerate(deform)}
for g in mesh.vertex_groups:
    if g.name not in col:
        continue
for v in tmp.data.vertices:
    for ge in v.groups:
        gname = tmp.vertex_groups[ge.group].name
        if gname in col:
            W[v.index, col[gname]] = ge.weight
print("weights read; unweighted verts:", int((W.sum(1) < 1e-6).sum()))


def seg_dist(p, a_, b_):
    ab = b_ - a_
    t = np.clip(((p - a_) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(p - (a_ + t[:, None] * ab), axis=1), t


def vec(nm):
    return np.array(J[nm])


# unweighted (heat failure) -> nearest bone segment
bad = np.nonzero(W.sum(1) < 1e-6)[0]
if len(bad):
    segs = [(nm, np.array(arm_data.bones[nm].head_local), np.array(arm_data.bones[nm].tail_local)) for nm in deform]
    D = np.stack([seg_dist(co[bad], h, t)[0] for _, h, t in segs], 1)
    W[bad] = 0
    W[bad, D.argmin(1)] = 1.0

# arms vs torso/legs: below the armpit, a vertex outside the slice gap is arm, inside is body
arm_bones = lambda s_: [b for b in deform if b.endswith("." + s_) and not b.startswith(("UpLeg", "Leg", "Foot", "Toe", "Shoulder"))]
body_bones_low = [b for b in deform if b.startswith(("Hips", "Spine", "UpLeg", "Leg", "Foot", "Toe"))]
for s_, sg in (("L", 1), ("R", -1)):
    ac = np.array(JS["armcut"][s_])
    o_ = np.argsort(ac[:, 0])
    zc, cc = ac[o_, 0], ac[o_, 1]
    zin = (co[:, 2] < zc.max() - 0.015) & (co[:, 2] > zc.min())
    cut = np.interp(co[:, 2], zc, cc)
    def segd(names):
        return np.min(np.stack([seg_dist(co, np.array(arm_data.bones[nm].head_local),
                                         np.array(arm_data.bones[nm].tail_local))[0] for nm in names], 1), 1)
    d_arm = segd([f"Arm.{s_}", f"ForeArm.{s_}", f"Hand.{s_}", f"Middle1.{s_}", f"Thumb1.{s_}"])
    d_body = segd(["Hips", "Spine", "Spine1", f"UpLeg.{s_}", f"Leg.{s_}"])
    # outside the slice gap AND closer to the arm bones than to the trunk/leg bones (a flared shirt hem
    # sits outside the gap but belongs to the body)
    is_arm = zin & (co[:, 0] * sg > cut + 0.002) & (d_arm < 0.8 * d_body)
    is_body = zin & ~is_arm & (co[:, 0] * sg > -0.05)
    ab = [col[b] for b in arm_bones(s_)]
    bb = [col[b] for b in body_bones_low]
    Wa = W[is_body]
    Wa[:, ab] = 0
    W[is_body] = Wa
    low_arm = is_arm & (co[:, 2] < zc.max() - 0.06)
    Wb = W[low_arm]
    Wb[:, bb] = 0
    W[low_arm] = Wb
    # anything left empty (e.g. thigh skin the fused proxy gave only to the hand): copy the nearest valid
    # vertex of the same class
    from mathutils import kdtree
    for cls in (is_body, is_arm):
        empty = np.nonzero(cls & (W.sum(1) < 1e-6))[0]
        good = np.nonzero(cls & (W.sum(1) > 1e-6))[0]
        if not len(empty) or not len(good):
            continue
        kd = kdtree.KDTree(len(good))
        for i_, gi in enumerate(good):
            kd.insert(co[gi], i_)
        kd.balance()
        for ei in empty:
            _, i_, _ = kd.find(co[ei])
            W[ei] = W[good[i_]]
        print(s_, "filled", len(empty))
    print(s_, "arm verts", int(is_arm.sum()), "body verts cleaned", int(is_body.sum()))

# head + hair: only Head/Neck above the neck pivot
neckz = J["Head"].z
hm = co[:, 2] > neckz + 0.02
W[hm] = 0
W[hm, col["Head"]] = 1.0
band = (co[:, 2] > neckz - 0.03) & (co[:, 2] <= neckz + 0.02) & (np.abs(co[:, 0]) < 0.09)
tb = np.clip((co[band, 2] - (neckz - 0.03)) / 0.05, 0, 1)
tb = tb * tb * (3 - 2 * tb)
Wb = W[band] * (1 - tb)[:, None]
Wb[:, col["Head"]] += tb
W[band] = Wb

# hands: distance to each bone axis (capsules). Each hand vertex takes the 2-3 nearest hand/finger bones with
# inverse-distance^6 weights, so a finger skin vertex only follows its own finger (neighbours are 2x further),
# crevices between touching fingers split evenly, and the web/palm follows the palm "bones" (wrist->knuckles).
for s in ("L", "R"):
    hv = lab[f"{s}_verts"]
    wr = vec(f"Hand.{s}")
    el = vec(f"ForeArm.{s}")
    d = (wr - el) / np.linalg.norm(wr - el)
    p = co[hv]
    t = (p - wr) @ d
    segs_ = []
    for f in ("Thumb", "Index", "Middle", "Ring", "Pinky"):
        pts = [vec(f"{f}{i}.{s}") for i in (1, 2, 3)] + [vec(f"{f}End.{s}")]
        for i in range(3):
            # shorten each segment slightly at both ends so joints blend between neighbours
            segs_.append((f"{f}{i + 1}.{s}", pts[i], pts[i + 1]))
        if f != "Thumb":
            segs_.append((f"Hand.{s}", wr, pts[0]))      # palm ray to this knuckle
    segs_.append((f"Hand.{s}", wr, vec(f"Thumb1.{s}")))
    D = np.stack([seg_dist(p, a_, b_)[0] for _, a_, b_ in segs_], 1)
    dmin = D.min(1, keepdims=True)
    inf = np.where(D < dmin * 1.6 + 0.002, (np.maximum(D, 1e-4)) ** -6, 0.0)
    newW = np.zeros((len(hv), len(deform)))
    for j, (nm, _, _) in enumerate(segs_):
        newW[:, col[nm]] += inf[:, j]
    newW /= newW.sum(1, keepdims=True)
    # wrist: hand blends into the forearm/twist behind the wrist
    s_w = np.clip((t + 0.025) / 0.04, 0, 1)
    s_w = s_w * s_w * (3 - 2 * s_w)
    arm_part = np.zeros_like(newW)
    arm_part[:, col[f"ForeArmTwist.{s}"]] = 0.7
    arm_part[:, col[f"ForeArm.{s}"]] = 0.3
    newW = s_w[:, None] * newW + (1 - s_w)[:, None] * arm_part
    zone = t > -0.045
    blend = np.clip((t + 0.045) / 0.02, 0, 1)[:, None]
    W[hv[zone]] = (1 - blend[zone]) * W[hv[zone]] + blend[zone] * newW[zone]

# normalise, limit 4 influences, write back
W[W < 0.01] = 0
top4 = np.argsort(-W, 1)[:, 4:]
np.put_along_axis(W, top4, 0, 1)
W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
for g in list(mesh.vertex_groups):
    mesh.vertex_groups.remove(g)
for nm in deform:
    g = mesh.vertex_groups.new(name=nm)
    idx = np.nonzero(W[:, col[nm]] > 0)[0]
    for v_, w_ in zip(idx.tolist(), W[idx, col[nm]].tolist()):
        g.add([v_], w_, "REPLACE")
print("weights written")
bpy.data.objects.remove(tmp)
bpy.data.objects.remove(proxy)
mesh.parent = rig
if not any(m.type == "ARMATURE" for m in mesh.modifiers):
    am = mesh.modifiers.new("Armature", "ARMATURE")
    am.object = rig
for m in mesh.modifiers:
    if m.type == "ARMATURE":
        m.object = rig
        m.use_deform_preserve_volume = True
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("saved", out)
