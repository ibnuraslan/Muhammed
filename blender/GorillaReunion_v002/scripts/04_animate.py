"""Animate C17 on set.blend: blender -b set.blend --python 04_animate.py -- out.blend
Timeline (60 fps, blocked at 2.4 words/s from 0.3 s; beat starts): S1 19, S2 569, S3 844, S4 1219, S5 1469, S6 1969, S7 2394, S8 2744, end 3180."""
import bpy, sys, math, importlib
from mathutils import Vector as V, Matrix as M, Quaternion as Q
sys.path.insert(0, "/home/user/Muhammed/blender/GorillaReunion_v002/scripts"); sys.path.insert(0, "/home/user/Muhammed/blender/pipeline")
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
from mathutils.bvhtree import BVHTree
_gm = OB["Ground"].evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); _gw = OB["Ground"].matrix_world
_GT = BVHTree.FromPolygons([_gw @ v.co for v in _gm.vertices], [tuple(p_.vertices) for p_ in _gm.polygons])
def GZ(x, y):
    """terrain height (the ground has relief outside r = 9 m): every knuckle / foot plant sits on the real surface"""
    h = _GT.ray_cast(V((x, y, 60.0)), V((0, 0, -1)))
    return h[0].z if h[0] is not None else 0.0
SB = Ape(OB["Silverback"], GZ); SO = Ape(OB["SilverbackOpen"], GZ); BA = Ape(OB["Baby"]); JU = Ape(OB["Juvenile"]); FE = Ape(OB["Female"], GZ); KI = Ape(OB["Kid"], GZ)
def gpose(A, f, P):
    for n, seq in P.items():
        pb = A.r.pose.bones[n]; pb.rotation_quaternion = lq(A.r, n, seq); pb.keyframe_insert("rotation_quaternion", frame=f, group=n)
NEUT = {n: [] for n in ("hips", "spine", "chest", "neck", "head", "jaw")}
# ================================================================== COLD OPEN 1-135: the silverback charges straight at the lens
def tw_open(f):   # story-time: full speed, ramp to slow-mo at 80
    return f if f < 80 else 80 + (f - 80) * 0.25
po = lambda f: V((0.0, 11.6 - 4.6 * (tw_open(f) - 1) / 60.0, 0))
gpose(SO, 1, {**NEUT, "head": [("X", -12)], "jaw": [("X", 5)]})
def rock(A, path, f0, f1, stride, amp=1.0, head=0.0, jaw=0.0, step=2):
    """gallop spine wave keyed from distance travelled: hips/chest pitch in opposition, head counter-rotates to stay level"""
    d, prev = 0.0, path(f0)
    for f in range(f0, f1 + 1):
        p_ = path(f); d += (p_ - prev).to_2d().length; prev = p_
        if (f - f0) % step: continue
        c = 2 * math.pi * d / stride
        gpose(A, f, {"hips": [("X", -9 * amp * math.sin(c + 0.8))], "spine": [("X", 7 * amp * math.sin(c))], "chest": [("X", 11 * amp * math.sin(c - 0.5))],
                     "neck": [("X", -6 * amp * math.sin(c - 0.5))], "head": [("X", head - 9 * amp * math.sin(c - 0.6))], "jaw": [("X", jaw)]})
SO.locomote(po, lambda f: 0.0, 1, 135, stride=1.6, gait="gallop", lift=0.34, step=1, bob=0.13)
rock(SO, po, 1, 135, 1.6, amp=1.5)
vis("SilverbackOpen", [(1, 134)])
# ================================================================== PORCH 120-560: young keeper bottle-feeds the newborn on his lap
SEAT = V((PX + 1.45, PY, 0.31))
yawY = 90.0      # facing +X
pel = V((SEAT.x + 0.02, SEAT.y, SEAT.z + 0.11))
for f in (120, 250, 330, 420, 457):
    br = 0.006 * math.sin(f * 0.05)
    HY.key_root(f, pel + V((0, 0, br)), yaw=yawY, flex=-4.0)
    HY.key_spine(f, flex=8.0, head=(30.0, -22.0 + (5.0 if f in (250, 420) else 0.0)))
    for s_ in "LR":
        k = 1 if s_ == "L" else -1
        HY.key_foot(s_, f, V((SEAT.x + 0.52, SEAT.y + k * 0.15)), yawY)
# baby sits on the step beside him (his right), facing +X, head tilted up to the bottle he holds
bpos = V((SEAT.x + 0.04, SEAT.y - 0.44, 0.31))
for f in (120, 250, 330, 420, 457):
    BA.body(f, bpos + V((0, 0, 0.003 * math.sin(f * 0.1))), 90.0, pitch=0.0)
    for n in ("hand.L", "hand.R", "foot.L", "foot.R"):
        h = BA.home(n, bpos, 90.0); h.z = 0.31 + (0.18 if n.startswith("hand") else 0.09) * BA.s; BA.limb(n, f, h, 90.0)
    gpose(BA, f, {"hips": [("Y", -6)], "spine": [], "neck": [("Y", -8)], "head": [("Y", -10 - 3 * math.sin(f * 0.08)), ("Z", 10)]})
sc.frame_set(250)
dg = bpy.context.evaluated_depsgraph_get(); bmo = OB["Baby.mesh"]; eb = bmo.evaluated_get(dg)
hg = {bmo.vertex_groups[n].index for n in ("head", "jaw")}
hv = [eb.matrix_world @ eb.data.vertices[v.index].co for v in bmo.data.vertices if any(g.group in hg and g.weight > 0.6 for g in v.groups)]
hv.sort(key=lambda p: -p.x); ec = sum(hv[:12], V()) / 12          # muzzle front (baby faces +X)
mouth = ec + V((0.004, 0, -0.012))
print("BABY mouth", mouth, "eyes", ec)
bot = OB["Bottle"]; bot.scale = bot.scale * 0.8
axis = V((-0.05, -0.62, -0.42)).normalized()            # from his hand (above, his side) down toward the baby's mouth
botc = mouth - axis * 0.085
bot.rotation_mode = 'QUATERNION'; bot.rotation_quaternion = V((0, 0, 1)).rotation_difference(axis); bot.location = botc
for f in (120, 457): bot.keyframe_insert("location", frame=f); bot.keyframe_insert("rotation_quaternion", frame=f)
sc.frame_set(120); bpy.context.view_layer.update()
gp = botc - axis * 0.045
for f in (120, 250, 330, 420, 457):
    pb = OB["Young"].pose.bones["Pole_elbow.R"]
    rep = grip_object(OB["Young"], "R", f, bot, gp, V((0.15, 0.15, -1)).normalized())
    print("GRIP", f, rep)
    HY.key_hand("L", f, pel + V((0.36, 0.13, -0.02)), V((1, 0, -0.3)), V((0, 0, -1)), pole=pel + V((0.1, 0.8, 0.2)))
apply_pose(OB["Young"], "L", "relaxed", 120)
face(OB["Young"], 120, jaw=2, smile=1.0, brows=0.3)
lc = OB["LogoCrate"]
for f, on in ((1, True), (466, False)):
    lc.hide_render = lc.hide_viewport = not on; lc.keyframe_insert("hide_render", frame=f); lc.keyframe_insert("hide_viewport", frame=f)
vis("Baby", [(118, 457)]); vis("Bottle", [(1, 457)]); vis("Young", [(118, 872)])
# ================================================================== WALK 480-640 with the juvenile on his back, RELEASE 640-844
walk_p = vp([(470, V((-1.2, 2.2, 0))), (560, V((1.6, 4.3, 0))), (640, V((4.4, 6.4, 0)))])
walk_p2 = lambda f: walk_p(f)
yawW = lambda f: 180.0 + math.degrees(math.atan2(-(4.4 + 1.2), (6.4 - 2.2))) * 0 - 53.0
HY.key_root(458, walk_p(470) + V((0, 0, 0.94)), yaw=yawW(470), flex=0.0); HY.key_spine(458, flex=2.0, head=(0.0, 0.0))
for s_ in "LR": HY.key_foot(s_, 458, HY.foot_xy(s_, walk_p(470), yawW(470)), yawW(470))
arms_down(HY, OB["Young"], 458, yawW(470), walk_p(470) + V((0, 0, 0.93)))
HY.walk(walk_p2, yawW, 470, 640, stride=0.74, crouch=0.0, bob=0.015)
# stop facing the leaf wall, crouch to the juvenile's level, rise and give a small wave as it goes
stop = walk_p(640); YS = yawW(640)
for f, z, sp, hd in ((660, 0.94, 4, (8, 0)), (690, 0.94, 10, (14, 0)), (720, 0.66, 32, (16, 0)), (760, 0.64, 30, (10, 18)), (790, 0.66, 28, (6, 0)), (825, 0.94, 6, (2, 0)), (844, 0.94, 4, (0, 0))):
    HY.key_root(f, stop + V((0, 0, z)), yaw=YS, flex=sp * 0.4); HY.key_spine(f, flex=sp, head=hd)
    for s_ in "LR":
        HY.key_foot(s_, f, HY.foot_xy(s_, stop, YS) + (M.Rotation(R_(YS), 3, 'Z') @ V((0, -0.12 if s_ == "L" else 0.1, 0))).to_2d(), YS)
Rz = M.Rotation(R_(YS), 3, 'Z')
for f, z in ((660, 0.93), (720, 0.65), (790, 0.66)):
    for s_, k in (("L", 1), ("R", -1)):
        W = stop + Rz @ V((k * 0.26, -0.18, 0)) + V((0, 0, z - 0.02 + (0.0 if f == 660 else 0.08)))
        HY.key_hand(s_, f, W, Rz @ V((0, -0.3, -1)), Rz @ V((-k, 0, 0)), pole=stop + Rz @ V((k * 0.6, 0.5, 0)) + V((0, 0, z + 0.3)))
        apply_pose(OB["Young"], s_, "relaxed", f)
for i, f in enumerate((805, 815, 825, 835, 844)):     # small wave with the right hand at shoulder height
    W = stop + Rz @ V((-0.3 + (0.04 if i % 2 else -0.04), -0.2, 0)) + V((0, 0, 1.45))
    HY.key_hand("R", f, W, V((0, 0, 1)), Rz @ V((0, -1, 0)), pole=stop + Rz @ V((-0.7, 0.3, 0)) + V((0, 0, 1.0)))
    apply_pose(OB["Young"], "R", "flat_palm", f)
face(OB["Young"], 470, smile=0.6); face(OB["Young"], 700, smile=0.0, brows=0.6, lids=8); face(OB["Young"], 800, smile=0.3, brows=0.6, lids=4)
# juvenile: object follows his chest bone while riding (baked), then drops to the ground and knuckle-walks into the leaf wall
J = OB["Juvenile"]; yr = OB["Young"]
RIDE_P, RIDE_D, RIDE_H = 0.0, 0.26, 0.30      # piggyback: high on his back (its legs are too short to wrap his waist: they hang behind)
gpose(JU, 470, {"hips": [("X", -6)], "spine": [("X", -4)], "neck": [("X", 12)], "head": [("X", 10)]})
J.rotation_mode = 'QUATERNION'
def ride_place(f):
    sc.frame_set(f)
    loc = (yr.matrix_world @ yr.pose.bones["spine03"].matrix).translation
    Rm = M.Rotation(R_(yawW(f)), 4, 'Z')
    J.location = loc + Rm.to_3x3() @ V((0, RIDE_D, -RIDE_H)); J.rotation_quaternion = Rm.to_quaternion()
    J.keyframe_insert("location", frame=f); J.keyframe_insert("rotation_quaternion", frame=f)
    return M.Translation(J.location) @ Rm @ M.Scale(J.scale.x, 4)
for f in range(458, 645, 2): ride_place(f)
Jm = ride_place(540); inv = Jm.inverted(); Rm3 = M.Rotation(R_(yawW(540)), 3, 'Z')
for f in (458, 644):
    JU.body(f, V((0, 0, 0)), 0.0, pitch=RIDE_P, poles={"knee": V((1.1, 0.5, 0.05))})     # knees splay out round his waist, never forward into his back
    gpose(JU, f, {"hips": [("X", -6)], "spine": [("X", -4)], "neck": [("X", 12)], "head": [("X", 10)]})
from mathutils.bvhtree import BVHTree as _BV
def hip_point(f, s_):
    """a point 4 cm OUTSIDE his body at the side of his hip (measured on the evaluated body: the bone offsets put the feet inside)"""
    sc.frame_set(f); dg_ = bpy.context.evaluated_depsgraph_get(); eb_ = OB["Young.body"].evaluated_get(dg_)
    bt_ = _BV.FromPolygons([eb_.matrix_world @ v.co for v in eb_.data.vertices], [tuple(p_.vertices) for p_ in eb_.data.polygons])
    pl = yr.matrix_world @ yr.pose.bones["pelvis.L"].head; pr = yr.matrix_world @ yr.pose.bones["pelvis.R"].head
    c = (pl + pr) / 2 + V((0, 0, 0.07)); side = (pl - pr); side.z = 0; side.normalize()
    if s_ == "R": side = -side
    back = M.Rotation(R_(yawW(f)), 3, 'Z') @ V((0, 1, 0))
    o = c + back * 0.03 + side * 0.6; h = bt_.ray_cast(o, -side, 1.0)
    return (h[0] if h[0] is not None else c + side * 0.2) + side * 0.07, side
# hands hooked over the tops of his shoulders (fingers forward/down over the front), feet braced outside his hips
sc.frame_set(540); jh = J.matrix_world @ JU.P["hips"].head; _, sideL = hip_point(540, "L"); sc.frame_set(540)
backW = Rm3 @ V((0, 1, 0))
for n, bn, o_ in (("hand.L", "upperarm01.L", V((-0.02, -0.09, -0.02))), ("hand.R", "upperarm01.R", V((0.02, -0.09, -0.02))), ("foot.L", None, None), ("foot.R", None, None)):
    sc.frame_set(540)
    w = (yr.matrix_world @ yr.pose.bones[bn].matrix).translation + Rm3 @ o_ if bn else \
        jh + sideL * (0.11 if n.endswith("L") else -0.11) + backW * 0.10 + V((0, 0, -0.26))     # feet hang behind, clear of his legs
    for f in (458, 644):
        if n.startswith("hand"): JU.limb(n, f, (inv @ w) * J.scale.x, dirw=V((0, -0.3, -1.0)))     # arms over his shoulders, hands hanging down the front of his shoulders
        else: JU.limb(n, f, (inv @ w) * J.scale.x, 0.0)
# piggyback: he holds its wrists where its arms come over his shoulders (palm on top of its wrist, elbows bent down/forward)
for f in list(range(470, 641, 10)) + [458, 644]:
    RzW = M.Rotation(R_(yawW(f)), 3, 'Z'); sc.frame_set(f); dgj = bpy.context.evaluated_depsgraph_get()
    pl = yr.matrix_world @ yr.pose.bones["pelvis.L"].head; pr = yr.matrix_world @ yr.pose.bones["pelvis.R"].head; sd = pl - pr; sd.z = 0; sd.normalize()
    ej = OB["Juvenile.mesh"].evaluated_get(dgj)
    for s_, k in (("L", 1), ("R", -1)):
        side = sd * k
        S = yr.matrix_world @ yr.pose.bones["upperarm01." + s_].head
        gi = OB["Juvenile.mesh"].vertex_groups["hand." + s_].index      # its hand that drapes over his shoulder on this side (same facing)
        hv = [ej.matrix_world @ ej.data.vertices[v.index].co for v in OB["Juvenile.mesh"].data.vertices if any(g.group == gi and g.weight > 0.5 for g in v.groups)]
        hv = [p for p in hv if (p - S).dot(side) > -0.12] or hv
        top = max(hv, key=lambda p: p.z); ctr = sum(hv, V()) / len(hv)
        d = (RzW @ V((-k * 0.25, 0.15, 1.0))).normalized()                                  # fingers up over its wrist, like holding a strap
        W = ctr + RzW @ V((0, -0.045, 0)) - d * 0.06                                       # palm on the front of its wrist, pressing it to his shoulder
        HY.key_hand(s_, f, W, d, (RzW @ V((0, 1, 0))).normalized(), pole=S + side * 0.15 + RzW @ V((0, -0.5, -0.6)))   # elbow down and forward
        apply_pose(OB["Young"], s_, "cup_hold", f)
# release: it climbs down off his LEFT side (never through his body) and lands beside him
jg = stop + M.Rotation(R_(yawW(640)), 3, 'Z') @ V((0.62, 0.05, 0))
RzS = M.Rotation(R_(yawW(640)), 3, 'Z')
sc.frame_set(644); j644 = J.location.copy()
for f, off, dz in ((652, V((0.38, 0.22, 0)), -0.05), (662, V((0.58, 0.12, 0)), -0.35)):
    J.location = j644.lerp(jg, 0.0) + RzS @ off + V((0, 0, dz)); J.keyframe_insert("location", frame=f)
    J.rotation_quaternion = M.Rotation(R_(yawW(640)), 4, 'Z').to_quaternion(); J.keyframe_insert("rotation_quaternion", frame=f)
J.location = jg; J.rotation_quaternion = M.Rotation(R_(0), 4, 'Z').to_quaternion(); J.keyframe_insert("location", frame=672); J.keyframe_insert("rotation_quaternion", frame=672)
for f in (672,):
    gpose(JU, f, NEUT); JU.stand(f, V((0, 0, 0)), 0.0)
gate = V((7.5, 10.6, 0))
pj = vp([(715, V((0, 0, 0))), (760, (gate - jg) * (0.3 / 0.55)), (790, (gate - jg) * (0.36 / 0.55)), (844, (gate - jg) * (0.95 / 0.55))])
# juvenile walks in its own object frame (object sits at jg, scale 0.55): path in armature-space metres * scale
JU.s = 0.55  # object scale
JU.gz = lambda x, y: GZ(x + jg.x, y + jg.y)     # its path is in its own object frame (object at jg)
def pj_w(f): return pj(f) * 0.55
yawJ = math.degrees(math.atan2(-(gate - jg).x, (gate - jg).y)) + 180.0
JU.locomote(lambda f: pj_w(f), lambda f: yawJ, 715, 844, stride=0.9, gait="walk", step=2)
gpose(JU, 690, {**NEUT, "neck": [("Z", 50), ("X", 10)], "head": [("Z", 60), ("X", 15)]}); gpose(JU, 715, NEUT)
gpose(JU, 755, NEUT); gpose(JU, 770, {**NEUT, "neck": [("Z", 45)], "head": [("Z", 55)]}); gpose(JU, 790, {**NEUT, "neck": [("Z", 45)], "head": [("Z", 55)]}); gpose(JU, 805, NEUT)
vis("Juvenile", [(458, 844)])
# ================================================================== B3 844-1219: five years later, the older keeper walks in and calls
OW0, OW1 = V((1.9, 3.5, 0)), V((0.0, 0.0, 0))
pw = vp([(905, OW0), (1080, OW1)])
YW = math.degrees(math.atan2(-(OW1 - OW0).x, (OW1 - OW0).y)) + 180.0
HO.walk(pw, lambda f: YW, 905, 1080, stride=0.74, crouch=0.0, bob=0.015)
for f in range(905, 1081, 10): arms_down(HO, OB["Old"], f, YW, pw(f) + V((0, 0, 0.93)))
for f in (860, 904): hold(HO, f, pw(905) + V((0, 0, 0.94)), YW)
arms_down(HO, OB["Old"], 860, YW, pw(905) + V((0, 0, 0.93)))
# he stops and turns round to face the leaf wall where it went (yaw 180), then calls
hold(HO, 1092, V((0, 0, 0.94)), YW - 75.0, head=(0, 10)); arms_down(HO, OB["Old"], 1092, YW - 75.0, V((0, 0, 0.93)))
ORIG = V((0, 0, 0.94))
for f, hd in ((1108, (-4.0, 0.0)), (1150, (-14.0, -6.0)), (1185, (-12.0, 8.0)), (1219, (-14.0, 0.0))):
    hold(HO, f, ORIG, 180.0, spine=6.0, head=hd)
# calling: right hand raised beside the mouth (5 cm off the face), left arm relaxed
sc.frame_set(1150)
headp = OB["Old"].matrix_world @ OB["Old"].pose.bones["head"].head
# calling: no hand at the face (simplify rule) - he leans forward, chin up, mouth wide, arms relaxed
for f in (1140, 1219): arms_down(HO, OB["Old"], f, 180.0, ORIG + V((0, 0, -0.01)))
face(OB["Old"], 1100, jaw=0)
for f, j in ((1130, 3), (1142, 13), (1160, 4), (1172, 14), (1192, 4), (1204, 12), (1219, 5)): face(OB["Old"], f, jaw=j, brows=0.8)
vis("Old", [(880, 3180)])
# ================================================================== B4/B5 1219-1969: the burst and the slow-motion charge
def tw(f):   # story time of the charge (slow motion 1380-1900)
    if f < 1380: return f
    if f < 1900: return 1380 + (f - 1380) * 0.12
    return 1380 + 520 * 0.12 + (f - 1900)
c0 = 1300
pc = lambda f: V((0.0, 11.8 - min(10.3, max(0.0, (tw(f) - c0)) * 4.6 / 60.0), 0))
gpose(SB, 1219, {**NEUT, "head": [("X", -12)], "jaw": [("X", 5)]})
SB.stand(1219, pc(1219), 0.0)
SB.locomote(pc, lambda f: 0.0, c0, 1900, stride=1.6, gait="gallop", lift=0.20, step=1, bob=0.08, duty=0.56,
            phases={"foot.L": 0.0, "foot.R": 0.14, "hand.L": 0.5, "hand.R": 0.78})
gpose(SB, 1700, {**NEUT, "head": [("X", -12)], "jaw": [("X", 5)]})
rock(SB, pc, c0, 1900, 1.6, amp=1.0, head=-12, jaw=5)
vis("Silverback", [(1219, 3180)])
# man: hears it (1290), turns, then fear (slow motion): hands rise, half step back
face(OB["Old"], 1260, jaw=2, brows=0.2)
for f, sp, hd, dy in ((1290, -2, (-6, 25), 0), (1330, -2, (-4, 0), 0), (1460, 6, (0, 0), 0), (1580, 8, (3, -6), -0.03), (1700, 10, (6, 4), -0.07),
                      (1780, 12, (4, -5), -0.10), (1850, 11, (8, 5), -0.12), (1900, 12, (8, 0), -0.13)):
    hold(HO, f, ORIG + V((0, dy, 0)), 180.0, spine=sp, head=hd)
arms_down(HO, OB["Old"], 1290, 180.0, ORIG)
sc.frame_set(1460)
for f, h in ((1460, 0.0), (1700, 1.0), (1780, 0.8), (1850, 1.1), (1900, 1.0)):
    Rz = M.Rotation(R_(180), 3, 'Z')
    for s, k in (("L", 1), ("R", -1)):
        W = ORIG + V((0, -0.13 if f >= 1850 else (-0.1 if f >= 1780 else 0), 0)) + Rz @ V((k * 0.26, -0.22 - 0.06 * h, 0.3 + 0.08 * h))
        HO.key_hand(s, f, W, Rz @ V((0, -0.2, 1)), Rz @ V((0, -1, 0)), pole=ORIG + Rz @ V((k * 0.6, 0.4, 0.1)))
        apply_pose(OB["Old"], s, "shield", f)
face(OB["Old"], 1470, jaw=6, lids=-6, brows=1.0); face(OB["Old"], 1900, jaw=8, lids=-8, brows=1.0)
# ================================================================== B6 1969-2394: the hug
HUGP = V((0, 0.44, 0))
LIFT = 0.24
STANDUP = {"hips": [("X", -34)], "spine": [("X", 4)], "chest": [("X", 10)], "neck": [("X", 14)], "head": [("X", 12)], "jaw": []}
def hug(A, f, base, man, face_dir=0.0, sway=0.0, lean=0.0, back=None):
    """gorilla `base` ground point (facing -Y), man at ground point `man` (facing +Y)"""
    A.body(f, base + V((0, 0.0, LIFT + 0.006 * math.sin(f * 0.05))), 0.0, roll=sway, poles={"elbow": V((1.1, -0.55, 0.95))})
    gpose(A, f, {**STANDUP, "neck": [("X", 24), ("Z", 10 * face_dir)], "head": [("X", 18), ("Z", 26 * face_dir), ("Y", 8 * face_dir)]})
    for s_, k in (("L", 1), ("R", -1)):
        bp = (back or {}).get(s_, man + V((k * 0.13, -0.19, 1.12)))
        A.limb("hand." + s_, f, bp, dirw=V((-k * 0.3, 0.1, -0.95)))      # fists (no finger bones): knuckles against his back, hanging down (r2: -0.6 y stuck out 12 cm)
    for n, d in (("foot.L", V((0.24, 0.16, 0.09))), ("foot.R", V((-0.24, 0.16, 0.09)))): A.limb(n, f, base + d, 0.0)
def man_back_points(f, man, facing=1.0):
    """gorilla palms on his UPPER back (shoulder-blade height, under his arms), one a little higher than the other so the
    hands never meet; never at the waist or backside. facing=+1: he faces +Y (back is -Y), -1: he faces -Y."""
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); sm = OB["Old.male_casualsuit01"].evaluated_get(dg)
    out_ = {}
    for s_, k, z in (("L", 1, 1.36), ("R", -1, 1.24)):
        x = man.x + k * 0.10
        ys = [(sm.matrix_world @ v.co).y for v in sm.data.vertices if abs((sm.matrix_world @ v.co).z - z) < 0.03 and abs((sm.matrix_world @ v.co).x - x) < 0.03]
        yb = (min(ys) if facing > 0 else max(ys)) if ys else man.y - facing * 0.12
        out_[s_] = V((x, yb - facing * 0.03, z))
    return out_
def shoulder_tops(f, base):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); g = OB["Silverback.mesh"]; ev_ = g.evaluated_get(dg)
    out_ = {}
    for s_ in "LR":
        sh = OB["Silverback"].matrix_world @ OB["Silverback"].pose.bones["uparm." + s_].head
        vs = [ev_.matrix_world @ v.co for v in ev_.data.vertices]
        top = max(p.z for p in vs if abs(p.x - sh.x * 1.12) < 0.05 and abs(p.y - (sh.y + 0.04)) < 0.05)
        out_[s_] = V((sh.x * 1.12, sh.y + 0.04, top + 0.02))
    return out_
for n, d in (("foot.L", V((0.24, 0.16, 0.09))), ("foot.R", V((-0.24, 0.16, 0.09)))):
    SB.limb(n, 1940, pc(1900) + d, 0.0)
SB.body(1940, pc(1900), 0.0)
MAN = V((0, -0.06, 0))
def man_hold_shoulders(f, man, gbase, pat={}):
    """his arms go around the gorilla's shoulders: palms resting on top/back of its shoulders (reachable), fingers down its
    back, elbows out; never across its chest or face. The side where its head rests: hand further back on the upper back."""
    tops = shoulder_tops(f, gbase); R = OB["Silverback"]; mw = R.matrix_world
    C = mw @ R.pose.bones["chest"].head; Hd = mw @ R.pose.bones["head"].head
    a = V((C.x - man.x, C.y - man.y, 0)).normalized(); left = V((-a.y, a.x, 0))
    gm_ = OB["Silverback.mesh"].evaluated_get(bpy.context.evaluated_depsgraph_get())
    from mathutils.bvhtree import BVHTree as _B
    gt_ = _B.FromPolygons([gm_.matrix_world @ v.co for v in gm_.data.vertices], [tuple(p_.vertices) for p_ in gm_.data.polygons])
    nk = mw @ R.pose.bones["neck"].head
    for s_ in "LR":
        side = left if s_ == "L" else -left
        top = tops["R" if s_ == "L" else "L"]                 # same world side of the gorilla
        S = OB["Old"].matrix_world @ OB["Old"].pose.bones["upperarm01." + s_].head
        # aim from his shoulder toward the back of its neck/shoulder on his side; take the nearest gorilla surface point
        # 0.36 m out, so his elbow stays clearly bent (full reach is 0.50 m)
        aim = (top.lerp(V((nk.x, nk.y, top.z)), 0.45) + a * 0.10) - S
        P = S + aim.normalized() * 0.36
        loc, nrm, _, _ = gt_.find_nearest(P)
        W = (loc if loc is not None else P) + (nrm if nrm is not None else V((0, 0, 1))) * (0.035 + pat.get(s_, 0.0))
        HO.key_hand(s_, f, W, (a * 0.8 + V((0, 0, -0.6))).normalized(), V((0, 0, -1)),
                    pole=man + side * 0.75 - a * 0.15 + V((0, 0, 1.0)))
        apply_pose(OB["Old"], s_, "cup_hold", f)
def fit_hug(f, base, man, fd, sw, gap=0.025):
    """key the hug, then slide the gorilla so its torso front sits `gap` from the man's clothes (no interpenetration)"""
    gm_ = OB["Silverback.mesh"]; tor = {vg.index for vg in gm_.vertex_groups if not vg.name.split(".")[0] in ("uparm", "forearm", "hand", "clav") and not vg.name.startswith("fur")}
    bk = man_back_points(f, man)
    bk = {k_: v_ + V((0, 0, 0.03 * math.sin(f * 0.07 + (0 if k_ == "L" else 2.0)))) for k_, v_ in bk.items()}    # slow rub on his back
    for it in range(3):
        hug(SB, f, base, man, face_dir=fd, sway=sw, back=bk); sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        eg = gm_.evaluated_get(dg); ev_ = [eg.matrix_world @ v.co for v in eg.data.vertices if any(g.group in tor and g.weight > 0.5 for g in gm_.data.vertices[v.index].groups)]
        ob_ = OB["Old.body"]
        for m_ in ob_.modifiers:
            if m_.type in ("MASK", "SUBSURF"): m_.show_viewport = False
        dg = bpy.context.evaluated_depsgraph_get(); keep = {vg.index for vg in ob_.vertex_groups if vg.name.startswith(("spine", "neck", "head", "breast", "pelvis", "jaw", "special", "oris", "levator", "orbicularis", "eye"))}
        eb_ = ob_.evaluated_get(dg)
        mv = [eb_.matrix_world @ eb_.data.vertices[v.index].co for v in ob_.data.vertices if any(g.group in keep and g.weight > 0.5 for g in v.groups)]
        gfront = min(p.y for p in ev_ if 0.9 < p.z < 1.75 and abs(p.x - man.x) < 0.22)
        mfront = max(p.y for p in mv if 0.9 < p.z < 1.75 and abs(p.x - man.x) < 0.14) + 0.03   # + shirt thickness
        for m_ in ob_.modifiers:
            if m_.type in ("MASK", "SUBSURF"): m_.show_viewport = True
        base = base + V((0, (mfront + gap) - gfront, 0))
        print("FIT", f, it, round(gfront, 3), round(mfront, 3), "-> base", tuple(round(x, 3) for x in base))
    hug(SB, f, base, man, face_dir=fd, sway=sw, back=bk)
    return base
HUG1K = ((1985, 0.0, 0, (-4, -18)), (2030, -0.45, 0, (-4, -18)), (2090, -0.35, 3, (-2, -24)), (2150, -0.5, -2, (-6, -14)),
         (2210, -0.4, 3, (-3, -22)), (2270, -0.5, -3, (-5, -12)), (2330, -0.35, 2, (-2, -20)), (2394, -0.45, -2, (-4, -16)))
for f, fd, sw, hd in HUG1K:
    hold(HO, f, MAN + V((0, 0, 0.94)), 180.0, spine=-3, head=hd)
for f, fd, sw, hd in HUG1K:
    HUGP = fit_hug(f, HUGP, MAN, fd, sw)
for f, fd, sw, hd in HUG1K:
    man_hold_shoulders(f, MAN, HUGP)
for f, s_ in ((2060, "R"), (2120, "L"), (2180, "R"), (2240, "L"), (2300, "R"), (2362, "L")):      # pats: one hand lifts 4 cm between contacts
    man_hold_shoulders(f, MAN, HUGP, pat={s_: 0.04})
face(OB["Old"], 2030, jaw=2, lids=14, smile=1.0, brows=0.2); face(OB["Old"], 2394, jaw=2, lids=12, smile=1.0)
# ================================================================== B7 2394-2744: he brings the others
SB.stand(2440, HUGP + V((0, 0.35, 0)), 0.0)
gpose(SB, 2440, NEUT); gpose(SB, 2480, {**NEUT, "neck": [("Z", 25)], "head": [("Z", 35)], "jaw": [("X", 12)]}); gpose(SB, 2560, NEUT)
SB.stand(2744, HUGP + V((0, 0.35, 0)), 0.0)
for A, nm, a, b in ((FE, "Female", V((-2.6, 9.0, 0)), V((-1.05, 1.05, 0))), (KI, "Kid", V((2.5, 9.4, 0)), V((1.05, 0.85, 0)))):
    gpose(A, 2394, NEUT)
    a = b + (a - b) * 0.62
    pth = vp([(2400, a), (2640, b)])
    yw = math.degrees(math.atan2(-(b - a).x, (b - a).y)) + 180.0
    A.stand(2394, a, yw); A.locomote(pth, lambda f, yw=yw: yw, 2400, 2640, stride=0.9, step=2)
    A.stand(3180, b, yw)
    vis(nm, [(2394, 3180)])
for f in (2420, 2560, 2700): hold(HO, f, ORIG, 180.0, spine=6, head=(4, 10 if f > 2500 else 0))
arms_down(HO, OB["Old"], 2440, 180.0, ORIG)
face(OB["Old"], 2440, smile=1.0, lids=0); face(OB["Old"], 2700, smile=1.0, jaw=4)
# ================================================================== B8 2744-3180: goodbye; he steps away, the silverback takes his hand and pulls him back
hold(HO, 2750, MAN + V((0, 0, 0.94)), 180.0)
arms_down(HO, OB["Old"], 2750, 180.0, MAN + V((0, 0, 0.93)))
hold(HO, 2795, MAN + V((0, -0.05, 0.94)), 20.0)
arms_down(HO, OB["Old"], 2795, 20.0, MAN + V((0, -0.05, 0.93)))
pa = vp([(2800, MAN + V((0, -0.05, 0))), (2870, V((0.0, -1.5, 0)))])
HO.walk(pa, lambda f: 0.0, 2800, 2870, stride=0.72, crouch=0.0, bob=0.014)
for f in range(2800, 2871, 10): arms_down(HO, OB["Old"], f, 0.0, pa(f) + V((0, 0, 0.93)))
STOP = pa(2870)
SB.stand(2800, HUGP + V((0, 0.1, 0)), 0.0); gpose(SB, 2800, NEUT)
GB = STOP + V((0.30, 0.78, 0))                 # gorilla ground point behind his left side
GRIP = STOP + V((0.20, 0.17, 0.87))           # his left hand held back beside his hip, elbow bent
pg = vp([(2805, HUGP + V((0, 0.1, 0))), (2870, GB)])
SB.locomote(pg, lambda f: 0.0, 2805, 2870, stride=0.9, step=2)
HALF = {"hips": [("X", -20)], "spine": [("X", 2)], "chest": [("X", 6)], "neck": [("X", 10)], "head": [("X", 14)], "jaw": []}
for f in (2885, 2930):      # it reaches its left hand into his; his fingers close round it; he stops and looks back
    hold(HO, f, STOP + V((0, 0, 0.94)), 0.0, spine=2, head=(0, -30 if f == 2885 else -55))
    arms_down(HO, OB["Old"], f, 0.0, STOP + V((0, 0, 0.93)))
    SB.body(f, GB + V((0, 0, 0.06)), 0.0); gpose(SB, f, HALF)
    for n in ("foot.L", "foot.R", "hand.R"): SB.limb(n, f, SB.home(n, GB, 0.0), 0.0)
    SB.limb("hand.L", f, GRIP + V((0.0, 0.07, -0.01)), 0.0, dirw=V((-0.1, -1.0, -0.25)))      # its hand points forward into his
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); eg = OB["Silverback.mesh"].evaluated_get(dg)
    gi = OB["Silverback.mesh"].vertex_groups["hand.L"].index
    hv = [eg.matrix_world @ eg.data.vertices[v.index].co for v in OB["Silverback.mesh"].data.vertices if any(g.group == gi and g.weight > 0.5 for g in v.groups)]
    hv.sort(key=lambda p: p.y); front = sum(hv[:40], V()) / 40                     # its fingertips (nearest him)
    prox = bpy.data.objects.new("GripProxy", bpy.data.meshes.new_from_object(eg)); prox.matrix_world = eg.matrix_world.copy()
    sc.collection.objects.link(prox); bpy.context.view_layer.update()
    print("HANDHOLD", f, grip_object(OB["Old"], "L", f, prox, front + V((0, 0.012, 0.0)), V((0, 1, 0)), finger_dir=V((0, 0, -1))))
    bpy.data.objects.remove(prox)
hold(HO, 2952, STOP + V((0, 0, 0.94)), 30.0, spine=2, head=(0, -60)); arms_down(HO, OB["Old"], 2952, 30.0, STOP + V((0, 0, 0.93)))
SB.limb("hand.L", 2950, GB + V((0.42, -0.25, 0.75)), 0.0)        # lifts the hand off before he turns
# he turns back and they embrace again
H2 = STOP + V((0.0, 0.50, 0))
hold(HO, 2975, STOP + V((0, 0.02, 0.92)), 180.0, spine=-3, head=(-4, 18))
HUG2K = ((2985, 0.0, 0, (-4, 18)), (3040, 0.45, 0, (-4, 18)), (3090, 0.35, 3, (-2, 24)), (3135, 0.5, -2, (-6, 14)), (3180, 0.4, 2, (-3, 20)))
for f, fd, sw, hd in HUG2K:
    hold(HO, f, STOP + V((0, 0.02, 0.94)), 180.0, spine=-3, head=hd)
for f, fd, sw, hd in HUG2K:
    H2 = fit_hug(f, H2, STOP + V((0, 0.02, 0)), fd, sw)
for f, fd, sw, hd in HUG2K:
    man_hold_shoulders(f, STOP + V((0, 0.02, 0)), H2)
for f, s_ in ((3065, "R"), (3112, "L"), (3158, "R")):
    man_hold_shoulders(f, STOP + V((0, 0.02, 0)), H2, pat={s_: 0.04})
face(OB["Old"], 2900, brows=0.6, jaw=4); face(OB["Old"], 3040, lids=12, smile=0.8, brows=0.4)
import random as _r
rr = _r.Random(3)
bits = sorted([o for o in OB if o.name.startswith("LeafBit_")], key=lambda o: o.name)
def burst(objs, f0, origin, speed, frames, timefn=lambda f: f):
    for o in objs:
        o.rotation_mode = 'XYZ'
        p0 = origin + V((rr.uniform(-1.0, 1.0), rr.uniform(-0.3, 0.3), rr.uniform(0.3, 1.6)))
        v = V((rr.uniform(-1.6, 1.6), -speed * rr.uniform(0.5, 1.2), rr.uniform(0.8, 3.0))); spin = V((rr.uniform(-9, 9), rr.uniform(-9, 9), rr.uniform(-9, 9)))
        for f in range(f0 - 1, f0 + frames, 3):
            t = max(0.0, (timefn(f) - timefn(f0)) / 60.0)
            p = p0 + v * t + V((0, 0, -4.9 * t * t)) * 0.35
            if p.z < 0.01: p.z = 0.01
            o.location = p; o.rotation_euler = spin * t
            o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
burst(bits[:40], 2, V((0, 11.0, 0)), 3.0, 150, tw_open)
burst(bits[40:], 1300, V((0, 10.9, 0)), 3.0, 640, tw)
for o in bits[:40]:
    for f, on in ((1, True), (150, False)): o.hide_render = o.hide_viewport = not on; o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
for o in bits[40:]:
    for f, on in ((1, False), (1299, True), (1960, False)): o.hide_render = o.hide_viewport = not on; o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
for o in [x for x in OB if x.name.startswith("BurstBush_")]:
    o.rotation_mode = 'XYZ'; r0 = o.rotation_euler.copy()
    for f0, tf in ((1, tw_open), (1296, tw)):
        for i, f in enumerate(range(f0, f0 + 160, 6)):
            a = 0.35 * math.exp(-i * 0.25) * math.sin(i * 1.7) if i > 0 else 0.0
            o.rotation_euler = (r0.x + a, r0.y + a * 0.6, r0.z); o.keyframe_insert("rotation_euler", frame=f)
for o in [x for x in OB if x.name.startswith("ReleaseWall_")]:
    o.rotation_mode = 'XYZ'; r0 = o.rotation_euler.copy()
    for i, f in enumerate(range(800, 900, 5)):
        a = 0.18 * math.exp(-i * 0.2) * math.sin(i * 1.5) if i > 0 else 0.0
        o.rotation_euler = (r0.x + a, r0.y - a * 0.5, r0.z); o.keyframe_insert("rotation_euler", frame=f)
# ---- dirt clods + dust puffs at every knuckle plant of the two galloping silverbacks
clods = sorted([o for o in OB if o.name.startswith("Clod_")], key=lambda o: o.name); puffs = sorted([o for o in OB if o.name.startswith("Puff_")], key=lambda o: o.name)
def plants(rig, f0, f1):
    out_ = []; prev = None
    for f in range(f0, f1 + 1):
        sc.frame_set(f); z = {s_: (rig.matrix_world @ rig.pose.bones["hand." + s_].head).z for s_ in "LR"}
        if prev:
            for s_ in "LR":
                if prev[s_] > 0.24 and z[s_] <= 0.24: out_.append((f, rig.matrix_world @ rig.pose.bones["hand." + s_].head))
        prev = z
    return out_
ev_ = [(f, p, tw_open) for f, p in plants(OB["SilverbackOpen"], 2, 120)] + [(f, p, tw) for f, p in plants(OB["Silverback"], 1305, 1890)]
print("DUST plants", len(ev_))
ci = 0
for k, (f0, p0, tf) in enumerate(ev_[:len(puffs)]):
    pu = puffs[k]; pu.location = p0 + V((0, 0, 0.04))
    for f, sc_, on in ((f0 - 1, 0.01, False), (f0, 0.3, True)):
        pu.scale = (sc_,) * 3; pu.keyframe_insert("scale", frame=f); pu.hide_render = pu.hide_viewport = not on
        pu.keyframe_insert("hide_render", frame=f); pu.keyframe_insert("hide_viewport", frame=f)
    life = 40 if tf is tw_open else int(40 / 0.12)
    pu.scale = (2.6,) * 3; pu.keyframe_insert("scale", frame=f0 + life)
    pu.hide_render = pu.hide_viewport = True; pu.keyframe_insert("hide_render", frame=f0 + life + 1); pu.keyframe_insert("hide_viewport", frame=f0 + life + 1)
    for j in range(4):
        if ci >= len(clods): break
        o = clods[ci]; ci += 1; v = V((rr.uniform(-0.8, 0.8), rr.uniform(0.2, 1.4), rr.uniform(0.8, 2.0)))
        o.hide_render = o.hide_viewport = True; o.keyframe_insert("hide_render", frame=1); o.keyframe_insert("hide_viewport", frame=1)
        o.hide_render = o.hide_viewport = False; o.keyframe_insert("hide_render", frame=f0); o.keyframe_insert("hide_viewport", frame=f0)
        for f in range(f0, f0 + life + 1, max(2, life // 10)):
            t = (tf(f) - tf(f0)) / 60.0; p = p0 + v * t + V((0, 0, -4.9 * t * t))
            p.z = max(0.01, p.z); o.location = p; o.keyframe_insert("location", frame=f)
        o.hide_render = o.hide_viewport = True; o.keyframe_insert("hide_render", frame=f0 + life + 1); o.keyframe_insert("hide_viewport", frame=f0 + life + 1)
for o in clods[ci:] + puffs[len(ev_):]:
    o.hide_render = o.hide_viewport = True
# dust density fades as the puff grows
dmat = bpy.data.materials["M_Dust"]; dvn = [n for n in dmat.node_tree.nodes if n.type == 'PRINCIPLED_VOLUME'][0]
const_vis()
bpy.ops.wm.save_as_mainfile(filepath=out)
print("ANIM_SAVED", out)
