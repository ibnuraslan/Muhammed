"""GoatOwner v010 stage B: the acting (owner, goat, rescuer), the one stick, the rope, dust, the ONE camera (no cuts), VO.
blender -b A.blend --python 02_animate.py -- <vo.mp3> <out.blend>
Built to the client's VO word timestamps from the start (layout.BEATS). No time-stretching: every motion is keyed at 1x.
The violence stays off the animal: the stick only threatens and strikes the dirt; the goat flinches and backs away."""
import bpy, sys, math, random, os
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read())
exec(open(PIPE + "/hand_poses.py").read())
exec(open(HERE + "/lib_anim.py").read())
exec(open(HERE + "/layout.py").read())          # after anim_lib: our ground_z (porch, treads) replaces its own
args = sys.argv[sys.argv.index("--") + 1:]
VO, OUT = args[0], args[1]
random.seed(32)
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print("LOG", s)
O = bpy.data.objects
V = Vector
def lerp(a, b, t): return a + (b - a) * t
def ss(x): return smoothstep(x)

# ================================================================== rigs
def setup_human(rig):
    CT_ = make_human_ctrl(rig); add_hand_limits(rig)
    for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'
    for s in "LR":                     # MPFB rest elbow ~46 deg: open the IK limit so arms can straighten (LESSONS 8)
        lo = rig.pose.bones["lowerarm01." + s]; lo.use_ik_limit_x = True; lo.ik_min_x = math.radians(-40); lo.ik_max_x = math.radians(145)
    return CT_, Human(CT_)
OW, RS = O["Owner"], O["Rescuer"]
CTO, HO = setup_human(OW)
CTR, HR = setup_human(RS)
GR = O["Goat_rig"]; GQ = Rig(GR)
for pb in GR.pose.bones: pb.rotation_mode = 'QUATERNION'
for k in LEGS:                          # hooves: IK targets live on the root
    pass
ST, RO, CA = O["Stick"], O["Rope"], O["Carrot"]

# heading helpers: rest faces -Y; yaw/heading theta faces (sin t, -cos t)
def yaw_to(p_from, p_to):
    d = (V(p_to) - V(p_from)).to_2d(); return math.degrees(math.atan2(d.x, -d.y))
def fwd(yaw_deg):
    t = math.radians(yaw_deg); return V((math.sin(t), -math.cos(t), 0.0))
def right_of(yaw_deg):     # the character's own right (their left is +X at rest)
    t = math.radians(yaw_deg); return V((-math.cos(t), -math.sin(t), 0.0))

# ---- generic human keying ---------------------------------------------------------------
_HS = {}
def head_signs(rig):
    if rig.name in _HS: return _HS[rig.name]
    pb = rig.pose.bones["head"]; q0 = pb.rotation_quaternion.copy(); upd()
    e0 = Wh(rig, "eye.L"); out = {}
    for ax, i in (("X", 0), ("Z", 2)):
        pb.rotation_quaternion = Quaternion(V([1 if k == i else 0 for k in range(3)]), math.radians(10)); upd()
        out[ax] = Wh(rig, "eye.L") - e0; pb.rotation_quaternion = q0; upd()
    _HS[rig.name] = (1 if out["X"].z < 0 else -1, 1 if out["Z"].x > 0 else -1)
    return _HS[rig.name]

class Act:
    """one person's keyed performance: body (root, spine, head) curves sampled into keys, feet plants, hands"""
    def __init__(self, rig, ct, hm):
        self.rig, self.ct, self.h = rig, ct, hm
        self.root_h = hm.root_head.copy()
        self.sx, self.sz = head_signs(rig)
    def root(self, f, pos, yaw, flex=0.0, side=0.0, drop=0.0):
        self.h.key_root(f, V((pos[0], pos[1], ground_smooth(pos[0], pos[1]) + self.root_h.z - 0.015 - drop)), yaw=yaw, flex=flex, side=side)
    def root_free(self, f, pos3, yaw, flex=0.0, side=0.0):
        self.h.key_root(f, V(pos3), yaw=yaw, flex=flex, side=side)
    def spine(self, f, flex=0.0, twist=0.0, side=0.0):
        for n, w in Human.SPINE_W.items():
            self.ct.key_rot(n, f, [("X", flex * w), ("Y", side * w), ("Z", twist * w)])
    def head(self, f, yaw, pitch, roll=0.0):
        for n, w in (("neck01", 0.25), ("neck02", 0.25), ("neck03", 0.2), ("head", 0.3)):
            self.ct.key_rot(n, f, [("X", self.sx * pitch * w), ("Y", roll * w), ("Z", self.sz * yaw * w)])
    def foot(self, s, f, xy, yaw, lift=0.0, pitch=0.0, z=None):
        if z is None:
            self.h.key_foot(s, f, V(xy), yaw, lift, pitch)
        else:
            a = self.h.ankle[s]
            M = Matrix.Translation(V((xy[0], xy[1], z + a.z + lift))) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ \
                Matrix.Rotation(math.radians(pitch), 4, 'X') @ Matrix.Translation(-a) @ self.ct.rest("IK_foot." + s)
            self.ct.key_world("IK_foot." + s, f, M)
    def stance(self, f, pos, yaw, width=1.0, l_off=(0, 0), r_off=(0, 0), l_lift=0.0, r_lift=0.0):
        Fw, Rt = fwd(yaw), right_of(yaw)
        for s, off, lf in (("L", l_off, l_lift), ("R", r_off, r_lift)):
            base = self.h.foot_xy(s, V((pos[0], pos[1], 0)), yaw)
            c = V((pos[0], pos[1]))
            base = c + (base - c) * width
            xy = base + Fw.to_2d() * off[0] + Rt.to_2d() * off[1]
            self.foot(s, f, xy, yaw, lift=lf)
    def pole_knee(self, s, f, target):
        n = "Pole_knee." + s; pb = self.ct.PB[n]
        pb.location = self.ct.rest(n).to_3x3().inverted() @ (V(target) - self.ct.BN[n].head_local); pb.keyframe_insert("location", frame=f, group=n)
    def hand(self, s, f, W_, d, n, pole=None, pose=None, amount=1.0):
        self.h.key_hand(s, f, V(W_), V(d), V(n), pole=None if pole is None else V(pole))
        if pose: apply_pose(self.rig, s, pose, f, amount=amount)

def ground_smooth(x, y, r=0.22):
    """root height follows the walkable surface smoothly (no pops at the tread edges)"""
    acc = 0.0; n = 0
    for dx in (-r, -r / 2, 0, r / 2, r):
        for dy in (-r, 0, r):
            acc += ground_z(x + dx, y + dy); n += 1
    return acc / n

AO = Act(OW, CTO, HO)
AR = Act(RS, CTR, HR)

def sample(keys, f):
    """pchip over (frame, value|tuple) keys"""
    if isinstance(keys[0][1], (tuple, list, Vector)):
        n = len(keys[0][1]); return tuple(pchip([(k[0], k[1][i]) for k in keys])(f) for i in range(n))
    return pchip(keys)(f)

def shoulder_w(rig, s): return Wh(rig, "upperarm01." + s)
def chest_frame(rig):
    """world frame of the upper spine (forward, right, up) at the current evaluated frame"""
    M = rig.matrix_world @ rig.pose.bones["spine02"].matrix
    up = (M.to_3x3() @ V((0, 1, 0))).normalized()
    l = (Wh(rig, "upperarm01.L") - Wh(rig, "upperarm01.R")).normalized()
    f_ = up.cross(l).normalized()          # MPFB: left (+X) x up (+Z) ... forward = -Y at rest
    if f_.dot(V((0, -1, 0)) if False else f_) < 0: pass
    return f_, -l, up

def hang_target(rig, s, swing=0.0, out=0.07, drop=0.54, fwd_=0.05):
    """relaxed hanging arm target from the evaluated shoulder and the chest frame"""
    f_, r_, u_ = chest_frame(rig)
    side = r_ if s == "R" else -r_
    sh = shoulder_w(rig, s)
    W_ = sh + side * out + f_ * (fwd_ + swing) - u_ * drop
    d = (-u_ + f_ * (0.2 + 0.6 * swing)).normalized()
    n = -side
    pole = sh + side * 0.25 - f_ * 0.5 - u_ * 0.15
    return W_, d, n, pole

# ================================================================== OWNER: performance keys
# positions: the beating spot, the charge, the porch, the fall
OA = V((1.00, 2.35)); GA = V((-0.45, 2.00))
YA = yaw_to(OA, GA)
O_imp = V((1.75, 2.62))                     # where the first ram lands
GOAT_CH0 = V((-0.70, 2.05))                 # the goat's charge start (its torso)
Y_imp = yaw_to(O_imp, GOAT_CH0)
O_porch = V((5.75, 3.66))                   # on the deck, heels near the open south edge
Y_porch = 180.0                             # facing north (the goat comes up behind him)
O_land = V((5.80, 2.30))                    # pelvis on the ground, lying on his back, head to the south

# root/spine/head poses, keyed with pchip below. (frame, pos2, yaw, drop, flex_root, spine_flex, twist, side, head_yaw, head_pitch)
OK = []
def ok(f, pos, yaw, drop=0.0, fr=0.0, sf=0.0, tw=0.0, sd=0.0, hy=0.0, hp=0.0):
    OK.append((f, (pos[0], pos[1], yaw, drop, fr, sf, tw, sd, hy, hp)))
# A: beat 1 - wind-ups and strikes into the dirt beside the goat (f62, f114)
ok(1, OA, YA, 0.01, 2, 6, 0, 0, 0, 14)
ok(20, OA, YA, 0.02, 0, 2, 12, 0, 0, 10)
ok(44, OA, YA + 4, 0.00, -4, -8, 26, 2, 4, -4)       # stick overhead, leaning back, twisted to his right
ok(58, OA, YA, 0.15, 10, 34, -6, 0, 0, 14)            # the strike: forward, down
ok(66, OA, YA, 0.16, 10, 36, -10, 0, 0, 14)
ok(84, OA, YA, 0.03, 2, 8, 6, 0, 0, 12)
ok(100, OA, YA + 3, 0.00, -4, -8, 24, 2, 4, -4)
ok(112, OA, YA, 0.15, 10, 34, -6, 0, 0, 14)
ok(120, OA, YA, 0.16, 10, 36, -10, 0, 0, 14)
# B: points the stick at the yard ("guard his property"), then threatens again; the goat stands rigid
ok(140, OA, YA, 0.02, 2, 6, 0, 0, 0, 12)
ok(175, OA, YA - 10, 0.01, 0, 2, -14, 0, -26, 2)     # turns his chest to the shed/truck and points
ok(215, OA, YA - 12, 0.01, 0, 2, -16, 0, 10, 8)
ok(245, OA, YA, 0.02, 2, 6, 0, 0, 0, 12)
ok(275, OA, YA + 3, 0.00, -4, -8, 24, 2, 4, -4)      # raises it again
ok(300, OA, YA + 3, 0.00, -4, -8, 26, 2, 4, -6)
ok(318, OA, YA, 0.15, 10, 34, -6, 0, 0, 14)           # strike 3 (f318) into the dirt
ok(330, OA, YA, 0.05, 6, 18, -8, 0, 0, 18)
# C: time passes (the sun sweeps): two more threats
ok(352, OA, YA, 0.02, 2, 8, 6, 0, 0, 12)
ok(372, OA, YA + 3, 0.00, -4, -8, 24, 2, 4, -4)
ok(388, OA, YA, 0.15, 10, 34, -6, 0, 0, 14)           # strike 4 (f388)
ok(405, OA, YA, 0.04, 4, 12, 0, 0, 0, 16)
ok(428, OA, YA + 3, 0.00, -4, -8, 24, 2, 4, -4)
ok(444, OA, YA, 0.15, 10, 34, -6, 0, 0, 14)           # strike 5 (f444)
ok(462, OA, YA, 0.03, 2, 8, 0, 0, 0, 12)
# D: he walks away a few steps east (back to the goat), turns, raises the stick and walks back toward it
O_D1 = V((2.55, 2.95))
ok(478, OA, YA, 0.02, 1, 4, 0, 0, 0, 8)
ok(560, O_D1, yaw_to(OA, O_D1), 0.02, 2, 4, 0, 0, 10, 4)
ok(585, O_D1, yaw_to(O_D1, GOAT_CH0) + 20, 0.02, 1, 3, 10, 0, -20, 4)
ok(605, O_D1, yaw_to(O_D1, GOAT_CH0), 0.02, 0, 2, 14, 0, 0, 6)
ok(690, O_imp + (O_D1 - O_imp) * 0.15, Y_imp, 0.02, 0, 0, 20, 0, 0, 4)
ok(760, O_imp, Y_imp, 0.00, -3, -6, 26, 2, 2, -2)     # stick high, about to strike: too late
ok(784, O_imp, Y_imp, 0.03, 4, 10, 20, 2, 0, 12)
# E: impact 1 at 790 ("into him"): doubled over, shoved back
fwd_imp = fwd(Y_imp).to_2d()
O_e1 = O_imp - fwd_imp * 0.38
ok(790, O_imp, Y_imp, 0.02, 4, 12, 10, 0, 0, 10)
ok(798, O_imp - fwd_imp * 0.20, Y_imp, 0.12, 14, 34, 0, 4, 0, 30)
ok(812, O_e1, Y_imp + 6, 0.16, 16, 40, -4, 4, 0, 34)
ok(835, O_e1, Y_imp + 4, 0.12, 10, 30, 0, 0, 0, 20)
ok(850, O_e1, Y_imp, 0.10, 8, 26, 0, 0, 0, 14)
# F: impact 2 at 856
O_e2 = O_e1 - fwd_imp * 0.34
ok(856, O_e1, Y_imp, 0.10, 8, 26, 0, 0, 0, 14)
ok(864, O_e1 - fwd_imp * 0.18, Y_imp - 8, 0.16, 16, 40, 4, -4, 0, 34)
ok(880, O_e2, Y_imp - 25, 0.14, 12, 32, 0, 0, -10, 24)
# G: the stagger to the porch is keyed by the walk below (902-1078); then on the deck he turns to face the goat
ok(902, O_e2, Y_imp - 60, 0.10, 10, 22, 0, 0, -10, 12)
# H/I: on the porch (1080-1100) the goat rams (1100), he topples back off the south edge (fall keyed separately)
ok(1082, O_porch, Y_porch - 30, 0.06, 8, 18, 0, 0, 20, 4)
ok(1094, O_porch, Y_porch, 0.05, 6, 14, 0, 0, 0, 10)

def key_owner_body(frames):
    for f in frames:
        x, y, yaw, drop, fr, sf, tw, sd, hy, hp = sample(OK, f)
        AO.root(f, (x, y), yaw, flex=fr, side=sd, drop=drop)
        AO.spine(f, flex=sf + 1.2 * math.sin(2 * math.pi * f / 150.0), twist=tw, side=0.0)
        AO.head(f, hy, hp)
OWN_STILL = [(1, 478), (560, 690), (760, 902), (1080, 1100)]
for a_, b_ in OWN_STILL:
    key_owner_body(list(range(a_, b_ + 1, 3)) + [b_])
# feet: planted stance while beating (weight shifts on the strikes); walking segments use the walk below
for f in list(range(1, 478, 6)) + [477]:
    x, y, yaw = sample(OK, f)[:3]
    AO.stance(f, (x, y), yaw, width=1.15, l_off=(0.10, 0), r_off=(-0.12, 0))

# ---- walking segments (owner): D away (478-560), D back toward the goat (605-690 -> 760), G stagger to the porch
def owner_walk(pts, f0, f1, stride, lean, yaw_fn=None, bob=0.02, lift=0.09, drop=0.03):
    path = catmull([(f0 + (f1 - f0) * i / (len(pts) - 1), V((p[0], p[1], 0))) for i, p in enumerate(pts)])
    if yaw_fn is None:
        def yaw_fn(f):
            a_, b_ = path(max(f0, f - 3)), path(min(f1, f + 3))
            d = (b_ - a_).to_2d()
            return math.degrees(math.atan2(d.x, -d.y)) if d.length > 1e-4 else yaw_to(path(f0), path(f1))
    walk_custom(AO, path, yaw_fn, f0, f1, stride=stride, lift=lift, bob=bob, crouch=drop, lean=lean)
    return path, yaw_fn

def walk_custom(act, path, yaw_fn, f0, f1, stride=0.7, duty=0.62, lift=0.08, bob=0.022, crouch=0.03, lean=6.0, step=2, keep_spine=False):
    """anim_lib Human.walk with: the root height from the smoothed walkable surface, plants landing on the surface
    under the foot (porch treads), and an arm-swing phase recorded for the hands"""
    H_ = act.h
    frames = list(range(f0, f1 + 1)); dist = [0.0]
    for a_, b_ in zip(frames, frames[1:]):
        dist.append(dist[-1] + (path(b_) - path(a_)).to_2d().length)
    act.phase = getattr(act, "phase", {})
    for s, ph in (("L", 0.0), ("R", 0.5)):
        cyc = [d / stride + ph for d in dist]; per = {}
        for i, c in enumerate(cyc): per.setdefault(int(math.floor(c)), []).append(i)
        plant = {}
        for pid, idx in per.items():
            st = [i for i in idx if (cyc[i] % 1.0) < duty]
            if st:
                im = min(st, key=lambda i: abs((cyc[i] % 1.0) - duty / 2))
                plant[pid] = (H_.foot_xy(s, path(frames[im]), yaw_fn(frames[im])), yaw_fn(frames[im]))
        first = (H_.foot_xy(s, path(f0), yaw_fn(f0)), yaw_fn(f0)); last = (H_.foot_xy(s, path(f1), yaw_fn(f1)), yaw_fn(f1))
        for i, f in enumerate(frames):
            if (i % step) and i != len(frames) - 1: continue
            pid = int(math.floor(cyc[i])); fr = cyc[i] % 1.0
            if fr < duty:
                xy, yw = plant.get(pid, first if i < len(frames) / 2 else last); lf = 0.0; pt = 0.0
                z = ground_z(xy.x, xy.y)
            else:
                a_ = plant.get(pid, first); b_ = plant.get(pid + 1, last); u = (fr - duty) / (1 - duty)
                xy = a_[0].lerp(b_[0], smooth(u)); yw = a_[1] + (b_[1] - a_[1]) * smooth(u)
                za, zb = ground_z(a_[0].x, a_[0].y), ground_z(b_[0].x, b_[0].y)
                z = za + (zb - za) * smooth(min(1.0, u * 1.6))
                lf = lift * math.sin(math.pi * u) + (0.06 if abs(zb - za) > 0.05 else 0.0) * math.sin(math.pi * u)
                pt = 25 * math.sin(math.pi * u) - 10
            act.foot(s, f, xy, yw, lift=lf, pitch=pt, z=z)
    for i, f in enumerate(frames):
        if (i % step) and i != len(frames) - 1: continue
        p = path(f); cyc = (dist[i] / stride) % 1.0
        z = ground_smooth(p.x, p.y) + H_.root_head.z - crouch - bob * (0.5 + 0.5 * math.cos(4 * math.pi * cyc))
        yw = yaw_fn(f)
        H_.key_root(f, V((p.x, p.y, z)), yaw=yw, flex=lean * 0.5, side=3 * math.sin(2 * math.pi * cyc))
        if not keep_spine:
            act.spine(f, flex=lean, twist=-6 * math.sin(2 * math.pi * cyc))
        act.phase[f] = math.sin(2 * math.pi * cyc)
    return path

pD1, yD1 = owner_walk([OA, (OA + O_D1) / 2 + V((0.1, 0.25)), O_D1], 478, 560, 0.72, 5)
for f in range(478, 561, 6): AO.head(f, 8, 4)
pD2, yD2 = owner_walk([O_D1, O_D1 + (O_imp - O_D1) * 0.55, O_imp + (O_D1 - O_imp) * 0.15], 605, 690, 0.62, 3,
                      yaw_fn=lambda f: yaw_to(O_D1, GOAT_CH0) + (Y_imp - yaw_to(O_D1, GOAT_CH0)) * (f - 605) / 85.0)
for f in range(605, 691, 6): AO.head(f, 0, 6)
# 690-760: he plants and winds up (feet still); 760-786 stick high
for f in (690, 700, 720, 740, 760, 786):
    AO.stance(f, O_imp + (O_D1 - O_imp) * 0.15 * (1 - ss((f - 690) / 70.0)), Y_imp, width=1.2, l_off=(0.12, 0), r_off=(-0.10, 0))
# 790-902: shoved back twice (feet slide-free: steps)
for f, pos, yw, lo, ro in ((790, O_imp, Y_imp, (0.12, 0), (-0.10, 0)), (796, O_imp - fwd_imp * 0.1, Y_imp, (0.12, 0), (-0.25, 0)),
                           (804, O_imp - fwd_imp * 0.22, Y_imp, (-0.15, 0), (-0.10, 0)), (812, O_e1, Y_imp + 6, (0.02, 0), (-0.08, 0)),
                           (856, O_e1, Y_imp, (0.02, 0), (-0.08, 0)), (862, O_e1 - fwd_imp * 0.1, Y_imp - 8, (0.02, 0), (-0.28, 0)),
                           (870, O_e1 - fwd_imp * 0.22, Y_imp - 15, (-0.20, 0.05), (-0.12, 0)), (880, O_e2, Y_imp - 25, (0.0, 0), (-0.06, 0)),
                           (902, O_e2, Y_imp - 60, (0.0, 0), (0.02, 0))):
    AO.stance(f, pos, yw, width=1.25, l_off=lo, r_off=ro)
# step lifts between plants (the foot that moves rises)
for f, s in ((793, "R"), (800, "L"), (859, "R"), (866, "L")):
    pass
# G: the stagger to the porch: 902 -> 1078, up the two treads, along the deck to the south edge
G_PTS = [O_e2, V((3.20, 4.20)), V((3.80, 5.75)), V((4.25, 6.15)), V((4.85, 6.10)), V((5.45, 5.00)), O_porch + V((0.0, 0.15))]
pG = catmull([(902 + (1078 - 902) * i / (len(G_PTS) - 1), V((p[0], p[1], 0))) for i, p in enumerate(G_PTS)])
def yG(f):
    a_, b_ = pG(max(902, f - 3)), pG(min(1078, f + 3)); d = (b_ - a_).to_2d()
    return math.degrees(math.atan2(d.x, -d.y))
walk_custom(AO, pG, yG, 902, 1078, stride=0.66, lift=0.10, bob=0.03, crouch=0.06, lean=16)
for f in range(902, 1079, 4): AO.head(f, 0, 10 + 4 * math.sin(f / 9.0))
# 1078-1100: turns on the spot to face the goat (north)
for f, yw in ((1078, yG(1078)), (1086, Y_porch - 30), (1094, Y_porch), (1100, Y_porch)):
    AO.stance(f, O_porch, yw, width=1.1, l_off=(0.0, 0), r_off=(-0.04, 0))

# ---- the fall (1100 ram -> 1167 lands -> lies still): root pivots back over the deck edge
EDGE_Y = DECK["y0"]
def fall_root(f):
    """returns (pos3, yaw, flex) of the root for the fall"""
    Z0 = DECK["top"] + HO.root_head.z
    keys = [(1100, (O_porch.x, O_porch.y, Z0 - 0.07, 14.0)),
            (1108, (O_porch.x, O_porch.y - 0.14, Z0 - 0.08, 4.0)),
            (1118, (O_porch.x, EDGE_Y + 0.10, Z0 - 0.06, -12.0)),
            (1128, (O_porch.x, EDGE_Y + 0.12, Z0 - 0.05, -4.0)),
            (1136, (O_porch.x, EDGE_Y + 0.02, Z0 - 0.08, -22.0)),
            (1146, (O_porch.x + 0.02, EDGE_Y - 0.34, Z0 - 0.38, -46.0)),
            (1156, (O_porch.x + 0.03, O_land.y + 0.32, 0.62, -72.0)),
            (1163, (O_land.x, O_land.y + 0.05, 0.27, -88.0)),
            (1167, (O_land.x, O_land.y, LIE_Z, -90.0)),
            (1172, (O_land.x, O_land.y - 0.01, LIE_Z + 0.03, -89.0)),
            (1180, (O_land.x, O_land.y - 0.01, LIE_Z, -90.0))]
    v = sample(keys, f)
    return V(v[:3]), Y_porch, v[3]
LIE_Z = 0.085
def key_fall(f):
    p, yw, fl = fall_root(f)
    AO.root_free(f, p, yw, flex=fl, side=0.0)
    t = (f - 1100) / 67.0
    AO.spine(f, flex=sample([(1100, 18), (1110, -6), (1130, -12), (1160, -4), (1167, 0), (1180, -2)], f), twist=0, side=0)
    AO.head(f, sample([(1100, 0), (1130, 0), (1167, 0), (1180, 22)], f), sample([(1100, 14), (1112, -10), (1140, 18), (1162, 8), (1167, -10), (1180, -14)], f))
    # feet: stay on the deck until the body passes the edge, then ride with the hips (legs fold, then straighten)
    M = OW.matrix_world @ CTO.rest("root")
    RM = Matrix.Rotation(math.radians(yw), 3, 'Z') @ Matrix.Rotation(math.radians(fl), 3, 'X')
    for s in "LR":
        a = HO.ankle[s]; off = a - HO.root_head
        bend = sample([(1100, 0.0), (1136, 0.04), (1146, 0.30), (1156, 0.34), (1163, 0.10), (1167, 0.02), (1180, 0.0)], f)
        lift_up = V((0, 0, 1)) * 0.0
        world = p + RM @ (off + V((0, -bend, bend * 0.6)))
        if f <= 1136:
            fy = sample([(1100, O_porch.y), (1108, O_porch.y - 0.12), (1118, EDGE_Y + 0.12), (1136, EDGE_Y + 0.12)], f)
            sstep = (s == "L" and 1104 <= f <= 1110) or (s == "R" and 1112 <= f <= 1118)
            xy = HO.foot_xy(s, V((O_porch.x, fy, 0)), yw)
            AO.foot(s, f, xy, yw, z=DECK["top"], lift=0.05 if sstep else 0.0)
        else:
            u = ss((f - 1136) / 8.0)
            deck_xy = HO.foot_xy(s, V((O_porch.x, EDGE_Y + 0.12, 0)), yw)
            wz = max(world.z - a.z, 0.0 if f >= 1160 else -1)
            xy = deck_xy.lerp(world.to_2d(), u); z = (DECK["top"] * (1 - u) + max(0.0, world.z - a.z) * u) if f < 1160 else 0.0
            if f >= 1160:
                xy = world.to_2d() + V((0.08 if s == "L" else -0.08, 0))
            AO.foot(s, f, xy, yw + (8 if s == "L" else -8) * min(1, max(0, (f - 1160) / 7)), z=z, pitch=fl * u if f < 1160 else -90 + 15)
for f in list(range(1100, 1181, 2)):
    key_fall(f)
# lying still 1180 -> END (eyes closed, a last breath at 1190)
for f in (1200, 1300, END):
    AO.root_free(f, V((O_land.x, O_land.y - 0.01, LIE_Z)), Y_porch, flex=-90)
    AO.spine(f, flex=-2, twist=0); AO.head(f, 22, -14)
    for s in "LR":
        p, yw, fl = V((O_land.x, O_land.y - 0.01, LIE_Z)), Y_porch, -90
        RM = Matrix.Rotation(math.radians(yw), 3, 'Z') @ Matrix.Rotation(math.radians(fl), 3, 'X')
        a = HO.ankle[s]; world = p + RM @ (a - HO.root_head)
        AO.foot(s, f, world.to_2d() + V((0.08 if s == "L" else -0.08, 0)), yw + (8 if s == "L" else -8), z=0.0, pitch=-75)

log("owner body keyed")

# ================================================================== GOAT: one goat, hooves planted (IK), all at 1x
def hd(p_from, p_to):
    d = (V(p_to) - V(p_from)).to_2d(); return math.atan2(d.x, -d.y)
def G_hold(f, pos, h, dz=0.0, pitch=0.0):
    quad_hold(GQ, f, V((pos[0], pos[1], 0)), h, torso_dz=dz, extra_rot=Matrix.Rotation(math.radians(pitch), 3, 'X') if pitch else None)
def G_move(pts, f0, f1, stride, gait="walk", h_fn=None, lift=None, bob=0.012):
    path = catmull([(f0 + (f1 - f0) * i / (len(pts) - 1), V((p[0], p[1], 0))) for i, p in enumerate(pts)])
    quad_move(GQ, path, f0, f1, stride, gait=gait, lift=lift, body_bob=bob, step=2, heading_fn=h_fn)
    return path
NECK = []      # (frame, neck1 X, neck2 X, head X, neck Z (yaw, + = to its left), head Z)
def nk(f, n1=0.0, n2=0.0, hx=0.0, z=0.0, hz=0.0): NECK.append((f, (n1, n2, hx, z, hz)))
TAIL = []
def tl(f, x=0.0, z=0.0): TAIL.append((f, (x, z)))

# A/B/C: in front of the owner, cowering and backing off at every strike; rigid and tense between
hA = hd(GA, OA)
backdir = (GA - OA).normalized()
GA1, GA2 = GA + backdir * 0.35, GA + backdir * 0.62
G_hold(1, GA, hA); G_hold(46, GA, hA)
G_move([GA, GA1], 50, 72, 0.42, h_fn=lambda f: hA); G_hold(76, GA1, hA, dz=-0.03); G_hold(100, GA1, hA, dz=-0.03)
G_move([GA1, GA2], 104, 126, 0.42, h_fn=lambda f: hA + 0.15); G_hold(130, GA2, hA + 0.15, dz=-0.04)
GB0 = GA + backdir * 0.25
G_move([GA2, GB0], 150, 192, 0.42, h_fn=lambda f: hA); G_hold(196, GB0, hA, dz=-0.02)
for f in (198, 240, 300, 310): G_hold(f, GB0, hA, dz=-0.02)
GB1 = GB0 + backdir * 0.25
G_move([GB0, GB1], 312, 332, 0.42, h_fn=lambda f: hA); G_hold(336, GB1, hA, dz=-0.03); G_hold(378, GB1, hA, dz=-0.03)
GC1 = GB1 + backdir * 0.25
G_move([GB1, GC1], 382, 402, 0.42, h_fn=lambda f: hA + 0.1); G_hold(406, GC1, hA + 0.1, dz=-0.03)
G_move([GC1, GB1], 410, 432, 0.42, h_fn=lambda f: hA); G_hold(436, GB1, hA, dz=-0.02)
GOAT_CH0 = V((-1.25, 1.95))
G_move([GB1, GOAT_CH0], 440, 462, 0.42, h_fn=lambda f: hA + 0.1)
log("goat A-C spots", tuple(round(x, 2) for x in GA), tuple(round(x, 2) for x in GOAT_CH0), "dist to owner", round((GOAT_CH0 - OA).length, 2))
# D: rigid, head down, tracking the owner as he walks away and comes back; stamps (hoof lifts) below
def owner_xy(f):
    x, y = sample(OK, f)[:2]
    if 478 <= f <= 560: p = pD1(f); return V((p.x, p.y))
    if 605 <= f <= 690: p = pD2(f); return V((p.x, p.y))
    return V((x, y))
hE0 = hd(GOAT_CH0, O_imp)
for f in range(466, 641, 6):     # hooves stay planted: only the neck tracks him (no skating on the spot)
    G_hold(f, GOAT_CH0, hE0, dz=-0.03 - 0.02 * ss((f - 560) / 60.0), pitch=-3 * ss((f - 560) / 60.0))
# E: the charge (641 on "charged") in slow motion, a long bounding gait; it stops with its forehead on his belly at 790
dirE = (O_imp - GOAT_CH0).normalized()
HEAD_REACH = 1.02                           # torso -> forehead (at the ram pose) + half his belly depth; solved below
def goat_stop(reach): return O_imp - dirE * reach
G_STOP = goat_stop(HEAD_REACH)
hE = hd(GOAT_CH0, O_imp)
pE = None
def key_charge():
    global pE
    pts = [GOAT_CH0, GOAT_CH0 + (G_STOP - GOAT_CH0) * 0.12, GOAT_CH0 + (G_STOP - GOAT_CH0) * 0.55, G_STOP]
    pE = catmull([(641, V((pts[0].x, pts[0].y, 0))), (680, V((pts[1].x, pts[1].y, 0))), (740, V((pts[2].x, pts[2].y, 0))), (790, V((G_STOP.x, G_STOP.y, 0)))])
    quad_move(GQ, pE, 641, 790, 0.95, gait="trot", lift=0.10, body_bob=0.03, step=2, heading_fn=lambda f: hE)
key_charge()
# recoil, second ram (856), recoil
G_R1 = G_STOP - dirE * 0.62
G_move([G_STOP, G_R1], 794, 832, 0.40, h_fn=lambda f: hE)
G_hold(836, G_R1, hE, dz=-0.04, pitch=-4)
G_STOP2 = O_e1 - dirE * HEAD_REACH
G_move([G_R1, G_STOP2], 840, 856, 0.62, gait="trot", h_fn=lambda f: hE, lift=0.08)
G_R2 = G_STOP2 - dirE * 0.30
G_move([G_STOP2, G_R2], 860, 878, 0.40, h_fn=lambda f: hE)
# G: the chase, 36 frames behind him, up the treads and along the deck; stops north of him at 1092
def owner_root_xy(f):
    if 902 <= f <= 1078: p = pG(f); return V((p.x, p.y))
    return owner_xy(f)
LAG = 50
CH_PTS = [G_R2, owner_root_xy(902) + V((-0.6, -0.1))] + [owner_root_xy(f - LAG) for f in range(960, 1081, 24)]
G_PORCH = V((O_porch.x - 0.02, O_porch.y + 1.30))
CH_PTS = CH_PTS[:-1] + [V((5.15, 5.90)), G_PORCH]
pCH = catmull([(882 + (1092 - 882) * i / (len(CH_PTS) - 1), V((p.x, p.y, 0))) for i, p in enumerate(CH_PTS)])
quad_move(GQ, pCH, 882, 1092, 0.62, gait="trot", lift=0.08, body_bob=0.02, step=2)
h_porch = hd(G_PORCH, O_porch)
G_hold(1095, G_PORCH, h_porch, dz=-0.03, pitch=-4)
G_STOP3 = V((O_porch.x, O_porch.y + HEAD_REACH))
G_move([G_PORCH, G_STOP3], 1096, 1102, 0.5, gait="trot", h_fn=lambda f: h_porch)
G_EDGE = V((O_porch.x + 0.05, DECK["y0"] + 0.95))
G_move([G_STOP3, G_EDGE], 1106, 1136, 0.40, h_fn=lambda f: h_porch)
for f in (1140, 1180, 1205): G_hold(f, G_EDGE, h_porch + (0.25 if f > 1150 else 0.0))
# it turns away and walks off north along the deck (out of the top-down frame), 1208-1262
G_AWAY = V((6.15, 8.10))
G_move([G_EDGE, G_EDGE + V((0.35, 0.6)), V((6.10, 6.6)), G_AWAY], 1208, 1262, 0.42)
log("goat chase", tuple(round(x, 2) for x in G_PORCH), "edge", tuple(round(x, 2) for x in G_EDGE))
for f, n1, n2, hx, z, hz in (
        (1, 14, 8, 6, -10, -8), (40, 16, 8, 8, -14, -10), (52, 22, 10, 10, -24, -18), (72, 18, 8, 6, -20, -12),
        (100, 16, 8, 6, -12, -8), (106, 22, 10, 10, -26, -18), (126, 18, 8, 6, -16, -10),
        (150, 8, 4, 2, 0, 0), (196, 18, 10, 14, 0, 0), (230, 22, 12, 16, 3, 2), (260, 20, 12, 16, -3, -2), (300, 22, 12, 16, 0, 0),
        (312, 24, 12, 12, -20, -14), (336, 18, 10, 10, -10, -6), (378, 20, 10, 10, 0, 0), (384, 24, 12, 12, -22, -14),
        (406, 18, 10, 10, -10, -6), (436, 20, 12, 14, 0, 0), (446, 24, 12, 12, -18, -12), (470, 22, 12, 16, 0, 0),
        (520, 14, 8, 6, 0, 0), (540, 16, 8, 8, -10, -8), (552, 14, 8, 6, 10, 8), (560, 14, 8, 6, -10, -8), (568, 14, 8, 6, 8, 6), (590, 18, 10, 10, 0, 0),
        (630, 30, 16, 22, 0, 0), (641, 34, 18, 24, 0, 0), (770, 34, 18, 24, 0, 0),
        (784, 24, 10, 12, 0, 0), (790, -16, -10, -16, 0, 0), (796, -10, -8, -12, 0, 0), (812, 14, 8, 6, 8, 6), (830, 24, 12, 14, -6, -4),
        (840, 32, 16, 22, 0, 0), (850, 24, 10, 12, 0, 0), (856, -16, -10, -16, 0, 0), (864, -10, -8, -12, 0, 0), (880, 14, 8, 8, 0, 0),
        (1060, 18, 10, 10, 0, 0), (1092, 26, 14, 18, 0, 0), (1096, 24, 10, 12, 0, 0), (1101, -16, -10, -16, 0, 0), (1108, -10, -8, -12, 0, 0),
        (1130, 24, 18, 22, 0, 0), (1150, 34, 22, 26, -8, -6), (1180, 34, 22, 26, -12, -8), (1205, 14, 8, 8, 0, 0),
        (1262, 8, 4, 4, 0, 0)):
    nk(f, n1, n2, hx, z, hz)
# stamps: a fore hoof lifts and slams down (keys on top of the holds)
def stamp(f, leg="FL", h=0.08):
    fs(f); M = GQ.PB["IK_hoof." + leg].matrix.copy()
    for df, dz in ((0, 0.0), (5, h), (9, h * 0.9), (12, 0.0)):
        GQ.key_world("IK_hoof." + leg, f + df, Matrix.Translation(V((0, 0, dz))) @ M)
STAMPS = [(204, "FL"), (238, "FR"), (286, "FL"), (500, "FL"), (532, "FR"), (590, "FL"), (618, "FR")]

# ================================================================== RESCUER: hidden until the camera has left her spot; leads the goat
R_SHOW = 1276
R_PTS = [V((4.30, 0.05)), V((3.45, -1.70)), V((2.45, -3.40)), V((2.38, -4.60)), V((2.40, -5.90))]
R_F0, R_F1 = 1300, 1585
pR = catmull([(R_F0 + (R_F1 - R_F0) * i / (len(R_PTS) - 1), V((p.x, p.y, 0))) for i, p in enumerate(R_PTS)])
def yR(f):
    a_, b_ = pR(max(R_F0, f - 4)), pR(min(R_F1, f + 4)); d = (b_ - a_).to_2d(); return math.degrees(math.atan2(d.x, -d.y))
for f in (1, R_SHOW, R_F0):
    AR.root(f, R_PTS[0], yR(R_F0)); AR.stance(f, R_PTS[0], yR(R_F0)); AR.spine(f, 3); AR.head(f, 0, 4)
walk_custom(AR, pR, yR, R_F0, R_F1, stride=0.70, lift=0.08, bob=0.02, crouch=0.03, lean=4)
for f in range(R_F0, R_F1 + 1, 6): AR.head(f, 18 * ss((f - 1440) / 60.0) * (1 - ss((f - 1520) / 40.0)), 4)
R_END = R_PTS[-1]; Y_REND = 32.0
# the crouch beside the goat (1590-1640), facing the camera (south); she looks at the goat, smiles, then at the camera
for f, drop, fl, sf, hy, hp in ((1588, 0.03, 2, 4, 10, 4), (1600, 0.12, 6, 10, 30, 10), (1625, 0.40, 14, 18, 40, 14), (1640, 0.44, 12, 16, 42, 14),
                                (1700, 0.44, 12, 17, 38, 14), (1725, 0.42, 10, 15, 30, 8), (1745, 0.43, 11, 16, 4, 2), (1770, 0.42, 10, 15, 0, 0), (END, 0.43, 11, 15, 6, 2)):
    AR.root(f, R_END, Y_REND, flex=fl, drop=drop); AR.spine(f, sf + 1.0 * math.sin(f / 30.0), twist=6 * ss((f - 1600) / 40.0)); AR.head(f, hy, hp)
for f in (1588, 1600, 1625, 1640, END):
    AR.stance(f, R_END, Y_REND, width=1.35, l_off=(0.04, 0), r_off=(-0.06, 0))
for s in "LR":
    for f in (1588, 1640, END):
        p_ = V((R_END.x, R_END.y, 0)); Fw = fwd(Y_REND); side = right_of(Y_REND) * (1 if s == "R" else -1)
        AR.pole_knee(s, f, p_ + Fw * 0.9 + side * 0.25 + V((0, 0, 0.6)))
# the goat follows her on the rope, 0.55 m to her left (east) and 24 frames behind; ends beside her, 3/4 to camera
G_TP = 1270                                       # the goat leaves the porch (out of frame) and appears behind her here
GJ_off = lambda f: right_of(yR(f)) * -0.90
def goat_follow(f):
    g = pR(max(R_F0, f - 10)); return V((g.x, g.y)) + GJ_off(max(R_F0, f - 10)).to_2d()
GJ0 = goat_follow(R_F0)
G_hold(G_TP - 1, G_AWAY, hd(G_AWAY, G_AWAY + V((0.1, 1.0))))
G_hold(G_TP, GJ0, hd(GJ0, goat_follow(R_F0 + 40)))
G_FIN = V((R_END.x + 0.64, R_END.y + 0.12))
J_PTS = [GJ0] + [goat_follow(f) for f in range(R_F0 + 40, R_F1 - 60, 40)] + [G_FIN + V((0.10, 0.55)), G_FIN]
pJ = catmull([(R_F0 + (R_F1 + 20 - R_F0) * i / (len(J_PTS) - 1), V((p.x, p.y, 0))) for i, p in enumerate(J_PTS)])
quad_move(GQ, pJ, R_F0, R_F1 + 20, 0.42, gait="walk", lift=0.06, body_bob=0.01, step=2)
h_fin = hd(G_FIN, G_FIN + V((-0.35, -1.0)))
for f in (R_F1 + 26, R_F1 + 40, END):
    G_hold(f, G_FIN, h_fin + (0.0 if f < R_F1 + 40 else 0.12))
for f, n1, n2, hx, z, hz in ((1270, 10, 6, 6, 0, 0), (1500, 8, 4, 4, 0, 0), (1600, 10, 6, 6, -6, -4), (1640, 12, 6, 6, -14, -10),
                             (1680, 14, 8, 10, -18, -12), (1705, 24, 12, 16, -22, -14), (1725, 12, 6, 8, -14, -8), (1750, 22, 12, 14, -24, -14), (1772, 10, 6, 6, -12, -8), (END, 18, 8, 12, -20, -12)):
    nk(f, n1, n2, hx, z, hz)

# neck/head/tail keys (relative to the body)
for f in sorted(set([k[0] for k in NECK] + list(range(1, END + 1, 4)))):
    n1, n2, hx, z, hz = sample(NECK, f)
    # breathing / alive: small nods while standing
    wob = 1.2 * math.sin(2 * math.pi * f / 70.0)
    GQ.key_rot("neck1", f, [("Z", z * 0.5), ("X", n1 + wob * 0.3)])
    GQ.key_rot("neck2", f, [("Z", z * 0.3), ("X", n2)])
    GQ.key_rot("head", f, [("Z", hz), ("X", hx + wob)])
for f in range(1, END + 1, 4):
    wag = 18 * math.sin(2 * math.pi * f / (18.0 if 620 < f < 1110 else 34.0))
    stiff = -18 if (137 <= f <= 330 or 470 <= f <= 790) else (-8 if f < 1270 else 10)
    GQ.key_rot("tail1", f, [("X", stiff), ("Z", wag * 0.5)]); GQ.key_rot("tail2", f, [("X", stiff * 0.5), ("Z", wag)])
for f, leg in STAMPS: stamp(f, leg)
def rear(fa, fpk, fb, ang):
    for f in range(fa, fb + 1, 2):
        a_ = ang * (ss((f - fa) / max(1, fpk - fa)) if f <= fpk else 1 - ss((f - fpk) / max(1, fb - fpk)))
        if a_ <= 0.01: continue
        fs(f); M = GQ.PB["torso"].matrix.copy(); piv = GQ.PB["hips"].head.copy()
        lat = (M.to_3x3() @ V((1, 0, 0))).normalized()
        Rr = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(-a_), 4, lat) @ Matrix.Translation(-piv)
        Rt_ = Rr @ M
        if (Rt_.to_3x3() @ V((0, -1, 0))).z < (M.to_3x3() @ V((0, -1, 0))).z:   # sign: the nose must go up
            Rt_ = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(a_), 4, lat) @ Matrix.Translation(-piv) @ M
        GQ.key_world("torso", f, Rt_)
rear(780, 790, 804, 16); rear(846, 856, 868, 16); rear(1094, 1101, 1112, 14)
EDGES = [TREADS[0]["x0"], TREADS[1]["x0"], DECK["x0"]]
nshift = 0
for f in range(940, 1096, 2):
    fs(f)
    for k in LEGS:
        n = "IK_hoof." + k; M = GQ.PB[n].matrix.copy(); p = M.translation
        if not (TREADS[0]["y0"] - 0.1 <= p.y <= TREADS[0]["y1"] + 0.1): continue
        tip = GR.pose.bones[n].tail
        for ex in EDGES:
            lo, hi = min(p.x, tip.x) - 0.04, max(p.x, tip.x) + 0.04
            if lo < ex < hi:
                dx = (ex + 0.06 - lo) if (p.x + tip.x) / 2 > ex else (ex - 0.06 - hi)
                z0 = ground_z(p.x, p.y); z1 = ground_z(p.x + dx, p.y)
                GQ.key_world(n, f, Matrix.Translation(V((dx, 0, z1 - z0))) @ M); nshift += 1
                break
log("hoof keys moved off tread edges", nshift)
def _bvh(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = e.to_mesh()
    b = BVHTree.FromPolygons([o.matrix_world @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); e.to_mesh_clear(); return b
_OWB = {}
def overlaps(f, extra):
    if _OWB.get("f") != f:
        GR.location = (0, 0, 0); fs(f); _OWB.clear(); _OWB["f"] = f; _OWB["b"] = [_bvh(O[n]) for n in ("Owner.body", "Owner.clothes")]
        dg = bpy.context.evaluated_depsgraph_get(); e = O["Goat_body"].evaluated_get(dg); me = e.to_mesh()
        _OWB["gv"] = [O["Goat_body"].matrix_world @ v.co for v in me.vertices]; _OWB["gp"] = [p.vertices[:] for p in me.polygons]; e.to_mesh_clear()
    g = BVHTree.FromPolygons([v + extra for v in _OWB["gv"]], _OWB["gp"])
    return any(len(g.overlap(b)) for b in _OWB["b"])
GR.location = (0, 0, 0)
SEP = {}
for (fa, fb, dvec) in ((776, 804, dirE), (842, 870, dirE), (871, 1091, None), (1092, 1112, V((0, -1, 0))), (1113, 1165, None)):
    for f in range(fa, fb + 1):
        if dvec is None:
            fs(f); dvec_ = (GR.pose.bones["torso"].head - GR.pose.bones["head"].head); dvec_.z = 0; d = -dvec_.normalized()
        else:
            d = V((dvec.x, dvec.y, 0)).normalized()
        k = 0.0
        while overlaps(f, -d * k) and k < 0.6: k += 0.02
        if k > 0: k += 0.008
        SEP[f] = -d * k
GR.location = (0, 0, 0)
# smooth the correction (a running max over +-3 frames, then a short blur), key it on the goat object
fr_ = sorted(SEP)
MX_ = {}
for f in fr_:
    win = [SEP[g] for g in range(f - 4, f + 5) if g in SEP]
    MX_[f] = max(win, key=lambda v: v.length)
for f in fr_:                                   # then a blur, so the correction never reads as a slide
    win = [(MX_[g], 1.0 / (1 + abs(g - f))) for g in range(f - 8, f + 9) if g in MX_]
    v_ = sum((w * x for x, w in win), V()) / sum(w for x, w in win)
    if v_.length < MX_[f].length: v_ = v_.normalized() * MX_[f].length if v_.length > 1e-6 else MX_[f]
    GR.location = v_; GR.keyframe_insert("location", frame=f)
for f in (fr_[0] - 6, fr_[-1] + 6, 1, END):
    GR.location = (0, 0, 0); GR.keyframe_insert("location", frame=f)
for a_, b_ in ((804, 842),):
    for f in (a_ + 6, b_ - 6):
        GR.location = (0, 0, 0); GR.keyframe_insert("location", frame=f)
log("contact separator max cm", round(100 * max((v.length for v in SEP.values()), default=0), 1), "frames", sum(1 for v in SEP.values() if v.length > 0))
log("goat keyed")

# ================================================================== HANDS (pass 2: from the evaluated bodies)
def palm_frame_for_axis(a_w, n_hint):
    a_w = V(a_w).normalized(); n = (V(n_hint) - a_w * V(n_hint).dot(a_w)).normalized(); d = n.cross(a_w)
    return d, n
# the stick grip at frame 1: build the right hand pose first, then attach the stick to the fist
def owner_right(f):
    """(wrist, d, n, pole, pose) for the right hand at frame f (stick hand until the drop at 792)"""
    fs(f); f_, r_, u_ = chest_frame(OW); sh = shoulder_w(OW, "R")
    x, y, yaw = sample(OK, f)[:3] if f < 902 or f > 1078 else (0, 0, yG(f))
    F = fwd(yaw); Rt = right_of(yaw); U = V((0, 0, 1))
    def P(lo, hi, st):   # lowered / raised / strike blend
        return lo, hi, st
    # phase of the stick arm: 0 low, 1 overhead, 2 strike
    PH = [(1, 0.0), (20, 0.2), (44, 1.0), (52, 1.0), (58, 2.0), (66, 2.0), (84, 0.0), (100, 1.0), (106, 1.0), (112, 2.0), (120, 2.0),
          (140, 0.0), (160, 0.0), (245, 0.0), (275, 1.0), (306, 1.0), (318, 2.0), (330, 2.0), (352, 0.0), (372, 1.0), (380, 1.0), (388, 2.0),
          (400, 2.0), (412, 0.0), (428, 1.0), (436, 1.0), (444, 2.0), (452, 2.0), (466, 0.0), (700, 0.0), (735, 1.0), (790, 1.0)]
    ph = sample(PH, f)
    LOW = (sh + Rt * 0.20 + F * 0.22 - U * 0.48, -U * 1.0 + F * 0.40 + Rt * 0.40)   # wrist, stick axis
    HIGH = (sh + Rt * 0.24 + F * 0.02 + U * 0.40, (-F * 0.8 + Rt * 0.7 + U * 0.2))
    gp = V((x, y, 0.0)) if (f < 902 or f > 1078) else V((0, 0, 0))
    STR = (sh + Rt * 0.30 + F * 0.45 - U * 0.43, -U * 1.0 + F * 0.10 + Rt * 0.25)   # the tip reaches the dirt (real contact)   # forearm level forward, stick hanging down to the dirt
    if ph <= 1.0:
        Wp = LOW[0].lerp(HIGH[0], ss(ph)); ax = LOW[1].normalized().lerp(HIGH[1].normalized(), ss(ph))
    else:
        u = ph - 1.0; Wp = HIGH[0].lerp(STR[0], u); ax = HIGH[1].normalized().lerp(STR[1].normalized(), u)
    # pointing at the yard (175-215): the arm extended toward the truck, stick level
    pt = 0.0
    if pt > 0:
        tgt = V((-1.2, 11.0, 1.2)); dd = (tgt - sh).normalized()
        Wp = Wp.lerp(sh + dd * 0.52, pt); ax = ax.lerp(dd, pt)
    if 470 <= f <= 615:    # walking away and back: the stick carried pointing ahead and down, clear of his legs
        cw = ss((f - 458) / 14.0) * (1 - ss((f - 600) / 15.0))
        Wp = Wp.lerp(sh + Rt * 0.18 + F * 0.28 - U * 0.40, cw); ax = ax.lerp((F * 1.0 - U * 0.22 + Rt * 0.30).normalized(), cw)
    d, n = palm_frame_for_axis(ax, -Rt + U * 0.2)
    return Wp, d, n, sh + Rt * 0.30 - F * 0.35 - U * 0.25, "power_fist"
# belly anchor (rest pose, relative to spine01): a point on his shirt front, used by the clutching hands
fs(1)
def bone_M(rig, b): return rig.matrix_world @ rig.pose.bones[b].matrix
def rest_belly(rig, clothes, z, side):
    """a point 2 cm in front of the shirt surface at height z, offset `side` m to his left, in spine01 space (frame 1)"""
    Fw = fwd(YA); L_ = -right_of(YA)
    o = V((OA.x, OA.y, 0)) + L_ * side + V((0, 0, z))
    h = None
    upd(); dg = bpy.context.evaluated_depsgraph_get(); e = clothes.evaluated_get(dg); me = e.to_mesh()
    b = BVHTree.FromPolygons([clothes.matrix_world @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); e.to_mesh_clear()
    h = b.ray_cast(o + Fw * 0.8, -Fw, 2.0)
    pnt = (h[0] if h[0] is not None else o + Fw * 0.15) + Fw * 0.055
    return bone_M(rig, "spine01").inverted() @ pnt
OWC = O["Owner.clothes"]
BELLY = {s: rest_belly(OW, OWC, 1.02, (0.11 if s == "L" else -0.11)) for s in "LR"}
def belly_hand(s, f):
    fs(f); M = bone_M(OW, "spine01"); p = M @ BELLY[s]
    f_, r_, u_ = chest_frame(OW); side = r_ if s == "R" else -r_
    n = -f_                                    # palm toward the belly
    d = (-u_ * 1.0 - side * 0.20 + f_ * 0.25).normalized()  # fingers down the belly (its curve falls away under them)
    W_ = p - d * 0.085 + f_ * 0.02             # wrist sits back from the palm centre
    return W_, d, n, shoulder_w(OW, s) + side * 0.30 - f_ * 0.30 - u_ * 0.35
def lying_hand(s, f):
    fs(f); f_, r_, u_ = chest_frame(OW); side = r_ if s == "R" else -r_
    sh = shoulder_w(OW, s)
    W_ = V((sh.x, sh.y, 0.0)) + side * 0.46 - u_ * 0.22 + V((0, 0, 0.045))
    d_ = (side * 0.7 - u_ * 0.5); d_.z = 0
    return W_, d_.normalized(), V((0, 0, 1)), V((sh.x, sh.y, 0.0)) + side * 0.35 + u_ * 0.10 + V((0, 0, 0.03))
def flail_hand(s, f):
    fs(f); f_, r_, u_ = chest_frame(OW); side = r_ if s == "R" else -r_
    sh = shoulder_w(OW, s); ph_ = f / 3.2 + (0 if s == "L" else math.pi)
    W_ = sh + side * (0.34 + 0.12 * math.sin(ph_)) + u_ * (0.20 + 0.18 * math.cos(ph_)) + f_ * (0.15 + 0.08 * math.sin(ph_))
    return W_, (u_ + side * 0.5).normalized(), f_, sh + side * 0.3 - f_ * 0.3

O_HAND_F = list(range(1, END + 1, 2))
for f in O_HAND_F:
    for s in "LR":
        if f < 792 and s == "R":
            W_, d, n, pole, pose = owner_right(f); AO.hand(s, f, W_, d, n, pole=pole, pose=pose, amount=0.9)
            # wrist kept near neutral: fingers continue the forearm; the stick axis is the wanted one projected off it
            fs(f); fa = (OW.matrix_world.to_3x3() @ OW.pose.bones["lowerarm02.R"].matrix.to_3x3() @ V((0, 1, 0))).normalized()
            a_w = d.cross(n)
            a_p = (a_w - fa * a_w.dot(fa))
            if a_p.length > 1e-3:
                a_p.normalize(); dd = (fa * 0.85 + (W_ - Wh(OW, "lowerarm02.R")).normalized() * 0.15).normalized()
                dd = (dd - a_p * dd.dot(a_p)).normalized(); nn = a_p.cross(dd)
                AO.hand(s, f, W_, dd, nn, pole=pole, pose=pose, amount=0.9)
            continue
        if f < 790:
            ph = getattr(AO, "phase", {}).get(f, 0.0)
            W_, d, n, pole = hang_target(OW, s, swing=(-0.10 * ph if s == "L" else 0.10 * ph) if (478 <= f <= 690) else 0.02, out=0.08)
            pt_ = ss((f - 158) / 14.0) * (1 - ss((f - 222) / 16.0)) if s == "L" else 0.0
            if pt_ > 0:
                shl = shoulder_w(OW, "L"); dd_ = (V((-3.5, 9.0, 1.3)) - shl).normalized()
                W_ = W_.lerp(shl + dd_ * 0.50, pt_); d = d.lerp(dd_, pt_).normalized(); n = n.lerp(V((0, 0, -1)), pt_).normalized()
                AO.hand(s, f, W_, d, n, pole=pole, pose="point" if pt_ > 0.5 else "relaxed"); continue
            AO.hand(s, f, W_, d, n, pole=pole, pose="relaxed"); continue
        if f < 1096:
            if s == "R" and 905 <= f <= 1078:     # the right arm swings loose for balance while staggering
                ph = AO.phase.get(f, 0.0); W_, d, n, pole = hang_target(OW, s, swing=0.14 * ph, out=0.12, drop=0.50)
                AO.hand(s, f, W_, d, n, pole=pole, pose="relaxed"); continue
            if f < 800 and s == "L":
                W_, d, n, pole = hang_target(OW, s, out=0.12); AO.hand(s, f, W_, d, n, pole=pole, pose="relaxed"); continue
            if 1084 <= f:
                W_, d, n, pole = flail_hand(s, f); AO.hand(s, f, W_, d, n, pole=pole, pose="open_alarm"); continue
            W_, d, n, pole = belly_hand(s, f); AO.hand(s, f, W_, d, n, pole=pole, pose="cup_hold"); continue
        if f < 1162:
            W_, d, n, pole = flail_hand(s, f); AO.hand(s, f, W_, d, n, pole=pole, pose="open_alarm"); continue
        if f < 1185 or f % 20 == 1 or f == END:
            W_, d, n, pole = lying_hand(s, f); AO.hand(s, f, W_, d, n, pole=pole, pose="relaxed")
log("owner hands keyed")
# ---- the stick: in his fist from frame 1 (Child Of the right wrist), released at 792, lands flat in the dirt
fs(1); upd()
def fist_grip(rig, s):
    wr = Wh(rig, "wrist." + s); i1 = Wh(rig, "finger2-1." + s); p1 = Wh(rig, "finger5-1." + s); m1 = Wh(rig, "finger3-1." + s)
    M = rig.matrix_world @ rig.pose.bones["wrist." + s].matrix
    dd = (m1 - wr).normalized(); aa = (i1 - p1).normalized()
    nn = (aa.cross(dd) if s == "R" else dd.cross(aa)).normalized()
    c = wr + (m1 - wr) * 0.92 + nn * 0.028
    return c, aa, nn
gc, ga, gn = fist_grip(OW, "R")
ST.rotation_mode = 'QUATERNION'
ST.matrix_world = Matrix.Translation(gc) @ V((0, 0, 1)).rotation_difference(ga).to_matrix().to_4x4()
owner_switch(ST, 2, OW, "wrist.R", log=log)
fs(791); W0 = ST.matrix_world.copy()
owner_switch(ST, 792, None, log=log)
loc0, q0, _ = W0.decompose()
tip_dir = (q0.to_matrix() @ V((0, 0, 1)))
flat = V((tip_dir.x, tip_dir.y, 0)).normalized() if V((tip_dir.x, tip_dir.y)).length > 0.1 else V((1, 0, 0))
LAND = V((loc0.x, loc0.y, 0.0)) - flat * 0.10 - right_of(Y_imp) * 0.95 + V((0, 0, 0.018))
q_land = V((0, 0, 1)).rotation_difference(flat)
for f, t in ((792, 0.0), (800, 0.45), (806, 0.85), (809, 1.0), (812, 1.0)):
    q = q0.slerp(q_land, ss(min(1, t * 1.1)))
    p = loc0.lerp(LAND, t * t) if t < 1 else LAND
    if f == 812: p = LAND
    if f == 809: p = LAND + V((0, 0, 0.0))
    key_basis(ST, f, Matrix.Translation(p) @ q.to_matrix().to_4x4())
key_basis(ST, 811, Matrix.Translation(LAND + V((0, 0, 0.012))) @ q_land.to_matrix().to_4x4())
key_basis(ST, END, Matrix.Translation(LAND) @ q_land.to_matrix().to_4x4())
set_interp(ST, 'LINEAR')
# where does the stick tip go at the strikes? (must strike the dirt, never the goat)
for f in (62, 114, 318, 388, 444):
    fs(f); tip = ST.matrix_world @ V((0, 0, 0.89)); log("stick tip f%d" % f, tuple(round(x, 2) for x in tip))

# ---- rescuer hands: rope in the left fist, the right arm swings; at the crouch the left hand rests on the goat's back
for f in range(1, R_F1 + 1, 2):
    if f < R_SHOW - 4 and f > 3: continue
    ph = getattr(AR, "phase", {}).get(f, 0.0)
    W_, d, n, pole = hang_target(RS, "L", swing=0.06, out=0.10, drop=0.47, fwd_=0.05); AR.hand("L", f, W_, d, n, pole=pole, pose="power_fist", amount=0.8)
    W_, d, n, pole = hang_target(RS, "R", swing=0.13 * ph, out=0.115); AR.hand("R", f, W_, d, n, pole=pole, pose="relaxed")
def goat_bvh():
    upd(); dg = bpy.context.evaluated_depsgraph_get(); GBo = O["Goat_body"]; e = GBo.evaluated_get(dg); me = e.to_mesh()
    b = BVHTree.FromPolygons([GBo.matrix_world @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); e.to_mesh_clear(); return b
def withers_point(f, back=0.0):
    fs(f); b = goat_bvh()
    sh = shoulder_w(RS, "L")
    legs = [GR.matrix_world @ GR.pose.bones[n].head for n in ("upper.FL", "upper.FR")]
    t = min(legs, key=lambda p: (p - sh).length)                 # the goat's shoulder on her side
    gd = (GR.matrix_world @ GR.pose.bones["hips"].head - GR.matrix_world @ GR.pose.bones["chest"].head); gd.z = 0; gd.normalize()
    t = t + V((0, 0, 0.02)) + gd * (0.04 + back)
    hz = V((sh.x - t.x, sh.y - t.y, 0)).normalized()
    o = t + hz * 0.6                                             # side-on onto its shoulder: her arm stays low
    h = b.ray_cast(o, -hz, 2.0)
    return (h[0], h[1]) if h[0] is not None else (t + V((0, 0, 0.12)), V((0, 0, 1)))
for f in range(R_F1 + 1, END + 1, 2):
    u = ss((f - 1600) / 36.0)
    stroke = 0.10 * math.sin(2 * math.pi * max(0, f - 1650) / 70.0) * ss((f - 1650) / 20.0)
    pnt, nrm = withers_point(f, back=stroke)
    gd_ = (GR.matrix_world @ GR.pose.bones["hips"].head - GR.matrix_world @ GR.pose.bones["chest"].head); gd_.z = 0; gd_.normalize()
    fs(f); f_, r_, u_ = chest_frame(RS)
    gdir = (GR.matrix_world @ GR.pose.bones["neck1"].head - GR.matrix_world @ GR.pose.bones["hips"].head).normalized()
    d_on = V((0, 0, -0.75)) - gd_ * 0.35; d_on = (d_on - nrm * d_on.dot(nrm)).normalized()   # fingers down its shoulder
    W_on = pnt + nrm * 0.030 - d_on * 0.085
    W_, d, n, pole = hang_target(RS, "L", swing=0.10, out=0.10, drop=0.46, fwd_=0.06)
    pole_on = shoulder_w(RS, "L") - f_ * 0.55 - u_ * 0.35 + r_ * 0.10
    AR.hand("L", f, W_.lerp(W_on, u), d.lerp(d_on, u).normalized(), n.lerp(-nrm, u).normalized(), pole=pole.lerp(pole_on, u),
            pose="power_fist" if u < 0.5 else "flat_palm", amount=0.8)
    if u > 0.3:      # palm down, fingers continuing the forearm (inside the wrist limits)
        fs(f); fa = (RS.matrix_world.to_3x3() @ RS.pose.bones["lowerarm02.L"].matrix.to_3x3() @ V((0, 1, 0))).normalized()
        nd = -nrm; dd = d_on
        AR.hand("L", f, W_.lerp(W_on, u), d.lerp(dd, u).normalized(), n.lerp(nd, u).normalized(), pole=pole.lerp(pole_on, u),
                pose="power_fist" if u < 0.5 else "flat_palm", amount=0.9)
    # right hand on her right knee
    kn = Wh(RS, "lowerleg01.R"); hp_ = Wh(RS, "upperleg01.R")
    tdir = (kn - hp_); tdir.z = 0; tdir.normalize()
    W_k = kn + tdir * 0.15 + V((0, 0, 0.05)) - r_ * 0.05       # the forearm on her thigh, the hand hanging over the knee
    W2, d2, n2, pole2 = hang_target(RS, "R", swing=0.0, out=0.08)
    AR.hand("R", f, W2.lerp(W_k, ss((f - 1610) / 30.0)), d2.lerp((V((0, 0, -1)) + tdir * 0.35).normalized(), ss((f - 1610) / 30.0)).normalized(),
            n2.lerp(-tdir, ss((f - 1610) / 30.0)).normalized(), pole=pole2, pose="relaxed")
log("rescuer hands keyed")

# ---- the rope: rescuer's left fist -> the goat's collar, a gentle sag (3 bezier points keyed every 2 frames)
COLL = O["Goat_collar"]
def collar_pt(f):
    fs(f); M = COLL.matrix_world; vs = [M @ v.co for v in COLL.data.vertices]
    sh = shoulder_w(RS, "L")
    return min(vs, key=lambda p: (p - sh).length)
RO.data.splines.clear()
sp = RO.data.splines.new('POLY'); NR = 11; sp.points.add(NR - 1)
for f in list(range(R_SHOW - 2, END + 1, 2)) + [END]:
    fs(f); a_ = collar_pt(f); c_, _, _ = fist_grip(RS, "L")
    L_ = (c_ - a_).length; sag = min(0.16, 0.14 * L_ + 0.015); gbv = goat_bvh(); fs(f)
    for i, pt in enumerate(sp.points):
        t = i / (NR - 1); q = c_.lerp(a_, t) - V((0, 0, sag * 4 * t * (1 - t))); q.z = max(q.z, 0.02)
        h = gbv.find_nearest(q)
        if h[0] is not None and (q - h[0]).dot(h[1]) < 0.015 and 0.05 < t < 0.97: q = h[0] + h[1] * 0.018
        pt.co = (q.x, q.y, q.z, 1.0); pt.keyframe_insert("co", frame=f)
log("rope keyed")

# ================================================================== faces: owner angry -> pain -> dead (eyes closed); rescuer warm smile
for f, sm, br, jaw, sq in ((1, -0.3, -0.8, 0.10, 0.2), (44, -0.4, -0.9, 0.35, 0.3), (60, -0.4, -0.9, 0.45, 0.3), (84, -0.3, -0.8, 0.1, 0.2),
                           (112, -0.4, -0.9, 0.45, 0.3), (140, -0.3, -0.8, 0.15, 0.2), (190, -0.3, -0.7, 0.40, 0.1), (230, -0.3, -0.8, 0.15, 0.2),
                           (318, -0.4, -0.9, 0.45, 0.3), (340, -0.3, -0.8, 0.1, 0.2), (388, -0.4, -0.9, 0.4, 0.3), (444, -0.4, -0.9, 0.4, 0.3),
                           (470, -0.3, -0.7, 0.05, 0.2), (700, -0.3, -0.8, 0.2, 0.2), (786, -0.2, 0.6, 0.45, 0.0),
                           (792, -0.5, 0.7, 0.55, 0.6), (830, -0.5, 0.6, 0.35, 0.7), (856, -0.6, 0.7, 0.55, 0.7), (900, -0.5, 0.5, 0.35, 0.6),
                           (1080, -0.4, 0.6, 0.35, 0.5), (1098, -0.2, 1.0, 0.6, 0.0), (1150, -0.3, 0.9, 0.5, 0.1), (1167, -0.5, 0.2, 0.4, 0.6),
                           (1200, 0.0, 0.0, 0.12, 0.0), (END, 0.0, 0.0, 0.12, 0.0)):
    key_face(OW, f, smile=sm, brow=br, jaw=jaw, squint=sq)
blinks(OW, [30, 150, 262, 360, 455, 540, 650, 745, 960, 1050])
eyes_closed(OW, 1182, END + 40, ramp=10)
for f, sm, br, jaw, sq in ((1, 0.1, 0.2, 0.0, 0.0), (1400, 0.15, 0.2, 0.0, 0.0), (1600, 0.35, 0.3, 0.05, 0.05), (1650, 0.75, 0.35, 0.08, 0.15),
                           (1740, 0.85, 0.3, 0.06, 0.2), (END, 0.8, 0.3, 0.05, 0.2)):
    key_face(RS, f, smile=sm, brow=br, jaw=jaw, squint=sq)
blinks(RS, [1330, 1420, 1505, 1610, 1690, 1762])
saccades(CTO, 1, 1100, every=40, amp=(1.5, 2.5), seed=3)
saccades(CTR, 1280, END, every=36, amp=(1.5, 2.5), seed=6)

# ================================================================== the sun sweeps during "this went on for a long time" (shadows turn)
SUN = O["Key_Sun"]; SUN.rotation_mode = 'XYZ'
for f, z in ((1, -38.0), (336, -38.0), (470, -12.0), (END, -12.0)):
    SUN.rotation_euler = (math.radians(48), 0, math.radians(z)); SUN.keyframe_insert("rotation_euler", frame=f)

# ================================================================== dust (soft puffs): strikes, stamps, the charge, impacts, the landing
DUST = sorted([o for o in O if o.name.startswith("Dust_")], key=lambda o: o.name)
EV = []
for f in (62, 114, 318, 388, 444):
    fs(f); tip = ST.matrix_world @ V((0, 0, 0.89)); EV.append((f, V((tip.x, tip.y, 0.05)), 0.35))
for f, leg in STAMPS:
    fs(f + 12); p = GR.matrix_world @ GR.pose.bones["IK_hoof." + leg].head; EV.append((f + 12, V((p.x, p.y, 0.03)), 0.22))
for f in (650, 700, 750):
    fs(f); p = GR.matrix_world @ GR.pose.bones["torso"].head; EV.append((f, V((p.x, p.y, 0.05)) - dirE.to_3d() * 0.4, 0.45))
for f in (790, 856):
    fs(f); p = (GR.matrix_world @ GR.pose.bones["head"].head + Wh(OW, "spine01")) / 2; EV.append((f, V((p.x, p.y, 0.15)), 0.55))
    EV.append((f + 2, V((p.x, p.y, 0.02)) + dirE.to_3d() * 0.2, 0.5))
fs(1167); EV.append((1167, V((O_land.x + 0.50, O_land.y + 0.25, 0.02)), 0.40)); EV.append((1169, V((O_land.x - 0.55, O_land.y - 0.45, 0.02)), 0.35))
EV.sort(key=lambda e: e[0])
for i, (f, p, size) in enumerate(EV):
    d = DUST[i % len(DUST)]
    life = 34 if size < 0.5 else 60
    for df, sc_, al in ((-1, 0.05, 0.0), (0, 0.10, 0.0), (4, 0.6, 0.45), (life // 2, 0.9, 0.25), (life, 1.15, 0.0)):
        d.location = p + V((0, 0, size * sc_ * 0.18)) + V((0, 0, 0.003 * df)); d.scale = (size * sc_ * 1.3, size * sc_ * 1.3, size * sc_ * 0.45); d.color = (1, 1, 1, al * 0.8)
        for k in ("location", "scale", "color"): d.keyframe_insert(k, frame=f + df)
log("dust events", len(EV))

# ================================================================== visibility: the rescuer and the rope appear only after the camera left that spot
RSET = [RS] + [c for c in RS.children] + [RO]
for o in RSET:
    vis(o, 1, False); vis(o, R_SHOW, True)
for n in ("Carrot",) + tuple(o.name for o in O if o.name.startswith(("Tape_", "TapePost_"))):
    if n in O: bpy.data.objects.remove(O[n], do_unlink=True)
log("visibility keyed")

# ================================================================== the ONE camera
cam_d = bpy.data.cameras.new("CAM_Film"); CAM = bpy.data.objects.new("CAM_Film", cam_d); bpy.context.scene.collection.objects.link(CAM)
sc.camera = CAM; CAM.rotation_mode = 'QUATERNION'; cam_d.sensor_fit = 'AUTO'; cam_d.sensor_width = 36; cam_d.clip_start = 0.05; cam_d.clip_end = 400
cam_d.dof.use_dof = False
def look_q(p, a, up=V((0, 0, 1))):
    zc_ = (p - a).normalized(); yc = (up - zc_ * up.dot(zc_)); yc = yc.normalized() if yc.length > 1e-6 else V((0, 1, 0))
    xc = yc.cross(zc_); return Matrix((xc, yc, zc_)).transposed().to_quaternion()
def gh(f):  # goat head (world)
    fs(f); return GR.matrix_world @ GR.pose.bones["head"].head
def oh(f):  # owner eyes
    fs(f); return (Wh(OW, "eye.L") + Wh(OW, "eye.R")) / 2
def rh(f):
    fs(f); return (Wh(RS, "eye.L") + Wh(RS, "eye.R")) / 2
def gt(f):
    fs(f); return GR.matrix_world @ GR.pose.bones["torso"].head
CK = []     # (frame, cam pos, aim, lens)
def ck(f, p, a, lens): CK.append((f, V(p), V(a), lens))
mid = lambda a, b, t=0.5: a.lerp(b, t)
def rel(f, back, side, z, wA, lens, dz=-0.10, A=None, B=None, fit=True):
    """camera placed relative to the goat head A and the owner's eyes B: `back` m behind A along A->B, `side` m to the
    south side of that line (negative = north), at height z; aimed at A.lerp(B, wA)"""
    A_ = gh(f) if A is None else A(f); B_ = oh(f) if B is None else B(f)
    u = (B_ - A_); u.z = 0; u.normalize(); perp = V((u.y, -u.x, 0))
    T_ = gt(f); aim = A_.lerp(B_, wA) + V((0, 0, dz))
    half = math.atan(10.125 / lens) * 0.90; halfv = math.atan(18.0 / lens) * 0.90
    off = V((A_.x, A_.y, 0)) - u * back + perp * side - V((aim.x, aim.y, 0))
    for it in range(40 if fit else 1):         # push back until goat head, goat body, his head and feet all fit
        p = V((aim.x, aim.y, 0)) + off; p.z = z
        fwd_ = (aim - p).normalized(); rt = fwd_.cross(V((0, 0, 1))).normalized(); up_ = rt.cross(fwd_)
        ok_ = True
        for q in (A_, B_, T_, T_ - (gh(f) - T_) * 0.45, V((B_.x, B_.y, 0.55)), B_ + V((0, 0, 0.15))):
            d = q - p; x = math.atan2(d.dot(rt), d.dot(fwd_)); y = math.atan2(d.dot(up_), d.dot(fwd_))
            if abs(x) > half or abs(y) > halfv or d.dot(fwd_) < 0.3: ok_ = False; break
        if ok_ or not fit: break
        off *= 1.06
    ck(f, p, aim, lens)
# A: over the cowering goat's shoulder toward him (goat big in the foreground, his face and the stick above)
rel(1, 1.45, 1.25, 1.25, 0.58, 26, dz=-0.15)
rel(70, 1.25, 1.35, 1.20, 0.58, 26, dz=-0.15)
rel(136, 1.00, 1.45, 1.10, 0.55, 26, dz=-0.12)
# B: in close on the tense goat's face (rigid, head low), then out over its shoulder to him pointing at the yard
rel(200, -0.30, 1.30, 0.90, 0.30, 26, dz=-0.05)
rel(250, 0.40, 1.40, 1.05, 0.45, 26, dz=-0.10)
rel(330, 1.20, 1.30, 1.30, 0.58, 26, dz=-0.15)
# C: crane up and orbit round behind the goat (time passing, the shadows sweep)
rel(400, 1.00, 1.90, 2.60, 0.55, 25, dz=-0.30)
rel(470, 0.20, 1.70, 1.60, 0.40, 25, dz=-0.20)
# D: down to the goat's eye line, beside and just behind its head; the owner walks off and comes back (faces it)
rel(520, 0.30, 1.90, 0.90, 0.40, 24, dz=-0.05)
rel(575, 0.15, 1.95, 0.85, 0.40, 24, dz=-0.05)
rel(622, 0.05, 1.90, 0.88, 0.42, 24, dz=-0.05)
rel(652, -0.10, 1.45, 0.85, 0.30, 26, dz=-0.05)
# E: the charge, trailing beside the goat (its profile, his face toward us), swinging to a square side-on at impact
rel(680, 0.30, 1.80, 0.95, 0.45, 24, dz=-0.05)
rel(740, 0.15, 1.90, 1.00, 0.48, 24, dz=-0.05)
rel(790, -0.10, 2.15, 1.05, 0.55, 25, dz=0.0)
rel(845, -0.15, 2.25, 1.10, 0.6, 25, dz=0.0)
rel(880, -0.20, 2.35, 1.20, 0.6, 25, dz=0.0)
# G: the chase seen from the west side (both in profile), up the treads; H: side-on from the west for the knock-off
ck(905, (0.55, 0.85, 1.55), gh(905).lerp(oh(905), 0.6), 24)
ck(932, (0.90, 4.60, 1.50), gh(932).lerp(oh(932), 0.6), 25)
ck(965, (2.00, 6.50, 1.55), gh(965).lerp(oh(965), 0.6), 25)
ck(1020, (2.30, 6.80, 1.65), gh(1020).lerp(oh(1020), 0.55), 25)
ck(1060, (2.60, 5.10, 1.75), gh(1060).lerp(oh(1060), 0.55), 26)
ck(1100, (3.05, 3.75, 1.60), gh(1100).lerp(oh(1100), 0.5), 27)
ck(1135, (3.15, 3.30, 1.55), V((5.75, 2.95, 0.75)), 27)
# I: he lies still; the camera cranes up over him and turns slowly (no static hold)
ck(1175, (3.40, 2.70, 1.75), V((5.80, 2.40, 0.25)), 28)
ck(1225, (4.40, 1.30, 3.00), V((5.80, 2.40, 0.10)), 30)
ck(1255, (5.10, 0.90, 3.80), V((5.78, 2.35, 0.05)), 32)
ck(1285, (6.30, 1.05, 4.00), V((5.75, 2.30, 0.05)), 33)
# J: south and down: he stays at the top of the frame while the rescuer and the goat come in at the bottom; then
#    over the fence west of the gate (clear of the sign) and round to look back north at the gateway
ck(1320, (5.00, -0.70, 3.70), V((5.10, 1.30, 0.30)), 28)
ck(1360, (4.30, -2.30, 2.90), rh(1360).lerp(gt(1360), 0.5) - V((0, 0, 0.2)), 26)
ck(1400, (0.70, -2.70, 2.40), rh(1400).lerp(gt(1400), 0.5), 26)
ck(1440, (0.10, -6.30, 2.00), rh(1440).lerp(gt(1440), 0.5) + V((0, 0, 0.3)), 26)
ck(1485, (1.90, -8.10, 1.75), V((2.55, -3.90, 1.50)), 29)
ck(1525, (2.30, -8.55, 1.60), V((2.60, -4.30, 1.30)), 30)
# K: she crouches beside the goat; the camera pushes in on her smile, the shirt logo and the goat's face
ck(1600, (2.55, -8.45, 1.40), mid(rh(1600), gh(1600), 0.45) - V((0, 0, 0.15)), 30)
ck(1680, (2.45, -7.95, 1.20), mid(rh(1680), gh(1680), 0.40) - V((0, 0, 0.10)), 31)
ck(END, (2.45, -7.80, 1.12), mid(rh(END), gh(END), 0.48) - V((0, 0, 0.06)), 31)
CK.sort(key=lambda k: k[0])
fx = [pchip([(k[0], k[1][i]) for k in CK]) for i in range(3)]
ax_ = [pchip([(k[0], k[2][i]) for k in CK]) for i in range(3)]
fl_ = pchip([(k[0], k[3]) for k in CK])
for f in range(1, END + 1):
    p = V([fx[i](f) for i in range(3)]); a_ = V([ax_[i](f) for i in range(3)])
    CAM.location = p; CAM.rotation_quaternion = look_q(p, a_); cam_d.lens = fl_(f)
    CAM.keyframe_insert("location", frame=f); CAM.keyframe_insert("rotation_quaternion", frame=f); cam_d.keyframe_insert("lens", frame=f)
set_interp(CAM, 'LINEAR'); set_interp(cam_d, 'LINEAR')
log("camera keyed")
# catchlight riding with the camera (no black-hole eyes)
cl = bpy.data.lights.new("Catch", 'AREA'); cl.energy = 3.0; cl.size = 0.3; cl.color = (1, 0.96, 0.92)
clo = bpy.data.objects.new("Catchlight", cl); bpy.context.scene.collection.objects.link(clo); clo.parent = CAM; clo.location = (0.0, 0.12, 0.0)

# ================================================================== VO + quaternion continuity + save
for o in (OW, RS, GR, ST, CAM): quat_continuity(o)
sc.sequence_editor_create()
SEQ = sc.sequence_editor
strips = SEQ.strips if hasattr(SEQ, "strips") else SEQ.sequences
vo = strips.new_sound("VO", VO, 1, 1)
vo.sound.pack()
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
open(os.path.join(os.path.dirname(OUT), "animate_log.txt"), "w").write("\n".join(LOG))
print("ANIM_OK", OUT)
