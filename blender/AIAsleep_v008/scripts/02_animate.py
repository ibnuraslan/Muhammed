"""AIAsleep v008 stage B: the seat fitted to him, his driving and acting, the screen states and lights, the scrolling
road, the macro eye (lids, cutter, AI overlay), the ONE camera (no cuts; two short scan flashes change the set), VO.
blender -b a.blend --python 02_animate.py -- <vo.mp3> <out.blend> [block]
Built to the client's VO from the start (AIAsleep v007 VO, frames 1-2040). Beat frames = 1 + round(word_start * 60):
  1 'As he drove' | 193 'flashed red' | 353 'He was confused' | 523 'so he sat up straighter' | 720 'Nothing worked'
  822 'forced his eyes wide open' | 948 'The second he relaxed' | 1038 'alarm' | 1136 'twenty times' | 1290 'You see'
  1490 'But he had natural eye folds' | 1777 'covers part of the iris' | 1872 'so the AI thought' | 2040 end"""
import bpy, sys, math, random, os
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read())
exec(open(PIPE + "/hand_poses.py").read())
exec(open(HERE + "/lib_anim.py").read())
exec(open(HERE + "/lib_build.py").read())
args = sys.argv[sys.argv.index("--") + 1:]
VO, OUT = args[0], args[1]
BLOCK = len(args) > 2 and args[2] == "block"
random.seed(29)
END = 2040
SW1, SW2 = 1300, 1878           # set switches (inside the scan flashes): cabin -> macro eye, macro -> cabin
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print("LOG", s)
O = bpy.data.objects
MR, MBD, CL = O["Man"], O["Man.body"], O["Man.clothes"]
HAIR = O["Man.short02"]
RIM, WHEEL = O["CB_WheelRim"], O["SteeringWheel"]
MX = Vector((30.0, 0.0, 0.0))
R = math.radians

# ================================================================== rig
CT = make_human_ctrl(MR)
add_hand_limits(MR)
for pb in MR.pose.bones: pb.rotation_mode = 'QUATERNION'
for s in "LR":
    lo = MR.pose.bones["lowerarm01." + s]; lo.use_ik_limit_x = True; lo.ik_min_x = R(-40); lo.ik_max_x = R(145)
H = Human(CT)
def key_pole(s, f, target, kind="elbow"):
    n = ("Pole_elbow." if kind == "elbow" else "Pole_knee.") + s; pb = CT.PB[n]
    pb.location = CT.rest(n).to_3x3().inverted() @ (Vector(target) - CT.BN[n].head_local)
    pb.keyframe_insert("location", frame=f, group=n)
def key_spine(f, flex=0.0, twist=0.0, side=0.0):
    for n, w in Human.SPINE_W.items():
        CT.key_rot(n, f, [("X", flex * w), ("Y", side * w), ("Z", twist * w)])
_HS = {}
def head_signs():
    if _HS: return _HS["s"]
    pb = MR.pose.bones["head"]; q0 = pb.rotation_quaternion.copy(); upd()
    e0 = Wh(MR, "eye.L"); out = {}
    for ax, i in (("X", 0), ("Z", 2)):
        pb.rotation_quaternion = Quaternion(Vector([1 if k == i else 0 for k in range(3)]), R(10)); upd()
        out[ax] = Wh(MR, "eye.L") - e0; pb.rotation_quaternion = q0; upd()
    _HS["s"] = (1 if out["X"].z < 0 else -1, 1 if out["Z"].x > 0 else -1)
    return _HS["s"]
def key_head(f, yaw, pitch, roll=0.0):
    """yaw +: toward his own left (+X, the driver window); pitch +: look down"""
    sx, sz = head_signs()
    for n, w in (("neck01", 0.25), ("neck02", 0.25), ("neck03", 0.2), ("head", 0.3)):
        CT.key_rot(n, f, [("X", sx * pitch * w), ("Y", roll * w), ("Z", sz * yaw * w)])

# ---- seated: pelvis on the seat, reclined, feet on the floor at the pedals
PELVIS = Vector((0.0, 0.24, 0.415))
def sit(f, recline=-9.0, dz=0.0, dy=0.0, side=0.0):
    H.key_root(f, PELVIS + Vector((0, dy, dz)), yaw=0.0, flex=recline, side=side)
    for s, sg in (("L", 1), ("R", -1)):
        a = CT.BN["foot." + s].head_local
        tgt = Vector((sg * 0.13, -0.40, 0.075))
        M = Matrix.Translation(tgt) @ Matrix.Rotation(R(-14), 4, 'X') @ Matrix.Translation(-a) @ CT.rest("IK_foot." + s)
        CT.key_world("IK_foot." + s, f, M)
        key_pole(s, f, Vector((sg * 0.20, -0.70, 1.10)), kind="knee")

# ================================================================== the seat, fitted to his body (built on the f1 pose)
sit(1); key_spine(1, flex=4.0); key_head(1, 0, 6)
upd(); fs(1)
def bvh_eval(obj):
    upd(); dg = bpy.context.evaluated_depsgraph_get(); e = obj.evaluated_get(dg); me = e.to_mesh(); Mw = obj.matrix_world
    b = BVHTree.FromPolygons([Mw @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); e.to_mesh_clear(); return b
BODY_B = bvh_eval(CL); SKIN_B = bvh_eval(MBD)
def back_extent(z, x=0.0):
    """y of the back surface of his body at height z (ray from behind, the clothes and the body)"""
    best = None
    for b in (BODY_B, SKIN_B):
        h = b.ray_cast(Vector((x, 1.5, z)), Vector((0, -1, 0)), 3.0)
        if h[0] is not None and (best is None or h[0].y > best): best = h[0].y
    return best
def under_extent(y, x=0.0):
    best = None
    for b in (BODY_B, SKIN_B):
        h = b.ray_cast(Vector((x, y, -0.5)), Vector((0, 0, 1)), 3.0)
        if h[0] is not None and (best is None or h[0].z < best): best = h[0].z
    return best
def low_under(ys):
    return min(z for z in (under_extent(y, x) for y in ys for x in (-0.14, -0.09, -0.04, 0.0, 0.04, 0.09, 0.14)) if z is not None)
M_SEAT = bpy.data.materials["M_SeatLeather"]; M_SEAT_IN = mat("M_SeatInsert", (0.20, 0.045, 0.012), rough=0.45, coat=0.15)
C_CAB = bpy.data.collections["CABIN"]
def sbox(name, size, loc, m, rot=(0, 0, 0), bevel=0.04):
    o = box(name, size, loc, m, bevel=bevel, rot=rot)
    for c in list(o.users_collection): c.objects.unlink(o)
    C_CAB.objects.link(o); return o
# the cushion is built in 10 cm sections along y, each topped 6 mm under the lowest body point above it (seat and thighs)
SECT = []
last = None
for k in range(7):
    y0 = -0.06 + 0.10 * k
    try: z_ = low_under((y0 + 0.02, y0 + 0.05, y0 + 0.08)) - 0.006
    except ValueError: z_ = None
    if z_ is None or z_ > 0.55: z_ = last
    SECT.append((y0, z_)); last = z_
SECT = [(y0, z_ if z_ is not None else SECT[-1][1]) for y0, z_ in SECT]
log("seat sections", [(round(a_, 2), round(b_, 3)) for a_, b_ in SECT])
for k, (y0, z_) in enumerate(SECT):
    z_ -= 0.02 if k < 2 else (0.01 if k == 3 else 0.0)       # the front edge sits a little lower: thighs move over it
    sbox("SEAT_Cushion%d" % k, (0.52, 0.104, 0.14), (0.0, y0 + 0.05, z_ - 0.07), M_SEAT, bevel=0.025)
CUSH_TOP = SECT[-1][1]
sbox("SEAT_Bolster", (0.07, 0.60, 0.08), (0.275, 0.26, CUSH_TOP - 0.01), M_SEAT_IN, bevel=0.03)
sbox("SEAT_BolsterR", (0.07, 0.60, 0.08), (-0.275, 0.26, CUSH_TOP - 0.01), M_SEAT_IN, bevel=0.03)
sbox("SEAT_Base", (0.40, 0.55, 0.20), (0.0, 0.26, min(z_ for _, z_ in SECT) - 0.24), bpy.data.materials["M_BlackPlastic"], bevel=0.02)
# backrest: reclined; its front face 8 mm behind the furthest-back point of his back between z 0.55 and 1.0
REC = R(16)
bdir = Vector((0, math.sin(REC), math.cos(REC)))           # up the backrest
nrm = Vector((0, -math.cos(REC), math.sin(REC)))            # backrest front normal (toward his back)
orig = Vector((0, 0.62, CUSH_TOP))
worst = -9
for z in [0.50 + 0.04 * k for k in range(14)]:
    for x in (-0.12, 0.0, 0.12):
        yb = back_extent(z, x)
        if yb is None: continue
        worst = max(worst, (Vector((x, yb, z)) - orig).dot(-nrm))
off = worst + 0.008
cen = orig - nrm * off - nrm * 0.06 + bdir * 0.33
sbox("SEAT_Back", (0.52, 0.12, 0.66), cen, M_SEAT, rot=(-REC, 0, 0))
sbox("SEAT_BackInsert", (0.30, 0.012, 0.50), orig - nrm * off - nrm * 0.004 + bdir * 0.30, M_SEAT_IN, rot=(-REC, 0, 0), bevel=0.005)
hz = Wh(MR, "head").z + 0.05
hy = max(back_extent(z) or -9 for z in (hz - 0.06, hz - 0.03, hz, hz + 0.03))
sbox("SEAT_Headrest", (0.26, 0.10, 0.18), (0.0, hy + 0.035 + 0.05, hz), M_SEAT, rot=(-R(8), 0, 0), bevel=0.04)
for k, dx in enumerate((-0.08, 0.08)):
    sbox("SEAT_HeadPost%d" % k, (0.012, 0.012, 0.12), (dx, hy + 0.09, hz - 0.13), bpy.data.materials["M_TrimAlu"], bevel=0.0)
log("backrest offset", round(off, 3), "headrest y", round(hy + 0.085, 3), "z", round(hz, 3))

# ================================================================== hands on the wheel (9 and 3), Child-Of free: IK keyed in wheel space
def rim_point(ang_deg):
    a_ = R(ang_deg); return WHEEL.matrix_world @ Vector((math.cos(a_) * 0.185, math.sin(a_) * 0.185, 0.0))
upd()
WN = (WHEEL.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()       # steering axis, toward the driver
GRIP = {"L": 0.0, "R": 180.0}                                               # his left hand at 3 o'clock (+X), right at 9
POSES["wheel_grip"] = dict(curl={2: (48, 52, 28), 3: (50, 54, 30), 4: (52, 56, 30), 5: (54, 58, 32)}, spread=0.0, thumb=("over_index2", 0.012))
FINGER_BONES = lambda s: [pb.name for pb in MR.pose.bones if pb.name.endswith("." + s) and (pb.name.startswith("finger") or pb.name.startswith("metacarpal"))]
def rim_clear(s, f):
    """min distance (m) of the finger/metacarpal bone axes of hand s to the rim surface, minus a 9 mm finger radius"""
    fs(f); worst = 9.0
    for n in FINGER_BONES(s):
        pb = MR.pose.bones[n]
        for t in (0.2, 0.6, 1.0):
            p_ = MR.matrix_world @ pb.head.lerp(pb.tail, t)
            worst = min(worst, _dist_to(RIM, p_) - 0.009)
    return worst
def grip(s, f):
    sx = 1 if s == "L" else -1
    appr = (Vector((-sx, 0, 0)) * 0.45 - WN * 0.89).normalized()            # palm meets the rim from behind and outside
    C = rim_point(GRIP[s]) - appr * 0.016                                   # the rim surface on the hand's side
    tang = (WHEEL.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
    fdir = tang.cross(appr).normalized()
    if fdir.dot(Vector((-sx, 0, 0))) < 0: fdir = -fdir                     # fingers wrap toward the wheel centre
    skin = 0.010; C = C - fdir * 0.035                                      # the rim lies across the finger roots
    for it in range(12):
        place_hand(MR, s, f, C, appr, fdir, skin=skin)
        fs(f); sh = Wh(MR, "upperarm01." + s); key_pole(s, f, sh + Vector((sx * 0.45, -0.05, -0.35)))
        apply_pose(MR, s, "wheel_grip", f)
        c_ = rim_clear(s, f)
        if c_ >= 0.002: break
        skin += -c_ + 0.0035
    return {"skin_mm": round(skin * 1000, 1), "clear_mm": round(c_ * 1000, 1)}
for s in "LR":
    log("grip", s, grip(s, 1))
fs(1)
for s in "LR":
    log("shoulder", s, tuple(round(x, 3) for x in Wh(MR, "upperarm01." + s)), "knee", tuple(round(x, 3) for x in Wh(MR, "lowerleg01." + s)), "eye", tuple(round(x, 3) for x in Wh(MR, "eye." + s)))
    log("elbow angle deg", s, round(math.degrees((Wh(MR, "upperarm01." + s) - Wh(MR, "lowerarm01." + s)).angle(Wh(MR, "wrist." + s) - Wh(MR, "lowerarm01." + s))), 1))

if BLOCK:
    sc.frame_set(1)
    open(os.path.join(os.path.dirname(OUT), "block_log.txt"), "w").write("\n".join(LOG))
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    print("BLOCK_DONE", OUT); raise SystemExit

# ================================================================== driving: the wheel makes small corrections, the hands ride with it
fs(1); upd()
W1 = WHEEL.matrix_world.copy()
IK1 = {s: (MR.matrix_world @ MR.pose.bones["IK_hand." + s].matrix).copy() for s in "LR"}
WROT0 = WHEEL.rotation_euler.copy()
def steer(f):
    return 2.2 * math.sin(2 * math.pi * f / 260.0) + 1.0 * math.sin(2 * math.pi * f / 97.0 + 1.3)
STEER_F = list(range(1, END + 1, 12)) + [END]
for f in STEER_F:
    WHEEL.rotation_mode = 'XYZ'
    q = Matrix.Rotation(R(steer(f)), 4, 'Z')
    WHEEL.matrix_world = Matrix.Translation(W1.translation) @ (W1.to_3x3().to_4x4() @ q)
    WHEEL.keyframe_insert("rotation_euler", frame=f); WHEEL.keyframe_insert("location", frame=f)
upd()
for f in STEER_F:
    fs(f); Wf = WHEEL.matrix_world.copy()
    for s in "LR":
        CT.key_world("IK_hand." + s, f, Wf @ W1.inverted() @ IK1[s])

# ================================================================== his acting (beats: see the docstring)
#   torso: (frame, recline deg, lift dz, forward dy, spine flex)
TORSO = [(1, -9, 0.0, 0.0, 4), (180, -9, 0.0, 0.0, 4), (200, -7, 0.003, -0.006, 6), (260, -8, 0.002, -0.004, 6),
         (353, -8, 0.001, 0.0, 5), (523, -8, 0.001, 0.0, 5), (545, -8, 0.001, 0.0, 7), (585, -6, 0.006, -0.012, -9), (620, -6, 0.006, -0.012, -10),
         (719, -6, 0.006, -0.012, -9), (760, -7, 0.004, -0.008, -3), (822, -7, 0.005, -0.010, -6), (900, -7, 0.005, -0.010, -5),
         (948, -7, 0.004, -0.006, 2), (1000, -8, 0.002, 0.0, 9), (1060, -8, 0.001, 0.0, 12), (1135, -8, 0.001, 0.0, 10),
         (1200, -8, 0.001, 0.0, 13), (1289, -8, 0.001, 0.0, 12), (1300, -8, 0.001, 0.0, 12),
         (1878, -8, 0.001, 0.0, 10), (1930, -8, 0.001, 0.0, 13), (1990, -8, 0.001, 0.0, 9), (END, -8, 0.001, 0.0, 9)]
tf = [pchip([(k[0], k[i]) for k in TORSO]) for i in range(1, 5)]
def breath(f): return 1.0 * math.sin(2 * math.pi * f / 230.0)
for f in list(range(1, END + 1, 10)) + [END]:
    sit(f, recline=tf[0](f), dz=tf[1](f), dy=tf[2](f))
    tw = 10.0 * math.sin(2 * math.pi * (f - 560) / 80.0) * smoothstep((f - 560) / 20.0) * (1 - smoothstep((f - 690) / 25.0)) if 540 < f < 730 else 0.0
    key_spine(f, flex=tf[3](f) + breath(f), twist=tw)
#   head: (frame, yaw +left/window, pitch +down, roll)
HEAD = [(1, 0, 4, 0), (40, -3, 3, 0), (75, 12, 2, -3), (105, 9, 3, -2), (135, -8, 5, 3), (160, 2, 4, 0), (193, 2, 4, 0), (205, -24, 8, -4), (260, -28, 9, -5), (290, -16, 4, 6), (315, -26, 8, -6), (340, -10, 3, 8),
        (353, -8, 2, 10), (380, -26, 8, 12), (405, -4, 0, -8), (430, -24, 7, 10), (455, 6, 1, -10), (480, -10, 4, 6), (505, 2, 2, -4), (523, 0, 3, 0),
        (560, 0, 4, 0), (585, 14, 5, -3), (610, -14, 5, 3), (635, 12, 4, -2), (660, -10, 5, 2), (690, 4, 4, 0), (719, 0, 4, 0),
        (735, -22, 6, 0), (790, -20, 5, 3), (822, -6, 2, 0), (850, -12, 2, 0), (900, -4, 3, 0), (948, 0, 3, 0),
        (990, -6, 3, 0), (1040, -24, 6, -4), (1075, -14, 0, 4), (1135, -4, 2, 0), (1170, 6, 6, -6), (1210, -4, 4, 3),
        (1250, -18, 5, 0), (1289, -20, 5, 0), (1300, -20, 5, 0),
        (1878, -20, 6, -3), (1910, -10, 8, 4), (1940, -2, 4, 0), (1980, 6, 2, -3), (2010, 0, 3, 0), (END, -2, 3, 0)]
hy_ = pchip([(k[0], k[1]) for k in HEAD]); hp_ = pchip([(k[0], k[2]) for k in HEAD]); hr_ = pchip([(k[0], k[3]) for k in HEAD])
for f in list(range(1, END + 1, 5)) + [END]:
    key_head(f, hy_(f), hp_(f), hr_(f))
#   face: (frame, smile, brow, jaw, squint)
FACE = [(1, 0.10, 0.0, 0.0, 0.0), (180, 0.10, 0.0, 0.0, 0.0), (200, -0.1, 0.9, 0.25, 0.0), (300, -0.15, 0.6, 0.12, 0.0),
        (353, -0.25, -0.7, 0.05, 0.3), (385, -0.35, 0.8, 0.25, 0.0), (410, -0.3, -0.9, 0.05, 0.4), (440, -0.2, 0.9, 0.30, 0.0), (470, -0.4, -0.8, 0.10, 0.3), (500, -0.1, 0.4, 0.15, 0.0),
        (560, 0.05, 0.4, 0.0, 0.0), (700, 0.1, 0.3, 0.0, 0.0), (735, -0.2, -0.6, 0.1, 0.2), (800, -0.25, -0.7, 0.05, 0.25),
        (822, 0.0, 1.0, 0.18, 0.0), (900, 0.15, 1.0, 0.15, 0.0), (948, 0.05, 0.3, 0.0, 0.0), (1000, -0.1, -0.2, 0.0, 0.1),
        (1040, -0.35, -0.9, 0.2, 0.3), (1080, -0.3, -0.6, 0.35, 0.1), (1135, -0.2, -0.5, 0.05, 0.2),
        (1200, -0.25, -0.7, 0.1, 0.25), (1289, -0.2, -0.6, 0.05, 0.2), (1878, -0.3, -0.7, 0.1, 0.25),
        (1930, -0.2, 0.2, 0.35, 0.0), (1975, 0.2, 0.3, 0.05, 0.0), (2010, 0.35, 0.25, 0.0, 0.05), (END, 0.35, 0.25, 0.0, 0.05)]
for f, sm, br, jw, sq in FACE:
    key_face(MR, f, smile=sm, brow=br, jaw=jw, squint=sq)
#   upper lids: base value (+1 = forced wide, 0 = his natural lid, -1 = closed) plus blinks (both eyes)
LID = [(1, 0.0), (815, 0.0), (830, 1.0), (940, 1.0), (962, 0.0), (END, 0.0)]
BLINK = [40, 150, 290, 470, 640, 760, 1010, 1100, 1190, 1250, 1905, 1995]
lidf = pchip(LID)
def key_lids(f, v):
    for s in "LR":
        b = "orbicularis03." + s; pb = MR.pose.bones[b]
        q = nudge_q(MR, b, Vector((0, 0, -1)), 26) if v < 0 else nudge_q(MR, b, Vector((0, 0, 1)), 11)
        pb.rotation_quaternion = Quaternion().slerp(q, abs(v)); pb.keyframe_insert("rotation_quaternion", frame=f)
lid_frames = sorted(set([k[0] for k in LID] + [b + d for b in BLINK for d in (0, 3, 6, 11)] + list(range(800, 980, 6))))
for f in lid_frames:
    v = lidf(f)
    for b in BLINK:
        if b <= f <= b + 11: v = {0: v, 3: -1.0, 6: -1.0, 11: v}.get(f - b, v)
    key_lids(f, v)
saccades(CT, 1, SW1, every=46, amp=(1.5, 2.5), seed=4)
saccades(CT, SW2, END, every=40, amp=(1.5, 2.5), seed=5)

# ================================================================== the screen, its light, the alarm wash, the scan grid
SM = bpy.data.materials["M_Screen"].node_tree
ST = SM.nodes["ScreenState"].outputs[0]; SP = SM.nodes["ScreenPulse"].outputs[0]
SLo = O["CB_ScreenLight"]; SLd = SLo.data; AW = O["CB_AlarmWash"].data
STATE = [(1, 0), (193, 1), (421, 0), (720, 1), (850, 2), (1030, 1), (1136, 1)]
TL = list(range(1136, 1270, 28))                     # time-lapse: the alarm comes back again and again
for k, f in enumerate(TL): STATE.append((f, 1 if k % 2 == 0 else 0))
STATE += [(1270, 0), (SW2, 1)]
STATE.sort()
def state_at(f):
    v = 0
    for fr, s_ in STATE:
        if fr <= f: v = s_
    return v
for fr, s_ in STATE:
    ST.default_value = float(s_); ST.keyframe_insert("default_value", frame=fr)
COLS = {0: ((0.30, 0.75, 1.0), 5.0), 1: ((1.0, 0.04, 0.03), 22.0), 2: ((0.15, 1.0, 0.30), 14.0)}
for f in range(1, END + 1, 2):
    s_ = state_at(f)
    pulse = (0.65 + 0.55 * (0.5 + 0.5 * math.cos(2 * math.pi * (f - 193) / 24.0))) if s_ == 1 else 1.0
    SP.default_value = pulse; SP.keyframe_insert("default_value", frame=f)
    c_, e_ = COLS[s_]; SLd.color = c_; SLd.energy = e_ * pulse
    SLd.keyframe_insert("color", frame=f); SLd.keyframe_insert("energy", frame=f)
    AW.energy = (14.0 * pulse) if s_ == 1 else 0.0; AW.keyframe_insert("energy", frame=f)
for d_ in (SLd, AW, bpy.data.materials["M_Screen"].node_tree):
    if d_.animation_data and d_.animation_data.action:
        for fc in iter_fcurves(d_.animation_data.action):
            if "ScreenState" in fc.data_path or fc.data_path == "color":
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
# the face scan: the monitor's grid projector sweeps his face f40-180 (and once more at f1250 before the push in)
SG = O["CB_ScanGrid"]; SGd = SG.data; BAND = SGd.node_tree.nodes["ScanBand"].outputs[0]
def face_c(f): fs(f); return (Wh(MR, "eye.L") + Wh(MR, "eye.R")) / 2 + Vector((0, 0, -0.03))
SG.rotation_mode = 'QUATERNION'
for f in list(range(1, END + 1, 10)):
    fc_ = face_c(f); SG.rotation_quaternion = (fc_ - SG.location).to_track_quat('-Z', 'Y'); SG.keyframe_insert("rotation_quaternion", frame=f)
for f, e_ in ((1, 0.0), (36, 0.0), (48, 1.6), (170, 1.6), (185, 0.0), (1236, 0.0), (1246, 1.6), (1284, 1.6), (1292, 0.0)):
    SGd.energy = e_; SGd.keyframe_insert("energy", frame=f)
for f, b_ in ((1, 0.16), (48, 0.16), (110, -0.16), (170, 0.16), (1246, 0.16), (1284, -0.16)):
    BAND.default_value = b_; BAND.keyframe_insert("default_value", frame=f)

# ================================================================== the road scrolls past (25 m/s; x5 in the time-lapse)
SCR = O["WorldScroll"]
def speed(f): return 25.0 / 60.0 * (1.0 + 4.0 * smoothstep((f - 1136) / 12.0) * (1.0 - smoothstep((f - 1276) / 12.0)))
dist = {1: 0.0}
for f in range(2, END + 1): dist[f] = dist[f - 1] + speed(f)
for f in range(1, END + 1, 4):
    SCR.location = (0, dist[f], 0); SCR.keyframe_insert("location", frame=f)
SCR.location = (0, dist[END], 0); SCR.keyframe_insert("location", frame=END)
set_interp(SCR, 'LINEAR')
log("road distance m", round(dist[END], 1))
# the sodium lamps passing: one warm area light per side follows the nearest lamp head
LS = {"L": (O["CB_LampSweep"], 150.0 - 2400.0, 2.45), "R": (O["CB_LampSweepR"], 150.0 - 2400.0 + 15.0, -6.25)}
for s, (lo_, y0, x_) in LS.items():
    for f in range(1, END + 1, 2):
        y = ((y0 + dist[f]) - (-18.0)) % 30.0 + (-18.0)
        lo_.location = (x_, y, 7.9); lo_.keyframe_insert("location", frame=f)
        lo_.data.energy = 2600.0 * math.exp(-(y / 9.0) ** 2); lo_.data.keyframe_insert("energy", frame=f)
    set_interp(lo_, 'LINEAR')

# ================================================================== MACRO: lids, cutter, overlay
LAYOBJ = [O[n] for n in ("MC_Skin", "MC_Muscle", "MC_Fat", "MC_Lashes")]
RELAX = pchip([(SW1, 0.0), (1490, 0.0), (1530, 0.45), (1610, 0.45), (1670, 1.0), (1700, 1.0), (1740, 0.45), (1777, 0.45), (1805, 1.0), (SW2, 1.0)])
CLOSE = [(SW1, 0.0), (1380, 0.0), (1394, 1.0), (1436, 1.0), (1452, 0.0), (SW2, 0.0)]
def close_t(f):
    for (f0, v0), (f1, v1) in zip(CLOSE, CLOSE[1:]):
        if f0 <= f <= f1: return v0 + (v1 - v0) * smoothstep((f - f0) / max(1, f1 - f0))
    return 0.0
def stage_w(t):
    if t <= 0.33: return {"c33": t / 0.33, "c66": 0.0, "closed": 0.0}
    if t <= 0.66: u = (t - 0.33) / 0.33; return {"c33": 1 - u, "c66": u, "closed": 0.0}
    u = (t - 0.66) / 0.34; return {"c33": 0.0, "c66": 1 - u, "closed": u}
for o in LAYOBJ:
    kb = o.data.shape_keys.key_blocks
    for f in list(range(SW1, SW2, 2)) + [SW2 - 1]:
        w = stage_w(close_t(f)); r_ = RELAX(f) * (1.0 - close_t(f))
        kb["relax"].value = r_; kb["relax"].keyframe_insert("value", frame=f)
        for k_, v_ in w.items():
            kb[k_].value = v_; kb[k_].keyframe_insert("value", frame=f)
CUT = O["MC_Cutter"]; XC = -0.0075
for f, x in ((1, -0.12), (1550, -0.12), (1556, -0.034 - 0.04), (1604, XC - 0.04), (1718, XC - 0.04), (1764, -0.034 - 0.04), (1770, -0.12)):
    CUT.location = MX + Vector((x, 0, 0)); CUT.keyframe_insert("location", frame=f)
set_interp(CUT, 'LINEAR')                          # a slow, even wipe across the specimen (no pop)
OVS = bpy.data.materials["M_Overlay"].node_tree.nodes
OST, OAL = OVS["OverlayState"].outputs[0], OVS["OverlayAlpha"].outputs[0]
for f, v in ((1, 0.0), (1393, 1.0), (1450, 0.0), (1812, 1.0)):
    OST.default_value = v; OST.keyframe_insert("default_value", frame=f)
for f, v in ((1, 1.0), (1490, 1.0), (1498, 0.0), (1765, 0.0), (1776, 1.0)):
    OAL.default_value = v; OAL.keyframe_insert("default_value", frame=f)
ad_ = bpy.data.materials["M_Overlay"].node_tree.animation_data
for fc in iter_fcurves(ad_.action):
    if "OverlayState" in fc.data_path:
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
if BLOCK is False and "MC_Caruncle" in O: pass

# ================================================================== camera: ONE camera, PCHIP paths (cabin -> flash -> macro -> flash -> cabin)
cam_d = bpy.data.cameras.new("CAM_Film"); CAM = bpy.data.objects.new("CAM_Film", cam_d); sc.collection.objects.link(CAM); sc.camera = CAM
AIM = bpy.data.objects.new("CAM_Film_Aim", None); sc.collection.objects.link(AIM)
cam_d.sensor_fit = 'AUTO'; cam_d.sensor_width = 36; cam_d.dof.use_dof = False; cam_d.clip_start = 0.003; cam_d.clip_end = 900
CAM.rotation_mode = 'QUATERNION'
def P(*v): return Vector(v)
SCREEN_C = O["CB_Screen"].matrix_world.translation.copy()
def fc(f): return face_c(f)
def mix(a_, b_, t): return a_.lerp(b_, t)
PF = P(-0.46, -0.38, 1.08)       # 3/4 front of his face, from the passenger side, under the (raised) mirror
_scr = O["CB_Screen"]; _n = (_scr.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
if _n.dot(P(0.0, 0.11, 1.05) - SCREEN_C) < 0: _n = -_n
PS = SCREEN_C + _n * 0.26          # the screen insert: square on to the screen, between it and the wheel (clear of the rim)
log("screen insert camera", tuple(round(x, 3) for x in PS))
def pf(dx=0.0, dy=0.0, dz=0.0): return PF + P(dx, dy, dz)
SEG_A = [   # (frame, pos, aim, lens)
    (1,    lambda: P(-0.80, -0.30, 1.06), lambda: fc(1) + P(0, 0, -0.12), 22),
    (70,   lambda: P(-0.66, -0.34, 1.07), lambda: fc(70) + P(0, 0, -0.07), 26),
    (140,  lambda: pf(0.02, 0.0, 0.0), lambda: fc(140), 34),
    (172,  lambda: pf(-0.06, 0.05, -0.01), lambda: mix(fc(172), SCREEN_C, 0.3) + P(0, 0, 0.03), 32),
    (196,  lambda: PS, lambda: SCREEN_C + P(0.02, 0, 0.0), 34),
    (232,  lambda: PS + P(0.02, -0.01, 0.0), lambda: SCREEN_C + P(0.03, 0, 0.0), 34),
    (262,  lambda: pf(-0.08, 0.06, -0.01), lambda: mix(fc(262), SCREEN_C, 0.25) + P(0, 0, 0.03), 32),
    (300,  lambda: pf(0.0, 0.0, 0.0), lambda: fc(300), 38),
    (380,  lambda: pf(0.05, -0.01, 0.0), lambda: fc(380), 44),
    (480,  lambda: pf(0.02, 0.0, 0.0), lambda: fc(480), 40),
    (545,  lambda: P(-0.70, -0.32, 1.06), lambda: fc(545) + P(0, 0, -0.15), 24),
    (620,  lambda: P(-0.84, -0.16, 1.00), lambda: fc(620) + P(0, 0, -0.17), 22),
    (700,  lambda: P(-0.66, -0.34, 1.07), lambda: fc(700) + P(0, 0, -0.10), 28),
    (760,  lambda: pf(-0.02, 0.0, 0.0), lambda: fc(760), 36),
    (822,  lambda: pf(0.05, -0.01, 0.0), lambda: fc(822), 46),
    (850,  lambda: pf(-0.06, 0.05, -0.01), lambda: mix(fc(850), SCREEN_C, 0.4) + P(0, 0, 0.03), 32),
    (872,  lambda: PS, lambda: SCREEN_C + P(0.03, 0, 0.0), 34),
    (900,  lambda: pf(-0.08, 0.06, -0.01), lambda: mix(fc(900), SCREEN_C, 0.35) + P(0, 0, 0.03), 32),
    (930,  lambda: pf(0.0, 0.0, 0.0), lambda: fc(930), 42),
    (1000, lambda: pf(0.04, -0.01, 0.0), lambda: fc(1000), 44),
    (1070, lambda: pf(-0.04, 0.02, 0.0), lambda: fc(1070), 38),
    (1140, lambda: P(-0.70, -0.20, 1.06), lambda: fc(1140) + P(0, 0.05, -0.06), 26),
    (1200, lambda: P(-0.80, -0.12, 1.05), lambda: fc(1200) + P(0, 0.08, -0.08), 24),
    (1240, lambda: P(-0.74, -0.22, 1.05), lambda: fc(1240) + P(0, 0.06, -0.07), 26),
    (1262, lambda: PS + P(0.0, 0.02, 0.0), lambda: SCREEN_C, 30),
    (1290, lambda: SCREEN_C + P(-0.10, 0.16, 0.03), lambda: SCREEN_C, 32),
    (SW1 - 1, lambda: SCREEN_C + P(-0.04, 0.07, 0.01), lambda: SCREEN_C, 32),
]
def mp(x, y, z): return MX + Vector((x, y, z))
SEG_M = [
    (SW1,  lambda: mp(0.0, -0.066, 0.002), lambda: mp(0, 0, 0.001), 50),
    (1340, lambda: mp(0.004, -0.075, 0.004), lambda: mp(0, 0, 0.001), 50),
    (1420, lambda: mp(-0.004, -0.072, 0.003), lambda: mp(0, 0, 0.001), 50),
    (1490, lambda: mp(-0.010, -0.074, 0.006), lambda: mp(-0.002, 0, 0.002), 50),
    (1545, lambda: mp(-0.030, -0.070, 0.007), lambda: mp(0.001, -0.004, 0.001), 44),
    (1600, lambda: mp(-0.070, -0.046, 0.012), lambda: mp(-0.0060, -0.007, 0.003), 48),
    (1660, lambda: mp(-0.080, -0.022, 0.016), lambda: mp(-0.0075, -0.008, 0.004), 52),
    (1715, lambda: mp(-0.068, -0.046, 0.008), lambda: mp(-0.0060, -0.007, 0.003), 50),
    (1765, lambda: mp(-0.012, -0.070, 0.006), lambda: mp(-0.002, 0, 0.002), 50),
    (1820, lambda: mp(-0.004, -0.060, 0.004), lambda: mp(-0.002, 0, 0.002), 54),
    (SW2 - 1, lambda: mp(-0.002, -0.050, 0.003), lambda: mp(-0.002, 0, 0.002), 56),
]
SEG_B = [
    (SW2,  lambda: pf(0.06, -0.01, 0.0), lambda: fc(SW2), 50),
    (1930, lambda: pf(0.02, 0.0, 0.0), lambda: fc(1930), 42),
    (1990, lambda: pf(-0.08, 0.02, -0.01), lambda: fc(1990) + P(0, 0, -0.03), 32),
    (END,  lambda: pf(-0.14, 0.03, -0.02), lambda: fc(END) + P(0, 0, -0.05), 28),
]
def look_q(p, a, up=Vector((0, 0, 1))):
    zc_ = (p - a).normalized(); yc = (up - zc_ * up.dot(zc_)); yc = yc.normalized() if yc.length > 1e-6 else Vector((0, 1, 0))
    xc = yc.cross(zc_); return Matrix((xc, yc, zc_)).transposed().to_quaternion()
CAMKEYS = {}
def run_seg(seg, f_from, f_to):
    ks = [(f, pf(), af(), l) for f, pf, af, l in seg]
    fx = [pchip([(k[0], k[1][i]) for k in ks]) for i in range(3)]
    ax = [pchip([(k[0], k[2][i]) for k in ks]) for i in range(3)]
    fl = pchip([(k[0], k[3]) for k in ks])
    for f in range(f_from, f_to + 1):
        p = Vector([fx[i](f) for i in range(3)]); a_ = Vector([ax[i](f) for i in range(3)])
        CAMKEYS[f] = (p, look_q(p, a_), a_, fl(f))
run_seg(SEG_A, 1, SW1 - 1); run_seg(SEG_M, SW1, SW2 - 1); run_seg(SEG_B, SW2, END)
prev = None
for f in range(1, END + 1):
    p, q, a_, l_ = CAMKEYS[f]
    if prev is not None and prev.dot(q) < 0: q = -q
    prev = q
    CAM.location = p; CAM.rotation_quaternion = q; AIM.location = a_; cam_d.lens = l_
    CAM.keyframe_insert("location", frame=f); CAM.keyframe_insert("rotation_quaternion", frame=f)
    AIM.keyframe_insert("location", frame=f); cam_d.keyframe_insert("lens", frame=f)
set_interp(CAM, 'LINEAR'); set_interp(AIM, 'LINEAR'); set_interp(cam_d, 'LINEAR')
log("camera keyed", len(CAMKEYS))
# catchlight riding with the camera (no black-hole eyes), CABIN only
cl = bpy.data.lights.new("Catch", 'AREA'); cl.energy = 1.0; cl.size = 0.2; cl.color = (1, 0.96, 0.92)
clo = bpy.data.objects.new("Catchlight", cl); C_CAB.objects.link(clo); clo.parent = CAM; clo.location = (0.0, 0.06, 0.0)
clo.visible_camera = False; clo.visible_glossy = False    # never a glare patch in the screen glass
for f in list(range(1, END + 1, 6)) + [END]:
    fs(f); d_ = (CAM.matrix_world.translation - fc(f)).length
    cl.energy = max(0.05, min(1.2, 1.2 * (d_ / 0.6) ** 2)); cl.keyframe_insert("energy", frame=f)

# ================================================================== the scan flashes (camera-parented sphere, camera rays only)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=48, ring_count=24); FL = bpy.context.active_object; FL.name = "ScanFlash"
for p_ in FL.data.polygons: p_.use_smooth = True
fm = bpy.data.materials.new("M_ScanFlash"); fm.use_nodes = True; nt = fm.node_tree
for n in list(nt.nodes):
    if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
cxy = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(sep.outputs["X"], cxy.inputs[0]); nt.links.new(sep.outputs["Y"], cxy.inputs[1])
ab = nt.nodes.new("ShaderNodeVectorMath"); ab.operation = 'LENGTH'; nt.links.new(cxy.outputs[0], ab.inputs[0])
fcol = nt.nodes.new("ShaderNodeValue"); fcol.name = "FlashHue"; fcol.outputs[0].default_value = 0.0
cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.92, 1.0, 1.0, 1); cr.color_ramp.elements[1].position = 0.95
cr.color_ramp.elements[1].color = (0.0, 0.45, 0.95, 1); e_ = cr.color_ramp.elements.new(0.40); e_.color = (0.2, 0.85, 1.0, 1)
nt.links.new(ab.outputs[1], cr.inputs["Fac"])
cr2 = nt.nodes.new("ShaderNodeValToRGB"); cr2.color_ramp.elements[0].color = (1.0, 0.92, 0.88, 1); cr2.color_ramp.elements[1].position = 0.95
cr2.color_ramp.elements[1].color = (0.6, 0.0, 0.02, 1); e2 = cr2.color_ramp.elements.new(0.40); e2.color = (1.0, 0.15, 0.08, 1)
nt.links.new(ab.outputs[1], cr2.inputs["Fac"])
mixc = nt.nodes.new("ShaderNodeMix"); mixc.data_type = 'RGBA'; nt.links.new(fcol.outputs[0], mixc.inputs["Factor"])
nt.links.new(cr.outputs["Color"], mixc.inputs["A"]); nt.links.new(cr2.outputs["Color"], mixc.inputs["B"])
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.0; nt.links.new(mixc.outputs["Result"], em.inputs["Color"])
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); lp = nt.nodes.new("ShaderNodeLightPath")
av = nt.nodes.new("ShaderNodeValue"); av.name = "FlashAlpha"; av.outputs[0].default_value = 0.0
mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; nt.links.new(lp.outputs["Is Camera Ray"], mul.inputs[0]); nt.links.new(av.outputs[0], mul.inputs[1])
mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(mul.outputs[0], mx.inputs["Fac"]); nt.links.new(tr.outputs["BSDF"], mx.inputs[1]); nt.links.new(em.outputs["Emission"], mx.inputs[2])
nt.links.new(mx.outputs["Shader"], nt.nodes["Material Output"].inputs["Surface"])
FL.data.materials.append(fm)
FL.visible_shadow = False; FL.visible_diffuse = False; FL.visible_glossy = False; FL.visible_transmission = False
for c in list(FL.users_collection): c.objects.unlink(FL)
sc.collection.objects.link(FL)
FL.parent = CAM; FL.matrix_parent_inverse = Matrix.Identity(4); FL.location = (0, 0, 0); FL.scale = (0.015,) * 3      # outside the 3 mm clip start
VA = av.outputs[0]
for f, a_ in ((1, 0.0), (1290, 0.0), (1296, 1.0), (1303, 1.0), (1310, 0.0), (1872, 0.0), (1876, 1.0), (1881, 1.0), (1888, 0.0), (END, 0.0)):
    VA.default_value = a_; VA.keyframe_insert("default_value", frame=f)
FH = fcol.outputs[0]
for f, h in ((1, 0.0), (1600, 0.0), (1601, 1.0)):
    FH.default_value = h; FH.keyframe_insert("default_value", frame=f)
for fc_ in iter_fcurves(nt.animation_data.action):
    if "FlashHue" in fc_.data_path:
        for kp in fc_.keyframe_points: kp.interpolation = 'CONSTANT'
vis(FL, 1, False); vis(FL, 1289, True); vis(FL, 1311, False); vis(FL, 1871, True); vis(FL, 1889, False)

# ================================================================== set visibility (keyed hide_render + hide_viewport)
CABO = [o for o in bpy.data.collections["CABIN"].all_objects]
MACO = [o for o in bpy.data.collections["MACRO"].all_objects if o.name != "MC_Cutter"]
for o in CABO:
    vis(o, 1, True); vis(o, SW1, False); vis(o, SW2, True)
for o in MACO:
    vis(o, 1, False); vis(o, SW1, True); vis(o, SW2, False)
vis(O["MC_Caruncle"], 1540, False); vis(O["MC_Caruncle"], 1770, True)
vis(O["MC_Socket"], 1572, False); vis(O["MC_Socket"], 1738, True)
vis(O["MC_EyeInner"], 1572, False); vis(O["MC_EyeInner"], 1738, True)   # hidden while the eyeball is cut open     # the socket would read as a pink ball in the section view
O["MC_Cutter"].hide_render = True

# ================================================================== VO, output
sc.frame_start, sc.frame_end = 1, END
if not sc.sequence_editor: sc.sequence_editor_create()
se = sc.sequence_editor; strips = se.strips if hasattr(se, "strips") else se.sequences
strips.new_sound("VO", VO, 1, 1)
sc.render.filepath = "//render/AIAsleep_v008_####.png"; sc.render.image_settings.file_format = 'PNG'
for o in O:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
log("quat flips fixed", quat_continuity(MR))
sc.frame_set(1)
open(os.path.join(os.path.dirname(OUT), "animate_log.txt"), "w").write("\n".join(LOG))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("ANIM_DONE", OUT)
