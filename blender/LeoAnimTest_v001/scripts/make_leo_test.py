"""Leo Hartley 10 s animation test (1080x1920 / preview 540x960, 60 fps, one continuous camera).

blender -b leo_rigged.blend --python make_leo_test.py -- --mocap <CMU BVH dir> --assets <polyhaven dir> --out scene.blend

Story: Leo walks in (4 steps, feet planted), stops and settles, notices an apple on a table (head leads, then
shoulders, then hips), brows up / eyes wide / small smile, reaches (hand opens before contact), grips and lifts it,
looks at it and blinks. Breathing and micro-sway in the idle (mocap), finger and wrist follow-through.

Body motion = CMU mocap retargeted (mocap_retarget.py), never hand-keyed:
  S1 16_33  0.05-2.38 s  slow walk, stop
  S2 111_28 0.3-2.6 s    standing still (settle)
  S3 144_24 9.5-11.9 s   turn + forward-right reach (contact at 10.70 s)
  S4 144_25 7.2-12.0 s   standing (same subject as S3; its right-arm reaches are replaced by the hold IK)
Layers on top: foot lock (IK), head/neck look-at, spine lead for the turn, right-hand IK for the lift/hold,
fingers (pre-shape, grip), face shape keys, breathing on the chest.
"""
import argparse
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
RIGS = os.path.normpath(os.path.join(HERE, "../../characters/cast/rigged/scripts"))
sys.path.insert(0, RIGS)
import mocap_retarget as mr  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--mocap", required=True)
ap.add_argument("--assets", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--frames", type=int, default=600)
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])

FPS = 60
NF = args.frames
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, NF
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
body = next(o for o in bpy.data.objects if o.type == "MESH" and o.parent == rig)
RI = mr.RigInfo(rig)


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def ramp(f, f0, f1):
    return smooth((np.asarray(f, float) - f0) / max(1e-6, (f1 - f0)))


# ---------------------------------------------------------------------------------------------- 1. clips
SEGS = [
    ("16/16_33.bvh", 0.05, 2.38),
    ("111/111_28.bvh", 0.3, 2.6),
    ("144/144_24.bvh", 9.5, 11.9),
    ("144/144_25.bvh", 7.2, 12.0),
]
BLEND = 18
WALK_YAW = math.radians(-12.0)     # walk heading offset (rotates S1 about Z)

segs = []
scale = None
for path, t0, t1 in SEGS:
    P, R = mr.load_clip(os.path.join(args.mocap, path), t0, t1)
    loc, pos, s = mr.retarget(RI, P, R, hip_scale=scale)
    scale = scale or s
    # pelvis heading from the source hip joints (left - right)
    left = (P["lhip"] - P["rhip"])[1:]
    fw = np.cross(left, [0, 0, 1.0])
    yaw = np.arctan2(fw[:, 1], fw[:, 0])
    segs.append({"loc": loc, "pos": pos, "yaw": np.unwrap(yaw), "n": len(pos)})
    print("SEG", path, t0, t1, "frames", len(pos))

Rrest_h = RI.rest["Hips"]
head_h = RI.head["Hips"]


def rotz(a):
    c, s_ = math.cos(a), math.sin(a)
    return np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1.0]])


bones = RI.order
frames_q = {b: [] for b in bones}
frames_p = []
cursor_end_pos = None
cursor_end_yaw = None
starts = []
total = 0
prev = None
for k, sg in enumerate(segs):
    n = sg["n"]
    if k == 0:
        th = WALK_YAW - sg["yaw"][:10].mean() + (-math.pi / 2)    # walk toward -Y (camera), offset by WALK_YAW
        T = -(rotz(th) @ sg["pos"][0]) * np.array([1, 1, 0])
    else:
        j = prev["n"] - BLEND
        th = prev["yaw_w"][j:j + 6].mean() - sg["yaw"][:6].mean()
        T = (prev["pos_w"][j] - rotz(th) @ sg["pos"][0]) * np.array([1, 1, 0])
    Rz = rotz(th)
    pos_w = sg["pos"] @ Rz.T + T
    hq = sg["loc"]["Hips"]
    Rl = mr.mat_from_quat(hq)
    Rw = np.einsum("ij,njk->nik", Rrest_h, Rl)
    Rw = np.einsum("ij,njk->nik", Rz, Rw)
    sg["loc"]["Hips"] = mr.quat_from_mat(np.einsum("ji,njk->nik", Rrest_h, Rw))
    sg["pos_w"] = pos_w
    sg["yaw_w"] = sg["yaw"] + th
    sg["start"] = 0 if k == 0 else prev["start"] + prev["n"] - BLEND
    prev = sg
total = segs[-1]["start"] + segs[-1]["n"]
print("assembled frames", total)
Q = {b: np.zeros((total, 4)) for b in bones}
POS = np.zeros((total, 3))
WS = np.zeros(total)
for k, sg in enumerate(segs):
    s0 = sg["start"]
    n = sg["n"]
    w = np.ones(n)
    if k > 0:
        w[:BLEND] = smooth((np.arange(BLEND) + 0.5) / BLEND)
    for b in bones:
        q = sg["loc"][b]
        cur = Q[b][s0:s0 + n]
        if k == 0:
            Q[b][s0:s0 + n] = q
        else:
            mixed = q.copy()
            mixed[:BLEND] = mr.slerp(cur[:BLEND], q[:BLEND], w[:BLEND])
            Q[b][s0:s0 + n] = mixed
    cur = POS[s0:s0 + n].copy()
    POS[s0:s0 + n] = sg["pos_w"] if k == 0 else (1 - w[:, None]) * cur + w[:, None] * sg["pos_w"]
for b in bones:
    Q[b] = Q[b][:NF]
POS = POS[:NF]
S3 = segs[2]["start"]
F_CONTACT = S3 + int(round((10.70 - 9.5) * FPS))       # 0-based frame index of the grip
print("S starts", [s["start"] for s in segs], "contact", F_CONTACT + 1)


# ---------------------------------------------------------------------------------------------- 2. numpy FK
def fk(Q, POS, need=None):
    """armature-space rotation (n,3,3) and head position (n,3) per bone"""
    Rw, Hd = {}, {}
    n = len(POS)
    for b in bones:
        p = RI.parent[b]
        L = mr.mat_from_quat(Q[b])
        rest = RI.rest[b]
        if p is None:
            Rw[b] = np.einsum("ij,njk->nik", rest, L)
            Hd[b] = np.repeat(RI.head[b][None], n, 0)
        else:
            off = RI.rest[p].T @ rest
            Rw[b] = np.einsum("nij,jk,nkl->nil", Rw[p], off, L)
            rel = RI.rest[p].T @ (RI.head[b] - RI.head[p])
            Hd[b] = Hd[p] + np.einsum("nij,j->ni", Rw[p], rel)
        if b == "Hips":
            Hd[b] = RI.head[b] + POS - POS[:1] * 0 + 0      # set below
    return Rw, Hd


# hips: armature-space position. POS is the scaled source hip path; put its standing height on the rig's rest
def hips_fix(POS):
    return POS


def fk_full(Q, POS):
    Rw, Hd = {}, {}
    n = len(POS)
    for b in bones:
        p = RI.parent[b]
        L = mr.mat_from_quat(Q[b])
        rest = RI.rest[b]
        if p is None:
            Rw[b] = np.einsum("ij,njk->nik", rest, L)
            Hd[b] = np.repeat(RI.head[b][None], n, 0)
            continue
        off = RI.rest[p].T @ rest
        Rw[b] = np.einsum("nij,jk,nkl->nil", Rw[p], off, L)
        if b == "Hips":
            Hd[b] = POS.copy()
        else:
            rel = RI.rest[p].T @ (RI.head[b] - RI.head[p])
            Hd[b] = Hd[p] + np.einsum("nij,j->ni", Rw[p], rel)
    return Rw, Hd


def tail_of(Rw, Hd, b):
    ln = np.linalg.norm(RI.tail[b] - RI.head[b])
    return Hd[b] + Rw[b][:, :, 1] * ln


# ground: the standing feet in the walk-stop must rest at their rest height
Rw, Hd = fk_full(Q, POS)
ank_rest = 0.5 * (RI.head["Foot.L"][2] + RI.head["Foot.R"][2])
fz = np.minimum(Hd["Foot.L"][:, 2], Hd["Foot.R"][:, 2])
# per segment: the stance foot of each clip must rest at the rig's ankle height (subjects differ)
offc = np.zeros(NF)
wsum = np.zeros(NF)
for k, sg in enumerate(segs):
    s0, n = sg["start"], sg["n"]
    a0, a1 = min(NF, s0 + (BLEND if k else 0)), min(NF, s0 + n - BLEND)
    if a1 <= a0:
        a1 = min(NF, s0 + n)
    dzk = ank_rest - np.percentile(fz[a0:a1], 12)
    w = np.zeros(NF)
    w[s0:min(NF, s0 + n)] = 1.0
    if k:
        w[s0:min(NF, s0 + BLEND)] = smooth((np.arange(min(NF, s0 + BLEND) - s0) + 0.5) / BLEND)
    if k < len(segs) - 1:
        e0 = s0 + n - BLEND
        if e0 < NF:
            w[e0:min(NF, s0 + n)] = 1 - smooth((np.arange(min(NF, s0 + n) - e0) + 0.5) / BLEND)
    offc += w * dzk
    wsum += w
    print("ground offset seg", k, round(dzk, 3))
POS[:, 2] += offc / np.maximum(wsum, 1e-6)


# ---------------------------------------------------------------------------------------------- 3. set placement
Rw, Hd = fk_full(Q, POS)
fc = F_CONTACT
hand_R = Rw["Hand.R"][fc]
wr = Hd["Hand.R"][fc]
hand_dir = hand_R[:, 1]
mid1 = Hd["Middle1.R"][fc]
# palm normal in world: the rig's palm-side axis is -Z of the hand bone
palm_n = -hand_R[:, 2]
APPLE_R = 0.045
palm_c = wr + 0.55 * (mid1 - wr)
apple_c = palm_c + palm_n * (APPLE_R + 0.012)
print("contact frame", fc + 1, "wrist", wr.round(3), "palm normal", palm_n.round(2), "apple", apple_c.round(3))
TABLE_TOP = apple_c[2] - APPLE_R


# ---------------------------------------------------------------------------------------------- 4. layers
def aim_layer(Q, POS, bone, target, weight, max_deg=60.0, axis_local=None, yaw_only=False):
    """rotate `bone` (pose-local) so its forward axis points more toward target (per frame weight)"""
    Rw, Hd = fk_full(Q, POS)
    R = Rw[bone]
    hpos = Hd[bone]
    out = Q[bone].copy()
    for i in range(len(POS)):
        w = weight[i]
        if w <= 1e-4:
            continue
        fwd = -R[i][:, 2] if axis_local is None else R[i] @ axis_local   # bone -Z ~ forward for spine/head rolls
        fwd = R[i] @ np.array([0, 0, 1.0])
        tgt = target[i] - hpos[i]
        if yaw_only:
            tgt[2] = fwd[2] / max(1e-6, np.linalg.norm(fwd[:2])) * np.linalg.norm(tgt[:2])
        tgt /= np.linalg.norm(tgt)
        f = fwd / np.linalg.norm(fwd)
        A = mr.align(f, tgt)
        ang = math.degrees(math.acos(np.clip((np.trace(A) - 1) / 2, -1, 1)))
        s_ = min(1.0, max_deg / max(ang, 1e-6))
        qa = mr.quat_from_mat(A[None])[0]
        qa = mr.slerp(np.array([1.0, 0, 0, 0]), qa, w * s_)
        Aw = mr.mat_from_quat(qa)
        # world delta -> local: L' = L . (Rw^T Aw Rw)
        Ld = R[i].T @ Aw @ R[i]
        L = mr.mat_from_quat(Q[bone][i]) @ Ld
        out[i] = mr.quat_from_mat(L[None])[0]
    Q[bone] = out
    # keep quaternion continuity
    for i in range(1, len(out)):
        if np.dot(Q[bone][i], Q[bone][i - 1]) < 0:
            Q[bone][i] = -Q[bone][i]


f = np.arange(NF)
F_NOTICE = 172            # 0-based: head starts to turn
APPLE = np.repeat(apple_c[None], NF, 0)
# before the grip the head looks at the apple; after the lift it looks at the apple in the hand (set later)
LOOK_TGT = APPLE.copy()

# spine lead for the turn (shoulders follow the head ~10 frames later), released as the mocap hips turn
w_sp = 0.35 * ramp(f, F_NOTICE + 12, F_NOTICE + 40) * (1 - ramp(f, S3 + 10, S3 + 50))
aim_layer(Q, POS, "Spine2", APPLE, w_sp, 25, yaw_only=True)

# ---------------------------------------------------------------------------------------------- 5. right hand: grip, lift, hold
Rw, Hd = fk_full(Q, POS)
F_LIFT0 = fc + 16
F_LOOK = fc + 92
chest = Hd["Spine2"]
spR = Rw["Spine2"]
# look pose relative to the chest frame: in front of the sternum, a little to the right, chin height minus
fwd_c = -spR[:, :, 2] if False else None
neck = Hd["Neck"]
headp = Hd["Head"]
# body forward from the hips (rest forward -Y)
hip_fwd = np.einsum("nij,j->ni", Rw["Hips"], RI.rest["Hips"].T @ np.array([0, -1.0, 0]))
hip_fwd[:, 2] = 0
hip_fwd /= np.linalg.norm(hip_fwd, axis=1, keepdims=True)
right = np.cross(hip_fwd, [0, 0, 1.0])
look_pt = neck + hip_fwd * 0.40 + right * 0.11 + np.array([0, 0, -0.07])
FKhand = Hd["Hand.R"].copy()
Rhand_fk = Rw["Hand.R"].copy()
tgt = FKhand.copy()
# hold: the apple stays where it is at contact until the lift starts (hand stays on it)
hold_c = FKhand[fc]
for i in range(fc, NF):
    if i < F_LIFT0:
        tgt[i] = hold_c + (FKhand[i] - hold_c) * ramp(i, fc + 6, F_LIFT0) * 0.4
    else:
        t = ramp(i, F_LIFT0, F_LOOK)
        start = hold_c + (FKhand[F_LIFT0] - hold_c) * 0.4
        # arc: up first, then in toward the body
        mid = 0.5 * (start + look_pt[i]) + np.array([0, 0, 0.06])
        a = (1 - t) ** 2 * start + 2 * (1 - t) * t * mid + t * t * look_pt[i]
        tgt[i] = a
# hand orientation at the look pose: palm up, fingers pointing forward-left (toward the face's line of sight)
look_R = np.zeros((NF, 3, 3))
for i in range(NF):
    y = hip_fwd[i] * 0.75 - right[i] * 0.45 + np.array([0, 0, 0.10])
    y /= np.linalg.norm(y)
    z = np.array([0, 0, -1.0])                      # bone +Z = back of the hand -> down (palm up)
    z = z - y * (z @ y)
    z /= np.linalg.norm(z)
    x = np.cross(y, z)
    look_R[i] = np.stack([x, y, z], 1)
hand_rot_tgt = Rhand_fk.copy()
qa = mr.quat_from_mat(Rhand_fk)
qb = mr.quat_from_mat(look_R)
for i in range(fc, NF):
    t = ramp(i, F_LIFT0, F_LOOK)
    hold_q = qa[fc]
    base = mr.slerp(hold_q, qa[i], 0.4 * ramp(i, fc + 6, F_LIFT0)) if i < F_LIFT0 else mr.slerp(hold_q, qa[F_LIFT0], 0.4)
    hand_rot_tgt[i] = mr.mat_from_quat(mr.slerp(base, qb[i], t))
# subtle life while holding: slow drift with the breath
breath = np.sin(2 * np.pi * f / (3.6 * FPS))
tgt[F_LOOK:] += np.outer(breath[F_LOOK:], [0, 0, 0.006])
ik_w = ramp(f, fc - 4, fc + 2)
# apple centre in the hand frame at contact
M_hand_c = np.eye(4)
M_hand_c[:3, :3] = Rhand_fk[fc]
M_hand_c[:3, 3] = FKhand[fc]
apple_in_hand = np.linalg.inv(M_hand_c) @ np.r_[apple_c, 1.0]

# head look: apple on the table, then the apple in the hand
apple_path = APPLE.copy()
for i in range(fc, NF):
    M = np.eye(4)
    M[:3, :3] = hand_rot_tgt[i]
    M[:3, 3] = tgt[i]
    apple_path[i] = (M @ apple_in_hand)[:3]
w_neck = 0.35 * ramp(f, F_NOTICE, F_NOTICE + 22)
w_head = 0.6 * ramp(f, F_NOTICE - 2, F_NOTICE + 16)
aim_layer(Q, POS, "Neck", apple_path, w_neck, 12)
aim_layer(Q, POS, "Head", apple_path, w_head, 22)

# breathing: chest pitch + a little shoulder lift, 3.6 s period
for b, amp in (("Spine1", 0.5), ("Spine2", 0.8)):
    for i in range(NF):
        d = Quaternion((1, 0, 0), math.radians(amp) * breath[i])
        q = Quaternion(Q[b][i]) @ d
        Q[b][i] = np.array(q)
for s_ in ("L", "R"):
    for i in range(NF):
        d = Quaternion((1, 0, 0), math.radians(-0.6) * max(0, breath[i]))
        Q[f"Shoulder.{s_}"][i] = np.array(Quaternion(Q[f"Shoulder.{s_}"][i]) @ d)

# the S4 clip's own right-arm reaches must not shrug the right clavicle while he holds the apple
qref = Q["Shoulder.R"][segs[3]["start"] - 1].copy()
for i in range(segs[3]["start"] - BLEND, NF):
    t = ramp(i, segs[3]["start"] - BLEND, segs[3]["start"])
    Q["Shoulder.R"][i] = mr.slerp(Q["Shoulder.R"][i], qref, 0.85 * t)

# ---------------------------------------------------------------------------------------------- 6. foot lock
Rw, Hd = fk_full(Q, POS)
lock = {}
for s_ in ("L", "R"):
    a = Hd[f"Foot.{s_}"]
    toe = Hd[f"Toe.{s_}"]
    v = np.r_[0, np.linalg.norm(np.diff(a[:, :2], axis=0), axis=1)] * FPS
    vt = np.r_[0, np.linalg.norm(np.diff(toe[:, :2], axis=0), axis=1)] * FPS
    low = (a[:, 2] < ank_rest + 0.035)
    contact = low & (v < 0.35) & (vt < 0.45)
    # standing (both feet slow): the foot is planted even if the clip lifts its heel a little
    contact |= (a[:, 2] < ank_rest + 0.08) & (v < 0.18) & (vt < 0.25)
    # clean: fill gaps < 4 frames, drop runs < 6
    c = contact.copy()
    i = 0
    runs = []
    while i < NF:
        if c[i]:
            j = i
            while j < NF and c[j]:
                j += 1
            runs.append([i, j])
            i = j
        else:
            i += 1
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] < 4:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    merged = [r for r in merged if r[1] - r[0] >= 6]
    P_t = a.copy()
    R_t = Rw[f"Foot.{s_}"].copy()
    wgt = np.zeros(NF)
    for r0, r1 in merged:
        k0 = r0 + np.argmin(v[r0:r1] + 0.0)
        pin = a[r0:r1].mean(0)
        pin[:2] = a[k0, :2] if r1 - r0 < 30 else a[r0:r1, :2].mean(0)
        pin[2] = max(ank_rest, min(pin[2], ank_rest + 0.01))
        for i in range(r0, r1):
            P_t[i] = pin
        # blend in/out 5 frames
        for i in range(max(0, r0 - 5), r0):
            t = smooth((i - (r0 - 5)) / 5.0)
            P_t[i] = a[i] + (pin - a[i]) * t
        for i in range(r1, min(NF, r1 + 5)):
            t = smooth((i - r1) / 5.0)
            P_t[i] = pin + (a[i] - pin) * t
    # foot never under the floor
    P_t[:, 2] = np.maximum(P_t[:, 2], ank_rest - 0.003)
    lock[s_] = (P_t, R_t, merged)
    print("foot", s_, "contacts", merged)

# knee poles from FK
poles = {}
for s_ in ("L", "R"):
    hp_, kn, an = Hd[f"UpLeg.{s_}"], Hd[f"Leg.{s_}"], Hd[f"Foot.{s_}"]
    mid = 0.5 * (hp_ + an)
    d = kn - mid
    d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
    poles[s_] = kn + d * 0.5
el = Hd["ForeArm.R"]
sh = Hd["Arm.R"]
d = el - 0.5 * (sh + FKhand)
d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
pole_el = el + d * 0.4
# while the IK holds the apple: elbow out to the side and down (never into the chest)
for i in range(NF):
    w = ramp(i, fc - 10, fc + 20)
    if w > 0:
        out_p = sh[i] + right[i] * 0.45 + np.array([0, 0, -0.35]) - hip_fwd[i] * 0.05
        pole_el[i] = (1 - w) * pole_el[i] + w * out_p

# ---------------------------------------------------------------------------------------------- 7. write keys
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
eb = rig.data.edit_bones
for nm, src in (("FootLock.L", "Foot.L"), ("FootLock.R", "Foot.R"), ("HandLock.R", "Hand.R"),
                ("KneePole.L", None), ("KneePole.R", None), ("ElbowPole.R", None)):
    if nm in eb:
        continue
    b = eb.new(nm)
    if src:
        b.head, b.tail, b.roll = eb[src].head, eb[src].tail, eb[src].roll
    else:
        b.head, b.tail = Vector((0, 0, 0)), Vector((0, 0.05, 0))
    b.parent = eb["root"]
    b.use_deform = False
bpy.ops.object.mode_set(mode="POSE")
pb = rig.pose.bones
for s_ in ("L", "R"):
    c = pb[f"Leg.{s_}"].constraints["IK_leg"]
    c.subtarget = f"FootLock.{s_}"
    c.pole_subtarget = f"KneePole.{s_}"
    c.influence = 1.0
    cr = pb[f"Foot.{s_}"].constraints.new("COPY_ROTATION")
    cr.name = "lock_rot"
    cr.target, cr.subtarget = rig, f"FootLock.{s_}"
c = pb["ForeArm.R"].constraints["IK_arm"]
c.subtarget = "HandLock.R"
c.pole_subtarget = "ElbowPole.R"
cr = pb["Hand.R"].constraints.new("COPY_ROTATION")
cr.name = "lock_rot"
cr.target, cr.subtarget = rig, "HandLock.R"
for b in pb:
    b.rotation_mode = "QUATERNION"

act = bpy.data.actions.new("LeoTest")
rig.animation_data_create()
rig.animation_data.action = act
FR = np.arange(1, NF + 1, dtype=float)


def put(path, idx, vals, group=None):
    """fast keyframe writer (one key per frame, linear-ish auto handles)"""
    fcv = None
    try:
        fcv = act.fcurve_ensure_for_datablock(rig, path, index=idx, group_name=group or "") if hasattr(act, "fcurve_ensure_for_datablock") else None
    except Exception:
        fcv = None
    if fcv is None:
        try:
            fcv = act.fcurves.new(path, index=idx, action_group=group or "")
        except Exception:
            fcv = rig.animation_data.action.fcurves.find(path, index=idx)
    fcv.keyframe_points.clear()
    fcv.keyframe_points.add(len(vals))
    co = np.empty(2 * len(vals))
    co[0::2] = FR[:len(vals)]
    co[1::2] = vals
    fcv.keyframe_points.foreach_set("co", co)
    fcv.keyframe_points.foreach_set("interpolation", [1] * len(vals))   # LINEAR between per-frame keys
    fcv.update()
    return fcv


def put_rot(bname, q):
    for k in range(4):
        put(f'pose.bones["{bname}"].rotation_quaternion', k, q[:, k], bname)


def put_loc(bname, l):
    for k in range(3):
        put(f'pose.bones["{bname}"].location', k, l[:, k], bname)


def world_to_local_loc(bname, P):
    rest = np.array(rig.data.bones[bname].matrix_local)
    return (P - rest[:3, 3]) @ rest[:3, :3]


def world_to_local_rot(bname, R):
    rest = np.array(rig.data.bones[bname].matrix_local)[:3, :3]
    return mr.quat_from_mat(np.einsum("ji,njk->nik", rest, R))


for b in bones:
    if b in ("root",):
        continue
    if b == "Hips":
        put_loc("Hips", world_to_local_loc("Hips", POS))
    put_rot(b, Q[b])
for s_ in ("L", "R"):
    P_t, R_t, _ = lock[s_]
    put_loc(f"FootLock.{s_}", world_to_local_loc(f"FootLock.{s_}", P_t))
    put_rot(f"FootLock.{s_}", world_to_local_rot(f"FootLock.{s_}", R_t))
    put_loc(f"KneePole.{s_}", world_to_local_loc(f"KneePole.{s_}", poles[s_]))
put_loc("HandLock.R", world_to_local_loc("HandLock.R", tgt))
put_rot("HandLock.R", world_to_local_rot("HandLock.R", hand_rot_tgt))
put_loc("ElbowPole.R", world_to_local_loc("ElbowPole.R", pole_el))
put('pose.bones["ForeArm.R"].constraints["IK_arm"].influence', 0, ik_w)
put('pose.bones["Hand.R"].constraints["lock_rot"].influence', 0, ik_w)

# ---------------------------------------------------------------------------------------------- 8. fingers
FING = ("Index", "Middle", "Ring", "Pinky")
GRIP = {"Index": (-38, -48, -28), "Middle": (-44, -52, -30), "Ring": (-50, -52, -30), "Pinky": (-56, -50, -30)}
OPEN = {"Index": (12, 4, 2), "Middle": (10, 4, 2), "Ring": (8, 4, 2), "Pinky": (6, 4, 2)}
SPREAD = {"Index": 6, "Middle": 1, "Ring": -4, "Pinky": -9}


def euler_q(x=0, y=0, z=0):
    return np.array(Quaternion(Vector((1, 0, 0)), math.radians(x)) @ Quaternion(Vector((0, 0, 1)), math.radians(z))
                    @ Quaternion(Vector((0, 1, 0)), math.radians(y)))


F_PRE0, F_PRE1 = fc - 34, fc - 10       # hand opens while it travels
F_CL0, F_CL1 = fc - 3, fc + 7           # fingers close on contact
for fn in FING:
    for i in (1, 2, 3):
        qs = np.zeros((NF, 4))
        for fr in range(NF):
            o = ramp(fr, F_PRE0, F_PRE1) * (1 - ramp(fr, F_CL0, F_CL1))
            g = ramp(fr, F_CL0, F_CL1)
            x = OPEN[fn][i - 1] * o + GRIP[fn][i - 1] * g
            z = (SPREAD[fn] if i == 1 else 0) * o + (SPREAD[fn] * 0.3 if i == 1 else 0) * g
            # follow-through: fingers trail the wrist a little during the walk (small, delayed)
            x += 3.0 * math.sin(2 * math.pi * (fr - 6 - 2 * i) / (1.1 * FPS)) * (1 - ramp(fr, 120, 150))
            qs[fr] = euler_q(x=x, z=z)
        put_rot(f"{fn}{i}.R", qs)
        # left hand: relaxed, slight curl change with the arm swing (follow-through), never frozen
        ql = np.zeros((NF, 4))
        for fr in range(NF):
            x = -6 - 4 * (i == 2) + 4.0 * math.sin(2 * math.pi * (fr - 8 - 2 * i) / (1.1 * FPS)) * (1 - ramp(fr, 120, 150))
            x += 2.0 * math.sin(2 * math.pi * fr / (4.3 * FPS) + i)
            ql[fr] = euler_q(x=x)
        put_rot(f"{fn}{i}.L", ql)
# thumb: opens with the hand, then wraps the apple
for i in (1, 2, 3):
    qs = np.zeros((NF, 4))
    for fr in range(NF):
        o = ramp(fr, F_PRE0, F_PRE1) * (1 - ramp(fr, F_CL0, F_CL1))
        g = ramp(fr, F_CL0, F_CL1)
        x = (8 if i > 1 else 0) * o + ((-10, -22, -25)[i - 1]) * g
        z = (14 if i == 1 else 0) * o + (-12 if i == 1 else 0) * g
        qs[fr] = euler_q(x=x, z=z)
    put_rot(f"Thumb{i}.R", qs)

# ---------------------------------------------------------------------------------------------- 9. face
kb = body.data.shape_keys.key_blocks
for k_ in kb[1:]:
    k_.value = 0.0          # un-keyed face keys rest at neutral
body.data.shape_keys.animation_data_create()
fact = bpy.data.actions.new("LeoFace")
body.data.shape_keys.animation_data.action = fact


def face(name, keys):
    path = f'key_blocks["{name}"].value'
    try:
        fcv = fact.fcurves.new(path)
    except Exception:
        fcv = fact.fcurve_ensure_for_datablock(body.data.shape_keys, path)
    for fr_, v_ in keys:
        k = fcv.keyframe_points.insert(fr_, v_)
        k.interpolation = "BEZIER"
        k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
    fcv.update()


def blink(t0, dur=9, amt=1.0):
    return [(t0, 0), (t0 + dur * 0.4, amt), (t0 + dur * 0.55, amt), (t0 + dur, 0)]


N1 = F_NOTICE + 1
blinks = blink(64) + blink(148) + blink(N1 + 40, 8) + blink(fc + 40, 8) + [(F_LOOK + 30, 0), (F_LOOK + 36, 1), (F_LOOK + 41, 1), (F_LOOK + 50, 0)] + blink(F_LOOK + 150)
blinks = sorted(blinks)
face("BLINK_L", blinks)
face("BLINK_R", [(t + (1 if j % 4 in (1, 2) else 0), v) for j, (t, v) in enumerate(blinks)])
face("BROWS_UP", [(1, 0), (N1 + 4, 0), (N1 + 14, 0.75), (N1 + 50, 0.45), (fc, 0.25), (F_LOOK - 10, 0.2), (F_LOOK + 8, 0.5), (F_LOOK + 60, 0.3), (NF, 0.25)])
face("EYES_WIDE", [(1, 0), (N1 + 3, 0), (N1 + 11, 0.8), (N1 + 45, 0.35), (fc, 0.15), (F_LOOK, 0.1), (F_LOOK + 8, 0.35), (F_LOOK + 40, 0.15), (NF, 0.1)])
face("SMILE", [(1, 0), (N1 + 18, 0), (N1 + 45, 0.35), (fc, 0.25), (F_LOOK, 0.3), (F_LOOK + 40, 0.55), (NF, 0.5)])
face("V_O", [(1, 0), (N1 + 6, 0), (N1 + 13, 0.22), (N1 + 30, 0)])
face("BROWS_DOWN", [(1, 0), (fc - 30, 0), (fc - 10, 0.25), (fc + 8, 0.25), (fc + 25, 0)])   # concentration on the reach

# ---------------------------------------------------------------------------------------------- 10. set, apple, table
def append(blend, name):
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.objects = [n for n in src.objects]
    objs = [o for o in dst.objects if o]
    for o in objs:
        sc.collection.objects.link(o)
    return objs


A = args.assets
apple = [o for o in append(os.path.join(A, "food_apple_01/food_apple_01_2k.blend"), "food_apple_01") if o.type == "MESH"][0]
tabs = append(os.path.join(A, "round_wooden_table_01/round_wooden_table_01_2k.blend"), "round_wooden_table_01")
table = next(o for o in tabs if o.name.startswith("round_wooden_table_01") and "bolts" not in o.name)
for o in tabs:
    if o is not table:
        o.parent = table
bpy.context.view_layer.update()
# apple: origin to the centre of its bounds
ab = [apple.matrix_world @ Vector(c) for c in apple.bound_box]
a_ctr = sum(ab, Vector()) / 8
a_min_z = min(v.z for v in ab)
a_h = max(v.z for v in ab) - a_min_z
ascale = (2 * APPLE_R) / max(apple.dimensions)
apple.scale = (ascale,) * 3
bpy.context.view_layer.update()
# table: top at TABLE_TOP, near edge a safe distance in front of Leo at the contact
tb = [table.matrix_world @ Vector(c) for c in table.bound_box]
t_h = max(v.z for v in tb) - min(v.z for v in tb)
ts = TABLE_TOP / t_h
table.scale = (ts,) * 3
bpy.context.view_layer.update()
t_rad = 0.5 * table.dimensions.x
# put the apple 0.12 m in from the table's edge toward the table centre (away from Leo)
fwd_c = hip_fwd[fc]
tc = apple_c[:2] + fwd_c[:2] * (t_rad - 0.14)
table.location = (tc[0], tc[1], 0)
print("table scale", ts, "radius", t_rad, "centre", tc, "top", TABLE_TOP)

# apple keys: on the table until the grip, then in the hand (baked after the IK is evaluated)
apple.rotation_mode = "QUATERNION"
apple.animation_data_create()

# ---------------------------------------------------------------------------------------------- 11. bake apple from the evaluated hand
for m in body.modifiers:
    m.show_viewport = False
apple_local_off = None
mats = []
for fr in range(1, NF + 1):
    sc.frame_set(fr)
    hb = rig.pose.bones["Hand.R"]
    mats.append(np.array(rig.matrix_world @ hb.matrix))
mats = np.array(mats)
Mc = mats[fc]
off = np.linalg.inv(Mc)
rest_M = np.eye(4)
rest_M[:3, 3] = apple_c
# apple's own orientation: stem up
in_hand = off @ rest_M
locs, rots = [], []
for i in range(NF):
    M = rest_M if i < fc else mats[i] @ in_hand
    locs.append(M[:3, 3])
    rots.append(mr.quat_from_mat(M[None, :3, :3])[0])
locs = np.array(locs)
rots = np.array(rots)
for i in range(1, NF):
    if np.dot(rots[i], rots[i - 1]) < 0:
        rots[i] = -rots[i]
aact = bpy.data.actions.new("Apple")
apple.animation_data.action = aact
# the mesh origin is at its base: offset so the centre follows the path
ctr_off = (a_ctr - apple.location) * ascale if False else Vector((0, 0, a_h * ascale * 0.5))
for k in range(3):
    try:
        fcv = aact.fcurves.new("location", index=k)
    except Exception:
        fcv = aact.fcurve_ensure_for_datablock(apple, "location", index=k)
    fcv.keyframe_points.add(NF)
    co = np.empty(2 * NF)
    co[0::2] = FR
    co[1::2] = locs[:, k]
    fcv.keyframe_points.foreach_set("co", co)
    fcv.keyframe_points.foreach_set("interpolation", [1] * NF)
for k in range(4):
    try:
        fcv = aact.fcurves.new("rotation_quaternion", index=k)
    except Exception:
        fcv = aact.fcurve_ensure_for_datablock(apple, "rotation_quaternion", index=k)
    fcv.keyframe_points.add(NF)
    co = np.empty(2 * NF)
    co[0::2] = FR
    co[1::2] = rots[:, k]
    fcv.keyframe_points.foreach_set("co", co)
    fcv.keyframe_points.foreach_set("interpolation", [1] * NF)
# re-centre the apple mesh on its origin so the path is its centre
me = apple.data
vs = np.empty(len(me.vertices) * 3, np.float32)
me.vertices.foreach_get("co", vs)
vs = vs.reshape(-1, 3)
vs -= 0.5 * (vs.min(0) + vs.max(0))
me.vertices.foreach_set("co", vs.ravel())
me.update()
for m in body.modifiers:
    m.show_viewport = True
np.save(os.path.splitext(args.out)[0] + "_apple_path.npy", locs)
np.save(os.path.splitext(args.out)[0] + "_hand_mats.npy", mats)

# ---------------------------------------------------------------------------------------------- 12. world, floor, lights
world = bpy.data.worlds.new("SkyGradient")
sc.world = world
world.use_nodes = True
nt = world.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
out = nt.nodes.new("ShaderNodeOutputWorld")
tc_ = nt.nodes.new("ShaderNodeTexCoord")
sep = nt.nodes.new("ShaderNodeSeparateXYZ")
ramp_ = nt.nodes.new("ShaderNodeValToRGB")
ramp_.color_ramp.elements[0].position = 0.0
ramp_.color_ramp.elements[1].position = 1.0


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)


ramp_.color_ramp.elements[0].color = srgb("#0E8FCF")     # bottom
ramp_.color_ramp.elements[1].color = srgb("#5CCFF5")     # top
bg_cam = nt.nodes.new("ShaderNodeBackground")
bg_cam.inputs[1].default_value = 1.0
bg_light = nt.nodes.new("ShaderNodeBackground")
bg_light.inputs[0].default_value = (0.62, 0.78, 0.95, 1)
bg_light.inputs[1].default_value = 0.35
lp = nt.nodes.new("ShaderNodeLightPath")
mix = nt.nodes.new("ShaderNodeMixShader")
nt.links.new(tc_.outputs["Window"], sep.inputs[0])
nt.links.new(sep.outputs["Y"], ramp_.inputs[0])
nt.links.new(ramp_.outputs[0], bg_cam.inputs[0])
nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
nt.links.new(bg_light.outputs[0], mix.inputs[1])
nt.links.new(bg_cam.outputs[0], mix.inputs[2])
nt.links.new(mix.outputs[0], out.inputs[0])

bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
floor = bpy.context.object
floor.name = "ShadowFloor"
floor.is_shadow_catcher = True
fm = bpy.data.materials.new("ShadowFloor")
floor.data.materials.append(fm)


def area(name, loc, target, energy, size, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.size = size
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return lo


ctr = Vector((float(POS[fc, 0]), float(POS[fc, 1]), 1.1))
area("Key", ctr + Vector((0.6, -3.6, 2.3)), ctr + Vector((0, 0, 0.3)), 300, 3.0, (1.0, 0.97, 0.93))
area("Fill", ctr + Vector((3.0, -1.6, 1.3)), ctr, 120, 3.5, (0.93, 0.96, 1.0))
area("Fill2", ctr + Vector((-2.6, -2.2, 1.2)), ctr, 80, 3.5, (0.95, 0.97, 1.0))
area("Rim", ctr + Vector((0.8, 3.0, 2.8)), ctr + Vector((0, 0, 0.5)), 220, 2.0, (0.85, 0.93, 1.0))

# ---------------------------------------------------------------------------------------------- 13. camera (one continuous move)
cd = bpy.data.cameras.new("Cam")
cd.lens = 40
cd.sensor_fit = "VERTICAL"
cam = bpy.data.objects.new("Cam", cd)
sc.collection.objects.link(cam)
sc.camera = cam
Rw2, Hd2 = fk_full(Q, POS)
chest_p = Hd2["Spine2"]
head_p = Hd2["Head"]
# look target: body centre while walking, then between his face and the apple
hips_p = Hd2["Hips"]
tgt_pts = np.zeros((NF, 3))
for i in range(NF):
    body_pt = hips_p[i] + np.array([0, 0, 0.12])
    a_ = ramp(i, 150, 260)
    face_apple = 0.5 * head_p[i] + 0.5 * apple_path[i]
    up_pt = (1 - a_) * body_pt + a_ * (0.55 * chest_p[i] + 0.45 * face_apple)
    b_ = ramp(i, F_LOOK - 60, F_LOOK + 10)
    tgt_pts[i] = (1 - b_) * up_pt + b_ * (0.6 * head_p[i] + 0.4 * apple_path[i] + np.array([0, 0, -0.03]))
k_ = 30
pad = np.pad(tgt_pts, ((k_, k_), (0, 0)), mode="edge")
ker = np.hanning(2 * k_ + 1)
ker /= ker.sum()
tgt_s = np.stack([np.convolve(pad[:, j], ker, "valid") for j in range(3)], 1)
# camera framings ~1 s apart, absolute (relative to where Leo stops); smoothed into one continuous move
Sxy = np.array([hips_p[160, 0], hips_p[160, 1], 0.0])
key_f = np.array([0, 75, 150, 230, 300, 360, 430, 520, NF - 1])
key_p = np.array([
    [0.15, -5.6, 1.30],
    [0.35, -4.9, 1.30],
    [0.65, -4.2, 1.32],
    [0.85, -3.9, 1.40],
    [1.05, -3.7, 1.45],   # contact: frontal-left, table, apple and reach in view
    [1.35, -3.0, 1.52],
    [1.50, -2.25, 1.58],  # look: face + apple
    [1.30, -2.05, 1.60],
    [1.18, -1.95, 1.60],
]) + Sxy
cp = np.stack([np.interp(np.arange(NF), key_f, key_p[:, j]) for j in range(3)], 1)
pad = np.pad(cp, ((45, 45), (0, 0)), mode="edge")
ker = np.hanning(91)
ker /= ker.sum()
cpos = np.stack([np.convolve(pad[:, j], ker, "valid") for j in range(3)], 1)
cd.lens = 35
cact = bpy.data.actions.new("Cam")
cam.animation_data_create()
cam.animation_data.action = cact
cam.rotation_mode = "QUATERNION"
crot = []
for i in range(NF):
    d = Vector(tgt_s[i]) - Vector(cpos[i])
    crot.append(np.array(d.to_track_quat("-Z", "Y")))
crot = np.array(crot)
for i in range(1, NF):
    if np.dot(crot[i], crot[i - 1]) < 0:
        crot[i] = -crot[i]
for path, arr, nk in (("location", cpos, 3), ("rotation_quaternion", crot, 4)):
    for k in range(nk):
        try:
            fcv = cact.fcurves.new(path, index=k)
        except Exception:
            fcv = cact.fcurve_ensure_for_datablock(cam, path, index=k)
        fcv.keyframe_points.add(NF)
        co = np.empty(2 * NF)
        co[0::2] = FR
        co[1::2] = arr[:, k]
        fcv.keyframe_points.foreach_set("co", co)
        fcv.keyframe_points.foreach_set("interpolation", [1] * NF)
cd.dof.use_dof = False

# ---------------------------------------------------------------------------------------------- 14. render settings
r = sc.render
r.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 32
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.04
sc.cycles.use_denoising = True
sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.cycles.max_bounces = 6
sc.cycles.diffuse_bounces = 3
sc.cycles.glossy_bounces = 3
sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
r.use_persistent_data = True
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 50
r.use_stamp = False
# Standard view: the backdrop renders as the exact client hex gradient (#5CCFF5 top -> #0E8FCF bottom);
# AgX shifted it to a dull teal. Lights are set for Standard so the skin stays bright but not clipped.
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
sc.view_settings.exposure = 0.0
r.image_settings.file_format = "PNG"
r.filepath = "//render/f_"
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=args.out, compress=True)
print("SAVED", args.out, "contact frame", fc + 1, "look frame", F_LOOK + 1)
