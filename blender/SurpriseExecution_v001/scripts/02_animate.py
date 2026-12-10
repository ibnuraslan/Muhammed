"""SurpriseExecution v001 stage B: acting, props, calendar cards, door, lights, then 02c_camera.py (camera, FX, VO).
blender -b base.blend --python 02_animate.py -- <out.blend>
Timing: 2.4 words/s from 0.3 s (scripts/vo_words.json, frame = 1 + round(t*60)). Each beat is keyed inside its own block.
Teleports between the islands happen at frame 609.5 (fractional keys) so motion blur never samples across the jump."""
import bpy, bmesh, sys, math, random, json, os
from mathutils import Vector, Matrix, Quaternion, Euler
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = "/home/user/Muhammed/blender/SurpriseExecution_v001/scripts"
exec(open(PIPE + "/anim_lib.py").read())
exec(open(PIPE + "/hand_poses.py").read())
exec(open(HERE + "/lib_anim.py").read())
args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]
random.seed(24)
END = 3810
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print("LOG", s)
O = bpy.data.objects
X0 = sc["X0"]
WJ = json.load(open(HERE + "/vo_words.json"))
def WF(i): return WJ[i]["f"]          # frame of word i (0-based)
def wf(word, n=1):
    """frame of the n-th occurrence of a word (case/punct-insensitive)"""
    k = 0
    for w in WJ:
        if w["w"].lower().strip(".,'") .startswith(word.lower()):
            k += 1
            if k == n: return w["f"]
    raise KeyError(word)
for o in O:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
PRIS, JUDGE, GA, GB = O["Pris"], O["Judge"], O["GuardA"], O["GuardB"]
CTRL = {}
for r in (PRIS, JUDGE, GA, GB):
    CTRL[r.name] = make_human_ctrl(r)
    add_hand_limits(r)
    for pb in r.pose.bones: pb.rotation_mode = 'QUATERNION'
    for s in "LR":
        lo = r.pose.bones["lowerarm01." + s]; lo.use_ik_limit_x = True; lo.ik_min_x = math.radians(-40); lo.ik_max_x = math.radians(145)
HUM = {n: Human(c) for n, c in CTRL.items()}
PC, JC, AC, BC = CTRL["Pris"], CTRL["Judge"], CTRL["GuardA"], CTRL["GuardB"]
HP, HJ, HA, HB = HUM["Pris"], HUM["Judge"], HUM["GuardA"], HUM["GuardB"]
exec(open(HERE + "/lib_pose.py").read())
SW = 609.5      # the island switch (court -> cell)

def key_frac(obj_or_pb, path, f, value=None):
    if value is not None: setattr(obj_or_pb, path, value)
    obj_or_pb.keyframe_insert(path, frame=f)

def constant_around(rig, f_lo, f_hi):
    """make every key of rig in [f_lo, f_hi] CONSTANT (teleports)"""
    ad = rig.animation_data
    if not ad or not ad.action: return
    for fc in iter_fcurves(ad.action):
        for kp in fc.keyframe_points:
            if f_lo - 0.01 <= kp.co.x <= f_hi + 0.01: kp.interpolation = 'CONSTANT'

def seat(H, C_, f, pos, yaw, flex=0.0, side=0.0, feet=None, floor=0.0, twist=0.0, head=None):
    H.key_root(f, Vector(pos), yaw=yaw, flex=flex, side=side)
    if feet:
        pts = {s: Vector((feet[s][0], feet[s][1], floor + C_.BN["foot." + s].head_local.z)) for s in "LR"}
        plant_feet(C_, f, pts, yaw)
    key_spine(C_, f, flex=0.0 if flex == 0 else 0.0, twist=twist)

def knee_point(rig, s):
    fs_ = Wh(rig, "lowerleg01." + s); return fs_

def eyes_mid(rig):
    return (Wh(rig, "eye.L") + Wh(rig, "eye.R")) / 2

# ================================================================== COURT (frames 1 .. 609)
JPOS = Vector((X0, 1.80, 0.96 + 0.085))
JFEET = {"L": (X0 + 0.14, 1.36), "R": (X0 - 0.14, 1.36)}
PPOS_CT = Vector((X0, -1.25, 0.0))
P_HEAD_CT = Vector((X0, -1.30, 1.68))
J_HEAD = Vector((X0, 1.70, 1.66))
for f, fl in ((1, 12), (40, 10), (150, 8), (210, 16), (330, 12), (400, 18), (470, 14), (609, 12)):
    HJ.key_root(f, JPOS + Vector((0, -0.02 * fl / 10, 0)), yaw=0, flex=fl * 0.4)
    pts = {s: Vector((JFEET[s][0], JFEET[s][1], 0.45 + JC.BN["foot." + s].head_local.z)) for s in "LR"}
    plant_feet(JC, f, pts, 0)
    key_spine(JC, f, flex=fl * 0.4)                 # less lean: his chest stays off the desk top
# gavel: origin = grip point; local -Y = toward the head; local X = head axis. Rest: head on the block, handle toward +Y
GAVEL = O["Gavel"]; BLOCK = O["SoundBlock"]
DESK_Z = 1.225
G_YAW = 55.0                                                    # handle turned toward his right hand: the gavel reads as a T from the front
G_HEAD = Vector((X0 - 0.25, 1.42, DESK_Z + 0.035 + 0.066))   # within an elbow-bent reach of his right shoulder
G_REST = G_HEAD + Matrix.Rotation(math.radians(G_YAW), 3, 'Z') @ Vector((0, 0.20, 0))
R_BASE = Matrix.Rotation(math.radians(-90), 4, 'Y')
def gavel_M(lift, ang):
    """lift: grip height above rest (m); ang: head raised about the grip (deg)"""
    p = G_REST + Vector((0.0, 0.0, lift))
    return Matrix.Translation(p) @ Matrix.Rotation(math.radians(G_YAW), 4, 'Z') @ Matrix.Rotation(math.radians(-ang), 4, 'X') @ R_BASE
GKEYS = [(-10, 0.07, 36), (-6, 0.05, 26), (-2, 0.012, 4), (-1, 0.0, 0), (3, 0.008, 6), (7, 0.0, 0), (60, 0.0, 0),
         (180, 0.0, 0), (200, 0.05, 20), (215, 0.0, 0), (230, 0.0, 0), (609, 0.0, 0)]
# grip relation: gavel handle across the palm (wrap), head on the index side
M_wrap = wrap_rel(JUDGE, "R", handle_local=Vector((0, 0, 0)))
R_G = Matrix(((0, -1, 0), (0, 0, -1), (1, 0, 0))).to_4x4()
RKH_G = M_wrap @ R_G
clear_keys_at(JUDGE, CAL)
for f, lift, ang in GKEYS:
    Kw = gavel_M(lift, ang); key_basis(GAVEL, f, Kw)
    key_prop_hand(JC, "R", f, Kw, RKH_G, pose="wrap_grip", pole=Vector((X0 - 0.75, 1.75, 0.95)))
set_interp(GAVEL, 'BEZIER')
# second gavel strike at "executed" (200-215) is a small tap; then the hand rests on the gavel
for f in (1, 60, 200, 400, 609):
    fs(f)
    surface_hand(JC, "L", f, Vector((X0 + 0.28, 1.32, DESK_Z + 0.0)), Vector((-0.15, -1, 0)).normalized(), pose="flat_palm",
                 pole=Vector((X0 + 0.75, 1.80, 0.95)), skin=0.017, normal=(0, 0, -1))
# judge face: stern, speaking on his beats
for f in range(1, 610, 30): look_at(JC, f, P_HEAD_CT + Vector((0.03 * math.sin(f / 40), 0, 0)), blend=0.9)
key_face(JUDGE, 1, brow=-0.7, squint=0.3); key_face(JUDGE, 609, brow=-0.7, squint=0.3)
for f0, f1 in ((150, 330), (395, 470)):
    for f in range(f0, f1, 14):
        key_face(JUDGE, f, brow=-0.7, squint=0.35, jaw=0.0)
        key_face(JUDGE, f + 7, brow=-0.6, squint=0.35, jaw=0.45 + 0.2 * random.random())
    key_face(JUDGE, f1, brow=-0.7, squint=0.3)
blinks(JUDGE, [90, 300, 520])

# prisoner at the dock: stands facing the judge (+Y); flinches at the slam, then listens in fear
for f, fl, dz, sd in ((1, 2, 0.0, 0), (10, -7, 0.01, 2), (18, 5, -0.02, -1), (30, 2, 0.0, 0), (120, 3, 0.0, 0), (250, 6, -0.01, 0),
                      (400, 4, 0.0, 1), (609, 5, 0.0, 0)):
    stand(HP, PC, f, PPOS_CT + Vector((0, -0.02 * (fl < 0), 0)), 180, flex=fl, side=sd, dz=dz)
    key_spine(PC, f, flex=fl)
for f in (1, 10, 18, 30, 120, 250, 400, 609):
    for s in "LR": hang_hand(PC, s, f, swing=0.02, out=0.02, bend=0.12)
for f in range(1, 610, 24): look_at(PC, f, J_HEAD, blend=1.0)
key_head(PC, 12, 0, -9); key_head(PC, 18, 0, -4)
key_face(PRIS, 1, brow=0.4); key_face(PRIS, 12, brow=0.9, jaw=0.3); key_face(PRIS, 30, brow=0.8, jaw=0.08)
key_face(PRIS, 130, brow=0.85, jaw=0.15); key_face(PRIS, 140, brow=0.85, jaw=0.0)     # a swallow
key_face(PRIS, 420, brow=0.9, jaw=0.1); key_face(PRIS, 609, brow=0.7, jaw=0.0)
blinks(PRIS, [60, 230, 380, 560])

# ================================================================== CELL (609.5 .. END)
COT_SEAT = 0.495
P_SEAT = Vector((-0.35, 1.22, COT_SEAT + 0.112))   # seated ON the mattress, not into it
P_FEET = {"L": (-0.22, 0.80), "R": (-0.48, 0.80)}
CAL_CARD = {d: O["CCAL_" + d] for d in ("MON", "TUE", "WED", "THU", "FRI")}
def card_c(d): return Vector(CAL_CARD[d]["rest"][0][3:4] + CAL_CARD[d]["rest"][1][3:4] + CAL_CARD[d]["rest"][2][3:4]) if False else \
    Vector((CAL_CARD[d]["rest"][0][3], CAL_CARD[d]["rest"][1][3], CAL_CARD[d]["rest"][2][3]))

def p_seated(f, flex=6, back=0.0, side=0.0, twist=0.0, dz=0.0):
    pos = P_SEAT + Vector((0, back, dz))
    HP.key_root(f, pos, yaw=0, flex=flex * 0.35 - back * 60, side=side)
    pts = {s: Vector((P_FEET[s][0], P_FEET[s][1], PC.BN["foot." + s].head_local.z)) for s in "LR"}
    plant_feet(PC, f, pts, 0)
    key_spine(PC, f, flex=flex, twist=twist)

def hands_on_knees(f, inset=0.0):
    fs(f)
    for s in "LR":
        k = Wh(PRIS, "lowerleg01." + s)
        P = k + Vector((0, 0.06 + inset, 0.055))
        sg = 1 if s == "L" else -1
        surface_hand(PC, s, f, P, Vector((0.0, -1, -0.25)).normalized(), pose="relaxed",
                     pole=k + Vector((0.45 * sg, 0.45, 0.1)), skin=0.012, normal=(0, 0, -1))

# teleport into the cell at SW: key court pose at 609, cell pose at 609.5 (both CONSTANT)
P_FRAMES = [610, 700, 769, 869, 944, 1050, 1194, 1300, 1369, 1430, 1494, 1600, 1669, 1740, 1769, 1830, 1894, 1944, 2000,
            2100, 2169, 2244, 2319, 2400, 2470]
LEAN = {610: 8, 700: 14, 769: 18, 869: 20, 944: 22, 1050: 20, 1194: 24, 1300: 18, 1369: 16, 1430: 8, 1494: 12, 1600: 16,
        1669: 18, 1740: 20, 1769: 20, 1830: 18, 1894: 16, 1944: 10, 2000: 12, 2100: 16, 2169: 14, 2244: 12, 2319: 10, 2400: 8, 2470: 6}
for f in P_FRAMES:
    p_seated(f, flex=LEAN[f], twist=-8 if f >= 769 else 0)
POINT0, POINT1 = 1730, 1830
for f in P_FRAMES:
    if POINT0 - 20 <= f <= POINT1 + 20: continue
    hands_on_knees(f)
# the point at THU (1745-1820): right arm out to his right toward the card, open space, elbow slightly bent
hands_on_knees(POINT0 - 15)
for f, u in ((POINT0 + 15, 1.0), (POINT1 - 10, 1.0)):
    fs(f)
    sh = Wh(PRIS, "upperarm01.R"); tgt = card_c("THU")
    d = (tgt - sh).normalized(); Wp = sh + d * 0.40 + Vector((0, 0, -0.07))     # shorter reach: the elbow stays bent
    apply_pose(PRIS, "R", "point", f)
    HP.key_hand("R", f, Wp, d, Vector((0, 0, -1)), pole=sh + Vector((0.0, 0.35, -0.35)))
hands_on_knees(POINT1 + 15)
fs(POINT0); hands_on_knees(POINT0, inset=0.0)
# head: tracks the card that matters
LOOK = [(610, "WED"), (700, "FRI"), (769, "THU"), (869, "THU"), (944, "FRI"), (1194, "FRI"), (1369, "FRI"), (1494, "FRI"), (1600, "WED"),
        (1669, "WED"), (1769, "THU"), (1944, "THU"), (2100, "WED"), (2169, "WED"), (2244, "TUE"), (2319, "MON"), (2400, "WED"), (2470, "THU")]
for f, d in LOOK:
    look_at(PC, f, card_c(d), limit=(80, 40))
FACE_C = [(610, dict(brow=-0.2, squint=0.3)), (744, dict(brow=-0.5, squint=0.5)), (869, dict(brow=-0.4, squint=0.4)), (1194, dict(brow=0.3, squint=0.1)),
          (1369, dict(smile=0.5, squint=0.3)), (1494, dict(brow=-0.4, squint=0.4)), (1769, dict(brow=0.2)), (1944, dict(smile=0.6, squint=0.3)),
          (2169, dict(smile=0.4)), (2394, dict(smile=0.7, squint=0.2))]
for f, kw in FACE_C: key_face(PRIS, f, **kw)
blinks(PRIS, [800, 1000, 1250, 1480, 1700, 1990, 2280])
constant_around(PRIS, 609, 610)

# ---- beat 9 (2494-2719): sits back against the wall, hands behind his head, smug
RECL0, RECL1 = 2494, 2560
def p_recline(f):
    pos = P_SEAT + Vector((0, 0.17, -0.005))
    HP.key_root(f, pos, yaw=0, flex=-14)
    pts = {s: Vector((P_FEET[s][0], P_FEET[s][1] + 0.02, PC.BN["foot." + s].head_local.z)) for s in "LR"}
    plant_feet(PC, f, pts, 0)
    key_spine(PC, f, flex=-6)
p_seated(RECL0, flex=6); hands_on_knees(RECL0)
for f in (RECL1, 2640, 2719, 2800, 2840):
    p_recline(f)
def hands_relaxed_recline(f):
    fs(f)
    for s in "LR":                                     # both hands resting on his thighs, elbows out to the sides
        sg = 1 if s == "L" else -1
        k = Wh(PRIS, "lowerleg01." + s); th = Wh(PRIS, "upperleg01." + s).lerp(k, 0.62) + Vector((0, 0, 0.075))
        apply_pose(PRIS, s, "relaxed", f)
        place_hand(PRIS, s, f, th, Vector((0, 0, -1)), Vector((0.0, -1, -0.15)).normalized(), skin=0.012)
        key_pole(PC, s, f, th + Vector((0.45 * sg, -0.05, 0.25)))
def hands_behind_head(f):
    fs(f)
    hd = Wh(PRIS, "head"); up = (Wt(PRIS, "head") - hd).normalized()
    fwd = eyes_mid(PRIS) - hd; fwd = (fwd - up * fwd.dot(up)).normalized()
    for s in "LR":
        sg = 1 if s == "L" else -1
        lat = Vector((sg, 0, 0))
        P = hd + up * 0.085 - fwd * 0.135 + lat * 0.02          # palm on the back of the skull (hidden from the front)
        fdir = (-lat * 0.95 + up * 0.15).normalized()            # fingers toward the other hand
        apply_pose(PRIS, s, "flat_palm", f)
        place_hand(PRIS, s, f, P, fwd, (-lat - fwd * 0.3).normalized(), skin=0.014)
        key_pole(PC, s, f, hd + lat * 0.55 + up * 0.25 - fwd * 0.05)
fs(RECL0 + 20); hands_on_knees(RECL0 + 20)
for f in (RECL1 + 10, 2640, 2719, 2800, 2838):
    hands_relaxed_recline(f)
for f in (RECL1, 2640, 2719, 2800):
    look_at(PC, f, Vector((0.2, -1.5, 1.6)), limit=(40, 30), blend=0.7, base=(0, -8))
key_face(PRIS, RECL1, smile=0.45, squint=0.1); key_face(PRIS, 2719, smile=0.5, squint=0.15); key_face(PRIS, 2840, smile=0.4, squint=0.1)
eyes_closed(PRIS, 2610, 2660, ramp=10)

# ---- beat 10 (2844-3044): the door bangs; he jerks upright; the guards grab his arms and haul him up
BANG = wf("entered") - 22           # door starts at ~2847
DOOR = O["CellDoor"]
DOOR.rotation_mode = 'XYZ'
for f, a in ((1, 0), (BANG - 1, 0), (BANG, -4), (BANG + 5, -98), (BANG + 9, -92), (BANG + 13, -97), (BANG + 18, -95), (END, -95)):
    DOOR.rotation_euler = (0, 0, math.radians(a)); DOOR.keyframe_insert("rotation_euler", frame=f)
set_interp(DOOR, 'LINEAR')
corl = O["COR_Light"].data; e0 = corl.energy
for f, e in ((1, e0), (BANG, e0), (BANG + 3, 1400.0), (BANG + 12, 600.0), (BANG + 40, 260.0), (END, 260.0)):
    corl.energy = e; corl.keyframe_insert("energy", frame=f)
UP0 = BANG + 6
p_recline(UP0); hands_relaxed_recline(UP0)
p_seated(UP0 + 14, flex=-4); key_spine(PC, UP0 + 14, flex=-6)
hands_on_knees(UP0 + 16)
for f in (UP0 + 8, UP0 + 30, UP0 + 60):
    look_at(PC, f, Vector((1.4, -0.3, 1.6)), limit=(70, 30))
key_face(PRIS, UP0, smile=0.0, brow=0.9, jaw=0.35); key_face(PRIS, UP0 + 30, brow=1.0, jaw=0.25)

# guards: walk in from the corridor, stop at his sides, grab his upper arms
def path_fn(pts):
    fx = pchip([(f, p.x) for f, p in pts]); fy = pchip([(f, p.y) for f, p in pts])
    return lambda f: Vector((fx(f), fy(f), 0.0))
def yaw_fn(pts):
    fy = pchip([(f, y) for f, y in pts]); return lambda f: fy(f)
GA0 = Vector((2.9, -0.10, 0)); GB0 = Vector((3.3, -0.45, 0))
GA_STOP = Vector((0.20, 0.98, 0)); GB_STOP = Vector((-0.92, 0.92, 0))
WALK0 = BANG + 4; ARR = wf("took") - 14
A_PTS = [(WALK0, GA0), (WALK0 + 30, Vector((1.35, -0.20, 0))), (ARR - 25, Vector((0.55, 0.55, 0))), (ARR, GA_STOP)]
B_PTS = [(WALK0 + 10, GB0), (WALK0 + 40, Vector((1.40, -0.30, 0))), (ARR - 25, Vector((-0.35, 0.40, 0))), (ARR, GB_STOP)]
def yaw_of(v): return math.degrees(math.atan2(v.x, -v.y))
def unwrap(seq):
    out = [seq[0]]
    for y in seq[1:]:
        while y - out[-1] > 180: y -= 360
        while y - out[-1] < -180: y += 360
        out.append(y)
    return out
P_SEATED_C = Vector((-0.35, 1.20, 0))
A_STOP_YAW = yaw_of(P_SEATED_C - GA_STOP); B_STOP_YAW = yaw_of(P_SEATED_C - GB_STOP)
for H, C_, rig, pts, stop_yaw, start in ((HA, AC, GA, A_PTS, A_STOP_YAW, GA0), (HB, BC, GB, B_PTS, B_STOP_YAW, GB0)):
    pf = path_fn(pts)
    ks = [(f, yaw_of(pf(f + 2) - pf(f - 2))) for f in range(pts[0][0], pts[-1][0] - 8, 6)] + [(pts[-1][0], stop_yaw)]
    ys = unwrap([k[1] for k in ks]); yaws = [(k[0], y) for k, y in zip(ks, ys)]
    yf = yaw_fn(yaws)
    stand(H, C_, 1, start, yaws[0][1]); stand(H, C_, pts[0][0], start, yaws[0][1])
    H.walk(pf, yf, pts[0][0], ARR, stride=0.72, lean=5.0)
    for s in "LR":
        for f in range(pts[0][0], ARR + 1, 12):
            fs(f); hang_hand(C_, s, f, swing=0.06 * math.sin(f / 6.0) * (1 if s == "L" else -1), out=0.02, bend=0.15)
    blinks(rig, [pts[0][0] + 40, ARR + 60, ARR + 200])
    key_face(rig, pts[0][0], brow=-0.6, squint=0.3); key_face(rig, END, brow=-0.5, squint=0.3)

# he rises with them: seated -> standing over 2969..3010, his feet stay; then shocked
RISE0, RISE1 = wf("took") + 8, wf("away") + 6
P_STAND = Vector((-0.35, 0.92, 0.0))
p_seated(RISE0, flex=-2)
hands_on_knees(RISE0)                                  # hands stay on his knees until he is up (never at the crotch)
HP.key_root(RISE0 + 14, P_SEAT + Vector((0, -0.12, 0.10)), yaw=0, flex=22)
key_spine(PC, RISE0 + 14, flex=20)
stand(HP, PC, RISE1, P_STAND, 0, flex=-2)
key_spine(PC, RISE1, flex=-4)
for f in (RISE0 + 14,):
    pts = {s: Vector((P_FEET[s][0], P_FEET[s][1], PC.BN["foot." + s].head_local.z)) for s in "LR"}
    plant_feet(PC, f, pts, 0)

def guard_grip(f, which):
    """guard hand palm on the prisoner's upper arm (outer side), fingers wrapping round the front"""
    fs(f)
    s_p = "L" if which == "A" else "R"          # GuardA holds his LEFT arm, GuardB his RIGHT
    a0 = Wh(PRIS, "upperarm01." + s_p); a1 = Wt(PRIS, "upperarm02." + s_p) if "upperarm02." + s_p in PRIS.pose.bones else Wh(PRIS, "lowerarm01." + s_p)
    ax = (a1 - a0).normalized(); mid = a0.lerp(a1, 0.55)
    out = Vector((1, 0, 0)) if s_p == "L" else Vector((-1, 0, 0))
    out = (out - ax * out.dot(ax)).normalized()
    P = mid + out * 0.055
    g_side = "R" if which == "A" else "L"      # the guard's hand nearest to him
    ctrl = AC if which == "A" else BC; rig = GA if which == "A" else GB
    apply_pose(rig, g_side, "cup_hold", f)
    fdir = Vector((0, -1, 0)); fdir = (fdir - ax * fdir.dot(ax)).normalized()
    place_hand(rig, g_side, f, P, -out, (fdir * 0.8 - out * 0.2).normalized(), skin=0.013)
    sh = Wh(rig, "upperarm01." + g_side)
    key_pole(ctrl, g_side, f, (sh + P) / 2 + Vector((0, 0, -0.35)) + out * 0.25)
    return P

GRIP0 = ARR + 6
for which in "AB":
    ctrl = AC if which == "A" else BC; rig = GA if which == "A" else GB
    g_side = "R" if which == "A" else "L"; o_side = "L" if which == "A" else "R"
    fs(GRIP0 - 10); hang_hand(ctrl, g_side, GRIP0 - 10, bend=0.2)
    for f in range(GRIP0, 3138, 4):
        guard_grip(f, which)
    for f in range(ARR, 3150, 16):
        fs(f); hang_hand(ctrl, o_side, f, swing=0.05 * math.sin(f / 7.0 + 1.5), bend=0.15)
# guards' bodies during the rise: a small pull back + lean; stand planted
for H, C_, rig, stop, yw in ((HA, AC, GA, GA_STOP, A_STOP_YAW), (HB, BC, GB, GB_STOP, B_STOP_YAW)):
    for f, fl in ((ARR + 1, 6), (RISE0, 12), (RISE0 + 14, 18), (RISE1, 4), (3140, 4)):
        stand(H, C_, f, stop, yw, flex=fl); key_spine(C_, f, flex=fl)
    for f in range(ARR, 3150, 30): look_at(C_, f, eyes_mid(PRIS) if False else P_STAND + Vector((0, 0, 1.6)), blend=0.8)

# shocked (3044-3144): brows up, eyes wide, mouth open
SH0 = wf("He", 1) if False else 3044
for f, kw in ((RISE1, dict(brow=1.0, jaw=0.5)), (SH0 + 20, dict(brow=1.0, jaw=0.75)), (SH0 + 70, dict(brow=1.0, jaw=0.6)), (3150, dict(brow=0.9, jaw=0.4))):
    key_face(PRIS, f, **kw)
for f in (RISE1, SH0, SH0 + 50, 3140):
    look_at(PC, f, Vector((-0.4, -1.4, 1.7)), limit=(50, 30), blend=0.8)
for f in (RISE1, SH0 + 60, 3140):
    for s in "LR": hang_hand(PC, s, f, swing=0.03, out=0.06, bend=0.25)

# beat 12-13 (3144-END): the guards HOLD him by the cot (no walk-out, no cut); he turns his head to stare at the wall
# where WED re-forms and is stamped. The camera keeps his head/shoulder in frame to the last frame.
for f, fl in ((3150, -2), (3300, -1), (3450, 1), (3600, 2), (3720, -3), (END, -1)):
    stand(HP, PC, f, P_STAND, 0, flex=fl); key_spine(PC, f, flex=fl, twist=-10 if f >= 3300 else -4)
    for s in "LR": hang_hand(PC, s, f, swing=0.03, out=0.07, bend=0.25)
for f in (3170, 3260, 3400, 3550, 3700, END):
    look_at(PC, f, card_c("WED") + Vector((0, 0, 0.02 * math.sin(f / 40.0))), limit=(80, 30), blend=0.9)
for f, kw in ((3200, dict(brow=0.7, jaw=0.2)), (3394, dict(brow=0.4, squint=0.3)), (3560, dict(brow=0.9, jaw=0.25)),
              (wf("surprising"), dict(brow=1.0, jaw=0.45)), (END, dict(brow=0.9, jaw=0.35))):
    key_face(PRIS, f, **kw)
blinks(PRIS, [3250, 3480, 3640])
for which in "AB":
    for f in range(3138, END + 1, 4):
        guard_grip(f, which)
for H, C_, rig, stop, yw in ((HA, AC, GA, GA_STOP, A_STOP_YAW), (HB, BC, GB, GB_STOP, B_STOP_YAW)):
    o_side = "L" if rig is GA else "R"
    for f, fl in ((3300, 5), (3500, 3), (3700, 6), (END, 4)):
        stand(H, C_, f, stop, yw, flex=fl); key_spine(C_, f, flex=fl)
    for f in range(3150, END + 1, 20):
        fs(f); hang_hand(C_, o_side, f, swing=0.03 * math.sin(f / 9.0), bend=0.15)
    for f in range(3150, END, 40): look_at(C_, f, P_STAND + Vector((0, 0, 1.6)), blend=0.7)

# guards before the walk-in: parked in the corridor out of view, and they are also parked there during the court
# ================================================================== the calendar cards
def card_world(d, isl="C"):
    c = O[("CCAL_" if isl == "C" else "TCAL_") + d]
    return Matrix([c["rest"][i] for i in range(4)])
SPIN0, SPIN1, SLAM = wf("complete") - 10, wf("surprise") + 4, wf("surprise") + 10
def key_card_spin(c, i):
    R0 = Matrix([c["rest"][k] for k in range(4)])
    c.rotation_mode = 'QUATERNION'
    turns = 3 + (i % 2)
    for f in range(SPIN0 - 6, SLAM + 8):
        if f < SPIN0: out, ang = 0.0, 0.0
        elif f < SPIN0 + 6: out, ang = 0.22 * smoothstep((f - SPIN0) / 6), 0.0
        elif f <= SPIN1:
            u = (f - SPIN0 - 6) / float(SPIN1 - SPIN0 - 6); out = 0.22
            ang = 360 * turns * (1 - (1 - u) ** 2.2)
        elif f <= SLAM: out, ang = 0.22 * (1 - smoothstep((f - SPIN1) / float(SLAM - SPIN1)) ** 1.5), 360 * turns
        else: out, ang = 0.0, 360 * turns
        ang += i * 0.0
        M = R0 @ Matrix.Translation((0, -out, 0)) @ Matrix.Rotation(math.radians(ang), 4, 'X')
        loc, q, s_ = M.decompose(); c.location = loc; c.rotation_quaternion = q
        c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_quaternion", frame=f)
    quat_continuity(c)
for i, d in enumerate(("MON", "TUE", "WED", "THU", "FRI")):
    for pre in ("TCAL_", "CCAL_"):
        key_card_spin(O[pre + d], i)

def kprop(o, name, f, v):
    o[name] = v; o.keyframe_insert('["%s"]' % name, frame=f)
CC = {d: O["CCAL_" + d] for d in ("MON", "TUE", "WED", "THU", "FRI")}
for d, c in CC.items():
    for nm in ("burn", "glow", "cold"): kprop(c, nm, 1, 0.0)
# glow story
def glow_set(f, vals, cold=None):
    for d, c in CC.items():
        kprop(c, "glow", f, vals.get(d, 0.0)); kprop(c, "cold", f, (cold or {}).get(d, 0.0))
glow_set(630, {d: 0.0 for d in CC})
glow_set(wf("Thursday", 1) - 10, {d: 0.0 for d in CC})
glow_set(wf("Thursday", 1) + 6, {d: 0.0 for d in CC}, cold={"THU": 1.5})
glow_set(wf("Friday", 1) - 6, {d: 0.0 for d in CC}, cold={"THU": 0.6})
glow_set(wf("Friday", 1) + 6, {"FRI": 2.5})
glow_set(wf("know") , {"FRI": 3.0})
glow_set(wf("Friday", 2) - 4, {"FRI": 3.5})
glow_set(wf("Wednesday", 1) - 8, {})
glow_set(wf("Wednesday", 1) + 6, {}, cold={"WED": 1.5})
glow_set(wf("Thursday", 2) - 6, {}, cold={"WED": 0.4})
glow_set(wf("Thursday", 2) + 6, {"THU": 3.0})
glow_set(wf("Thursday", 3) + 30, {"WED": 1.2, "TUE": 0.8, "MON": 0.6})
glow_set(2470, {"WED": 0.0, "TUE": 0.0, "MON": 0.0})
glow_set(3394, {"WED": 0.0})
glow_set(3600, {"WED": 0.8})
glow_set(END, {"WED": 0.4})
BURN = {"FRI": (wf("Friday", 2) + 2, 70), "THU": (wf("Thursday", 3) + 4, 60), "WED": (wf("worked") , 55), "TUE": (wf("through"), 50),
        "MON": (wf("until", 3) - 10, 55)}
for d, (b0, dur) in BURN.items():
    c = CC[d]; kprop(c, "burn", b0, 0.0); kprop(c, "burn", b0 + dur, 1.0)
    if d != "WED": kprop(c, "burn", END, 1.0)
    vis(c, 1, True); vis(c, b0 + dur + 2, False)
    for ch in c.children: vis(ch, 1, True); vis(ch, b0 + dur * 0.4, False)
# WED re-forms (3420-3600) and the stamp slams at "surprising"
RE0, RE1 = 3540, 3745             # WED re-forms in the two-shot
cw = CC["WED"]; kprop(cw, "burn", RE0, 1.0); kprop(cw, "burn", RE1, 0.0); kprop(cw, "burn", END, 0.0)
vis(cw, RE0 - 1, True)
STAMP = O["StampSurprise"]; ST = wf("again") + 26          # slams right after the last word
vis(STAMP, 1, False); vis(STAMP, ST, True)
for f, s_ in ((ST, 2.7), (ST + 4, 1.06), (ST + 7, 1.19), (ST + 10, 1.15), (END, 1.15)):
    STAMP.scale = (s_, s_, s_); STAMP.keyframe_insert("scale", frame=f)
# card light (one point light riding the active card) + the burn flashes
CL = bpy.data.lights.new("CardFX", 'POINT'); CL.shadow_soft_size = 0.08; CLO = bpy.data.objects.new("CardFX", CL); sc.collection.objects.link(CLO)
CLO["island"] = "SET_CELL"
def cardfx(f, d, energy, col):
    CLO.location = card_c(d) + Vector((0.40, 0, 0.0)); CLO.keyframe_insert("location", frame=f)
    CL.energy = energy; CL.keyframe_insert("energy", frame=f); CL.color = col; CL.keyframe_insert("color", frame=f)
cardfx(1, "WED", 0.0, (1, 0.6, 0.3)); cardfx(630, "WED", 4.0, (1, 0.7, 0.4))
cardfx(wf("Thursday", 1), "THU", 12.0, (0.4, 0.6, 1.0)); cardfx(wf("Friday", 1) - 2, "THU", 6.0, (0.4, 0.6, 1.0))
cardfx(wf("Friday", 1) + 4, "FRI", 25.0, (1.0, 0.55, 0.2))
for d, (b0, dur) in BURN.items():
    cardfx(b0 - 3, d, 6.0, (1.0, 0.5, 0.15)); cardfx(b0 + 6, d, 22.0, (1.0, 0.4, 0.08)); cardfx(b0 + dur - 10, d, 12.0, (1.0, 0.35, 0.06))
    cardfx(b0 + dur + 8, d, 6.0, (1.0, 0.4, 0.1))
cardfx(2500, "MON", 3.0, (1.0, 0.4, 0.1)); cardfx(2700, "MON", 0.0, (1.0, 0.4, 0.1))
cardfx(RE0, "WED", 0.0, (1.0, 0.5, 0.2)); cardfx(RE0 + 60, "WED", 25.0, (1.0, 0.5, 0.2)); cardfx(RE1, "WED", 10.0, (1.0, 0.75, 0.5))
cardfx(ST, "WED", 8.0, (1.0, 0.75, 0.5)); cardfx(ST + 2, "WED", 18.0, (1.0, 0.5, 0.35)); cardfx(ST + 20, "WED", 6.0, (1.0, 0.75, 0.55))
set_interp(CLO, 'LINEAR');
if CL.animation_data and CL.animation_data.action:
    for fc in iter_fcurves(CL.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

# ================================================================== island visibility (lights + sets): court until SW, cell after
def isl_vis(isl, on_ranges):
    for o in [o for o in O if o.get("island") == isl]:
        if o.type == 'LIGHT':
            e = o.data.energy
            o.data.energy = e if on_ranges == "court" else 0.0; o.data.keyframe_insert("energy", frame=1)
            o.data.energy = e if on_ranges == "court" else 0.0; o.data.keyframe_insert("energy", frame=609)
            o.data.energy = 0.0 if on_ranges == "court" else e; o.data.keyframe_insert("energy", frame=SW)
            if o.data.animation_data:
                for fc in iter_fcurves(o.data.animation_data.action):
                    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
isl_vis("SET_COURT", "court")
for n in ("CELL_Moon", "CELL_Fill", "CELL_Rim", "CELL_CalFill", "COR_Light"):
    O[n].data.energy  # keep the cell lights on all the time (the court is walled; no leak at 30 m)
# night -> dawn in the cell
MORN = wf("Wednesday", 2)
sun = O["DawnSun"].data
for f, e in ((1, 0.0), (MORN - 30, 0.0), (MORN + 20, 7.0), (END, 7.0)):
    sun.energy = e; sun.keyframe_insert("energy", frame=f)
moon = O["CELL_Moon"].data
for f, e in ((1, 140), (MORN - 30, 140), (MORN + 20, 30), (END, 30)):
    moon.energy = e; moon.keyframe_insert("energy", frame=f)
skym = bpy.data.materials["M_CellSky"]; ramp = [n for n in skym.node_tree.nodes if n.type == 'VALTORGB'][0]
for f, (bot, top) in ((1, ((0.05, 0.10, 0.45), (0.01, 0.02, 0.15))), (MORN - 30, ((0.05, 0.10, 0.45), (0.01, 0.02, 0.15))),
                      (MORN + 20, ((1.0, 0.55, 0.20), (0.45, 0.65, 1.0)))):
    ramp.color_ramp.elements[0].color = (*bot, 1); ramp.color_ramp.elements[1].color = (*top, 1)
    ramp.color_ramp.elements[0].keyframe_insert("color", frame=f); ramp.color_ramp.elements[1].keyframe_insert("color", frame=f)
dust = bpy.data.materials["M_Dust"].node_tree.nodes["Principled Volume"].inputs["Density"]
for f, v in ((1, 0.010), (MORN - 30, 0.010), (MORN + 20, 0.018), (END, 0.014)):   # no milky haze
    dust.default_value = v; dust.keyframe_insert("default_value", frame=f)
ctsun = O["CT_Sun"].data
for f, e in ((1, ctsun.energy), (609, ctsun.energy), (SW, 0.0)):
    ctsun.energy = e; ctsun.keyframe_insert("energy", frame=f)
for fc in iter_fcurves(ctsun.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
# volumes: hide the court dust after SW and the cell dust before
vis(O["CT_Dust"], 1, True); vis(O["CT_Dust"], 610, False)
vis(O["CELL_Dust"], 1, False); vis(O["CELL_Dust"], 610, True)
# guards are parked in the corridor before the bang
for H, C_, p in ((HA, AC, GA0), (HB, BC, GB0)):
    stand(H, C_, 1, p, -90)

for r in (PRIS, JUDGE, GA, GB):
    n = quat_continuity(r); log("quatfix", r.name, n)
sc["LOG"] = len(LOG)
# ================================================================== camera, FX, VO
exec(open(HERE + "/lib_build.py").read())
exec(open(HERE + "/02b_fx.py").read())
if os.path.exists(HERE + "/02c_camera.py"):
    exec(open(HERE + "/02c_camera.py").read())
for o_ in O:
    for m_ in getattr(o_, "modifiers", []):
        if m_.type == 'SUBSURF': m_.show_viewport = True
open(OUT + ".log.txt", "w").write("\n".join(LOG))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("ANIM_OK", OUT)
