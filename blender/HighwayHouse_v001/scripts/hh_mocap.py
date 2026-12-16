"""CMU mocap (codepawl/cmu-mocap-glb, engine tier, UE-mannequin skeleton, 60 fps) retargeted onto the
auto-rigged characters (mixamo names). World-space rotation deltas with rest-pose alignment (T-pose source,
A-pose target), in-place: the root follows OUR path/yaw, the clip supplies the body motion.
Limbs driven by a clip switch their IK off for that range (hands that hold props keep IK)."""
import bpy, math, os
from mathutils import Vector, Matrix, Quaternion
from hh_common import fcurves, ROOT

CMU = os.path.join(ROOT, "assets", "cmu")
B = "mixamorig:"
MAP = {
    "pelvis": "Hips", "spine_01": "Spine", "spine_02": "Spine1", "spine_03": "Spine2", "neck_01": "Neck", "Head": "Head",
    "clavicle_l": "LeftShoulder", "upperarm_l": "LeftArm", "lowerarm_l": "LeftForeArm", "hand_l": "LeftHand",
    "clavicle_r": "RightShoulder", "upperarm_r": "RightArm", "lowerarm_r": "RightForeArm", "hand_r": "RightHand",
    "thigh_l": "LeftUpLeg", "calf_l": "LeftLeg", "foot_l": "LeftFoot", "ball_l": "LeftToeBase",
    "thigh_r": "RightUpLeg", "calf_r": "RightLeg", "foot_r": "RightFoot", "ball_r": "RightToeBase",
}
CHAINS = {
    "legs": ["LeftUpLeg", "LeftLeg", "LeftFoot", "LeftToeBase", "RightUpLeg", "RightLeg", "RightFoot", "RightToeBase"],
    "armL": ["LeftShoulder", "LeftArm", "LeftForeArm", "LeftHand"],
    "armR": ["RightShoulder", "RightArm", "RightForeArm", "RightHand"],
    "spine": ["Spine", "Spine1", "Spine2", "Neck", "Head"],
}
_CLIPS = {}

class Clip:
    def __init__(self, name):
        self.name = name
        path = os.path.join(CMU, name + ".glb")
        sc = bpy.data.scenes.new("mocap_" + name[:20]); sc.render.fps = 60
        before = set(bpy.data.objects)
        cur = bpy.context.scene
        keep = (cur.frame_start, cur.frame_end, cur.frame_current, cur.render.fps)
        cur.render.fps = 60
        bpy.ops.import_scene.gltf(filepath=path)
        cur.frame_start, cur.frame_end = keep[0], keep[1]; cur.render.fps = keep[3]
        cur.frame_set(keep[2])
        new = [o for o in bpy.data.objects if o not in before]
        for o in new:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            sc.collection.objects.link(o)
        self.arm = [o for o in new if o.type == "ARMATURE"][0]
        for o in new:     # drop the mannequin meshes, keep the skeleton
            if o.type == "MESH":
                bpy.data.objects.remove(o)
        self.scene = sc
        act = self.arm.animation_data.action
        self.f0, self.f1 = int(act.frame_range[0]), int(act.frame_range[1])
        self.rest = {n: (self.arm.matrix_world @ self.arm.data.bones[n].matrix_local).to_quaternion() for n in MAP}
        self.rest_dir = {n: (self.arm.matrix_world.to_3x3() @ (self.arm.data.bones[n].tail_local - self.arm.data.bones[n].head_local)).normalized() for n in MAP}
        self.cache = {}
        self.hip_h = (self.arm.matrix_world @ self.arm.data.bones["pelvis"].head_local).z

    def _setup_fk(self):
        A = self.arm
        self.Mw = A.matrix_world.copy()
        fc = {}
        for c in fcurves(A):
            dp = c.data_path
            if dp.startswith('pose.bones["'):
                bn = dp.split('"')[1]; prop = dp.split(".")[-1]
                fc.setdefault(bn, {}).setdefault(prop, {})[c.array_index] = c
        self.fc = fc
        self.order = []
        def walk(b):
            self.order.append(b.name)
            for ch in b.children:
                walk(ch)
        for b in A.data.bones:
            if b.parent is None:
                walk(b)
        self.restM = {b.name: b.matrix_local.copy() for b in A.data.bones}
        self.par = {b.name: (b.parent.name if b.parent else None) for b in A.data.bones}

    def _basis(self, bn, f):
        d = self.fc.get(bn, {})
        loc = Vector([d["location"][i].evaluate(f) if "location" in d and i in d["location"] else 0.0 for i in range(3)])
        if "rotation_quaternion" in d:
            q = Quaternion([d["rotation_quaternion"][i].evaluate(f) if i in d["rotation_quaternion"] else (1.0 if i == 0 else 0.0) for i in range(4)])
            q.normalize()
        else:
            q = Quaternion()
        return Matrix.Translation(loc) @ q.to_matrix().to_4x4()

    def fk(self, f):
        if not hasattr(self, "fc"):
            self._setup_fk()
        M = {}
        for bn in self.order:
            p = self.par[bn]
            if p is None:
                M[bn] = self.restM[bn] @ self._basis(bn, f)
            else:
                M[bn] = M[p] @ (self.restM[p].inverted() @ self.restM[bn]) @ self._basis(bn, f)
        return {k: self.Mw @ v for k, v in M.items()}

    def sample(self, f):
        """World rotations with the heading removed + pelvis offset over the root, at source frame f."""
        fi = int(round(f))
        if fi in self.cache:
            return self.cache[fi]
        W = self.fk(fi)
        yaw = self.heading(fi)
        Ryi = Quaternion((0, 0, 1), yaw).inverted()
        rots = {n: Ryi @ W[n].to_quaternion() for n in MAP}
        pel = W["pelvis"].translation; rp = W["root"].translation
        off = Ryi @ (pel - rp)
        out = (rots, off, rp.copy(), yaw)
        self.cache[fi] = out
        return out

    def _pose_at(self, fi):
        W = self.fk(fi)
        return W["root"].translation.copy(), W["thigh_l"].translation - W["thigh_r"].translation

    def heading(self, fi):
        """Facing yaw (0 = -Y) from the hips' left vector averaged over +-30 frames (pelvis sway removed)."""
        if not hasattr(self, "_hcache"):
            self._hcache = {}
        if fi in self._hcache:
            return self._hcache[fi]
        acc = Vector((0, 0, 0))
        for k in range(-30, 31, 10):
            f = max(self.f0, min(self.f1, fi + k))
            acc += self._pose_at(f)[1]
        left = acc.normalized()
        fw = Vector((left.y, -left.x, 0))
        yaw = math.atan2(fw.x, -fw.y)
        self._hcache[fi] = yaw
        return yaw

    def speed(self, a, b):
        """Average ground speed (m/frame) of the root between source frames a..b."""
        pa = self._pose_at(a)[0]; pb = self._pose_at(b)[0]
        return (pb - pa).to_2d().length / max(1, (b - a))

def clip(name):
    if name not in _CLIPS:
        _CLIPS[name] = Clip(name)
    return _CLIPS[name]

ARM_OUT = 14.0

def _swing(a, b):
    return a.rotation_difference(b)

def apply(actor, name, dst_f0, dst_f1, src_f0, path, yaw_fn, z_fn=None, chains=("legs", "armL", "armR", "spine"),
          speed=None, step=1, hip_scale=None, blend=6):
    """Drive actor (hh_anim.Actor) with a clip over [dst_f0, dst_f1].
    path(f)->Vector xy of the pelvis on the ground; yaw_fn(f)->deg (0 = facing -Y). speed: source frames per target
    frame (None = match the path speed to the clip's ground speed)."""
    C = clip(name)
    rig = actor.rig
    zf = z_fn or (lambda x, y: 0.0)
    if speed is None:
        dist = (path(dst_f1) - path(dst_f0)).to_2d().length
        if dist < 0.05:
            speed = 1.0
        else:
            vs = C.speed(src_f0, min(C.f1, src_f0 + 240))
            speed = max(0.4, min(2.0, (dist / max(1, dst_f1 - dst_f0)) / max(1e-4, vs)))
    bones = []
    for ch in chains:
        bones += CHAINS[ch]
    BN = rig.data.bones
    trest = {}
    for s, t in MAP.items():
        bn = BN[B + t]
        trest[t] = bn.matrix_local.to_quaternion()
    # rest alignment: target rest direction -> source rest direction (world), per bone
    Q_off = {}
    for s, t in MAP.items():
        bn = BN[B + t]
        dT = (bn.tail_local - bn.head_local).normalized()
        Q_off[t] = _swing(dT, C.rest_dir[s])
    hip_s = hip_scale or (actor.hips0.z / C.hip_h)
    order = ["Hips"] + bones
    parent = {B + t: (BN[B + t].parent.name if BN[B + t].parent else None) for t in MAP.values()}
    for i, f in enumerate(range(dst_f0, dst_f1 + 1, step)):
        sf = src_f0 + (f - dst_f0) * speed
        if sf > C.f1:
            sf = C.f1
        rots, off, _, _ = C.sample(sf)
        p = path(f); yw = math.radians(yaw_fn(f))
        G = Quaternion((0, 0, 1), yw)
        world = {}
        for s, t in MAP.items():
            world[t] = G @ rots[s] @ C.rest[s].inverted() @ Q_off[t] @ trest[t]
        # our scanned bodies are bulkier than the mocap actor: swing the upper arms out (about the facing axis) so
        # sleeves clear the jacket (client fault: arms through the body). Forearm/hand keep their world rotation.
        Fw = G @ Vector((0, -1, 0))
        for t, sg in (("LeftArm", 1), ("RightArm", -1)):
            if t in world:
                world[t] = Quaternion(Fw, math.radians(ARM_OUT) * sg) @ world[t]
        # hips position: our path + the clip's lateral sway/bob (scaled)
        o = G @ (off * hip_s)
        hp = Vector((p.x + o.x * 0.5, p.y + o.y * 0.5, zf(p.x, p.y) + o.z))
        # local basis rotations, top-down
        wcur = {}
        for t in ["Hips"] + [b for b in bones]:
            pbn = B + t
            bn = BN[pbn]
            par = bn.parent
            Rrest = bn.matrix_local.to_quaternion()
            if par is not None and par.name.startswith(B):
                pt = par.name[len(B):]
                Rp = wcur.get(pt) or world.get(pt)
                Rprest = par.matrix_local.to_quaternion()
                rel = Rprest.inverted() @ Rrest
                basis = rel.inverted() @ Rp.inverted() @ world[t]
            else:
                basis = Rrest.inverted() @ world[t]
            wcur[t] = world[t]
            pb = rig.pose.bones[pbn]
            pb.rotation_quaternion = basis
            pb.keyframe_insert("rotation_quaternion", frame=f, group=pbn)
        pbh = rig.pose.bones[B + "Hips"]
        bnh = BN[B + "Hips"]
        pbh.location = bnh.matrix_local.to_3x3().inverted() @ (hp - bnh.head_local)
        pbh.keyframe_insert("location", frame=f, group=B + "Hips")
    # IK off for the driven limbs inside the range (short blends at the ends)
    def infl(con, a, b):
        for fr, v in ((a - blend, 1.0), (a, 0.0), (b, 0.0), (b + blend, 1.0)):
            con.influence = v; con.keyframe_insert("influence", frame=fr)
    lim = []
    if "legs" in chains:
        lim += [("LeftLeg", "IK"), ("RightLeg", "IK"), ("LeftFoot", "COPY_ROTATION"), ("RightFoot", "COPY_ROTATION")]
    if "armL" in chains:
        lim += [("LeftForeArm", "IK"), ("LeftHand", "COPY_ROTATION")]
    if "armR" in chains:
        lim += [("RightForeArm", "IK"), ("RightHand", "COPY_ROTATION")]
    for bname, ctype in lim:
        for con in rig.pose.bones[B + bname].constraints:
            if con.type == ctype:
                infl(con, dst_f0, dst_f1)
    return speed

def fix_influence_interp(rig):
    for fc in fcurves(rig):
        if fc.data_path.endswith(".influence"):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
