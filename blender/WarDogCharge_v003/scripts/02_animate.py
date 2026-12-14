"""WarDogCharge v003 stage B: the dog, the six soldiers, the leash, the gun FX, the dirt bursts and the ONE camera.
blender -b A.blend --python 02_animate.py -- <out.blend> [vo.mp3]
Built to the client VO (layout.BEATS = the VO word frames, 60 fps). Nothing is time-stretched: every walk, run and
gallop takes its cadence from its own stride length, and the ceremony is the approved 1x ceremony, shifted.
Round 5 (director decision): every dog-to-man contact is off camera (bite, grab, walk-back); a keep-away pass holds
the dog's mouth at least CLEAR m from every person."""
import bpy, sys, math, random, os
from mathutils import Vector, Matrix, Quaternion, Euler
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read())
exec(open(PIPE + "/hand_poses.py").read())
exec(open(HERE + "/lib_anim.py").read())
exec(open(HERE + "/lib_dog.py").read())
exec(open(HERE + "/layout.py").read())
args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]; VO = args[1] if len(args) > 1 else None
random.seed(8)
O = bpy.data.objects; V = Vector
sc = bpy.context.scene
def ground_z(x, y): return 0.0
def lerp(a, b, t): return a + (b - a) * t
def ss(x): return smoothstep(x)
def log(*a): print("LOG", *a)
NC = V(NEST)
def nest(x, y, z=0.0): return V((NC.x + x, NC.y + y, z))
CER = V(CEREMONY)
TP = 1519                         # "Afterward": the eye match move, location change to the ceremony
def CF(o):
    """the approved ceremony (old frames 2144..2455) at 1x, shifted onto the VO; the last salute and push end at END"""
    return o - 625 if o <= 2340 else int(round(1715 + (o - 2340) * (END - 1715) / 115.0))
def head_to(a_, b_): d = (V(b_) - V(a_)); return math.degrees(math.atan2(d.x, -d.y))
def hlerp(a_, b_, u): return a_ + ((b_ - a_ + 180) % 360 - 180) * u
UP = V((0, 0, 1))
def polyline(pts):
    pts = [V(p) for p in pts]; L = [0.0]
    for a_, b_ in zip(pts, pts[1:]): L.append(L[-1] + (b_ - a_).length)
    def at(s):
        s = max(0.0, min(L[-1], s))
        for i in range(len(L) - 1):
            if s <= L[i + 1] or i == len(L) - 2:
                t = (s - L[i]) / max(1e-6, L[i + 1] - L[i]); return pts[i].lerp(pts[i + 1], max(0.0, min(1.0, t)))
    return at, L[-1]

# ================================================================== the dog
DROOT, DRIG = O["Dog_root"], O["Dog_rig"]
DOG = Dog(DROOT, DRIG); calibrate_pitch_sign(DOG)
HEAD = "Head_16"; JAW = "Jaw_11"
def dog_mouth_world():
    """bite point: between the jaw bone's middle and the upper muzzle (world)"""
    upd(); j = DRIG.pose.bones[JAW]
    a = DRIG.matrix_world @ j.head; b = DRIG.matrix_world @ j.tail
    h = DRIG.matrix_world @ DRIG.pose.bones[HEAD].head
    return a.lerp(b, 0.55) + (h - a).normalized() * 0.02
def dog_eye_world():
    upd(); return DRIG.matrix_world @ DRIG.pose.bones["Eye_L_13"].head

# --- pose helpers (all degrees, pitch > 0 = forward / down for the neck chain)
def neck_pose(P, n1=0.0, n2=0.0, head=0.0, yaw=0.0, roll=0.0):
    P["spine.009_18"] = (n1, yaw * 0.3, roll * 0.3); P["spine.010_17"] = (n2, yaw * 0.3, roll * 0.3); P[HEAD] = (head, yaw * 0.4, roll * 0.4)
def ears(P, back=0.0):
    P["Ear_L_9"] = (-35 * back, 0, 0); P["Ear_R_7"] = (-35 * back, 0, 0)
    P["EarTip_L.001_8"] = (-15 * back, 0, 0); P["EarTip_R.001_6"] = (-15 * back, 0, 0)
def jaw(P, open_=0.0): P[JAW] = (25 * open_, 0, 0)
def tail(P, up=0.0, wag=0.0):
    for i, n in enumerate(Dog.TAIL): P[n] = (-up * (0.5 + 0.2 * i), wag * (0.6 + 0.3 * i), 0)

def walk_pose(p, amp=1.0):
    """lateral walk/trot at phase p"""
    P = {}
    off = {"HL": 0.0, "FL": 0.25, "HR": 0.5, "FR": 0.75}
    for leg, o in off.items():
        ph = 2 * math.pi * (p + o); sw = math.cos(ph); rec = max(0.0, -math.sin(ph)); ch = Dog.LEGS[leg]
        if leg[0] == "F":
            P[ch[1]] = 22 * sw * amp; P[ch[2]] = (-40 * rec) * amp; P[ch[3]] = (30 * rec) * amp; P[ch[4]] = (-15 * rec) * amp
        else:
            P[ch[0]] = (22 * sw) * amp; P[ch[1]] = (-20 * rec) * amp; P[ch[2]] = (30 * rec) * amp; P[ch[3]] = (-20 * rec) * amp
    return P, 0.012 * amp * math.sin(4 * math.pi * p)

def sit_pose():
    """sitting: hind legs folded under (root pitched nose-up 32 deg, lowered); front legs vertical"""
    P = stand_pose()
    for s, (th, sh, ft, to) in (("L", (70, -110, 70, -25)), ("R", (70, -110, 70, -25))):
        ch = Dog.LEGS["H" + s]; P[ch[0]] = th; P[ch[1]] = sh; P[ch[2]] = ft; P[ch[3]] = to
    for s in "LR":
        ch = Dog.LEGS["F" + s]; P[ch[1]] = -32; P[ch[2]] = 0; P[ch[3]] = 0; P[ch[4]] = 0
    tail(P, up=-25)
    return P
def snarl_pose(f, f0, amp=1.0):
    """standing braced, head low and forward, snapping: a lunge of the head every ~0.6 s"""
    P = stand_pose(); k = (f - f0) / 38.0
    lunge = max(0.0, math.sin(2 * math.pi * k)) ** 2 * amp
    for leg in ("FL", "FR"): P[Dog.LEGS[leg][1]] = 22; P[Dog.LEGS[leg][2]] = -22; P[Dog.LEGS[leg][3]] = 16
    for leg in ("HL", "HR"): P[Dog.LEGS[leg][0]] = 18; P[Dog.LEGS[leg][1]] = -32; P[Dog.LEGS[leg][2]] = 26
    neck_pose(P, 20 - 14 * lunge, 8, -12 - 10 * lunge, yaw=5 * math.sin(f * 0.07)); ears(P, 1.0)
    jaw(P, 0.35 + 0.65 * max(0.0, math.sin(2 * math.pi * k * 2.0))); tail(P, up=-14)
    return P, lunge

# ---- the dog timeline: a list of (frame, root pos, heading, pitch_up, roll, pose dict) built beat by beat
DK = []
def dk(f, pos, heading, pose, pitch=0.0, roll=0.0):
    DK.append((int(f), V(pos), heading, pitch, roll, pose))

# B1 (1-30): straining on the leash in front of our parapet, scrabbling; "broke" (f24-30) the clip snaps, he bursts away
SNAP = 30
STRAIN = V((0.05, -1.45, 0.0))
for f in range(1, SNAP + 2, 2):
    p = (f / 16.0) % 1.0
    P, bob, pit = gallop_pose(p, 0.7)
    surge = math.sin(f * 0.33)
    neck_pose(P, n1=22, n2=14, head=-22 + 8 * surge); ears(P, 0.6); jaw(P, 0.3 + 0.6 * max(0, math.sin(f * 0.55))); tail(P, up=12, wag=0)
    dk(f, STRAIN + V((0.0, -0.06 - 0.07 * surge, 0.03 + bob * 0.6)), 6 * math.sin(f * 0.21), P, pitch=-14 + pit + 6 * surge)
# B1-B3 (30-432): the charge. Arc length profile with an acceleration ramp; weave in x. Stride 2.5 m (~3.4 strides/s)
TAKEOFF_F, LAND_F = 432, 490          # "jumped" 453, "inside" 476: the approved 58-frame leap, unchanged
TAKEOFF = nest(1.30, 3.45); LAND = nest(1.05, -0.45)
def path_xy(u):
    y = lerp(STRAIN.y, TAKEOFF.y, u)
    x = 0.45 * math.sin(-y / 8.0) * (1 - u) + TAKEOFF.x * ss(u * 1.15 - 0.15) + STRAIN.x * (1 - u)
    return V((x, y, 0))
N_ = 400
pts = [path_xy(i / N_) for i in range(N_ + 1)]
cum = [0.0]
for a_, b_ in zip(pts, pts[1:]): cum.append(cum[-1] + (b_ - a_).length)
LEN = cum[-1]
def at_s(s):
    s = max(0.0, min(LEN, s)); i = max(0, min(N_ - 1, next((k for k in range(N_) if cum[k + 1] >= s), N_ - 1)))
    t = (s - cum[i]) / max(1e-6, cum[i + 1] - cum[i]); return pts[i].lerp(pts[i + 1], t), (pts[i + 1] - pts[i]).normalized()
F0R, F1R = SNAP, TAKEOFF_F
ramp = 30
wsum = sum(ss((f - F0R) / ramp) for f in range(F0R, F1R))
VMAX = LEN / wsum
STRIDE_RUN = 2.5
log("dog run length", round(LEN, 2), "vmax m/s", round(VMAX * 60, 2), "strides/s", round(VMAX * 60 / STRIDE_RUN, 2))
s = 0.0; phase = 0.0; S_AT = {}
PHASE_F = {}; AIR = set()
for f in range(F0R, F1R + 1):
    S_AT[f] = s
    s += VMAX * ss((f - F0R) / ramp)
for f in range(F0R + 1, F1R + 1, 1):
    pos, dirv = at_s(S_AT[f]); spd = (S_AT[f] - S_AT[f - 1]) * 60.0
    phase += (S_AT[f] - S_AT[f - 1]) / STRIDE_RUN
    PHASE_F[f] = phase
    if f % 2 and f != F1R: continue
    amp = min(1.0, 0.45 + spd / 8.0)
    P, bob, pit = gallop_pose(phase % 1.0, amp)
    hd = math.degrees(math.atan2(dirv.x, -dirv.y))
    neck_pose(P, n1=12, n2=10, head=-18 + 4 * math.sin(2 * math.pi * phase)); ears(P, 0.85); jaw(P, 0.25); tail(P, up=-5, wag=4 * math.sin(2 * math.pi * phase))
    dk(f, V((pos.x, pos.y, 0.03 + bob)), hd, P, pitch=pit)
# B4 (432-490): the leap over the nest wall, slow motion (apex root z 1.45)
for f in range(TAKEOFF_F, LAND_F + 1, 2):
    u = (f - TAKEOFF_F) / (LAND_F - TAKEOFF_F)
    pos = TAKEOFF.lerp(LAND, u); pos.z = 0.03 + 1.45 * math.sin(math.pi * u) - 0.25 * u
    P = stand_pose()
    for leg in ("FL", "FR"):
        ch = Dog.LEGS[leg]; P[ch[1]] = lerp(55, 20, u); P[ch[2]] = lerp(-70, 0, ss(u * 1.4)); P[ch[3]] = lerp(40, 0, u)
    for leg in ("HL", "HR"):
        ch = Dog.LEGS[leg]; P[ch[0]] = lerp(-45, 30, ss(u)); P[ch[1]] = lerp(-5, -40, u)
    neck_pose(P, n1=lerp(-5, 15, u), n2=0, head=lerp(-10, -20, u)); ears(P, 1.0); jaw(P, 0.55); tail(P, up=lerp(-15, 15, u))
    hd = head_to(TAKEOFF, LAND)
    dk(f, pos, hd, P, pitch=lerp(22, -26, ss(u)))
# landing squash
GUNNER0 = nest(-0.30, 0.78); LOADER0 = nest(-1.20, 0.95); RUNNER0 = nest(-0.55, -1.65)   # v003: out of the landing line (f476-486)
GUNNER1 = nest(-0.95, 0.40)        # where the gunner throws himself: west side of the nest, clear of the slot wall
P = stand_pose(); neck_pose(P, 15, 5, -15); ears(P, 0.9); jaw(P, 0.5)
for leg in ("HL", "HR"): P[Dog.LEGS[leg][0]] = 25; P[Dog.LEGS[leg][1]] = -45; P[Dog.LEGS[leg][2]] = 40
H_LAND = DK[-1][2]
dk(LAND_F + 4, LAND + V((0, -0.08, -0.06)), H_LAND, P, pitch=-6)
# B5 (499-692) "began attacking": he wheels on the gunner, springs at him from behind; the gunner throws himself off
# the gun; the dog lands on the spot he left and stands over the gun snarling at him. No contact (keep-away pass).
SPRING0 = nest(0.80, 0.02)
LUNGE1 = nest(0.12, 0.52)
H_G0 = head_to(SPRING0, GUNNER0); H_G1 = head_to(LUNGE1, GUNNER1)
for f, pp in ((LAND_F + 10, 0.0), (LAND_F + 18, 0.5)):
    u = (f - LAND_F) / 22.0
    P, bob = walk_pose(pp, 0.6); neck_pose(P, 18, 8, -10, yaw=15); ears(P, 1.0); jaw(P, 0.6); tail(P, up=-10)
    dk(f, LAND.lerp(SPRING0, ss(u)), hlerp(H_LAND, H_G0, ss(u)), P)
SPR0, SPR1 = 512, 528
P = stand_pose(); neck_pose(P, 25, 10, -14); ears(P, 1.0); jaw(P, 0.8); tail(P, up=-10)       # the gather: haunches down
for leg in ("HL", "HR"): P[Dog.LEGS[leg][0]] = 30; P[Dog.LEGS[leg][1]] = -55; P[Dog.LEGS[leg][2]] = 45
for leg in ("FL", "FR"): P[Dog.LEGS[leg][1]] = 10; P[Dog.LEGS[leg][2]] = -20
dk(SPR0, SPRING0 + V((0, 0, -0.06)), H_G0, P, pitch=-4)
for f in range(SPR0 + 2, SPR1 + 1, 2):
    u = (f - SPR0) / (SPR1 - SPR0)
    pos = SPRING0.lerp(LUNGE1, ss(u)); pos.z = 0.03 + 0.30 * math.sin(math.pi * u)
    P = stand_pose()
    for leg in ("FL", "FR"):
        ch = Dog.LEGS[leg]; P[ch[1]] = lerp(50, 15, u); P[ch[2]] = lerp(-60, -10, ss(u)); P[ch[3]] = lerp(35, 10, u)
    for leg in ("HL", "HR"):
        ch = Dog.LEGS[leg]; P[ch[0]] = lerp(-40, 15, ss(u)); P[ch[1]] = lerp(-5, -30, u)
    neck_pose(P, lerp(5, 18, u), 4, -14); ears(P, 1.0); jaw(P, 1.0); tail(P, up=-8)
    dk(f, pos, hlerp(H_G0, H_G1, ss(u)), P, pitch=lerp(18, -4, ss(u)))
for f in range(SPR1 + 3, 692, 3):
    P, lunge = snarl_pose(f, SPR1 + 3)
    rear = lunge * (1.0 if int((f - SPR1 - 3) / 38.0) % 2 == 0 else 0.7)   # v003: every lunge rears           # alternate lunges: he rears and snaps, paws off the ground
    for leg in ("FL", "FR"):
        ch = Dog.LEGS[leg]; P[ch[1]] = lerp(22, 60, rear); P[ch[2]] = lerp(-22, -75, rear); P[ch[3]] = lerp(16, 40, rear)
    for leg in ("HL", "HR"):
        ch = Dog.LEGS[leg]; P[ch[0]] = lerp(18, 35, rear); P[ch[1]] = lerp(-32, -55, rear)
    F1 = V((math.sin(math.radians(H_G1)), -math.cos(math.radians(H_G1)), 0))
    dk(f, LUNGE1 + F1 * 0.34 * lunge + V((0, 0, 0.10 * rear)), H_G1 + 10 * math.sin(f * 0.13), P, pitch=6 * lunge + 26 * rear)
# B6 (692-872): he backs off to the middle of the nest, snarling at the crew who stand with their hands up
GUARD6 = nest(0.35, -0.25)
CREW = nest(-1.07, 1.15)
H6 = head_to(GUARD6, CREW)
for f in range(692, 872, 6):
    u = ss((f - 692) / 40.0)
    P, lunge = snarl_pose(f, 692, amp=1.0 - 0.6 * u)
    dk(f, LUNGE1.lerp(GUARD6, u) + V((0, 0, -0.04 * u)), hlerp(H_G1, H6, u), P, pitch=-3 * u)
# B7 (872-905): the runner bolts out of the back; the dog snaps his head round (878), wheels after him
OPEN_PT = nest(0.15, -2.75)
H_OPEN = head_to(GUARD6, nest(0.2, -1.0))
for f in range(872, 906, 4):
    u = ss((f - 880) / 22.0)
    P, bob = walk_pose(u * 0.6, 0.5 * u); neck_pose(P, 15, 5, -12, yaw=lerp(0, 35, ss((f - 874) / 6.0)) * (1 - u)); ears(P, 0.7)
    jaw(P, 0.3); tail(P, up=-5)
    dk(f, GUARD6.lerp(nest(0.25, -0.5), u * 0.5), hlerp(H6, H_OPEN, u), P)
# B8 (906-1018): the chase out of the rear opening and round the west end of the crate stack; the runner dives
# behind it (995-1005, out of sight), the dog corners him there and stands over him (no contact)
HIDE = nest(0.75, -10.40)                                  # where the runner drops, behind the stack (layout.STACK)
DOG_STOP = HIDE + V((-0.95, -0.55, 0))
CH0, CH1 = 906, 1018
chase_at, CL = polyline([GUARD6.lerp(nest(0.25, -0.5), 0.5), nest(0.2, -1.0), OPEN_PT, nest(-0.15, -7.0), nest(-0.80, -9.3),
                         nest(-0.95, -10.6), DOG_STOP])
STRIDE_CH = 2.0
phase = 0.0; s_prev = 0.0
for f in range(CH0, CH1 + 1):
    s_ = CL * ss((f - CH0) / (CH1 - CH0)); phase += (s_ - s_prev) / STRIDE_CH
    PHASE_F[f] = phase + 1000.0
    spd = (s_ - s_prev) * 60; s_prev = s_
    if f % 2: continue
    pos = chase_at(s_); d_ = chase_at(s_ + 0.35) - chase_at(s_ - 0.35)
    if f > CH1 - 10: d_ = HIDE - DOG_STOP
    P, bob, pit = gallop_pose(phase % 1, min(1.0, 0.35 + spd / 9.0))
    neck_pose(P, 12, 10, -18); ears(P, 1.0); jaw(P, 0.45); tail(P, up=-5)
    dk(f, V((pos.x, pos.y, 0.03 + bob)), math.degrees(math.atan2(d_.x, -d_.y)), P, pitch=pit * min(1.0, spd / 4.0))
H_STOP = head_to(DOG_STOP, HIDE)
for f in range(CH1 + 3, 1062, 3):                            # he holds the runner there, snarling (camera cranes over)
    P, lunge = snarl_pose(f, CH1 + 3, amp=0.7)
    dk(f, DOG_STOP, H_STOP, P, pitch=-2 * lunge)
# B9 (1062-1250): he lets him up, steps back, then trots at his heel all the way back to the others
DOG_BACK = nest(-0.60, -11.70)
for f in range(1062, 1112, 4):
    u = ss((f - 1062) / 22.0)
    P, bob = walk_pose(u * 0.9, 0.55 * (1 - ss((f - 1084) / 12.0))); neck_pose(P, 10, 6, -10); ears(P, 0.6); jaw(P, 0.3); tail(P, up=-4)
    dk(f, DOG_STOP.lerp(DOG_BACK, u), hlerp(H_STOP, head_to(DOG_BACK, HIDE), u), P)
K = nest(0.20, -6.60)                                       # where the runner kneels for B10/B11
KY_T = nest(-0.60, -4.40)                                   # he faces this (NNW): his face toward the B11 camera
WALK_F0, WALK_F1 = 1076, 1238
walk_at, WL = polyline([HIDE, nest(-0.20, -10.15), nest(-0.45, -8.80), K])

# ================================================================== the people
def setup_human(rig):
    CT_ = make_human_ctrl(rig); add_hand_limits(rig)
    for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'
    for s_ in "LR":
        lo = rig.pose.bones["lowerarm01." + s_]; lo.use_ik_limit_x = True; lo.ik_min_x = math.radians(-40); lo.ik_max_x = math.radians(145)
    return CT_, Human(CT_)
PPL = {}
for nm in ("Handler", "Ally1", "Ally2", "Gunner", "Loader", "Runner"):
    rig = O[nm]; ct, hu = setup_human(rig); PPL[nm] = (rig, ct, hu)
def fwd(yaw): t = math.radians(yaw); return V((math.sin(t), -math.cos(t), 0.0))
def right_of(yaw): t = math.radians(yaw); return V((-math.cos(t), -math.sin(t), 0.0))
def yaw_to(a_, b_): d = (V(b_) - V(a_)); return math.degrees(math.atan2(d.x, -d.y))
def key_pole(rig, nme, f, W_):
    pb = rig.pose.bones[nme]; R = Rig(rig)
    pb.location = R.rest(nme).to_3x3().inverted() @ (W_ - R.BN[nme].head_local); pb.keyframe_insert("location", frame=f, group=nme)

BODY = {n: [] for n in PPL}         # per person: (frame, spec)
def body(nm, f, pos, yaw, z=None, flex=0.0, twist=0.0, side=0.0, head=(0.0, 0.0), feet="stand", fspec=None):
    BODY[nm].append((int(f), dict(pos=V(pos), yaw=yaw, z=z, flex=flex, twist=twist, side=side, head=head, feet=feet, fspec=fspec)))
    key_body(nm, int(f), BODY[nm][-1][1])
HANDS = {n: [] for n in PPL}        # per person: (frame, side, spec)
def hand(nm, f, s_, kind, **kw): HANDS[nm].append((int(f), s_, kind, kw))
FACE = {n: [] for n in PPL}
def face(nm, f, **kw): FACE[nm].append((int(f), kw))

def key_body(nm, f, sp):
    rig, ct, hu = PPL[nm]
    pos, yaw = sp["pos"], sp["yaw"]
    rz = hu.root_head.z
    zz = sp["z"] if sp["z"] is not None else rz
    hu.key_root(f, V((pos.x, pos.y, zz)), yaw=yaw, flex=sp["flex"] * 0.4, side=sp["side"])
    hu.key_spine(f, flex=sp["flex"], twist=sp["twist"], side=0.0, head=sp["head"])
    R_ = right_of(yaw); F_ = fwd(yaw)
    feet = sp["feet"]
    if feet == "stand":
        spec = {"L": (-0.11, 0.02, 0.0, 0.0), "R": (0.11, -0.02, 0.0, 0.0)}
    elif feet == "kneel":        # right knee down: left foot forward planted, right foot behind on its toes
        spec = {"L": (-0.13, 0.30, 0.0, 0.0), "R": (0.13, -0.42, 0.04, -55.0)}
    elif feet == "crouch":
        spec = {"L": (-0.17, 0.10, 0.0, 0.0), "R": (0.17, -0.08, 0.0, 0.0)}
    else:
        spec = feet
    if sp["fspec"]: spec = dict(spec, **sp["fspec"])
    for s_, (xr, yf, lift, pit) in spec.items():
        xy = pos + R_ * xr + F_ * yf
        hu.key_foot(s_, f, V((xy.x, xy.y)), yaw, lift, pit)

# ---------------------------------------------------------------- Handler: kneeling behind the parapet, leash in his right fist
H_POS = V((0.25, 0.62, 0))
FIST0 = V((0.12, -0.06, 0.93))              # just over the wall top, toward the dog
body("Handler", 1, H_POS, 0, z=0.62, flex=22, head=(-8, 0), feet="kneel")
body("Handler", 24, H_POS, 0, z=0.64, flex=26, head=(-10, 4), feet="kneel")
body("Handler", 41, H_POS + V((0, -0.08, 0)), 0, z=0.70, flex=34, head=(-16, 0), feet="kneel")   # lurches after the snap
body("Handler", 90, H_POS, 0, z=0.66, flex=24, head=(-12, -6), feet="kneel")
body("Handler", 160, H_POS, 0, z=0.66, flex=20, head=(-10, 0), feet="kneel")
body("Handler", TP - 1, H_POS, 0, z=0.66, flex=20, head=(-10, 0), feet="kneel")
hand("Handler", 1, "R", "grip_leash", pt=FIST0)
hand("Handler", 27, "R", "grip_leash", pt=FIST0 + V((0, -0.05, 0.02)))
hand("Handler", 41, "R", "grip_leash", pt=FIST0 + V((0.02, -0.12, -0.02)))
hand("Handler", 90, "R", "grip_leash", pt=FIST0 + V((0.0, 0.05, -0.08)))
hand("Handler", 1, "L", "on_wall", pt=V((-0.22, 0.08, 0.80)))
hand("Handler", 31, "L", "reach", pt=V((-0.18, -0.30, 1.05)))
hand("Handler", 70, "L", "on_wall", pt=V((-0.22, 0.08, 0.80)))
face("Handler", 1, jaw=0.25, brow=-0.6, squint=0.3)
face("Handler", 33, jaw=0.85, brow=0.8, squint=0.0)
face("Handler", 100, jaw=0.4, brow=0.4)
# allies: crouched behind the parapet until the camera is far down range; then (989/990, off camera) they are in the
# nest, and walk out of its rear opening to receive the prisoner (B9)
A1_POS, A2_POS = V((-2.6, 0.65, 0)), V((2.8, 0.7, 0))
A1S, A2S = nest(-0.10, -1.55), nest(0.70, -1.15)
KF_ = fwd(yaw_to(K, KY_T)); KR_ = right_of(yaw_to(K, KY_T))
A1R = K + KR_ * 1.40 + KF_ * 0.30; A2R = K + KR_ * 1.20 - KF_ * 1.00
ALLY_TP = 990
for nm, p_ in (("Ally1", A1_POS), ("Ally2", A2_POS)):
    body(nm, 1, p_, 0, z=0.62, flex=25, head=(-6, 0), feet="kneel")
    body(nm, ALLY_TP - 1, p_, 0, z=0.62, flex=25, head=(-6, 0), feet="kneel")
    for s_ in "LR":
        hand(nm, 1, s_, "on_wall", pt=p_ + V((-0.2 if s_ == "L" else 0.2, -0.55, 0.80)))
        hand(nm, ALLY_TP - 1, s_, "on_wall", pt=p_ + V((-0.2 if s_ == "L" else 0.2, -0.55, 0.80)))
    face(nm, 1, jaw=0.2, brow=-0.5)
# ---------------------------------------------------------------- the nest crew
body("Gunner", 1, GUNNER0, 180, z=0.60, flex=20, head=(-4, 0), feet="kneel")
body("Gunner", 494, GUNNER0, 180, z=0.60, flex=20, head=(-4, 0), feet="kneel")
body("Gunner", 506, GUNNER0, 180, z=0.62, flex=12, head=(4, 35), feet="kneel")      # the dog lands behind him: he looks round
body("Gunner", 516, GUNNER0 + V((-0.10, -0.05, 0)), 172, z=0.56, flex=12, twist=-12, head=(-6, 25), feet="kneel")  # recoils
body("Gunner", 526, GUNNER0.lerp(GUNNER1, 0.6), yaw_to(GUNNER1, LUNGE1) - 30, z=0.52, flex=20, twist=-8, head=(-12, 10), feet="crouch")
body("Gunner", 542, GUNNER1, yaw_to(GUNNER1, LUNGE1), z=0.45, flex=24, head=(-8, 0), feet="crouch")      # cowering low (face under the lintel line)
for k_, f_ in enumerate(range(556, 690, 19)):
    d_ = V((0.07 * math.sin(k_ * 1.7), -0.06 * (k_ % 2), 0))                      # he flinches back with every lunge
    body("Gunner", f_, GUNNER1 + d_, yaw_to(GUNNER1, LUNGE1) + 14 * math.sin(k_ * 1.1), z=0.45 + 0.03 * (k_ % 2), flex=18 + 12 * (k_ % 2),
         twist=12 * math.sin(k_ * 1.4), head=(-14 + 8 * (k_ % 2), 22 * math.sin(k_ * 1.2)), feet="crouch")
G_STAND = nest(-0.72, 1.32)
body("Gunner", 724, G_STAND, yaw_to(G_STAND, GUARD6), z=None, flex=-6, head=(-6, 0), feet="stand")
body("Gunner", TP - 1, G_STAND, yaw_to(G_STAND, GUARD6), z=None, flex=-4, head=(4, 0), feet="stand")
gun_rear = V((NC.x + GUN_XY[0], NC.y + GUN_XY[1] - 0.48, 0.47))
for f_ in (1, 508):
    hand("Gunner", f_, "R", "on_gun", pt=gun_rear + V((0.05, 0, 0)))
    hand("Gunner", f_, "L", "on_gun", pt=gun_rear + V((-0.06, 0.06, 0.02)))
for s_ in "LR":
    hand("Gunner", 518, s_, "guard"); hand("Gunner", 540, s_, "up")
    for f_ in range(556, 690, 19): hand("Gunner", f_, s_, "up")
    hand("Gunner", 544, s_, "up"); hand("Gunner", 600, s_, "up"); hand("Gunner", 690, s_, "up")
    hand("Gunner", 744, s_, "hang"); hand("Gunner", 790, s_, "up"); hand("Gunner", TP - 1, s_, "up")
face("Gunner", 1, jaw=0.15, brow=-0.7, squint=0.5)
face("Gunner", 500, jaw=0.5, brow=1.0)
face("Gunner", 516, jaw=1.0, brow=1.0, squint=0.5)
face("Gunner", 600, jaw=0.7, brow=1.0)
face("Gunner", 790, jaw=0.5, brow=1.0)
body("Loader", 1, LOADER0, 180, z=0.60, flex=24, head=(-10, -15), feet="kneel")
body("Loader", 496, LOADER0, 180, z=0.60, flex=10, head=(6, 30), feet="kneel")
L_STAND = nest(-1.42, 0.98)
L_HIDE = nest(-1.72, 1.30)
body("Loader", 524, L_HIDE, yaw_to(L_HIDE, LUNGE1), z=0.76, flex=10, head=(-8, 0), feet="crouch")
for k_, f_ in enumerate(range(545, 690, 19)):
    body("Loader", f_, L_HIDE + V((0.04 * math.sin(k_ * 2.1), 0.03 * math.cos(k_ * 1.7), 0)), yaw_to(L_HIDE, LUNGE1) + 10 * math.sin(k_ * 1.3),
         z=0.76 + 0.03 * math.sin(k_ * 1.9), flex=8 + 10 * (k_ % 2), twist=8 * math.sin(k_), head=(-10, 18 * math.sin(k_ * 1.4)), feet="crouch")
body("Loader", 690, L_HIDE, yaw_to(L_HIDE, LUNGE1), z=0.78, flex=8, head=(-8, 10), feet="crouch")
body("Loader", 734, L_STAND, yaw_to(L_STAND, GUARD6), z=None, flex=-6, head=(-6, 0), feet="stand")
body("Loader", TP - 1, L_STAND, yaw_to(L_STAND, GUARD6), z=None, flex=-4, head=(4, 0), feet="stand")
for s_ in "LR":
    hand("Loader", 1, s_, "on_knee"); hand("Loader", 496, s_, "on_knee")
    hand("Loader", 524, s_, "guard"); hand("Loader", 740, s_, "hang"); hand("Loader", 776, s_, "up"); hand("Loader", TP - 1, s_, "up")
face("Loader", 1, jaw=0.1, brow=-0.4); face("Loader", 500, jaw=0.8, brow=1.0); face("Loader", 776, jaw=0.6, brow=1.0)
body("Runner", 1, RUNNER0, 180, z=0.62, flex=20, head=(-6, 0), feet="kneel")
body("Runner", 496, RUNNER0, 180, z=0.64, flex=10, head=(4, 10), feet="kneel")
for k_, f_ in enumerate(range(530, 690, 20)):
    body("Runner", f_, RUNNER0 + V((0.03 * math.sin(k_ * 1.6), -0.04 * (k_ % 2), 0)), 180 + 12 * math.sin(k_ * 1.1), z=0.64 + 0.03 * (k_ % 2),
         flex=6 + 12 * (k_ % 2), head=(6, 25 * math.sin(k_ * 0.9)), feet="kneel")
body("Runner", 872, RUNNER0, 170, z=0.66, flex=4, head=(4, 20), feet="kneel")
for s_ in "LR": hand("Runner", 1, s_, "on_knee"); hand("Runner", 496, s_, "guard"); hand("Runner", 540, s_, "up"); hand("Runner", 690, s_, "up")
for s_ in "LR":
    for f_ in range(550, 690, 20): hand("Runner", f_, s_, "up")
for s_ in "LR": hand("Runner", 876, s_, "guard")
face("Runner", 1, jaw=0.1, brow=-0.4); face("Runner", 496, jaw=0.7, brow=1.0)

# ---- the runner's flight (B7/B8): a run out of the back and round the west end of the stack, then he dives behind it
RUN_F0, RUN_F1 = 885, 995
run_pts = [RUNNER0, nest(-0.05, -2.1), OPEN_PT, nest(0.10, -7.0), nest(-0.55, -9.6), nest(-0.15, -10.55), HIDE]
run_at, RL = polyline(run_pts)
def run_path(f):
    u = max(0.0, min(1.0, (f - RUN_F0) / (RUN_F1 - RUN_F0)))
    return run_at(RL * (u ** 1.08))
def run_yaw(f):
    a_ = run_path(max(RUN_F0, f - 3)); b_ = run_path(min(RUN_F1, f + 3))
    return yaw_to(a_, b_) if (b_ - a_).length > 1e-3 else yaw_to(run_pts[-2], run_pts[-1])
rr, rct, rhu = PPL["Runner"]
log("RUNNER run length", round(RL, 2), "m/s", round(RL / ((RUN_F1 - RUN_F0) / 60.0), 2))
rhu.walk(run_path, run_yaw, RUN_F0, RUN_F1, stride=1.9, duty=0.38, lift=0.16, bob=0.04, crouch=0.04, lean=12.0, step=2)
RY = run_yaw(RUN_F1 - 1)
HIDE_Y = 215.0                                              # crouched behind the stack, facing NW (toward the dog)
body("Runner", 1003, HIDE, lerp(RY, HIDE_Y, 0.6), z=0.50, flex=42, head=(-20, 0), feet="crouch")
body("Runner", 1018, HIDE, HIDE_Y, z=0.46, flex=24, head=(14, 20), feet="crouch")
body("Runner", 1040, HIDE, HIDE_Y + 6, z=0.47, flex=22, head=(14, 30), feet="crouch")
body("Runner", 1052, HIDE, HIDE_Y, z=0.47, flex=24, head=(12, 10), feet="crouch")
body("Runner", 1063, HIDE, HIDE_Y - 8, z=0.66, flex=30, head=(4, 0), feet="crouch")      # rising, hands still up
WALK_Y0 = yaw_to(walk_at(0.0), walk_at(0.6))
body("Runner", WALK_F0 - 2, HIDE, WALK_Y0, z=None, flex=8, head=(0, -10), feet="stand")
def walk_path(f):
    u = max(0.0, min(1.0, (f - WALK_F0) / (WALK_F1 - WALK_F0)))
    u = u * u * (3 - 2 * u) * 0.25 + u * 0.75                    # a gentle start and stop
    return walk_at(WL * u)
def walk_yaw(f):
    a_ = walk_path(max(WALK_F0, f - 6)); b_ = walk_path(min(WALK_F1, f + 6))
    return yaw_to(a_, b_) if (b_ - a_).length > 1e-3 else WALK_Y0
log("RUNNER walk back length", round(WL, 2), "m/s", round(WL / ((WALK_F1 - WALK_F0) / 60.0), 2))
rhu.walk(walk_path, walk_yaw, WALK_F0, WALK_F1, stride=0.72, duty=0.62, lift=0.08, bob=0.02, crouch=0.04, lean=6.0, step=2)
KY = yaw_to(K, KY_T)
KNEEL2 = {"L": (-0.13, -0.38, 0.04, -55.0), "R": (0.13, -0.40, 0.04, -55.0)}     # both knees on the ground, on his toes
body("Runner", WALK_F1 + 6, K, KY, z=0.80, flex=12, head=(-4, 0), feet="stand")
body("Runner", WALK_F1 + 22, K, KY, z=0.56, flex=10, head=(-4, -10), feet=KNEEL2)
for k_, f_ in enumerate(range(WALK_F1 + 46, TP - 1, 30)):
    body("Runner", f_, K, KY + 5 * math.sin(k_ * 1.3), z=0.56 + 0.015 * (k_ % 2), flex=8 + 8 * (k_ % 2), twist=6 * math.sin(k_ * 0.8),
         head=(-6 + 10 * (k_ % 2), -30 if k_ % 3 == 0 else 6), feet=KNEEL2)
body("Runner", TP - 1, K, KY, z=0.56, flex=8, head=(-2, -8), feet=KNEEL2)
for f in range(RUN_F0, RUN_F1 + 1, 6):
    ph = math.sin((f - RUN_F0) / 30.0 * 2 * math.pi)
    for s_, sg in (("L", 1), ("R", -1)):
        HANDS["Runner"].append((f, s_, "pt_run", {"sw": ph * sg}))
for s_ in "LR":
    HANDS["Runner"] += [(1000, s_, "guard", {}), (1022, s_, "up", {}), (1062, s_, "up", {})]
    HANDS["Runner"] += [(f, s_, "up", {}) for f in range(WALK_F0, WALK_F1 + 1, 8)]
    HANDS["Runner"] += [(WALK_F1 + 6, s_, "up", {}), (WALK_F1 + 22, s_, "up", {}), (TP - 1, s_, "up", {})]
    HANDS["Runner"] += [(f, s_, "up", {}) for f in range(WALK_F1 + 46, TP - 1, 30)]
    HANDS["Runner"] += [(f, s_, "up", {}) for f in (1040, 1052, 1063)]
face("Runner", 885, jaw=0.6, brow=1.0); face("Runner", 1018, jaw=0.9, brow=1.0, squint=0.4); face("Runner", 1062, jaw=0.5, brow=1.0)
face("Runner", WALK_F1 + 14, jaw=0.4, brow=0.8)

# ---- the allies walk out of the nest to receive him (B9)
for nm, a_, via, b_, f0, f1 in (("Ally1", A1S, nest(0.00, -3.10), A1R, 1104, 1196), ("Ally2", A2S, nest(0.35, -3.10), A2R, 1112, 1206)):
    rig, ct, hu = PPL[nm]
    body(nm, ALLY_TP, a_, 0, z=None, flex=2, head=(0, 0))
    body(nm, f0 - 2, a_, yaw_to(a_, via), z=None, flex=2, head=(0, 0))
    at_, Ln = polyline([a_, via, b_])
    pth = lambda f, at_=at_, Ln=Ln, f0=f0, f1=f1: at_(Ln * max(0.0, min(1.0, (f - f0) / (f1 - f0))))
    def yw_(f, pth=pth, f0=f0, f1=f1):
        p0_, p1_ = pth(max(f0, f - 6)), pth(min(f1, f + 6)); return yaw_to(p0_, p1_) if (p1_ - p0_).length > 1e-3 else 0.0
    hu.walk(pth, yw_, f0, f1, stride=0.80, duty=0.6, lift=0.09, bob=0.022, crouch=0.04, lean=5.0, step=2)
    yk = yaw_to(b_, K)
    body(nm, f1 + 12, b_, yk, z=None, flex=4, head=(-6, 0)); body(nm, TP - 1, b_, yk, z=None, flex=4, head=(-8, 0))
    for s_ in "LR":
        HANDS[nm] += [(ALLY_TP, s_, "hang", {}), (f1 + 12, s_, "hang", {}), (TP - 1, s_, "hang", {})]
        HANDS[nm] += [(f, s_, "hang", {}) for f in range(f0 - 2, f1 + 1, 6)]
    face(nm, 1200, jaw=0.15, brow=0.4)

# ================================================================== hands (second pass, reads the evaluated shoulders)
def Wb(rig, b): return rig.matrix_world @ rig.pose.bones[b].head
def palm_key(nm, f, s_, palm, normal, fdir, pole, pose="relaxed", amount=1.0):
    rig = PPL[nm][0]
    place_hand(rig, s_, f, palm, normal, fdir, skin=0.012)
    key_pole(rig, "Pole_elbow." + s_, f, pole)
    apply_pose(rig, s_, pose, f, amount)
def hand_spec(nm, f, s_, kind, kw):
    rig = PPL[nm][0]; sc.frame_set(f)
    yawv = BODY_YAW(nm, f); F_ = fwd(yawv); R_ = right_of(yawv); sx = 1 if s_ == "R" else -1; OUTW = R_ * sx
    sh = Wb(rig, "upperarm01." + s_); hip = Wb(rig, "upperleg01." + s_); ch = Wb(rig, "spine03")
    pole_dn = sh + OUTW * 0.35 - UP * 0.35 - F_ * 0.35
    pt = kw.get("pt")
    if kind == "grip_leash":
        palm_key(nm, f, s_, pt, -UP, F_, sh + OUTW * 0.4 - UP * 0.2 + F_ * 0.1, "wrap_grip")
    elif kind == "on_wall":
        palm_key(nm, f, s_, pt, -UP, F_ + OUTW * 0.3, pole_dn, "relaxed")
    elif kind == "reach":
        palm_key(nm, f, s_, pt, (F_ - UP * 0.5).normalized(), (F_ + UP * 0.3).normalized(), pole_dn, "open_alarm")
    elif kind == "on_gun":
        palm_key(nm, f, s_, pt, -UP, F_, pole_dn, "wrap_grip")
    elif kind == "on_knee":
        kn = Wb(rig, "lowerleg01." + s_)
        palm_key(nm, f, s_, kn + UP * 0.07 + F_ * 0.02, -UP, F_, pole_dn, "relaxed")
    elif kind == "guard":
        palm_key(nm, f, s_, ch + F_ * 0.36 + UP * 0.16 + OUTW * 0.12, F_, (UP + OUTW * 0.2).normalized(), sh + OUTW * 0.4 - UP * 0.4, "open_alarm")
    elif kind == "hang":
        palm_key(nm, f, s_, hip + OUTW * 0.13 - UP * 0.16 + F_ * 0.04, -OUTW, (-UP + F_ * 0.15).normalized(), sh + OUTW * 0.3 - F_ * 0.3, "relaxed")
    elif kind == "up":
        palm_key(nm, f, s_, sh + UP * 0.30 + OUTW * 0.20 + F_ * 0.14, F_, UP, sh + OUTW * 0.55 - UP * 0.15 - F_ * 0.15, "open_alarm")
    elif kind == "salute":
        hd = Wb(rig, "head"); palm_key(nm, f, s_, hd + UP * 0.10 + F_ * 0.13 + OUTW * 0.07, (-UP - F_ * 0.6).normalized(), (-OUTW + UP * 0.25).normalized(), sh + OUTW * 0.5 + F_ * 0.1, "hold_flat_object")
    elif kind == "pt":
        palm_key(nm, f, s_, pt, kw["n"], kw["d"], kw.get("pole", pole_dn), kw.get("pose", "relaxed"))
def BODY_YAW(nm, f):
    if nm == "Runner" and RUN_F0 <= f <= RUN_F1: return run_yaw(f)
    if nm == "Runner" and WALK_F0 <= f <= WALK_F1: return walk_yaw(f)
    lst = sorted(BODY[nm], key=lambda x: x[0]); y = lst[0][1]["yaw"]
    for ff, sp in lst:
        if ff <= f: y = sp["yaw"]
    return y
def run_arm(nm, f, s_, sw):
    rig = PPL[nm][0]; sc.frame_set(f); yawv = run_yaw(f); F_ = fwd(yawv); R_ = right_of(yawv); sx = 1 if s_ == "R" else -1
    sh = Wb(rig, "upperarm01." + s_)
    palm_key(nm, f, s_, sh - UP * 0.42 + F_ * (0.12 + 0.30 * sw) + R_ * sx * 0.12, -R_ * sx, (F_ * 0.8 + UP * 0.2).normalized(),
             sh + R_ * sx * 0.3 - F_ * 0.5, "relaxed", 0.6)
def run_hands_pass():
    for nm, lst in HANDS.items():
        lst.sort(key=lambda x: x[0])
        for f, s_, kind, kw in lst:
            if kind == "pt_run": run_arm(nm, f, s_, kw["sw"])
            else: hand_spec(nm, f, s_, kind, kw)

# ================================================================== B9-B12 dog keys
# B9: trotting at the runner's heel, half a body behind on his left; at the end he stands beside the kneeling man
KL_ = -KR_
DOG_G = K + KL_ * 1.60 + KF_ * 0.05                         # v003: 1.6 m (was 1.15): his head never reads at the man's knees
H_GUARD = head_to(DOG_G, K)
HEEL_LAG = 30
def heel_pos(f):
    p_ = walk_path(f - HEEL_LAG); d_ = walk_path(f - HEEL_LAG + 4) - walk_path(f - HEEL_LAG - 4); d_.z = 0
    l_ = V((-d_.y, d_.x, 0)).normalized() if d_.length > 1e-4 else V((0, 0, 0))
    return p_ + l_ * 1.10
ph_ = 0.0; STRIDE_TROT = 0.95
def heel_dog(f):
    u_in = ss((f - 1112) / 24.0); u_out = ss((f - 1222) / 30.0)
    return DOG_BACK.lerp(heel_pos(f), u_in).lerp(DOG_G, u_out)
prev_ = heel_dog(1109); hd_prev = head_to(DOG_BACK, HIDE)
for f in range(1112, 1272, 3):
    pos = heel_dog(f); u_out = ss((f - 1222) / 30.0)
    step_ = (pos - prev_).to_2d().length; ph_ += step_ / STRIDE_TROT; prev_ = pos.copy()
    d_ = heel_dog(f + 4) - heel_dog(f - 4); d_.z = 0
    hd = math.degrees(math.atan2(d_.x, -d_.y)) if d_.length > 0.03 else hd_prev     # he faces the way he moves
    hd = hlerp(hd, H_GUARD, u_out); hd_prev = hd
    P, bob = walk_pose(ph_, min(0.85, step_ * 60 / 3 / 1.6 + 0.15))
    neck_pose(P, 8, 6, -8, yaw=4 * math.sin(f * 0.2)); ears(P, 0.5); jaw(P, 0.35); tail(P, up=2, wag=5 * math.sin(f * 0.25))
    dk(f, V((pos.x, pos.y, 0.0)) + V((0, 0, bob)), hd, P)
# B10 (1272-1322) "injured": he stands; looks down at the graze on his left foreleg, then up
for f in range(1275, 1330, 3):
    look = max(0.0, math.sin(math.pi * min(1.0, max(0.0, (f - 1272) / 46.0))))
    P = stand_pose(); P[Dog.LEGS["FL"][1]] = 8 * look; P[Dog.LEGS["FL"][3]] = 6 * look
    neck_pose(P, lerp(6, 34, look), lerp(4, 16, look), lerp(-12, 10, look), yaw=-12 * look); ears(P, 0.3 + 0.4 * look); jaw(P, 0.1); tail(P, up=-10 * look)
    dk(f, DOG_G, H_GUARD, P)
# B11 (1330-1518): standing guard beside him, barking until "gone" (1472); then still. The eye push at the end
for f in range(1333, TP, 3):
    bark = max(0.0, math.sin((f - 1333) * 0.42)) if f < 1472 else 0.0
    P = stand_pose(); neck_pose(P, 6 - 6 * bark, 4, -12 - 4 * bark, yaw=6 * math.sin(f * 0.02)); ears(P, 0.2 + 0.3 * bark); jaw(P, 0.9 * bark); tail(P, up=5)
    dk(f, DOG_G, H_GUARD, P, pitch=-2 * bark)
_l = DK[-1]; dk(TP - 1, _l[1], _l[2], dict(_l[5]), pitch=_l[3], roll=_l[4])
# B12: the ceremony. Same standing pose at TP-1 and TP (the eye macro hides the move), then he sits
DOG_CER = CER + V((0, 0.55, 0))
CER_HEAD = 0.0
P_last = DK[-1][5]
dk(TP, DOG_CER, CER_HEAD, dict(P_last), pitch=DK[-1][3])
for f in range(TP + 6, END + 1, 6):
    u = ss((f - CF(2160)) / 40.0)
    P = stand_pose(); Ps = sit_pose()
    for k_ in set(P) | set(Ps):
        a0 = P.get(k_, 0.0); a1 = Ps.get(k_, 0.0)
        a0 = a0[0] if isinstance(a0, tuple) else a0; a1 = a1[0] if isinstance(a1, tuple) else a1
        P[k_] = lerp(a0, a1, u)
    breath = 0.5 + 0.5 * math.sin(f * 0.08)
    neck_pose(P, lerp(-8, -14, u), -4, lerp(-12, -6, u), yaw=6 * math.sin(f * 0.025)); ears(P, 0.0); jaw(P, 0.08 * breath); tail(P, up=-20 * u, wag=10 * math.sin(f * 0.15) * u)
    dk(f, DOG_CER + V((0, 0.18 * u, -0.04 * u)), CER_HEAD, P, pitch=32 * u)

# ---- ceremony people (TP..END): the approved ceremony at 1x, shifted (CF)
H_CER = CER + V((-0.50, 0.40, 0)); YH = 90.0             # kneels at the dog's left side, facing +X
A1_CER, A2_CER = CER + V((0.95, 1.65, 0)), CER + V((1.75, 1.75, 0))
body("Handler", TP, H_CER, YH, z=0.62, flex=18, head=(-6, 0), feet="kneel")
body("Handler", CF(2200), H_CER, YH, z=0.62, flex=22, head=(-10, 0), feet="kneel")
body("Handler", CF(2262), H_CER, YH, z=0.64, flex=26, head=(-12, 0), feet="kneel")
body("Handler", CF(2300), H_CER + V((-0.05, 0, 0)), YH, z=None, flex=6, head=(-4, 0), feet="stand")
body("Handler", CF(2340), H_CER + V((-0.12, 0, 0)), YH - 15, z=None, flex=0, head=(-6, 0), feet="stand")
body("Handler", END, H_CER + V((-0.12, 0, 0)), YH - 15, z=None, flex=0, head=(-8, 0), feet="stand")
for nm, p_ in (("Ally1", A1_CER), ("Ally2", A2_CER)):
    body(nm, TP, p_, 0, z=None, flex=0, head=(0, 0)); body(nm, END, p_, 0, z=None, flex=0, head=(0, 0))
    HANDS[nm] += [(TP, "R", "hang", {}), (TP, "L", "hang", {}), (CF(2205), "R", "hang", {}), (CF(2225), "R", "salute", {}), (END, "R", "salute", {}), (END, "L", "hang", {})]
    face(nm, TP, smile=0.3); face(nm, CF(2230), smile=0.0, brow=0.2)
HANDS["Handler"] += [(160, "R", "hang", {}), (160, "L", "hang", {}), (TP - 1, "R", "hang", {}), (TP - 1, "L", "hang", {})]
HANDS["Handler"] += [(TP, "L", "on_knee", {}), (END, "L", "hang", {}), (CF(2300), "L", "hang", {}),
                     (TP, "R", "medal_hold", {}), (CF(2205), "R", "medal_hold", {}), (CF(2250), "R", "medal_clip", {}), (CF(2262), "R", "medal_clip", {}),
                     (CF(2300), "R", "hang", {}), (CF(2318), "R", "hang", {}), (CF(2340), "R", "salute", {}), (END, "R", "salute", {})]
face("Handler", TP, smile=0.5, jaw=0.1); face("Handler", CF(2340), smile=0.2, brow=0.2)
for nm in PPL:
    blinks(PPL[nm][0], [f for f in range(40 + 37 * len(nm), END, 170 + 7 * len(nm))])

# ================================================================== main keying sequence
def key_dog():
    for f, pos, hdg, pit, rl_, P in sorted(DK, key=lambda x: x[0]):
        DOG.key(f, P); DOG.key_root(f, pos, hdg, pit, rl_)
key_dog()
MB = O["MedalBar"]
def medal_palm(nm, f):
    sc.frame_set(f); return O["Harness_medalpoint"].matrix_world.translation.copy()
def extra_hand(nm, f, s_, kind, kw):
    rig = PPL[nm][0]; sc.frame_set(f)
    if kind in ("medal_hold", "medal_clip"):
        yawv = BODY_YAW(nm, f); F_ = fwd(yawv); R_ = right_of(yawv); sh = Wb(rig, "upperarm01." + s_)
        if kind == "medal_hold":
            p = sh + F_ * 0.32 - UP * 0.30 + R_ * 0.06
        else:
            p = medal_palm(nm, f) + V((0, -0.05, 0.035))
        palm_key(nm, f, s_, p, V((0, 1, 0)) if kind == "medal_clip" else F_, UP if kind == "medal_clip" else F_, sh + R_ * 0.4 - UP * 0.35, "pinch"); return True
    return False
_hs = hand_spec
def hand_spec(nm, f, s_, kind, kw):
    if not extra_hand(nm, f, s_, kind, kw): _hs(nm, f, s_, kind, kw)
run_hands_pass()
for nm, lst in FACE.items():
    for f, kw in sorted(lst, key=lambda x: x[0]):
        key_face(PPL[nm][0], f, **{k_: v for k_, v in kw.items() if k_ in ("smile", "jaw", "brow", "squint")})

# ---- keep-away pass (round 5, director: no dog-to-man contact in frame): the dog's mouth and head stay CLEAR m
# from every person's head, hands, forearms and chest. The root is pushed back along the dog's heading where needed.
CLEAR = 0.42
def person_pts(nm):
    rig = PPL[nm][0]; M = rig.matrix_world; pb = rig.pose.bones; out = [M @ pb["head"].head, M @ pb["spine03"].head, M @ pb["spine01"].head]
    for s_ in "LR":
        out += [M @ pb["lowerleg01." + s_].head, M @ pb["lowerleg01." + s_].head.lerp(pb["foot." + s_].head, 0.5), M @ pb["upperleg01." + s_].head.lerp(pb["lowerleg01." + s_].head, 0.5)]
        out += [M @ pb["lowerarm01." + s_].head, M @ pb["lowerarm02." + s_].tail, M @ pb["wrist." + s_].head, M @ pb["finger3-1." + s_].head]
    return out
def dog_pts():
    return [dog_mouth_world(), DRIG.matrix_world @ DRIG.pose.bones[HEAD].head, DRIG.matrix_world @ DRIG.pose.bones["front_foot.L_20"].tail,
            DRIG.matrix_world @ DRIG.pose.bones["front_foot.R_25"].tail]
def clearance(f):
    sc.frame_set(f); dp = dog_pts(); best = (9.0, None)
    for nm in ("Gunner", "Loader", "Runner", "Ally1", "Ally2"):
        for q in person_pts(nm):
            for p in dp:
                d = (p - q).length - (0.13 if nm == "Gunner" else 0.0)      # the gunner gets a wider berth (seen through the slot)
                if d < best[0]: best = (d, nm)
    return best
pushed = 0
for f in sorted({k[0] for k in DK if LAND_F <= k[0] < TP - 1}):
    for _ in range(3):
        d, nm = clearance(f)
        if d >= CLEAR: break
        Fh = (DROOT.matrix_world.to_3x3().normalized() @ DOG.base_rot.inverted()) @ V((0, -1, 0)); Fh.z = 0; Fh.normalize()
        DROOT.location -= Fh * (CLEAR - d + 0.02); upd(); DROOT.keyframe_insert("location", frame=f); pushed += 1
worst = sorted((clearance(f) + (f,) for f in range(LAND_F, TP - 1)), key=lambda x: x[0])[:5]
log("KEEPAWAY pushes", pushed, "closest dog-person (m, who, frame)", [(round(d, 3), n, f) for d, n, f in worst])

# ================================================================== paw IK: planted feet during the gallop (director note 3)
FEET = {"FL": "front_foot.L_20", "FR": "front_foot.R_25", "HL": "foot.L_38", "HR": "foot.R_42"}
OFFS = {"FL": 0.0, "FR": 0.08, "HL": 0.52, "HR": 0.60}
run_frames = sorted(PHASE_F)
FK = {k: {} for k in FEET}
for f in run_frames:
    sc.frame_set(f)
    for k, b in FEET.items(): FK[k][f] = DRIG.matrix_world @ DRIG.pose.bones[b].tail
sc.frame_set(1)
HFOOT = {k: max(0.03, min(FK[k][f].z for f in run_frames)) for k in FEET}
IKT = {}
for k, b in FEET.items():
    e = bpy.data.objects.new("IK_paw_" + k, None); bpy.data.collections["CHARACTERS"].objects.link(e); e.empty_display_size = 0.05
    c = DRIG.pose.bones[b].constraints.new('IK'); c.target = e; c.chain_count = 4 if k[0] == "F" else 3; c.use_tail = True; c.iterations = 200
    c.influence = 0.0; c.keyframe_insert("influence", frame=1)
    IKT[k] = (e, c)
def stance(k, f):
    if f in AIR: return False
    return math.sin(2 * math.pi * (PHASE_F[f] + OFFS[k])) > 0.7       # ~25 % duty: a gallop's short contact
segs_ = []
for seg in ([f for f in run_frames if f < 600], [f for f in run_frames if f > 600]):
    if seg: segs_.append(seg)
for k in FEET:
    e, c = IKT[k]
    for seg in segs_:
        runs = []; cur = []
        for f in seg:
            if stance(k, f): cur.append(f)
            elif cur: runs.append(cur); cur = []
        if cur: runs.append(cur)
        plant = {}
        for r_ in runs:
            m = r_[len(r_) // 2]; p = FK[k][m].copy(); p.z = HFOOT[k]
            for f in r_: plant[f] = p
        err_at = {}
        for r_ in runs:
            err_at[r_[0]] = plant[r_[0]] - FK[k][r_[0]]; err_at[r_[-1]] = plant[r_[-1]] - FK[k][r_[-1]]
        bounds = sorted(err_at)
        for f in seg:
            if f in plant: tgt = plant[f]
            else:
                prev = [b for b in bounds if b < f]; nxt = [b for b in bounds if b > f]
                if prev and nxt:
                    a_, b_ = prev[-1], nxt[0]; u = (f - a_) / (b_ - a_)
                    tgt = FK[k][f] + err_at[a_].lerp(err_at[b_], ss(u))
                elif prev: tgt = FK[k][f] + err_at[prev[-1]] * max(0, 1 - (f - prev[-1]) / 12)
                elif nxt: tgt = FK[k][f] + err_at[nxt[0]] * max(0, 1 - (nxt[0] - f) / 12)
                else: tgt = FK[k][f]
                tgt.z = max(tgt.z, HFOOT[k])
            e.location = tgt; e.keyframe_insert("location", frame=f)
        c.influence = 0.0; c.keyframe_insert("influence", frame=seg[0] - 1)
        c.influence = 1.0; c.keyframe_insert("influence", frame=seg[0] + 4)
        c.keyframe_insert("influence", frame=seg[-1] - 4)
        c.influence = 0.0; c.keyframe_insert("influence", frame=seg[-1] + 1)
    set_interp(c.id_data, 'LINEAR', 'constraints')
log("PAW IK frames", len(run_frames), "foot heights", {k: round(v, 3) for k, v in HFOOT.items()})

# ---- teleport keys (TP-1 / TP, and the allies at 989/990): flat handles, constant across the jump
def flat_around(obj, frames):
    ad = obj.animation_data
    if not ad or not ad.action: return
    for fc in iter_fcurves(ad.action):
        for kp in fc.keyframe_points:
            if int(round(kp.co.x)) in frames:
                kp.interpolation = 'CONSTANT' if int(round(kp.co.x)) == frames[0] else 'BEZIER'
                kp.handle_left_type = kp.handle_right_type = 'FREE'
                kp.handle_left.y = kp.handle_right.y = kp.co.y
        fc.update()
sc.frame_set(TP - 1)
for pb in DRIG.pose.bones:
    if pb.name != "Root_46": pb.keyframe_insert("rotation_quaternion", frame=TP - 1, group=pb.name)
DROOT.keyframe_insert("location", frame=TP - 1); DROOT.keyframe_insert("rotation_quaternion", frame=TP - 1)
flat_around(DROOT, (TP - 1, TP)); flat_around(DRIG, (TP - 1, TP))
for nm in PPL:
    rig = PPL[nm][0]; sc.frame_set(TP - 1)
    for pb in rig.pose.bones:
        if pb.name.startswith(("IK_", "Pole_", "root")):
            pb.keyframe_insert("location", frame=TP - 1, group=pb.name); pb.keyframe_insert("rotation_quaternion", frame=TP - 1, group=pb.name)
    flat_around(rig, (TP - 1, TP))
for nm in ("Ally1", "Ally2"):
    rig = PPL[nm][0]; sc.frame_set(ALLY_TP - 1)
    for pb in rig.pose.bones:
        if pb.name.startswith(("IK_", "Pole_", "root")):
            pb.keyframe_insert("location", frame=ALLY_TP - 1, group=pb.name); pb.keyframe_insert("rotation_quaternion", frame=ALLY_TP - 1, group=pb.name)
    flat_around(rig, (ALLY_TP - 1, ALLY_TP))
for o in (DROOT, DRIG): quat_continuity(o)

# ---- the medal bar: hidden until the ceremony, in the handler's right hand, clipped to the harness at CLIP_F
CLIP_F = CF(2262)
HR_ = PPL["Handler"][0]
sc.frame_set(TP)
th = HR_.matrix_world @ HR_.pose.bones["finger1-3.R"].tail; ix = HR_.matrix_world @ HR_.pose.bones["finger2-3.R"].tail
grip_pt = th.lerp(ix, 0.5)
MB.rotation_mode = 'QUATERNION'
def wristM(f): sc.frame_set(f); return HR_.matrix_world @ HR_.pose.bones["wrist.R"].matrix
def boneM(f): sc.frame_set(f); return DRIG.matrix_world @ DRIG.pose.bones["spine.008_31"].matrix
RMED = Matrix.Rotation(math.radians(CER_HEAD), 4, 'Z')
M0 = Matrix.Translation(grip_pt + V((0, 0, -0.01))) @ RMED
OFF_P = wristM(TP).inverted() @ (grip_pt + V((0, 0, -0.01)))
def harness_pt(f):
    sc.frame_set(f); return O["Harness_medalpoint"].matrix_world.translation + V((0, -0.012, -0.005))
for f in range(TP, CLIP_F):
    p_ = wristM(f) @ OFF_P
    u = ss((f - (CLIP_F - 18)) / 18.0)
    if u > 0: p_ = p_.lerp(harness_pt(f), u)
    key_basis(MB, f, Matrix.Translation(p_) @ RMED)
Mc = Matrix.Translation(harness_pt(CLIP_F - 1)) @ RMED
OFF_D = boneM(CLIP_F - 1).inverted() @ Mc
for f in range(CLIP_F, END + 1):
    key_basis(MB, f, boneM(f) @ OFF_D)
key_basis(MB, 1, M0); key_basis(MB, TP - 1, M0)
set_interp(MB, 'LINEAR')
vis(MB, 1, False); vis(MB, TP, True)
for c in MB.children: vis(c, 1, False); vis(c, TP, True)
sc.frame_set(CLIP_F)
log("MEDAL at clip", tuple(round(x, 3) for x in MB.matrix_world.translation), "harness pt",
    tuple(round(x, 3) for x in O["Harness_medalpoint"].matrix_world.translation))

# ================================================================== the leash: fist -> harness ring; snaps at "broke" (f30)
NP = 12
cu = bpy.data.curves.new("Leash", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.009; cu.bevel_resolution = 2
sp_ = cu.splines.new('POLY'); sp_.points.add(NP - 1)
LEASH = bpy.data.objects.new("Leash", cu); bpy.data.collections["CHARACTERS"].objects.link(LEASH)
cu.materials.append(bpy.data.materials["M_Leather"])
def fist_pt(f):
    sc.frame_set(f); r = PPL["Handler"][0]
    return (r.matrix_world @ r.pose.bones["finger3-1.R"].head).lerp(r.matrix_world @ r.pose.bones["finger1-2.R"].head, 0.5)
def ring_pt(f):
    sc.frame_set(f); return O["Harness_ring"].matrix_world.translation.copy()
END_FREE = None
for f in range(1, 160):
    a_ = fist_pt(f)
    if f <= SNAP:
        b_ = ring_pt(f); pts_ = [a_.lerp(b_, i / (NP - 1)) - UP * 0.025 * math.sin(math.pi * i / (NP - 1)) for i in range(NP)]
        END_FREE = b_
    else:
        u = ss((f - SNAP) / 14.0); w = ss((f - SNAP - 8) / 30.0)
        L_ = (END_FREE - fist_pt(SNAP)).length
        pts_ = []
        for i in range(NP):
            t = i / (NP - 1)
            straight = a_.lerp(END_FREE, t)
            whip = a_ + (END_FREE - a_) * t * (1 - 0.8 * u) + UP * 0.35 * math.sin(math.pi * t) * u * (1 - w)
            hang_ = a_ + V((0, -0.08 * min(t * 4, 1), 0)) - UP * min(L_ * t, a_.z - 0.02) + V((0, -0.02, 0)) * t
            pts_.append(straight.lerp(whip, u).lerp(hang_, w))
    for i, p in enumerate(pts_):
        sp_.points[i].co = (p.x, p.y, max(0.01, p.z), 1); sp_.points[i].keyframe_insert("co", frame=f)
vis(LEASH, 1, True); vis(LEASH, 160, False)      # the camera has left the parapet by then

# ================================================================== gun fire, tracers, muzzle flash, dirt bursts, dust
FX = bpy.data.collections["FX"]
MUZ = O["MG_muzzle"].location.copy()
FLASH = bpy.data.objects.new("MuzzleFlash", bpy.data.meshes["FlashMesh"]); FX.objects.link(FLASH)
FLASH.location = MUZ + V((0, 0.12, 0)); FLASH.rotation_euler = (0, 0, math.pi)
FIRE0, FIRE1 = 1, 486                      # firing until the dog lands in the nest
for f in range(FIRE0, FIRE1 + 1, 3):
    on = ((f // 3) % 2 == 0)
    FLASH.scale = (1, 1, 1) if on else (0.0, 0.0, 0.0)
    FLASH.rotation_euler.y = random.uniform(0, 6.28); FLASH.keyframe_insert("scale", frame=f); FLASH.keyframe_insert("rotation_euler", frame=f)
FLASH.scale = (0, 0, 0); FLASH.keyframe_insert("scale", frame=FIRE1 + 1)
set_interp(FLASH, 'CONSTANT')
TR_MESH = bpy.data.meshes["TracerMesh"]
NTR = 0
def tracer(f0, a_, b_, speed=1.6):
    global NTR
    o = bpy.data.objects.new("Tracer_%03d" % NTR, TR_MESH); FX.objects.link(o); NTR += 1
    d = (b_ - a_); n = max(2, int(d.length / speed))
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Y', 'Z')
    o.location = a_; o.keyframe_insert("location", frame=f0)
    o.location = b_; o.keyframe_insert("location", frame=f0 + n)
    set_interp(o, 'LINEAR')
    vis(o, -100, False); vis(o, f0, True); vis(o, f0 + n + 1, False)
for f0 in range(-60, FIRE1 - 6, 4):
    tgt = V((random.uniform(-4, 4), random.uniform(3, 9), random.uniform(1.0, 2.6)))
    tracer(f0, MUZ + V((0, 0.2, 0)), tgt)
CHUNK = bpy.data.meshes["ChunkMesh"]; PUFF = sorted({o.data for o in O if o.name.startswith("SmokeCol_")}, key=lambda m: m.name)
M_DUST = bpy.data.materials.get("M_Dust")
if M_DUST is None:
    M_DUST = bpy.data.materials["M_Smoke"].copy(); M_DUST.name = "M_Dust"
    M_DUST.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.62, 0.42, 0.22, 1)
NB = 0
BURSTS = []                                # (frame, kind) for the SFX script
def burst(f0, p, n=9, h=1.6, puff=0.6, kind="bullet"):
    """a bullet / boot / landing dirt burst at ground point p: chunks on ballistic arcs + one dust puff"""
    global NB
    NB += 1; BURSTS.append((int(f0), kind))
    for i in range(n):
        o = bpy.data.objects.new("Chunk_%d_%d" % (NB, i), CHUNK); FX.objects.link(o)
        v = V((random.uniform(-1, 1), random.uniform(-1, 1), 0)).normalized() * random.uniform(0.6, 1.6) + UP * random.uniform(2.5, 4.5) * h / 1.6
        T = 2 * v.z / 9.81; nf = max(6, int(T * 60))
        for j in range(0, nf + 1, 2):
            t = j / 60.0; q = p + V((v.x * t, v.y * t, v.z * t - 4.9 * t * t)); q.z = max(0.02, q.z)
            o.location = q; o.keyframe_insert("location", frame=f0 + j)
        s_ = random.uniform(0.6, 1.4); o.scale = (s_, s_, s_)
        vis(o, -100, False); vis(o, f0, True); vis(o, f0 + nf + 2, False)
    if puff:
        o = bpy.data.objects.new("Dust_%d" % NB, random.choice(PUFF)); FX.objects.link(o)
        o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = M_DUST
        o.location = p + UP * 0.1; o.scale = (0.05, 0.05, 0.05); o.keyframe_insert("location", frame=f0); o.keyframe_insert("scale", frame=f0)
        o.location = p + UP * (0.35 * puff + 0.2); o.scale = V((1, 1, 0.8)) * puff; o.keyframe_insert("location", frame=f0 + 30); o.keyframe_insert("scale", frame=f0 + 30)
        o.scale = V((1.2, 1.2, 0.9)) * puff * 0.2; o.keyframe_insert("scale", frame=f0 + 70)
        vis(o, -100, False); vis(o, f0, True); vis(o, f0 + 70, False)
for f0 in (2, 14, 30, 44, 70, 95, 120):
    burst(f0, V((-random.uniform(1.2, 3.5), random.uniform(-3.0, -0.8), 0)), puff=0.35)
def dog_root_at(f):
    fcs = {fc.array_index: fc for fc in iter_fcurves(DROOT.animation_data.action) if fc.data_path == "location"}
    return V([fcs[i].evaluate(f) for i in range(3)])
for f0 in range(130, 424, 18):
    if 296 < f0 < 372: continue                     # the camera is at the slot here
    dp = dog_root_at(f0 + 8)
    burst(f0, V((dp.x - random.uniform(1.0, 2.2), dp.y - random.uniform(1.5, 3.0), 0)))
burst(TAKEOFF_F + 2, V((TAKEOFF.x, TAKEOFF.y + 0.2, 0)), n=6, h=1.0, puff=0.4, kind="takeoff")
burst(LAND_F, V((LAND.x, LAND.y, 0)), n=6, h=0.6, puff=0.0, kind="land")       # chunks only: no cloud over the dog
RIM_PT = TAKEOFF.lerp(LAND, 0.36); RIM_PT.z = 1.22
burst(TAKEOFF_F + 18, RIM_PT, n=14, h=0.7, puff=0.5, kind="rim")                    # B4: sand sprays off the bag rim
burst(SPR1, V((LUNGE1.x, LUNGE1.y, 0)), n=5, h=0.5, puff=0.3, kind="spring")       # B5: he lands on the gun spot
burst(1000, HIDE + V((0.1, 0.1, 0)), n=6, h=0.5, puff=0.4, kind="dive")              # B8: the runner dives behind the stack
burst(CH1 - 4, DOG_STOP + V((0.2, 0, 0)), n=5, h=0.35, puff=0.3, kind="skid")       # the dog skids up to him
log("FX tracers", NTR, "bursts", NB)
for o in [o for o in O if o.name.startswith("SmokeCol_")]:
    p0 = o.location.copy(); s0 = o.scale.copy()
    o.keyframe_insert("location", frame=1); o.keyframe_insert("scale", frame=1)
    o.location = p0 + V((1.2, 0.4, 1.5)); o.scale = s0 * 1.25; o.keyframe_insert("location", frame=END); o.keyframe_insert("scale", frame=END)
    set_interp(o, 'LINEAR')
gz = O["Dog_graze"]; vis(gz, 1, False); vis(gz, 700, True); vis(gz, TP, False)      # the graze: from the fight to B11
bdg = O["Dog_bandage"]; vis(bdg, 1, False); vis(bdg, TP, True)   # v003: the plain dressing only "afterward" (the ceremony)

# ================================================================== the ONE camera
CACHE = {}
RR = PPL["Runner"][0]; GR = PPL["Gunner"][0]
for f in range(1, END + 1):
    sc.frame_set(f)
    hb = DRIG.pose.bones[HEAD]
    Mr = DROOT.matrix_world.to_3x3().normalized() @ DOG.base_rot.inverted()
    hdg_fwd = (Mr @ V((0, -1, 0))); hdg_fwd.z = 0; hdg_fwd.normalize()
    CACHE[f] = dict(DOG=DROOT.matrix_world.translation.copy(), HEAD=DRIG.matrix_world @ hb.head, EYE=DRIG.matrix_world @ DRIG.pose.bones["Eye_L_13"].head,
                    FWD=hdg_fwd, CHEST=O["Harness_medalpoint"].matrix_world.translation.copy(),
                    RUN=RR.matrix_world @ RR.pose.bones["head"].head, RUNP=RR.matrix_world @ RR.pose.bones["root"].head,
                    LEG=DRIG.matrix_world @ DRIG.pose.bones["front_shin.L_21"].head,
                    GUN=GR.matrix_world @ GR.pose.bones["head"].head)
    CACHE[f]["DR"] = (CACHE[f]["DOG"] + UP * 0.45).lerp(CACHE[f]["RUNP"] + UP * 0.25, 0.5)
    CACHE[f]["MIDK"] = CACHE[f]["HEAD"].lerp(CACHE[f]["RUN"], 0.5)
    CACHE[f]["GD"] = CACHE[f]["GUN"].lerp(CACHE[f]["HEAD"], 0.35)
log("camera cache done")
def anc(name, f):
    if name == "W": return V((0, 0, 0))
    return CACHE[max(1, min(END, f))][name]
def local(f, v):
    """dog-local offset: x = dog's left, y = forward, z = up"""
    F_ = CACHE[f]["FWD"]; L_ = V((-F_.y, F_.x, 0))
    return L_ * v[0] + F_ * v[1] + UP * v[2]
def W_(v): return tuple(v)
SH = [  # frame, anchor, pos offset, target anchor, target offset, lens   (offsets world unless anchor ends with "L")
    (1,    "W", (1.75, -3.35, 0.55), "W", (0.10, -0.95, 0.80), 26),        # 3/4: dog lunging, the leash, the handler's face
    (24,   "W", (1.55, -3.05, 0.50), "W", (0.10, -0.85, 0.82), 28),
    (50,   "DOG", (1.7, -1.8, 0.42), "DOG", (0.0, -0.3, 0.45), 26),
    (82,   "DOGL", (1.6, 0.2, 0.32), "DOGL", (0.0, 0.4, 0.45), 26),
    (147,  "DOGL", (1.45, -0.3, 0.30), "DOGL", (0.0, 0.5, 0.45), 26),
    (205,  "DOGL", (1.25, 1.4, 0.34), "DOGL", (0.0, 0.2, 0.50), 26),
    (251,  "DOGL", (0.85, 2.1, 0.45), "DOGL", (0.0, 0.0, 0.55), 26),
    # v003 B2-B4: no slot push (plank/sandbag lens blockers, empty whip). A slow orbit round the running dog from his
    # front-left to behind him, the firing nest ahead over his shoulder, then ahead of him on the east side for the leap.
    (290,  "DOGL", (1.70, -0.40, 1.10), "DOGL", (0.0, 0.40, 0.45), 28),
    (326,  "DOGL", (0.90, -2.80, 1.60), "DOGL", (0.0, 2.50, 0.25), 32),    # B3: behind him, the nest firing ahead (aim stays on him)
    (350,  "DOGL", (0.90, -2.80, 1.55), "DOGL", (0.0, 3.20, 0.25), 34),
    (372,  "DOGL", (1.85, -1.30, 1.60), "DOG", (0.0, 0.0, 0.5), 32),       # round his left (east) side (v003: smaller swing, less smear)
    (396,  "W", (3.60, -56.30, 1.70), "DOG", (0.0, 0.0, 0.5), 30),         # ahead of him, outside the east wall
    (418,  "W", (3.30, -61.4, 1.95), "DOG", (0.0, 0.0, 0.5), 40),         # out over the east wall for the leap profile
    (440,  "W", (4.20, -61.3, 1.00), "HEAD", (0.0, 0.0, 0.0), 24),
    (474,  "W", (4.00, -61.6, 1.15), "HEAD", (0.0, 0.0, 0.0), 24),
    (483,  "W", W_(nest(3.00, 1.50, 2.30)), "DOG", (0.0, 0.0, 0.40), 26),   # v003: rise early so the landing dog sits below the gunner on screen
    # v003 B5: high over the north-east wall looking down into the nest (no low pass along the bags, no lintel in frame)
    (494,  "W", W_(nest(2.20, 2.60, 2.50)), "DOG", (0.0, 0.0, 0.40), 28),
    (520,  "W", W_(nest(1.90, 2.65, 2.45)), "GD", (0.0, 0.0, -0.10), 30),
    (580,  "W", W_(nest(1.30, 2.80, 2.35)), "GD", (0.0, 0.0, -0.10), 33),
    (640,  "W", W_(nest(0.70, 2.85, 2.30)), "GD", (0.0, 0.0, -0.10), 36),     # slow push and drift west: both faces
    (688,  "W", W_(nest(0.60, 2.70, 2.45)), "W", (-0.45, -61.30, 0.90), 30),
    (712,  "W", (0.30, -58.90, 2.70), "W", (-0.50, -61.60, 0.90), 24),     # B6: up over the lintel, never through the slot
    (742,  "W", W_(nest(1.30, 0.60, 1.85)), "W", (-0.45, -61.05, 0.95), 22),
    (790,  "W", W_(nest(1.45, -0.80, 1.15)), "W", (-0.45, -61.05, 0.95), 22),
    (840,  "W", W_(nest(1.60, -0.30, 1.55)), "W", (-0.65, -60.95, 1.10), 22),
    (880,  "W", W_(nest(1.90, -0.60, 2.30)), "RUN", (0.0, 0.0, -0.15), 34),   # his face as he bolts (upper body)   # B7: he bolts out of the back
    (925,  "W", W_(nest(0.90, -1.40, 2.40)), "RUN", (0.0, 0.0, -0.3), 30),   # B8: wide from behind and above
    (962,  "W", W_(nest(0.60, -3.60, 2.20)), "RUN", (0.0, 0.0, -0.4), 24),
    (992,  "W", W_(nest(0.40, -5.40, 1.85)), "W", W_(nest(0.30, -10.0, 0.6)), 26),   # he dives out of sight behind the stack
    (1014, "W", W_(nest(-1.40, -7.40, 2.10)), "RUN", (0.0, 0.0, -0.2), 26),
    (1042, "W", W_(nest(-1.80, -9.60, 1.50)), "DR", (0.0, 0.0, 0.25), 25),  # round the west end: his surrendering face, the dog guarding
    (1064, "W", W_(nest(-1.70, -9.80, 1.50)), "DR", (0.0, 0.0, 0.25), 25),
    (1084, "W", W_(nest(-2.40, -11.0, 2.90)), "DR", (0.0, 0.0, 0.0), 26),   # back off to the south-west as he gets up
    (1124, "W", W_(nest(0.00, -12.6, 3.40)), "DR", (0.0, 0.0, 0.0), 24),   # B9: wide from behind and above, the walk back
    (1152, "W", W_(nest(-0.60, -11.8, 3.50)), "DR", (0.0, 0.0, 0.0), 24),
    (1206, "W", W_(nest(-0.50, -9.9, 3.20)), "DR", (0.0, 0.0, 0.0), 24),
    (1218, "W", W_(nest(-0.60, -9.9, 3.10)), "DR", (0.0, 0.0, 0.0), 24),
    (1244, "W", W_(K + KL_ * 1.71 - KF_ * 1.97 + UP * 4.68), "W", W_(K + KL_ * 0.80 + UP * 0.50), 22),   # v003: crane up and over the dog's side
    (1264, "W", W_(K + KL_ * 2.10 + UP * 5.20), "W", W_(K + KL_ * 0.80 + UP * 0.50), 22),                # (high: the dog and the kneeling man stay apart
    (1284, "W", W_(K + KL_ * 1.71 + KF_ * 1.97 + UP * 3.90), "W", W_(K + KL_ * 0.80 + UP * 0.55), 22),   #  on screen; slow: <5 deg/frame), down to B10
    (1306, "DOGL", (2.30, 1.30, 0.85), "W", W_(K + KL_ * 0.80 + UP * 0.80), 22),
    (1336, "W", W_(K + KF_ * 3.20 + KL_ * 0.75 + UP * 1.15), "MIDK", (0.0, 0.0, -0.20), 26),   # B11: steady push, both faces
    (1440, "W", W_(K + KF_ * 2.40 + KL_ * 1.55 + UP * 1.00), "MIDK", W_(KL_ * 0.30 + V((0.0, 0.0, -0.10))), 30),
    (1470, "DOGL", (1.10, -0.10, 0.40), "HEAD", (0.0, 0.0, 0.0), 36),     # round to the dog's left side, away from him
    (1490, "EYEL", (0.42, 0.08, 0.05), "EYE", (0.0, 0.0, 0.0), 40),
    (1518, "EYEL", (0.17, 0.08, 0.02), "EYE", (0.0, 0.0, 0.0), 45),
    (1519, "EYEL", (0.17, 0.08, 0.02), "EYE", (0.0, 0.0, 0.0), 45),
    (CF(2168), "EYEL", (0.80, 0.85, 0.25), "EYE", (-0.1, 0.0, -0.05), 36),
    (CF(2215), "W", tuple(CER + V((0.75, -2.9, 1.05))), "W", tuple(CER + V((0.3, 0.9, 1.15))), 26),
    (CF(2252), "CHEST", (0.30, -0.70, 0.18), "CHEST", (0.0, 0.0, 0.0), 35),
    (CF(2300), "W", tuple(CER + V((0.60, -2.6, 1.00))), "W", tuple(CER + V((0.4, 0.6, 1.15))), 26),
    (CF(2380), "W", tuple(CER + V((0.35, -1.75, 0.95))), "HEAD", (0.0, 0.0, 0.05), 30),
    (END,  "W", tuple(CER + V((0.30, -2.30, 1.05))), "W", tuple(CER + V((0.10, 0.80, 1.35))), 28),   # banner in full at the end
]
def eval_key(k, f):
    _, an, po, ta, to, lens = k
    p = anc(an[:-1], f) + local(f, po) if an.endswith("L") else anc(an, f) + V(po)
    t = anc(ta[:-1], f) + local(f, to) if ta.endswith("L") else anc(ta, f) + V(to)
    return p, t
CAM = bpy.data.objects.new("CAM_Film", bpy.data.cameras.new("CAM_Film")); sc.collection.objects.link(CAM); sc.camera = CAM
TGT = bpy.data.objects.new("CAM_Target", None); sc.collection.objects.link(TGT)
c_ = CAM.constraints.new('TRACK_TO'); c_.target = TGT; c_.track_axis = 'TRACK_NEGATIVE_Z'; c_.up_axis = 'UP_Y'
CAM.data.dof.use_dof = True; CAM.data.dof.focus_object = TGT; CAM.data.dof.aperture_fstop = 8.0
CAM.data.clip_start = 0.02; CAM.data.clip_end = 900
FILL = bpy.data.objects.new("CAM_Fill", bpy.data.lights.new("CAM_Fill", 'AREA')); sc.collection.objects.link(FILL)
FILL.data.size = 1.2; FILL.data.energy = 35.0; FILL.data.color = (1.0, 0.86, 0.72)
FILL.parent = CAM; FILL.location = (0.35, 0.30, 0.15)
FILL.data.use_shadow = True
try: FILL.visible_camera = False
except Exception: pass
lens_f = pchip([(k[0], float(k[5])) for k in SH])
# QUALITY BAR / director note 1: shallow depth of field on the close-ups (B5, B10, B11, the medal); f/8 on the wides
fstop_f = pchip([(1, 8.0), (500, 8.0), (516, 5.6), (686, 5.6), (712, 8.0), (1238, 8.0), (1292, 3.5), (1308, 3.5), (1336, 4.0), (1440, 4.0), (1470, 4.0),
                 (1486, 11.0), (CF(2190), 11.0), (CF(2215), 8.0), (CF(2232), 2.8), (CF(2275), 2.8), (CF(2295), 8.0), (CF(2380), 8.0),
                 (END - 12, 5.6), (END, 5.6)])
segs = [[]]
for k in SH:
    if k[0] == TP: segs.append([])
    segs[-1].append(k)
for f in range(1, END + 1):
    seg = segs[0] if f < TP else segs[1]
    pk = [(k[0], eval_key(k, f)[0]) for k in seg]; tk = [(k[0], eval_key(k, f)[1]) for k in seg]
    CAM.location = catmull(pk)(f); TGT.location = catmull(tk)(f)
    CAM.keyframe_insert("location", frame=f); TGT.keyframe_insert("location", frame=f)
    CAM.data.lens = lens_f(f); CAM.data.keyframe_insert("lens", frame=f)
    CAM.data.dof.aperture_fstop = fstop_f(f); CAM.data.keyframe_insert("dof.aperture_fstop", frame=f)
for o_ in (CAM, TGT):
    for fc in iter_fcurves(o_.animation_data.action):
        for kp in fc.keyframe_points:
            if int(round(kp.co.x)) == TP - 1: kp.interpolation = 'CONSTANT'
sc.render.motion_blur_position = 'START'
log("camera keyed")
import json
json.dump({"bursts": BURSTS, "snap": SNAP, "takeoff": TAKEOFF_F, "land": LAND_F, "spring": [SPR0, SPR1], "run": [RUN_F0, RUN_F1],
           "chase": [CH0, CH1], "walk": [WALK_F0, WALK_F1], "allies": [1104, 1206], "tp": TP, "clip": CLIP_F, "end": END,
           "salute_allies": CF(2225), "salute_handler": CF(2340)}, open(os.path.splitext(OUT)[0] + "_events.json", "w"))

# ================================================================== scene, VO, save
sc.frame_start, sc.frame_end = 1, END
# v003 render budget: the eye macro (dense fur filling the frame) measured 123 s at 18 spp; 12 spp there only
for f_, n_ in ((1, 18), (356, 18), (360, 14), (720, 14), (724, 18), (1476, 18), (1480, 12), (1528, 12), (1532, 18)):   # v003: 14 spp B4-B5, 12 the eye macro (<=120 s/frame)
    sc.cycles.samples = n_; sc.cycles.keyframe_insert("samples", frame=f_)
for fc in iter_fcurves(sc.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

sc.render.filepath = "//render/WarDogCharge_v003_####"
if VO and os.path.exists(VO):
    if not sc.sequence_editor: sc.sequence_editor_create()
    st = sc.sequence_editor.strips.new_sound("VO", VO, 1, 1) if hasattr(sc.sequence_editor, "strips") else sc.sequence_editor.sequences.new_sound("VO", VO, 1, 1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("ANIMATE_DONE", OUT)
