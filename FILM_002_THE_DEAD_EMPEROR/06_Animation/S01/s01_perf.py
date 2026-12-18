"""Scene 01 body performance (called from build_s01.py)."""
import math
import random

import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

import s01lib as S
from s01lib import D, Track, keyval, ramp, smooth, smoother, window, noise1

G = {}           # shared context from build_s01


def ctx(k):
    return G[k]


# ============================================================================================ actor
class Actor:
    def __init__(self, c, ctrl):
        self.c = c
        self.name = c["name"]
        self.rig = c["rig"]
        self.N = G["N"]
        self.T = Track(self.rig, self.N)
        self.rd = self.T.rd
        self.ctrl = ctrl
        base = self.rig.matrix_basis.copy()
        self.anchor = [base.copy() for _ in range(self.N)]
        self.ik = {}
        self.goal_mats = {}
        self.curves = {}          # (id, path) -> [values per frame]
        rd = self.rd
        self.hip_h = rd.tail(rd.fk(lambda b: Quaternion(), Vector(), ["root"]), "root").z
        b = self.rig.data.bones
        self.leg = (b["upperleg01.L"].head_local - b["foot.L"].head_local).length
        self.L1 = (b["upperleg01.L"].head_local - b["lowerleg01.L"].head_local).length
        self.L2 = (b["lowerleg01.L"].head_local - b["foot.L"].head_local).length
        self.ankle_h = b["foot.L"].head_local.z
        self.hipjoint_dz = rd.rest["root"].translation.z + 0.0
        self.fingers = {p: S.hand_pose_quats(self.rig, p) for p in ("relaxed", "fist", "open")}

    # ---------------------------------------------------------------------------- anchor
    def set_anchor(self, f, loc, yaw):
        self.anchor[f - 1] = Matrix.Translation(loc) @ Matrix.Rotation(yaw, 4, "Z")

    def anchor_rot(self, f):
        return self.anchor[f - 1].to_3x3()

    def to_arm(self, f, p_world):
        return self.anchor[f - 1].inverted() @ Vector(p_world)

    def to_world(self, f, p_arm):
        return self.anchor[f - 1] @ Vector(p_arm)

    def world_bone(self, f, bone, tail=False):
        M = self.T.fk(f, [bone])
        p = self.rd.tail(M, bone) if tail else self.rd.head(M, bone)
        return self.anchor[f - 1] @ p

    def world_bone_mat(self, f, bone):
        M = self.T.fk(f, [bone])
        return self.anchor[f - 1] @ M[bone]

    # ---------------------------------------------------------------------------- curves
    def curve(self, idb, path, idx=0, default=0.0):
        k = (idb.name, path, idx)
        if k not in self.curves:
            self.curves[k] = (idb, path, idx, [default] * self.N)
        return self.curves[k][3]

    def set_curve(self, idb, path, f0, f1, fn, idx=0):
        arr = self.curve(idb, path, idx)
        for f in range(max(1, f0), min(self.N, f1) + 1):
            arr[f - 1] = fn(f)

    def set_vec(self, idb, path, f0, f1, fn, n=3):
        for i in range(n):
            self.set_curve(idb, path, f0, f1, lambda f, i=i: fn(f)[i], idx=i)

    # ---------------------------------------------------------------------------- IK
    def leg_ik(self):
        rig = self.rig
        for S_ in ("L", "R"):
            sg = 1 if S_ == "L" else -1
            goal = S.ctrl_empty(f"{self.name}_foot{S_}_goal", self.ctrl, 0.05, "CUBE")
            pole = S.ctrl_empty(f"{self.name}_knee{S_}_pole", self.ctrl, 0.04, "SPHERE")
            pole.parent = rig
            con = S.add_ik(rig, f"lowerleg02.{S_}", goal, pole, 4, "IK_leg",
                           lock_twist=(f"upperleg02.{S_}", f"lowerleg02.{S_}"))
            cr = rig.pose.bones[f"foot.{S_}"].constraints.new("COPY_ROTATION")
            cr.name = "FootRot"
            cr.target = goal
            self.ik["leg" + S_] = dict(con=con, goal=goal, pole=pole, rot=cr, side=S_)
        # calibrate pole angles at rest
        bpy.context.view_layer.update()
        mw = rig.matrix_world
        for S_ in ("L", "R"):
            sg = 1 if S_ == "L" else -1
            d = self.ik["leg" + S_]
            b = rig.data.bones
            hip = b[f"upperleg01.{S_}"].head_local
            tgt = hip + Vector((0.0, 0.0, -0.72 * self.leg))
            pol = hip + Vector((0.0, -1.0, -0.36 * self.leg))
            d["pole"].location = pol
            res = S.calibrate_pole(rig, d["con"], f"lowerleg01.{S_}", f"upperleg01.{S_}", d["goal"], d["pole"],
                                   mw @ tgt, mw @ pol)
            d["rot"].influence = 0.0
            d["con"].influence = 0.0
            G["log"](self.name, "leg pole", S_, res)

    def arm_ik(self, sources):
        """sources: {'L': [src objects...], 'R': [...]} -> goal empties with blend constraints."""
        rig = self.rig
        for S_, srcs in sources.items():
            goal, cons = S.goal_rig(f"{self.name}_hand{S_}_goal", self.ctrl, srcs)
            pole = S.ctrl_empty(f"{self.name}_elbow{S_}_pole", self.ctrl, 0.04, "SPHERE")
            pole.parent = rig
            con = S.add_ik(rig, f"lowerarm02.{S_}", goal, pole, 4, "IK_arm",
                           lock_twist=(f"upperarm02.{S_}", f"lowerarm02.{S_}"))
            cr = rig.pose.bones[f"wrist.{S_}"].constraints.new("COPY_ROTATION")
            cr.name = "HandRot"
            cr.target = goal
            self.ik["arm" + S_] = dict(con=con, goal=goal, pole=pole, rot=cr, side=S_, srcs=cons)
        bpy.context.view_layer.update()
        mw = rig.matrix_world
        for S_ in sources:
            sg = 1 if S_ == "L" else -1
            d = self.ik["arm" + S_]
            b = rig.data.bones
            sh_ = b[f"upperarm01.{S_}"].head_local
            tgt = sh_ + Vector((sg * 0.05, 0.0, -0.42))
            pol = sh_ + Vector((sg * 0.2, 0.8, -0.21))
            d["pole"].location = pol
            # the goal has constraints: temporarily mute them for calibration
            for cc in d["goal"].constraints:
                cc.mute = True
            res = S.calibrate_pole(rig, d["con"], f"lowerarm01.{S_}", f"upperarm01.{S_}", d["goal"], d["pole"],
                                   mw @ tgt, mw @ pol)
            for cc in d["goal"].constraints:
                cc.mute = False
            d["con"].influence = 0.0
            d["rot"].influence = 0.0
            G["log"](self.name, "arm pole", S_, res)

    def ik_influence(self, limb, f0, f1, fn, rot=True):
        d = self.ik[limb]
        bn = d["con"].id_data.pose.bones  # noqa
        end = f"lowerleg02.{d['side']}" if limb.startswith("leg") else f"lowerarm02.{d['side']}"
        rb = f"foot.{d['side']}" if limb.startswith("leg") else f"wrist.{d['side']}"
        self.set_curve(self.rig, f'pose.bones["{end}"].constraints["{d["con"].name}"].influence', f0, f1, fn)
        if rot:
            self.set_curve(self.rig, f'pose.bones["{rb}"].constraints["{d["rot"].name}"].influence', f0, f1, fn)

    def src_influence(self, limb, src, f0, f1, fn):
        d = self.ik[limb]
        self.set_curve(d["goal"], f'constraints["from_{src.name}"].influence', f0, f1, fn)

    # ---------------------------------------------------------------------------- write
    def write(self, step=1):
        act = S.ensure_action(self.rig, self.name + "_act")
        self.T.write(act, step=step)
        # anchor -> rig object keys (continuous yaw)
        locs, yaws = [], []
        prev = None
        for m in self.anchor:
            loc = m.to_translation()
            e = m.to_euler("XYZ")
            y = e.z
            if prev is not None:
                while y - prev > math.pi:
                    y -= 2 * math.pi
                while y - prev < -math.pi:
                    y += 2 * math.pi
            prev = y
            locs.append(loc)
            yaws.append(y)
        fr = list(range(1, self.N + 1))
        const = all((l - locs[0]).length < 1e-6 for l in locs) and all(abs(y - yaws[0]) < 1e-6 for y in yaws)
        if const:
            self.rig.location = locs[0]
            self.rig.rotation_euler = (0, 0, yaws[0])
        else:
            from s01lib import write_curve
            for i in range(3):
                write_curve(self.rig, "location", i, fr, [v[i] for v in locs], group="anchor")
            write_curve(self.rig, "rotation_euler", 2, fr, yaws, group="anchor")
        from s01lib import write_curve
        for (nm, path, idx), (idb, p, i, vals) in self.curves.items():
            write_curve(idb, p, i, fr, vals)


# ============================================================================================ helpers
def loop_sample(A, samples, f0, f1, offset=0, w_fn=None, bones=None, loc=True, root_xy=None, speed=1.0):
    """Fill frames f0..f1 with a looping clip (ping-pong to avoid a seam)."""
    n = len(samples["frames"])
    for f in range(f0, f1 + 1):
        k = int((f - f0) * speed) + offset
        period = 2 * (n - 1)
        k = k % period
        if k >= n:
            k = period - k
        w = w_fn(f) if w_fn else 1.0
        if w <= 0:
            continue
        lo = None
        if loc and samples["L"] is not None and root_xy is not None:
            lo = root_xy - Vector((samples["L"][k].x, 0, samples["L"][k].z)) * 0 if False else None
        A.T.sample(samples, f, samples["frames"][0] + k, w, bones=bones, loc=loc,
                   loc_offset=None)


def fingers(A, f0, f1, pose, w_fn=None, sides=("L", "R")):
    q = A.fingers[pose]
    for f in range(f0, f1 + 1):
        w = 1.0 if w_fn is None else w_fn(f)
        if w <= 0:
            continue
        for b, v in q.items():
            if b[-1] in sides:
                A.T.set(b, f, v, w)


def breathe(A, f0, f1, amp=1.0, period=4.2, seed=0.0):
    """Additive breathing: chest/clavicles rise, spine extends slightly."""
    for f in range(f0, f1 + 1):
        t = f / 24.0
        b = math.sin(2 * math.pi * (t / period + seed))
        A.T.add("spine02", f, D(-0.8 * amp * b, 0, 0))
        A.T.add("spine01", f, D(-0.9 * amp * b, 0, 0))
        A.T.add("neck01", f, D(1.2 * amp * b, 0, 0))
        for s, sg in (("L", 1), ("R", -1)):
            A.T.add(f"clavicle.{s}", f, D(0, -sg * 0.8 * amp * b, 0))


def head_life(A, f0, f1, amp=1.0, seed=1.0):
    """Tiny head/neck drift so nobody is frozen."""
    for f in range(f0, f1 + 1):
        t = f / 24.0
        A.T.add("head", f, D(0.9 * amp * noise1(seed, t * 0.35), 1.0 * amp * noise1(seed + 3, t * 0.3),
                             1.4 * amp * noise1(seed + 7, t * 0.25)))


def phase_match(rd, sa, sb, cands):
    """Frame index in sample set `sa` (from cands) whose foot layout best matches the first frame of sb."""
    def feet(smp, k):
        M = rd.fk(lambda b: smp["Q"][b][k] if b in smp["Q"] else Quaternion(),
                  smp["L"][k] if smp["L"] else Vector(), ["foot.L", "foot.R", "root"])
        h = rd.tail(M, "root")
        return (rd.head(M, "foot.L") - h, rd.head(M, "foot.R") - h)
    fb = feet(sb, 0)
    best = None
    for k in cands:
        fa = feet(sa, k)
        e = (fa[0] - fb[0]).length + (fa[1] - fb[1]).length
        if best is None or e < best[0]:
            best = (e, k)
    return best


# ============================================================================================ performance
def run(sc, R, Cd, props, ctrl, ctx_):
    G.update(ctx_)
    G["R"] = R
    G["props"] = props
    G["ctrl"] = ctrl
    log = G["log"]
    marks = R["marks"]
    CL = G["CLIP"]
    A = {}
    doors(R)
    A["aldric"] = aldric(Cd["aldric"], marks, ctrl)
    log("aldric done")
    idle_k = S.retarget_samples(Cd["kaelen"]["rig"], CL["idle"])
    idle_a = S.retarget_samples(Cd["adrian"]["rig"], CL["idle"])
    idle_g = S.retarget_samples(Cd["guard01"]["rig"], CL["idle"])
    log("idles retargeted")
    K, KL = kaelen(Cd["kaelen"], marks, ctrl, idle_k, A["aldric"], None, None)
    A["kaelen"] = K
    log("kaelen body done")
    gd, spear_mesh = guards(Cd, marks, ctrl, idle_g, A["aldric"])
    A.update(gd)
    log("nave guards done")
    dg = dais_guards(Cd, ctrl, idle_g, spear_mesh, K)
    A.update(dg)
    spears, info = spear_timeline(dg["guard09"], dg["guard10"], K, A["aldric"], spear_mesh)
    spear_grips(dg["guard09"], dg["guard10"], K, spears, info)
    kaelen_arms(K, spears["guard09"], A["aldric"])
    kaelen_acting(K)
    for sp in spears.values():
        sp.flush()
    log("dais guards + spear done")
    doc = G["make_document"](props)
    A["adrian"] = adrian(Cd["adrian"], marks, ctrl, idle_a, doc)
    log("adrian done")
    # guard 2 (shot 46) flicks toward Adrian; dais guard heads follow Kaelen a little
    track_head(A["guard02"], A["adrian"], G["sh"]("46", 0.0) - 2, G["sh"]("47", 1.0), amp=0.6, max_deg=6)
    for a in A.values():
        a.write(step=1 if a.name in ("aldric", "kaelen", "adrian", "guard09") else 2)
    log("written")
    G["actors"] = A
    return A


def doors(R):
    """Shots 01-03: the two leaves swing open; fully open by the end of shot 03."""
    sh = G["sh"]
    f0, f1 = 8, sh("03", 0.55)
    fr = list(range(1, G["N"] + 1, 1))
    for piv in R["doors"]:
        sgn = 1 if piv.name.endswith("L") else -1
        vals = []
        for f in fr:
            t = ramp(f, f0, f1, lambda u: u * u * (3 - 2 * u))
            # a heavy start (slow), then momentum, a soft stop with a tiny bounce
            a = 92 * t - 2.0 * math.sin(math.pi * min(1, max(0, (f - f1) / 14.0))) * (f > f1)
            vals.append(math.radians(sgn * a))
        S.write_curve(piv, "rotation_euler", 2, fr, vals)


# ------------------------------------------------------------------------------------------------ Aldric
def aldric(c, marks, ctrl):
    import mocap
    sh = G["sh"]
    N = G["N"]
    CL = G["CLIP"]
    rig = c["rig"]
    rig.location = (0, 0, 0)
    rig.rotation_euler = (0, 0, math.pi)
    bpy.context.view_layer.update()
    A = Actor(c, ctrl)
    rd = A.rd
    T = A.T

    # ---- mocap: idle + walk chain (stand -> walk -> slow walk x3 -> stop -> stand)
    idle = S.retarget_samples(rig, CL["idle"])
    log = G["log"]
    acts = []
    for clip, rng in ((CL["wsw"], (0.7, 3.3)), (CL["slow"], None), (CL["slow"], None), (CL["slow"], None),
                      (CL["wsw"], (5.55, 8.85))):
        src, _ = mocap.load_clip(clip)
        acts.append(mocap.retarget(src, rig, start_frame=1, fps=24, src_range=rng))
    samples = [S.sample_action(a, rig) for a in acts]
    act = acts[0]
    cur = samples[0]
    for i in range(1, len(acts)):
        n_a = len(cur["frames"])
        cands = range(max(0, n_a - 34), n_a - 10)
        e, k = phase_match(rd, cur, samples[i], cands)
        at = cur["frames"][0] + k
        act = mocap.blend(rig, act, acts[i], at_frame=at, overlap=8)
        cur = S.sample_action(act, rig)
        log("aldric chain", i, "at", at, "err", round(e, 3), "len", len(cur["frames"]))
    walk = cur
    rig.animation_data.action = None
    for a in list(bpy.data.actions):
        if a.users == 0 or a.use_fake_user:
            if a.name.startswith(("aldric_rig|", "src_")) or "+" in a.name:
                a.use_fake_user = False
                bpy.data.actions.remove(a)

    # ---- lateral drift: keep the hips on the aisle centre line (low-pass, sub-cm/frame correction)
    nW = len(walk["frames"])
    R0i = rd.rrot["root"].inverted()
    hx = []
    for k in range(nW):
        M = rd.fk(lambda b: walk["Q"][b][k] if b in walk["Q"] else Quaternion(), walk["L"][k], ["root"])
        hx.append(rd.tail(M, "root").x)
    lp = []
    W = 30
    for k in range(nW):
        a, b = max(0, k - W), min(nW, k + W + 1)
        lp.append(sum(hx[a:b]) / (b - a))
    for k in range(nW):
        walk["L"][k] = walk["L"][k] + R0i @ Vector((-lp[k], 0, 0))

    # ---- timing: walk starts at WALK0; the stop ends the chain
    WALK0 = 96
    WALK1 = WALK0 + nW - 1
    log("aldric walk", WALK0, WALK1)

    # travel (arm space -Y = world +Y): hips y per walk frame
    def hip_arm(k):
        M = rd.fk(lambda b: walk["Q"][b][k] if b in walk["Q"] else Quaternion(), walk["L"][k], ["root"])
        return rd.tail(M, "root")
    y_start = -2.2                      # just outside the doorway
    travel = [-(hip_arm(k).y - hip_arm(0).y) for k in range(nW)]
    # cut-hidden jumps (cheated distance across cuts): at shot 06 he is passing guard 3 (y 33),
    # at shot 10 (throne cutaways) the rest so that the stop lands on KNEEL_MARK.
    J1f, J2f = sh("06"), sh("11")
    k1, k2 = J1f - WALK0, J2f - WALK0
    y_at = lambda k, j: y_start + travel[min(nW - 1, max(0, k))] + j
    jump1 = (33.0 - 0.6) - y_at(k1, 0)
    jump2 = (G["KNEEL_Y"] + 0.05) - y_at(nW - 1, jump1)
    log("aldric jumps", round(jump1, 2), round(jump2, 2), "travel", round(travel[-1], 2))
    for f in range(1, N + 1):
        j = y_start + (jump1 if f >= J1f else 0) + (jump2 if f >= J2f else 0)
        A.set_anchor(f, Vector((0, j - hip_arm(0).y * -1 * 0 + 0.0, 0)), math.pi)
    # anchor so that hips at walk frame 0 are at y_start: world y = anchor.y - arm.y
    base_off = hip_arm(0).y
    for f in range(1, N + 1):
        a = A.anchor[f - 1].to_translation()
        A.set_anchor(f, Vector((0, a.y + base_off, 0)), math.pi)

    # ---- base: idle before the walk (root aligned to the walk start), walk, idle after
    n_i = len(idle["frames"])
    i_hip0 = None

    def idle_k(f, off):
        period = 2 * (n_i - 1)
        k = (f + off) % period
        return k if k < n_i else period - k
    # root offset that puts the idle hips over the walk-start / walk-end hips
    def idle_root_off(k_idle, target_hip_arm):
        M = rd.fk(lambda b: idle["Q"][b][k_idle] if b in idle["Q"] else Quaternion(), idle["L"][k_idle], ["root"])
        h = rd.tail(M, "root")
        d = target_hip_arm - h
        d.z = 0
        return R0i @ d
    off_pre = idle_root_off(idle_k(WALK0, 0), hip_arm(0))
    off_post = idle_root_off(idle_k(WALK1, 37), hip_arm(nW - 1))
    for f in range(1, N + 1):
        if f < WALK0 + 6:
            k = idle_k(f, 0)
            T.sample(idle, f, idle["frames"][0] + k, loc_offset=off_pre)
        if WALK0 <= f <= WALK1:
            w = ramp(f, WALK0, WALK0 + 6)
            T.sample(walk, f, walk["frames"][0] + (f - WALK0), w)
        if f > WALK1 - 10:
            k = idle_k(f, 37)
            w = ramp(f, WALK1 - 10, WALK1 + 8)
            T.sample(idle, f, idle["frames"][0] + k, w, loc_offset=off_post)
    fingers(A, 1, N, "relaxed")

    # ---- feet: IK from the end of the stop (pinned), then the kneel
    A.leg_ik()
    FK_END = WALK1 - 4
    Mf = T.fk(FK_END, ["foot.L", "foot.R"])
    stance = {s: (rd.head(Mf, f"foot.{s}"), Mf[f"foot.{s}"].to_3x3().normalized()) for s in ("L", "R")}
    for s in ("L", "R"):
        stance[s][0].z = A.ankle_h
    # flat foot rotations at the stance heading
    flat = {s: rd.rrot[f"foot.{s}"] for s in ("L", "R")}

    # ---- kneel (shot 26): pose-to-pose. Arm space: forward = -Y, right = -X.
    K0 = sh("26", 0.0)                     # 980
    pL = stance["L"][0].copy()
    pR = stance["R"][0].copy()
    hip0 = A.hip_h
    dz_hj = rd.tail(rd.fk(lambda b: Quaternion(), Vector(), ["root"]), "root").z - \
        rig.data.bones["upperleg01.R"].head_local.z
    knee = Vector((pR.x * 0.85, pL.y + 0.50, 0.085))
    ankR = Vector((knee.x - 0.01, knee.y + math.sqrt(max(0.0, A.L2 ** 2 - (0.17 - knee.z) ** 2)) * 0.97, 0.17))
    hipK = Vector((0.02, knee.y - 0.06, knee.z + A.L1 * 0.97 + dz_hj))
    ankR_mid = Vector((pR.x, pR.y + 0.30, A.ankle_h + 0.07))
    footR_kneel = Matrix.Rotation(math.radians(62), 3, "X") @ flat["R"]
    footR_mid = Matrix.Rotation(math.radians(22), 3, "X") @ flat["R"]
    # hips keys (arm space hip centre)
    h_stand = T.hip(K0)
    hip_keys = [(K0, h_stand), (K0 + 10, h_stand + Vector((0.05, 0.02, -0.03))),
                (K0 + 18, h_stand.lerp(hipK, 0.35) + Vector((0.04, 0.0, 0.0))),
                (K0 + 34, hipK + Vector((0, 0, -0.018))), (K0 + 42, hipK + Vector((0, 0, 0.006))),
                (K0 + 50, hipK)]
    ankR_keys = [(K0 + 8, (pR, footR_mid * 0 + flat["R"])), (K0 + 18, (ankR_mid, footR_mid)),
                 (K0 + 34, (ankR, footR_kneel))]

    def hipk(f):
        return Vector(keyval([(k, tuple(v)) for k, v in hip_keys], f))

    kneel_pose = {
        "spine05": (-2, 0, 0), "spine04": (1, 0, 0), "spine03": (1, 0, 0), "spine02": (2, 0, 0),
        "spine01": (2, 0, 0), "neck01": (3, 0, 0), "neck02": (3, 0, 0), "neck03": (2, 0, 0),
        "head": (4, 0, 0),
        "clavicle.L": (0, 0, -4), "clavicle.R": (0, 0, 4),
        "upperarm01.R": (6, -4, 0) , "upperarm02.R": (0, 0, 0), "lowerarm01.R": (-18, 0, 0),
    }
    # the A-pose rest arms: hang the right arm down from rest
    ua = rig.data.bones["upperarm01.R"]
    v_rest = (rig.data.bones["lowerarm01.R"].head_local - ua.head_local).normalized()
    hang = v_rest.rotation_difference(Vector((-0.08, -0.05, -1)).normalized())
    kp = dict(kneel_pose)
    for f in range(K0, N + 1):
        w = ramp(f, K0 + 4, K0 + 30)
        if w <= 0:
            continue
        for b, v in kp.items():
            q = rd.C(b, D(*v))
            if b == "upperarm01.R":
                q = rd.C(b, hang @ D(*v))
            T.set(b, f, q, w)
        T.set("upperarm02.R", f, Quaternion(), w)
        T.set("lowerarm02.R", f, Quaternion(), w)
        # root: hips to the kneel path, pelvis tilted forward a little
        qr = rd.C("root", D(2 * w, 0, 0))
        T.set("root", f, qr, w)
        T.set_loc(f, T.root_loc_for_hip(hipk(f), T.q("root", f)), 1.0 if f >= K0 + 10 else ramp(f, K0, K0 + 10))
    for b in ("upperleg01.L", "upperleg02.L", "lowerleg01.L", "lowerleg02.L", "foot.L",
              "upperleg01.R", "upperleg02.R", "lowerleg01.R", "lowerleg02.R", "foot.R"):
        for f in range(K0, N + 1):
            T.set(b, f, Quaternion(), ramp(f, K0, K0 + 20))

    # foot goals (world) + poles
    gL, gR = A.ik["legL"]["goal"], A.ik["legR"]["goal"]
    fr = list(range(1, N + 1))
    matsL, matsR = [], []
    for f in fr:
        rot = A.anchor_rot(f)
        pl = pL
        mL = Matrix.Translation(A.to_world(f, pl)) @ (rot @ flat["L"]).to_4x4()
        if f < K0 + 8:
            pr, rr = pR, flat["R"]
        else:
            keys = [(K0 + 8, (pR, flat["R"]))] + ankR_keys[1:]
            pr = Vector(keyval([(k, tuple(v[0])) for k, v in keys], f))
            # rotation: slerp between key rotations
            rr = flat["R"]
            for (fa, (pa, ra)), (fb, (pb, rb)) in zip(keys, keys[1:]):
                if f >= fa:
                    t = smooth((f - fa) / max(1, fb - fa))
                    rr = ra.to_quaternion().slerp(rb.to_quaternion(), t).to_matrix()
            # swing arc for the step back
            u = (f - (K0 + 8)) / 10.0
            if 0 < u < 1:
                pr = pr + Vector((0, 0, 0.05 * math.sin(math.pi * u)))
        mR = Matrix.Translation(A.to_world(f, pr)) @ (rot @ rr).to_4x4()
        matsL.append(mL)
        matsR.append(mR)
    S.key_matrix(gL, fr, matsL)
    S.key_matrix(gR, fr, matsR)
    # knee poles (rig-object local)
    for s, sg in (("L", 1), ("R", -1)):
        p = A.ik["leg" + s]["pole"]
        def pole_fn(f, s=s, sg=sg):
            if s == "R":
                a = Vector((sg * 0.18, -1.0, 0.55))
                b = Vector((sg * 0.2, -0.9, -0.4)) + Vector((0, knee.y, 0))
                return tuple(a.lerp(b, ramp(f, K0 + 10, K0 + 30)))
            return (sg * 0.18, -1.2, 0.7)
        A.set_vec(p, "location", 1, N, pole_fn)
    for s in ("L", "R"):
        A.ik_influence("leg" + s, FK_END - 6, N, lambda f: ramp(f, FK_END - 6, FK_END))

    # ---- left hand on the raised knee (IK to a thigh-parented goal) after the kneel
    kb = rig.data.bones["upperleg02.L"]
    knee_rest = kb.tail_local
    wr_rot = Matrix.Rotation(math.radians(90), 3, "X") @ S.wrist_rot(rig, "L", Vector((0.05, -1, -0.5)), Vector((0, 0.15, -1)))
    src_knee = S.bone_child("aldric_handL_knee", ctrl, rig, "upperleg02.L",
                            knee_rest + Vector((0.0, -0.085, 0.10)), wr_rot)
    src_free = S.ctrl_empty("aldric_handL_free", ctrl)
    A.arm_ik({"L": [src_free, src_knee]})
    A.src_influence("armL", src_knee, 1, N, lambda f: 1.0)
    A.ik_influence("armL", K0, N, lambda f: ramp(f, K0 + 18, K0 + 38))
    for f in range(1, N + 1):
        pass
    pole = A.ik["armL"]["pole"]
    A.set_vec(pole, "location", 1, N, lambda f: (0.55, 0.35, 0.9))

    # ---- life: breathing everywhere, head beats
    breathe(A, 1, N, amp=1.0, period=4.6, seed=0.13)
    # walking: eyes ahead, slight chin-up pride; kneel: head bowed; 43 snap up; 69 (eyes only)
    H43 = sh("43")
    for f in range(K0, N + 1):
        bow = ramp(f, K0 + 22, K0 + 46) * (1 - ramp(f, H43, H43 + 4, lambda u: 1 - (1 - u) ** 3))
        A.T.add("head", f, D(14 * bow, 0, 0))
        A.T.add("neck02", f, D(8 * bow, 0, 0))
        # after the snap: head level-ish, looking up at the throne; small overshoot
        up = ramp(f, H43, H43 + 4, lambda u: 1 - (1 - u) ** 3)
        ov = 3.0 * math.sin(math.pi * min(1, max(0, (f - H43 - 3) / 6.0))) * (f > H43 + 3)
        A.T.add("head", f, D(-(14 + ov) * up * (1 - ramp(f, sh("53"), sh("62", 0.5))), 0, 0))
        A.T.add("head", f, D(-4 * up * ramp(f, sh("53"), sh("62", 0.5)), 0, 0))
    head_life(A, 1, N, amp=0.7, seed=2.0)
    # speaking beats (lines L01, L05, L13): small nods with the syllables
    speech_nods(A, ["L01", "L05", "L13"], amp=1.6)
    return A


def speech_nods(A, lines, amp=1.5):
    import json
    for lid in lines:
        l = G["LINES"][lid]
        vis = json.load(open(l["json"]))["visemes"]
        en = [sum(v.values()) for v in vis]
        # smoothed energy derivative -> nods
        n = len(en)
        sm = [sum(en[max(0, i - 3):i + 4]) / len(en[max(0, i - 3):i + 4]) for i in range(n)]
        for i in range(n):
            f = l["start"] + i
            if f > A.N:
                break
            env = window(i, 0, 6, n - 6, n)
            A.T.add("head", f, D(amp * (sm[i] - 0.5) * env, 0, 0.5 * amp * noise1(lid.__hash__() % 97, i / 18.0) * env))
            A.T.add("neck02", f, D(0.5 * amp * (sm[i] - 0.5) * env, 0, 0))


# ============================================================================================ shared: idle + locomotion
def idle_info(A, idle):
    rd = A.rd
    n = len(idle["frames"])
    hips = []
    for k in range(n):
        M = rd.fk(lambda b: idle["Q"][b][k] if b in idle["Q"] else Quaternion(), idle["L"][k], ["root"])
        hips.append(rd.tail(M, "root"))
    mean = sum(hips, Vector()) / n
    return dict(n=n, hips=hips, mean=mean)


def pingpong(k, n):
    period = 2 * (n - 1)
    k = k % period
    return k if k < n else period - k


def idle_base(A, idle, info, f0, f1, k0=0, w_fn=None, bones=None, speed=1.0):
    """Upper body (and root rotation) from the standing-idle clip; root location set elsewhere."""
    for f in range(f0, f1 + 1):
        w = 1.0 if w_fn is None else w_fn(f)
        if w <= 0:
            continue
        k = pingpong(int((f + k0) * speed), info["n"])
        A.T.sample(idle, f, idle["frames"][0] + k, w, bones=bones, loc=False)


def idle_sway(info, f, k0, speed=1.0):
    k = pingpong(int((f + k0) * speed), info["n"])
    return info["hips"][k] - info["mean"]


LEGB = ("upperleg01", "upperleg02", "lowerleg01", "lowerleg02", "foot")


def loco(A, plan, floor_fn, idle_info_, k0=0, start_feet=None):
    """plan: [('stand', f0, f1, (x, y), yaw_world_rad) | ('walk', f0, f1, Path, kwargs)].
    Fills A.loco[f] = dict(anchor, yaw, feet, planted, hip) for the plan's frames."""
    out = {}
    feet = start_feet
    for seg in plan:
        kind, f0, f1 = seg[0], seg[1], seg[2]
        if kind == "stand":
            x, y = seg[3]
            yaw = seg[4]
            if feet is None:
                feet = {}
                d = Vector((math.sin(yaw), -math.cos(yaw)))
                right = Vector((d.y, -d.x))
                for s, sg in (("L", -1), ("R", 1)):
                    q = Vector((x, y)) + right * (sg * 0.12)
                    feet[s] = (Vector((q.x, q.y, floor_fn(q.x, q.y) + A.ankle_h)), yaw, 0.0)
            for f in range(f0, f1 + 1):
                out[f] = dict(anchor=Vector((x, y, 0.0)), yaw=yaw, feet=dict(feet),
                              planted={"L": True, "R": True}, stand=True)
        else:
            path, kw = seg[3], seg[4]
            sf = {s: (feet[s][0], feet[s][1]) for s in ("L", "R")} if feet else None
            kw = dict(kw)
            kw.setdefault("ankle_h", A.ankle_h)
            res = S.walk(path, f0, f1, floor_fn, start_feet=sf, **kw)
            for f, r in res.items():
                r["stand"] = False
                out[f] = r
            last = res[f1]
            feet = dict(last["feet"])
    # hips
    floor_mid = {}
    for f, r in out.items():
        if r["stand"]:
            sw = idle_sway(idle_info_, f, k0)
            fz = (r["feet"]["L"][0].z + r["feet"]["R"][0].z) / 2
            yaw = r["yaw"]
            sw_w = Matrix.Rotation(yaw, 3, "Z") @ Vector((sw.x, sw.y, 0))
            mid = (r["feet"]["L"][0] + r["feet"]["R"][0]) / 2
            r["hip"] = Vector((mid.x + sw_w.x, mid.y + sw_w.y, fz - A.ankle_h + A.hip_h * 0.995 + sw.z))
            r["anchor"] = Vector((mid.x, mid.y, 0.0))
        else:
            r["hip"] = S.hips_for_feet(r["anchor"], r["yaw"], r["feet"], A.leg, A.hip_h * 0.99, A.ankle_h,
                                       lean_fwd=0.03, planted=r["planted"])
    # smooth hip z (3-frame) for walks
    fs = sorted(out)
    zs = [out[f]["hip"].z for f in fs]
    for i, f in enumerate(fs):
        a, b = max(0, i - 2), min(len(fs), i + 3)
        out[f]["hip"].z = sum(zs[a:b]) / (b - a)
    return out


def apply_loco(A, L, f0, f1, w_fn=None, swing_arms=(), lean=2.0):
    """Anchor, root location, foot goals (world) from a loco dict for frames f0..f1."""
    rd = A.rd
    gL, gR = A.ik["legL"]["goal"], A.ik["legR"]["goal"]
    flat = {s: rd.rrot[f"foot.{s}"] for s in ("L", "R")}
    for f in range(f0, f1 + 1):
        r = L[f]
        w = 1.0 if w_fn is None else w_fn(f)
        A.set_anchor(f, r["anchor"], r["yaw"])
        if r["hip"] is None:
            continue
        H = A.to_arm(f, r["hip"])
        if not r["stand"]:
            A.T.add("root", f, D(lean, 0, 0))
            A.T.add("spine01", f, D(-lean * 0.5, 0, 0))
        A.T.set_loc(f, A.T.root_loc_for_hip(H, A.T.q("root", f)), w)
        for s in ("L", "R"):
            for b in LEGB:
                A.T.set(f"{b}.{s}", f, Quaternion(), w)
        if swing_arms and not r["stand"]:
            # arm swing from the feet's relative forward offset
            yaw = r["yaw"]
            dvec = Vector((math.sin(yaw), -math.cos(yaw), 0))
            off = (r["feet"]["R"][0] - r["feet"]["L"][0]).dot(dvec)
            for s, sg in (("L", 1), ("R", -1)):
                if s in swing_arms:
                    A.T.add(f"upperarm01.{s}", f, D(-sg * 0 + (-14.0 * off * (1 if s == "L" else -1)), 0, 0))
                    A.T.add(f"lowerarm01.{s}", f, D(-6.0 - 4 * abs(off), 0, 0))
            A.T.add("spine02", f, D(0, 0, 5.0 * off))
            A.T.add("neck02", f, D(0, 0, -5.0 * off))
    # goals
    frames = list(range(f0, f1 + 1))
    for s, g in (("L", gL), ("R", gR)):
        mats = []
        for f in frames:
            p, yaw, pitch = L[f]["feet"][s]
            rot = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(math.radians(pitch), 3, "X") @ flat[s]
            mats.append(Matrix.Translation(p) @ rot.to_4x4())
        A.goal_mats.setdefault(s, {}).update(dict(zip(frames, mats)))


def flush_goals(A):
    """Key the foot goals from A.goal_mats (frames without data hold the nearest)."""
    for s in ("L", "R"):
        gm = A.goal_mats.get(s)
        if not gm:
            continue
        fr = list(range(1, A.N + 1))
        keys = sorted(gm)
        mats = []
        j = 0
        for f in fr:
            while j + 1 < len(keys) and keys[j + 1] <= f:
                j += 1
            k = keys[j] if keys[j] <= f or j == 0 else keys[j]
            mats.append(gm[k] if f >= keys[0] else gm[keys[0]])
        S.key_matrix(A.ik["leg" + s]["goal"], fr, mats)


def knee_poles(A, fwd=1.0, z=0.55):
    for s, sg in (("L", 1), ("R", -1)):
        p = A.ik["leg" + s]["pole"]
        A.set_vec(p, "location", 1, A.N, lambda f, sg=sg: (sg * 0.15, -fwd, z))


def spear_grip_mat(spear_m, along, side="R", fingers_axis=None, palm_axis=None, off=0.0):
    """World matrix for a hand goal gripping the spear shaft `along` metres from the butt.
    fingers_axis / palm_axis: world-ish unit vectors (perpendicular to the shaft)."""
    shaft = spear_m.to_3x3() @ Vector((0, 0, 1))
    p = spear_m @ Vector((0, 0, along))
    return p, shaft


# ============================================================================================ spears
SPEAR_GRIP_FWD = 0.075       # wrist -> shaft centre along the fingers
SPEAR_GRIP_PALM = 0.035      # wrist -> shaft centre along the palm normal


def grip_goal_matrix(A, side, shaft_pt, shaft_dir, palm_dir):
    """Hand goal (wrist position + wrist rotation in WORLD) gripping a shaft: fingers wrap around it,
    palm toward it. palm_dir: world direction from the hand to the shaft (perpendicular to the shaft)."""
    shaft_dir = Vector(shaft_dir).normalized()
    palm = Vector(palm_dir)
    palm = (palm - shaft_dir * palm.dot(shaft_dir)).normalized()
    fing = shaft_dir.cross(palm).normalized()
    if side == "L":
        fing = -fing
    # convert world directions into rig armature space at rest orientation: use the actor's anchor yaw = 0
    rot = S.wrist_rot(A.rig, side, fing, palm)
    wrist = Vector(shaft_pt) - fing * SPEAR_GRIP_FWD * 0.6 - palm * SPEAR_GRIP_PALM
    return Matrix.Translation(wrist) @ rot.to_4x4()


def key_obj_mats(obj, mats_by_frame, N):
    fr = list(range(1, N + 1))
    keys = sorted(mats_by_frame)
    out = []
    j = 0
    for f in fr:
        while j + 1 < len(keys) and keys[j + 1] <= f:
            j += 1
        out.append(mats_by_frame[keys[j]] if f >= keys[0] else mats_by_frame[keys[0]])
    S.key_matrix(obj, fr, out)


# ============================================================================================ spear rig
class Spear:
    """World-keyed spear. Frames -> matrix (origin at the butt, +Z to the tip)."""

    def __init__(self, name, mesh=None):
        self.obj, self.mesh = G["make_spear"](name, G["props"], mesh)
        self.mats = {}
        self.grips = {}

    @staticmethod
    def frame(butt, u, up=Vector((0, 0, 1))):
        z = Vector(u).normalized()
        x = Vector((1, 0, 0)) if abs(z.x) < 0.9 else Vector((0, 1, 0))
        x = (x - z * x.dot(z)).normalized()
        y = z.cross(x)
        m = Matrix((x, y, z)).transposed().to_4x4()
        m.translation = butt
        return m

    def grip(self, name, along, rot_world=None, ref_frame=None):
        """Child empty on the shaft; rotation (wrist orientation) fixed in the spear frame from a world
        rotation at a reference frame."""
        e = S.ctrl_empty(name, G["ctrl"], 0.03, "SPHERE")
        e.parent = self.obj
        loc = Vector((0, 0, along))
        if rot_world is not None and ref_frame is not None:
            Ms = self.mats[ref_frame].to_3x3()
            local_rot = Ms.inverted() @ rot_world
            e.matrix_basis = Matrix.Translation(loc) @ local_rot.to_4x4()
        else:
            e.location = loc
        self.grips[name] = e
        return e

    def flush(self):
        key_obj_mats(self.obj, self.mats, G["N"])


def wrist_offset_world(A, side, shaft_dir, palm_dir):
    """Wrist rotation + offset (world) gripping a shaft (fingers wrap, palm toward the shaft)."""
    shaft_dir = Vector(shaft_dir).normalized()
    palm = Vector(palm_dir)
    palm = (palm - shaft_dir * palm.dot(shaft_dir)).normalized()
    fing = shaft_dir.cross(palm).normalized()
    if side == "R":
        fing = -fing
    rot = S.wrist_rot(A.rig, side, fing, palm)
    off = -fing * SPEAR_GRIP_FWD * 0.55 - palm * SPEAR_GRIP_PALM
    return rot, off


def grip_on_spear(A, side, spear, name, along, ref_frame, palm_dir):
    """Grip empty parented to the spear so that the WRIST goal sits off the shaft by the hand size."""
    Ms = spear.mats[ref_frame]
    shaft = Ms.to_3x3() @ Vector((0, 0, 1))
    rot, off = wrist_offset_world(A, side, shaft, palm_dir)
    e = S.ctrl_empty(name, G["ctrl"], 0.03, "SPHERE")
    e.parent = spear.obj
    local_rot = Ms.to_3x3().inverted() @ rot
    local_off = Ms.to_3x3().inverted() @ off
    e.matrix_basis = Matrix.Translation(Vector((0, 0, along)) + local_off) @ local_rot.to_4x4()
    return e


# ============================================================================================ guards
GUARD_SPEAR_SIDE = Vector((-0.30, -0.10, 0.0))      # butt, anchor space (right side, a bit forward)


def guards(Cd, marks, ctrl, idle_g, aldric_A):
    sh = G["sh"]
    N = G["N"]
    out = {}
    spear_mesh = None
    rnd = random.Random(7)
    for i in range(1, 9):
        c = Cd[f"guard{i:02d}"]
        mk = marks[f"GUARD_{i:02d}"]
        c["rig"].location = mk.location
        c["rig"].rotation_euler = (0, 0, mk.rotation_euler.z)
    bpy.context.view_layer.update()
    info = None
    for i in range(1, 9):
        nm = f"guard{i:02d}"
        A = Actor(Cd[nm], ctrl)
        if info is None:
            info = idle_info(A, idle_g)
        k0 = rnd.randint(0, 400)
        idle_base(A, idle_g, info, 1, N, k0=k0, speed=0.8)
        # root location from the idle clip, centred on the mark
        R0i = A.rd.rrot["root"].inverted()
        for f in range(1, N + 1):
            k = pingpong(int((f + k0) * 0.8), info["n"])
            off = R0i @ Vector((-info["mean"].x, -info["mean"].y, 0))
            A.T.set_loc(f, idle_g["L"][k] + off)
        fingers(A, 1, N, "relaxed", sides=("L",))
        fingers(A, 1, N, "fist", sides=("R",))
        breathe(A, 1, N, amp=0.8, period=4.0 + rnd.random(), seed=rnd.random())
        # spear: static, butt on the floor at the right side
        sp = Spear(f"Spear_{nm}", spear_mesh)
        spear_mesh = sp.mesh
        mw = A.anchor[0]
        butt = mw @ GUARD_SPEAR_SIDE
        sp.mats[1] = Spear.frame(butt, Vector((0, 0, 1)))
        sp.flush()
        body_c = mw.translation
        palm = (butt - body_c)
        palm.z = 0
        g = grip_on_spear(A, "R", sp, f"{nm}_grip", 1.12, 1, palm)
        A.arm_ik({"R": [g]})
        A.ik_influence("armR", 1, N, lambda f: 1.0)
        pole = A.ik["armR"]["pole"]
        A.set_vec(pole, "location", 1, N, lambda f: (-0.55, 0.45, 1.05))
        out[nm] = A
        A.spear = sp
    # eyes-only tracking (no eye rig on the helmeted guards: a few degrees of head turn sells it)
    track_head(out["guard03"], aldric_A, sh("05"), sh("07", 1.0), amp=0.25, max_deg=7)
    track_head(out["guard06"], aldric_A, sh("05"), sh("08", 1.0), amp=0.25, max_deg=7)
    for nm in ("guard01", "guard02", "guard04", "guard05", "guard07", "guard08"):
        track_head(out[nm], aldric_A, sh("03"), sh("13", 1.0), amp=0.15, max_deg=4)
    return out, spear_mesh


def track_head(A, target_A, f0, f1, amp=0.2, max_deg=6, bone="head", target_bone="head"):
    """Small head yaw toward another actor's head (additive, eased in/out)."""
    for f in range(f0, f1 + 1):
        w = window(f, f0, f0 + 10, f1 - 10, f1)
        if w <= 0:
            continue
        me = A.world_bone(f, "head")
        tg = target_A.world_bone(f, target_bone)
        d = A.anchor[f - 1].to_3x3().inverted() @ (tg - me)
        yaw = math.degrees(math.atan2(d.x, -d.y))     # + = toward own left
        yaw = max(-max_deg, min(max_deg, yaw * amp))
        A.T.add(bone, f, D(0, 0, yaw * w))
    A.look_target = getattr(A, "look_target", [])
    A.look_target.append((f0, f1, target_A))


# ============================================================================================ Kaelen
def kaelen(c, marks, ctrl, idle_k, aldric_A, guard_mesh, dais):
    sh = G["sh"]
    N = G["N"]
    fz = G["floor_z"]
    rig = c["rig"]
    AX, AY = 0.30, 57.35
    rig.location = (AX, AY, 0)
    rig.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
    A = Actor(c, ctrl)
    rd, T = A.rd, A.T
    info = idle_info(A, idle_k)
    for f in range(1, N + 1):
        A.set_anchor(f, Vector((AX, AY, 0)), 0.0)
    A.leg_ik()
    knee_poles(A)

    # ---------------- seated (1 .. RISE0), rise (RISE0 .. RISE1)
    RISE0, RISE1 = sh("51", 0.0) - 4, sh("51", 1.0)
    LIFT0, LIFT1 = sh("23", 0.1), sh("23", 1.0)
    plinth = fz(0.3, 57.0)
    feet_seat = {"L": Vector((AX + 0.17, 56.93, plinth + A.ankle_h)), "R": Vector((AX - 0.15, 56.90, plinth + A.ankle_h))}
    hip_seat = Vector((AX, 57.26, 2.33))
    hip_stand = Vector((AX, 56.98, plinth + A.hip_h * 0.995))
    # seated pose (D eulers), head on the left hand
    seat_lean = {
        "spine05": (-6, 2, 0), "spine04": (-3, 2, 0), "spine03": (0, 2, 0), "spine02": (2, 2, -2),
        "spine01": (3, 3, -2), "neck01": (2, 2, 0), "neck02": (3, 3, 0), "neck03": (2, 3, 0), "head": (6, 9, 2),
    }
    seat_up = {
        "spine05": (-6, 1, 0), "spine04": (-2, 1, 0), "spine03": (0, 0, 0), "spine02": (1, 0, 0),
        "spine01": (2, 0, 0), "neck01": (1, 0, 0), "neck02": (2, 0, 0), "neck03": (1, 0, 0), "head": (2, 0, 0),
    }
    rise_fwd = {
        "spine05": (10, 0, 0), "spine04": (8, 0, 0), "spine03": (6, 0, 0), "spine02": (6, 0, 0),
        "spine01": (4, 0, 0), "neck01": (-4, 0, 0), "neck02": (-4, 0, 0), "head": (-4, 0, 0),
    }

    def blendpose(pa, pb, t):
        out = {}
        for b in set(pa) | set(pb):
            va = pa.get(b, (0, 0, 0))
            vb = pb.get(b, (0, 0, 0))
            out[b] = tuple(x + (y - x) * t for x, y in zip(va, vb))
        return out
    root_seat = (-14, 7, 0)
    root_up = (-12, 3, 0)
    for f in range(1, RISE1 + 1):
        t_lift = ramp(f, LIFT0, LIFT1, smoother)
        pose = blendpose(seat_lean, seat_up, t_lift)
        rr = tuple(a + (b - a) * t_lift for a, b in zip(root_seat, root_up))
        hip = hip_seat.copy()
        # shot 36: leans forward a little to look down at him; 48 laugh; 50 leans in, quiet
        fwd = window(f, sh("36", 0.0), sh("36", 0.35), sh("37", 0.9), sh("38", 0.3)) * 7 + \
            window(f, sh("50", 0.1), sh("50", 0.4), sh("51", 0.0), sh("51", 0.2)) * 5
        pose["spine02"] = tuple(a + b for a, b in zip(pose["spine02"], (fwd * 0.6, 0, 0)))
        pose["spine01"] = tuple(a + b for a, b in zip(pose["spine01"], (fwd * 0.6, 0, 0)))
        # rise
        if f >= RISE0:
            u = (f - RISE0) / (RISE1 - RISE0)
            lean = math.sin(math.pi * min(1, u * 1.15)) if u < 0.87 else 0.0
            pose = blendpose(pose, rise_fwd, min(1, lean * 1.3))
            rr = tuple(a + (b - a) * smooth(u * 1.4) for a, b in zip(rr, (12 * lean, 0, 0)))
            hu = smoother(max(0, (u - 0.18) / 0.82))
            hip = hip_seat.lerp(hip_stand, hu) + Vector((0, -0.12 * math.sin(math.pi * hu), 0.02 * math.sin(math.pi * hu)))
        w_override = 1.0 if f < RISE1 - 8 else 1.0 - ramp(f, RISE1 - 8, RISE1 + 6)
        T.put_pose(f, pose, w=1.0)
        T.set("root", f, rd.C("root", D(*rr)))
        T.set_loc(f, T.root_loc_for_hip(A.to_arm(f, hip), T.q("root", f)))
    # standing base from RISE1-12 on (idle mocap upper body)
    idle_base(A, idle_k, info, RISE1 - 12, N, k0=50, w_fn=lambda f: ramp(f, RISE1 - 12, RISE1 + 8))
    # arms while seated: FK under the IK (rest-ish relaxed)
    fingers(A, 1, N, "relaxed")

    # ---------------- locomotion after the rise
    W1a, W1b = RISE1 + 14, sh("53", 0.0) - 30          # platform walk while speaking L15
    W2a, W2b = W1b + 4, sh("53", 1.0) + 2              # stairs: 6 treads down to the bottom step
    W3a, W3b = sh("62", 0.0), sh("62", 1.0)            # approach: steps off the last step toward Aldric
    feet_stand = {s: (Vector((feet_seat[s].x, feet_seat[s].y - 0.02, feet_seat[s].z)), 0.0, 0.0) for s in ("L", "R")}
    plan = [
        ("stand", RISE1 + 1, W1a - 1, (AX, 56.93), 0.0),
        ("walk", W1a, W1b, S.Path([(AX, 56.93), (0.22, 56.2), (0.04, 54.0), (0.0, 50.38)]),
         dict(step_len=0.62, width=0.11, first="R", accel=0.22)),
        ("stand", W1b + 1, W2a - 1, (0.0, 50.38), 0.0),
        ("walk", W2a, W2b, S.Path([(0.0, 50.38), (0.0, 47.26)]),
         dict(step_len=0.52, width=0.12, first="L", accel=0.12, lift=0.06)),
        ("stand", W2b + 1, W3a - 1, (0.0, 47.26), 0.0),
        ("walk", W3a, W3b, S.Path([(0.0, 47.26), (0.0, 46.70)]),
         dict(step_len=0.5, width=0.13, first="R", accel=0.35, lift=0.05)),
        ("stand", W3b + 1, N, (0.0, 46.70), 0.0),
    ]
    L = loco(A, plan, fz, info, k0=50, start_feet=feet_stand)
    # seated/rising feet + anchor
    seat_mats = {}
    for f in range(1, RISE1 + 1):
        L[f] = dict(anchor=Vector((AX, AY, 0)), yaw=0.0, stand=True, planted={"L": True, "R": True},
                    feet={s: (feet_seat[s] if f < RISE0 + 6 else feet_seat[s].lerp(feet_stand[s][0], ramp(f, RISE0 + 6, RISE1)), 0.0, 0.0) for s in ("L", "R")},
                    hip=None)
    apply_loco(A, {f: L[f] for f in range(1, RISE1 + 1)}, 1, RISE1, w_fn=lambda f: 0.0)
    # the walking hips only take over after the rise
    for f in range(RISE1 + 1, N + 1):
        pass
    apply_loco(A, L, RISE1 + 1, N, w_fn=lambda f: ramp(f, RISE1 + 1, RISE1 + 6), swing_arms=("L",), lean=2.5)
    flush_goals(A)
    for s in ("L", "R"):
        A.ik_influence("leg" + s, 1, N, lambda f: 1.0)
    A.loco = L

    # ---------------- arms: seated sources (cheek / armrest / knee), spear sources
    head_b = rig.data.bones["head"]
    hb = head_b.head_local
    cheek = S.bone_child("kaelen_handL_cheek", ctrl, rig, "head", hb + Vector((0.105, -0.035, -0.075)),
                         S.wrist_rot(rig, "L", Vector((-0.15, 0.1, 1)), Vector((-1, -0.25, 0.1))))
    armrest = S.ctrl_empty("kaelen_handL_armrest", ctrl)
    armrest.matrix_world = Matrix.Translation((0.78, 56.98, 2.70)) @ S.wrist_rot(rig, "L", Vector((-0.1, -1, -0.45)), Vector((0, -0.2, -1))).to_4x4()
    kb = rig.data.bones["upperleg02.R"]
    kneeR = S.bone_child("kaelen_handR_knee", ctrl, rig, "upperleg02.R", kb.tail_local + Vector((0.01, -0.10, 0.13)),
                         Matrix.Rotation(math.radians(90), 3, "X") @ S.wrist_rot(rig, "R", Vector((0.15, -1, -0.5)), Vector((0, 0.1, -1))))
    kbL = rig.data.bones["upperleg02.L"]
    kneeL = S.bone_child("kaelen_handL_knee", ctrl, rig, "upperleg02.L", kbL.tail_local + Vector((-0.01, -0.12, 0.13)),
                         Matrix.Rotation(math.radians(90), 3, "X") @ S.wrist_rot(rig, "L", Vector((-0.15, -1, -0.5)), Vector((0, 0.1, -1))))
    A.kaelen_sources = dict(cheek=cheek, armrest=armrest, kneeR=kneeR, kneeL=kneeL)
    return A, L


def kaelen_arms(A, spear, aldric_A):
    """After the spear timeline is known: hand goals + influences."""
    sh = G["sh"]
    N = G["N"]
    s = A.kaelen_sources
    RISE0, RISE1 = sh("51", 0.0) - 4, sh("51", 1.0)
    LIFT0, LIFT1 = sh("23", 0.1), sh("23", 1.0)
    reach = spear.grips["kaelen_R_vert"]
    point = spear.grips["kaelen_R_point"]
    lgrip = spear.grips["kaelen_L_point"]
    A.arm_ik({"L": [s["cheek"], s["armrest"], s["kneeL"], lgrip], "R": [s["kneeR"], reach, point]})
    # left: cheek -> armrest (shot 23) -> released at the rise -> spear (rear grip) from shot 62
    A.src_influence("armL", s["armrest"], 1, N, lambda f: ramp(f, LIFT0 + 2, LIFT1 + 4))
    A.src_influence("armL", s["kneeL"], 1, N, lambda f: 0.0)
    A.src_influence("armL", lgrip, 1, N, lambda f: 1.0 if f > sh("62", 0.3) else 0.0)
    GL = sh("62", 0.35)
    A.ik_influence("armL", 1, N, lambda f: (1.0 - ramp(f, RISE0, RISE0 + 10)) + ramp(f, GL, GL + 14))
    # right: knee while seated, then free; reaches back (55), grips (61), points (62+)
    RB0, RB1 = sh("55", 0.25), sh("55", 0.95)
    A.src_influence("armR", reach, 1, N, lambda f: 1.0 if f > RISE1 else 0.0)
    P0 = sh("62", 0.0)
    A.src_influence("armR", point, 1, N, lambda f: ramp(f, P0 - 4, P0 + 16))
    A.ik_influence("armR", 1, N, lambda f: (1.0 - ramp(f, RISE0, RISE0 + 10)) + ramp(f, RB0, RB1))
    # elbow poles
    pL, pR = A.ik["armL"]["pole"], A.ik["armR"]["pole"]
    A.set_vec(pL, "location", 1, N, lambda f: (0.75, 0.25, 2.0) if f < RISE1 else (0.6, 0.5, 1.0))
    def poleR(f):
        if f < RISE1:
            return (-0.6, 0.3, 2.3)
        if f < P0:
            return (-0.7, -0.2, 1.3)
        return (-0.7, 0.4, 0.9)
    A.set_vec(pR, "location", 1, N, poleR)
    # fingers: right closes on the spear (61), left closes when it joins
    G61 = sh("61", 0.1)
    fingers(A, G61, N, "fist", w_fn=lambda f: ramp(f, G61, G61 + 7), sides=("R",))
    fingers(A, RB0, G61, "open", w_fn=lambda f: window(f, RB0, RB1, G61 - 1, G61 + 1), sides=("R",))
    fingers(A, GL, N, "fist", w_fn=lambda f: ramp(f, GL + 4, GL + 12), sides=("L",))


def kaelen_acting(A):
    sh = G["sh"]
    N = G["N"]
    T = A.T
    # head turn toward Adrian (31), back to Aldric
    for f in range(1, N + 1):
        tA = window(f, sh("31", 0.05), sh("31", 0.25), sh("32", 0.6), sh("33", 0.1))
        T.add("head", f, D(0, 0, -16 * tA))
        T.add("neck02", f, D(0, 0, -8 * tA))
        # 36: looks down at him (with the lean)
        dn = window(f, sh("36", 0.0), sh("36", 0.3), sh("38", 0.8), sh("39", 0.5))
        T.add("head", f, D(7 * dn, 0, 0))
        # 35: faint laugh (one breathy shake); 48: laugh builds, stops dead at 49
        l35 = window(f, sh("35", 0.0), sh("35", 0.1), sh("35", 0.45), sh("35", 0.6))
        a = 0.0
        if sh("48") <= f < sh("49"):
            u = (f - sh("48")) / (sh("49") - sh("48"))
            a = 0.25 + 1.4 * u * u
        a = max(a, 0.5 * l35)
        if a > 0:
            ph = math.sin(2 * math.pi * f / 4.2)
            T.add("spine01", f, D(2.2 * a * ph, 0, 0))
            T.add("spine02", f, D(1.5 * a * ph, 0, 0))
            T.add("head", f, D(-6 * a - 1.5 * a * ph, 0, 0))
            for s_, sg in (("L", 1), ("R", -1)):
                T.add(f"clavicle.{s_}", f, D(0, -sg * 2.5 * a * (ph * 0.5 + 0.5), 0))
        # 49: stopped dead -> instantly level, cold, a little forward
        st = ramp(f, sh("49"), sh("49") + 3)
        T.add("head", f, D(2 * st * (1 - ramp(f, sh("51"), sh("51", 0.5))), 0, 0))
        # 52: speaks down at him from the dais (looks down)
        d52 = window(f, sh("52", 0.0), sh("52", 0.1), sh("53", 0.2), sh("53", 0.6))
        T.add("head", f, D(9 * d52, 0, 0))
        # 62+: head tilts down toward the kneeling man, 67 leans closer
        d62 = ramp(f, sh("62", 0.2), sh("62", 1.0))
        lean = ramp(f, sh("67", 0.0), sh("67", 1.0), smoother)
        T.add("head", f, D(7 * d62 + 3 * lean, 0, 0))
        T.add("spine02", f, D(7 * lean, 0, 0))
        T.add("spine01", f, D(9 * lean, 0, 0))
        T.add("spine05", f, D(5 * lean, 0, 0))
    breathe(A, 1, N, amp=0.9, period=4.3, seed=0.4)
    head_life(A, 1, N, amp=0.6, seed=5.0)
    speech_nods(A, ["L02", "L03", "L04", "L06", "L07", "L09", "L10", "L11", "L14", "L15", "L17", "L18", "L19", "L20"], amp=1.3)


# ============================================================================================ dais guards + spear handover
def dais_guards(Cd, ctrl, idle_g, spear_mesh, kaelen_A):
    sh = G["sh"]
    N = G["N"]
    fz = G["floor_z"]
    out = {}
    KL = kaelen_A.loco
    # Kaelen's stair timing
    stairs0 = min(f for f, r in KL.items() if f > sh("51") and not r["stand"] and r["anchor"].y < 50.5)
    for nm, sg, k0 in (("guard09", -1, 120), ("guard10", 1, 260)):
        c = Cd[nm]
        x0, y0 = sg * 2.6, 55.4
        c["rig"].location = (x0, y0, 0)
        c["rig"].rotation_euler = (0, 0, 0)
        bpy.context.view_layer.update()
        A = Actor(c, ctrl)
        info = idle_info(A, idle_g)
        A.leg_ik()
        knee_poles(A)
        W1a, W1b = sh("52", 0.12) + (8 if sg > 0 else 0), stairs0 + 4
        W2a, W2b = W1b + 3, sh("55", 0.2) + (4 if sg > 0 else 0)
        xs = sg * 0.62
        plan = [
            ("stand", 1, W1a - 1, (x0, y0), 0.0),
            ("walk", W1a, W1b, S.Path([(x0, y0), (sg * 1.6, 53.5), (sg * 0.8, 51.4), (xs, 50.38)]),
             dict(step_len=0.62, width=0.12, first="L" if sg < 0 else "R", accel=0.2)),
            ("stand", W1b + 1, W2a - 1, (xs, 50.38), 0.0),
            ("walk", W2a, W2b, S.Path([(xs, 50.38), (xs, 47.78)]),
             dict(step_len=0.52, width=0.13, first="R" if sg < 0 else "L", accel=0.12, lift=0.06)),
            ("stand", W2b + 1, N, (xs, 47.78), 0.0),
        ]
        L = loco(A, plan, fz, info, k0=k0)
        idle_base(A, idle_g, info, 1, N, k0=k0, speed=0.8)
        apply_loco(A, L, 1, N, swing_arms=("L",), lean=2.0)
        flush_goals(A)
        for s in ("L", "R"):
            A.ik_influence("leg" + s, 1, N, lambda f: 1.0)
        fingers(A, 1, N, "relaxed", sides=("L",))
        fingers(A, 1, N, "fist", sides=("R",))
        breathe(A, 1, N, amp=0.8, period=4.4, seed=0.2 * k0)
        A.loco = L
        A.sg = sg
        out[nm] = A
    return out


def spear_timeline(gW, gE, kaelen_A, aldric_A, spear_mesh):
    """Both dais spears. gW (guard09, on Kaelen's right) hands his over (shots 55-61)."""
    sh = G["sh"]
    N = G["N"]
    spears = {}
    for A in (gW, gE):
        sp = Spear(f"Spear_{A.name}", spear_mesh)
        for f in range(1, N + 1):
            r = A.loco[f]
            fl = (r["feet"]["L"][0].z + r["feet"]["R"][0].z) / 2 - A.ankle_h
            mw = Matrix.Translation(r["anchor"]) @ Matrix.Rotation(r["yaw"], 4, "Z")
            off = GUARD_SPEAR_SIDE.copy()
            lift = 0.0 if r["stand"] else 0.12
            butt = mw @ off
            butt.z = fl + lift + 0.0
            sp.mats[f] = Spear.frame(butt, Vector((0, 0, 1)))
        spears[A.name] = sp
        A.spear = sp
    # ---- the handover (guard09 -> Kaelen)
    sp = spears[gW.name]
    K = kaelen_A
    # Kaelen's receiving hand: behind-right of him, low; spear vertical there
    KA = K.loco[sh("55", 0.5)]["anchor"]
    kz = K.loco[sh("55", 0.5)]["feet"]["L"][0].z - K.ankle_h
    hand_pt = Vector((KA.x - 0.36, KA.y + 0.26, kz + 0.98))
    aK0 = 0.95                         # Kaelen's grip along the shaft at the handover
    aG = 1.38                          # guard's grip
    present = Vector((hand_pt.x, hand_pt.y, hand_pt.z - aK0))     # butt position, shaft vertical
    side_butt = lambda f: sp.mats[f].translation.copy()
    O0, O1 = sh("57", 0.0), sh("57", 0.75)          # offer
    H0 = sh("56", 0.0)
    P0, P1 = sh("60", 0.0), sh("60", 1.0)           # wipe + present again
    G61 = sh("61", 0.1)
    rel = sh("61", 0.6)
    gA = gW.loco[O0]["anchor"]
    rest_butt = side_butt(O0)
    held = rest_butt.lerp(present, 0.82) + Vector((0, 0.06, 0.05))     # offered but short of the hand
    up = Vector((0, 0, 1))
    tilt_body = Vector((0.15, 0.25, 1)).normalized()
    wipe_c = Vector((gA.x - 0.05, gA.y - 0.05, 0.0))
    fl = gW.loco[O0]["feet"]["L"][0].z - gW.ankle_h
    for f in range(H0, N + 1):
        if f < O0:
            m = sp.mats[f]
        elif f < P0:
            u = ramp(f, O0, O1)
            b = rest_butt.lerp(held, u)
            b.z += 0.03 * math.sin(math.pi * u)
            # hesitant hold: drifts back a little mid-line, comes forward again
            b += Vector((0, 0.05, 0)) * window(f, sh("59", 0.3), sh("59", 0.45), sh("59", 0.8), sh("59", 0.95))
            tr = 0.004 * window(f, O0 + 4, O0 + 10, P0 - 2, P0 + 2)
            b += Vector((noise1(3, f / 1.3) * tr, noise1(5, f / 1.2) * tr, noise1(9, f / 1.4) * tr * 0.6))
            m = Spear.frame(b, up)
        elif f < P1 - 8:
            # pull back, shaft across the tunic (diagonal), rubbed along its length twice
            u = ramp(f, P0, P0 + 6)
            rub = math.sin(2 * math.pi * max(0, f - (P0 + 6)) / 8.0) * 0.10 * ramp(f, P0 + 6, P0 + 9)
            d = tilt_body
            b0 = Vector((wipe_c.x - 0.05, wipe_c.y - 0.12, fl + 0.30)) + d * rub
            bh = held.lerp(b0, u)
            dd = up.lerp(d, u).normalized()
            m = Spear.frame(bh, dd)
        else:
            u = ramp(f, P1 - 8, P1)
            b0 = Vector((wipe_c.x - 0.05, wipe_c.y - 0.12, fl + 0.30))
            bh = b0.lerp(present, u)
            dd = tilt_body.lerp(up, u).normalized()
            m = Spear.frame(bh, dd)
            if f >= P1:
                m = Spear.frame(present, up)
        sp.mats[f] = m
    # ---- after the grip: Kaelen brings it forward and lowers the point to the cheek
    A0 = sh("62", 0.0)
    gap_keys = [(sh("62", 0.0), 0.60), (sh("63", 0.0), 0.32), (sh("64", 0.5), 0.22), (sh("65", 0.0), 0.16),
                (sh("65", 0.7), 0.075), (N, 0.07)]
    aK_keys = [(G61, aK0), (A0 + 6, aK0), (A0 + 26, 1.28), (N, 1.28)]

    def cheek(f):
        p = aldric_A.world_bone(f, "head")
        Mh = aldric_A.world_bone_mat(f, "head").to_3x3()
        # Aldric's left cheek: head-local offsets (forward = -Y in his armature)
        return p + Mh @ Vector((0.075, 0.0, 0.11)) * 0 + aldric_A.anchor_rot(f) @ Vector((0.085, -0.10, 0.10))
    for f in range(G61, N + 1):
        aK = keyval(aK_keys, f)
        if f < A0 + 4:
            sp.mats[f] = Spear.frame(present, up)
            continue
        C = cheek(f)
        Kh = K.world_bone(f, "spine02")
        # hand point: comes forward at his right hip, then sits so the tip is `gap` from the cheek
        gap = keyval(gap_keys, f)
        reach = 2.2 - aK
        side = K.anchor_rot(f) @ Vector((-0.22, -0.32, 0))
        Hn = Vector((Kh.x, Kh.y, Kh.z - 0.12)) + side
        u_dir = (C - Hn).normalized()
        Hn = C - u_dir * (reach + gap)
        # swing in from vertical
        sw = ramp(f, A0 + 4, A0 + 28)
        hand0 = present + Vector((0, 0, aK0))
        Hf = hand0.lerp(Hn, sw)
        u = up.lerp(u_dir, smooth(sw)).normalized()
        # a slow drift / tremble of the point while he talks (never resting)
        dr = 0.012 * ramp(f, A0 + 30, A0 + 50)
        u = (u + Vector((noise1(21, f / 30.0) * dr, 0, noise1(22, f / 34.0) * dr))).normalized()
        sp.mats[f] = Spear.frame(Hf - u * aK, u)
    sp.aK_keys = aK_keys
    sp.present_butt = present
    return spears, dict(aK0=aK0, aG=aG, present=present, O0=O0, P0=P0, P1=P1, G61=G61, rel=rel, hand_pt=hand_pt)


def spear_grips(gW, gE, K, spears, info):
    sh = G["sh"]
    N = G["N"]
    spW, spE = spears[gW.name], spears[gE.name]
    # guards: right hand on their spear all along (guard09 lets go after the handover)
    for A, sp in ((gW, spW), (gE, spE)):
        palm_ref = 10
        r = A.loco[palm_ref]
        body = r["anchor"]
        bp = sp.mats[palm_ref].translation
        palm = bp - body
        palm.z = 0
        g = grip_on_spear(A, "R", sp, f"{A.name}_grip", 1.12 if A is gE else info["aG"] - 0.26, palm_ref, palm)
        srcs = {"R": [g]}
        if A is gW:
            # the presenting grip (shaft in front of him) + left hand for the wipe
            pr = info["P1"]
            gp = grip_on_spear(A, "R", sp, f"{A.name}_grip_present", info["aG"], pr,
                               sp.mats[pr].translation - A.loco[pr]["anchor"] + Vector((0, 0, 0)))
            gw = grip_on_spear(A, "L", sp, f"{A.name}_gripL_wipe", info["aG"] - 0.55, info["P0"] + 10,
                               Vector((0.3, 0.6, 0.2)))
            srcs = {"R": [g, gp], "L": [gw]}
        A.arm_ik(srcs)
        A.set_vec(A.ik["armR"]["pole"], "location", 1, N, lambda f: (-0.55, 0.45, 1.05) if A is gE else (-0.55, 0.4, 0.95))
        if A is gE:
            A.ik_influence("armR", 1, N, lambda f: 1.0)
        else:
            O0, P0, P1, rel = info["O0"], info["P0"], info["P1"], info["rel"]
            A.src_influence("armR", gp, 1, N, lambda f: ramp(f, O0 - 2, O0 + 6))
            A.ik_influence("armR", 1, N, lambda f: 1.0 - ramp(f, rel, rel + 12))
            A.ik_influence("armL", 1, N, lambda f: window(f, P0 + 1, P0 + 6, P1 - 6, P1 - 1))
            A.set_vec(A.ik["armL"]["pole"], "location", 1, N, lambda f: (0.55, 0.35, 0.95))
            # trembling fingers while offering
            T = A.T
            for f in range(O0, P0):
                tr = window(f, O0 + 3, O0 + 8, P0 - 3, P0)
                for j in (1, 2, 3):
                    for fi in (2, 3, 4, 5):
                        T.add(f"finger{fi}-{j}.R", f, D(5.0 * tr * noise1(fi * 3 + j, f / 1.1), 0, 0))
            # hesitate (56): weight back, head dips; swallow handled in face
            for f in range(sh("56"), sh("57")):
                w = window(f, sh("56"), sh("56", 0.3), sh("56", 0.8), sh("57"))
                T.add("spine02", f, D(-2 * w, 0, 0))
                T.add("head", f, D(5 * w, 0, 0))
            for f in range(P0, P1 + 4):          # embarrassed: head ducks while wiping
                w = window(f, P0, P0 + 4, P1 - 4, P1 + 4)
                T.add("head", f, D(10 * w, 0, -4 * w))
                T.add("spine01", f, D(4 * w, 0, 0))
    # Kaelen's grips on the guard's spear
    pr = info["P1"]
    KA = K.loco[pr]["anchor"]
    gv = grip_on_spear(K, "R", spW, "kaelen_R_vert", info["aK0"], pr, spW.mats[pr].translation - KA)
    ref = sh("64", 0.5)
    sh_dir = spW.mats[ref].to_3x3() @ Vector((0, 0, 1))
    gpnt = grip_on_spear(K, "R", spW, "kaelen_R_point", 1.28, ref, Vector((0.25, 0.0, -1)))
    gl = grip_on_spear(K, "L", spW, "kaelen_L_point", 1.28 - 0.42, ref, Vector((-0.2, 0.0, -1)))
    # grip slides along the shaft (aK) on the pointing grips
    for e, off in ((gpnt, 0.0), (gl, -0.42)):
        base = e.matrix_basis.copy()
        loc0 = base.translation.copy()
        def zf(f, off=off, loc0=loc0):
            return (loc0.x, loc0.y, loc0.z - 1.28 + keyval(spW.aK_keys, f))
        K.set_vec(e, "location", 1, N, zf)
    spW.grips.update({"kaelen_R_vert": gv, "kaelen_R_point": gpnt, "kaelen_L_point": gl})


# ============================================================================================ Adrian
def adrian(c, marks, ctrl, idle_a, doc):
    sh = G["sh"]
    N = G["N"]
    fz = G["floor_z"]
    rig = c["rig"]
    x0, y0 = -2.08, 57.0
    rig.location = (x0, y0, 0)
    rig.rotation_euler = (0, 0, math.radians(-12))
    bpy.context.view_layer.update()
    A = Actor(c, ctrl)
    rd, T = A.rd, A.T
    info = idle_info(A, idle_a)
    A.leg_ik()
    knee_poles(A)
    W0, W1 = sh("31", 0.0) - 6, sh("32", 1.0) + 2
    x1 = 2.08
    plan = [
        ("stand", 1, W0 - 1, (x0, y0), math.radians(-12)),
        ("walk", W0, W1, S.Path([(x0, y0), (-1.9, 58.4), (-1.3, 58.95), (1.3, 58.95), (1.9, 58.4), (x1, y0)]),
         dict(step_len=0.6, width=0.1, first="L", accel=0.18, end_heading=(-0.25, -1.0))),
        ("stand", W1 + 1, N, (x1, y0), math.atan2(-0.25, 1.0)),
    ]
    L = loco(A, plan, fz, info, k0=200)
    idle_base(A, idle_a, info, 1, N, k0=200, speed=0.7,
              bones=[b for b in idle_a["Q"] if not b.startswith(("upperarm", "lowerarm", "wrist", "shoulder"))])
    apply_loco(A, L, 1, N, lean=1.5)
    flush_goals(A)
    for s in ("L", "R"):
        A.ik_influence("leg" + s, 1, N, lambda f: 1.0)
    A.loco = L
    # ---- hands behind the back: right holds the document, left clasps the right wrist
    hb = rd.tail(rd.fk(lambda b: Quaternion(), Vector(), ["root"]), "root")
    pR = hb + Vector((-0.03, 0.20, -0.04))
    rotR = S.wrist_rot(rig, "R", Vector((0.75, 0.15, -0.6)), Vector((0, 1, 0.1)))
    backR = S.bone_child("adrian_handR_back", ctrl, rig, "spine05", pR, rotR)
    pLw = hb + Vector((0.07, 0.215, 0.02))
    rotL = S.wrist_rot(rig, "L", Vector((-0.85, 0.1, -0.35)), Vector((0, -1, 0.1)))
    backL = S.bone_child("adrian_handL_back", ctrl, rig, "spine05", pLw, rotL)
    # ---- reading position in front of the chest (both hands on the open document)
    docA, docB = doc
    front_R = S.bone_child("adrian_handR_front", ctrl, rig, "spine03", hb + Vector((-0.12, -0.30, 0.22)),
                           S.wrist_rot(rig, "R", Vector((0.35, -0.3, 0.9)), Vector((0.5, -0.8, 0))))
    # left hand: on leaf B's far edge (follows the document)
    lb = S.ctrl_empty("adrian_handL_doc", ctrl, 0.03)
    lb.parent = docB
    A.arm_ik({"R": [backR, front_R], "L": [backL, lb]})
    U0, U1 = sh("40", 0.0) - 26, sh("40", 0.0)          # hands come to the front
    O0, O1 = sh("40", 0.05), sh("40", 0.95)             # unfold
    A.src_influence("armR", front_R, 1, N, lambda f: ramp(f, U0, U1))
    A.src_influence("armL", lb, 1, N, lambda f: ramp(f, U1 - 4, U1 + 3))
    for s in ("L", "R"):
        A.ik_influence("arm" + s, 1, N, lambda f: 1.0)
    A.set_vec(A.ik["armR"]["pole"], "location", 1, N, lambda f: (-0.5, 0.6, 1.0) if f < U0 + 8 else (-0.5, 0.3, 0.8))
    A.set_vec(A.ik["armL"]["pole"], "location", 1, N, lambda f: (0.5, 0.6, 1.0) if f < U0 + 8 else (0.5, 0.3, 0.8))
    fingers(A, 1, N, "relaxed")
    fingers(A, 1, N, "fist", w_fn=lambda f: 0.55, sides=("R",))
    # the document: in the right hand (bone parent), leaf B unfolds
    docA.parent = rig
    docA.parent_type = "BONE"
    docA.parent_bone = "wrist.R"
    wb = rig.data.bones["wrist.R"]
    tailm = wb.matrix_local @ Matrix.Translation((0, wb.length, 0))
    fr_ = (rig.data.bones["finger3-1.R"].head_local - wb.head_local).normalized()
    kn = rig.data.bones["finger2-1.R"].head_local - rig.data.bones["finger5-1.R"].head_local
    palm = (kn.cross(rig.data.bones["finger3-1.R"].head_local - wb.head_local)).normalized()
    # doc frame (rest space): fold axis X along the fingers, leaves extend +Y away from the thumb side
    X = fr_
    Z = palm
    Y = Z.cross(X)
    M = Matrix((X, Y, Z)).transposed().to_4x4()
    M.translation = wb.head_local + fr_ * 0.075 + palm * 0.02 - Y * 0.02
    docA.matrix_parent_inverse = Matrix.Identity(4)
    docA.matrix_basis = tailm.inverted() @ M
    # left hand goal on leaf B's free edge (leaf B local: y = 0.15 is the far edge)
    lb.matrix_basis = Matrix.Translation((0.0, 0.20, 0.015)) @ S.wrist_rot(rig, "L", Vector((0, -1, 0)), Vector((0, 0, 1))).to_4x4()
    fr = list(range(1, N + 1))
    S.write_curve(docB, "rotation_euler", 0, fr, [math.radians(178 * (1 - ramp(f, O0, O1, smoother))) for f in fr])
    # ---- acting: chin down to watch Aldric, slight smile handled in face; 58: eyes drop
    for f in range(1, N + 1):
        T.add("head", f, D(6, 0, 0))
        rd_ = window(f, sh("41", 0.0), sh("41", 0.1), sh("42", 0.9), sh("43", 0.2))
        T.add("head", f, D(6 * rd_, 0, 0))
        T.add("spine02", f, D(2 * rd_, 0, 0))
    breathe(A, 1, N, amp=0.8, period=4.1, seed=0.7)
    head_life(A, 1, N, amp=0.6, seed=9.0)
    speech_nods(A, ["L08", "L12", "L16"], amp=1.4)
    return A
