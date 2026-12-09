"""Animate C17 on set.blend: blender -b set.blend --python 04_animate.py -- out.blend
Timeline (60 fps, blocked at 2.4 words/s from 0.3 s; beat starts): S1 19, S2 569, S3 844, S4 1219, S5 1469, S6 1969, S7 2394, S8 2744, end 3180."""
import bpy, sys, math, importlib
from mathutils import Vector as V, Matrix as M, Quaternion as Q
sys.path.insert(0, "/home/user/Muhammed/blender/GorillaReunion_v001/scripts"); sys.path.insert(0, "/home/user/Muhammed/blender/pipeline")
import anim_lib as AL; from anim_lib import make_human_ctrl, Human, pchip, smooth
from ape import Ape
from glib import lq
def vp(keys):
    fs = [pchip([(k[0], k[1][i]) for k in keys]) for i in range(3)]
    return lambda f: V((fs[0](f), fs[1](f), fs[2](f)))
exec(open("/home/user/Muhammed/blender/pipeline/hand_poses.py").read())
out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; R_ = math.radians
sc.render.fps = 60; sc.frame_start = 1; sc.frame_end = 3180
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
OB = bpy.data.objects
PX, PY = -7.0, -2.0
# ------------------------------------------------------------------ visibility (hide_render + hide_viewport together)
def vis(rigname, ranges):
    objs = [OB[rigname]] + [c for c in OB[rigname].children]
    keys = {1: False}
    for a, b in ranges: keys[a] = True; keys[b + 1] = False
    for o in objs:
        for f, on in sorted(keys.items()):
            o.hide_render = not on; o.hide_viewport = not on
            o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
        if o.animation_data and o.animation_data.action:
            for fc in o.animation_data.action.fcurves if hasattr(o.animation_data.action, "fcurves") else []:
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
def const_vis():
    for o in OB:
        ad = o.animation_data
        if not ad or not ad.action: continue
        for fc in _fcurves(ad.action):
            if fc.data_path in ("hide_render", "hide_viewport"):
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
def _fcurves(act):
    if hasattr(act, "fcurves") and len(act.fcurves): return list(act.fcurves)
    out_ = []
    for l in getattr(act, "layers", []):
        for st in l.strips:
            for cb in st.channelbags: out_ += list(cb.fcurves)
    return out_
# ------------------------------------------------------------------ humans
young = make_human_ctrl(OB["Young"]); old = make_human_ctrl(OB["Old"])
for r in (OB["Young"], OB["Old"]): add_hand_limits(r)
HY = Human(young); HO = Human(old)
def face(rig, f, jaw=0.0, lids=0.0, brows=0.0, smile=0.0):
    """jaw deg open; lids <0 wide / >0 closed (deg); brows + raise; smile 0..1 (mouth-corner bones up/out)"""
    P = rig.pose.bones
    for n, seq in (("jaw", [("X", jaw)]),):
        P[n].rotation_quaternion = lq(rig, n, seq); P[n].keyframe_insert("rotation_quaternion", frame=f, group=n)
    for s in "LR":
        for n, a in (("orbicularis03." + s, lids), ("orbicularis04." + s, -lids * 0.4)):
            if n in P: P[n].rotation_quaternion = lq(rig, n, [("X", a)]); P[n].keyframe_insert("rotation_quaternion", frame=f, group=n)
        for n in ("oculi01." + s, "oculi02." + s):
            if n in P: P[n].location = (0, 0.006 * brows, 0); P[n].keyframe_insert("location", frame=f, group=n)
        for n in ("risorius03." + s, "levator05." + s):
            if n in P: P[n].location = (0, 0.004 * smile, 0); P[n].keyframe_insert("location", frame=f, group=n)
def hold(H, f, pos, yaw, flex=0.0, spine=0.0, head=(0, 0), foot_gap=1.0):
    H.key_root(f, V(pos), yaw=yaw, flex=flex); H.key_spine(f, flex=spine, head=head)
    for s in "LR":
        xy = H.foot_xy(s, V(pos), yaw); c = V((pos[0], pos[1]))
        H.key_foot(s, f, c + (xy - c) * foot_gap, yaw)
def arms_down(H, rig, f, yaw, pos, spread=0.0):
    """relaxed hanging arms with a slight bend (hands beside the thighs)"""
    Rz = M.Rotation(R_(yaw), 3, 'Z')
    for s, k in (("L", 1), ("R", -1)):
        W = V(pos) + Rz @ V((k * (0.24 + spread), -0.04, -0.05)); W.z = pos[2] - 0.07
        H.key_hand(s, f, W, Rz @ V((0, -0.15, -1)), Rz @ V((-k, 0, 0)), pole=V(pos) + Rz @ V((k * 0.6, 0.5, 0.35)))
        apply_pose(rig, s, "relaxed", f)
# ------------------------------------------------------------------ gorillas
SB = Ape(OB["Silverback"]); SO = Ape(OB["SilverbackOpen"]); BA = Ape(OB["Baby"]); JU = Ape(OB["Juvenile"]); FE = Ape(OB["Female"]); KI = Ape(OB["Kid"])
def gpose(A, f, P):
    for n, seq in P.items():
        pb = A.r.pose.bones[n]; pb.rotation_quaternion = lq(A.r, n, seq); pb.keyframe_insert("rotation_quaternion", frame=f, group=n)
NEUT = {n: [] for n in ("hips", "spine", "chest", "neck", "head", "jaw")}
# ================================================================== COLD OPEN 1-135: the silverback charges straight at the lens
def tw_open(f):   # story-time: full speed, ramp to slow-mo at 80
    return f if f < 80 else 80 + (f - 80) * 0.25
po = lambda f: V((0.0, 11.6 - 4.6 * (tw_open(f) - 1) / 60.0, 0))
gpose(SO, 1, {**NEUT, "head": [("X", -12)], "jaw": [("X", 14)]})
SO.locomote(po, lambda f: 0.0, 1, 135, stride=1.6, gait="gallop", lift=0.22, step=1, bob=0.06)
vis("SilverbackOpen", [(1, 134)])
# ================================================================== PORCH 120-560: young keeper bottle-feeds the newborn on his lap
SEAT = V((PX + 1.45, PY, 0.31))
yawY = 90.0      # facing +X
pel = V((SEAT.x + 0.02, SEAT.y, SEAT.z + 0.11))
for f in (120, 250, 330, 420, 470):
    br = 0.006 * math.sin(f * 0.05)
    HY.key_root(f, pel + V((0, 0, br)), yaw=yawY, flex=8.0)
    HY.key_spine(f, flex=14.0, head=(26.0, -4.0 if f % 2 else 4.0))
    for s in "LR":
        k = 1 if s == "L" else -1
        HY.key_foot(s, f, V((SEAT.x + 0.52, SEAT.y + k * 0.14)), yawY)
# baby sits on his thighs facing him
bpos = V((SEAT.x + 0.33, SEAT.y + 0.0, 0.53))
BA.stand(120, bpos, -90.0)
for f in (120, 250, 330, 420, 470):
    BA.body(f, bpos + V((0, 0, 0.004 * math.sin(f * 0.1))), -90.0, pitch=-18.0)
    for n, d in (("foot.L", V((0.05, 0.06, 0.0))), ("foot.R", V((0.05, -0.06, 0.0)))):
        BA.limb(n, f, bpos + d + V((0, 0, 0.02)), -90.0)
    gpose(BA, f, {"hips": [("X", -25)], "spine": [("X", -10)], "neck": [("X", 18)], "head": [("X", 22 + 3 * math.sin(f * 0.08))]})
# bottle: in the keeper's right hand, nipple at the baby's mouth
bot = OB["Bottle"]
mouth = bpos + V((-0.10, 0.0, 0.33))
axis = V((0.55, -0.35, -0.75)).normalized()     # from the bottle base toward the nipple (pointing down-forward into the mouth)
botc = mouth - axis * 0.10
bot.rotation_mode = 'QUATERNION'; bot.rotation_quaternion = (-axis).to_track_quat('Z', 'Y') if False else V((0, 0, 1)).rotation_difference(axis)
bot.location = botc
for f in (120, 470): bot.keyframe_insert("location", frame=f); bot.keyframe_insert("rotation_quaternion", frame=f)
sc.frame_set(120)
HY.key_hand("R", 120, botc - axis * 0.03 + V((0, -0.06, 0.0)), axis, V((0, 1, 0)), pole=pel + V((0.2, -0.7, 0.4)))
HY.key_hand("L", 120, bpos + V((0.10, 0.10, 0.17)), V((0, -1, 0.2)), V((-1, 0, 0)), pole=pel + V((0.2, 0.7, 0.3)))
for f in (250, 330, 420, 470):
    for s in "LR":
        for c in ("location", "rotation_quaternion"):
            pass
apply_pose(OB["Young"], "R", "wrap_grip", 120); apply_pose(OB["Young"], "L", "flat_palm", 120)
face(OB["Young"], 120, jaw=2, smile=1.0, brows=0.3)
vis("Baby", [(118, 470)]); vis("Young", [(118, 868)])
# ================================================================== WALK 480-640 with the juvenile on his back, RELEASE 640-844
walk_p = vp([(470, V((-1.2, 2.2, 0))), (560, V((1.6, 4.3, 0))), (640, V((4.4, 6.4, 0)))])
walk_p2 = lambda f: walk_p(f)
yawW = lambda f: 180.0 + math.degrees(math.atan2(-(4.4 + 1.2), (6.4 - 2.2))) * 0 - 53.0
HY.walk(walk_p2, yawW, 470, 640, stride=0.72)
for f in range(470, 641, 10): arms_down(HY, OB["Young"], f, yawW(f), walk_p(f) + V((0, 0, 0.93)))
# stop, then watch the juvenile go
stop = walk_p(640)
for f in (660, 700, 760, 800, 844):
    hold(HY, f, stop + V((0, 0, 0.92)), yawW(640), spine=4.0, head=(8.0, 0.0))
arms_down(HY, OB["Young"], 660, yawW(640), stop + V((0, 0, 0.93)))
face(OB["Young"], 470, smile=0.6); face(OB["Young"], 700, smile=0.0, brows=0.6, lids=8)
# juvenile: object follows his chest bone while riding (baked), then drops to the ground and knuckle-walks into the leaf wall
J = OB["Juvenile"]; yr = OB["Young"]
off = M.Translation(V((0, 0.17, -0.5))) @ M.Rotation(R_(0), 4, 'Z')
gpose(JU, 470, {"hips": [("X", -55)], "spine": [("X", -15)], "neck": [("X", 30)], "head": [("X", 20)]})
JU.body(470, V((0, 0, 0)), 0.0)
for n, p in (("hand.L", V((0.16, -0.18, 0.62))), ("hand.R", V((-0.16, -0.18, 0.62))), ("foot.L", V((0.17, 0.05, 0.18))), ("foot.R", V((-0.17, 0.05, 0.18)))):
    JU.limb(n, 470, p, 0.0)
J.rotation_mode = 'QUATERNION'
for f in range(470, 645, 2):
    sc.frame_set(f)
    bm = yr.matrix_world @ yr.pose.bones["spine03"].matrix
    loc, q, _ = bm.decompose()
    # juvenile hangs behind his back, upright, facing his back (its -Y = his +Y local)
    yaw = R_(yawW(f)); Rj = M.Rotation(yaw + math.pi, 4, 'Z')
    J.location = loc + M.Rotation(yaw, 3, 'Z') @ V((0, 0.22, -0.62)); J.rotation_quaternion = Rj.to_quaternion()
    J.keyframe_insert("location", frame=f); J.keyframe_insert("rotation_quaternion", frame=f)
jg = stop + M.Rotation(R_(yawW(640)), 3, 'Z') @ V((0.35, 0.55, 0))
J.location = jg; J.rotation_quaternion = M.Rotation(R_(0), 4, 'Z').to_quaternion(); J.keyframe_insert("location", frame=672); J.keyframe_insert("rotation_quaternion", frame=672)
for f in (672,):
    gpose(JU, f, NEUT); JU.stand(f, V((0, 0, 0)), 0.0)
gate = V((7.5, 10.6, 0))
pj = vp([(690, V((0, 0, 0))), (830, (gate - jg) * (1 / 0.55))])
# juvenile walks in its own object frame (object sits at jg, scale 0.55): path in armature-space metres * scale
JU.s = 0.55
def pj_w(f): return pj(f) * 0.55
yawJ = math.degrees(math.atan2(-(gate - jg).x, (gate - jg).y)) + 180.0
JU.locomote(lambda f: pj_w(f), lambda f: yawJ, 690, 844, stride=0.9, gait="walk", step=2)
gpose(JU, 690, NEUT); gpose(JU, 735, {**NEUT, "neck": [("Z", 35)], "head": [("Z", 40)]}); gpose(JU, 790, NEUT)
vis("Juvenile", [(470, 844)])
# ================================================================== B3 844-1219: five years later, the older keeper walks in and calls
pw = vp([(940, V((-0.9, -3.6, 0))), (1100, V((0.0, 0.0, 0)))])
HO.walk(pw, lambda f: 180.0, 940, 1100, stride=0.74)
for f in range(940, 1101, 10): arms_down(HO, OB["Old"], f, 180.0, pw(f) + V((0, 0, 0.93)))
for f in (860, 939): hold(HO, f, pw(940) + V((0, 0, 0.92)), 180.0)
arms_down(HO, OB["Old"], 860, 180.0, pw(940) + V((0, 0, 0.93)))
ORIG = V((0, 0, 0.92))
for f in (1110, 1150, 1219):
    hold(HO, f, ORIG, 180.0, spine=-4.0, head=(-8.0, 0.0))
# calling: right hand raised beside the mouth (5 cm off the face), left arm relaxed
sc.frame_set(1150)
headp = OB["Old"].matrix_world @ OB["Old"].pose.bones["head"].head
HO.key_hand("R", 1140, headp + V((-0.11, 0.05, 0.02)), V((0.15, 0.25, 1)), V((1, 0, 0)), pole=headp + V((-0.6, -0.3, -0.4)))
HO.key_hand("R", 1219, headp + V((-0.11, 0.05, 0.02)), V((0.15, 0.25, 1)), V((1, 0, 0)), pole=headp + V((-0.6, -0.3, -0.4)))
apply_pose(OB["Old"], "R", "open_alarm", 1140)
face(OB["Old"], 1100, jaw=0); face(OB["Old"], 1140, jaw=16, brows=0.8); face(OB["Old"], 1210, jaw=14, brows=0.8)
vis("Old", [(860, 3180)])
# ================================================================== B4/B5 1219-1969: the burst and the slow-motion charge
def tw(f):   # story time of the charge (slow motion 1380-1900)
    if f < 1380: return f
    if f < 1900: return 1380 + (f - 1380) * 0.12
    return 1380 + 520 * 0.12 + (f - 1900)
c0 = 1300
pc = lambda f: V((0.0, 11.8 - min(10.3, max(0.0, (tw(f) - c0)) * 4.6 / 60.0), 0))
gpose(SB, 1219, {**NEUT, "head": [("X", -12)], "jaw": [("X", 10)]})
SB.stand(1219, pc(1219), 0.0)
SB.locomote(pc, lambda f: 0.0, c0, 1900, stride=1.6, gait="gallop", lift=0.22, step=1, bob=0.06)
gpose(SB, 1700, {**NEUT, "head": [("X", -12)], "jaw": [("X", 14)]})
vis("Silverback", [(1219, 3180)])
# man: hears it (1290), turns, then fear (slow motion): hands rise, half step back
face(OB["Old"], 1260, jaw=2, brows=0.2)
for f, sp, hd in ((1290, -2, (-6, 25)), (1330, -2, (-4, 0)), (1460, 6, (0, 0)), (1700, 10, (6, 0)), (1900, 12, (8, 0))):
    hold(HO, f, ORIG + V((0, -0.08 if f >= 1700 else 0, 0)), 180.0, spine=sp, head=hd)
arms_down(HO, OB["Old"], 1290, 180.0, ORIG)
sc.frame_set(1460)
for f, h in ((1460, 0.0), (1700, 1.0), (1900, 1.0)):
    Rz = M.Rotation(R_(180), 3, 'Z')
    for s, k in (("L", 1), ("R", -1)):
        W = ORIG + Rz @ V((k * 0.24, -0.25 - 0.1 * h, 0.35 + 0.25 * h))
        HO.key_hand(s, f, W, Rz @ V((0, -0.2, 1)), Rz @ V((0, -1, 0)), pole=ORIG + Rz @ V((k * 0.6, 0.4, 0.1)))
        apply_pose(OB["Old"], s, "shield", f)
face(OB["Old"], 1470, jaw=6, lids=-6, brows=1.0); face(OB["Old"], 1900, jaw=8, lids=-8, brows=1.0)
# ================================================================== B6 1969-2394: the hug
HUGP = V((0, 0.62, 0))
STANDUP = {"hips": [("X", -55)], "spine": [("X", -8)], "chest": [("X", -4)], "neck": [("X", 28)], "head": [("X", 22)], "jaw": []}
SB.body(1975, HUGP + V((0, 0.1, 0.42)), 0.0)
for n, d in (("foot.L", V((0.22, 0.18, 0.09))), ("foot.R", V((-0.22, 0.18, 0.09)))):
    SB.limb(n, 1960, pc(1900) + d, 0.0); SB.limb(n, 1975, HUGP + d + V((0, 0.12, 0)), 0.0)
gpose(SB, 1975, STANDUP)
sc.frame_set(1975)
# man's back points (shoulder blades) for the gorilla's hands; gorilla shoulders for the man's hands
for f in (2030, 2200, 2394):
    SB.body(f, HUGP + V((0, 0.1, 0.42 + 0.01 * math.sin(f * 0.04))), 0.0)
    gpose(SB, f, {**STANDUP, "neck": [("X", 18), ("Z", 12)], "head": [("X", 10), ("Z", 22)]})
    for s, k in (("L", 1), ("R", -1)):
        SB.limb("hand." + s, f, V((k * 0.16, -0.17, 1.28)), 180.0 + k * 50, pitch=0)
    for n, d in (("foot.L", V((0.22, 0.30, 0.09))), ("foot.R", V((-0.22, 0.30, 0.09)))): SB.limb(n, f, HUGP + d, 0.0)
for f in (1990, 2030, 2200, 2394):
    hold(HO, f, ORIG + V((0, -0.04, 0)), 180.0, spine=-4, head=(-6, 15))
    for s, k in (("L", 1), ("R", -1)):
        W = V((k * 0.24, 0.48, 1.32))
        HO.key_hand(s, f, W, V((-k * 0.5, 0.4, -0.2)), V((0, 1, 0)), pole=V((k * 0.7, 0.1, 1.0)))
        apply_pose(OB["Old"], s, "cup_hold", f)
face(OB["Old"], 2030, jaw=2, lids=14, smile=1.0, brows=0.2); face(OB["Old"], 2394, jaw=2, lids=12, smile=1.0)
# ================================================================== B7 2394-2744: he brings the others
SB.stand(2440, HUGP + V((0, 0.35, 0)), 0.0)
gpose(SB, 2440, NEUT); gpose(SB, 2480, {**NEUT, "neck": [("Z", 25)], "head": [("Z", 35)], "jaw": [("X", 12)]}); gpose(SB, 2560, NEUT)
SB.stand(2744, HUGP + V((0, 0.35, 0)), 0.0)
for A, nm, a, b in ((FE, "Female", V((-2.6, 9.0, 0)), V((-1.4, 2.6, 0))), (KI, "Kid", V((2.5, 9.4, 0)), V((1.3, 2.3, 0)))):
    gpose(A, 2394, NEUT)
    pth = vp([(2470, a), (2660, b)])
    yw = math.degrees(math.atan2(-(b - a).x, (b - a).y)) + 180.0
    A.stand(2394, a, yw); A.locomote(pth, lambda f, yw=yw: yw, 2470, 2660, stride=0.9, step=2)
    A.stand(3180, b, yw)
    vis(nm, [(2394, 3180)])
for f in (2420, 2560, 2700): hold(HO, f, ORIG, 180.0, spine=6, head=(4, 10 if f > 2500 else 0))
arms_down(HO, OB["Old"], 2440, 180.0, ORIG)
face(OB["Old"], 2440, smile=1.0, lids=0); face(OB["Old"], 2700, smile=1.0, jaw=4)
# ================================================================== B8 2744-3180: goodbye; he steps away, the silverback pulls him back
hold(HO, 2750, ORIG, 180.0)
hold(HO, 2790, ORIG + V((0, -0.05, 0)), 60.0)
pa = vp([(2800, V((0, -0.05, 0))), (2880, V((0.05, -0.9, 0)))])
HO.walk(pa, lambda f: 0.0, 2800, 2880, stride=0.6)
for f in range(2800, 2881, 10): arms_down(HO, OB["Old"], f, 0.0, pa(f) + V((0, 0, 0.93)))
hold(HO, 2900, pa(2880) + V((0, 0, 0.92)), 0.0)
hold(HO, 2960, pa(2880) + V((0, 0.05, 0.92)), 180.0)
SB.stand(2840, HUGP + V((0, 0.2, 0)), 0.0)
pg = vp([(2840, HUGP + V((0, 0.2, 0))), (2900, V((0.05, -0.2, 0)))])
SB.locomote(pg, lambda f: 0.0, 2840, 2900, stride=0.9, step=2)
gpose(SB, 2900, NEUT)
H2 = V((0.05, -0.32, 0))
SB.body(2990, H2 + V((0, 0.1, 0.42)), 0.0); gpose(SB, 2990, STANDUP)
for f in (3040, 3180):
    SB.body(f, H2 + V((0, 0.1, 0.42)), 0.0); gpose(SB, f, {**STANDUP, "neck": [("X", 18), ("Z", -12)], "head": [("X", 10), ("Z", -24)]})
    for s, k in (("L", 1), ("R", -1)):
        SB.limb("hand." + s, f, V((0.05 + k * 0.16, -0.17 - 0.94, 1.28)), 180.0 + k * 50)
    for n, d in (("foot.L", V((0.22, 0.30, 0.09))), ("foot.R", V((-0.22, 0.30, 0.09)))): SB.limb(n, f, H2 + d, 0.0)
for f in (3040, 3180):
    hold(HO, f, V((0.05, -0.94, 0.92)), 180.0, spine=-4, head=(-6, -15))
    for s, k in (("L", 1), ("R", -1)):
        HO.key_hand(s, f, V((0.05 + k * 0.24, -0.94 + 0.48, 1.32)), V((-k * 0.5, 0.4, -0.2)), V((0, 1, 0)), pole=V((0.05 + k * 0.7, -0.84, 1.0)))
        apply_pose(OB["Old"], s, "cup_hold", f)
face(OB["Old"], 3040, lids=12, smile=0.8)
const_vis()
bpy.ops.wm.save_as_mainfile(filepath=out)
print("ANIM_SAVED", out)
