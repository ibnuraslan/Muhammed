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
    if f < SW2: return CLIN, -90.0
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
K(30, hy=12, hp=6, hr=5); K(60, hy=-6, hp=2, hr=-4); K(90, hy=14, hp=6, hr=4); K(112, hy=6, hp=0, hr=-3)
K(FI - 1, hp=0, hy=6, np=0, bp=0, wing=0, jaw=0, hr=-3)
K(FI + 6, hp=14, hy=-2, np=-6, bp=6, wing=10, jaw=6, hr=6)       # flinch: head snaps up/back, beak opens
K(FI + 20, hp=8, hy=-10, np=-4, bp=4, wing=7, jaw=3, hr=-4)
K(FI + 40, hp=4, hy=8, np=-2, bp=2, wing=3, jaw=0, hr=4)
K(FI + 60, hp=-4, hy=-6, np=0, bp=0, wing=0, hr=-2)
K(205, hp=4, hy=-12, hr=6); K(230, hp=-6, hy=8, hr=-5); K(250, hp=2, hy=-4, hr=3); K(266, hp=-2, hy=12)
# the reach (solved below so the lower bill tip lands on the fig's surface); placeholder keys are filled in after the solve
REACH = (322, 344)
FIT0 = 1390; FIT1 = 1545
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
K(1360, jaw=0)
K(FIT0, hy=0, hp=-2, hr=0, bp=0, np=0, jaw=11)
K(1600, hy=0, hp=-2, hr=0, bp=0, np=0, jaw=11)
K(1632, jaw=2)                  # held still through the fitting (no head motion)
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
BLINKS = [40, 92, FI + 4, 214, 262, 340, 398, 486, 566, 650, 1404, 1520, 1600, 1664, 1790, 1830, 1868, 1906]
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
u_imp = Vector((-0.55, 0.12, 0.83)).normalized()         # from the impact point up to the pivot (behind the bird, seen from +X)
PIV = PIMP + u_imp * (L - 0.01)
SPIV.location = PIV
d_imp = -u_imp
d_up = Vector((0.30, 0.20, 0.93)).normalized()            # raised: the stick points up out of the top of the frame
k = d_up.cross(d_imp).normalized(); ang_full = math.degrees(d_up.angle(d_imp))
def stick_dir(ang):         # ang = degrees still to go before the hit (0 = hit, ang_full = raised)
    return Quaternion(k, math.radians(ang_full - ang)) @ d_up
def key_stick(f, ang):
    d = stick_dir(ang)
    q = Vector((0, 0, -1)).rotation_difference(d)        # the stick hangs along -Z from its pivot at rest
    SPIV.rotation_mode = 'QUATERNION'; SPIV.rotation_quaternion = q; SPIV.keyframe_insert("rotation_quaternion", frame=f)
# swing (slow motion): out of frame high in front -> down onto the beak; recoils and leaves upward
A_ = ang_full
for f, a in ((1, A_), (50, A_), (78, A_ * 0.62), (104, A_ * 0.28), (120, A_ * 0.07), (FI, 0), (FI + 6, 4), (FI + 24, 12), (170, A_ * 0.45), (205, A_), (END, A_)):
    key_stick(f, a)
set_interp(SPIV, 'BEZIER')
vis(STK, 1, True); vis(STK, 236, False)        # the stick is out of the story (and out of every later frame) after it leaves the shot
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
for o_ in [TIP] + SHARDS:
    vis(o_, 300, False)     # shown only while they fly (f128-299): one beak at any moment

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
VPOS = Vector((CX + 0.10, 0.46, 0.0))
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
for f, flex, side, dz in ((1, 4, 0, 0), (SW1, 4, 0, 0), (600, 5, 1.0, -0.004), (700, 4, 0, 0), (1380, 5, 0, -0.004),
                          (1480, 6, -0.5, -0.006), (1560, 6, 0.6, -0.006), (1640, 4, 0, -0.002), (END, 4, 0, 0)):
    stand(f, flex=flex, side=side, dz=dz)
def breath(f): return 1.2 * math.sin(2 * math.pi * f / 210.0)
for f in list(range(1, END + 1, 20)) + [END]:
    key_spine(f, flex=pchip([(1, 3), (SW1, 3), (1380, 5), (1480, 6), (1640, 4), (END, 3)])(f) + breath(f),
              twist=pchip([(1, 0), (SW1, 4), (640, 2), (1380, 5), (1500, 4), (1640, 0), (END, 0)])(f))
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

def drive(prop, s, path, rel, passes=4):
    """prop world path [(f, M)] -> IK_hand keys (IK = prop @ rel); the prop itself follows the wrist (Child Of).
    Correction passes: where the arm falls short, move the IK target by the remaining prop error."""
    for f, M in path:
        fs(f); T = M @ rel; set_ik(s, f, T)
        for _ in range(passes):
            fs(f); upd(); e = M.translation - prop.matrix_world.translation
            if e.length < 0.0015: break
            T = Matrix.Translation(e) @ T; set_ik(s, f, T)

# ================================================================== the scan (SW1 .. 700): scanner in his LEFT hand (beak side, +X)
TT = 0.80
fs(SW1 - 30)
BIRD_C = rigM(SW1)
def bw(p_rig):         # rig-rest-space point -> world in the clinic
    return BIRD_C @ Vector(p_rig)
STUMP_W = bw(AX * 0.012 + Vector((0, 0.0, 0.252)))
log("clinic stump centre", STUMP_W)
def scanner_M(aim_from, aim_at):
    fwd = (Vector(aim_at) - Vector(aim_from)).normalized()        # local -Y (the lens face)
    grip = Vector((0.15, 1.0, 0.2)); grip = (grip - fwd * grip.dot(fwd)).normalized()   # local -Z: back toward the vet
    y = -fwd; z = -grip; x = y.cross(z)
    M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = Vector(aim_from); return M
SCAN_FROM = [(SW1 - 30, (0.17, 0.10, 0.15)), (540, (0.20, 0.09, 0.14)), (575, (0.14, 0.10, 0.15)), (610, (0.19, 0.10, 0.14)),
             (640, (0.16, 0.11, 0.15)), (672, (0.18, 0.14, 0.18)), (700, (0.20, 0.16, 0.20))]
SCAN_AT = [(SW1 - 30, (0.0, 0, 0)), (540, (0.012, 0, 0.0)), (575, (-0.01, 0, 0)), (610, (0.012, 0, 0)), (640, (0, 0, 0)), (700, (0, 0, 0))]
fsx = catmull([(f, Vector(v)) for f, v in SCAN_FROM]); fat = catmull([(f, Vector(v)) for f, v in SCAN_AT])
def scan_M(f): return scanner_M(STUMP_W + fsx(f), STUMP_W + fat(f))
SCN.rotation_mode = 'QUATERNION'
f0 = SW1 - 30
fs(f0); SCN.matrix_world = scan_M(f0); upd()
gp = SCN.matrix_world @ Vector((0, 0.0, -0.075)); gax = (SCN.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
approach = Vector((0.0, -1.0, -0.2)); approach = (approach - gax * approach.dot(gax)).normalized()
rep = grip_object(VET, "L", f0, SCN, gp - approach * 0.016, approach, finger_dir=None)
log("scanner grip", rep)
REL_SCN = SCN.matrix_world.inverted() @ ik_world("L")
key_basis(SCN, 1, scan_M(f0))
owner_switch(SCN, f0, VET, "wrist.L", log=log)
drive(SCN, "L", [(f, scan_M(f)) for f in range(f0, 701, 6)], REL_SCN)
key_pole("L", f0, Vector((CX + 0.55, 0.80, 0.85)))
FAN = O["LaserFan"]
vis(FAN, 1, False); vis(FAN, SW1 - 10, True); vis(FAN, 668, False)
SCN_REST = Matrix.Translation(Vector((CX + 0.40, 0.06, TT + 0.012 + 0.035))) @ Euler((math.radians(90), 0, math.radians(-20))).to_matrix().to_4x4()
# the right hand rests flat on the table edge through the scan and the fit
def rest_right(f):
    place_hand(VET, "R", f, Vector((CX - 0.24, 0.16, TT)), Vector((0, 0, -1)), Vector((0.3, -1.0, 0)), skin=0.012)
    apply_pose(VET, "R", "relaxed", f)
for f in (1, SW1, 700, 940):
    rest_right(f)
key_pole("R", 1, Vector((CX - 0.55, 0.85, 0.85)))

# ================================================================== the fit (re-staged after six failed hand holds)
# RIGHT hand: tweezers from above carry the new beak (his hand ~12 cm over it, the beak and the join in plain view):
#   1390-1470 lined up on the beak axis (7 -> 2 cm out), 1500-1545 pressed on (the glue squeezes out), let go, lift away.
# LEFT hand: pushes the pin in between finger and thumb, from above (1560-1618).
fs(FIT0); upd()
HXc = head_xf()
FIT_W = HXc @ Matrix.Translation(FIT)
AXW = (HXc.to_3x3() @ AX).normalized()
def pros_M(dist): return Matrix.Translation(AXW * dist) @ FIT_W
PROS_PATH = [(1250, 0.16), (1300, 0.16), (FIT0, 0.07), (1430, 0.045), (1470, 0.022), (1500, 0.020), (1525, 0.008), (FIT1, 0.0)]
ppath = pchip(PROS_PATH)
PROS.rotation_mode = 'QUATERNION'; TWZ.rotation_mode = 'QUATERNION'; PIN.rotation_mode = 'QUATERNION'
tw_v = [v.co for v in TWZ.data.vertices]; xlo = min(p.x for p in tw_v); xhi = max(p.x for p in tw_v)
def wid_at(x0):
    pts = [abs(p.y) for p in tw_v if abs(p.x - x0) < 0.006]; return max(pts) if pts else 0
TIP_X = xlo if wid_at(xlo + 0.003) < wid_at(xhi - 0.003) else xhi        # the tweezers' points (the hinge end is wider)
TW_UP = Vector((0, 0.30, 1.0)).normalized()                              # tweezers body: up and toward him
def twz_at(points):
    """tweezers with their points at `points`, the body rising along TW_UP"""
    xl = TW_UP if TIP_X < 0 else -TW_UP
    R = Vector((1, 0, 0)).rotation_difference(xl).to_matrix().to_4x4()
    M = R.copy(); M.translation = Vector(points) - (R.to_3x3() @ Vector((TIP_X, 0, 0))); return M
# ---- the positioning rig (re-staged: eight hand-carried fits failed): a stand behind the bird with a sliding arm whose
#      soft clip holds the new beak by its top; it slides the beak along the beak axis onto the stump. A pin driver on
#      the same stand lowers the pin. The vet's hands rest on the two knobs (simple, reachable, far from the bird).
TWZ_TRAY = Matrix.Translation(Vector((CX - 0.36, 0.06, TT + 0.006))) @ Euler((0, 0, math.radians(80))).to_matrix().to_4x4()
key_basis(TWZ, 1, TWZ_TRAY)
M_RIG = bpy.data.materials.get("M_SteelTable"); M_KNOB = bpy.data.materials.get("M_ScannerOrange"); M_PADM = bpy.data.materials.get("M_ScannerDark")
def bx(name, size, loc, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m)
    bv = o.modifiers.new("bev", 'BEVEL'); bv.width = min(size) * 0.2; bv.segments = 2
    for c_ in list(o.users_collection): c_.objects.unlink(o)
    bpy.data.collections["CLINIC"].objects.link(o); return o
def cy(name, r, h, loc, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=24); o = bpy.context.active_object
    o.name = name; o.data.materials.append(m); bpy.ops.object.shade_smooth()
    for c_ in list(o.users_collection): c_.objects.unlink(o)
    bpy.data.collections["CLINIC"].objects.link(o); return o
fs(FIT1); PROS.matrix_world = pros_M(0.0); upd()
tipw = FIT_W @ (Vector(UP_TIP) - FIT)
g0 = FIT_W.translation.lerp(tipw, 0.55)
pw = [PROS.matrix_world @ v.co for v in PROS.data.vertices]
st = [p for p in pw if abs((p - g0).dot(AXW)) < 0.004]
G = max(st, key=lambda p: p.z) if st else g0                    # the clip's contact point at the fit
BASE = Vector((G.x + 0.02, 0.20, TT + 0.012))
RB = bx("RIG_Base", (0.16, 0.20, 0.03), BASE + Vector((0, 0.05, 0.015)), M_RIG)
RC = cy("RIG_Collar", 0.016, 0.06, BASE + Vector((0, 0, 0.06)), M_RIG)
POST_TOP = Vector((G.x, 0.20, G.z + 0.035))
POST_H = POST_TOP.z - BASE.z
CAR = bpy.data.objects.new("RIG_Carriage", None); bpy.data.collections["CLINIC"].objects.link(CAR)
CAR.location = (0, 0, 0)
RP = cy("RIG_Post", 0.009, POST_H + 0.08, Vector((G.x, 0.20, BASE.z + (POST_H + 0.08) / 2 - 0.06)), M_RIG)
ARM_L = 0.20 - G.y
RA = cy("RIG_Arm", 0.007, ARM_L, Vector((G.x, (0.20 + G.y) / 2, POST_TOP.z)), M_RIG, rot=(math.radians(90), 0, 0))
RD = cy("RIG_ClipStem", 0.005, 0.030, Vector((G.x, G.y, G.z + 0.020)), M_RIG)
RPAD = cy("RIG_ClipPad", 0.008, 0.006, Vector((G.x, G.y, G.z + 0.003)), M_PADM)
for o in (RP, RA, RD, RPAD):
    o.parent = CAR
CTRL = bx("RIG_Control", (0.34, 0.09, 0.20), Vector((G.x + 0.02, 0.215, TT + 0.012 + 0.10)), M_RIG)
KB1 = cy("RIG_Knob1", 0.020, 0.024, Vector((G.x + 0.13, 0.215, TT + 0.012 + 0.212)), M_KNOB)
KB2 = cy("RIG_Knob2", 0.020, 0.024, Vector((G.x - 0.09, 0.215, TT + 0.012 + 0.212)), M_KNOB)
# pin driver: a second arm on its own post (behind the seam) with a vertical plunger above the pin site
PIN_TOP_RIG = Vector(sc["GLUE_C"]) + AX * 0.010
HXp = head_xf()
upw = [HXp @ p for p in UP_PTS if abs((p - PIN_TOP_RIG).dot(AX)) < 0.002]
PIN_SURF = max(upw, key=lambda p: p.z) if upw else HXp @ (PIN_TOP_RIG + Vector((0, 0, 0.012)))
pvz = [v.co.z for v in PIN.data.vertices]; PIN_LEN = max(pvz) - min(pvz)
PD = bpy.data.objects.new("RIG_PinDriver", None); bpy.data.collections["CLINIC"].objects.link(PD)
P2 = cy("RIG_Post2", 0.008, PIN_SURF.z + 0.075 - BASE.z, Vector((BASE.x - 0.05, 0.20, (PIN_SURF.z + 0.075 + BASE.z) / 2)), M_RIG)
A2 = cy("RIG_Arm2", 0.006, 0.20 - PIN_SURF.y, Vector((BASE.x - 0.05, (0.20 + PIN_SURF.y) / 2, PIN_SURF.z + 0.075)), M_RIG, rot=(math.radians(90), 0, 0))
A2b = cy("RIG_Arm2b", 0.006, abs(BASE.x - 0.05 - PIN_SURF.x) + 0.006, Vector(((BASE.x - 0.05 + PIN_SURF.x) / 2, PIN_SURF.y, PIN_SURF.z + 0.075)), M_RIG, rot=(0, math.radians(90), 0))
PL = cy("RIG_Plunger", 0.004, 0.05, Vector((PIN_SURF.x, PIN_SURF.y, PIN_SURF.z + 0.022 + PIN_LEN + 0.025)), M_RIG)
PL.parent = PD
# keys: the carriage (arm + clip) slides with the new beak; the plunger and pin go down together
def slide(d): return Matrix.Translation(AXW * d)
key_basis(PROS, 1, pros_M(0.16)); vis(PROS, 1, False); vis(PROS, 1250, True)
for o in [RB, RC, RP, RA, RD, RPAD, KB1, KB2, CTRL, P2, A2, A2b, PL]:
    vis(o, 1, False); vis(o, 1250, True)
CAR.rotation_mode = 'QUATERNION'
for f in list(range(1250, FIT1 + 1, 3)) + [FIT1]:
    d = ppath(f)
    key_basis(CAR, f, slide(d)); key_basis(PROS, f, pros_M(d))
owner_switch(PROS, FIT1 + 1, RIG, "head", log=log)
# the clip lets go: the carriage rises 2 cm after the fit
key_basis(CAR, 1556, slide(0.0)); key_basis(CAR, 1572, Matrix.Translation(Vector((0, 0, 0.02))))
PIN_DIR = Vector((0, 0, -1))
def pin_at(tip_depth):        # pin tip at the surface + depth along PIN_DIR
    tip = PIN_SURF + PIN_DIR * tip_depth
    M = Matrix.Translation(tip - PIN_DIR * (PIN_LEN / 2)); return M
PD.rotation_mode = 'QUATERNION'; PIN.rotation_mode = 'QUATERNION'
key_basis(PIN, 1, pin_at(-0.022)); vis(PIN, 1, False); vis(PIN, 1250, True)
for f, dep in ((1250, -0.022), (1585, -0.022), (1600, -0.002), (1618, 0.010)):
    key_basis(PIN, f, pin_at(dep)); key_basis(PD, f, Matrix.Translation(PIN_DIR * (dep + 0.022)))
key_basis(PD, 1634, Matrix.Translation(Vector((0, 0, 0.0))))
owner_switch(PIN, 1619, RIG, "head", log=log)
# hands on the knobs (palm down), turning gently
def on_knob(sd, f, knob, twist=0.0):
    top = knob.location + Vector((0, 0, 0.013))
    fd = Vector((math.sin(math.radians(twist)), -1.0, 0.0))
    place_hand(VET, sd, f, top, Vector((0, 0, -1)), fd, skin=0.012)
    apply_pose(VET, sd, "cup_hold", f, amount=0.6)
for f, tw in ((1250, 0), (1390, 4), (1440, -4), (1490, 4), (1545, 0), (1600, 0)):
    on_knob("L", f, KB1, tw)
for f, tw in ((1250, 0), (1560, 0), (1590, -6), (1618, 4), (1640, 0)):
    on_knob("R", f, KB2, tw)
key_pole("L", 1250, Vector((CX + 0.60, 0.55, 0.95))); key_pole("R", 1250, Vector((CX - 0.55, 0.55, 0.95)))
fs(1500); upd(); log("palm-to-knob L (mm)", round((((VET.matrix_world @ VET.pose.bones["wrist.L"].matrix).translation.lerp(VET.matrix_world @ VET.pose.bones["finger3-1.L"].head, 0.6)) - KB1.location).length * 1000, 1))
# the scanner went down on the tray while the camera was in the explainer room
owner_switch(SCN, 760, None, None, log=log)
key_world_while_owned(SCN, 760, SCN_REST)
SYR.rotation_mode = 'QUATERNION'
key_basis(SYR, 1, Matrix.Translation(Vector((CX + 0.44, 0.12, TT + 0.012 + 0.007))) @ Euler((0, math.radians(90), math.radians(-10))).to_matrix().to_4x4())
# ---- vet head/face: looks at the bird's stump/beak while working; blinks; a small smile when it's done
for f, yaw, pitch in ((1, 8, 24), (SW1, 8, 26), (560, 4, 28), (620, 12, 18), (700, 6, 22), (1380, 6, 26),
                      (1470, 4, 30), (1530, 6, 30), (1600, 0, 30), (1630, 4, 20), (END, 4, 16)):
    key_head(f, yaw, pitch)
blinks(VET, [SW1 + 20, 590, 655, 1300, 1395, 1455, 1560, 1626])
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
    vis(O[n], 1, False); vis(O[n], 806, True); vis(O[n], SW2, False)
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
    hz = z + 0.004 + nz_h if f <= P1 else PTOP + 0.20 + nz_h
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
for f, e in ((1, 0.0), (1500, 0.0), (FIT1, 1.0), (END, 1.0)):
    cu.bevel_factor_end = e; cu.keyframe_insert("bevel_factor_end", frame=f)
vis(GB, 1, False); vis(GB, 1499, True)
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
    (466, (0.48, 0.06, 1.97), (0.05, 0.09, 1.95), 40), (SW1 - 1, (0.28, 0.02, 1.975), (0.05, 0.09, 1.95), 40)]
def j2c(p):      # a jungle-world point -> the same place relative to the bird in the clinic
    return rigM(SW1) @ (rigM(1).inverted() @ Vector(p))
CAMC = [   # clinic + explainer room, world
    (SW1, j2c(CAMJ[-1][1]), j2c(CAMJ[-1][2]), 40),
    (550, (CX + 0.30, -0.80, 1.38), (CX + 0.08, 0.25, 1.30), 30), (575, (CX + 0.25, -1.00, 1.42), (CX + 0.10, 0.25, 1.32), 30), (615, (CX + 0.70, -1.15, 1.52), (CX + 0.80, 0.60, 1.62), 28),
    (650, (CX + 1.00, -0.60, 1.60), (CX + 1.24, 1.6, 1.70), 30), (676, (CX + 1.24, 0.75, 1.50), (CX + 1.24, 3.0, 1.50), 32),
    (692, (CX + 1.24, 1.70, 1.50), (VC.x, VC.y, 1.55), 32), (715, (VC.x + 0.10, 2.10, 1.56), (VC.x, VC.y, 1.50), 30),
    (765, (VC.x - 0.15, 2.05, 1.60), (VC.x, VC.y, 1.55), 30), (825, (VC.x + 0.20, 2.05, 1.78), (VC.x, VC.y, 1.76), 30),
    (900, (VC.x - 0.15, 2.15, 1.80), (VC.x - 0.02, VC.y, 1.76), 32),
    (950, (VC.x + 0.9, 2.55, 1.35), (VC.x + 1.9, 4.6, 1.30), 30), (1010, (VC.x + 1.05, 2.75, 1.30), (VC.x + 1.95, 4.6, 1.20), 30),
    (1080, (VC.x + 1.25, 2.95, 1.25), (VC.x + 2.0, 4.6, 1.12), 30),
    (1120, (VC.x + 0.85, 3.30, 1.10), (VC.x + 0.9, 5.3, 0.75), 30), (1160, (VC.x + 0.35, 3.85, 1.00), (VC.x + 0.2, 5.6, 0.55), 30),
    (1210, (VC.x + 0.05, 4.45, 0.86), (VC.x + 0.2, 5.6, 0.55), 32), (1270, (VC.x + 0.30, 4.60, 0.80), (VC.x + 0.2, 5.6, 0.57), 32),
    (1305, (VC.x + 0.10, 4.20, 0.95), (VC.x + 0.2, 5.6, 0.62), 30),
    (1338, (CX + 1.10, 2.45, 1.38), (VC.x + 0.1, 5.6, 0.9), 30), (1366, (CX + 1.24, 1.20, 1.48), (CX + 1.24, 3.2, 1.48), 30),
    (1384, (CX + 0.75, -0.55, 1.52), (CX + 0.50, 1.2, 1.45), 30), (1405, (CX + 0.08, -1.05, 1.44), (CX - 0.04, 0.20, 1.36), 32),
    (1455, (CX + 0.06, -0.95, 1.42), (CX - 0.04, 0.20, 1.35), 32), (1492, (CX + 0.08, -0.82, 1.38), (CX + 0.04, 0.20, 1.32), 42),
    (1545, (CX + 0.07, -0.74, 1.37), (CX + 0.04, 0.20, 1.31), 44), (1572, (CX + 0.10, -0.80, 1.40), (CX + 0.02, 0.20, 1.33), 34),
    (1612, (CX + 0.08, -0.72, 1.38), (CX + 0.02, 0.18, 1.32), 34), (1630, (CX + 0.08, -0.40, 1.24), (CX + 0.04, 0.05, 1.19), 40)]
# the flash macro: same bird-relative pose as the SW1 macro, mirrored to the fitted beak
MAC_J = ((0.28, 0.02, 1.975), (0.05, 0.09, 1.95))
CAMC.append((SW2 - 1, j2c(MAC_J[0]), j2c(MAC_J[1]), 40))
CAMJ2 = [(SW2, MAC_J[0], MAC_J[1], 40), (1666, (0.55, 0.40, 1.98), (0.08, 0.12, 1.92), 38), (1700, (0.80, 0.52, 1.98), (0.10, 0.14, 1.92), 36),
         (1760, (0.95, 0.70, 2.02), (0.06, 0.12, 1.98), 36), (1820, (0.95, 0.30, 1.96), (0.04, 0.02, 1.85), 36),
         (1880, (0.88, 0.12, 1.95), (0.04, 0.00, 1.85), 36), (END, (0.84, 0.02, 1.95), (0.04, 0.00, 1.85), 36)]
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
    for df, v in ((-5, 0.0), (-1, 1.0), (1, 1.0), (5, 0.0)):
        FLM.default_value = v; FLM.keyframe_insert("default_value", frame=c_ + df)
FLM.default_value = 0.0; FLM.keyframe_insert("default_value", frame=1)

# ================================================================== set visibility (only the set in use renders)
def set_coll_vis(name, ranges):
    for nm in [o.name for o in bpy.data.collections[name].all_objects]:
        o = O[nm]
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
for f, s_ in ((1, 1.5), (SW1, 0.15), (SW2, 1.5)):
    bgn.inputs["Strength"].default_value = s_; bgn.inputs["Strength"].keyframe_insert("default_value", frame=f)
if sc.world.node_tree.animation_data and sc.world.node_tree.animation_data.action:
    for fc in iter_fcurves(sc.world.node_tree.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
for o in (SPIV, STK, TIP, *SHARDS):
    pass

# ================================================================== render settings, VO
sc.render.engine = 'CYCLES'; cy = sc.cycles
cy.device = 'CPU'; cy.samples = 18; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.06; cy.adaptive_min_samples = 8
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 6; cy.transparent_max_bounces = 16
cy.caustics_reflective = False; cy.caustics_refractive = False
sc.render.use_persistent_data = True
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2; sc.render.simplify_child_particles_render = 0.45
cy.texture_limit_render = '2048'
sc.render.use_motion_blur = False
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.0
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
sc.render.filepath = "//render/ToucanBeak_v010_####.png"
sc.frame_start, sc.frame_end = 1, END
if not sc.sequence_editor: sc.sequence_editor_create()
seqs = sc.sequence_editor.strips if hasattr(sc.sequence_editor, "strips") else sc.sequence_editor.sequences
for s_ in list(seqs):
    if s_.type == 'SOUND': seqs.remove(s_)        # the asset library brought the v009 strip
st = seqs.new_sound("VO", VO, 1, 1)
for m in _VPOFF: m.show_viewport = True
open(os.path.join(os.path.dirname(OUT), "animate_log.txt"), "w").write("\n".join(LOG))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("ANIMATE_DONE", OUT)
