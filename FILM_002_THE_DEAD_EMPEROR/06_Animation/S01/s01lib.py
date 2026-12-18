"""Scene 01 animation helpers (preview animatic): character loading, a per-frame pose track that layers
mocap / hand-keyed poses / additive procedural motion, an FK evaluator, limb IK with world-space targets,
a procedural footstep walker (stairs, curved paths) and face-control keying.

Conventions
  * Characters face -Y in their armature space (their LEFT is +X).
  * Hand-keyed rotations are given as "D" eulers in degrees in the armature REST axes, applied in the
    parent's posed frame (FK with a world-aligned gizmo at rest):
        +X pitches the bone's tip toward +Y/-Z ... e.g. spine +X = bend forward, head +X = nod down,
        thigh -X = lift the knee forward, shin +X = bend the knee
        +Z turns toward the character's own left, +Y tilts/leans toward the character's own left.
  * basis = Rrest^-1 @ D @ Rrest  (Rrest = bone rest rotation in armature space).
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.normpath(os.path.join(HERE, "..", ".."))
LIB = os.path.join(FILM, "lib")
if LIB not in sys.path:
    sys.path.insert(0, LIB)

FPS = 24


# ============================================================================================ easing
def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def smoother(t):
    t = min(1.0, max(0.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


def ramp(f, f0, f1, fn=smooth):
    if f1 <= f0:
        return 1.0 if f >= f1 else 0.0
    return fn(min(1.0, max(0.0, (f - f0) / (f1 - f0))))


def window(f, a, b, c, d, fn=smooth):
    """0 before a, ramps to 1 at b, holds, ramps to 0 from c to d."""
    if f <= a or f >= d:
        return 0.0
    if f < b:
        return fn((f - a) / max(1e-6, b - a))
    if f <= c:
        return 1.0
    return 1.0 - fn((f - c) / max(1e-6, d - c))


def noise1(seed, t):
    """Cheap smooth 1D value noise in [-1, 1]."""
    i = math.floor(t)
    fr = t - i

    def h(k):
        x = math.sin((k + seed * 57.13) * 12.9898) * 43758.5453
        return (x - math.floor(x)) * 2 - 1
    return h(i) + (h(i + 1) - h(i)) * smoother(fr)


def keyval(keys, f, fn=smooth):
    """Piecewise eased interpolation of [(frame, value or tuple), ...] (held at the ends)."""
    if f <= keys[0][0]:
        return keys[0][1]
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if f <= f1:
            t = fn((f - f0) / max(1e-6, f1 - f0))
            if isinstance(v0, (tuple, list)):
                return tuple(a + (b - a) * t for a, b in zip(v0, v1))
            return v0 + (v1 - v0) * t
    return keys[-1][1]


# ============================================================================================ loading
def collection(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in (parent or bpy.context.scene.collection).children:
        (parent or bpy.context.scene.collection).children.link(c)
    return c


def load_character(name, coll):
    path = os.path.join(FILM, "02_Characters", "rigged", name + ".blend")
    with bpy.data.libraries.load(path) as (src, dst):
        dst.objects = list(src.objects)
    objs = [o for o in dst.objects if o is not None]
    for o in objs:
        coll.objects.link(o)
        for m in o.modifiers:
            if m.type in ("CLOTH", "COLLISION") or m.name == "ClothFollow":
                m.show_viewport = False
                m.show_render = False
        if "collide" in o.name or "clothcage" in o.name:
            o.hide_render = True
            o.hide_viewport = True
    rig = bpy.data.objects[name + "_rig"]
    body = bpy.data.objects[name]
    if rig.animation_data:
        rig.animation_data.action = None
    return dict(rig=rig, body=body, objs=objs, name=name)


def clone_character(src, new_name, coll):
    """Linked-duplicate the body mesh (shared data) with its own rig object (shared armature data)."""
    rig = src["rig"].copy()
    rig.name = new_name + "_rig"
    if rig.animation_data:
        rig.animation_data_clear()
    coll.objects.link(rig)
    body = src["body"].copy()
    body.name = new_name
    body.parent = rig
    for m in body.modifiers:
        if m.type == "ARMATURE":
            m.object = rig
    coll.objects.link(body)
    # rig drivers (jaw) point at the source rig: retarget
    if rig.animation_data:
        for d in rig.animation_data.drivers:
            for v in d.driver.variables:
                for t in v.targets:
                    if t.id == src["rig"]:
                        t.id = rig
    return dict(rig=rig, body=body, objs=[rig, body], name=new_name)


# ============================================================================================ rig data / FK
class RigData:
    def __init__(self, rig):
        self.rig = rig
        self.bones = rig.data.bones
        self.rest = {b.name: b.matrix_local.copy() for b in self.bones}
        self.rrot = {n: m.to_3x3().normalized() for n, m in self.rest.items()}
        self.rq = {n: m.to_quaternion() for n, m in self.rrot.items()}
        self.parent = {b.name: (b.parent.name if b.parent else None) for b in self.bones}
        self.length = {b.name: b.length for b in self.bones}
        self.rel = {}
        for b in self.bones:
            if b.parent:
                self.rel[b.name] = self.rest[b.parent.name].inverted() @ self.rest[b.name]

    def C(self, bone, D):
        """Armature-rest-axes rotation D (Quaternion) -> bone basis quaternion."""
        r = self.rq[bone]
        return r.inverted() @ D @ r

    def chain(self, bone):
        out = []
        b = bone
        while b:
            out.append(b)
            b = self.parent[b]
        return out[::-1]

    def fk(self, get_q, root_loc, bones):
        """Armature-space matrices of `bones` (and their ancestors). get_q(bone) -> basis quaternion."""
        M = {}
        need = []
        for b in bones:
            for c in self.chain(b):
                if c not in need:
                    need.append(c)
        for b in need:
            q = get_q(b)
            if self.parent[b] is None:
                M[b] = self.rest[b] @ Matrix.Translation(root_loc) @ q.to_matrix().to_4x4()
            else:
                M[b] = M[self.parent[b]] @ self.rel[b] @ q.to_matrix().to_4x4()
        return M

    def head(self, M, b):
        return M[b].translation.copy()

    def tail(self, M, b):
        return (M[b] @ Vector((0, self.length[b], 0, 1))).to_3d()


def D(x=0.0, y=0.0, z=0.0):
    return Euler((math.radians(x), math.radians(y), math.radians(z)), "XYZ").to_quaternion()


def qslerp(a, b, t):
    if a.dot(b) < 0:
        b = -b
    return a.slerp(b, t)


# ============================================================================================ track
class Track:
    """Per-frame pose data for one rig over frames [1, N]."""

    def __init__(self, rig, n):
        self.rig = rig
        self.rd = RigData(rig)
        self.n = n
        self.Q = {}                       # bone -> list of Quaternion (index = frame - 1)
        self.L = [Vector() for _ in range(n)]  # root bone basis location
        self.touched_loc = False

    def q(self, bone, f):
        arr = self.Q.get(bone)
        if arr is None:
            return Quaternion()
        return arr[min(self.n, max(1, f)) - 1]

    def _arr(self, bone):
        if bone not in self.Q:
            self.Q[bone] = [Quaternion() for _ in range(self.n)]
        return self.Q[bone]

    def set(self, bone, f, quat, w=1.0):
        a = self._arr(bone)
        a[f - 1] = quat.copy() if w >= 1.0 else qslerp(a[f - 1], quat, w)

    def set_loc(self, f, v, w=1.0):
        self.L[f - 1] = Vector(v) if w >= 1.0 else self.L[f - 1].lerp(Vector(v), w)
        self.touched_loc = True

    def add(self, bone, f, Dq, w=1.0):
        """Additive rotation in parent space / rest axes."""
        if w <= 0:
            return
        Dq = Quaternion().slerp(Dq, w) if w < 1.0 else Dq
        a = self._arr(bone)
        a[f - 1] = self.rd.C(bone, Dq) @ a[f - 1]

    def put_pose(self, f, pose, w=1.0, bones=None):
        """pose: {bone: D-euler tuple (deg) or ('Q', basis quat)}; replaces (blends) the basis."""
        for b, v in pose.items():
            if bones and b not in bones:
                continue
            if b not in self.rd.rq:
                continue
            q = v[1] if (isinstance(v, tuple) and len(v) == 2 and v[0] == "Q") else self.rd.C(b, D(*v))
            self.set(b, f, q, w)

    def sample(self, samples, f_dst, f_src, w=1.0, bones=None, loc=True, loc_offset=None):
        """Copy frame f_src of sampled clip data (dict from sample_action) to frame f_dst."""
        k = int(min(len(samples["frames"]) - 1, max(0, f_src - samples["frames"][0])))
        for b, arr in samples["Q"].items():
            if bones and b not in bones:
                continue
            self.set(b, f_dst, arr[k], w)
        if loc and samples["L"] is not None:
            v = samples["L"][k].copy()
            if loc_offset is not None:
                v += loc_offset
            self.set_loc(f_dst, v, w)

    # ---------------------------------------------------------------------------------- root helpers
    def root_loc_for_hip(self, H, q_root):
        """Root bone basis location so that the hip centre (root tail) sits at armature-space H."""
        rd = self.rd
        R0 = rd.rrot["root"]
        ln = rd.length["root"]
        tail_off = R0 @ (q_root @ Vector((0, ln, 0)))
        head = H - tail_off
        return R0.inverted() @ (head - rd.rest["root"].translation)

    def hip(self, f):
        rd = self.rd
        M = rd.fk(lambda b: self.q(b, f), self.L[f - 1], ["root"])
        return rd.tail(M, "root")

    def fk(self, f, bones):
        return self.rd.fk(lambda b: self.q(b, f), self.L[f - 1], bones)

    # ---------------------------------------------------------------------------------- write
    def write(self, action, step=1, bones=None, extra_frames=()):
        from mocap import _channelbag
        rig = self.rig
        cb = _channelbag(action, rig)
        frames = sorted(set(list(range(1, self.n + 1, step)) + [self.n] + list(extra_frames)))
        for b, arr in self.Q.items():
            if bones and b not in bones:
                continue
            pb = rig.pose.bones.get(b)
            if pb is None:
                continue
            pb.rotation_mode = "QUATERNION"
            qs = [arr[f - 1].copy() for f in frames]
            for i in range(1, len(qs)):
                if qs[i].dot(qs[i - 1]) < 0:
                    qs[i] = -qs[i]
            path = f'pose.bones["{b}"].rotation_quaternion'
            for i in range(4):
                _fc_write(cb, path, i, b, frames, [q[i] for q in qs])
        if self.touched_loc:
            path = 'pose.bones["root"].location'
            for i in range(3):
                _fc_write(cb, path, i, "root", frames, [self.L[f - 1][i] for f in frames])


def _decimate(frames, vals, eps):
    n = len(frames)
    if n <= 2:
        return list(frames), list(vals)
    keep = [0]
    i = 0
    while i < n - 1:
        j = i + 2
        # extend the segment while every point between i and j stays on the line
        while j < n:
            f0, v0, f1, v1 = frames[i], vals[i], frames[j], vals[j]
            ok = True
            for k in range(i + 1, j):
                t = (frames[k] - f0) / (f1 - f0)
                if abs(v0 + (v1 - v0) * t - vals[k]) > eps:
                    ok = False
                    break
            if not ok:
                break
            j += 1
            if j - i > 48:
                break
        i = j - 1
        keep.append(i)
    return [frames[k] for k in keep], [vals[k] for k in keep]


def _fc_write(cb, path, idx, group, frames, vals, interp="LINEAR", eps=None):
    if interp == "LINEAR":
        e = eps if eps is not None else (2e-4 if "rotation_quaternion" in path else 5e-4)
        frames, vals = _decimate(list(frames), [float(v) for v in vals], e)
    fc = cb.fcurves.find(path, index=idx)
    if fc is None:
        fc = cb.fcurves.new(path, index=idx, group_name=group)
    else:
        fc.keyframe_points.clear()
    fc.keyframe_points.add(len(frames))
    co = np.empty(2 * len(frames), dtype=np.float32)
    co[0::2] = frames
    co[1::2] = vals
    fc.keyframe_points.foreach_set("co", co)
    fc.keyframe_points.foreach_set("interpolation", [bpy.types.Keyframe.bl_rna.properties["interpolation"].enum_items[interp].value] * len(frames))
    fc.update()
    return fc


def write_curve(id_data, path, idx, frames, vals, group="anim", interp="LINEAR", slot_name=None):
    """Write an fcurve on any ID (object, camera data ...) into its own action."""
    from bpy_extras import anim_utils
    ad = id_data.animation_data or id_data.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(f"{id_data.name}_act")
    act = ad.action
    slot = ad.action_slot
    if slot is None:
        slot = act.slots.new(id_type=id_data.id_type, name=id_data.name)
        ad.action_slot = slot
    cb = anim_utils.action_ensure_channelbag_for_slot(act, slot)
    return _fc_write(cb, path, idx, group, frames, vals, interp)


def ensure_action(rig, name):
    ad = rig.animation_data or rig.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(name)
    return ad.action


# ============================================================================================ mocap
def retarget_samples(rig, clip, src_range=None, foot_lock=True, in_place=False, face="start"):
    import mocap
    src, _ = mocap.load_clip(clip)
    act = mocap.retarget(src, rig, start_frame=1, fps=FPS, src_range=src_range, foot_lock=foot_lock,
                         in_place=in_place, face=face)
    s = sample_action(act, rig)
    rig.animation_data.action = None
    for pb in rig.pose.bones:
        pb.location = (0, 0, 0)
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.rotation_euler = (0, 0, 0)
    bpy.data.actions.remove(act)
    return s


def sample_action(act, rig):
    import mocap
    f0, f1 = mocap.clip_range(act)
    frames = list(range(f0, f1 + 1))
    chans = {}
    for fc in mocap.fcurves(act):
        chans[(fc.data_path, fc.array_index)] = [fc.evaluate(f) for f in frames]
    Q, L = {}, None
    for (p, i) in chans:
        if p.endswith("rotation_quaternion") and i == 0:
            b = p.split('"')[1]
            Q[b] = [Quaternion([chans[(p, j)][k] for j in range(4)]) for k in range(len(frames))]
    lp = 'pose.bones["root"].location'
    if (lp, 0) in chans:
        L = [Vector([chans[(lp, j)][k] for j in range(3)]) for k in range(len(frames))]
    return dict(frames=frames, Q=Q, L=L)


def hand_pose_quats(rig, pose, sides=("L", "R")):
    import tripo_rig as TR
    keep = {pb.name: (pb.rotation_mode, pb.rotation_quaternion.copy()) for pb in rig.pose.bones if pb.name.startswith("finger")}
    TR.hand_pose(rig, pose, sides)
    out = {pb.name: pb.rotation_quaternion.copy() for pb in rig.pose.bones
           if pb.name.startswith("finger") and pb.name[-1] in sides}
    for n, (m, q) in keep.items():
        rig.pose.bones[n].rotation_quaternion = q
    return out


# ============================================================================================ IK
def ctrl_empty(name, coll, size=0.05, kind="SPHERE"):
    e = bpy.data.objects.get(name)
    if e is None:
        e = bpy.data.objects.new(name, None)
        coll.objects.link(e)
    e.empty_display_type = kind
    e.empty_display_size = size
    e.rotation_mode = "QUATERNION"
    return e


def add_ik(rig, end_bone, target, pole, chain=4, name="IK", lock_twist=()):
    pb = rig.pose.bones[end_bone]
    c = pb.constraints.new("IK")
    c.name = name
    c.target = target
    c.pole_target = pole
    c.chain_count = chain
    c.use_tail = True
    c.use_stretch = False
    c.iterations = 200
    for b in lock_twist:
        p = rig.pose.bones[b]
        p.lock_ik_x = p.lock_ik_y = p.lock_ik_z = True
    return c


def calibrate_pole(rig, c, mid_bone, root_bone, target, pole, test_target, test_pole):
    """Choose the pole_angle that puts `mid_bone`'s head (knee/elbow) on the pole side of the plane
    through the chain root, the target and the pole. Positions in world space."""
    vl = bpy.context.view_layer
    target.matrix_world = Matrix.Translation(test_target)
    pole.matrix_world = Matrix.Translation(test_pole)
    mw = rig.matrix_world

    def err(a):
        c.pole_angle = a
        vl.update()
        k = mw @ rig.pose.bones[mid_bone].head
        r = mw @ rig.pose.bones[root_bone].head
        t = Vector(test_target)
        p = Vector(test_pole)
        axis = (t - r).normalized()
        dk = (k - r) - axis * (k - r).dot(axis)
        dp = (p - r) - axis * (p - r).dot(axis)
        if dk.length < 1e-5 or dp.length < 1e-5:
            return 10.0
        return dk.normalized().angle(dp.normalized())
    best = min((err(math.radians(a)), a) for a in range(-180, 180, 10))
    a0 = best[1]
    best = min((err(math.radians(a0 + d)), a0 + d) for d in range(-10, 11, 1))
    c.pole_angle = math.radians(best[1])
    return best


def key_matrix(obj, frames, mats, step=1):
    """Key world-space loc + quaternion rotation for an unparented object."""
    fr = list(frames)
    locs = [m.to_translation() for m in mats]
    qs = [m.to_quaternion() for m in mats]
    for i in range(1, len(qs)):
        if qs[i].dot(qs[i - 1]) < 0:
            qs[i] = -qs[i]
    obj.rotation_mode = "QUATERNION"
    for i in range(3):
        write_curve(obj, "location", i, fr, [v[i] for v in locs], group="loc")
    for i in range(4):
        write_curve(obj, "rotation_quaternion", i, fr, [q[i] for q in qs], group="rot")


def key_influence(con_owner_path_obj, data_path, frames, vals):
    return write_curve(con_owner_path_obj, data_path, 0 if False else -1, frames, vals)


# ============================================================================================ face
def write_face(rig, ctrl_vals, frames, step=1):
    """ctrl_vals: {control: list of values per frame (index frame-1)}; eye: ('look', [(x,z)...])."""
    from mocap import _channelbag
    act = ensure_action(rig, rig.name + "_act")
    cb = _channelbag(act, rig)
    fr = list(range(1, frames + 1, step))
    if fr[-1] != frames:
        fr.append(frames)
    for k, vals in ctrl_vals.items():
        if k == "_look":
            hh = rig.get("head_h", 0.25)
            for i, ax in ((0, 0), (1, 1)):
                _fc_write(cb, 'pose.bones["eye_target"].location', i, "eye_target", fr,
                          [vals[f - 1][ax] * 0.25 * hh for f in fr])
            continue
        _fc_write(cb, f'pose.bones["face"]["{k}"]', -1 if False else 0, "face", fr, [vals[f - 1] for f in fr])


# ============================================================================================ goals
def goal_rig(name, coll, sources):
    """An unparented 'goal' empty blended from several source objects by Copy Transforms constraints
    (first at influence 1, later ones keyed). Returns (goal, {src_name: constraint})."""
    g = ctrl_empty(name, coll, 0.04, "PLAIN_AXES")
    cons = {}
    for i, s in enumerate(sources):
        c = g.constraints.new("COPY_TRANSFORMS")
        c.name = "from_" + s.name
        c.target = s
        c.influence = 1.0 if i == 0 else 0.0
        cons[s.name] = c
    return g, cons


def bone_child(name, coll, rig, bone, world_pos, world_rot=None, size=0.03):
    """Empty parented to a bone, placed at an armature-REST-space position / rotation (rig at its rest
    object transform is NOT assumed: positions are given in armature space)."""
    e = ctrl_empty(name, coll, size, "SPHERE")
    e.parent = rig
    e.parent_type = "BONE"
    e.parent_bone = bone
    b = rig.data.bones[bone]
    tailm = b.matrix_local @ Matrix.Translation((0, b.length, 0))
    m = Matrix.Translation(world_pos) @ (world_rot.to_4x4() if world_rot is not None else Matrix.Identity(4))
    e.matrix_parent_inverse = Matrix.Identity(4)
    e.matrix_basis = tailm.inverted() @ m
    return e


def wrist_rot(rig, side, fingers_dir, palm_dir):
    """Armature-space wrist bone rotation whose fingers point along fingers_dir and palm faces palm_dir
    (both armature-space vectors)."""
    bones = rig.data.bones
    S = side
    sg = 1 if S == "L" else -1
    w = bones["wrist." + S]
    f_r = (bones["finger3-1." + S].head_local - w.head_local).normalized()
    kn = bones["finger2-1." + S].head_local - bones["finger5-1." + S].head_local
    dr = bones["finger3-1." + S].head_local - w.head_local
    n_r = (-sg * kn.cross(dr)).normalized()

    def frame(a, b):
        a = a.normalized()
        b = (b - a * b.dot(a)).normalized()
        return Matrix((a, b, a.cross(b))).transposed()
    M = frame(Vector(fingers_dir), Vector(palm_dir)) @ frame(f_r, n_r).inverted()
    return M @ w.matrix_local.to_3x3().normalized()


def hand_offsets(rig, side):
    """Rest-space vectors from the wrist head to the palm centre, as (fingers, palm-normal) components."""
    bones = rig.data.bones
    S = side
    sg = 1 if S == "L" else -1
    w = bones["wrist." + S].head_local
    f = bones["finger3-1." + S].head_local
    kn = bones["finger2-1." + S].head_local - bones["finger5-1." + S].head_local
    n = (-sg * kn.cross(f - w)).normalized()
    return (f - w).length, n


# ============================================================================================ walker
def yaw_of(d):
    """Rig object Z rotation for a world heading vector d (rig faces local -Y)."""
    return math.atan2(d.x, -d.y)


class Path:
    """Polyline in XY with arc-length parametrisation."""

    def __init__(self, pts):
        self.p = [Vector((p[0], p[1])) for p in pts]
        self.s = [0.0]
        for a, b in zip(self.p, self.p[1:]):
            self.s.append(self.s[-1] + (b - a).length)
        self.L = self.s[-1]

    def at(self, s):
        s = min(self.L, max(0.0, s))
        for i in range(len(self.p) - 1):
            if s <= self.s[i + 1] or i == len(self.p) - 2:
                seg = self.s[i + 1] - self.s[i]
                t = 0 if seg < 1e-9 else (s - self.s[i]) / seg
                return self.p[i].lerp(self.p[i + 1], t)

    def dir(self, s, h=0.25):
        a = self.at(max(0.0, s - h))
        b = self.at(min(self.L, s + h))
        d = b - a
        return d.normalized() if d.length > 1e-6 else Vector((0, 1))


def walk(path, f0, f1, floor_fn, step_len=0.6, width=0.11, first="L", accel=0.3, smooth_path=0.5,
         heading=None, end_heading=None, start_feet=None, swing_frac=0.42, lift=0.09, ankle_h=0.09):
    """Footstep walk along `path` (Path) from frame f0 to f1 (ease in/out speed).
    Returns dict per frame f: anchor (Vector3, z=0), yaw, feet {L,R: (pos Vector3, yaw, pitch)},
    planted {L,R: bool}. Heading follows the path unless `heading` (fixed world dir) is given; the final
    stance turns to end_heading if given."""
    n_f = f1 - f0
    L = path.L

    def s_of(f):          # arc length at frame f: trapezoid speed profile (accel fraction ramps)
        t = min(1.0, max(0.0, (f - f0) / max(1, n_f)))
        a = accel
        vm = 1.0 / (1.0 - a)
        if t < a:
            p = 0.5 * vm * t * t / a
        elif t <= 1 - a:
            p = 0.5 * vm * a + vm * (t - a)
        else:
            p = 1 - 0.5 * vm * (1 - t) ** 2 / a
        return L * p

    def f_of(s):          # inverse by bisection
        lo, hi = f0, f1
        for _ in range(40):
            m = (lo + hi) / 2
            if s_of(m) < s:
                lo = m
            else:
                hi = m
        return (lo + hi) / 2

    n = max(1, int(math.ceil(L / step_len)))
    dl = L / n

    def hdg(s):
        if heading is not None:
            return Vector(heading).to_2d().normalized()
        d = path.dir(s, smooth_path)
        return d

    def plant(s, side):
        p = path.at(s)
        d = hdg(s)
        right = Vector((d.y, -d.x))
        sg = -1 if side == "L" else 1      # character's left = -right
        q = p + right * (sg * width)
        return Vector((q.x, q.y, floor_fn(q.x, q.y) + ankle_h)), yaw_of(d)

    other = "R" if first == "L" else "L"
    # plants: initial stance, then alternating swings
    plants = {"L": [], "R": []}      # list of (land_frame, lift_frame, pos, yaw)
    for side in ("L", "R"):
        if start_feet and side in start_feet:
            pos, yw = start_feet[side]
        else:
            pos, yw = plant(0.0, side)
        plants[side].append((f0 - 1e6, None, pos, yw))
    swings = []
    for j in range(1, n + 2):
        side = first if j % 2 == 1 else other
        s_land = min(L, j * dl)
        s_mid = (j - 1) * dl
        a = max(0.0, s_mid - swing_frac * dl) if j > 1 else 0.0
        b = min(L, s_mid + swing_frac * dl) if j <= n else L
        if j == n + 1:                         # trailing foot comes alongside at the end
            a = max(0.0, L - 0.8 * dl)
            b = L
            s_land = L
        fa, fb = f_of(a), f_of(b)
        if j == 1:
            fa = f0 + 2
            fb = max(fb, fa + 8)
        if j == n + 1:
            fb = max(fb, f1 - 2)
            fa = min(fa, fb - 8)
        pos, yw = plant(s_land, side)
        if j == n + 1 and end_heading is not None:
            d = Vector(end_heading).to_2d().normalized()
            p = path.at(L)
            right = Vector((d.y, -d.x))
            sg = -1 if side == "L" else 1
            q = p + right * (sg * width)
            pos, yw = Vector((q.x, q.y, floor_fn(q.x, q.y) + ankle_h)), yaw_of(d)
        swings.append((side, fa, fb, pos, yw))
    if end_heading is not None and len(swings) >= 2:
        # the last non-trailing landing also squares up
        side, fa, fb, pos, yw = swings[-2]
        d = Vector(end_heading).to_2d().normalized()
        p = path.at(L)
        right = Vector((d.y, -d.x))
        sg = -1 if side == "L" else 1
        q = p + right * (sg * width)
        swings[-2] = (side, fa, fb, Vector((q.x, q.y, floor_fn(q.x, q.y) + ankle_h)), yaw_of(d))
    out = {}
    cur = {s: (plants[s][0][2], plants[s][0][3]) for s in ("L", "R")}
    sw_by = {"L": [], "R": []}
    for side, fa, fb, pos, yw in swings:
        sw_by[side].append((fa, fb, pos, yw))
    for f in range(int(f0), int(f1) + 1):
        feet, planted = {}, {}
        for side in ("L", "R"):
            p0, y0 = (plants[side][0][2], plants[side][0][3])
            res = None
            for fa, fb, pos, yw in sw_by[side]:
                if f >= fb:
                    p0, y0 = pos, yw
                    continue
                if fa <= f < fb:
                    u = (f - fa) / max(1e-6, fb - fa)
                    us = smooth(u)
                    hor = p0.lerp(pos, smoother(u))
                    dz = pos.z - p0.z
                    if dz < 0:
                        zb = p0.z + dz * (u ** 2.2)
                    else:
                        zb = p0.z + dz * (u ** 0.45)
                    z = zb + (lift + 0.6 * abs(dz)) * math.sin(math.pi * u) ** 1.2
                    ya = y0 + (((yw - y0 + math.pi) % (2 * math.pi)) - math.pi) * us
                    pitch = 18.0 * math.sin(math.pi * min(1, u * 1.6)) * (1 - u) - 8.0 * math.sin(math.pi * u) * u
                    res = (Vector((hor.x, hor.y, z)), ya, pitch)
                    planted[side] = False
                break
            if res is None:
                res = (p0, y0, 0.0)
                planted[side] = True
            feet[side] = res
        s = s_of(f)
        p = path.at(s)
        d = hdg(s)
        if f >= f1 - 6 and end_heading is not None:
            w = (f - (f1 - 6)) / 6.0
            d = d.lerp(Vector(end_heading).to_2d().normalized(), smooth(w)).normalized()
        out[f] = dict(anchor=Vector((p.x, p.y, 0.0)), yaw=yaw_of(d), feet=feet, planted=planted, s=s)
    return out


def hips_for_feet(anchor, yaw, feet, leg_len, hip_h, ankle_h, lean_fwd=0.0, planted=None, prev=None):
    """World hip-centre position for a walking frame: over the anchor, as high as the planted feet allow."""
    hip = Vector((anchor.x, anchor.y, 0.0))
    d = Vector((math.sin(yaw), -math.cos(yaw), 0.0))
    hip += d * lean_fwd
    fl = sum((feet[s][0].z for s in ("L", "R"))) / 2.0
    z = fl - ankle_h + hip_h
    for s in ("L", "R"):
        p = feet[s][0]
        if planted is not None and not planted.get(s, True):
            continue
        hd = math.hypot(p.x - hip.x, p.y - hip.y)
        reach = leg_len * 0.985
        if hd < reach:
            z = min(z, p.z + math.sqrt(reach * reach - hd * hd))
    hip.z = z
    return hip
