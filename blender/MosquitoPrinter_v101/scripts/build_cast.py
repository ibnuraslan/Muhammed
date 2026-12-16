"""C26 cast: Mia Chen (at the microscope) and Adam Shah (watching the printer).

cast(collection_name="CAST") -> dict, called inside the already-built lab scene (build_base + build_props).
Imports the Tripo GLBs (fused, textured, unrigged), decimates them, scales to real height, builds a hand-made
armature, skins with computed (bone-heat) weights plus a weight cleanup, then poses and keyframes both characters.

Rig layout (armature space, character faces -Y, left = +X, feet at z=0):
  root (no deform) -> hips -> spine1 -> spine2 -> spine3 -> neck -> head
  spine3 -> clavicle.L/R -> upperarm -> forearm -> hand -> fingers
  hips -> thigh.L/R -> shin -> foot
  root -> hand_tgt.*, foot_tgt.*, elbow_pole.*, knee_pole.* (IK helpers, no deform)
Hands and feet are driven by 2-bone IK to static targets: palms stay planted on the bench and feet never slide,
while hips/spine/neck/head carry the keyed lean, breathing and head turns. No shape keys are used.
"""
import bpy, math, os, time
from mathutils import Vector, Matrix, Quaternion
import numpy as np

MODELS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "characters", "cast", "models")
BENCH_TOP = 1.04
DEC_RATIO = 0.070          # 2.49M welded -> ~174k verts
FPS = 60
FRAME_END = 2928

# Joint landmarks measured on the Tripo meshes, in MODEL units (GLB as imported: faces +X, left = +Y, z up,
# height ~0.981). Tuple = (forward x, lateral y (left side), z). Mirrored for the right side.
JOINTS = {
    "mia_chen": dict(
        hips=(-0.010, 0, 0.505), spine1=(-0.010, 0, 0.560), spine2=(-0.012, 0, 0.630), spine3=(-0.015, 0, 0.700),
        neck=(-0.020, 0, 0.795), head=(-0.014, 0, 0.865), head_top=(-0.005, 0, 0.975),
        clav=(-0.010, 0.020, 0.778), shoulder=(-0.028, 0.093, 0.772), elbow=(-0.032, 0.122, 0.603),
        wrist=(-0.008, 0.140, 0.472), knuckle=(-0.004, 0.142, 0.440), tip=(0.000, 0.138, 0.410),
        hip=(-0.010, 0.046, 0.490), knee=(-0.008, 0.058, 0.272), ankle=(-0.025, 0.066, 0.055), toe=(0.060, 0.070, 0.012),
        eye_drop=0.064),
    "adam_shah": dict(
        hips=(-0.008, 0, 0.505), spine1=(-0.008, 0, 0.560), spine2=(-0.010, 0, 0.630), spine3=(-0.012, 0, 0.705),
        neck=(-0.018, 0, 0.805), head=(-0.014, 0, 0.870), head_top=(-0.005, 0, 0.978),
        clav=(-0.008, 0.022, 0.785), shoulder=(-0.016, 0.104, 0.778), elbow=(-0.016, 0.134, 0.605),
        wrist=(0.012, 0.148, 0.480), knuckle=(0.016, 0.150, 0.447), tip=(0.020, 0.146, 0.412),
        hip=(-0.008, 0.048, 0.490), knee=(-0.012, 0.058, 0.272), ankle=(-0.030, 0.068, 0.055), toe=(0.062, 0.074, 0.012),
        eye_drop=0.062),
}
HEIGHT = {"mia_chen": 1.65, "adam_shah": 1.78}
DEFORM = ["hips", "spine1", "spine2", "spine3", "neck", "head"] + \
         [f"{b}.{s}" for s in "LR" for b in ("clavicle", "upperarm", "forearm", "forearm_twist", "hand", "fingers", "thigh", "shin", "foot")]


# ----------------------------------------------------------------------------------------------------------- import
def _import_decimated(name):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.normpath(os.path.join(MODELS, name + ".glb")))
    new = [o for o in bpy.data.objects if o not in before]
    ob = [o for o in new if o.type == 'MESH'][0]
    for o in new:
        if o is not ob:
            bpy.data.objects.remove(o)
    mw = ob.matrix_world.copy(); ob.parent = None; ob.matrix_world = mw
    # glTF splits vertices at UV seams: weld them BEFORE decimating so the surface stays closed
    # (open seams make bone-heat weighting fail). UVs live on loops, so the texture is unaffected.
    import bmesh
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.to_mesh(ob.data); bm.free()
    m = ob.modifiers.new("dec", 'DECIMATE'); m.ratio = DEC_RATIO
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
        bpy.ops.object.modifier_apply(modifier=m.name)
    return ob


def _normalise(ob, name):
    """Bake rotation (face -Y), scale to real height, feet centre at the origin. Returns scale factor."""
    import bmesh
    me = ob.data
    me.transform(ob.matrix_world); ob.matrix_world = Matrix.Identity(4)
    # glTF splits vertices at UV seams: weld them so bone-heat sees one closed surface (UVs live on loops)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.to_mesh(me); bm.free()
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    zmin, zmax = co[:, 2].min(), co[:, 2].max()
    s = HEIGHT[name] / (zmax - zmin)
    # model faces +X with left = +Y  ->  rest frame faces -Y with left = +X  (rotate -90 deg about Z)
    R = Matrix.Rotation(-math.pi / 2, 4, 'Z')
    me.transform(Matrix.Scale(s, 4) @ R @ Matrix.Translation((0, 0, -zmin)))
    me.update()
    return s, zmin


def _model_to_rest(p, s, zmin, side=1):
    x, y, z = p
    # model (fwd x, left y, z) -> rest (left X, back Y, Z)
    return Vector((side * y * s, -x * s, (z - zmin) * s))


# ----------------------------------------------------------------------------------------------------------- rig
def _build_armature(name, s, zmin, coll):
    J = JOINTS[name]
    P = lambda k, side=1: _model_to_rest(J[k], s, zmin, side)
    arm_d = bpy.data.armatures.new(name + "_rig")
    arm = bpy.data.objects.new(name.split("_")[0].capitalize() + "_Rig", arm_d)
    coll.objects.link(arm)
    arm_d.display_type = 'STICK'
    bpy.context.view_layer.objects.active = arm
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm_d.edit_bones

    def bone(n, h, t, parent=None, connect=False, roll_ref=None):
        b = eb.new(n); b.head = h; b.tail = t
        if roll_ref is not None:
            b.align_roll(roll_ref)
        if parent:
            b.parent = eb[parent]; b.use_connect = connect
        return b

    fwd = Vector((0, -1, 0))
    root = bone("root", Vector((0, 0, 0)), Vector((0, 0.25, 0)), roll_ref=Vector((0, 0, 1)))
    bone("hips", P("hips"), P("spine1"), "root", roll_ref=fwd)
    bone("spine1", P("spine1"), P("spine2"), "hips", True, roll_ref=fwd)
    bone("spine2", P("spine2"), P("spine3"), "spine1", True, roll_ref=fwd)
    bone("spine3", P("spine3"), P("neck"), "spine2", True, roll_ref=fwd)
    bone("neck", P("neck"), P("head"), "spine3", True, roll_ref=fwd)
    bone("head", P("head"), P("head_top"), "neck", True, roll_ref=fwd)
    for side, sg in (("L", 1), ("R", -1)):
        bone(f"clavicle.{side}", P("clav", sg), P("shoulder", sg), "spine3", roll_ref=Vector((0, 0, 1)))
        bone(f"upperarm.{side}", P("shoulder", sg), P("elbow", sg), f"clavicle.{side}", True, roll_ref=Vector((0, 1, 0)))
        bone(f"forearm.{side}", P("elbow", sg), P("wrist", sg), f"upperarm.{side}", True, roll_ref=Vector((0, 1, 0)))
        bone(f"forearm_twist.{side}", P("elbow", sg), P("wrist", sg), f"forearm.{side}", roll_ref=Vector((0, 1, 0)))
        bone(f"hand.{side}", P("wrist", sg), P("knuckle", sg), f"forearm.{side}", True, roll_ref=Vector((sg, 0, 0)))
        bone(f"fingers.{side}", P("knuckle", sg), P("tip", sg), f"hand.{side}", True, roll_ref=Vector((sg, 0, 0)))
        bone(f"thigh.{side}", P("hip", sg), P("knee", sg), "hips", roll_ref=fwd)
        bone(f"shin.{side}", P("knee", sg), P("ankle", sg), f"thigh.{side}", True, roll_ref=fwd)
        bone(f"foot.{side}", P("ankle", sg), P("toe", sg), f"shin.{side}", True, roll_ref=Vector((0, 0, 1)))
        # IK helpers (copies of the end bones, parented to root) + poles
        t = bone(f"hand_tgt.{side}", P("wrist", sg), P("knuckle", sg), "root", roll_ref=Vector((sg, 0, 0)))
        t.roll = eb[f"hand.{side}"].roll
        t = bone(f"foot_tgt.{side}", P("ankle", sg), P("toe", sg), "root"); t.roll = eb[f"foot.{side}"].roll
        e = P("elbow", sg)
        bone(f"elbow_pole.{side}", e + Vector((0, 0.35, 0)), e + Vector((0, 0.40, 0)), "root")
        k = P("knee", sg)
        bone(f"knee_pole.{side}", k + Vector((0, -0.40, 0)), k + Vector((0, -0.45, 0)), "root")
    for b in eb:
        b.use_deform = b.name in DEFORM
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'
    return arm


def _skin(arm, ob):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    ob.select_set(True); arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    twist = [b for b in arm.data.bones if b.name.startswith("forearm_twist")]
    for b in twist:
        b.use_deform = False                 # coincides with the forearm: bone heat would fail; split later
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    for b in twist:
        b.use_deform = True
        if b.name not in ob.vertex_groups:
            ob.vertex_groups.new(name=b.name)
    # cleanup: hard per-region rules on top of the heat weights
    _cleanup_weights(arm, ob)


def _cleanup_weights(arm, ob):
    me = ob.data
    n = len(me.vertices)
    names = [g.name for g in ob.vertex_groups]
    W = np.zeros((n, len(names)), dtype=np.float32)
    for v in me.vertices:
        for g in v.groups:
            W[v.index, g.group] = g.weight
    co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    gi = {nm: i for i, nm in enumerate(names)}
    B = arm.data.bones
    # 1. segment each arm below the armpit by mesh connectivity (the arms hang free of the body there):
    #    arm pieces take only that arm's bones; the rest of the body below the cut never follows an arm.
    cut = B["upperarm.L"].tail_local.z + 0.22 * (B["upperarm.L"].head_local.z - B["upperarm.L"].tail_local.z)
    below = co[:, 2] < cut
    ed = np.empty(len(me.edges) * 2, dtype=np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
    ed = ed[below[ed[:, 0]] & below[ed[:, 1]]]
    lab = np.arange(n)
    while True:
        m = np.minimum(lab[ed[:, 0]], lab[ed[:, 1]])
        old = lab.copy()
        np.minimum.at(lab, ed[:, 0], m); np.minimum.at(lab, ed[:, 1], m)
        lab = lab[lab]
        if np.array_equal(lab, old):
            break
    labs, counts = np.unique(lab[below], return_counts=True)
    body = labs[np.argmax(counts)]
    arm_vert = {}
    for side, sg in (("L", 1), ("R", -1)):
        sh = B[f"upperarm.{side}"].head_local
        cand = [l for l, c in zip(labs, counts) if l != body and c > 200]
        sel = np.zeros(n, bool)
        for l in cand:
            vv = np.where(lab == l)[0]
            if vv.size and np.mean(co[vv, 0] * sg) > 0.6 * abs(sh.x):
                sel[vv] = True
        arm_vert[side] = sel
        keep = [gi[f"{b}.{side}"] for b in ("upperarm", "forearm", "forearm_twist", "hand", "fingers") if f"{b}.{side}" in gi]
        mask = np.zeros(len(names), bool); mask[keep] = True
        rows = np.where(sel)[0]
        sub = W[rows]; sub[:, ~mask] = 0
        # verts without any arm weight: nearest arm bone gets them (filled in step 2)
        W[rows] = sub
    rest = below & ~arm_vert["L"] & ~arm_vert["R"]
    for side in "LR":
        for b in ("upperarm", "forearm", "forearm_twist", "hand", "fingers"):
            W[rest, gi[f"{b}.{side}"]] = 0
    for side, sg in (("L", 1), ("R", -1)):
        # legs below the knee: only that leg
        kn = B[f"thigh.{side}"].tail_local
        leg_zone = (co[:, 2] < kn.z) & (co[:, 0] * sg > 0.0)
        keep = [gi[f"{b}.{side}"] for b in ("thigh", "shin", "foot")]
        mask = np.zeros(len(names), bool); mask[keep] = True
        rows = np.where(leg_zone)[0]
        sub = W[rows]; sub[:, ~mask] = 0; W[rows] = sub
    # forearm twist: split forearm weight linearly elbow->wrist onto forearm_twist (pronation without candy-wrap)
    for side in "LR":
        fb = B[f"forearm.{side}"]
        a0 = np.array(fb.head_local); ab = np.array(fb.tail_local) - a0
        t = np.clip(((co - a0) @ ab) / (ab @ ab), 0, 1)
        fi, ti = gi[f"forearm.{side}"], gi[f"forearm_twist.{side}"]
        w = W[:, fi] + W[:, ti]
        W[:, ti] = w * t; W[:, fi] = w * (1 - t)
    # 2. head: smooth neck->head blend (no tearing between face and hair), everything above the head joint = head
    hz, nz_ = B["head"].head_local.z, B["neck"].head_local.z
    t = np.clip((co[:, 2] - nz_) / (hz - nz_), 0, 1)
    up = (co[:, 2] > nz_) & (np.abs(co[:, 0]) < 0.75 * abs(B["upperarm.L"].head_local.x))
    rows = np.where(up)[0]
    W[rows] = 0
    W[rows, gi["head"]] = t[rows]; W[rows, gi["neck"]] = 1 - t[rows]
    # 3. normalise; verts left without weight take the nearest bone they are allowed to follow
    arm_bones = {f"{b}.{s_}" for s_ in "LR" for b in ("upperarm", "forearm", "forearm_twist", "hand", "fingers")}
    tot = W.sum(1)
    empty = np.where(tot < 1e-4)[0]
    if len(empty):
        segs = [b for b in B if b.name in gi and not b.name.startswith("forearm_twist")]
        P = co[empty]
        D = np.empty((len(empty), len(segs)))
        for j, b in enumerate(segs):
            a0 = np.array(b.head_local); ab = np.array(b.tail_local) - a0
            tt = np.clip(((P - a0) @ ab) / (ab @ ab), 0, 1)
            D[:, j] = np.linalg.norm(P - (a0 + tt[:, None] * ab), axis=1)
        for j, b in enumerate(segs):
            for side in "LR":
                own = b.name in arm_bones and b.name.endswith(side)
                if not own:
                    D[arm_vert[side][empty], j] = np.inf
            if b.name in arm_bones:
                D[rest[empty], j] = np.inf
        W[empty, [gi[segs[j].name] for j in np.argmin(D, 1)]] = 1.0
        tot = W.sum(1)
    W = W / tot[:, None]
    # limit to 4 influences
    if W.shape[1] > 4:
        idx = np.argsort(W, axis=1)[:, :-4]
        np.put_along_axis(W, idx, 0, axis=1)
        W = W / W.sum(1)[:, None]
    Wq = np.round(W, 3)
    for g in ob.vertex_groups:
        col = Wq[:, g.index]
        g.remove(list(range(n)))
        for w in np.unique(col[col > 0]):
            g.add(np.where(col == w)[0].tolist(), float(w), 'REPLACE')


# ----------------------------------------------------------------------------------------------------------- posing
def _setup_ik(arm):
    for side in "LR":
        pb = arm.pose.bones[f"forearm.{side}"]
        c = pb.constraints.new('IK'); c.target = arm; c.subtarget = f"hand_tgt.{side}"
        c.pole_target = arm; c.pole_subtarget = f"elbow_pole.{side}"; c.chain_count = 2; c.pole_angle = 0.0
        c = arm.pose.bones[f"hand.{side}"].constraints.new('COPY_ROTATION'); c.target = arm; c.subtarget = f"hand_tgt.{side}"
        c = arm.pose.bones[f"forearm_twist.{side}"].constraints.new('COPY_ROTATION'); c.target = arm
        c.subtarget = f"hand.{side}"; c.use_x = False; c.use_z = False; c.euler_order = 'YXZ'
        c.target_space = 'LOCAL'; c.owner_space = 'LOCAL'
        pb = arm.pose.bones[f"shin.{side}"]
        c = pb.constraints.new('IK'); c.target = arm; c.subtarget = f"foot_tgt.{side}"
        c.pole_target = arm; c.pole_subtarget = f"knee_pole.{side}"; c.chain_count = 2; c.pole_angle = 0.0
        c = arm.pose.bones[f"foot.{side}"].constraints.new('COPY_ROTATION'); c.target = arm; c.subtarget = f"foot_tgt.{side}"
    # pick each pole angle so the elbow/knee actually points at its pole (deterministic search)
    bpy.context.view_layer.update()
    for side in "LR":
        for chain, mid in ((f"forearm.{side}", f"upperarm.{side}"), (f"shin.{side}", f"thigh.{side}")):
            c = arm.pose.bones[chain].constraints[0]
            pole = arm.pose.bones[c.pole_subtarget]
            best = None
            for a in range(-180, 180, 5):
                c.pole_angle = math.radians(a); bpy.context.view_layer.update()
                mid_pb = arm.pose.bones[mid]
                root_p = mid_pb.head; tip = arm.pose.bones[chain].tail; joint = mid_pb.tail
                axis = (tip - root_p).normalized()
                off = joint - root_p; off -= axis * off.dot(axis)
                pv = pole.head - root_p; pv -= axis * pv.dot(axis)
                if off.length < 1e-5 or pv.length < 1e-5:
                    continue
                score = off.normalized().dot(pv.normalized())
                if best is None or score > best[0]:
                    best = (score, a)
            c.pole_angle = math.radians(best[1])
            bpy.context.view_layer.update()


def _set_bone_arm_matrix(arm, bname, M_arm):
    """Set a root-child helper bone so its armature-space matrix is M_arm."""
    pb = arm.pose.bones[bname]
    pb.matrix = M_arm
    bpy.context.view_layer.update()


def _w2a(arm, p):
    return arm.matrix_world.inverted() @ Vector(p)


def _group_verts(ob, names, thr=0.5):
    sel = {ob.vertex_groups[n].index for n in names}
    return np.array([v.index for v in ob.data.vertices if sum(g.weight for g in v.groups if g.group in sel) > thr])


def _pca(p):
    c = p.mean(0)
    u, sv, vt = np.linalg.svd(p - c, full_matrices=False)
    return Vector(vt[0]), Vector(vt[2])


def _hand_axes(arm, ob):
    """Palm frame from PCA of the palm verts (long axis, palm normal), stored on the rig; then the fingers bone is
    rotated so the (slightly curled) fingers lie in the palm plane, leaving a natural 15 deg relaxed curl."""
    me = ob.data
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    for side, sg in (("L", 1), ("R", -1)):
        hb = arm.data.bones[f"hand.{side}"]
        pv = co[_group_verts(ob, [f"hand.{side}"])]
        _, n0 = _pca(pv)                                 # thinnest axis = palm normal (robust)
        bd = (hb.tail_local - hb.head_local).normalized()
        if n0.x * sg > 0:
            n0 = -n0                                     # palm faces the body centre in the rest pose
        d0 = (bd - n0 * bd.dot(n0)).normalized()
        arm[f"hand_d0_{side}"] = tuple(d0); arm[f"hand_n0_{side}"] = tuple(n0)
        fv = co[_group_verts(ob, [f"fingers.{side}"])]
        fd, _ = _pca(fv)
        if fd.dot(bd) < 0:
            fd = -fd
        lat = d0.cross(n0)
        fd_p = (fd - lat * fd.dot(lat)).normalized()     # finger direction within the d0/n0 plane
        curl = math.atan2(fd_p.dot(n0), fd_p.dot(d0))    # >0: fingers bend toward the palm side
        uncurl = -(curl - math.radians(5))              # lay the fingers ~flat (5 deg relaxed curl)
        fb = arm.data.bones[f"fingers.{side}"]
        ax = fb.matrix_local.to_3x3().inverted() @ lat
        pb = arm.pose.bones[f"fingers.{side}"]
        def curl_after(a):
            v = Quaternion(lat, a) @ fd_p
            return math.atan2(v.dot(n0), v.dot(d0))
        a = uncurl if abs(curl_after(uncurl) - math.radians(5)) <= abs(curl_after(-uncurl) - math.radians(5)) else -uncurl
        pb.rotation_quaternion = Quaternion(ax.normalized(), a)
        arm[f"finger_curl_{side}"] = math.degrees(curl)
        pb.keyframe_insert("rotation_quaternion", frame=1, group=pb.name)


def _hand_target_matrix(arm, side, wrist_world, fwd_world, out_deg=-8.0):
    """Palm-down hand: hand points along fwd_world (turned outward by out_deg), palm normal -Z world."""
    b = arm.data.bones[f"hand.{side}"]
    R0 = b.matrix_local.to_3x3()                         # rest orientation (armature space)
    sg = 1 if side == "L" else -1
    d0 = Vector(arm[f"hand_d0_{side}"])                  # rest pointing of the whole hand (PCA long axis)
    n0 = Vector(arm[f"hand_n0_{side}"])                  # rest palm normal (PCA thin axis, medial: palms face thighs)
    Ainv = arm.matrix_world.inverted().to_3x3()
    f = (Ainv @ Vector(fwd_world)).normalized()
    f = Matrix.Rotation(math.radians(out_deg) * sg, 3, 'Z') @ f
    n1 = (Ainv @ Vector((0, 0, -1))).normalized()
    d1 = (f - n1 * f.dot(n1)).normalized()
    Rs = Matrix((d0, n0, d0.cross(n0))).transposed()
    Rd = Matrix((d1, n1, d1.cross(n1))).transposed()
    R = Rd @ Rs.inverted()
    M = (R @ R0).to_4x4()
    M.translation = _w2a(arm, wrist_world)
    return M


def _q_arm(arm, bname, axis_arm, ang):
    """Quaternion in pose-bone space for a rotation about an armature-space axis (rest relative)."""
    B = arm.data.bones[bname].matrix_local.to_3x3()
    return Quaternion((B.inverted() @ Vector(axis_arm)).normalized(), ang)


def _smooth(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def _ramp(f, a, b):
    return _smooth((f - a) / float(b - a))


def _key_track(arm, frames, fn):
    """fn(frame) -> {bone: Quaternion or ('loc', Vector)}; inserts keys at the given frames."""
    for f in frames:
        for bname, val in fn(f).items():
            pb = arm.pose.bones[bname]
            if isinstance(val, Quaternion):
                pb.rotation_quaternion = val
                pb.keyframe_insert("rotation_quaternion", frame=f, group=bname)
            else:
                pb.location = val
                pb.keyframe_insert("location", frame=f, group=bname)


def _frames(step=20):
    fr = list(range(1, FRAME_END + 1, step))
    if fr[-1] != FRAME_END:
        fr.append(FRAME_END)
    return fr


X = (1, 0, 0); Z = (0, 0, 1)


def _qmul(*qs):
    q = Quaternion()
    for x in qs:
        q = q @ x
    return q


def _breath(f, phase=0.0):
    return math.sin(2 * math.pi * (f / (4.0 * FPS)) + phase)


# ----------------------------------------------------------------------------------------------------------- Mia
MIA = dict(loc=(-0.70, 1.35, 0.0), rotz=math.pi,
           hands=((-0.905, 1.700, None), (-0.495, 1.700, None)),   # wrist targets (z solved from palm contact)
           lean=dict(hips=5.0, s1=4.0, s2=3.0, s3=2.0, neck=1.0, head=2.0), k=1.0, hips_back=-0.06, hips_drop=0.002,
           eye_target=(-0.70, 1.685, 1.505))     # ~3 cm behind and ~1.5 cm above the eyepieces
ADAM = dict(loc=(0.61, 1.17, 0.0), rotz=math.pi + math.radians(10),
            hands=((0.30, 1.550, None), (0.92, 1.550, None)),
            lean=dict(hips=2.0, s1=2.0, s2=2.0, s3=1.5, neck=5.0, head=8.0), k=1.0, hips_back=0.0, hips_drop=0.006)


def _leg_comp(arm, horiz):
    """Hip drop needed so straight-ish legs still reach the planted feet when the hips shift by `horiz`."""
    b = arm.data.bones["thigh.L"]; sh = arm.data.bones["shin.L"]
    lg = (b.head_local - sh.tail_local).length * 0.995
    return lg - math.sqrt(max(lg * lg - horiz * horiz, 1e-6))


def _mia_pose(arm, L):
    def fn(f):
        # lean amount: 0.6 at f<=175, eases to 1.0 by 200; straightens to 0.22 over 2700-2780
        lean = 0.6 + 0.4 * _ramp(f, 175, 200)
        up = _ramp(f, 2700, 2780)
        lean = lean * (1 - up) + 0.22 * up
        br = _breath(f)
        headadj = 0.8 * math.sin(2 * math.pi * f / (7.3 * FPS)) * (1 - up)       # tiny head adjust (deg)
        turn = math.radians(-36) * up                                             # toward world +X = local -X
        out = {}
        hb = arm.data.bones["hips"]
        hy = L["hips_back"] * lean
        off = Vector((0, hy, -L["hips_drop"] * lean - _leg_comp(arm, hy)))
        out["hips"] = hb.matrix_local.to_3x3().inverted() @ off
        k = L["k"] * lean
        c = L["crane"] * lean
        out["hips_rot"] = _q_arm(arm, "hips", X, math.radians(L["lean"]["hips"] * k))
        out["spine1"] = _q_arm(arm, "spine1", X, math.radians(L["lean"]["s1"] * k))
        out["spine2"] = _q_arm(arm, "spine2", X, math.radians(L["lean"]["s2"] * k + 0.25 * br))
        out["spine3"] = _q_arm(arm, "spine3", X, math.radians(L["lean"]["s3"] * k + 0.5 * br))
        out["neck"] = _qmul(_q_arm(arm, "neck", X, math.radians(L["lean"]["neck"] * k + c)),
                            Quaternion((0, 1, 0), turn * 0.35))
        out["head"] = _qmul(_q_arm(arm, "head", X, math.radians(L["lean"]["head"] * lean - 0.5 * c + headadj - 6 * up)),
                            Quaternion((0, 1, 0), turn * 0.65))
        return out
    return fn


def _adam_pose(arm, L):
    def fn(f):
        br = _breath(f, 1.3)
        lean_in = _ramp(f, 2600, 2640) * (1 - _ramp(f, 2665, 2720))
        track = 0.0
        if 1470 <= f <= 1584:
            track = math.radians(12) - math.radians(24) * _smooth((f - 1470) / 114.0)
        elif f > 1584:
            track = math.radians(-12) * (1 - _ramp(f, 1584, 1680))
        elif f >= 1440:
            track = math.radians(12) * _ramp(f, 1440, 1470)
        turn = math.radians(20) * _ramp(f, 2750, 2800)                         # toward Mia (world -X)
        out = {}
        hb = arm.data.bones["hips"]
        off = Vector((0, L["hips_back"] * (1 + lean_in), -L["hips_drop"]))
        out["hips"] = hb.matrix_local.to_3x3().inverted() @ off
        out["hips_rot"] = _q_arm(arm, "hips", X, math.radians(L["lean"]["hips"] + 2.0 * lean_in))
        out["spine1"] = _q_arm(arm, "spine1", X, math.radians(L["lean"]["s1"] + 2.0 * lean_in))
        out["spine2"] = _q_arm(arm, "spine2", X, math.radians(L["lean"]["s2"] + 2.0 * lean_in + 0.25 * br))
        out["spine3"] = _q_arm(arm, "spine3", X, math.radians(L["lean"]["s3"] + 0.5 * br))
        out["neck"] = _qmul(_q_arm(arm, "neck", X, math.radians(L["lean"]["neck"] + 3 * lean_in)),
                            Quaternion((0, 1, 0), (track + turn) * 0.4))
        out["head"] = _qmul(_q_arm(arm, "head", X, math.radians(L["lean"]["head"] + 5 * lean_in - 4 * _ramp(f, 2750, 2800))),
                            Quaternion((0, 1, 0), (track + turn) * 0.6))
        return out
    return fn


def _apply_pose_fn(arm, fn, f):
    vals = fn(f)
    for k, v in vals.items():
        if k == "hips":
            arm.pose.bones["hips"].location = v
        elif k == "hips_rot":
            arm.pose.bones["hips"].rotation_quaternion = v
        else:
            arm.pose.bones[k].rotation_quaternion = v


def _keyframe(arm, fn, frames):
    for f in frames:
        _apply_pose_fn(arm, fn, f)
        for k in fn(f):
            bn = "hips" if k == "hips_rot" else k
            path = "location" if k == "hips" else "rotation_quaternion"
            arm.pose.bones[bn].keyframe_insert(path, frame=f, group=bn)


def _key_frames_mia():
    fr = set(range(1, FRAME_END + 1, 30)) | {160, 175, 180, 185, 190, 195, 200, 342, 343, 2599, 2700, 2710, 2720,
                                              2730, 2740, 2750, 2760, 2770, 2780, FRAME_END}
    return sorted(fr)


def _key_frames_adam():
    fr = set(range(1, FRAME_END + 1, 30)) | set(range(1440, 1700, 10)) | set(range(2600, 2730, 10)) | \
         set(range(2750, 2810, 10)) | {FRAME_END}
    return sorted(fr)


def _hand_meshverts(ob, arm, side):
    names = [g.name for g in ob.vertex_groups]
    sel = [ob.vertex_groups[f"hand.{side}"].index, ob.vertex_groups[f"fingers.{side}"].index]
    idx = []
    for v in ob.data.vertices:
        w = sum(g.weight for g in v.groups if g.group in sel)
        if w > 0.5:
            idx.append(v.index)
    return np.array(idx)


def _eval_co(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    e = ob.evaluated_get(dg)
    me = e.to_mesh()
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    e.to_mesh_clear()
    M = np.array(ob.matrix_world)
    return co @ M[:3, :3].T + M[:3, 3]


def _place_hands(arm, ob, cfg, fwd_world, contact_frame):
    """Place wrist targets, then lift/lower them so the lowest palm/finger vertex sits 2 mm above the bench."""
    sc = bpy.context.scene
    sc.frame_set(contact_frame)
    hv = {s: _hand_meshverts(ob, arm, s) for s in "LR"}
    # character left hand is at world -X when facing +Y; cfg hands are given as (world-left-x, world-right-x)
    order = {"R": cfg["hands"][1], "L": cfg["hands"][0]} if cfg["rotz"] % (2 * math.pi) < 1e-3 else None
    order = {"L": cfg["hands"][0], "R": cfg["hands"][1]}
    # which side is at smaller world x?
    lx = (arm.matrix_world @ arm.data.bones["upperarm.L"].head_local).x
    rx = (arm.matrix_world @ arm.data.bones["upperarm.R"].head_local).x
    if lx > rx:
        order = {"L": cfg["hands"][1], "R": cfg["hands"][0]}
    z = {s: BENCH_TOP + 0.045 for s in "LR"}
    for it in range(4):
        for s in "LR":
            x, y, _ = order[s]
            _set_bone_arm_matrix(arm, f"hand_tgt.{s}", _hand_target_matrix(arm, s, (x, y, z[s]), fwd_world))
        sc.frame_set(contact_frame)
        co = _eval_co(ob)
        done = True
        for s in "LR":
            mz = co[hv[s], 2].min()
            dz = (BENCH_TOP + 0.002) - mz
            z[s] += dz
            if abs(dz) > 0.0005:
                done = False
        if done:
            break
    for s in "LR":
        x, y, _ = order[s]
        _set_bone_arm_matrix(arm, f"hand_tgt.{s}", _hand_target_matrix(arm, s, (x, y, z[s]), fwd_world))
    return z


def _key_static(arm):
    for n in ("hand_tgt.L", "hand_tgt.R", "foot_tgt.L", "foot_tgt.R", "elbow_pole.L", "elbow_pole.R"):
        pb = arm.pose.bones[n]
        pb.keyframe_insert("location", frame=1, group=n)
        pb.keyframe_insert("rotation_quaternion", frame=1, group=n)


def eye_world(arm):
    hb = arm.pose.bones["head"]
    return arm.matrix_world @ hb.matrix @ arm.data.bones["head"].matrix_local.inverted() @ Vector(arm["eye_rest"])


def _pelvis_to_bench(arm, ob, L, frame, front_y=1.515):
    """Hips forward offset so the belly/pelvis front stops just short of the bench cabinets (y=1.55)."""
    me = ob.data
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    hz = arm.data.bones["hips"].head_local.z
    band = (co[:, 2] > hz - 0.10) & (co[:, 2] < BENCH_TOP - 0.01) & (np.abs(co[:, 0]) < 0.17)
    depth = arm.data.bones["hips"].head_local.y - co[band, 1].min()      # local forward is -Y
    rest = arm.matrix_world @ arm.data.bones["hips"].head_local
    fwd_needed = (front_y - depth) - rest.y                              # world +Y = character forward
    L["hips_back"] = -max(0.0, min(fwd_needed, 0.16))


def _solve_eye(arm, ob, fn, L, target, frame):
    """Grid + refine on (body lean k, neck crane) so the eyes reach `target` at `frame` (eyes never below z-1 cm)."""
    mods = [m for m in ob.modifiers if m.type == 'ARMATURE']
    for m in mods:
        m.show_viewport = False                          # pose-only evaluation while solving
    def ev(k, c):
        L["k"], L["crane"] = k, c
        _apply_pose_fn(arm, fn, frame); bpy.context.view_layer.update()
        e = eye_world(arm)
        dy, dz = e.y - target.y, e.z - target.z
        return math.hypot(dy, dz) + 4.0 * max(0.0, -(dz + 0.015))
    best = None
    for k in [i * 0.1 for i in range(0, 31)]:
        for c in [i * 2.5 for i in range(0, 15)]:
            e = ev(k, c)
            if best is None or e < best[0]:
                best = (e, k, c)
    e0, k0, c0 = best
    for k in [k0 + i * 0.02 for i in range(-5, 6)]:
        for c in [c0 + i * 0.5 for i in range(-5, 6)]:
            if k < 0 or c < 0:
                continue
            e = ev(k, c)
            if e < best[0]:
                best = (e, k, c)
    L["k"], L["crane"] = best[1], best[2]
    for m in mods:
        m.show_viewport = True


def _build_character(name, cfg, coll, pose_fn_maker, keyframes, contact_frame, elbow_pole_world):
    t0 = time.time()
    ob = _import_decimated(name)
    for u in list(ob.users_collection):
        u.objects.unlink(ob)
    coll.objects.link(ob)
    ob.name = name.split("_")[0].capitalize() + "_Body"
    s, zmin = _normalise(ob, name)
    arm = _build_armature(name, s, zmin, coll)
    # eye point (rest, armature space): centre between the eyes, 1.5 cm behind the face surface
    J = JOINTS[name]
    ez = (J["head_top"][2] - J["eye_drop"] - zmin) * s
    co = np.empty(len(ob.data.vertices) * 3); ob.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    m = (np.abs(co[:, 2] - ez) < 0.01) & (np.abs(co[:, 0]) < 0.02)
    arm["eye_rest"] = (0.0, float(co[m, 1].min()) + 0.015, float(ez))
    _skin(arm, ob)
    for m in ob.modifiers:
        if m.type == 'ARMATURE':
            m.use_deform_preserve_volume = False
    arm.location = cfg["loc"]; arm.rotation_euler = (0, 0, cfg["rotz"])
    bpy.context.view_layer.update()
    # poles in world space (elbows back/out, knees forward)
    for side in "LR":
        bw = arm.matrix_world @ arm.data.bones[f"upperarm.{side}"].tail_local
        pw = elbow_pole_world(bw, side, arm)
        M = arm.pose.bones[f"elbow_pole.{side}"].matrix.copy(); M.translation = _w2a(arm, pw)
        _set_bone_arm_matrix(arm, f"elbow_pole.{side}", M)
    _setup_ik(arm)
    L = dict(lean=cfg["lean"], k=cfg["k"], crane=0.0, hips_back=cfg["hips_back"], hips_drop=cfg["hips_drop"])
    fn = pose_fn_maker(arm, L)
    if cfg.get("eye_target"):
        _pelvis_to_bench(arm, ob, L, contact_frame)
        _solve_eye(arm, ob, fn, L, Vector(cfg["eye_target"]), contact_frame)
    _apply_pose_fn(arm, fn, contact_frame)
    _hand_axes(arm, ob)
    fwd = Matrix.Rotation(cfg["rotz"], 3, 'Z') @ Vector((0, -1, 0))
    fwd = Vector((0, 1, 0)) * 0.6 + fwd * 0.4
    _place_hands(arm, ob, cfg, fwd.normalized(), contact_frame)
    _key_static(arm)
    _keyframe(arm, fn, keyframes)
    from common import set_interp
    set_interp(arm, 'BEZIER', 'AUTO_CLAMPED')
    arm["solved"] = (L["k"], L["crane"], L["hips_back"])
    ob["cast_build_s"] = time.time() - t0
    return arm, ob


def _pole_mia(elbow_w, side, arm):
    # elbows down/back and a little outward (no wings)
    sg = -1 if (arm.matrix_world @ arm.data.bones[f"upperarm.{side}"].head_local).x < arm.location.x else 1
    return elbow_w + Vector((0.40 * sg, 0.0, 0.12))


def _pole_adam(elbow_w, side, arm):
    sg = -1 if (arm.matrix_world @ arm.data.bones[f"upperarm.{side}"].head_local).x < arm.location.x else 1
    return elbow_w + Vector((0.18 * sg, -0.45, -0.15))


def cast(collection_name="CAST"):
    t0 = time.time()
    from common import coll as _coll
    c = _coll(collection_name)
    sc = bpy.context.scene
    f_save = sc.frame_current
    # Mia is centred on the microscope wherever build_props puts it (layout moved it to x=-0.30)
    # (eye target and hands follow the microscope in x and y; MIA values are written for base (-0.70, 1.85))
    try:
        from build_props import MIC_LOC
        mx, my = float(MIC_LOC.x), float(MIC_LOC.y)
    except Exception:
        mx, my = -0.70, 1.85
    dx, dy = mx + 0.70, min(my - 1.85, 0.0)
    mia_cfg = dict(MIA, loc=(MIA["loc"][0] + dx, MIA["loc"][1], 0.0),
                   hands=tuple((h[0] + dx, h[1] + dy, h[2]) for h in MIA["hands"]),
                   eye_target=(MIA["eye_target"][0] + dx, MIA["eye_target"][1] + dy, MIA["eye_target"][2]))
    mia_arm, mia = _build_character("mia_chen", mia_cfg, c, _mia_pose, _key_frames_mia(), 250, _pole_mia)
    adam_arm, adam = _build_character("adam_shah", ADAM, c, _adam_pose, _key_frames_adam(), 1520, _pole_adam)
    sc.frame_set(f_save)
    return dict(mia_rig=mia_arm, mia=mia, adam_rig=adam_arm, adam=adam, seconds=time.time() - t0)
