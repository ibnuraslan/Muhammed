"""VEYR seq01 animation library (Blender, headless).

Pose solver for the 22-bone final rigs (02_Characters/final): every pose is described in the character's own frame
(faces +X, left = +Y, armature space) as bone -> aim direction, plus extra rotations about world axes.  The solver
computes pose-bone matrices analytically (no depsgraph round trips), so we can key hundreds of poses quickly.

On top of that:
  * walk(): procedural walk cycle with analytic two-bone leg IK -> real foot plants (stance foot fixed in space),
    heel strike / toe off, hip bob + sway, counter-rotating chest, arm swing.
  * arm_ik(): put a hand at a point (coins, reaching, hugging).
  * Face: blink / brows / smile / jaw driven via the `face` bone custom props; lip-sync from audio RMS.
  * Atmosphere: fog-volume noise drift, rain jitter.
Everything is keyed on twos (every 2nd frame, constant interpolation) - the film is animated on twos.
"""
import os, math, random, wave, struct, subprocess
import bpy
from mathutils import Vector, Matrix, Quaternion

R = math.radians
HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
FINAL = os.path.join(FILM, "02_Characters", "final")
ORDER = ["root", "hips", "spine", "chest", "neck", "head", "face"] + \
    [f"{b}.{s}" for s in "LR" for b in ("shoulder", "upper_arm", "forearm", "hand", "thigh", "shin", "foot", "toe")]
FACE_KEYS = ["jaw_open", "mouth_wide", "mouth_O", "smile", "sad", "brows_up", "brows_down", "blink_L", "blink_R"]
STEP = 2   # on twos


def sg(s):
    return 1 if s == "L" else -1


def smooth(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def vlerp(a, b, t):
    return Vector(a).lerp(Vector(b), t)


# ------------------------------------------------------------------ loading
def load_hero(name, coll, tag=None, decimate=None):
    """append the character collection as real, independent objects (own armature + mesh data copy)"""
    tag = tag or name
    with bpy.data.libraries.load(os.path.join(FINAL, name + ".blend"), link=False) as (a, b):
        b.collections = [c for c in a.collections if c.upper() == name.upper()]
    src = b.collections[0]
    rig = next(o for o in src.objects if o.type == "ARMATURE")
    mesh = next(o for o in src.objects if o.type == "MESH")
    for o in list(src.objects):
        coll.objects.link(o)
    rig.name = f"{tag}_rig"; mesh.name = tag
    if decimate:
        d = mesh.modifiers.new("lod", "DECIMATE"); d.ratio = decimate
        # keep armature first
        while mesh.modifiers[0].name != "lod" and False: pass
    bpy.data.collections.remove(src)
    rig.animation_data_create(); mesh.data.update()
    return rig, mesh


def clone_rig(rig, mesh, coll, tag, decimate=None):
    """extra copy of a loaded character (own rig -> own animation, shared mesh data)"""
    r2 = rig.copy(); r2.data = rig.data; coll.objects.link(r2); r2.name = f"{tag}_rig"
    m2 = mesh.copy(); coll.objects.link(m2); m2.name = tag; m2.parent = r2
    for md in m2.modifiers:
        if md.type == "ARMATURE": md.object = r2
    if decimate and not any(md.type == "DECIMATE" for md in m2.modifiers):
        d = m2.modifiers.new("lod", "DECIMATE"); d.ratio = decimate
    r2.animation_data_clear(); r2.animation_data_create()
    return r2, m2


# ------------------------------------------------------------------ pose solver
class Rig:
    def __init__(self, rig, mesh=None):
        self.ob = rig; self.mesh = mesh
        B = rig.data.bones
        self.rest = {b.name: b.matrix_local.copy() for b in B}
        self.parent = {b.name: (b.parent.name if b.parent else None) for b in B}
        self.head = {b.name: b.head_local.copy() for b in B}
        self.tail = {b.name: b.tail_local.copy() for b in B}
        self.len = {b.name: b.length for b in B}
        self.H = float(mesh.get("height_m", 1.7)) if mesh else 1.7
        self.order = [n for n in ORDER if n in self.rest]
        # leg/arm data
        self.L1 = {s: (self.tail[f"thigh.{s}"] - self.head[f"thigh.{s}"]).length for s in "LR"}
        self.L2 = {s: (self.tail[f"shin.{s}"] - self.head[f"shin.{s}"]).length for s in "LR"}
        self.A1 = {s: (self.tail[f"upper_arm.{s}"] - self.head[f"upper_arm.{s}"]).length for s in "LR"}
        self.A2 = {s: (self.tail[f"forearm.{s}"] - self.head[f"forearm.{s}"]).length for s in "LR"}
        self.ankle = {s: self.head[f"foot.{s}"].copy() for s in "LR"}
        self.hipj = {s: self.head[f"thigh.{s}"].copy() for s in "LR"}
        self.footvec = {s: (self.tail[f"foot.{s}"] - self.head[f"foot.{s}"]) for s in "LR"}
        self.fcurves_cache = None

    def solve(self, P):
        """P: dict with optional 'root' (Vector loc offset), 'root_rot' (deg yaw), and bone -> op or list of ops.
        op = Vector-like aim direction | ('lean', deg) | ('rot', axis, deg) [world-axis rotation about the bone head]
        | ('turn', deg) [yaw about +Z] | ('nod', deg) [about +Y: + = forward/down] | ('tilt', deg) [about +X].
        Returns {bone: matrix_basis} and the posed armature-space matrices."""
        mats, basis = {}, {}
        for n in self.order:
            rest = self.rest[n]; p = self.parent[n]
            if p:
                cur = mats[p] @ self.rest[p].inverted() @ rest
            else:
                cur = rest.copy()
                if "@yaw" in P:
                    h = cur.translation.copy()
                    cur = Matrix.Translation(h) @ Matrix.Rotation(R(P["@yaw"]), 4, "Z") @ Matrix.Translation(-h) @ cur
                if "@root" in P:
                    cur = Matrix.Translation(Vector(P["@root"])) @ cur
            ops = P.get(n)
            if ops is not None:
                ops = _flat(ops)
                for op in ops:
                    h = cur.translation.copy()
                    if isinstance(op, tuple) and isinstance(op[0], str):
                        k = op[0]
                        if k == "lean": q = Quaternion((0, 1, 0), R(op[1]))
                        elif k == "nod": q = Quaternion((0, 1, 0), R(op[1]))
                        elif k == "turn": q = Quaternion((0, 0, 1), R(op[1]))
                        elif k == "tilt": q = Quaternion((1, 0, 0), R(op[1]))
                        elif k == "rot": q = Quaternion(Vector(op[1]).normalized(), R(op[2]))
                        else: continue
                    else:
                        d = Vector(op)
                        if d.length < 1e-6: continue
                        y = cur.col[1].xyz.normalized()
                        q = y.rotation_difference(d.normalized())
                    cur = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ cur
            mats[n] = cur
            if p:
                basis[n] = (mats[p] @ self.rest[p].inverted() @ rest).inverted() @ cur
            else:
                basis[n] = rest.inverted() @ cur
        return basis, mats

    def key(self, P, frame, face=None):
        basis, mats = self.solve(P)
        pbs = self.ob.pose.bones
        for n, m in basis.items():
            pb = pbs[n]
            loc, rot, sc = m.decompose()
            pb.rotation_mode = "QUATERNION"
            # keep quaternion continuity
            prev = pb.get("_q")
            if prev is not None:
                pq = Quaternion(prev)
                if pq.dot(rot) < 0: rot = -rot
            pb["_q"] = list(rot)
            pb.rotation_quaternion = rot; pb.location = loc
            pb.keyframe_insert("rotation_quaternion", frame=frame, group=n)
            pb.keyframe_insert("location", frame=frame, group=n)
        if face:
            self.key_face(face, frame)
        return mats

    def key_face(self, face, frame):
        pb = self.ob.pose.bones["face"]
        for k in FACE_KEYS:
            pb[k] = float(face.get(k, 0.0))
            pb.keyframe_insert(f'["{k}"]', frame=frame, group="face")

    def finish(self, constant=True):
        ad = self.ob.animation_data
        if not ad or not ad.action: return
        for fc in iter_fcurves(ad.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT" if constant else "BEZIER"
        for pb in self.ob.pose.bones:
            if "_q" in pb: del pb["_q"]

    # ---------------- IK helpers (armature space)
    def leg_dirs(self, s, hip, ankle, fwd=Vector((1, 0, 0)), toe_angle=0.0):
        L1, L2 = self.L1[s], self.L2[s]
        d = ankle - hip; dist = d.length
        dist = min(dist, (L1 + L2) * 0.999); dist = max(dist, abs(L1 - L2) + 1e-3)
        u = d.normalized()
        a = (L1 * L1 - L2 * L2 + dist * dist) / (2 * dist); h = math.sqrt(max(0.0, L1 * L1 - a * a))
        f = (fwd - fwd.dot(u) * u)
        f = f.normalized() if f.length > 1e-6 else Vector((1, 0, 0))
        knee = hip + u * a + f * h
        ank = hip + u * dist
        fv = self.footvec[s].copy()
        fv = Matrix.Rotation(R(toe_angle), 3, Vector((0, 1, 0))) @ fv     # + toe_angle -> toes down (heel up)
        return {f"thigh.{s}": knee - hip, f"shin.{s}": ank - knee, f"foot.{s}": fv, f"toe.{s}": Vector((fv.x, 0, min(fv.z, 0) * 0.2))}

    def arm_dirs(self, s, shoulder, target, pole=Vector((0, 0, -1)), hand_dir=None):
        """two-segment arm IK to put the hand TIP at target.  Rigs whose upper_arm/forearm bones are short compared with
        the hand (Mara: the mesh forearm is skinned to the hand bone) get upper_arm+forearm as one straight segment."""
        A1, A2 = self.A1[s], self.A2[s]
        Hn = self.len[f"hand.{s}"]
        combine = A1 < 0.6 * Hn
        if combine:
            S1, S2 = A1 + A2, Hn * 0.95
        else:
            S1, S2 = A1, A2 + Hn * 0.9
        d = target - shoulder; dist = min(max(d.length, abs(S1 - S2) + 1e-3), (S1 + S2) * 0.999)
        u = d.normalized()
        a = (S1 * S1 - S2 * S2 + dist * dist) / (2 * dist); h = math.sqrt(max(0.0, S1 * S1 - a * a))
        f = (pole - pole.dot(u) * u)
        f = f.normalized() if f.length > 1e-6 else Vector((0, 0, -1))
        elbow = shoulder + u * a + f * h
        tip = shoulder + u * dist
        if combine:
            return {f"upper_arm.{s}": elbow - shoulder, f"forearm.{s}": elbow - shoulder,
                    f"hand.{s}": hand_dir if hand_dir is not None else tip - elbow}
        # conventional: elbow joint, forearm + hand roughly straight to the tip
        fa = tip - elbow
        hd = hand_dir if hand_dir is not None else fa
        return {f"upper_arm.{s}": elbow - shoulder, f"forearm.{s}": fa, f"hand.{s}": hd}

    def posed_point(self, P, bone, which="head"):
        _, mats = self.solve(P)
        m = mats[bone]
        return (m @ Vector((0, self.len[bone] if which == "tail" else 0, 0)))


def _flat(ops):
    if isinstance(ops, list) and not (len(ops) == 3 and all(isinstance(x, (int, float)) for x in ops)):
        out = []
        for o in ops: out += _flat(o)
        return out
    return [ops]


def iter_fcurves(action):
    try:
        for fc in action.fcurves: yield fc
        return
    except Exception:
        pass
    # Blender 5 layered actions
    for layer in action.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                for fc in cb.fcurves: yield fc


# ------------------------------------------------------------------ base poses
def base_pose(rig: Rig, tired=0.0):
    P = {}
    for s in "LR":
        P[f"upper_arm.{s}"] = (0.05, 0.22 * sg(s), -1); P[f"forearm.{s}"] = (0.18, 0.12 * sg(s), -1)
        P[f"hand.{s}"] = (0.15, 0.08 * sg(s), -1)
        P[f"thigh.{s}"] = (0, 0.03 * sg(s), -1); P[f"shin.{s}"] = (0, 0, -1)
        P[f"foot.{s}"] = rig.footvec[s].copy(); P[f"toe.{s}"] = (1, 0, 0)
    P["spine"] = (0.03 + 0.1 * tired, 0, 1); P["chest"] = (0.02 + 0.15 * tired, 0, 1)
    P["neck"] = (0.08 + 0.2 * tired, 0, 1); P["head"] = (0.02 + 0.1 * tired, 0, 1)
    return P


def stand_pose(rig: Rig, t=0.0, tired=0.0, breathe=1.0, weight=0.0):
    """idle stand with breathing; weight shift -1..1 (to L..R)"""
    P = base_pose(rig, tired)
    hipz = rig.head["hips"].z
    br = math.sin(t * 2 * math.pi / 3.6) * breathe
    P["@root"] = Vector((0, weight * 0.025 * rig.H, -0.004 * rig.H + 0.002 * br * rig.H))
    for s in "LR":
        hip = rig.hipj[s] + Vector(P["@root"]); ank = rig.ankle[s].copy()
        ank.y += 0.0
        P.update(rig.leg_dirs(s, hip, ank))
    P["chest"] = [P["chest"], ("nod", -1.2 * br)]
    for s in "LR":
        P[f"upper_arm.{s}"] = (0.05 + 0.01 * br, (0.22 + 0.01 * br) * sg(s), -1)
    return P


def walk_pose(rig: Rig, t, speed=1.0, stride=None, period=None, tired=0.0, phase=0.0, arm_amp=1.0, start=Vector((0, 0, 0)),
              bob=1.0, carry=None, look=0.0):
    """procedural walk; character advances along +X of its armature from `start`.
    speed: m/s (scaled for character height). Returns pose dict (root included) and world-ish root x."""
    H = rig.H
    stride = stride or 0.36 * H           # one step length
    period = period or (2 * stride / speed)   # seconds per 2 steps
    v = 2 * stride / period
    tt = t + phase * period
    p = (tt / period) % 1.0
    P = base_pose(rig, tired)
    hip0 = rig.head["hips"].z
    lowest = 0.03 * H * bob
    zb = -0.012 * H - lowest * 0.5 * (1 + math.cos(4 * math.pi * p)) * 0.6 + 0.004 * H
    sway = 0.012 * H * math.sin(2 * math.pi * p)          # toward stance foot
    x = v * t
    root = Vector(start) + Vector((x, sway, zb))
    P["@root"] = root
    P["@yaw"] = 4.0 * math.sin(2 * math.pi * p)      # pelvis yaw
    for s, off in (("L", 0.0), ("R", 0.5)):
        c = tt / period + off; k = math.floor(c); f = c - k
        def plant(kk):
            return v * period * (kk - off) - v * phase * period + 0.3 * stride * 2
        st = 0.6
        ank_rest = rig.ankle[s]
        if f < st:
            fx = plant(k); fz = ank_rest.z
            ta = 0.0 if f < st * 0.75 else 35 * ((f - st * 0.75) / (st * 0.25))   # heel lifts before toe-off
            if f < 0.08: ta = -12 * (1 - f / 0.08)                                  # heel strike, toes up
            fz += 0.06 * rig.len[f"foot.{s}"] * max(0, ta) / 35 * 3
        else:
            u = (f - st) / (1 - st); su = smooth(u)
            fx = lerp(plant(k), plant(k + 1), su)
            fz = ank_rest.z + 0.09 * H * 0.55 * math.sin(math.pi * u) ** 1.2
            ta = lerp(35, -12, smooth(u * 1.3))
        ankle = Vector((start[0] + fx + ank_rest.x, ank_rest.y + start[1], fz + start[2]))
        hip = rig.hipj[s].copy()
        # hip joint follows root + pelvis yaw
        rot = Matrix.Rotation(R(P["@yaw"]), 3, "Z")
        hip = rot @ (hip - Vector((rig.head["root"].x, 0, 0))) + Vector((rig.head["root"].x, 0, 0)) + root
        P.update(rig.leg_dirs(s, hip, ankle, toe_angle=ta))
    # arms swing opposite to legs (L arm forward when R leg forward: R leg forward around p=0.5)
    a = math.sin(2 * math.pi * p)
    for s in "LR":
        sw = (-a if s == "L" else a) * 0.45 * arm_amp
        if carry and s in carry: continue
        P[f"upper_arm.{s}"] = (math.sin(sw), 0.2 * sg(s), -math.cos(sw))
        fb = sw + 0.25 + 0.2 * max(0, sw)
        P[f"forearm.{s}"] = (math.sin(fb), 0.1 * sg(s), -math.cos(fb))
        P[f"hand.{s}"] = (math.sin(fb + 0.1), 0.06 * sg(s), -math.cos(fb + 0.1))
    P["chest"] = [P["chest"], ("turn", -6 * math.sin(2 * math.pi * p) * arm_amp)]
    P["head"] = [P["head"], ("turn", 4 * math.sin(2 * math.pi * p) + look)]
    return P, x


def blend_pose(rig: Rig, A, B, t):
    """blend two pose dicts by solving both and slerping basis matrices -> returns a 'basis' dict usable by key_basis"""
    ba, _ = rig.solve(A); bb, _ = rig.solve(B)
    out = {}
    for n in ba:
        la, ra, _ = ba[n].decompose(); lb, rb, _ = bb[n].decompose()
        if ra.dot(rb) < 0: rb = -rb
        out[n] = Matrix.Translation(la.lerp(lb, t)) @ ra.slerp(rb, t).to_matrix().to_4x4()
    return out


def key_basis(rig: Rig, basis, frame):
    pbs = rig.ob.pose.bones
    for n, m in basis.items():
        pb = pbs[n]; loc, rot, _ = m.decompose(); pb.rotation_mode = "QUATERNION"
        prev = pb.get("_q")
        if prev is not None and Quaternion(prev).dot(rot) < 0: rot = -rot
        pb["_q"] = list(rot)
        pb.rotation_quaternion = rot; pb.location = loc
        pb.keyframe_insert("rotation_quaternion", frame=frame, group=n)
        pb.keyframe_insert("location", frame=frame, group=n)


# ------------------------------------------------------------------ face
def blinks(t, times, dur=0.16):
    for b in times:
        if b <= t <= b + dur:
            u = (t - b) / dur
            return math.sin(math.pi * u)
    return 0.0


def audio_env(path, fps=24, offset=0.0, n_frames=None, gate=0.06, gain=3.2):
    """RMS envelope of an audio file per frame (0..1) -> jaw. Uses ffmpeg to decode to mono 16k."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True).stdout
    n = len(raw) // 2
    smp = struct.unpack(f"<{n}h", raw[:n * 2])
    hop = 16000 // fps
    env = []
    for i in range(0, n, hop):
        ch = smp[i:i + hop]
        if not ch: break
        env.append(math.sqrt(sum(x * x for x in ch) / len(ch)) / 32768.0)
    pk = max(env) if env else 1
    env = [max(0.0, min(1.0, (e / pk) * gain * 0.4 - gate)) for e in env]
    return env


def jaw_at(env, t, fps=24, start=0.0):
    i = int(round((t - start) * fps))
    if 0 <= i < len(env):
        # small smoothing
        a = env[max(0, i - 1)]; b = env[i]; c = env[min(len(env) - 1, i + 1)]
        return min(1.0, (a + 2 * b + c) / 4 * 1.25)
    return 0.0


# ------------------------------------------------------------------ atmosphere motion
def animate_volumes(frames, wind=(0.02, 0.0, 0.05), names=None, rise_names=("Steam", "Smoke", "CarriageSteam")):
    """drift every volume noise: insert a Mapping node before the noise and key its location"""
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        nt = m.node_tree
        nz = next((n for n in nt.nodes if n.bl_idname == "ShaderNodeTexNoise"), None)
        out = next((n for n in nt.nodes if n.bl_idname == "ShaderNodeOutputMaterial"), None)
        if not nz or not out or not out.inputs["Volume"].links: continue
        if names and not any(m.name.startswith(x) for x in names): continue
        if not nz.inputs["Vector"].links: continue
        src = nz.inputs["Vector"].links[0].from_socket
        mp = nt.nodes.new("ShaderNodeMapping")
        nt.links.new(src, mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
        rise = any(m.name.startswith(x) for x in rise_names)
        w = Vector(wind) * (1.0 if not rise else 0.0) + (Vector((0.01, 0, -0.12)) if rise else Vector())
        if "Steam" in m.name: w = Vector((0.015, 0.0, -0.22))
        f0, f1 = frames
        sock = mp.inputs["Location"]
        sock.default_value = (0, 0, 0); sock.keyframe_insert("default_value", frame=f0)
        sock.default_value = tuple(w * (f1 - f0) / 24.0); sock.keyframe_insert("default_value", frame=f1)
        if nt.animation_data and nt.animation_data.action:
            for fc in iter_fcurves(nt.animation_data.action):
                for kp in fc.keyframe_points: kp.interpolation = "LINEAR"


def animate_rain(obj_names=("Rain",), frames=(1, 145), drop=0.75, wrap=3.0, step=STEP):
    for nm in obj_names:
        o = bpy.data.objects.get(nm)
        if not o: continue
        z0 = o.location.z; rr = random.Random(hash(nm) & 0xffff)
        for f in range(frames[0], frames[1] + 1, step):
            k = (f - frames[0]) // step
            o.location.z = z0 - ((k * drop) % wrap)
            o.location.x = o.location.x
            o.keyframe_insert("location", index=2, frame=f)
        if o.animation_data and o.animation_data.action:
            for fc in iter_fcurves(o.animation_data.action):
                for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"


def set_constant(obj):
    ad = getattr(obj, "animation_data", None)
    if ad and ad.action:
        for fc in iter_fcurves(ad.action):
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"


def key_obj(o, frame, loc=None, rot=None, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=frame)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=frame)
    if scale is not None: o.scale = scale; o.keyframe_insert("scale", frame=frame)


def look_at(o, target, roll=0.0):
    d = Vector(target) - o.location
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if roll: o.rotation_euler.rotate_axis("Z", R(roll))
