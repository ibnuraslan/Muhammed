"""SpiderBiteShot v002 stage B: staging, acting, props, spider (keyed in time order), then 02c_camera.py (the ONE camera).
blender -b a.blend --python 02_animate.py -- <vo.mp3 or 'none'> <out.blend> [no_camera]
Blocked at 2.4 words/s from 0.3 s until the client VO arrives (beats.json). Every beat is keyed in its own frame block.
B1 1-218 drop | B2 219-643 paint | B3 644-918 onto the brush | B4 919-1243 ladder | B5 1244-1568 tap, drop, crawl
B6 1569-1718 not a real bite | B7 1719-2093 CGI | B8 2094-2749 video village"""
import bpy, bmesh, sys, math, random, json, os
from mathutils import Vector, Matrix, Quaternion, Euler
from mathutils.bvhtree import BVHTree
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read())
exec(open(PIPE + "/hand_poses.py").read())
exec(open(HERE + "/lib_anim.py").read())
args = sys.argv[sys.argv.index("--") + 1:]
VO, OUT = args[0], args[1]
NOCAM = len(args) > 2
random.seed(19)
END = 2749
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print("LOG", s)
O = bpy.data.objects
for o in O:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
WR, AC, DI, AS = O["Wrangler"], O["Actor"], O["Director"], O["Assistant"]
CL = {n: O[n + ".clothes"] for n in ("Wrangler", "Actor", "Director", "Assistant")}
BTOP, TTOP, TRAY_TOP = sc["BTOP"], sc["TTOP"], sc["TRAY_TOP"]
TRAY_C = Vector(sc["TRAY_C"]); D = Vector(sc["D"])
BRUSH, SPIDER, S_ARM, SILK, ANCH, SPIN = O["Brush"], O["SPIDER"], O["Spider.rig"], O["Silk"], O["Silk.anchor"], O["Spider.spinneret"]
SS = SPIDER.scale.x
B = dict(B1=1, B2=219, B3=644, B4=919, B5=1244, B6=1569, B7=1719, B8=2094)
# v002: the CG grid floor sat at the table's RIM height + 1.2 mm (0.7612), ~10 mm above the inset top the hands rest on
# (0.751): in the CGI beat the resting fingers showed inside the grid. It now lies 1.2 mm over the real top under the
# hand (ray cast), and the real table is hidden during the CGI beat (02b) so its rim cannot poke through the grid.
_TB = None
def _table_top(x, y):
    global _TB
    if _TB is None:
        dg_ = bpy.context.evaluated_depsgraph_get(); e_ = O["SET_Table"].evaluated_get(dg_); m_ = e_.to_mesh(); mw_ = e_.matrix_world
        _TB = BVHTree.FromPolygons([mw_ @ v.co for v in m_.vertices], [p.vertices[:] for p in m_.polygons]); e_.to_mesh_clear()
    o_ = Vector((x, y, 1.5))
    for _ in range(6):
        h_ = _TB.ray_cast(o_, Vector((0, 0, -1)), 2.0)
        if h_[0] is None: return None
        if h_[1].z > 0.6: return h_[0].z
        o_ = h_[0] - Vector((0, 0, 1e-4))
TSURF = _table_top(D.x, D.y)
O["CG_GridFloor"].location.z = TSURF + 0.0012
print("LOG grid floor on the table top", round(TSURF, 4), "->", round(TSURF + 0.0012, 4))

# ================================================================== rigs
CTRL = {}
for r in (WR, AC, DI, AS):
    CTRL[r.name] = make_human_ctrl(r)
    add_hand_limits(r)
    for pb in r.pose.bones: pb.rotation_mode = 'QUATERNION'
    for s in "LR":
        lo = r.pose.bones["lowerarm01." + s]; lo.use_ik_limit_x = True; lo.ik_min_x = math.radians(-40); lo.ik_max_x = math.radians(145)
HUM = {n: Human(CTRL[n]) for n in CTRL}
WRc, ACc, DIc, ASc = (CTRL[n] for n in ("Wrangler", "Actor", "Director", "Assistant"))
HW, HA, HD, HS = (HUM[n] for n in ("Wrangler", "Actor", "Director", "Assistant"))
exec(open(HERE + "/lib_story.py").read())
exec(open(HERE + "/lib_contact.py").read())     # v002: measured hand-on-surface contact

def bvh_eval(obj):
    upd(); dg = bpy.context.evaluated_depsgraph_get(); e = obj.evaluated_get(dg); me = e.to_mesh(); Mw = obj.matrix_world
    b = BVHTree.FromPolygons([Mw @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); e.to_mesh_clear(); return b

# ---- the brush grip: a pinch between thumb and index, brush +X along the fingers (pen hold)
R_PINCH = pinch_rel(WR, "R")
clear_keys_at(WR, CAL)
def wrap_axis_rel(rig, s, grip_local, axis_local=Vector((1, 0, 0)), fwd_local=None):
    """(from the approved EscapeArtist v011) prop frame in the wrist frame for a wrap grip: the handle axis across the palm"""
    Ww = calib(rig, s, "wrap_grip")
    wr, d, n, a = hand_frame_world(rig, s)
    pc = wr.lerp(Wh(rig, "finger3-1." + s), 0.85) + n * 0.022
    A = a.normalized(); D_ = (d - A * d.dot(A)).normalized()
    al = Vector(axis_local).normalized()
    fl = Vector(fwd_local).normalized() if fwd_local is not None else (Vector((0, 1, 0)) if abs(al.y) < 0.9 else Vector((1, 0, 0)))
    fl = (fl - al * fl.dot(al)).normalized()
    Lp = Matrix((al, fl, al.cross(fl))).transposed(); Lw = Matrix((A, D_, A.cross(D_))).transposed()
    R = Lw @ Lp.inverted(); M = R.to_4x4(); M.translation = pc - R @ Vector(grip_local)
    return Ww.inverted() @ M
R_WRAP = wrap_axis_rel(WR, "R", Vector((-0.075, 0, 0)), axis_local=Vector((1, 0, 0)))
clear_keys_at(WR, CAL)
fs(1)
def brush_at(tip, xdir):
    return (Vector(tip), Vector(xdir).normalized())
BRUSH.rotation_mode = 'QUATERNION'

# ================================================================== spider helpers
SA = S_ARM.animation_data or S_ARM.animation_data_create()
# the painted-pattern coordinates (spider space, idle pose) captured here, on the re-loaded file, so they match the render
SA.action = bpy.data.actions["Armature|idle"]
sc.frame_set(1); bpy.context.view_layer.update()
_dg = bpy.context.evaluated_depsgraph_get(); _ev = O["Spider.body"].evaluated_get(_dg); _m = _ev.to_mesh()
_inv = SPIDER.matrix_world.inverted()
_P0 = [_inv @ (O["Spider.body"].matrix_world @ v.co) for v in _m.vertices]; _ev.to_mesh_clear()
_at = O["Spider.body"].data.attributes["pose0"]
for _i, _p in enumerate(_P0): _at.data[_i].vector = _p
log("pose0 z", round(min(p.z for p in _P0), 2), round(max(p.z for p in _P0), 2), "y", round(min(p.y for p in _P0), 2), round(max(p.y for p in _P0), 2))
SA.action = None
ACT = {k: bpy.data.actions["Armature|" + k] for k in ("idle", "walk tight", "walk", "attack")}
TRK = [SA.nla_tracks.new(), SA.nla_tracks.new()]
_ti = [0]
def clip(name, f0, f1, scale=2.5, blend=8):
    """a spider action from f0 to f1 (looped) on the upper NLA track, blended in and out over the base idle"""
    a_ = ACT[name]; t = TRK[1]
    s_ = t.strips.new("%s_%d" % (name, f0), int(f0), a_)
    s_.scale = scale
    alen = (a_.frame_range[1] - a_.frame_range[0]) * scale
    s_.repeat = max(0.2, (f1 - f0) / alen)
    s_.blend_in = blend; s_.blend_out = blend; s_.extrapolation = 'NOTHING'
    return s_
_bi = TRK[0].strips.new("idle_base", 1, ACT["idle"]); _bi.scale = 3.0
_bi.repeat = (END + 10) / ((ACT["idle"].frame_range[1] - ACT["idle"].frame_range[0]) * 3.0); _bi.extrapolation = 'HOLD'
def sp_key(f, loc, yaw=0.0, pitch=0.0, roll=0.0):
    """key the spider root in world (yaw about Z; the spider faces -Y at yaw 0)"""
    SPIDER.rotation_mode = 'QUATERNION'
    q = Euler((math.radians(pitch), math.radians(roll), math.radians(yaw)), 'ZXY').to_quaternion()
    q = (Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(pitch), 3, 'X') @ Matrix.Rotation(math.radians(roll), 3, 'Y')).to_quaternion()
    M = Matrix.Translation(Vector(loc)) @ q.to_matrix().to_4x4() @ Matrix.Scale(SS, 4)
    key_world_while_owned(SPIDER, f, M)

# ================================================================== B1-B3  the prep bench (1-918). The wrangler stands at
# the bench facing +y. The spider lowers itself on silk from the dowel tip to the tray (B1), he paints the pattern (B2),
# lays the brush tip in front of it, it walks up onto the ferrule, he lifts the brush (B3).
WP = Vector((sc["TRAY_C"][0] + 0.03, -1.04, 0.0)); W_YAW = 180.0
SP0 = Vector((TRAY_C.x, TRAY_C.y + 0.015, TRAY_TOP))       # the spider's spot on the tray (facing -y, toward him)
TIP0 = Vector((sc["TRAY_C"][0], sc["TRAY_C"][1] + 0.015, sc["TRAY_TOP"] + 0.30))   # the brush tip over the tray (B1)
def wr_bench(f, flex, side=0.0, twist=0.0):
    stand(HW, WRc, f, WP, W_YAW, flex=flex * 0.4)
    key_spine(WRc, f, flex=flex * 0.6, twist=twist, side=side)
# body: leaning over the bench, breathing
for f in list(range(1, 919, 12)) + [918]:
    br = 1.2 * math.sin(2 * math.pi * f / 200.0)
    lean = pchip([(1, 12.0), (200, 15.0), (260, 24.0), (560, 25.0), (620, 20.0), (700, 25.0), (800, 23.0), (880, 12.0), (918, 9.0)])(f)
    wr_bench(f, lean + br, twist=pchip([(1, 0.0), (300, -4.0), (560, -4.0), (918, 0.0)])(f))
# left hand flat on the cutting mat beside the tray (his left = -x when facing +y)
LH_P = Vector((WP.x - 0.24, -0.62, BTOP + 0.0045))
CS_BENCH = [(bvh_of(O[n]), 'top') for n in ("BENCH_Mat", "BENCH_Table", "BENCH_Tray")]
# v002: every resting hand is placed here and solved ON its surface in the contact post-pass at the end (PRE=False),
# when the whole scene is keyed (solving in-line converged to worse basins for these hands)
PRE = True; POST = []
def SOLVE(): return dict(orient=not PRE, it=0 if PRE else 20)
def job_bench():
    # v002: standing and leaning, his shoulder is right above the bench, so the forearm is near vertical: a flat palm
    # would need ~90 deg of wrist extension (limit 60). He leans on his left FIST on the mat (knuckles down), one spot.
    fs(300); sh = Wh(WR, "upperarm01.L"); FIST = Vector((sh.x - 0.02, sh.y + 0.16, BTOP + 0.05))
    surface_hand(WRc, "L", 300, FIST, (0, 0.15, -1), pose="power_fist", skin=0.0, normal=(1, 0, 0))
    settle(WR, "L", 300, CS_BENCH, log=log, tag="wrangler-bench-fist", curl=False, palm_w=0.0,
           lim=((-60, 60), (-30, 30), (-30, 30)), **SOLVE())
    if not PRE:       # the fist stays put on the mat (the same keys) while he leans and paints
        copy_hand_keys(WR, "L", 300, (1, 600, 918))
        for f in (1, 600, 918):
            settle(WR, "L", f, CS_BENCH, log=log, tag="wrangler-bench-fist-copy", curl=False, palm_w=0.0, orient=False, it=0)
job_bench(); POST.append(job_bench)
# spider: B1 descends head-down on the silk from the dowel tip, flips onto its feet as it lands (f165-185)
SPIDER.location = TIP0
drop = pchip([(1, 0.07), (60, 0.13), (120, 0.21), (160, 0.245), (175, 0.252)])   # head-down: the head stays above the tray
for f in range(1, 176, 3):
    d_ = drop(f); p = TIP0 - Vector((0, 0, d_))
    sp_key(f, p + Vector((0, 0, -0.012)), yaw=20 * math.sin(f / 30.0), pitch=90.0)
land = TIP0 - Vector((0, 0, 0.27))
sp_key(185, Vector((SP0.x, SP0.y, TRAY_TOP)), yaw=0.0, pitch=0.0)
sp_key(200, Vector((SP0.x, SP0.y, TRAY_TOP)), yaw=0.0, pitch=0.0)
SPIN.location = (0.0, 0.62, 0.30)
vis(SILK, 1, True); vis(SILK, 200, False)
clip("walk tight", 176, 200, scale=2.5)
# B2: the paint strokes (brush tip on the abdomen, front to back); the pattern grows with each stroke
def abd(f, y, z, x=0.0):
    fs(f); return SPIDER.matrix_world @ Vector((x, y, z))
XD_PAINT = Vector((0.15, 0.75, -0.64)).normalized()     # from his hand down toward the spider (over its head)
strokes = [(285, 0.0), (320, -0.10), (355, 0.10), (390, 0.0), (425, -0.12), (460, 0.12), (495, 0.0), (530, 0.05)]
PAINT = []
# brush keys: waiting (B1), approach, strokes, lift (B2), lay down (B3)
def bk(f, spec, tol=12):
    Rk = R_WRAP if f >= 919 else R_PINCH
    pose = "wrap_grip" if f >= 919 else "pinch"
    """key his right hand so the brush (always in his pinch, Child Of the wrist) puts its tip at spec[0] pointing along
    spec[1]; the brush is round, so its roll is free: the roll that keeps the wrist most comfortable is chosen"""
    tip, X = spec; grip = tip - X * 0.088
    perp = X.cross(Vector((0, 0, 1)));  perp = perp if perp.length > 1e-3 else X.cross(Vector((1, 0, 0)))
    perp.normalize(); best = None
    for r in range(0, 360, 30):
        Z = Matrix.Rotation(math.radians(r), 3, X) @ perp
        Kw = KM(grip, X, Z)
        e, a = key_prop_hand(WRc, "R", f, Kw, Rk, pose=pose, tol_deg=999)
        c = a + e * 1000
        if best is None or c < best[0]: best = (c, Kw)
    LOG_GRIP.append((f,) + key_prop_hand(WRc, "R", f, best[1], Rk, pose=pose, tol_deg=tol))
LOG_GRIP = []
# the brush rides in his right-hand pinch for the whole film (Child Of the wrist, calibrated pinch frame)
c_ = BRUSH.constraints.new('CHILD_OF'); c_.name = "own_hand"; c_.target = WR; c_.subtarget = "wrist.R"
c_.inverse_matrix = Matrix.Identity(4)
key_basis(BRUSH, 1, R_PINCH); key_basis(BRUSH, 918, R_PINCH); key_basis(BRUSH, 919, R_WRAP)
set_interp(BRUSH, 'CONSTANT')
HOLD0 = brush_at(TIP0, Vector((0.05, 0.55, -0.83)))
# the B1 silk hangs from the brush tip (an anchor parented to the brush)
ANCH.parent = BRUSH; ANCH.location = Vector(sc["BRUSH_TIP"])
for f in (1, 120, 200):
    bk(f, HOLD0)
bk(250, brush_at(abd(250, 0.10, 0.85), XD_PAINT))
for k, (f0, x) in enumerate(strokes):
    for df, y, z in ((0, 0.08, 0.64), (14, 0.32, 0.72), (26, 0.56, 0.60), (33, 0.48, 0.70)):
        bk(f0 + df, brush_at(abd(f0 + df, y, z, x), XD_PAINT))
    PAINT.append((f0, k / len(strokes))); PAINT.append((f0 + 26, (k + 1) / len(strokes)))
bk(600, brush_at(abd(600, 0.20, 2.2), XD_PAINT))
bk(640, brush_at(abd(640, -1.5, 1.8), Vector((0.05, 0.85, -0.5))))
pn = bpy.data.materials["M_Spider"].node_tree.nodes["Paint"]
pn.outputs[0].default_value = 0.0; pn.outputs[0].keyframe_insert("default_value", frame=1)
for f, v in PAINT:
    pn.outputs[0].default_value = v; pn.outputs[0].keyframe_insert("default_value", frame=f)
# B3: the brush tip laid on the tray in front of the spider; it walks up the bristles onto the ferrule
XD_LAY = Vector((0.0, 0.82, -0.57)).normalized()
LAY_TIP = Vector((SP0.x, SP0.y - 0.040, TRAY_TOP + 0.0015))
LAY = brush_at(LAY_TIP, XD_LAY)
bk(680, LAY); bk(812, LAY)
def on_brush(u, up=0.0100):
    """world point on the top of the laid brush, u metres back from the tip, and the brush axis (toward the tip)"""
    p = LAY_TIP - XD_LAY * u
    n = Vector((0, 0, 1)) - XD_LAY * XD_LAY.z; n.normalize()
    return p + n * up
slope = math.degrees(math.asin(-XD_LAY.z))
clip("walk tight", 690, 790, scale=2.5)
sp_key(690, Vector((SP0.x, SP0.y, TRAY_TOP)), yaw=0.0)
sp_key(725, Vector((SP0.x, SP0.y - 0.030, TRAY_TOP)), yaw=0.0)
sp_key(745, on_brush(0.004, 0.002), yaw=0.0, pitch=-slope * 0.6)
sp_key(770, on_brush(0.024), yaw=0.0, pitch=-slope)
sp_key(790, on_brush(0.040), yaw=0.0, pitch=-slope)
owner_switch(SPIDER, 800, BRUSH, None, log=log)
# lift the brush (the spider on the ferrule) up in front of his face
fs(860); _e = (Wh(WR, "eye.L") + Wh(WR, "eye.R")) / 2
bk(860, brush_at(_e + Vector((0.10, 0.40, -0.36)), Vector((0.15, 0.85, 0.2))))
bk(918, brush_at(_e + Vector((0.10, 0.40, -0.33)), Vector((0.15, 0.85, 0.25))))
# head: watches the spider drop, the strokes, the walk; looks at it on the brush
for f in (1, 120, 200, 260, 330, 400, 470, 540, 610, 700, 760, 800, 860, 918):
    fs(f); look_at(WRc, f, SPIDER.matrix_world.translation, limit=(60, 34))
key_face(WR, 1, brow=0.2); key_face(WR, 260, squint=0.5, brow=-0.3); key_face(WR, 560, squint=0.4, brow=-0.2)
key_face(WR, 700, brow=0.3); key_face(WR, 880, smile=0.25, brow=0.3)
blinks(WR, [90, 230, 610, 830])

# ================================================================== B4-B8  the wrangler on the ladder (919-2749)
# relocated at the flash (918/919, the camera inside the lamp). The ladder's steps are found by ray casts.
LAD = O["SET_Ladder"]; LB = bvh_eval(LAD)
STEPS = []
for k, yy in enumerate([-0.15, -0.22, -0.325, -0.40]):
    h = LB.ray_cast(Vector((0.08, yy, 1.70)), Vector((0, 0, -1)), 2.0)
    STEPS.append(h[0] if h[0] is not None else Vector((0.08, yy, 0.30 + 0.293 * k)))
log("ladder steps", [tuple(round(v, 3) for v in s_) for s_ in STEPS])
def step_feet(k):
    p = STEPS[k]; return {"L": Vector((0.085, p.y + 0.075, p.z + WRc.BN["foot.L"].head_local.z)),
                          "R": Vector((-0.085, p.y + 0.075, p.z + WRc.BN["foot.R"].head_local.z))}
L_YAW = 0.0     # faces -y
def lad_root(f, k_feet_z, y, flex=6.0, side=0.0, twist=0.0):
    HW.key_root(f, Vector((0.0, y, k_feet_z + HW.root_head.z - 0.04)), yaw=L_YAW, flex=flex * 0.4, side=side * 0.3)
    key_spine(WRc, f, flex=flex * 0.6, side=side * 0.7, twist=twist)
def foot_key(s, f, P, lift=0.0, fwd=0.0):
    a = WRc.BN["foot." + s].head_local
    M = Matrix.Translation(Vector(P) + Vector((0, -fwd, lift))) @ Matrix.Translation(-a) @ WRc.rest("IK_foot." + s)
    WRc.key_world("IK_foot." + s, f, M)
    key_pole(WRc, s, f, Vector(P) + Vector((0.05 if s == "L" else -0.05, -0.6, 0.45)), kind="knee")
# the climb: step 0 -> step 2 (right foot leads each step), then standing on step 2 (z ~0.89) for the rest of the film
SEQ = [(919, 0, 0), (930, 0, 0)]
fz = lambda k: STEPS[k].z
def climb():
    cur = {"L": 0, "R": 0}
    t = 965
    keys = []
    for k in (1, 2):
        for s in ("R", "L"):
            P0 = step_feet(cur[s])[s]; P1 = step_feet(k)[s]
            foot_key(s, t, P0)
            mid = P0.lerp(P1, 0.5); foot_key(s, t + 10, Vector((mid.x, P0.y + 0.06, max(P0.z, P1.z) + 0.10)))
            foot_key(s, t + 20, P1)
            cur[s] = k
            other = "L" if s == "R" else "R"
            foot_key(other, t, step_feet(cur[other])[other]); foot_key(other, t + 20, step_feet(cur[other])[other])
            t += 26
        keys.append(t)
    return t
fs(919)
for s in "LR": foot_key(s, 919, step_feet(0)[s])
t_end = climb()
for s in "LR":
    for f in (t_end, 2749): foot_key(s, f, step_feet(2)[s])
log("climb ends", t_end)
rz = pchip([(919, fz(0)), (965, fz(0)), (991, fz(0) + 0.12), (1017, fz(1)), (1043, fz(1) + 0.12), (1069, fz(2)), (2749, fz(2))])
ry = pchip([(919, STEPS[0].y + 0.10), (1017, STEPS[1].y + 0.10), (1069, STEPS[2].y + 0.10), (2749, STEPS[2].y + 0.10)])
for f in list(range(919, 1060, 4)) + list(range(1060, 2750, 12)) + [2749]:
    reach = pchip([(919, 0.0), (1090, 0.0), (1160, 1.0), (2749, 1.0)])(f)
    br = 1.0 * math.sin(2 * math.pi * f / 210.0)
    lad_root(f, rz(f), ry(f), flex=8.0 + 6 * reach + br, side=-9.0 * reach, twist=8.0 * reach)
# left hand: slides up the +x rail while climbing, then rests on the top cap
def rail_pt(z):
    # the front rail at height z (x ~ +0.255), interpolated between the steps' y
    ys = [(0.0, 0.0), (STEPS[0].z, STEPS[0].y), (STEPS[1].z, STEPS[1].y), (STEPS[2].z, STEPS[2].y), (STEPS[3].z, STEPS[3].y), (1.83, -0.55)]
    for (z0, y0), (z1, y1) in zip(ys, ys[1:]):
        if z0 <= z <= z1: return Vector((0.255, y0 + (y1 - y0) * (z - z0) / max(1e-6, z1 - z0), z))
    return Vector((0.255, -0.55, z))
TOPCAP = Vector((0.13, -0.50, 1.835))
LADB = bvh_of(LAD); CS_LAD_TOP = [(LADB, 'top')]
def rail_face(z):
    """v002: the measured outer (+x) face of the rail at height z (v001's x=0.255 was 5 cm off the tapering rail)"""
    p0 = rail_pt(z)
    for dy in (0.0, -0.02, 0.02, -0.04, 0.04, -0.06, 0.06, -0.09, 0.09):
        h = LADB.ray_cast(Vector((1.0, p0.y + dy, z)), Vector((-1, 0, 0)), 2.0)
        if h[0] is not None and h[1].x > 0.6: return h[0]
    return p0
def job_ladder():
    # v002: his left hand rests on the ladder's top cap for the whole climb and after (it stays put while his body
    # rises; v001 slid it up a rail 5 cm off the tapering stile). The top cap only spans y -0.66..-0.54 (v001's
    # TOPCAP at -0.50 was past its edge). Solved once at 1095, the same keys at every other key frame.
    surface_hand(WRc, "L", 1095, Vector((0.12, -0.60, 1.830)), (-1.0, -0.3, 0.0), pose="flat_palm", skin=0.013)
    settle(WR, "L", 1095, CS_LAD_TOP, log=log, tag="wrangler-topcap", **SOLVE())
    if not PRE:
        r_, x_ = settle(WR, "L", 1095, CS_LAD_TOP, log=log, tag="wrangler-topcap", orient=False, it=0)
        for f in (1069, 2749):     # re-solved from the 1095 solution (his body differs a little)
            copy_hand_keys(WR, "L", 1095, (f,))
            settle(WR, "L", f, CS_LAD_TOP, log=log, tag="wrangler-topcap", **SOLVE())
    # from the floor and the first steps the cap is out of reach: the free arm hangs inside the rails until he reaches up
    for f in (919, 965, 1017):
        hang_hand(WRc, "L", f, swing=0.10, out=-0.04, lift=0.05)
    if not PRE:   # he brings the hand down onto the cap from above (it went through the cap's edge on the way up)
        copy_hand_keys(WR, "L", 1069, (1050,))
        settle(WR, "L", 1050, CS_LAD_TOP, log=log, tag="wrangler-cap-approach", orient=False, it=0, x0=(60.0, 0.0, 0.0))
job_ladder(); POST.append(job_ladder)
# right hand: the brush (spider on the ferrule) near his chest while climbing, then out over the actor's hand
HOLD_L = lambda f: brush_at(Vector((-0.30, ry(f) - 0.42, rz(f) + 1.28)), Vector((-0.45, -0.6, 0.65)))
for f in (919, 965, 1017, 1069, 1095):
    bk(f, HOLD_L(f))
TIP_OVER = Vector((D.x, D.y, 1.98))
XD_OUT = Vector((-0.80, -0.25, -0.30)).normalized()
for f in (1165, 1240, 1290):
    bk(f, brush_at(TIP_OVER, XD_OUT))
# B5: three taps on the handle (quick dips of the hand), the spider lets go at 1405
for t0 in (1300, 1338, 1376):
    bk(t0, brush_at(TIP_OVER, XD_OUT)); bk(t0 + 5, brush_at(TIP_OVER + Vector((0, 0, -0.012)), XD_OUT)); bk(t0 + 12, brush_at(TIP_OVER, XD_OUT))
for f in (1405, 1480):
    bk(f, brush_at(TIP_OVER, XD_OUT))
bk(1560, brush_at(TIP_OVER + Vector((0.10, -0.05, 0.12)), Vector((-0.6, -0.3, 0.2))))
for f in (1700, 2749):
    bk(f, brush_at(Vector((-0.18, -0.65, 2.0)), Vector((-0.3, -0.6, 0.6))))
for f, tgt in ((919, None), (1060, TIP_OVER), (1250, TIP_OVER), (1405, TIP_OVER), (1440, D + Vector((0, 0, 0.6))), (1480, D), (1600, D),
               (1750, D), (2200, Vector((-0.4, -2.6, 1.2))), (2749, D)):
    if tgt is None:
        fs(f); tgt = BRUSH.matrix_world.translation
    look_at(WRc, f, tgt, limit=(60, 55))
key_face(WR, 1300, squint=0.4, brow=-0.3); key_face(WR, 1480, brow=0.4); key_face(WR, 2300, smile=0.4)
blinks(WR, [1000, 1180, 1500, 1800, 2150, 2450])

# ================================================================== the actor: seated at the table (whole film, seen from B4)
ASEAT = Vector((sc["ACT_SEAT"][0], sc["ACT_SEAT"][1] - 0.04, 0.0)); A_YAW = 0.0   # faces -y
fs(1)
AZ = seat_snap(HA, ACc, 1, Vector((ASEAT.x, ASEAT.y, 0.98)), A_YAW, CL["Actor"], 0.455, (ASEAT.x, ASEAT.y))
ASEAT.z = AZ
FEET_A = {"L": Vector((ASEAT.x + 0.11, ASEAT.y - 0.42, ACc.BN["foot.L"].head_local.z)), "R": Vector((ASEAT.x - 0.11, ASEAT.y - 0.40, ACc.BN["foot.R"].head_local.z))}
flinch = pchip([(1, 0.0), (1615, 0.0), (1628, 1.0), (1660, 0.6), (1700, 0.0), (2749, 0.0)])
for f in list(range(1, 2750, 10)) + [1620, 1625, 1628, 1635, 2749]:
    br = 1.0 * math.sin(2 * math.pi * f / 190.0)
    seat_root(HA, ACc, f, ASEAT, A_YAW, flex=6.0 - 4 * flinch(f))
    key_spine(ACc, f, flex=14.0 + br - 8 * flinch(f), side=-2.0, twist=-6.0)
    plant_feet(ACc, f, FEET_A, A_YAW)
# left hand flat on the table at D (the back of the hand is where the spider lands), right hand on his right thigh
HAND_P = Vector((D.x, D.y - 0.015, TTOP))
CS_TABLE = [(bvh_of(O["SET_Table"]), 'top'), (bvh_of(O["CG_GridFloor"]), 'top')]   # the CG grid lies 1.2 mm over it
# one resting hand shape, solved at 1600 and keyed identically at every other key (no in-between dips); during the
# fake flinch (1615-1700) his body pulls the hand up off the table with the same keys
surface_hand(ACc, "L", 1600, HAND_P, (0.08, -1, 0), pose="flat_palm", skin=0.016)
apply_pose(AC, "L", "flat_palm", 1600, spread=5)
settle(AC, "L", 1600, CS_TABLE, log=log, tag="actor-table")
copy_hand_keys(AC, "L", 1600, (1, 1625, 1640, 1700, 2749))
for f in (1, 1625, 1640, 1700, 2749):
    settle(AC, "L", f, CS_TABLE, log=log, tag="actor-table-copy", orient=False, it=0)
# v002: his right hand rests flat on the table too, to his right of the left one (v001 had it sunk ~77 mm into his
# thigh; a curved, moving trouser leg was not a reliable surface for it)
fs(1); RSIDE = 1 if Wh(AC, "upperarm01.R").x > ASEAT.x else -1
HAND_R = Vector((D.x + RSIDE * 0.26, D.y + 0.03, TTOP))
surface_hand(ACc, "R", 1600, HAND_R, (-0.08 * RSIDE, -1, 0), pose="flat_palm", skin=0.016)
apply_pose(AC, "R", "flat_palm", 1600, spread=5)
settle(AC, "R", 1600, CS_TABLE, log=log, tag="actor-tableR")
copy_hand_keys(AC, "R", 1600, (1, 1614, 1625, 1640, 1700, 2749))
for f in (1, 1614, 1625, 1640, 1700, 2749):
    # in the fake flinch his body pulls back with the arm at full stretch: the right hand jerks up 4 cm too (else the
    # index dragged ~2 mm into the table)
    settle(AC, "R", f, CS_TABLE, log=log, tag="actor-tableR-copy", orient=False, it=0,
           x0=(40.0, 0.0, 0.0) if f in (1625, 1640) else (0.0, 0.0, 0.0))
# +1 mm breathing margin on every key of both hands: his breathing moves the forearm bones, which shifts the skin at the
# edge of the hand by ~1 mm while the wrist itself stays put
for s_, keys_ in (("L", (1, 1600, 1625, 1640, 1700, 2749)), ("R", (1, 1600, 1614, 1625, 1640, 1700, 2749))):
    for f in keys_:
        settle(AC, s_, f, CS_TABLE, log=log, tag="actor-breath-margin", orient=False, it=0, x0=(1.0, 0.0, 0.0))
# dense resting keys: one resting key can't hold the hand on the table all film (his posture changes the forearm angle and
# the wrist limit pitches the hand), so: keep the solved 1600 key and the flinch keys, full settle every 60 frames
KEEP_ = {1600, 1614, 1625, 1640, 1700}
for s_ in "LR":
    names_ = ["IK_hand." + s_, "Pole_elbow." + s_] + ["finger%d-%d.%s" % (k, j, s_) for k in range(1, 6) for j in (1, 2, 3)]
    for fc in iter_fcurves(AC.animation_data.action):
        if any('pose.bones["%s"]' % n in fc.data_path for n in names_):
            for i in reversed([i for i, k in enumerate(fc.keyframe_points) if round(k.co.x) not in KEEP_]):
                fc.keyframe_points.remove(fc.keyframe_points[i])
            fc.update()
    for f in sorted(set(list(range(1, 1600, 60)) + [1580] + list(range(1760, 2750, 60)) + [2749])):
        settle(AC, s_, f, CS_TABLE, log=log, tag="actor-dense", x0=(0.0, 0.0, 0.0))
    repair(AC, s_, 1, 2749, CS_TABLE, step=2, log=log, tag="actor-dense-repair")
# head: up at the brush, follows the spider down, onto his hand; the fake flinch; looks to video village later
for f, tgt in ((1, TIP_OVER), (1060, TIP_OVER), (1300, TIP_OVER), (1405, TIP_OVER), (1440, D + Vector((0, 0, 0.6))), (1480, D),
               (1600, D), (1628, D + Vector((0, 0.1, 0.3))), (1700, D), (2150, Vector((-0.4, -2.6, 1.2))), (2400, Vector((0.0, -0.4, 2.4))), (2749, D)):
    look_at(ACc, f, tgt, limit=(60, 55))
key_face(AC, 1, brow=0.5); key_face(AC, 1300, brow=0.7, jaw=0.1); key_face(AC, 1480, brow=0.8, jaw=0.15)
key_face(AC, 1615, brow=0.6); key_face(AC, 1628, brow=-0.8, squint=0.9, jaw=0.35); key_face(AC, 1680, brow=0.3, squint=0.2)
key_face(AC, 2150, smile=0.4, brow=0.3); key_face(AC, 2749, smile=0.3, brow=0.2)
blinks(AC, [300, 900, 1150, 1350, 1530, 1750, 2000, 2250, 2500])

# ================================================================== the spider on the set: the drop and the crawl (B5-B6)
fs(1400)
ANCH2 = bpy.data.objects.new("Silk2.anchor", None); sc.collection.objects.link(ANCH2); ANCH2.parent = BRUSH
ANCH2.location = Vector((0.050, 0, 0)); ANCH2.empty_display_size = 0.005
SILK2 = SILK.copy(); SILK2.data = SILK.data.copy(); SILK2.name = "Silk2"; sc.collection.objects.link(SILK2); SILK2.parent = ANCH2
SILK2.animation_data_clear(); SILK2.constraints[0].target = SPIN
vis(SILK2, 1, False); vis(SILK2, 1405, True); vis(SILK2, 1500, False)
# the ferrule spot -> slides to the tip -> drops on the silk (head down) -> lands on the back of his hand
owner_switch(SPIDER, 1395, None, None, log=log)
fs(1395); M95 = SPIDER.matrix_world.copy()
fs(1405); tipw = BRUSH.matrix_world @ Vector((0.050, 0, -0.030))
sp_key(1400, M95.translation, yaw=0.0, pitch=0.0)
sp_key(1405, tipw + Vector((0, 0, -0.012)), yaw=0.0, pitch=90.0)
# where his hand's back is (ray down onto his evaluated body at the landing frame)
fs(1480); AB = bvh_eval(O["Actor.body"])
LAND_XY = Vector((D.x, D.y - 0.030, 0))
hit = AB.ray_cast(Vector((LAND_XY.x, LAND_XY.y, TTOP + 0.3)), Vector((0, 0, -1)), 0.5)
HTOP = hit[0] if hit[0] is not None else Vector((LAND_XY.x, LAND_XY.y, TTOP + 0.03))
log("hand top", tuple(round(v, 4) for v in HTOP))
dd = pchip([(1405, 0.0), (1420, 0.05), (1450, 0.45), (1470, 0.95), (1478, 1.0)])
L_ = tipw.z - 0.012 - HTOP.z
for f in range(1406, 1479, 2):
    u = dd(f); p = Vector((tipw.x, tipw.y, tipw.z - 0.012 - L_ * u))
    sp_key(f, p, yaw=15 * math.sin(f / 9.0), pitch=90.0 * (1 - smoothstep((f - 1462) / 16.0)))
sp_key(1484, HTOP, yaw=-15.0, pitch=0.0)
owner_switch(SPIDER, 1486, AC, "wrist.L", log=log)
fs(1486); M_land = SPIDER.matrix_world.copy()
# crawl toward his wrist (+y along the hand), then stop and rear up (B6), the bite in the CGI beat (B7)
def hand_pt(f, du):
    fs(f); W_ = AC.matrix_world @ AC.pose.bones["wrist.L"].matrix
    return W_
clip("walk tight", 1490, 1560, scale=2.5)
clip("attack", 1600, 1660, scale=2.0)
clip("attack", 1925, 1985, scale=2.0)
key_world_while_owned(SPIDER, 1486, M_land)
key_world_while_owned(SPIDER, 1490, M_land)
fs(1560); W0 = AC.matrix_world @ AC.pose.bones["wrist.L"].matrix
M_c = Matrix.Translation(Vector((-0.003, -0.022, 0.001))) @ M_land
key_world_while_owned(SPIDER, 1560, M_c)
key_world_while_owned(SPIDER, 2749, M_c)

# ================================================================== video village: the director and her assistant seated
def seated(H, ctrl, rig, cl, x, f0=1, f1=2749):
    p = Vector((x, sc["CHAIR_Y"] + 0.02, 0.98)); yaw = 180.0
    z = seat_snap(H, ctrl, 1, p, yaw, cl, sc["CHAIR_SEAT"] + 0.004, (x, sc["CHAIR_Y"])); p.z = z
    feet = {"L": Vector((x - 0.11, sc["CHAIR_Y"] + 0.40, ctrl.BN["foot.L"].head_local.z)), "R": Vector((x + 0.11, sc["CHAIR_Y"] + 0.42, ctrl.BN["foot.R"].head_local.z))}
    return p, yaw, feet
DP, DY, DF = seated(HD, DIc, DI, CL["Director"], sc["CHAIR_X"][0])
SP_, SY, SF = seated(HS, ASc, AS, CL["Assistant"], sc["CHAIR_X"][1])
SCR = Vector(sc["SCR_C"])
CLAP = list(range(2140, 2740, 20))
for H, ctrl, rig, P_, Y_, F_, ph in ((HD, DIc, DI, DP, DY, DF, 0.0), (HS, ASc, AS, SP_, SY, SF, 1.3)):
    for f in list(range(1, 2750, 12)) + [2749]:
        br = 1.0 * math.sin(2 * math.pi * f / 200.0 + ph)
        seat_root(H, ctrl, f, P_, Y_, flex=4.0)
        key_spine(ctrl, f, flex=8.0 + br, twist=0.0)
        plant_feet(ctrl, f, F_, Y_)
    # hands on the armrests until the claps, then clapping in front of the chest, then hands in the lap
    fs(1)
    def job_armrest(rig=rig, ctrl=ctrl, P_=P_):
      # v002: seated, the same pose at every key: solve at 1200 (best of four elbow poles), the same keys at 1 and 2100
      ci = 0 if rig is DI else 1
      xs_ = {}
      for f in (1200,):
        for s_ in "LR":
            fs(f); sh = Wh(rig, "upperarm01." + s_); sg = 1 if sh.x > P_.x else -1
            # v002: the palm on the measured top of that armrest bar, fingers forward along it
            arm_o = min((O["VV_DirChair_%d_Arm%d" % (ci, k)] for k in (-1, 1)),
                        key=lambda o: abs((o.matrix_world @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8)).x - (P_.x + sg * 0.3)))
            bb = [arm_o.matrix_world @ Vector(c) for c in arm_o.bound_box]
            cx = sum(v.x for v in bb) / 8; ytop = max(v.y for v in bb); ztop = max(v.z for v in bb)
            arm = Vector((cx, ytop - 0.115, ztop))          # forearm along the bar, fingers over its front end
            fwd_ = (Wh(rig, "eye.L") + Wh(rig, "eye.R")) / 2 - Wh(rig, "head"); fwd_.z = 0; fwd_.normalize()
            oth_ = Wh(rig, "upperarm01." + ("R" if s_ == "L" else "L")); lat_ = sh - oth_; lat_.z = 0; lat_.normalize()
            poles_ = [sh + lat_ * 0.15 - fwd_ * 0.40 + Vector((0, 0, -0.30)), sh + lat_ * 0.35 - fwd_ * 0.35 + Vector((0, 0, -0.45)),
                      sh + lat_ * 0.05 - fwd_ * 0.45 + Vector((0, 0, -0.20)), None]
            AB_ = [(bvh_of(arm_o), 'top')]; best_ = None
            # starts: neutral, and the other hand's solution mirrored (lift, pitch same; roll flipped)
            starts_ = [(0.0, 0.0, 0.0)] + ([(xs_["L"][0], xs_["L"][1], -xs_["L"][2]), (14.5, 10.0, 14.4), (8.5, 10.0, 10.0)]
                                           if s_ == "R" and "L" in xs_ else [])
            for pi_, pole_ in enumerate(poles_ if not PRE else poles_[:1]):
                for x0_ in starts_:
                    surface_hand(ctrl, s_, f, arm, (0, 1, -0.05), pose="flat_palm", skin=0.012, pole=pole_)
                    r_, xr_ = settle(rig, s_, f, AB_, log=log, tag="crew-armrest-pole%d" % pi_, x0=x0_,
                                     lim=((-10, 40), (-15, 15), (-15, 15)), **SOLVE())
                    c_ = hand_cost(r_)
                    if best_ is None or c_ < best_[0]: best_ = (c_, pi_, x0_)
            if not PRE:
                pole_ = poles_[best_[1]]
                surface_hand(ctrl, s_, f, arm, (0, 1, -0.05), pose="flat_palm", skin=0.012, pole=pole_)
                rS_, xs_[s_] = settle(rig, s_, f, AB_, log=log, tag="crew-armrest-best%d" % best_[1], x0=best_[2],
                                    lim=((-10, 40), (-15, 15), (-15, 15)), **SOLVE())
                if s_ == "R":       # her/his solved left hand mirrored about the chair's centre line, if that rests better
                    mirror_hand(rig, f, P_.x, "L", "R")
                    rM_, _ = settle(rig, "R", f, AB_, log=log, tag="crew-armrest-mirror", orient=False, it=0)
                    if hand_cost(rM_) >= hand_cost(rS_):
                        surface_hand(ctrl, s_, f, arm, (0, 1, -0.05), pose="flat_palm", skin=0.012, pole=pole_)
                        settle(rig, s_, f, AB_, log=log, tag="crew-armrest-best%d" % best_[1], x0=best_[2],
                               lim=((-10, 40), (-15, 15), (-15, 15)), **SOLVE())
                    else:
                        log("CONTACT crew-armrest: mirrored L hand kept for", rig.name)
                copy_hand_keys(rig, s_, 1200, (1, 2100))
                for fb in (1, 2100):
                    settle(rig, s_, fb, AB_, log=log, tag="crew-armrest-copy", orient=False, it=0)
    job_armrest(); POST.append(job_armrest)
    for i, f0_ in enumerate(CLAP):
        f = f0_ + (0 if rig is DI else 9)
        # v002: 20 cm out, 4 cm under the shoulders (v001's 32 cm out / 20 cm under put their hands inside the monitor cart)
        fs(f); chest = (Wh(rig, "upperarm01.L") + Wh(rig, "upperarm01.R")) / 2 + Vector((0, 0.20, -0.04))
        dd_ = Vector((0, 0.55, 0.85)).normalized()
        for s_ in "LR":
            sh = Wh(rig, "upperarm01." + s_); out = Vector((1 if sh.x > P_.x else -1, 0, 0))
            gap = 0.017 if i % 2 == 0 else 0.11
            pc = chest + out * gap
            apply_pose(rig, s_, "flat_palm", f)
            HUM[rig.name].key_hand(s_, f, pc - dd_ * 0.075, dd_, -out, pole=sh + Vector((0, 0.1, -0.35)) + out * 0.35)
    for f in ():
        for s_ in "LR":
            fs(f); th = Wh(rig, "upperleg02." + s_).lerp(Wh(rig, "lowerleg01." + s_), 0.6)
            surface_hand(ctrl, s_, f, th + Vector((0, 0, 0.07)), (0, 1, -0.1), pose="relaxed", skin=0.012)
    for f, tgt in ((1, SCR), (1500, Vector((-0.6, -0.4, 1.4))), (1720, SCR), (2200, SCR), (2440, SCR), (2500, None), (2580, None), (2660, SCR), (2749, SCR)):
        if tgt is None:
            fs(f); other = (DI if rig is AS else AS); tgt = (Wh(other, "eye.L") + Wh(other, "eye.R")) / 2
        look_at(ctrl, f, tgt, limit=(60, 40))
    key_face(rig, 1, brow=0.1); key_face(rig, 2140, smile=1.0, brow=0.5); key_face(rig, 2749, smile=1.0, brow=0.45)
    blinks(rig, [200 + int(ph * 50), 700, 1300, 1900, 2300 + int(ph * 30), 2600])

# ================================================================== v002 contact post-pass (every resting hand ON its surface)
PRE = False
for job in POST: job()
# v002 repair pass: every frame of every resting hand checked against its surface; a lift-only key wherever any part
# dips below 0.3 mm (the wrist limit pitches the fingers down between keys when the forearm angle changes)
# (the actor's hands are not in this list: they were solved densely and repaired BEFORE the spider was keyed onto the
# left one; moving them here would leave the spider's world-keyed crawl off the hand)
for rig_, s_, f0_, f1_, surf_ in ((WR, "L", 1, 918, CS_BENCH),
                                  (WR, "L", 1069, 2749, CS_LAD_TOP), (DI, "L", 1, 2135, None), (DI, "R", 1, 2135, None),
                                  (AS, "L", 1, 2144, None), (AS, "R", 1, 2144, None)):
    if surf_ is None:
        ci_ = 0 if rig_ is DI else 1
        surf_ = [(bvh_of(O["VV_DirChair_%d_Arm%d" % (ci_, k)]), 'top') for k in (-1, 1)]
    repair(rig_, s_, f0_, f1_, surf_, log=log, tag="repair")
cut(WR, 918)
for r in (WR, AC, DI, AS):
    n = quat_continuity(r)
log("quat flips fixed")
bpy.context.scene["LOG_ANIM"] = "\n".join(LOG[-200:])
if not NOCAM:
    exec(open(HERE + "/02b_cg.py").read())
    for o_ in (O["Actor.body"], O["Spider.body"], O["Spider.eyes"]):
        vis(o_, 1, True)
    for n_ in ('CG_HandWire', 'CG_SpiderWire'):
        bpy.data.objects.remove(O[n_], do_unlink=True)
    exec(open(HERE + "/02c_camera.py").read())
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("ANIM_DONE", OUT)
