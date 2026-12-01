"""ToucanBeak v010 stage B: the toucan's acting, the strike, the feeding attempt, the vet (scan, fit, glue, pin), the
explainer room, the payoff, the ONE camera (no cuts), the flashes, the VO.
blender -b stageA.blend --python 02_animate.py -- <vo.mp3> <out.blend>
Built to the client's VO (the v009 timing): beats 1/114/266/512/625/780/913/1159/1394/1501/1634, frames 1-1932.
Set switches happen inside the move: jungle -> clinic in a short flash on the stump macro (SW1); clinic -> explainer room
through the wall display (an opening: the camera flies through it and back out); clinic -> jungle in a flash on the
fitted-beak macro (SW2)."""
import bpy, sys, math, random, os
from mathutils import Vector, Matrix, Quaternion, Euler
from mathutils.bvhtree import BVHTree
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read())
exec(open(PIPE + "/hand_poses.py").read())
exec(open(HERE + "/lib_anim.py").read())
args = sys.argv[sys.argv.index("--") + 1:]
VO, OUT = args[0], args[1]
random.seed(28)
END = 1932
FI = 128            # the stick hits the beak
SW1 = 504           # jungle -> clinic (inside a flash, stump macro)
SW2 = 1640          # clinic -> jungle (inside a flash, fitted-beak macro)
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print("LOG", s)
sc = bpy.context.scene
O = bpy.data.objects
RIG, BODY, UP, LO, BRK = O["ToucanRig"], O["Toucan_body"], O["Toucan_beak_upper"], O["Toucan_beak_lower"], O["Toucan_beak_upper_broken"]
PROS, TIP = O["Prosthetic_beak"], O["Beak_tip_broken"]
FIG, FPIV, TW = O["Fig"], O["Fig_pivot"], O["Fig_twig"]
STK, SPIV = O["Strike_stick"], O["Stick_pivot"]
SCN, SYR, TWZ, PIN = O["Scanner"], O["Glue_syringe"], O["Tweezers"], O["Pin"]
VET, VB = O["Vet"], O["Vet.body"]
CAM = O["CAM_Film"]
JUNG = Vector(sc["JUNG_RIG"]); CLIN = Vector(sc["CLIN_RIG"]); AX = Vector(sc["AX"]); VC = Vector(sc["VC"])
FIT = Vector(PROS["fit_offset"])
CX = 30.0
SHARDS = [O["Beak_shard_%d" % i] for i in range(9)]
# speed: feathers/armature on the bird bodies are not needed for any computation here (restored before saving)
_VPOFF = []
for o in O:
    if o.type == 'MESH' and ("Toucan_body" in o.name or "Demo_body" in o.name):
        for m in o.modifiers:
            if m.show_viewport: m.show_viewport = False; _VPOFF.append(m)

# ================================================================== the bird: where it is (constant jumps only at SW1/SW2)
def bird_place(f):
    if f < SW1: return JUNG, 0.0
    if f < SW2: return CLIN, 90.0
    return JUNG, 0.0
def rigM(f):
    p, yaw = bird_place(f); return Matrix.Translation(p) @ Matrix.Rotation(math.radians(yaw), 4, 'Z')
RIG.rotation_mode = 'XYZ'
for f in (1, SW1, SW2):
    p, yaw = bird_place(f); RIG.location = p; RIG.rotation_euler = (0, 0, math.radians(yaw))
    RIG.keyframe_insert("location", frame=f); RIG.keyframe_insert("rotation_euler", frame=f)
set_interp(RIG, 'CONSTANT')
BR = Rig(RIG)
for pb in RIG.pose.bones: pb.rotation_mode = 'QUATERNION'

# ---- bird channels (degrees). hp head pitch (+ up), hy head yaw (+ to the bird's left = +X at rest), hr roll,
#      np neck pitch, bp body pitch (- = lean forward), jaw (open), wing (lift), tail (+ up)
CH = {k: [] for k in ("hp", "hy", "hr", "np", "ny", "bp", "jaw", "wing", "tail")}
def K(f, **kw):
    for k, v in kw.items(): CH[k].append((f, v))
def track(k):
    ks = sorted(CH[k]) or [(1, 0.0)]
    if ks[0][0] > 1: ks = [(1, ks[0][1])] + ks
    if len(ks) == 1: return lambda x, v=ks[0][1]: v
    return pchip(ks)
def pose_bird(f, keyit=True, ov=None):
    v = {k: track(k)(f) for k in CH}
    if ov: v.update(ov)
    # idle life: breathing on the body, a slow head drift (tiny), all additive
    br = math.sin(2 * math.pi * f / 95.0) * (0.0 if FIT0 - 20 <= f <= SW2 else 1.0)   # held still while the vet fits the beak
    seqs = {"body": [("X", v["bp"] + 0.8 * br)], "chest": [("X", -0.5 * br)],
            "neck": [("X", v["np"]), ("Z", -v["ny"])],
            "head": [("X", v["hp"]), ("Z", -v["hy"]), ("Y", v["hr"])],
            "jaw": [("X", -v["jaw"])],
            "wing.L": [("Y", v["wing"])], "wing.R": [("Y", -v["wing"])], "tail": [("X", v["tail"] + 0.6 * br)]}
    for n, seq in seqs.items():
        q = BR.local_q(n, rotw(seq)); pb = RIG.pose.bones[n]
        if pb.rotation_quaternion.dot(q) < 0: q = -q
        pb.rotation_quaternion = q
        if keyit: pb.keyframe_insert("rotation_quaternion", frame=f, group=n)

def head_xf(f=None):
    """matrix taking rig-rest-space points to world through the head bone (current evaluated pose)"""
    upd(); return RIG.matrix_world @ RIG.pose.bones["head"].matrix @ RIG.data.bones["head"].matrix_local.inverted()
def jaw_xf():
    upd(); return RIG.matrix_world @ RIG.pose.bones["jaw"].matrix @ RIG.data.bones["jaw"].matrix_local.inverted()
def rig_space_pts(obj):
    M = RIG.matrix_world.inverted() @ obj.matrix_world
    return [M @ v.co for v in obj.data.vertices]
fs(1); upd()
LO_PTS = rig_space_pts(LO); UP_PTS = rig_space_pts(UP); BRK_PTS = rig_space_pts(BRK)
LO_TIP = max(LO_PTS, key=lambda p: p.dot(AX)); UP_TIP = max(UP_PTS, key=lambda p: p.dot(AX))
log("lower tip rig", LO_TIP, "upper tip", UP_TIP)

# ================================================================== JUNGLE acting
# 1-128: calm on the branch, looks around (the camera), the stick comes; 128: hit -> flinch back, blink, wings;
# 266-505: tries to eat the fig, it slips away; frustrated shakes; looks down at its stump.
K(1, hp=2, hy=-8, hr=0, np=0, ny=0, bp=0, jaw=0, wing=0, tail=0)
K(40, hy=4, hp=4); K(80, hy=10, hp=2); K(112, hy=6, hp=0, hr=-3)
K(FI - 1, hp=0, hy=6, np=0, bp=0, wing=0, jaw=0, hr=-3)
K(FI + 6, hp=14, hy=-2, np=-6, bp=6, wing=10, jaw=6, hr=6)       # flinch: head snaps up/back, beak opens
K(FI + 20, hp=8, hy=-10, np=-4, bp=4, wing=7, jaw=3, hr=-4)
K(FI + 40, hp=4, hy=8, np=-2, bp=2, wing=3, jaw=0, hr=4)
K(FI + 60, hp=-4, hy=-6, np=0, bp=0, wing=0, hr=-2)
K(230, hp=-6, hy=4, hr=0); K(266, hp=-2, hy=12)
# the reach (solved below so the lower bill tip lands on the fig's surface); placeholder keys are filled in after the solve
REACH = (322, 344)
FIT0 = 1390; FIT1 = 1478
FC = O["Fig"].matrix_world.translation.copy()
fs(1); upd()
FIG_R = 0.023
def solve_reach(f, target):
    """small grid search on head yaw/pitch, neck pitch, body lean so the lower bill tip touches `target` from its side"""
    best = None
    for hy in range(10, 46, 3):
        for hp in range(-24, 7, 3):
            for bp in (-4, -8, -12, -16):
                pose_bird(f, keyit=False, ov=dict(hy=hy, hp=hp, np=bp * 0.5, bp=bp, jaw=8))
                tip = jaw_xf() @ LO_TIP
                d = (tip - target).length
                if best is None or d < best[0]: best = (d, hy, hp, bp)
    return best
# the contact point: on the fig's surface facing the bird's head
fs(300); pose_bird(300, keyit=False, ov=dict(hy=20, hp=-6, bp=-6, np=-3, jaw=8))
hd = head_xf() @ Vector((0, 0.05, 0.25))
toward = (hd - FC); toward.z = 0; toward.normalize()
TARGET = FC + toward * (FIG_R + 0.004) + Vector((0, 0, -0.004))
sol = solve_reach(REACH[0], TARGET)
log("reach solve", sol, "target", TARGET)
_, RHY, RHP, RBP = sol
# the fig (and its twig and branch) move the last few cm so the solved pose touches it exactly
pose_bird(REACH[0], keyit=False, ov=dict(hy=RHY, hp=RHP, np=RBP * 0.5, bp=RBP, jaw=8))
DELTA = (jaw_xf() @ LO_TIP) - TARGET
for o in (FPIV, O["J_Branch2"]):
    o.location = o.location + DELTA
FIG_H = O["Fig"]   # child of the pivot: follows
FC = FC + DELTA; TARGET = TARGET + DELTA
upd(); log("fig moved by", DELTA, "new centre", FIG.matrix_world.translation)
K(290, hp=-4, hy=RHY * 0.6, bp=-2, np=-1, jaw=2)
K(REACH[0], hp=RHP, hy=RHY, bp=RBP, np=RBP * 0.5, jaw=8)
K(REACH[1], hp=RHP - 2, hy=RHY + 2, bp=RBP - 3, np=RBP * 0.5 - 1, jaw=10)     # pushes a little further: the fig swings off
K(360, hp=RHP + 4, hy=RHY - 6, bp=RBP + 4, np=-2, jaw=4)
K(378, hp=0, hy=RHY * 0.4, bp=0, np=0, jaw=0)
# frustrated head shakes, a second peck that misses (the fig is swung away), a look down
for i, f in enumerate(range(392, 440, 8)):
    K(f, hy=(16 if i % 2 else -10), hr=(6 if i % 2 else -6), hp=2, jaw=(5 if i % 2 else 2))
K(446, hy=RHY * 0.7, hp=-10, bp=-6, np=-3, jaw=6, hr=0)
K(458, hy=RHY * 0.5, hp=-4, bp=-2, np=-1, jaw=1)
K(478, hy=-4, hp=-12, bp=-3, np=-4, jaw=0, hr=-4, wing=0)
K(SW1 - 1, hy=-6, hp=-10, bp=-3, np=-4, jaw=0, hr=-4)
# ================================================================== CLINIC (bird calm on the perch; still while the vet works)
K(SW1, hy=-6, hp=-10, bp=-3, np=-4, jaw=0, hr=-4)
K(560, hy=-2, hp=-4, bp=-1, np=-2, hr=0); K(620, hy=4, hp=0, np=0, bp=0)
K(700, hy=0, hp=-2); K(1380, hy=0, hp=-2, hr=0, bp=0, np=0)
K(FIT0, hy=0, hp=-2, hr=0, bp=0, np=0, jaw=0)
K(1630, hy=0, hp=-2, hr=0, bp=0, np=0, jaw=0)                  # held still through the fitting (no head motion)
K(SW2 - 1, hy=0, hp=-2, hr=0)
# ================================================================== PAYOFF in the jungle: reach, grab the fig, toss, swallow
K(SW2, hy=0, hp=-2, hr=0, bp=0, np=0, jaw=0, wing=0, tail=0)
K(1662, hy=6, hp=2, hr=2)
GRAB = 1706
fs(GRAB); TG = FC + Vector((0, 0, -FIG_R - 0.002)) - toward * 0.012
best = None
for hy in range(10, 46, 3):
    for hp in range(-24, 10, 3):
        for bp in (-4, -8, -12, -16):
            pose_bird(GRAB, keyit=False, ov=dict(hy=hy, hp=hp, np=bp * 0.5, bp=bp, jaw=12))
            d = ((jaw_xf() @ LO_TIP) - TG).length
            if best is None or d < best[0]: best = (d, hy, hp, bp)
log("grab solve", best)
_, GHY, GHP, GBP = best
K(1688, hy=GHY * 0.8, hp=GHP + 8, bp=GBP * 0.6, np=GBP * 0.3, jaw=14)      # opens wide on the way
K(GRAB, hy=GHY, hp=GHP, bp=GBP, np=GBP * 0.5, jaw=12)
K(GRAB + 8, hy=GHY, hp=GHP, bp=GBP, np=GBP * 0.5, jaw=3)                   # closes on the fig
K(1728, hy=RHY * 0.5, hp=4, bp=-2, np=0, jaw=3)
TOSS = 1748
K(1742, hy=4, hp=-6, bp=2, np=2, jaw=3)
K(TOSS, hy=2, hp=34, bp=6, np=8, jaw=14)                                   # the toss: head flicks up, beak opens
K(1772, hy=2, hp=38, bp=6, np=8, jaw=10)
K(1782, hy=0, hp=24, bp=4, np=4, jaw=2)                                    # swallow
K(1800, hy=-4, hp=6, bp=0, np=0, jaw=0, wing=6)
K(1812, wing=0)
K(1850, hy=-14, hp=4, hr=-5); K(1890, hy=-8, hp=8, hr=4); K(END, hy=-10, hp=6, hr=2)
# keying
for f in list(range(1, END + 1, 2)) + [END, FI - 1, FI, FI + 1, SW1 - 1, SW1, SW2 - 1, SW2]:
    fs(f); pose_bird(f)
quat_continuity(RIG)
# blinks: the eyes squash shut (the blue eye-ring stays): fast, both eyes
EYES = [O["Toucan_eye.L"], O["Toucan_eye.R"]]
BLINKS = [70, FI + 4, 236, 398, 486, 566, 650, 1404, 1520, 1600, 1664, 1790, 1868]
for e in EYES:
    e.scale = (1, 1, 1); e.keyframe_insert("scale", frame=1)
    for b in BLINKS:
        for df, s_ in ((0, 1.0), (3, 0.12), (6, 0.12), (10, 1.0)):
            e.scale = (1, 1, s_); e.keyframe_insert("scale", frame=b + df)

# ================================================================== the strike: stick, broken beak, shards, tip
fs(FI); pose_bird(FI, keyit=False); upd()
HX = head_xf()
up_w = [HX @ p for p in UP_PTS]
# impact point: top of the upper beak at 0.075 along the axis (the part that breaks off)
cand = [p for p, q in zip(up_w, UP_PTS) if abs(q.dot(AX) - 0.075) < 0.004]
PIMP = max(cand, key=lambda p: p.z)
log("impact point", PIMP)
L = STK["length"]
u_imp = Vector((-0.22, 0.40, 0.89)).normalized()         # from the impact point up to the pivot (stick comes from the front-left)
PIV = PIMP + u_imp * (L - 0.01)
SPIV.location = PIV
d_imp = -u_imp
k = d_imp.cross(Vector((0, 1, 0))).normalized()
def stick_dir(ang):
    return (Quaternion(k, math.radians(ang)) @ d_imp)
# sign so positive angles move the tip toward +Y (away from the bird, in front)
if stick_dir(30).y < stick_dir(0).y: k = -k
def key_stick(f, ang):
    d = stick_dir(ang)
    q = Vector((0, 0, -1)).rotation_difference(d)        # the stick hangs along -Z from its pivot at rest
    SPIV.rotation_mode = 'QUATERNION'; SPIV.rotation_quaternion = q; SPIV.keyframe_insert("rotation_quaternion", frame=f)
# swing (slow motion): out of frame high in front -> down onto the beak; recoils and leaves upward
for f, a in ((1, 95), (55, 92), (75, 70), (100, 38), (118, 12), (FI, 0), (FI + 6, 5), (FI + 24, 14), (170, 40), (205, 80), (230, 100), (END, 100)):
    key_stick(f, a)
set_interp(SPIV, 'BEZIER')
STK.hide_render = False
# beak swap at the impact frame (the break): intact -> stump; the broken tip and shards fly
for o, show in ((UP, (1, 0)), (BRK, (0, 1))):
    o.hide_render = not bool(show[0]); o.hide_viewport = o.hide_render
    o.keyframe_insert("hide_render", frame=1); o.keyframe_insert("hide_viewport", frame=1)
    o.hide_render = not bool(show[1]); o.hide_viewport = o.hide_render
    o.keyframe_insert("hide_render", frame=FI); o.keyframe_insert("hide_viewport", frame=FI)
    set_interp(o, 'CONSTANT', "hide")
def ground_z(x, y):
    g = O["Ground"]; b = world_bvh(g); h = b.ray_cast(Vector((x, y, 3.0)), Vector((0, 0, -1)), 10.0)
    return h[0].z if h[0] else 0.0
def fly(obj, M0, v0, w0, f0, f1, slow=0.32, g=9.81, rest_z=None):
    """ballistic flight in slow motion; lands and stays (rest_z = the ground top)"""
    obj.rotation_mode = 'QUATERNION'
    loc0, q0, s0 = M0.decompose()
    landed = None
    for f in range(f0, f1 + 1):
        t = (f - f0) / 60.0 * slow
        p = loc0 + v0 * t + Vector((0, 0, -0.5 * g * t * t))
        q = Quaternion(w0.normalized(), w0.length * t) @ q0 if w0.length > 0 else q0
        if rest_z is not None and p.z < rest_z:
            if landed is None: landed = (p.copy(), q.copy())
            p, q = landed[0], landed[1]; p.z = rest_z
        obj.location = p; obj.rotation_quaternion = q; obj.scale = s0
        if f % 2 == 0 or f in (f0, f1):
            for kk in ("location", "rotation_quaternion", "scale"): obj.keyframe_insert(kk, frame=f)
TIP_M0 = HX @ Matrix.Translation(FIT)
TIP.parent = None
TIP.matrix_world = TIP_M0
vis(TIP, 1, False); vis(TIP, FI, True)
fly(TIP, TIP_M0, Vector((0.10, 0.55, 0.35)), Vector((3.5, 1.0, 6.0)), FI, 420, slow=0.30, rest_z=ground_z(0.2, 0.6) + 0.01)
rnd = random.Random(5)
for i, sh in enumerate(SHARDS):
    vs = [sh.matrix_world @ v.co for v in sh.data.vertices]; c = sum(vs, Vector()) / len(vs)
    sh.data.transform(Matrix.Translation(-(sh.matrix_world.inverted() @ c)))
    sh.matrix_world = Matrix.Translation(PIMP + Vector((rnd.uniform(-0.01, 0.01), rnd.uniform(-0.01, 0.02), rnd.uniform(-0.006, 0.004))))
    sh.scale = (0.7, 0.7, 0.7)
    vis(sh, 1, False); vis(sh, FI, True)
    v = Vector((rnd.uniform(-0.6, 0.6), rnd.uniform(0.1, 0.9), rnd.uniform(0.2, 1.1)))
    fly(sh, sh.matrix_world.copy(), v, Vector((rnd.uniform(-9, 9), rnd.uniform(-9, 9), rnd.uniform(-9, 9))), FI, 470, slow=0.30,
        rest_z=ground_z(0.2, 0.5) + 0.005)
    sh.hide_viewport = False
# after SW1 the tip and shards are far away on the jungle floor (out of every later frame)

# ================================================================== the fig (pendulum from the overhead twig)
FPIV.rotation_mode = 'QUATERNION'
def contact_need(f):
    """smallest swing angle (deg, away from the bird) that keeps the fig 3 mm clear of the beak meshes"""
    fs(f); upd()
    bm_pts = []
    for o in (LO, BRK if f >= FI else UP):
        Mo = o.matrix_world; bm_pts.append(BVHTree.FromPolygons([Mo @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]))
    hang = Vector((0, 0, -(FPIV.location - FC).length))
    axis = Vector((0, 0, 1)).cross(-toward).normalized() if False else toward.cross(Vector((0, 0, 1))).normalized()
    for ang in [x * 0.5 for x in range(0, 80)]:
        q = Quaternion(axis, math.radians(-ang))
        c = FPIV.location + q @ hang
        if (q @ hang).dot(-toward) < 0 and ang > 0:      # wrong way: flip the axis sense
            pass
        dmin = min(b.find_nearest(c)[3] for b in bm_pts)
        if dmin > FIG_R + 0.003: return ang, axis
    return 40.0, axis
# swing direction: away from the bird (along -toward)
swing_axis = toward.cross(Vector((0, 0, 1))).normalized()
hang0 = FC - FPIV.location
if (Quaternion(swing_axis, math.radians(10)) @ hang0 - hang0).dot(-toward) < 0: swing_axis = -swing_axis
fs(1); upd(); FIG_M0 = FIG.matrix_world.copy(); FIG.parent = None; FIG.matrix_world = FIG_M0
def fig_ang(f, a):
    q = Quaternion(swing_axis, math.radians(a))
    FPIV.rotation_quaternion = q; FPIV.keyframe_insert("rotation_quaternion", frame=f)
    P = Vector(FPIV.location)
    key_basis(FIG, f, Matrix.Translation(P) @ q.to_matrix().to_4x4() @ Matrix.Translation(-P) @ FIG_M0)
planned = [(1, 0), (REACH[0] - 4, 0), (REACH[1] + 6, 9), (368, 14), (392, -9), (414, 7), (436, -4), (458, 2.5), (482, -1), (SW1, 0)]
pl = pchip(planned)
need = {}
for f in range(REACH[0] - 10, 470):
    # binary search for the smallest angle keeping 3 mm clearance (with the bird's pose at f)
    fs(f); upd()
    bv = [BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]) for o in (LO, BRK)]
    a_ok = None
    for a in [x * 0.5 for x in range(0, 70)]:
        c = FPIV.location + Quaternion(swing_axis, math.radians(a)) @ hang0
        if min(b.find_nearest(c)[3] for b in bv) > FIG_R + 0.003: a_ok = a; break
    need[f] = a_ok if a_ok is not None else 35.0
keys = []
for f in range(1, SW1 + 1, 2):
    a = pl(f)
    if f in need and need[f] > a: a = need[f]
    keys.append((f, a))
for f, a in keys: fig_ang(f, a)
log("fig max needed", max(need.values()), "at", max(need, key=need.get))
# payoff: the fig hangs still, the bird takes it (fig owned by the jaw from GRAB+6), toss, swallow
for f in (SW2, GRAB): fig_ang(f, 0)

# ================================================================== the vet: rig, stance, idle, face
CT = make_human_ctrl(VET)
add_hand_limits(VET)
for pb in VET.pose.bones: pb.rotation_mode = 'QUATERNION'
for s in "LR":
    lo = VET.pose.bones["lowerarm01." + s]; lo.use_ik_limit_x = True; lo.ik_min_x = math.radians(-40); lo.ik_max_x = math.radians(145)
H = Human(CT)
VPOS = Vector((CX - 0.03, 0.47, 0.0))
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
    pb = VET.pose.bones["head"]; q0 = pb.rotation_quaternion.copy(); upd()
    e0 = Wh(VET, "eye.L"); out = {}
    for ax, i in (("X", 0), ("Z", 2)):
        pb.rotation_quaternion = Quaternion(Vector([1 if k_ == i else 0 for k_ in range(3)]), math.radians(10)); upd()
        out[ax] = Wh(VET, "eye.L") - e0; pb.rotation_quaternion = q0; upd()
    _HS["s"] = (1 if out["X"].z < 0 else -1, 1 if out["Z"].x > 0 else -1)
    return _HS["s"]
def key_head(f, yaw, pitch, roll=0.0):
    """yaw +: toward his own left (+X); pitch +: look down"""
    sx, sz = head_signs()
    for n, w in (("neck01", 0.25), ("neck02", 0.25), ("neck03", 0.2), ("head", 0.3)):
        CT.key_rot(n, f, [("X", sx * pitch * w), ("Y", roll * w), ("Z", sz * yaw * w)])
def stand(f, flex=6.0, side=0.0, dz=0.0, dx=0.0):
    H.key_root(f, Vector((VPOS.x + dx, VPOS.y, H.root_head.z - 0.012 + dz)), yaw=0.0, flex=flex, side=side)
    for s, sg in (("L", 1), ("R", -1)):
        a = CT.BN["foot." + s].head_local
        tgt = Vector((VPOS.x + sg * 0.13, VPOS.y + 0.02, a.z))
        M = Matrix.Translation(tgt) @ Matrix.Translation(-a) @ CT.rest("IK_foot." + s)
        CT.key_world("IK_foot." + s, f, M)
        key_pole(s, f, tgt + Vector((sg * 0.05, -0.8, 0.45)), kind="knee")
for f, flex, side, dz in ((1, 8, 0, 0), (SW1, 8, 0, 0), (600, 9, 1.0, -0.004), (700, 8, 0, 0), (1380, 10, 0, -0.006),
                          (1480, 12, -0.5, -0.008), (1560, 12, 0.6, -0.008), (1640, 9, 0, -0.004), (END, 8, 0, 0)):
    stand(f, flex=flex, side=side, dz=dz)
def breath(f): return 1.2 * math.sin(2 * math.pi * f / 210.0)
for f in list(range(1, END + 1, 20)) + [END]:
    key_spine(f, flex=pchip([(1, 6), (SW1, 6), (1380, 9), (1480, 11), (1640, 8), (END, 6)])(f) + breath(f),
              twist=pchip([(1, 0), (SW1, -4), (640, -2), (1380, -6), (1500, -4), (1640, 0), (END, 0)])(f))
VEQ = vis  # (alias)

# ---- surfaces for clearance
def bvh_eval(obj):
    upd(); dg = bpy.context.evaluated_depsgraph_get(); e = obj.evaluated_get(dg); me = e.to_mesh(); Mw = obj.matrix_world
    b = BVHTree.FromPolygons([Mw @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); e.to_mesh_clear(); return b

# ---- prop helpers: put a prop at a world matrix, grip it, then drive the hand from the prop's path
def prop_axis_ends(obj, axis):
    vs = [v.co for v in obj.data.vertices]
    lo_ = min(vs, key=lambda p: p[axis]); hi_ = max(vs, key=lambda p: p[axis])
    def rad(sel):
        pts = [p for p in vs if sel(p)]
        return max(((p - Vector([0 if i == axis else 0 for i in range(3)])).to_2d().length if axis == 2 else 0) for p in pts) if pts else 0
    return lo_[axis], hi_[axis]

def ik_world(s):
    upd(); return VET.matrix_world @ VET.pose.bones["IK_hand." + s].matrix
def set_ik(s, f, Mw):
    pb = VET.pose.bones["IK_hand." + s]
    pb.matrix = VET.matrix_world.inverted() @ Mw; upd()
    q = pb.rotation_quaternion
    pb.keyframe_insert("location", frame=f, group=pb.name); pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)

def drive(prop, s, path, rel):
    """prop world path [(f, M)] -> IK_hand keys (IK = prop @ rel); the prop itself follows the wrist (Child Of)"""
    for f, M in path:
        fs(f); set_ik(s, f, M @ rel)

# ================================================================== the scan (SW1 .. 700): scanner in his right hand
fs(SW1 - 30)
BIRD_C = rigM(SW1)
def bw(p_rig):         # rig-rest-space point -> world in the clinic (head pose ~ static there)
    return BIRD_C @ Vector(p_rig)
STUMP_W = bw(AX * 0.012 + Vector((0, 0.0, 0.252)))
log("clinic stump centre", STUMP_W)
# scanner pose: face (-Y local) aims at the stump from above-front; grip (-Z local) points back to the vet
def scanner_M(aim_from, aim_at):
    fwd = (Vector(aim_at) - Vector(aim_from)).normalized()        # local -Y
    grip = Vector((0.0, 1.0, 0.35)); grip = (grip - fwd * grip.dot(fwd)).normalized()   # local -Z: toward the vet, up a bit
    y = -fwd; z = -grip; x = y.cross(z)
    M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = Vector(aim_from); return M
SCAN_FROM = [(SW1 - 30, (-0.05, 0.13, 0.15)), (540, (0.03, 0.12, 0.14)), (575, (-0.06, 0.11, 0.15)), (610, (0.02, 0.13, 0.13)),
             (640, (-0.03, 0.14, 0.16)), (672, (0.02, 0.18, 0.22)), (700, (0.05, 0.20, 0.26))]
SCAN_AT = [(SW1 - 30, (0.0, 0, 0)), (540, (0.0, 0, 0.0)), (575, (-0.012, 0, 0)), (610, (0.012, 0, 0)), (640, (0, 0, 0)), (700, (0, 0, 0))]
fsx = catmull([(f, Vector(v)) for f, v in SCAN_FROM]); fat = catmull([(f, Vector(v)) for f, v in SCAN_AT])
def scan_M(f): return scanner_M(STUMP_W + fsx(f), STUMP_W + fat(f))
SCN.rotation_mode = 'QUATERNION'
f0 = SW1 - 30
fs(f0); SCN.matrix_world = scan_M(f0); upd()
# grip: the palm wraps the grip cylinder (local z -0.075, radius 0.016)
gp = SCN.matrix_world @ Vector((0, 0.0, -0.075)); gax = (SCN.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
approach = (gp - (gp + Vector((0.0, 0.25, 0.05)))).normalized()          # from the vet's side toward the grip
approach = (approach - gax * approach.dot(gax)).normalized()
rep = grip_object(VET, "R", f0, SCN, gp - approach * 0.016, approach, finger_dir=None)
log("scanner grip", rep)
REL_SCN = SCN.matrix_world.inverted() @ ik_world("R")
key_basis(SCN, 1, scan_M(f0))
owner_switch(SCN, f0, VET, "wrist.R", log=log)
drive(SCN, "R", [(f, scan_M(f)) for f in range(f0, 701, 6)], REL_SCN)
key_pole("R", f0, Vector((CX - 0.45, 0.75, 1.0)))
# laser fan: on while scanning
FAN = O["LaserFan"]
vis(FAN, 1, False); vis(FAN, SW1 - 10, True); vis(FAN, 668, False)
# after the scan the scanner goes down on the table (released lying on the pad, far right), hand to rest
SCN_REST = Matrix.Translation(Vector((CX + 0.42, -0.14, 0.92 + 0.04))) @ Euler((math.radians(90), 0, math.radians(20))).to_matrix().to_4x4()

# the left hand rests on the table edge (palm down) through the scan
def rest_left(f):
    place_hand(VET, "L", f, Vector((CX + 0.24, 0.20, 0.92)), Vector((0, 0, -1)), Vector((-0.3, -1.0, 0)), skin=0.012)
    apply_pose(VET, "L", "relaxed", f)
for f in (1, SW1, 700, 1384, 1446):
    rest_left(f)
key_pole("L", 1, Vector((CX + 0.55, 0.85, 1.0)))

# ================================================================== the fit (FIT0..1640): prosthetic in his right hand
# prosthetic path: aligned on the beak axis, 7 cm out -> slides onto the stump -> fitted at FIT1 (owned by the head)
fs(FIT0); upd()
HXc = head_xf()
FIT_W = HXc @ Matrix.Translation(FIT)
AXW = (HXc.to_3x3() @ AX).normalized()
def pros_M(dist): return Matrix.Translation(AXW * dist) @ FIT_W
PROS_PATH = [(1300, 0.20), (FIT0, 0.075), (1420, 0.055), (1446, 0.030), (1466, 0.008), (FIT1, 0.0)]
ppath = pchip(PROS_PATH)
# the vet brings it in from the tray side (before FIT0 the camera is still in the explainer room)
PROS.rotation_mode = 'QUATERNION'
fs(1300); PROS.matrix_world = pros_M(0.20); upd()
# grip: the palm comes from above-behind (the vet's side) onto the distal half, fingers wrap down round it
tip_w = FIT_W @ (Vector(UP_TIP) - FIT)
gpt = FIT_W.translation.lerp(Matrix.Translation(AXW * 0.20) @ tip_w, 0.55) + AXW * 0.20 * 0
gpt = (Matrix.Translation(AXW * 0.20) @ FIT_W).translation.lerp(Matrix.Translation(AXW * 0.20) @ tip_w, 0.55)
appr = Vector((0.0, -0.55, -0.8)).normalized()
rep = grip_object(VET, "R", 1300, PROS, gpt - appr * 0.012, appr, finger_dir=Vector((-0.2, -0.3, -1.0)))
log("prosthetic grip", rep)
REL_P = PROS.matrix_world.inverted() @ ik_world("R")
key_basis(PROS, 1, PROS.matrix_world.copy())
vis(PROS, 1, False); vis(PROS, 1250, True)
owner_switch(PROS, 1300, VET, "wrist.R", log=log)
drive(PROS, "R", [(f, pros_M(ppath(f))) for f in range(1300, FIT1 + 1, 4)] + [(FIT1, pros_M(0.0))], REL_P)
owner_switch(PROS, FIT1 + 1, RIG, "head", log=log)
# the hand stays on it while the glue goes on, then lets go and comes back to rest (1560 ->)
for f in (FIT1 + 1, 1540, 1556):
    fs(f); set_ik("R", f, pros_M(0.0) @ REL_P)
fs(1556); Mrel = ik_world("R")
set_ik("R", 1574, Matrix.Translation(Vector((0.02, 0.10, 0.06))) @ Mrel)
apply_pose(VET, "R", "relaxed", 1574, amount=0.8)
set_ik("R", 1600, Matrix.Translation(Vector((0.04, 0.16, -0.10))) @ Mrel)
set_ik("R", END, Matrix.Translation(Vector((0.04, 0.16, -0.10))) @ Mrel)
key_pole("R", 1300, Vector((CX - 0.55, 0.80, 1.0)))

# the scanner moved to the table between 700 and 1300 (off screen: the camera is in the explainer room)
owner_switch(SCN, 760, None, None, log=log)
key_world_while_owned(SCN, 760, SCN_REST)

# ================================================================== glue (left hand, from above) and pin (tweezers)
# the syringe: long axis = local Z; the needle end is the thinner end
sv = [v.co for v in SYR.data.vertices]
zlo, zhi = min(p.z for p in sv), max(p.z for p in sv)
def rad_at(z0): pts = [p.to_2d().length for p in sv if abs(p.z - z0) < 0.006]; return max(pts) if pts else 0
NEEDLE_DOWN = rad_at(zlo + 0.003) < rad_at(zhi - 0.003)       # True: the needle end is at -Z
NEEDLE_Z = zlo if NEEDLE_DOWN else zhi
log("syringe needle at local z", NEEDLE_Z, "needle down", NEEDLE_DOWN)
SEAM_TOP = HXc @ (Vector(sc["GLUE_C"]) + Vector((0, 0, 0.018)))
def syr_M(tip_world, tilt=0.0):
    """syringe standing above the seam, needle down onto tip_world (a little tilted toward the vet)"""
    down = Vector((0, 0.25 + tilt, -1)).normalized()
    zl = -down if NEEDLE_DOWN else down
    R = Vector((0, 0, 1)).rotation_difference(zl).to_matrix().to_4x4()
    M = R.copy(); M.translation = Vector(tip_world) - (R.to_3x3() @ Vector((0, 0, NEEDLE_Z)))
    return M
SYR_TRAY = Matrix.Translation(Vector((CX + 0.42, 0.10, 0.92 + 0.012 + 0.007))) @ Euler((0, math.radians(90), math.radians(-10))).to_matrix().to_4x4()
SYR.rotation_mode = 'QUATERNION'
# the syringe starts on the tray; he picks it up at 1470 (hand from the table edge), glue 1504-1556, back on the tray 1584
key_basis(SYR, 1, SYR_TRAY)
fs(1470); upd()
gp = SYR.matrix_world.translation.copy()
rep = grip_object(VET, "L", 1470, SYR, gp + Vector((0, 0, 0.004)), Vector((0, 0, -1)), finger_dir=Vector((0, -1, 0)))
log("syringe grip", rep)
REL_S = SYR.matrix_world.inverted() @ ik_world("L")
fs(1446); M_ = ik_world("L"); fs(1470); M2_ = ik_world("L")
set_ik("L", 1458, Matrix.Translation((M_.translation + M2_.translation) / 2 + Vector((0, 0, 0.06)) - M_.translation) @ M_)
owner_switch(SYR, 1470, VET, "wrist.L", log=log)
seam_side = HXc.to_3x3() @ Vector((1, 0, 0))     # across the beak
SYR_PATH = [(1470, SYR_TRAY), (1486, syr_M(SEAM_TOP + Vector((0.0, 0.03, 0.10)))), (1500, syr_M(SEAM_TOP + Vector((0, 0, 0.012)))),
            (1506, syr_M(SEAM_TOP)), (1530, syr_M(SEAM_TOP - seam_side * 0.008)), (1552, syr_M(SEAM_TOP + seam_side * 0.008)),
            (1560, syr_M(SEAM_TOP + Vector((0, 0.01, 0.03)))), (1576, syr_M(SEAM_TOP + Vector((0.08, 0.06, 0.12)))), (1590, SYR_TRAY)]
def interp_M(path, f):
    for (fa, Ma), (fb, Mb) in zip(path, path[1:]):
        if fa <= f <= fb:
            u = smoothstep((f - fa) / (fb - fa)); la, qa, _ = Ma.decompose(); lb, qb, _ = Mb.decompose()
            return Matrix.Translation(la.lerp(lb, u)) @ qa.slerp(qb, u).to_matrix().to_4x4()
    return path[-1][1]
drive(SYR, "L", [(f, interp_M(SYR_PATH, f)) for f in range(1470, 1591, 3)], REL_S)
owner_switch(SYR, 1591, None, None, log=log)
key_world_while_owned(SYR, 1591, SYR_TRAY)
key_pole("L", 1470, Vector((CX + 0.6, 0.85, 1.05)))
# the glue bead along the seam (a curve whose bevel end is keyed: it follows the needle)
G = O.get("GlueBead")
# the pin: tweezers pick it up from the tray (1592), push it in at the top of the new beak just past the seam (1612-1626)
PIN_TOP_RIG = Vector(sc["GLUE_C"]) + AX * 0.012
PIN_IN = HXc @ (PIN_TOP_RIG + Vector((0, 0, 0.010)))
PIN_DIR = (HXc.to_3x3() @ Vector((0, 0.15, -1))).normalized()
pvz = [v.co.z for v in PIN.data.vertices]; PIN_LEN = max(pvz) - min(pvz)
def pin_M(tip_world):
    R = Vector((0, 0, -1)).rotation_difference(PIN_DIR).to_matrix().to_4x4()
    M = R.copy(); M.translation = Vector(tip_world) - PIN_DIR * (PIN_LEN / 2); return M
tw_v = [v.co for v in TWZ.data.vertices]; xlo = min(p.x for p in tw_v); xhi = max(p.x for p in tw_v)
def wid_at(x0): pts = [abs(p.y) for p in tw_v if abs(p.x - x0) < 0.005]; return max(pts) if pts else 0
TIP_X = xlo if wid_at(xlo + 0.003) < wid_at(xhi - 0.003) else xhi        # the tweezers' tips (closed end is wide)
def twz_M(pin_tip_world):
    """tweezers pointing along the pin direction, their tips holding the pin's head end"""
    head = Vector(pin_tip_world) - PIN_DIR * PIN_LEN * 0.85
    xl = -PIN_DIR if TIP_X > 0 else PIN_DIR                       # local +X toward/away from the tips
    xl = (-PIN_DIR) if TIP_X < 0 else PIN_DIR
    R = Vector((1, 0, 0)).rotation_difference(xl).to_matrix().to_4x4()
    M = R.copy(); M.translation = head - (R.to_3x3() @ Vector((TIP_X, 0, 0))); return M
TWZ_TRAY = Matrix.Translation(Vector((CX + 0.40, 0.05, 0.92 + 0.012 + 0.006))) @ Euler((0, 0, math.radians(100))).to_matrix().to_4x4()
TWZ.rotation_mode = 'QUATERNION'; PIN.rotation_mode = 'QUATERNION'
key_basis(TWZ, 1, TWZ_TRAY)
PIN_TRAY = Matrix.Translation(TWZ_TRAY @ Vector((TIP_X * 0.92, 0, 0.0))) @ Euler((0, math.radians(90), 0)).to_matrix().to_4x4()
key_basis(PIN, 1, PIN_TRAY)
owner_switch(PIN, 2, TWZ, None, log=log)                                    # the pin sits in the tweezers' tips from the start
fs(1598); upd()
gp = TWZ.matrix_world @ Vector(((TIP_X * -0.45), 0, 0))
rep = grip_object(VET, "L", 1598, TWZ, gp + Vector((0, 0, 0.003)), Vector((0, 0, -1)), grip="pinch")
log("tweezers grip", rep)
REL_T = TWZ.matrix_world.inverted() @ ik_world("L")
owner_switch(TWZ, 1598, VET, "wrist.L", log=log)
TWZ_PATH = [(1598, TWZ_TRAY), (1610, twz_M(PIN_IN + PIN_DIR * -0.03)), (1616, twz_M(PIN_IN + PIN_DIR * -0.002)),
            (1628, twz_M(PIN_IN + PIN_DIR * 0.012))]
drive(TWZ, "L", [(f, interp_M(TWZ_PATH, f)) for f in range(1598, 1629, 2)], REL_T)
owner_switch(PIN, 1629, RIG, "head", log=log)                               # the pin stays in the beak
fs(1628); Mt = ik_world("L")
set_ik("L", 1640, Matrix.Translation(Vector((0.03, 0.10, 0.10))) @ Mt)
set_ik("L", END, Matrix.Translation(Vector((0.03, 0.10, 0.10))) @ Mt)

# ---- vet head/face: looks at the bird's stump/beak while working; blinks; a small smile when it's done
for f, yaw, pitch in ((1, -10, 22), (SW1, -10, 24), (560, -6, 26), (620, -14, 20), (700, -8, 22), (1380, -12, 26),
                      (1470, -8, 30), (1530, -10, 32), (1600, -6, 30), (1630, -8, 24), (END, -8, 18)):
    key_head(f, yaw, pitch)
blinks(VET, [SW1 + 20, 590, 655, 1300, 1395, 1455, 1548, 1618])
for f, sm, br in ((1, 0.15, 0.1), (SW1, 0.2, 0.2), (600, 0.1, 0.4), (1380, 0.1, 0.2), (1500, 0.0, 0.3), (1628, 0.6, 0.4), (END, 0.5, 0.3)):
    key_face(VET, f, smile=sm, brow=br)

# ================================================================== explainer room: scan vs reference, rebuild, weight, print
SR, RR = O["V_ScanRoot"], O["V_RefRoot"]
for f, p in ((1, RR.location.copy()), (700, RR.location.copy()), (728, RR.location.copy()),
             (772, SR.location + Vector((0, 0.14, 0))), (800, SR.location + Vector((0, 0.14, 0))), (828, SR.location + Vector((1.2, 0.6, -0.1)))):
    RR.location = p; RR.keyframe_insert("location", frame=f)
NEW, GROW = O["V_NewHalf"], O["V_GrowCtl"]
def grow_at(a): return NEW.location + AX * (a * 5.0)
for f, a in ((1, 0.0), (812, 0.025), (900, 0.118), (END, 0.118)):
    GROW.location = grow_at(a); GROW.keyframe_insert("location", frame=f)
for n in ("V_NewHalf", "V_NewHalf_wire"):
    vis(O[n], 1, False); vis(O[n], 806, True)
# weight demo: heavy dark beak drags the head forward/down, the red arrow pushes down
DR = O["V_DemoRig"]
for pb in DR.pose.bones: pb.rotation_mode = 'QUATERNION'
DBR = Rig(DR)
def demo_pose(f, hp, np_, bp, jaw=0):
    for n, seq in (("body", [("X", bp + 0.8 * math.sin(f / 15.0))]), ("neck", [("X", np_)]), ("head", [("X", hp)]), ("jaw", [("X", -jaw)])):
        DBR.key_rot(n, f, seq)
for f, hp, np_, bp in ((1, 4, 0, 0), (930, 4, 0, 0), (975, 2, 0, -1), (1010, -12, -6, -6), (1050, -22, -9, -10), (1090, -26, -10, -12),
                       (1110, -24, -10, -11), (END, -24, -10, -11)):
    demo_pose(f, hp, np_, bp)
ARW = O["V_Arrow"]
dtip = None
fs(1050); upd()
Hd = DR.matrix_world @ DR.pose.bones["head"].matrix @ DR.data.bones["head"].matrix_local.inverted()
ARW_BASE = Hd @ (UP_TIP * 0.5 + Vector((0, 0.06, 0.32)))
for f, s_, dz in ((1, 0.001, 0.0), (985, 0.001, 0.0), (1005, 3.0, 0.0), (1050, 3.0, -0.08), (1090, 3.0, -0.10), (END, 3.0, -0.10)):
    ARW.location = ARW_BASE + Vector((0, 0, dz)); ARW.scale = (s_, s_, s_)
    ARW.keyframe_insert("location", frame=f); ARW.keyframe_insert("scale", frame=f)
# printer: the layer front rises; the head zig-zags over it; the hot bead glows
PCTL, HEADP, PB = O["V_PrintCtl"], O["V_PrintHead"], O["V_PrintBeak"]
BEDZ = sc["BED_Z"]
pbv = [PB.matrix_world @ v.co for v in PB.data.vertices]; PTOP = max(p.z for p in pbv)
pcx = (min(p.x for p in pbv) + max(p.x for p in pbv)) / 2; pcy = (min(p.y for p in pbv) + max(p.y for p in pbv)) / 2
log("print top", PTOP, "bed", BEDZ)
P0, P1 = 1150, 1312
for f in range(1, END + 1, 2):
    u = smoothstep((f - P0) / (P1 - P0)) * 0.15 + 0.85 * max(0.0, min(1.0, (f - P0) / (P1 - P0)))
    z = BEDZ - 0.002 + (PTOP - BEDZ + 0.004) * u
    PCTL.location.z = z; PCTL.keyframe_insert("location", index=2, frame=f)
    # head: nozzle tip just above the layer; zig-zag across the part while printing, parked above after
    printing = P0 <= f <= P1
    zz = math.sin(f * 0.9) * 0.07 if printing else 0.0
    yy = math.cos(f * 0.37) * 0.05 if printing else 0.0
    nz_h = 0.06 + 0.06 * 1.4          # head bottom -> nozzle tip
    hz = z + 0.004 + nz_h + 0.06 if f <= P1 else PTOP + 0.20 + nz_h
    HEADP.location = (pcx + zz, pcy + yy, hz); HEADP.keyframe_insert("location", frame=f)
    O["V_CrossBar"].location.z = hz + 0.02; O["V_CrossBar"].keyframe_insert("location", index=2, frame=f)
vis(O["V_Bead"], 1, False); vis(O["V_Bead"], P0, True); vis(O["V_Bead"], P1 + 2, False)

# ================================================================== glue bead (curve along the seam, bevel end keyed)
fs(1); upd()
import bmesh
bm = bmesh.new(); bm.from_mesh(UP.data)
Mu = RIG.matrix_world.inverted() @ UP.matrix_world
bm.transform(Mu)
res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=AX * 0.0305, plane_no=AX)
cut = [g for g in res["geom_cut"] if isinstance(g, bmesh.types.BMVert)]
cen = sum((v.co for v in cut), Vector()) / len(cut)
u_ = AX.cross(Vector((1, 0, 0))).normalized(); v_ = AX.cross(u_)
pts = sorted([v.co.copy() for v in cut], key=lambda p: math.atan2((p - cen).dot(v_), (p - cen).dot(u_)))
bm.free()
# keep the upper half (top of the beak) where the needle runs; start at one side
pts = [p + (p - cen).normalized() * 0.0006 for p in pts]
cu = bpy.data.curves.new("GlueBead", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0011; cu.bevel_resolution = 3
sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
sp.use_cyclic_u = True
GB = bpy.data.objects.new("GlueBead", cu); O["Prosthetic_beak"].users_collection[0].objects.link(GB)
GB.data.materials.append(bpy.data.materials["M_Glue"])
GB.parent = RIG; GB.parent_type = 'BONE'; GB.parent_bone = "head"
GB.matrix_world = RIG.matrix_world @ RIG.pose.bones["head"].matrix @ RIG.data.bones["head"].matrix_local.inverted()
fs(1); upd()
GB.matrix_parent_inverse = Matrix.Identity(4)
# with parent_type BONE the child sits at the bone TAIL; set its basis so rig-rest points map correctly
GB.matrix_basis = (RIG.data.bones["head"].matrix_local @ Matrix.Translation((0, RIG.data.bones["head"].length, 0))).inverted()
cu.bevel_factor_start = 0.0
for f, e in ((1, 0.0), (1506, 0.0), (1552, 1.0), (END, 1.0)):
    cu.bevel_factor_end = e; cu.keyframe_insert("bevel_factor_end", frame=f)
vis(GB, 1, False); vis(GB, 1505, True)
log("glue seam points", len(pts))

# ================================================================== payoff fig: grabbed by the beak tip, tossed, swallowed
fs(GRAB + 6); upd()
owner_switch(FIG, GRAB + 6, RIG, "jaw", log=log)
# off the twig: the twig springs back (the fig pivot keeps hanging; the twig is a separate child of it)
# toss: released at TOSS+4 on a short arc up and into the open beak, then gone inside (swallowed) at 1776
fs(TOSS + 4); upd(); Mf = FIG.matrix_world.copy()
owner_switch(FIG, TOSS + 4, None, None, log=log)
fs(1768); upd()
mouth = jaw_xf() @ (Vector((0, 0.06, 0.235)))
for f in range(TOSS + 4, 1777, 2):
    u = (f - TOSS - 4) / (1776 - TOSS - 4)
    p = Mf.translation.lerp(mouth, u) + Vector((0, 0, 0.09 * math.sin(math.pi * u)))
    FIG.location = p; FIG.keyframe_insert("location", frame=f)
vis(FIG, 1, True); vis(FIG, 1778, False)
for f, s_ in ((1766, 1.0), (1776, 0.55)):
    FIG.scale = (s_,) * 3; FIG.keyframe_insert("scale", frame=f)

# ================================================================== the ONE camera
def look(loc, tgt, roll=0.0):
    d = (Vector(tgt) - Vector(loc)).normalized()
    q = d.to_track_quat('-Z', 'Y')
    if roll: q = q @ Quaternion((0, 0, 1), math.radians(roll))
    return q
CAMJ = [   # jungle, world
    (1, (1.45, 1.05, 2.06), (0.02, 0.16, 1.93), 38), (60, (1.25, 0.95, 2.06), (0.04, 0.18, 1.96), 38),
    (105, (0.78, 0.66, 2.02), (0.05, 0.12, 1.95), 40), (FI, (0.64, 0.54, 1.99), (0.05, 0.11, 1.94), 40),
    (200, (0.70, 0.44, 1.93), (0.05, 0.06, 1.90), 40), (266, (0.92, 0.58, 1.96), (0.09, 0.11, 1.90), 38),
    (330, (0.84, 0.44, 1.93), (0.11, 0.12, 1.89), 38), (420, (0.76, 0.32, 1.96), (0.08, 0.08, 1.92), 40),
    (466, (0.46, 0.20, 1.96), (0.05, 0.09, 1.95), 40), (SW1 - 1, (0.24, 0.13, 1.965), (0.05, 0.095, 1.95), 40)]
def j2c(p):      # a jungle-world point -> the same place relative to the bird in the clinic
    return rigM(SW1) @ (rigM(1).inverted() @ Vector(p))
CAMC = [   # clinic + explainer room, world
    (SW1, j2c(CAMJ[-1][1]), j2c(CAMJ[-1][2]), 40), (530, j2c((0.40, 0.26, 2.00)), j2c((0.05, 0.08, 1.96)), 38),
    (575, (CX - 0.28, -0.80, 1.52), (CX + 0.02, 0.15, 1.42), 32), (615, (CX - 0.05, -1.20, 1.55), (CX + 0.05, 0.40, 1.45), 32),
    (650, (CX + 0.60, -0.55, 1.50), (CX + 1.24, 1.6, 1.48), 32), (676, (CX + 1.24, 0.75, 1.48), (CX + 1.24, 3.0, 1.48), 32),
    (692, (CX + 1.24, 1.70, 1.50), (VC.x, VC.y, 1.55), 32), (712, (VC.x + 0.10, 2.05, 1.58), (VC.x, VC.y, 1.50), 30),
    (760, (VC.x - 0.12, 2.20, 1.60), (VC.x, VC.y, 1.55), 30), (820, (VC.x + 0.25, 2.30, 1.78), (VC.x, VC.y, 1.74), 32),
    (900, (VC.x - 0.20, 2.45, 1.82), (VC.x - 0.05, VC.y, 1.76), 34),
    (950, (VC.x + 0.9, 2.55, 1.35), (VC.x + 1.9, 4.6, 1.30), 30), (1010, (VC.x + 1.05, 2.75, 1.30), (VC.x + 1.95, 4.6, 1.20), 30),
    (1080, (VC.x + 1.25, 2.95, 1.25), (VC.x + 2.0, 4.6, 1.12), 30),
    (1135, (VC.x - 0.9, 2.45, 1.05), (VC.x - 1.6, 3.7, 0.55), 30), (1200, (VC.x - 2.15, 2.70, 0.88), (VC.x - 1.6, 3.7, 0.55), 32),
    (1270, (VC.x - 2.45, 3.15, 0.84), (VC.x - 1.6, 3.7, 0.56), 32), (1320, (VC.x - 2.25, 2.70, 0.92), (VC.x - 1.6, 3.7, 0.58), 30),
    (1350, (CX + 0.7, 2.15, 1.30), (VC.x - 1.3, 3.7, 0.9), 30), (1366, (CX + 1.24, 1.20, 1.48), (CX + 1.24, 3.2, 1.48), 30),
    (1384, (CX + 0.55, -0.55, 1.55), (CX + 0.20, 1.2, 1.40), 30), (1400, (CX - 0.10, -0.80, 1.50), (CX + 0.0, 0.3, 1.35), 32),
    (1440, (CX - 0.18, -0.55, 1.42), (CX - 0.02, 0.15, 1.33), 36), (1490, (CX - 0.10, -0.42, 1.42), (CX + 0.02, 0.10, 1.33), 40),
    (1540, (CX + 0.02, -0.40, 1.48), (CX + 0.04, 0.08, 1.36), 40), (1600, (CX - 0.08, -0.38, 1.47), (CX + 0.03, 0.08, 1.35), 40),
    (1625, (CX - 0.12, -0.26, 1.42), (CX + 0.0, 0.03, 1.36), 40)]
# the flash macro: same bird-relative pose as the SW1 macro, mirrored to the fitted beak
MAC_J = ((0.26, 0.15, 1.965), (0.05, 0.10, 1.95))
CAMC.append((SW2 - 1, j2c(MAC_J[0]), j2c(MAC_J[1]), 40))
CAMJ2 = [(SW2, MAC_J[0], MAC_J[1], 40), (1666, (0.55, 0.40, 1.98), (0.08, 0.12, 1.92), 38), (1700, (0.80, 0.52, 1.98), (0.10, 0.14, 1.92), 36),
         (1760, (0.95, 0.70, 2.02), (0.06, 0.12, 1.98), 36), (1820, (0.90, 0.95, 2.00), (0.04, 0.12, 1.95), 36),
         (1880, (0.62, 1.08, 1.98), (0.03, 0.10, 1.94), 36), (END, (0.40, 1.12, 1.98), (0.03, 0.10, 1.94), 36)]
def run(keys):
    fl = catmull([(f, Vector(l)) for f, l, t, lens in keys]); ft = catmull([(f, Vector(t)) for f, l, t, lens in keys])
    fn = pchip([(f, lens) for f, l, t, lens in keys]); return fl, ft, fn
CAM.rotation_mode = 'QUATERNION'
for keys, a, b in ((CAMJ, 1, SW1 - 1), (CAMC, SW1, SW2 - 1), (CAMJ2, SW2, END)):
    fl, ft, fn = run(keys)
    prev = None
    for f in range(a, b + 1):
        loc = fl(f); q = look(loc, ft(f))
        if prev is not None and prev.dot(q) < 0: q = -q
        prev = q
        CAM.location = loc; CAM.rotation_quaternion = q; CAM.data.lens = fn(f)
        CAM.keyframe_insert("location", frame=f); CAM.keyframe_insert("rotation_quaternion", frame=f)
        CAM.data.keyframe_insert("lens", frame=f)
set_interp(CAM, 'LINEAR'); set_interp(CAM.data, 'LINEAR')

# ================================================================== flashes (the set switches happen inside them)
FLM = bpy.data.materials["M_Flash"].node_tree.nodes["FlashMix"].inputs["Fac"]
for c_, peak in ((SW1, 0.85), (SW2, 0.85)):
    for df, v in ((-6, 0.0), (-2, peak), (2, peak), (6, 0.0)):
        FLM.default_value = v; FLM.keyframe_insert("default_value", frame=c_ + df)
FLM.default_value = 0.0; FLM.keyframe_insert("default_value", frame=1)

# ================================================================== set visibility (only the set in use renders)
def set_coll_vis(name, ranges):
    for o in bpy.data.collections[name].all_objects:
        if o is None: continue
        if o.animation_data and o.animation_data.action and any("hide_render" in fc.data_path for fc in iter_fcurves(o.animation_data.action)):
            continue
        on_prev = None
        for f in range(1, END + 1):
            on = any(a <= f <= b for a, b in ranges)
            if on != on_prev:
                o.hide_render = not on; o.hide_viewport = False
                o.keyframe_insert("hide_render", frame=f); on_prev = on
        set_interp(o, 'CONSTANT', "hide")
set_coll_vis("JUNGLE", [(1, SW1 - 1), (SW2, END)])
set_coll_vis("CLINIC", [(SW1, SW2 - 1)])
set_coll_vis("VOID", [(SW1, SW2 - 1)])
# world: forest HDRI in the jungle, the clinic is lit by its own lights (dim world)
bgn = [n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND'][0]
for f, s_ in ((1, 1.0), (SW1, 0.15), (SW2, 1.0)):
    bgn.inputs["Strength"].default_value = s_; bgn.inputs["Strength"].keyframe_insert("default_value", frame=f)
if sc.world.node_tree.animation_data and sc.world.node_tree.animation_data.action:
    for fc in iter_fcurves(sc.world.node_tree.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
for o in (SPIV, STK, TIP, *SHARDS):
    pass

# ================================================================== render settings, VO
sc.render.engine = 'CYCLES'; cy = sc.cycles
cy.device = 'CPU'; cy.samples = 24; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05; cy.adaptive_min_samples = 8
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.transparent_max_bounces = 16
cy.caustics_reflective = False; cy.caustics_refractive = False
sc.render.use_persistent_data = True
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2; sc.render.simplify_child_particles_render = 0.6
cy.texture_limit_render = '2048'
sc.render.use_motion_blur = False
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.0
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
sc.render.filepath = "//render/ToucanBeak_v010_####.png"
sc.frame_start, sc.frame_end = 1, END
if not sc.sequence_editor: sc.sequence_editor_create()
seqs = sc.sequence_editor.strips if hasattr(sc.sequence_editor, "strips") else sc.sequence_editor.sequences
st = seqs.new_sound("VO", VO, 1, 1)
for m in _VPOFF: m.show_viewport = True
open(os.path.join(os.path.dirname(OUT), "animate_log.txt"), "w").write("\n".join(LOG))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("ANIMATE_DONE", OUT)
