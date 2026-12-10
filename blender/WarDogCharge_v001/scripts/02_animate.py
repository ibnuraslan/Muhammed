"""WarDogCharge v001 stage B: the dog, the six soldiers, the leash, the gun FX, the dirt bursts and the ONE camera.
blender -b A.blend --python 02_animate.py -- <out.blend> [vo.mp3]
Every beat is keyed in its own frame block (layout.BEATS) at 1x; nothing is time-stretched."""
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
TP = 2144                         # the eye match move: location change to the ceremony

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
    # ears back: tip rotates backward (negative pitch) and out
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

def merge(*ds):
    out = {}
    for d in ds: out.update(d)
    return out

def sit_pose():
    """sitting: hind legs folded under (root pitched nose-up 32 deg, lowered); front legs vertical"""
    P = stand_pose()
    for s, (th, sh, ft, to) in (("L", (70, -110, 70, -25)), ("R", (70, -110, 70, -25))):
        ch = Dog.LEGS["H" + s]; P[ch[0]] = th; P[ch[1]] = sh; P[ch[2]] = ft; P[ch[3]] = to
    for s in "LR":
        ch = Dog.LEGS["F" + s]; P[ch[1]] = -32; P[ch[2]] = 0; P[ch[3]] = 0; P[ch[4]] = 0
    tail(P, up=-25)
    return P

# ---- the dog timeline: a list of (frame, root pos, heading, pitch_up, roll, pose dict) built beat by beat
DK = []
def dk(f, pos, heading, pose, pitch=0.0, roll=0.0):
    DK.append((int(f), V(pos), heading, pitch, roll, pose))

# B1 (1-69): straining on the leash in front of our parapet, scrabbling; f69 the clip snaps, he bursts away
STRAIN = V((0.05, -1.45, 0.0))
for f in range(1, 72, 2):
    p = (f / 16.0) % 1.0
    P, bob, pit = gallop_pose(p, 0.7)
    surge = math.sin(f * 0.33)
    neck_pose(P, n1=22, n2=14, head=-22 + 8 * surge); ears(P, 0.6); jaw(P, 0.3 + 0.6 * max(0, math.sin(f * 0.55))); tail(P, up=12, wag=0)
    dk(f, STRAIN + V((0.0, -0.06 - 0.07 * surge, 0.03 + bob * 0.6)), 6 * math.sin(f * 0.21), P, pitch=-14 + pit + 6 * surge)
# B1-B3 (69-690): the charge. Arc length profile with an acceleration ramp; weave in x; leap the wire coil
TAKEOFF_F, LAND_F = 690, 748
TAKEOFF = nest(1.30, 3.45); LAND = nest(1.05, -0.45)
def path_xy(u):           # u 0..1 along the run (y from STRAIN to TAKEOFF)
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
F0R, F1R = 69, TAKEOFF_F
ramp = 34
wsum = sum(ss((f - F0R) / ramp) for f in range(F0R, F1R))
VMAX = LEN / wsum
log("dog run length", round(LEN, 2), "vmax m/s", round(VMAX * 60, 2))
s = 0.0; phase = 0.0; S_AT = {}
PHASE_F = {}; AIR = set()
WIRE_Y = 9999.0                 # no coil on the dog's line (the camera would pass through it)
for f in range(F0R, F1R + 1):
    S_AT[f] = s
    s += VMAX * ss((f - F0R) / ramp)
for f in range(F0R + 1, F1R + 1, 1):
    pos, dirv = at_s(S_AT[f]); spd = (S_AT[f] - S_AT[f - 1]) * 60.0
    phase += (S_AT[f] - S_AT[f - 1]) / 1.75
    PHASE_F[f] = phase
    if abs(at_s(S_AT[f])[0].y - WIRE_Y) < 1.6: AIR.add(f)
    if f % 2 and f != F1R: continue
    amp = min(1.0, 0.45 + spd / 8.0)
    P, bob, pit = gallop_pose(phase % 1.0, amp)
    hd = math.degrees(math.atan2(dirv.x, -dirv.y))
    neck_pose(P, n1=12, n2=10, head=-18 + 4 * math.sin(2 * math.pi * phase)); ears(P, 0.85); jaw(P, 0.25); tail(P, up=-5, wag=4 * math.sin(2 * math.pi * phase))
    z = 0.03 + bob
    dyw = pos.y - WIRE_Y                    # the wire-coil hop: a 0.55 m arc over 2 m
    if abs(dyw) < 1.2:
        u = (dyw + 1.2) / 2.4; z += 0.6 * math.sin(math.pi * u)
        for leg in ("FL", "FR"): P[Dog.LEGS[leg][1]] = 35; P[Dog.LEGS[leg][2]] = -50
        for leg in ("HL", "HR"): P[Dog.LEGS[leg][0]] = -35; P[Dog.LEGS[leg][1]] = -5
        pit = 14 * math.cos(math.pi * u)
    dk(f, V((pos.x, pos.y, z)), hd, P, pitch=pit)
# B4 (690-748): the leap over the nest wall, slow motion (apex root z 1.45)
for f in range(TAKEOFF_F, LAND_F + 1, 2):
    u = (f - TAKEOFF_F) / (LAND_F - TAKEOFF_F)
    pos = TAKEOFF.lerp(LAND, u); pos.z = 0.03 + 1.45 * math.sin(math.pi * u) - 0.25 * u
    P = stand_pose()
    for leg in ("FL", "FR"):
        ch = Dog.LEGS[leg]; P[ch[1]] = lerp(55, 20, u); P[ch[2]] = lerp(-70, 0, ss(u * 1.4)); P[ch[3]] = lerp(40, 0, u)
    for leg in ("HL", "HR"):
        ch = Dog.LEGS[leg]; P[ch[0]] = lerp(-45, 30, ss(u)); P[ch[1]] = lerp(-5, -40, u)
    neck_pose(P, n1=lerp(-5, 15, u), n2=0, head=lerp(-10, -20, u)); ears(P, 1.0); jaw(P, 0.55); tail(P, up=lerp(-15, 15, u))
    hd = math.degrees(math.atan2((LAND - TAKEOFF).x, -(LAND - TAKEOFF).y))
    dk(f, pos, hd, P, pitch=lerp(22, -26, ss(u)))
# landing squash, then he spins round to face the gunner (front, +Y)
GUNNER0 = nest(-0.30, 0.78); LOADER0 = nest(-1.20, 0.95); RUNNER0 = nest(-0.25, -1.20)
GUNNER1 = nest(-0.95, 0.95)        # backed toward the wall, clear of the tripod, crouched
BITE_AT = nest(0.05, 0.10)
P = stand_pose(); neck_pose(P, 15, 5, -15); ears(P, 0.9); jaw(P, 0.5)
for leg in ("HL", "HR"): P[Dog.LEGS[leg][0]] = 25; P[Dog.LEGS[leg][1]] = -45; P[Dog.LEGS[leg][2]] = 40
dk(LAND_F + 4, LAND + V((0, -0.08, -0.06)), DK[-1][2], P, pitch=-6)
BITE_HEAD = yaw_to(BITE_AT, GUNNER1) if False else math.degrees(math.atan2((GUNNER1 - BITE_AT).x, -(GUNNER1 - BITE_AT).y))
H_LAND = DK[-1][2]
for f, hdg, pp in ((LAND_F + 14, lerp(H_LAND, BITE_HEAD + 360 if BITE_HEAD < H_LAND - 180 else BITE_HEAD, 0.45), 0.0), (LAND_F + 26, BITE_HEAD, 0.5)):
    P, bob = walk_pose(pp, 0.6); neck_pose(P, 18, 8, -10, yaw=20); ears(P, 1.0); jaw(P, 0.6); tail(P, up=-10)
    dk(f, LAND.lerp(BITE_AT, (f - LAND_F) / 70.0), hdg, P)
# B5 (769-993): lunge and bite the gunner's sleeve; head shakes; release at 994 (keyed below with the gunner arm)
BITE_F0, BITE_F1 = 800, 990
DOG_BITE_KEYS = []     # frames where the root is solved to put the mouth on the sleeve (after the gunner is keyed)
for f in range(LAND_F + 34, BITE_F0, 4):
    u = (f - LAND_F - 34) / (BITE_F0 - LAND_F - 34)
    P, bob = walk_pose(0.5 + u * 1.2, 0.7); neck_pose(P, 22, 10, -12); ears(P, 1.0); jaw(P, lerp(0.6, 1.0, u)); tail(P, up=-10)
    dk(f, LAND.lerp(BITE_AT, 0.35 + 0.65 * ss(u)), BITE_HEAD, P)
for f in range(BITE_F0, BITE_F1 + 1, 3):
    P = stand_pose(); shake = math.sin((f - BITE_F0) * 0.75) * (14 if f < 950 else 6)
    neck_pose(P, 20, 12, -6, yaw=shake, roll=shake * 0.4); ears(P, 1.0); jaw(P, 0.38); tail(P, up=-12, wag=8 * math.sin(f * 0.3))
    for leg in ("HL", "HR"): P[Dog.LEGS[leg][0]] = -12; P[Dog.LEGS[leg][1]] = -20; P[Dog.LEGS[leg][2]] = 25   # braced, pulling
    for leg in ("FL", "FR"): P[Dog.LEGS[leg][1]] = 18
    for leg in ("HL", "HR"): P[Dog.LEGS[leg][0]] = 22; P[Dog.LEGS[leg][1]] = -45; P[Dog.LEGS[leg][2]] = 40   # reared up on the hind legs
    for leg in ("FL", "FR"): P[Dog.LEGS[leg][1]] = 45; P[Dog.LEGS[leg][2]] = -60
    DOG_BITE_KEYS.append(f)
    dk(f, BITE_AT, BITE_HEAD, P, pitch=34)        # root solved later so the mouth is on the sleeve
# B6 (994-1193): release, back off one step, crouch and snarl at the two of them
GUARD6 = nest(0.35, -0.25)
for f in range(994, 1194, 6):
    u = ss((f - 994) / 40.0)
    P = stand_pose()
    for leg in ("FL", "FR"): P[Dog.LEGS[leg][1]] = lerp(18, 25, u); P[Dog.LEGS[leg][2]] = lerp(0, -25, u); P[Dog.LEGS[leg][3]] = lerp(0, 20, u)
    for leg in ("HL", "HR"): P[Dog.LEGS[leg][0]] = 20 * u; P[Dog.LEGS[leg][1]] = -35 * u; P[Dog.LEGS[leg][2]] = 30 * u
    snarl = 0.5 + 0.5 * math.sin(f * 0.35)
    neck_pose(P, 25, 10, -10 + 3 * math.sin(f * 0.2), yaw=6 * math.sin(f * 0.05)); ears(P, 0.9); jaw(P, 0.25 + 0.5 * snarl); tail(P, up=-15)
    H6 = math.degrees(math.atan2((nest(-1.07, 1.15) - GUARD6).x, -(nest(-1.07, 1.15) - GUARD6).y))
    dk(f, BITE_AT.lerp(GUARD6, u) + V((0, 0, -0.06 * u)), lerp(BITE_HEAD, H6, u), P, pitch=-5 * u)
# B7 (1194-1318): the runner bolts; the dog snaps his head round (f1215), turns (1260-1318)
RUN_END_V = V((RUN_END[0], RUN_END[1], 0))
OPEN_PT = nest(0.15, -2.75)
for f in range(1194, 1320, 4):
    u = ss((f - 1230) / 70.0)
    P, bob = walk_pose(u * 1.5, 0.6 * min(1, u * 3)); neck_pose(P, 15, 5, -12, yaw=lerp(0, 35, ss((f - 1200) / 20.0)) * (1 - u)); ears(P, 0.6)
    jaw(P, 0.3); tail(P, up=-5)
    H6 = math.degrees(math.atan2((nest(-1.07, 1.15) - GUARD6).x, -(nest(-1.07, 1.15) - GUARD6).y))
    dk(f, GUARD6.lerp(nest(0.25, -0.6), u), lerp(H6, 0, u), P)
# B8 (1319-1469): the chase out of the rear opening; he gains and catches the right sleeve at "grabbed" (1469)
GRAB_F = 1469
CATCH_AT = RUN_END_V + V((-0.55, 0.65, 0))
DRAG_DIR = (V(NEST) - RUN_END_V); DRAG_DIR.z = 0; DRAG_DIR.normalize()
DRAG_HEAD = math.degrees(math.atan2(-DRAG_DIR.x, DRAG_DIR.y))       # beside/behind the runner's right arm
chase_pts = [nest(0.25, -0.6), OPEN_PT, nest(1.2, -6.0), CATCH_AT]
cl = [0.0]
for a_, b_ in zip(chase_pts, chase_pts[1:]): cl.append(cl[-1] + (b_ - a_).length)
def chase_at(s):
    for i in range(len(cl) - 1):
        if s <= cl[i + 1] or i == len(cl) - 2:
            t = (s - cl[i]) / (cl[i + 1] - cl[i]); return chase_pts[i].lerp(chase_pts[i + 1], max(0, min(1, t))), (chase_pts[i + 1] - chase_pts[i]).normalized()
wsum = sum(ss((f - 1322) / 25.0) for f in range(1322, GRAB_F - 8))
vm = cl[-1] / wsum; s = 0.0; phase = 0.0
for f in range(1322, GRAB_F - 7):
    s_prev = s; s += vm * ss((f - 1322) / 25.0); phase += (s - s_prev) / 1.75
    PHASE_F[f] = phase + 1000.0
    if f % 2: continue
    pos, d_ = chase_at(s)
    P, bob, pit = gallop_pose(phase % 1, min(1.0, 0.5 + (s - s_prev) * 60 / 9))
    neck_pose(P, 12, 10, -18); ears(P, 1.0); jaw(P, 0.45); tail(P, up=-5)
    dk(f, V((pos.x, pos.y, 0.03 + bob)), math.degrees(math.atan2(d_.x, -d_.y)), P, pitch=pit)
DRAG_DIR = (V(NEST) - RUN_END_V); DRAG_DIR.z = 0; DRAG_DIR.normalize()
H_N = math.degrees(math.atan2(DRAG_DIR.x, -DRAG_DIR.y))          # heading toward the nest
H_C = DK[-1][2]                                                  # chase heading at the grab
DRAG_F0, DRAG_F1, DRAG_LEN = 1497, 1690, 4.4
for f in range(GRAB_F - 6, DRAG_F0, 3):        # the grab: braced, swinging round with the sleeve in his teeth
    u = ss((f - GRAB_F) / (DRAG_F0 - GRAB_F))
    P = stand_pose(); neck_pose(P, 12, 8, -4, yaw=10 * math.sin(f * 0.6)); ears(P, 1.0); jaw(P, 0.38); tail(P, up=-10)
    for leg in ("HL", "HR"): P[Dog.LEGS[leg][0]] = -15; P[Dog.LEGS[leg][1]] = -20; P[Dog.LEGS[leg][2]] = 25
    hd_ = H_C + ((H_N - H_C + 180) % 360 - 180) * u
    DOG_BITE_KEYS.append(f); dk(f, CATCH_AT, hd_, P, pitch=-4)
ph_ = 0.0
for f in range(DRAG_F0, DRAG_F1 + 1, 3):      # B9: walking him back to the others, sleeve in his mouth (forward walk, no slide)
    ph_ += 3 * (DRAG_LEN / (DRAG_F1 - DRAG_F0)) / 0.85
    P, bob = walk_pose(ph_, 0.8)
    neck_pose(P, 8, 6, -6, yaw=-14 + 4 * math.sin(f * 0.4)); ears(P, 0.8); jaw(P, 0.38); tail(P, up=0, wag=4 * math.sin(f * 0.2))
    DOG_BITE_KEYS.append(f); dk(f, CATCH_AT, H_N, P, pitch=0)
# B10 (1694-1843): he lets go, limps two steps (favouring the right foreleg), winces, lifts his head
LIMP0 = None   # set after the drag is solved
# B11 (1844-2143): standing guard, barking; the eye push at the end
# B10/B11 are keyed after the drag solve (they start from where the drag ended)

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
UP = V((0, 0, 1))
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
body("Handler", 60, H_POS, 0, z=0.64, flex=26, head=(-10, 4), feet="kneel")
body("Handler", 80, H_POS + V((0, -0.08, 0)), 0, z=0.70, flex=34, head=(-16, 0), feet="kneel")   # lurches after the snap
body("Handler", 130, H_POS, 0, z=0.66, flex=24, head=(-12, -6), feet="kneel")
body("Handler", 200, H_POS, 0, z=0.66, flex=20, head=(-10, 0), feet="kneel")
hand("Handler", 1, "R", "grip_leash", pt=FIST0)
hand("Handler", 66, "R", "grip_leash", pt=FIST0 + V((0, -0.05, 0.02)))
hand("Handler", 80, "R", "grip_leash", pt=FIST0 + V((0.02, -0.12, -0.02)))
hand("Handler", 130, "R", "grip_leash", pt=FIST0 + V((0.0, 0.05, -0.08)))
hand("Handler", 1, "L", "on_wall", pt=V((-0.22, 0.08, 0.80)))
hand("Handler", 70, "L", "reach", pt=V((-0.18, -0.30, 1.05)))
hand("Handler", 110, "L", "on_wall", pt=V((-0.22, 0.08, 0.80)))
face("Handler", 1, jaw=0.25, brow=-0.6, squint=0.3)
face("Handler", 72, jaw=0.85, brow=0.8, squint=0.0)
face("Handler", 140, jaw=0.4, brow=0.4)
# allies: crouched behind the parapet (our unit under fire) until they come forward in B11
A1_POS, A2_POS = V((-2.6, 0.65, 0)), V((2.8, 0.7, 0))
for nm, p_ in (("Ally1", A1_POS), ("Ally2", A2_POS)):
    body(nm, 1, p_, 0, z=0.62, flex=25, head=(-6, 0), feet="kneel")
    body(nm, 300, p_, 0, z=0.62, flex=25, head=(-6, 0), feet="kneel")
    for s_ in "LR": hand(nm, 1, s_, "on_wall", pt=p_ + V((-0.2 if s_ == "L" else 0.2, -0.55, 0.80)))
    face(nm, 1, jaw=0.2, brow=-0.5)
# ---------------------------------------------------------------- the nest crew
body("Gunner", 1, GUNNER0, 180, z=0.60, flex=20, head=(-4, 0), feet="kneel")
body("Gunner", 700, GUNNER0, 180, z=0.60, flex=20, head=(-4, 0), feet="kneel")
body("Gunner", 745, GUNNER0, 180, z=0.62, flex=10, head=(4, 20), feet="kneel")      # the dog lands behind him
body("Gunner", 775, GUNNER1, yaw_to(GUNNER1, BITE_AT) , z=0.74, flex=10, head=(-10, 0), feet="crouch")
body("Gunner", 990, GUNNER1, yaw_to(GUNNER1, BITE_AT), z=0.76, flex=8, head=(-8, -6), feet="crouch")
for k_, f_ in enumerate(range(830, 990, 22)):
    d_ = V((0.07 * math.sin(k_ * 1.7), 0.05 * math.cos(k_ * 1.3), 0))
    body("Gunner", f_, GUNNER1 + d_, yaw_to(GUNNER1, BITE_AT) + 8 * math.sin(k_ * 1.1), z=0.74 + 0.03 * math.sin(k_), flex=10 + 6 * math.sin(k_ * 0.9),
         twist=10 * math.sin(k_ * 1.4), head=(-10, 12 * math.sin(k_ * 1.2)), feet="crouch")
G_STAND = nest(-0.72, 1.32)
body("Gunner", 1030, G_STAND, yaw_to(G_STAND, GUARD6), z=None, flex=-6, head=(-6, 0), feet="stand")
body("Gunner", 2143, G_STAND, yaw_to(G_STAND, GUARD6), z=None, flex=-4, head=(4, 0), feet="stand")
gun_rear = V((NC.x + GUN_XY[0], NC.y + GUN_XY[1] - 0.48, 0.47))
hand("Gunner", 1, "R", "on_gun", pt=gun_rear + V((0.05, 0, 0)))
hand("Gunner", 1, "L", "on_gun", pt=gun_rear + V((-0.06, 0.06, 0.02)))
hand("Gunner", 740, "R", "on_gun", pt=gun_rear + V((0.05, 0, 0)))
hand("Gunner", 740, "L", "on_gun", pt=gun_rear + V((-0.06, 0.06, 0.02)))
hand("Gunner", 772, "L", "guard", pt=None)
hand("Gunner", 772, "R", "fend", pt=None)               # the sleeve the dog grabs (solved to the mouth 800-990)
hand("Gunner", 994, "R", "fend", pt=None)
for s_ in "LR":
    hand("Gunner", 1060, s_, "hang"); hand("Gunner", 1110, s_, "up"); hand("Gunner", 2143, s_, "up")
face("Gunner", 1, jaw=0.15, brow=-0.7, squint=0.5)
face("Gunner", 745, jaw=0.6, brow=1.0)
face("Gunner", 800, jaw=0.9, brow=1.0, squint=0.4)
face("Gunner", 1100, jaw=0.5, brow=1.0)
body("Loader", 1, LOADER0, 180, z=0.60, flex=24, head=(-10, -15), feet="kneel")
body("Loader", 745, LOADER0, 180, z=0.60, flex=10, head=(6, 30), feet="kneel")
L_STAND = nest(-1.42, 0.98)
L_HIDE = nest(-1.72, 1.30)       # beside the west wall, out of the side-on bite shot
body("Loader", 790, L_HIDE, yaw_to(L_HIDE, BITE_AT), z=0.76, flex=10, head=(-8, 0), feet="crouch")
body("Loader", 990, L_HIDE, yaw_to(L_HIDE, BITE_AT), z=0.78, flex=8, head=(-8, 10), feet="crouch")
body("Loader", 1040, L_STAND, yaw_to(L_STAND, GUARD6), z=None, flex=-6, head=(-6, 0), feet="stand")
body("Loader", 2143, L_STAND, yaw_to(L_STAND, GUARD6), z=None, flex=-4, head=(4, 0), feet="stand")
for s_ in "LR":
    hand("Loader", 1, s_, "on_knee"); hand("Loader", 745, s_, "on_knee")
    hand("Loader", 790, s_, "guard"); hand("Loader", 1050, s_, "hang"); hand("Loader", 1090, s_, "up"); hand("Loader", 2143, s_, "up")
face("Loader", 1, jaw=0.1, brow=-0.4); face("Loader", 750, jaw=0.8, brow=1.0); face("Loader", 1090, jaw=0.6, brow=1.0)
body("Runner", 1, RUNNER0, 180, z=0.62, flex=20, head=(-6, 0), feet="kneel")
body("Runner", 760, RUNNER0, 180, z=0.64, flex=10, head=(4, 10), feet="kneel")
body("Runner", 1194, RUNNER0, 170, z=0.66, flex=4, head=(4, 20), feet="kneel")
for s_ in "LR": hand("Runner", 1, s_, "on_knee"); hand("Runner", 760, s_, "guard"); hand("Runner", 1200, s_, "guard")
face("Runner", 1, jaw=0.1, brow=-0.4); face("Runner", 760, jaw=0.7, brow=1.0)

# ================================================================== keying passes
def key_all_bodies():
    for nm, lst in BODY.items():
        lst.sort(key=lambda x: x[0])
        for f, sp in lst: key_body(nm, f, sp)
# runner's flight is a run (Human.walk), keyed in its own block
RUN_F0, RUN_F1 = 1214, GRAB_F
run_pts = [RUNNER0, nest(-0.05, -2.1), nest(0.6, -4.6), nest(2.4, -8.6), RUN_END_V]
rl = [0.0]
for a_, b_ in zip(run_pts, run_pts[1:]): rl.append(rl[-1] + (b_ - a_).length)
def run_path(f):
    u = ss((f - RUN_F0) / 18.0) * 0 + max(0.0, min(1.0, (f - RUN_F0) / (RUN_F1 - RUN_F0)))
    s_ = rl[-1] * (u ** 1.08)
    for i in range(len(rl) - 1):
        if s_ <= rl[i + 1] or i == len(rl) - 2:
            t = (s_ - rl[i]) / (rl[i + 1] - rl[i]); return run_pts[i].lerp(run_pts[i + 1], max(0, min(1, t)))
def run_yaw(f): a_ = run_path(f); b_ = run_path(f + 4); return yaw_to(a_, b_) if (b_ - a_).length > 1e-4 else yaw_to(run_pts[-2], run_pts[-1])

rr, rct, rhu = PPL["Runner"]
rhu.walk(run_path, run_yaw, RUN_F0, RUN_F1, stride=1.5, duty=0.36, lift=0.22, bob=0.05, crouch=0.10, lean=22.0, step=2)
# the grab: he is yanked round by the sleeve and stumbles, then is walked back bent over, resisting
RY = run_yaw(RUN_F1 - 1)
Y_N = yaw_to(RUN_END_V, NC)
P0 = RUN_END_V + fwd(RY) * 0.25
for f, yw, z_, flx in ((GRAB_F + 8, RY + 40, 0.86, 22), (GRAB_F + 18, RY + 110, 0.82, 26), (DRAG_F0, Y_N, 0.84, 24)):
    key_body("Runner", f, dict(pos=P0, yaw=yw, z=z_, flex=flx, twist=-10, side=0, head=(-12, -25), feet="crouch", fspec=None))
DRAG_END = P0 + DRAG_DIR * DRAG_LEN
def lie_pos(f):                               # (name kept) the runner's pelvis on the walk back
    u = max(0.0, min(1.0, (f - DRAG_F0) / (DRAG_F1 - DRAG_F0)))
    return P0.lerp(DRAG_END, u)
rhu.walk(lambda f: lie_pos(f), lambda f: Y_N, DRAG_F0, DRAG_F1, stride=0.55, duty=0.62, lift=0.07, bob=0.02, crouch=0.14, lean=24.0, step=2)
LIE0 = P0
log("LED walk", tuple(round(x, 2) for x in P0), "->", tuple(round(x, 2) for x in DRAG_END))

# ---------------------------------------------------------------- solved contacts: the runner's right sleeve and the drag
def forearm_point(nm, s_="R", t=0.55):
    rig = PPL[nm][0]; upd()
    a_ = rig.matrix_world @ rig.pose.bones["lowerarm01." + s_].head; b_ = rig.matrix_world @ rig.pose.bones["lowerarm02." + s_].tail
    return a_.lerp(b_, t)
LOG_BITE = []
def solve_dog_root(f, target):
    """move the dog root (keeping heading/pitch) so the mouth sits on `target` at frame f"""
    sc.frame_set(f)
    for _ in range(4):
        m = dog_mouth_world(); d = target - m
        DROOT.location += d; DROOT.location.z = max(-0.02, min(0.06, DROOT.location.z)); upd()
    DROOT.keyframe_insert("location", frame=f)
    return (dog_mouth_world() - target).length

def key_dog():
    for f, pos, hdg, pit, rl_, P in sorted(DK, key=lambda x: x[0]):
        DOG.key(f, P); DOG.key_root(f, pos, hdg, pit, rl_)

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
    elif kind == "fend":
        palm_key(nm, f, s_, sh + F_ * 0.52 - UP * 0.24 + OUTW * 0.12, -OUTW, F_, sh + OUTW * 0.45 - UP * 0.35, "relaxed")
    elif kind == "hang":
        palm_key(nm, f, s_, hip + OUTW * 0.13 - UP * 0.16 + F_ * 0.04, -OUTW, (-UP + F_ * 0.15).normalized(), sh + OUTW * 0.3 - F_ * 0.3, "relaxed")
    elif kind == "up":
        palm_key(nm, f, s_, sh + UP * 0.30 + OUTW * 0.20 + F_ * 0.14, F_, UP, sh + OUTW * 0.55 - UP * 0.15 - F_ * 0.15, "open_alarm")
    elif kind == "salute":
        hd = Wb(rig, "head"); palm_key(nm, f, s_, hd + UP * 0.10 + F_ * 0.13 + OUTW * 0.07, (-UP - F_ * 0.6).normalized(), (-OUTW + UP * 0.25).normalized(), sh + OUTW * 0.5 + F_ * 0.1, "hold_flat_object")
    elif kind == "pt":
        palm_key(nm, f, s_, pt, kw["n"], kw["d"], kw.get("pole", pole_dn), kw.get("pose", "relaxed"))
    elif kind == "trail":          # the grabbed arm pulled back and out at his side
        palm_key(nm, f, s_, hip + OUTW * 0.65 - F_ * 0.22 - UP * 0.18, -OUTW, (-F_ * 0.7 - UP * 0.3).normalized(), sh + OUTW * 0.4 + UP * 0.1, "relaxed")
    elif kind == "led":            # walked back by the sleeve: the right arm held out to the side, at the dog's mouth height
        palm_key(nm, f, s_, hip + OUTW * 0.48 + F_ * 0.10 - UP * 0.22, -UP, (OUTW + F_ * 0.3).normalized(), sh + OUTW * 0.3 - F_ * 0.4 + UP * 0.1, "relaxed")
    elif kind == "overhead":       # lying runner: the grabbed arm stretched above his head toward the dog
        hd = Wb(rig, "head"); sp = (hd - hip); sp.z = 0; sp.normalize()
        palm_key(nm, f, s_, hd + sp * 0.36 + OUTW * 0.08 + UP * 0.36, -UP, (sp + UP * 0.6).normalized(), sh - UP * 0.3 + OUTW * 0.3, "relaxed")
    elif kind == "lie_up":         # lying, both hands raised palms out (surrender)
        palm_key(nm, f, s_, sh + UP * 0.42 + OUTW * 0.12, UP, (UP * 0.3 + (Wb(rig, "head") - hip).normalized()).normalized(), sh + OUTW * 0.4, "open_alarm")
def BODY_YAW(nm, f):
    lst = sorted(BODY[nm], key=lambda x: x[0]); y = lst[0][1]["yaw"]
    for ff, sp in lst:
        if ff <= f: y = sp["yaw"]
    if nm == "Runner" and RUN_F0 <= f <= RUN_F1: return run_yaw(f)
    if nm == "Runner" and RUN_F1 < f <= DRAG_F0: return RY + (Y_N - RY) * (f - RUN_F1) / (DRAG_F0 - RUN_F1)
    if nm == "Runner" and DRAG_F0 < f <= DRAG_F1 + 10: return Y_N
    if nm == "Runner" and f > DRAG_F1 + 10: return KNEEL_YAW
    return y

# runner arm swing while running
for f in range(RUN_F0, RUN_F1 + 1, 6):
    ph = math.sin((f - RUN_F0) / 32.0 * 2 * math.pi)
    for s_, sg in (("L", 1), ("R", -1)):
        HANDS["Runner"].append((f, s_, "pt_run", {"sw": ph * sg}))
def run_arm(nm, f, s_, sw):
    rig = PPL[nm][0]; sc.frame_set(f); yawv = run_yaw(f); F_ = fwd(yawv); R_ = right_of(yawv); sx = 1 if s_ == "R" else -1
    sh = Wb(rig, "upperarm01." + s_)
    palm_key(nm, f, s_, sh - UP * 0.42 + F_ * (0.12 + 0.30 * sw) + R_ * sx * 0.12, -R_ * sx, (F_ * 0.8 + UP * 0.2).normalized(),
             sh + R_ * sx * 0.3 - F_ * 0.5, "relaxed", 0.6)

KNEEL_YAW = Y_N                                # he drops to his knees where he stands, hands up
key_body("Runner", DRAG_F1 + 40, dict(pos=DRAG_END, yaw=KNEEL_YAW, z=0.62, flex=10, twist=0, side=0, head=(-6, 0), feet="kneel", fspec=None))
key_body("Runner", 2143, dict(pos=DRAG_END, yaw=KNEEL_YAW, z=0.62, flex=8, twist=0, side=0, head=(-4, 0), feet="kneel", fspec=None))
HANDS["Runner"] += [(GRAB_F - 10, "R", "trail", {}), (GRAB_F + 10, "R", "trail", {}), (DRAG_F0, "R", "led", {}), (DRAG_F1, "R", "led", {}),
                    (DRAG_F1 + 30, "R", "up", {}), (2143, "R", "up", {}),
                    (GRAB_F + 2, "L", "guard", {}), (DRAG_F0, "L", "guard", {}), (DRAG_F1 + 30, "L", "up", {}), (2143, "L", "up", {})]
face("Runner", 1214, jaw=0.6, brow=1.0); face("Runner", GRAB_F, jaw=1.0, brow=1.0, squint=0.5); face("Runner", 1700, jaw=0.4, brow=0.8)

# ---------------------------------------------------------------- B10/B11: the dog after the drag; our unit arrives
# (B10) he lets go at 1694, limps two steps to the side, winces; (B11) stands guard barking, the unit arrives
def key_people_late():
    pass

def run_hands_pass():
    for nm, lst in HANDS.items():
        lst.sort(key=lambda x: x[0])
        for f, s_, kind, kw in lst:
            if kind == "pt_run": run_arm(nm, f, s_, kw["sw"])
            else: hand_spec(nm, f, s_, kind, kw)

# ================================================================== B10-B12 dog keys
RN = right_of(Y_N)
D_END = DRAG_END + RN * 0.62 + DRAG_DIR * 0.30         # about where the walk ends (solved root), facing the nest
SIDE = V((-DRAG_DIR.y, DRAG_DIR.x, 0))
LIMP1 = D_END + DRAG_DIR * 0.9 + RN * 0.4
GUARD11 = DRAG_END + DRAG_DIR * 1.3 + RN * 0.35
H_FACE = math.degrees(math.atan2((DRAG_END - GUARD11).x, -(DRAG_END - GUARD11).y))      # facing the kneeling runner
for f in range(1697, 1844, 3):
    u = ss((f - 1697) / 110.0)
    P, bob = walk_pose(u * 1.6, 0.55 * (1 - ss((f - 1800) / 30.0)))
    lim = max(0.0, math.sin(u * 1.6 * 2 * math.pi + 1.2))             # favour the right foreleg: barely put weight on it
    P[Dog.LEGS["FR"][1]] = P.get(Dog.LEGS["FR"][1], 0) + 18 * lim; P[Dog.LEGS["FR"][2]] = P.get(Dog.LEGS["FR"][2], 0) - 30 * lim
    wince = max(0.0, 1 - abs(f - 1750) / 30.0)
    neck_pose(P, lerp(22, 5, u) + 10 * wince, 8, lerp(-6, -14, u), yaw=-25 * wince); ears(P, 0.4 + 0.6 * wince); jaw(P, 0.2 * (1 - wince)); tail(P, up=-12)
    dk(f, D_END.lerp(LIMP1, u) + V((0, 0, -0.015 * lim)), H_N + ((H_FACE - H_N + 180) % 360 - 180) * u, P, roll=3 * lim)
for f in range(1844, TP, 3):
    bark = max(0.0, math.sin((f - 1844) * 0.42)) if f < 2085 else 0.0
    P = stand_pose(); neck_pose(P, 6 - 6 * bark, 4, -12 - 4 * bark, yaw=8 * math.sin(f * 0.02)); ears(P, 0.2 + 0.3 * bark); jaw(P, 0.9 * bark); tail(P, up=5)
    P[Dog.LEGS["FR"][1]] = 6; P[Dog.LEGS["FR"][3]] = 8                 # the hurt leg held lightly
    dk(f, LIMP1.lerp(GUARD11, ss((f - 1844) / 60.0)), H_FACE, P, pitch=-2 * bark)
GUARD_HEAD = H_FACE
_l = DK[-1]; dk(TP - 1, _l[1], _l[2], dict(_l[5]), pitch=_l[3], roll=_l[4])
# B12: the ceremony. Same standing pose at TP-1 and TP (the eye macro hides the move), then he sits
DOG_CER = CER + V((0, 0.55, 0))
CER_HEAD = 0.0
P_last = DK[-1][5]
dk(TP, DOG_CER, CER_HEAD, dict(P_last), pitch=DK[-1][3])
for f in range(TP + 6, 2456, 6):
    u = ss((f - 2160) / 40.0)
    P = stand_pose(); Ps = sit_pose()
    for k_ in set(P) | set(Ps):
        a0 = P.get(k_, 0.0); a1 = Ps.get(k_, 0.0)
        a0 = a0[0] if isinstance(a0, tuple) else a0; a1 = a1[0] if isinstance(a1, tuple) else a1
        P[k_] = lerp(a0, a1, u)
    breath = 0.5 + 0.5 * math.sin(f * 0.08)
    neck_pose(P, lerp(-8, -14, u), -4, lerp(-12, -6, u), yaw=6 * math.sin(f * 0.025)); ears(P, 0.0); jaw(P, 0.08 * breath); tail(P, up=-20 * u, wag=10 * math.sin(f * 0.15) * u)
    dk(f, DOG_CER + V((0, 0.18 * u, -0.04 * u)), CER_HEAD, P, pitch=32 * u)

# ================================================================== late people: the unit arrives (B11), the ceremony (B12)
ARR = {"Handler": GUARD11 + SIDE * 0.7 + DRAG_DIR * 0.1, "Ally1": GUARD11 - DRAG_DIR * 1.6 + SIDE * 2.0, "Ally2": GUARD11 + SIDE * 2.4 + DRAG_DIR * 1.2}
FROM = {k_: v + SIDE * 12.0 + DRAG_DIR * 2.0 for k_, v in ARR.items()}   # they come in on the far side, never past the camera
for nm, f_tp, f_arr in (("Handler", 1700, 2040), ("Ally1", 1700, 2060), ("Ally2", 1700, 2075)):
    rig, ct, hu = PPL[nm]
    # teleport (off camera) from the parapet to 14 m behind the arrival spot, then run in
    body(nm, f_tp - 1, (H_POS if nm == "Handler" else (A1_POS if nm == "Ally1" else A2_POS)), 0, z=0.62, flex=25, feet="kneel")
    a_, b_ = FROM[nm], ARR[nm]
    yw = yaw_to(a_, b_)
    path = lambda f, a_=a_, b_=b_, f0=f_tp, f1=f_arr: a_.lerp(b_, ss((f - f0) / (f1 - f0)) * 0.3 + 0.7 * max(0, min(1, (f - f0) / (f1 - f0))))
    hu.walk(path, lambda f, yw=yw: yw, f_tp, f_arr, stride=1.05, duty=0.45, lift=0.14, bob=0.035, crouch=0.06, lean=12.0, step=2)
    for f in range(f_tp, f_arr + 1, 8):
        ph = math.sin((f - f_tp) / 28.0 * 2 * math.pi)
        for s_, sg in (("L", 1), ("R", -1)): HANDS[nm].append((f, s_, "pt_run2", {"sw": ph * sg, "yaw": yw}))
yaw_h = yaw_to(ARR["Handler"], GUARD11)
body("Handler", 2062, ARR["Handler"], yaw_h, z=0.62, flex=22, head=(-10, 0), feet="kneel")
body("Handler", 2143, ARR["Handler"], yaw_h, z=0.62, flex=24, head=(-12, 0), feet="kneel")
for nm in ("Ally1", "Ally2"):
    yw = yaw_to(ARR[nm], V(NEST))
    body(nm, 2085, ARR[nm], yw, z=None, flex=4, head=(4, 0)); body(nm, 2143, ARR[nm], yw, z=None, flex=2, head=(2, 6))
    for s_ in "LR": HANDS[nm] += [(2085, s_, "hang", {}), (2143, s_, "hang", {})]
face("Handler", 1900, jaw=0.6, brow=0.6); face("Handler", 2070, smile=0.6, jaw=0.15, brow=0.3)
HANDS["Handler"] += [(1699, "R", "hang", {}), (1699, "L", "hang", {}), (2062, "R", "hang", {}), (2062, "L", "hang", {})]
# hand on the dog's back (2080-2143): palm on the withers
HANDS["Handler"] += [(2085, "L", "on_dog", {}), (2143, "L", "on_dog", {}), (2143, "R", "hang", {})]
# ---- ceremony (TP..2455)
H_CER = CER + V((-0.50, 0.40, 0)); YH = 90.0             # kneels at the dog's left side, facing +X
A1_CER, A2_CER = CER + V((0.95, 1.65, 0)), CER + V((1.75, 1.75, 0))
body("Handler", TP, H_CER, YH, z=0.62, flex=18, head=(-6, 0), feet="kneel")
body("Handler", 2200, H_CER, YH, z=0.62, flex=22, head=(-10, 0), feet="kneel")
body("Handler", 2262, H_CER, YH, z=0.64, flex=26, head=(-12, 0), feet="kneel")
body("Handler", 2300, H_CER + V((-0.05, 0, 0)), YH, z=None, flex=6, head=(-4, 0), feet="stand")
body("Handler", 2340, H_CER + V((-0.12, 0, 0)), YH - 15, z=None, flex=0, head=(-6, 0), feet="stand")
body("Handler", 2455, H_CER + V((-0.12, 0, 0)), YH - 15, z=None, flex=0, head=(-8, 0), feet="stand")
for nm, p_ in (("Ally1", A1_CER), ("Ally2", A2_CER)):
    body(nm, TP, p_, 0, z=None, flex=0, head=(0, 0)); body(nm, 2455, p_, 0, z=None, flex=0, head=(0, 0))
    HANDS[nm] += [(TP, "R", "hang", {}), (TP, "L", "hang", {}), (2205, "R", "hang", {}), (2225, "R", "salute", {}), (2455, "R", "salute", {}), (2455, "L", "hang", {})]
    face(nm, TP, smile=0.3); face(nm, 2230, smile=0.0, brow=0.2)
HANDS["Handler"] += [(TP, "L", "on_knee", {}), (2455, "L", "hang", {}), (2300, "L", "hang", {}),
                     (TP, "R", "medal_hold", {}), (2205, "R", "medal_hold", {}), (2250, "R", "medal_clip", {}), (2262, "R", "medal_clip", {}),
                     (2300, "R", "hang", {}), (2318, "R", "hang", {}), (2340, "R", "salute", {}), (2455, "R", "salute", {})]
face("Handler", TP, smile=0.5, jaw=0.1); face("Handler", 2340, smile=0.2, brow=0.2)
for nm in PPL:
    blinks(PPL[nm][0], [f for f in range(40 + 37 * len(nm), 2455, 170 + 7 * len(nm))])

# ================================================================== main keying sequence
key_dog()
DOG_HEAD_AT = {}      # cache: dog head world per frame (for hand targets and the camera)
MB = O["MedalBar"]
def medal_palm(nm, f):
    """where the handler's right palm holds the medal bar: at the dog's chest, 4 cm in front, for the clip"""
    sc.frame_set(f); hp = O["Harness_medalpoint"].matrix_world.translation.copy()
    return hp
def extra_hand(nm, f, s_, kind, kw):
    rig = PPL[nm][0]; sc.frame_set(f)
    if kind == "pt_run2":
        yawv = kw["yaw"]; F_ = fwd(yawv); R_ = right_of(yawv); sx = 1 if s_ == "R" else -1; sh = Wb(rig, "upperarm01." + s_); sw = kw["sw"]
        palm_key(nm, f, s_, sh - UP * 0.40 + F_ * (0.12 + 0.28 * sw) + R_ * sx * 0.12, -R_ * sx, (F_ * 0.8 + UP * 0.2).normalized(),
                 sh + R_ * sx * 0.3 - F_ * 0.5, "relaxed", 0.6); return True
    if kind == "on_dog":
        w = DRIG.matrix_world @ DRIG.pose.bones["spine.008_31"].head
        top = w + UP * 0.10
        yawv = BODY_YAW(nm, f); sh = Wb(rig, "upperarm01." + s_)
        palm_key(nm, f, s_, top, -UP, (top - sh).normalized() * V((1, 1, 0)), sh - UP * 0.3 + right_of(yawv) * -0.3, "relaxed"); return True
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
# solve the bite frames: the dog's mouth on the sleeve (gunner 800-990, runner 1463-1690)
errs = []
for f in sorted(DOG_BITE_KEYS):
    nm = "Gunner" if f < 1300 else "Runner"
    errs.append(solve_dog_root(f, forearm_point(nm, "R", 0.62)))
fcs_ = {fc.array_index: fc for fc in iter_fcurves(DROOT.animation_data.action) if fc.data_path == "location"}
G0 = GRAB_F - 6; tgt_ = V([fcs_[i].evaluate(G0) for i in range(3)])
for f in range(G0 - 34, G0, 2):
    cur_ = V([fcs_[i].evaluate(f) for i in range(3)]); u_ = ss((f - (G0 - 34)) / 34.0)
    DROOT.location = cur_.lerp(tgt_, u_); DROOT.keyframe_insert("location", frame=f)
eg = [e_ for f_, e_ in zip(sorted(DOG_BITE_KEYS), errs) if f_ < 1300]; er = [e_ for f_, e_ in zip(sorted(DOG_BITE_KEYS), errs) if f_ >= 1300]
log("BITE gunner max/mean mm", round(max(eg) * 1000), round(sum(eg) / len(eg) * 1000), "runner max/mean mm", round(max(er) * 1000), round(sum(er) / len(er) * 1000))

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
# stance windows: sin(2*pi*(phase + offset)) > 0 (the leg is moving back = on the ground), never while airborne
def stance(k, f):
    if f in AIR: return False
    return math.sin(2 * math.pi * (PHASE_F[f] + OFFS[k])) > 0.7       # ~25 % duty: a gallop's short contact
segs_ = []
for seg in ([f for f in run_frames if f < 1000], [f for f in run_frames if f > 1000]):
    if seg: segs_.append(seg)
for k in FEET:
    e, c = IKT[k]
    for seg in segs_:
        # contiguous stance runs -> one plant point each (the FK foot at the run's middle, on the ground)
        runs = []; cur = []
        for f in seg:
            if stance(k, f): cur.append(f)
            elif cur: runs.append(cur); cur = []
        if cur: runs.append(cur)
        plant = {}
        for r_ in runs:
            m = r_[len(r_) // 2]; p = FK[k][m].copy(); p.z = HFOOT[k]
            for f in r_: plant[f] = p
        # error offsets at stance boundaries; swing = FK + blended correction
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

sc.frame_set(1)
GR_ = PPL["Gunner"][0]
fa_ = GR_.matrix_world @ GR_.pose.bones["lowerarm01.R"].head; fb_ = GR_.matrix_world @ GR_.pose.bones["lowerarm02.R"].tail
cen_ = fa_.lerp(fb_, 0.6); dir_ = (fb_ - fa_).normalized()
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.058, depth=0.24, location=cen_)
SLV = bpy.context.active_object; SLV.name = "Gunner.padded_sleeve"
SLV.rotation_mode = 'QUATERNION'; SLV.rotation_quaternion = dir_.to_track_quat('Z', 'Y')
bv_ = SLV.modifiers.new("bev", 'BEVEL'); bv_.width = 0.02; bv_.segments = 4
sd_ = SLV.modifiers.new("sd", 'SUBSURF'); sd_.levels = 1; sd_.render_levels = 2
ms_ = bpy.data.materials.new("M_PaddedSleeve"); ms_.use_nodes = True
ms_.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.36, 0.30, 0.20, 1)
ms_.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.85
SLV.data.materials.append(ms_); bpy.ops.object.shade_smooth()
upd(); cs_ = SLV.constraints.new('CHILD_OF'); cs_.target = GR_; cs_.subtarget = "lowerarm02.R"
cs_.inverse_matrix = (GR_.matrix_world @ GR_.pose.bones["lowerarm02.R"].matrix).inverted()
for c_ in list(SLV.users_collection): c_.objects.unlink(SLV)
bpy.data.collections["CHARACTERS"].objects.link(SLV)
log("SLEEVE at", tuple(round(x, 3) for x in cen_))

# ---- teleport keys at TP-1 / TP: flat handles so nothing overshoots around the jump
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
# the dog holds its TP-1 standing pose at TP: copy TP-1 keys for every bone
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
for o in (DROOT, DRIG): quat_continuity(o)

# ---- the medal bar: hidden until the ceremony, in the handler's right hand, clipped to the harness at 2262
CLIP_F = 2262
for f in (TP - 1, TP, 2200, 2250, 2261):
    sc.frame_set(f); r_ = PPL["Handler"][0]
    log("HDBG", f, "wrist", tuple(round(x, 2) for x in (r_.matrix_world @ r_.pose.bones["wrist.R"].head)),
        "ik", tuple(round(x, 2) for x in (r_.matrix_world @ r_.pose.bones["IK_hand.R"].head)),
        "root", tuple(round(x, 2) for x in (r_.matrix_world @ r_.pose.bones["root"].head)), "rigmw", tuple(round(x, 2) for x in r_.matrix_world.translation))
HR_ = PPL["Handler"][0]
sc.frame_set(TP)
wr = HR_.matrix_world @ HR_.pose.bones["wrist.R"].matrix
palm = (HR_.matrix_world @ HR_.pose.bones["finger3-1.R"].head).lerp(HR_.matrix_world @ HR_.pose.bones["wrist.R"].head, 0.3)
th = HR_.matrix_world @ HR_.pose.bones["finger1-3.R"].tail; ix = HR_.matrix_world @ HR_.pose.bones["finger2-3.R"].tail
grip_pt = th.lerp(ix, 0.5)
MB.rotation_mode = 'QUATERNION'
def wristM(f): sc.frame_set(f); return HR_.matrix_world @ HR_.pose.bones["wrist.R"].matrix
def boneM(f): sc.frame_set(f); return DRIG.matrix_world @ DRIG.pose.bones["spine.008_31"].matrix
RMED = Matrix.Rotation(math.radians(CER_HEAD), 4, 'Z')          # bar level, the medal faces toward -Y (the camera side)
M0 = Matrix.Translation(grip_pt + V((0, 0, -0.01))) @ RMED
OFF_P = wristM(TP).inverted() @ (grip_pt + V((0, 0, -0.01)))     # the pinch point, fixed to the wrist
def harness_pt(f):
    sc.frame_set(f); return O["Harness_medalpoint"].matrix_world.translation + V((0, -0.012, -0.005))
for f in range(TP, CLIP_F):
    p_ = wristM(f) @ OFF_P
    u = ss((f - (CLIP_F - 18)) / 18.0)                          # the last 0.3 s: he seats it on the strap
    if u > 0: p_ = p_.lerp(harness_pt(f), u)
    key_basis(MB, f, Matrix.Translation(p_) @ RMED)
Mc = Matrix.Translation(harness_pt(CLIP_F - 1)) @ RMED
OFF_D = boneM(CLIP_F - 1).inverted() @ Mc               # clipped to the harness: fixed to the withers bone
for f in range(CLIP_F, END + 1):
    key_basis(MB, f, boneM(f) @ OFF_D)
key_basis(MB, 1, M0); key_basis(MB, TP - 1, M0)
set_interp(MB, 'LINEAR')
vis(MB, 1, False); vis(MB, TP, True)
for c in MB.children: vis(c, 1, False); vis(c, TP, True)
sc.frame_set(CLIP_F)
log("MEDAL at clip", tuple(round(x, 3) for x in MB.matrix_world.translation), "harness pt",
    tuple(round(x, 3) for x in O["Harness_medalpoint"].matrix_world.translation))

# ================================================================== the leash: fist -> harness ring; snaps at "broke" (f69)
SNAP = 69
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
for f in range(1, 200):
    a_ = fist_pt(f)
    if f <= SNAP:
        b_ = ring_pt(f); pts_ = [a_.lerp(b_, i / (NP - 1)) - UP * 0.025 * math.sin(math.pi * i / (NP - 1)) for i in range(NP)]
        END_FREE = b_
    else:
        # recoil: the free end whips back toward the wall, then hangs from the fist down the wall face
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
vis(LEASH, 1, True); vis(LEASH, 1690, False)      # the handler leaves the parapet off camera at 1700

# ================================================================== gun fire, tracers, muzzle flash, dirt bursts, dust
FX = bpy.data.collections["FX"]
MUZ = O["MG_muzzle"].location.copy()
FLASH = bpy.data.objects.new("MuzzleFlash", bpy.data.meshes["FlashMesh"]); FX.objects.link(FLASH)
FLASH.location = MUZ + V((0, 0.12, 0)); FLASH.rotation_euler = (0, 0, math.pi)
FIRE0, FIRE1 = 1, 744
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
k_ = 0
for f0 in range(-60, FIRE1 - 6, 4):
    k_ += 1
    tgt = V((random.uniform(-4, 4), random.uniform(3, 9), random.uniform(1.0, 2.6)))
    if 150 < f0 < 690 and k_ % 3 == 0:                  # some rounds snap past the running dog
        pass
    tracer(f0, MUZ + V((0, 0.2, 0)), tgt)
CHUNK = bpy.data.meshes["ChunkMesh"]; PUFF = sorted({o.data for o in O if o.name.startswith("SmokeCol_")}, key=lambda m: m.name)
M_DUST = bpy.data.materials.get("M_Dust")
if M_DUST is None:
    M_DUST = bpy.data.materials["M_Smoke"].copy(); M_DUST.name = "M_Dust"
    M_DUST.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.62, 0.42, 0.22, 1)
NB = 0
def burst(f0, p, n=9, h=1.6, puff=0.6):
    """a bullet / boot / landing dirt burst at ground point p: chunks on ballistic arcs + one dust puff"""
    global NB
    NB += 1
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
# bullet strikes: around our parapet in B1, then chasing the running dog (always 0.8-2 m to his side / ahead)
for f0 in (2, 20, 44, 58, 100, 131, 160):
    burst(f0, V((-random.uniform(1.2, 3.5), random.uniform(-3.0, -0.8), 0)), puff=0.35)
def dog_root_at(f):
    fcs = {fc.array_index: fc for fc in iter_fcurves(DROOT.animation_data.action) if fc.data_path == "location"}
    return V([fcs[i].evaluate(f) for i in range(3)])
for f0 in range(200, 680, 26):
    dp = dog_root_at(f0 + 8)
    if 420 < f0 < 560: continue                     # the camera rushes ahead along the ground here
    burst(f0, V((dp.x - random.uniform(1.0, 2.2), dp.y - random.uniform(1.5, 3.0), 0)))
burst(TAKEOFF_F + 2, V((TAKEOFF.x, TAKEOFF.y + 0.2, 0)), n=6, h=1.0, puff=0.4)         # take-off kick
burst(LAND_F, V((LAND.x, LAND.y, 0)), n=8, h=0.9, puff=0.55)                         # landing in the nest
RIM_PT = TAKEOFF.lerp(LAND, 0.36); RIM_PT.z = 1.22
burst(TAKEOFF_F + 18, RIM_PT, n=14, h=0.7, puff=0.5)                                  # B4: sand sprays off the bag rim as he clears it
for f0 in range(GRAB_F + 4, GRAB_F + 30, 12):                                        # his boots skid as he is yanked round
    burst(f0, P0 - right_of(RY) * 0.3, n=5, h=0.4, puff=0.25)
for f0 in range(DRAG_F0, DRAG_F1, 20):                                               # heels scuffing on the walk back
    burst(f0, lie_pos(f0) - right_of(Y_N) * 0.25, n=3, h=0.3, puff=0.18)
log("FX tracers", NTR, "bursts", NB)
# the far smoke columns drift and swell slowly
for o in [o for o in O if o.name.startswith("SmokeCol_")]:
    p0 = o.location.copy(); s0 = o.scale.copy()
    o.keyframe_insert("location", frame=1); o.keyframe_insert("scale", frame=1)
    o.location = p0 + V((1.2, 0.4, 1.5)); o.scale = s0 * 1.25; o.keyframe_insert("location", frame=2455); o.keyframe_insert("scale", frame=2455)
    set_interp(o, 'LINEAR')
# the graze appears after the fight (the camera is on the faces then)
gz = O["Dog_graze"]; vis(gz, 1, False); vis(gz, 1000, True)

# ================================================================== the ONE camera
CACHE = {}
RR = PPL["Runner"][0]
for f in range(1, END + 1):
    sc.frame_set(f)
    hb = DRIG.pose.bones[HEAD]
    Mr = DROOT.matrix_world.to_3x3().normalized() @ DOG.base_rot.inverted()
    hdg_fwd = (Mr @ V((0, -1, 0))); hdg_fwd.z = 0; hdg_fwd.normalize()
    CACHE[f] = dict(DOG=DROOT.matrix_world.translation.copy(), HEAD=DRIG.matrix_world @ hb.head, EYE=DRIG.matrix_world @ DRIG.pose.bones["Eye_L_13"].head,
                    FWD=hdg_fwd, CHEST=O["Harness_medalpoint"].matrix_world.translation.copy(),
                    RUN=RR.matrix_world @ RR.pose.bones["head"].head, RUNP=RR.matrix_world @ RR.pose.bones["root"].head,
                    LEG=DRIG.matrix_world @ DRIG.pose.bones["front_shin.R_26"].head,
                    GUN=PPL["Gunner"][0].matrix_world @ PPL["Gunner"][0].pose.bones["head"].head)
    CACHE[f]["MID"] = CACHE[f]["HEAD"].lerp(CACHE[f]["GUN"], 0.5)
    CACHE[f]["DR"] = (CACHE[f]["DOG"] + UP * 0.45).lerp(CACHE[f]["RUNP"] + UP * 0.25, 0.5)
    CACHE[f]["MOUTH"] = dog_mouth_world()
    Fh_ = CACHE[f]["FWD"]; Lh_ = V((-Fh_.y, Fh_.x, 0)); 
    if (NC - CACHE[f]["MOUTH"]).dot(Lh_) > 0: Lh_ = -Lh_          # the open side by the gun, away from the crew
    CACHE[f]["BITEC"] = CACHE[f]["MOUTH"] + Lh_ * 1.15 - Fh_ * 0.35
    sd_ = (CACHE[f]["GUN"] - CACHE[f]["HEAD"]); sd_.z = 0; sd_.normalize(); pp_ = V((sd_.y, -sd_.x, 0))
    if pp_.x < 0: pp_ = -pp_
    CACHE[f]["PERP"] = pp_
log("camera cache done")
def anc(name, f):
    if name == "W": return V((0, 0, 0))
    if name == "MIDP":                       # beside the dog-gunner line, on the open (+X) side
        c = CACHE[max(1, min(END, f))]; return c["MID"] + c["PERP"] * 1.45
    return CACHE[max(1, min(END, f))][name]
def local(f, v):
    """dog-local offset: x = dog's left, y = forward, z = up"""
    F_ = CACHE[f]["FWD"]; L_ = V((-F_.y, F_.x, 0))           # the dog's left
    return L_ * v[0] + F_ * v[1] + UP * v[2]
CS = right_of(RY)                     # the runner's right: the dog grabs that sleeve, the camera sees it from there
def W_(v): return tuple(v)
SH = [  # frame, anchor, pos offset, target anchor, target offset, lens   (offsets world unless anchor ends with "L")
    (1,    "W", (1.75, -3.35, 0.55), "W", (0.10, -0.95, 0.80), 26),        # 3/4: dog lunging, the leash, the handler's face
    (55,   "W", (1.55, -3.05, 0.50), "W", (0.10, -0.85, 0.82), 28),
    (100,  "DOG", (1.7, -1.8, 0.42), "DOG", (0.0, -0.3, 0.45), 26),
    (150,  "DOGL", (1.6, 0.2, 0.32), "DOGL", (0.0, 0.4, 0.45), 26),
    (250,  "DOGL", (1.45, -0.3, 0.30), "DOGL", (0.0, 0.5, 0.45), 26),
    (340,  "DOGL", (1.25, 1.4, 0.34), "DOGL", (0.0, 0.2, 0.50), 26),
    (410,  "DOGL", (0.85, 2.1, 0.45), "DOGL", (0.0, 0.0, 0.55), 26),
    (452,  "DOGL", (1.10, 0.9, 1.60), "DOGL", (0.0, 6.0, 0.60), 24),
    (500,  "W", (0.40, -55.0, 0.95), "W", (0.10, -63.0, 0.70), 24),
    (528,  "W", (0.15, -58.9, 0.76), "W", (-0.5, -61.3, 0.90), 22),       # the crew's faces through the slot (under the lintel)
    (541,  "W", (0.30, -60.5, 0.80), "W", (1.6, -62.6, 0.80), 22),       # through: still at slot height, past the wall, clear of the crew
    (566,  "W", (1.30, -61.7, 2.15), "W", (0.2, -55.0, 0.6), 24),         # up and turn: look back out at the charging dog
    (610,  "W", (1.45, -62.3, 2.00), "DOG", (0.0, 0.0, 0.5), 55),         # telephoto: the dog charging straight at us
    (650,  "W", (3.30, -61.4, 1.95), "DOG", (0.0, 0.0, 0.5), 40),         # out over the east wall for the leap profile
    (700,  "W", (4.20, -61.3, 1.00), "HEAD", (0.0, 0.0, 0.0), 24),
    (735,  "W", (4.00, -61.6, 1.15), "HEAD", (0.0, 0.0, 0.0), 24),
    (768,  "W", (2.70, -61.8, 1.95), "HEAD", (0.0, 0.0, 0.0), 24),
    (790,  "BITEC", (0.0, 0.0, 0.05), "MOUTH", (0.0, 0.0, 0.08), 28),
    (812,  "BITEC", (0.0, 0.0, 0.05), "MOUTH", (0.0, 0.0, 0.08), 28),     # side-on: the jaws on his forearm, his face above
    (900,  "BITEC", (0.0, 0.0, 0.10), "MOUTH", (0.0, 0.0, 0.12), 30),
    (975,  "BITEC", (0.0, 0.0, 0.15), "MOUTH", (0.0, 0.0, 0.14), 30),
    (1012, "W", W_(nest(1.30, 0.60, 1.35)), "W", (-0.45, -61.05, 0.95), 22),
    (1040, "W", W_(nest(1.45, -0.80, 1.05)), "W", (-0.45, -61.05, 0.95), 22),
    (1150, "W", W_(nest(1.60, -0.30, 1.15)), "W", (-0.65, -60.95, 1.10), 22),
    (1230, "W", (1.60, -63.20, 1.60), "RUN", (0.0, 0.0, -0.2), 22),
    (1290, "RUN", (1.4, -2.6, 0.15), "RUN", (0.0, 0.0, -0.15), 24),       # ahead of the runner: his face, the dog behind
    (1360, "RUN", (1.3, -2.0, 0.05), "RUN", (0.0, 1.5, -0.35), 24),
    (1440, "RUN", W_(CS * 2.4 + UP * 0.05), "RUN", (0.0, 0.0, -0.45), 26),     # side-on: the dog alongside him before the grab
    (1475, "W", W_(RUN_END_V + CS * 2.4 + fwd(RY) * 0.6 + UP * 0.75), "W", W_(RUN_END_V + UP * 0.6), 24),
    (1510, "W", W_(P0 + fwd(RY) * 3.2 + CS * 2.0 + UP * 0.9), "MOUTH", (0.0, 0.0, 0.25), 26),
    (1560, "RUNP", W_(right_of(Y_N) * 2.7 + DRAG_DIR * 0.9 + UP * 0.15), "MOUTH", W_(UP * 0.25 - right_of(Y_N) * 0.1), 26),
    (1640, "RUNP", W_(right_of(Y_N) * 2.6 + DRAG_DIR * 1.3 + UP * 0.10), "MOUTH", W_(UP * 0.25 - right_of(Y_N) * 0.1), 26),
    (1700, "RUNP", W_(right_of(Y_N) * 2.8 + DRAG_DIR * 1.4 + UP * 0.25), "DR", (0.0, 0.0, 0.0), 26),
    (1745, "RUNP", W_(right_of(Y_N) * 3.0 + DRAG_DIR * 1.2 + UP * 0.35), "DR", (0.0, 0.0, 0.0), 26),
    (1800, "RUNP", W_(right_of(Y_N) * 2.8 + DRAG_DIR * 1.7 + UP * 0.40), "DR", (0.0, 0.0, 0.0), 26),
    (1880, "DOGL", (1.7, 0.9, 0.30), "HEAD", (0.0, 0.0, -0.15), 24),
    (1980, "DOGL", (1.9, 0.3, 0.25), "HEAD", (0.0, 0.0, -0.10), 24),
    (2060, "DOGL", (1.4, 0.5, 0.45), "HEAD", (0.0, 0.0, -0.05), 26),
    (2115, "EYEL", (0.34, 0.20, 0.04), "EYE", (0.0, 0.0, 0.0), 40),
    (2143, "EYEL", (0.17, 0.08, 0.02), "EYE", (0.0, 0.0, 0.0), 45),
    (2144, "EYEL", (0.17, 0.08, 0.02), "EYE", (0.0, 0.0, 0.0), 45),
    (2168, "EYEL", (0.80, 0.85, 0.25), "EYE", (-0.1, 0.0, -0.05), 36),
    (2215, "W", tuple(CER + V((0.75, -2.9, 1.05))), "W", tuple(CER + V((0.3, 0.9, 1.15))), 26),
    (2252, "CHEST", (0.30, -0.70, 0.18), "CHEST", (0.0, 0.0, 0.0), 35),
    (2300, "W", tuple(CER + V((0.60, -2.6, 1.00))), "W", tuple(CER + V((0.4, 0.6, 1.15))), 26),
    (2380, "W", tuple(CER + V((0.35, -1.75, 0.95))), "HEAD", (0.0, 0.0, 0.05), 30),
    (2455, "HEADL", (0.12, 0.62, 0.02), "HEAD", (0.0, 0.0, 0.05), 32),
]
def eval_key(k, f):
    _, an, po, ta, to, lens = k
    if an.endswith("L"):
        base = an[:-1]; p = anc(base, f) + local(f, po)
    else:
        p = anc(an, f) + V(po)
    if ta.endswith("L"):
        t = anc(ta[:-1], f) + local(f, to)
    else:
        t = anc(ta, f) + V(to)
    return p, t
CAM = bpy.data.objects.new("CAM_Film", bpy.data.cameras.new("CAM_Film")); sc.collection.objects.link(CAM); sc.camera = CAM
TGT = bpy.data.objects.new("CAM_Target", None); sc.collection.objects.link(TGT)
c_ = CAM.constraints.new('TRACK_TO'); c_.target = TGT; c_.track_axis = 'TRACK_NEGATIVE_Z'; c_.up_axis = 'UP_Y'
CAM.data.dof.use_dof = True; CAM.data.dof.focus_object = TGT; CAM.data.dof.aperture_fstop = 8.0
CAM.data.clip_start = 0.02; CAM.data.clip_end = 900
FILL = bpy.data.objects.new("CAM_Fill", bpy.data.lights.new("CAM_Fill", 'AREA')); sc.collection.objects.link(FILL)
FILL.data.size = 1.2; FILL.data.energy = 35.0; FILL.data.color = (1.0, 0.86, 0.72)
FILL.parent = CAM; FILL.location = (0.35, 0.30, 0.15)          # camera space: right, up, slightly behind
FILL.data.use_shadow = True
try: FILL.visible_camera = False
except Exception: pass
lens_f = pchip([(k[0], float(k[5])) for k in SH])
# QUALITY BAR / director note 1: shallow depth of field on the close-ups (B5, B10, B11, the medal); f/8 on the wides
fstop_f = pchip([(1, 8.0), (760, 8.0), (790, 2.8), (985, 2.8), (1010, 8.0), (1690, 8.0), (1720, 2.4), (2090, 2.4), (2110, 11.0),
                 (2190, 11.0), (2215, 8.0), (2232, 2.8), (2275, 2.8), (2295, 8.0), (2400, 8.0), (2440, 2.8), (2455, 2.8)])
segs = [[]]
for k in SH:                          # the teleport splits the camera path into two catmull segments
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

# ================================================================== scene, VO, save
sc.frame_start, sc.frame_end = 1, END
sc.render.filepath = "//render/WarDogCharge_v001_####"
if VO and os.path.exists(VO):
    if not sc.sequence_editor: sc.sequence_editor_create()
    st = sc.sequence_editor.strips.new_sound("VO", VO, 1, 1) if hasattr(sc.sequence_editor, "strips") else sc.sequence_editor.sequences.new_sound("VO", VO, 1, 1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("ANIMATE_DONE", OUT)
