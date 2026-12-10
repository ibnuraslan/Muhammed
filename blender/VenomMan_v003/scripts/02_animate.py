"""VenomMan v001 stage B: staging, acting, snakes, props, the blood stream, the lab (keyed in time order), then
02c_camera.py (the ONE camera, light flashes at the scene changes, VO).
blender -b a.blend --python 02_animate.py -- <beats.json> <vo.mp3|none> <out.blend>
Every action is keyed relative to the beat frames in beats.json (frame = 1 + round(t*60) of the beat's first word),
so the film is rebuilt to the client's VO, never time-stretched."""
import bpy, bmesh, sys, math, random, json, os
from mathutils import Vector, Matrix, Quaternion, Euler
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read())
exec(open(PIPE + "/hand_poses.py").read())
exec(open(HERE + "/lib_anim.py").read())
exec(open(HERE + "/lib_snake.py").read())
args = sys.argv[sys.argv.index("--") + 1:]
BEATS_F, VO, OUT = args[0], args[1], args[2]
random.seed(13)
BJ = json.load(open(BEATS_F))
B = {b["beat"]: b["frame"] for b in BJ["beats"]}
END = BJ["end"]
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print("LOG", s)
O = bpy.data.objects
MAN, RES = O["Man"], O["Res"]
for o in O:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
TT, VX, LY, OX = sc["TT"], sc["VX"], sc["LY"], sc["OX"]
def P(*v): return Vector(v)

# ================================================================== rigs
CTRL = {}
for r in (MAN, RES):
    CTRL[r.name] = make_human_ctrl(r)
    add_hand_limits(r)
    for pb in r.pose.bones: pb.rotation_mode = 'QUATERNION'
    for s in "LR":
        lo = r.pose.bones["lowerarm01." + s]; lo.use_ik_limit_x = True; lo.ik_min_x = math.radians(-40); lo.ik_max_x = math.radians(145)
MR, RR = CTRL["Man"], CTRL["Res"]
HM, HR = Human(MR), Human(RR)
HUM = {"Man": HM, "Res": HR}
exec(open(HERE + "/lib_story.py").read())
# sculpted smile shape keys (mouth corners up and back, cheeks lifted): the face-bone smile alone barely reads
SMILE = {}
def add_smile(body, corner):
    if not body.data.shape_keys: body.shape_key_add(name="Basis")
    sk = body.shape_key_add(name="smile")
    for sx in (1, -1):
        c = Vector((corner[0] * sx, corner[1], corner[2])); ch = c + Vector((0.014 * sx, 0.004, 0.020))
        for v in body.data.vertices:
            co = v.co
            if co.y > c.y + 0.03: continue
            d = (co - c).length
            if d < 0.026:
                w = (1 - d / 0.026) ** 2
                sk.data[v.index].co = sk.data[v.index].co + Vector((0.0022 * sx, 0.0035, 0.0050)) * w
            d2 = (co - ch).length
            if d2 < 0.028:
                w = (1 - d2 / 0.028) ** 2
                sk.data[v.index].co = sk.data[v.index].co + Vector((0.0, -0.0010, 0.0030)) * w
    SMILE[body.name] = sk
add_smile(O["Man.body"], (0.025, -0.148, 1.572)); add_smile(O["Res.body"], (0.023, -0.130, 1.423))
_key_face0 = key_face
def key_face(rig, f, smile=0.0, jaw=0.0, brow=0.0, squint=0.0, pucker=0.0):
    _key_face0(rig, f, smile=smile, jaw=jaw, brow=brow, squint=squint, pucker=pucker)
    sk = SMILE.get(rig.name + ".body")
    if sk is not None:
        sk.value = max(0.0, smile); sk.keyframe_insert("value", frame=f)

def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o); return o
def rig_vis(rig, f, show):
    for o in [rig] + [c for c in rig.children]:
        vis(o, f, show)

# ---- hands on surfaces never sink in (director's finger rule): after placing, the lowest hand vertex is measured and
# the IK target lifted until it sits 2 mm above the surface top (the wrist limit keeps the hand tilted a little)
_HANDB = {}
def _hand_idx(rig, s):
    key = (rig.name, s)
    if key not in _HANDB:
        body = O[rig.name + ".body"]; dom = dom_bones(body, rig)
        _HANDB[key] = {i for i, n in dom.items() if n and n.endswith("." + s) and any(k in n for k in ("finger", "metacarpal", "wrist"))}
    return _HANDB[key]
def surface_hand_safe(ctrl, s, f, P_, fdir, top, gap=0.002, surfs=(), **kw):
    P_ = Vector(P_); z0 = P_.z
    for _ in range(5):
        surface_hand(ctrl, s, f, P_, fdir, **kw)
        fs(f); idx = _hand_idx(ctrl.o, s); body = O[ctrl.o.name + ".body"]
        pts_ = eval_points(body, lambda i: i in idx)
        zmin = min(q.z for i_, q, n_ in pts_)
        need = top + gap - zmin
        for so in surfs:                       # every surface under each hand vertex (map land and ocean stand above the rim)
            oe = so.evaluated_get(bpy.context.evaluated_depsgraph_get()); Wi = oe.matrix_world.inverted(); W_ = oe.matrix_world
            dn = (Wi.to_3x3() @ Vector((0, 0, -1))).normalized()
            for i_, q, n_ in pts_:
                ok, loc, nrm, fi = oe.ray_cast(Wi @ (q + Vector((0, 0, 0.25))), dn, distance=0.6)
                if ok: need = max(need, (W_ @ loc).z + gap - q.z)
        if abs(need) <= 0.0008 or (surfs and -0.0015 <= need <= 0.0008): break
        P_ = P_ + Vector((0, 0, need))
    log("hand_lift", ctrl.o.name, s, f, "lift mm", round((P_.z - z0) * 1000, 1), "lowest above top mm", round((zmin - top) * 1000, 1))
    return P_
# ---- snakes as dicts for lib_snake.key_snake
def snake(nm):
    rig = O[nm]
    sp = SnakeSpec(nm, rig["L"], 0.03, rig["kind"]); sp.hl = rig["hl"]
    return {"rig": rig, "mesh": O[nm + "_mesh"], "fangs": [O[nm + "_fangL"], O[nm + "_fangR"]], "tongue": O[nm + "_tongue"],
            "rattle": O.get(nm + "_rattle"), "spec": sp, "joints": bone_joints(sp)}
COB, MAM, RAT = snake("Cobra"), snake("Mamba"), snake("Rattle")
MCOB, MMAM, MRAT = snake("MapCobra"), snake("MapMamba"), snake("MapRattle")

def lerp_pts(A, Bp, u):
    n = max(len(A), len(Bp))
    A2 = resample(A, [i / (n - 1) * plen(A) for i in range(n)]); B2 = resample(Bp, [i / (n - 1) * plen(Bp) for i in range(n)])
    return [a.lerp(b, u) for a, b in zip(A2, B2)]
def plen(pts): return sum((b - a).length for a, b in zip(pts, pts[1:]))
def ease(u): return smoothstep(u)
def wiggle(pts, amp, f, per=50.0, phase=0.0, keep_head=6, waves=3.0):
    """lateral body waves (travelling from head to tail); the first `keep_head` samples move less"""
    out = []; n = len(pts)
    for i, p in enumerate(pts):
        if i == 0 or i == n - 1: t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)])
        else: t = pts[i + 1] - pts[i - 1]
        t = t.normalized() if t.length > 1e-9 else Vector((1, 0, 0))
        side = t.cross(Vector((0, 0, 1)))
        side = side.normalized() if side.length > 1e-6 else Vector((1, 0, 0))
        u = i / max(1, n - 1)
        w = amp * math.sin(2 * math.pi * (f / per - u * waves) + phase) * min(1.0, i / max(1, keep_head))
        q = p + side * w
        out.append(q)
    return out

def coil_tail(center, z, r0=0.10, r1=0.24, turns=1.6, a0=-math.pi / 2, cw=1, n=80):
    return spiral(center, r0, r1, turns, z, a0=a0, n=n, cw=cw)

def tongue_flick(f, f0, every=70, dur=14):
    k = (f - f0) % every
    return math.sin(math.pi * k / dur) if k < dur else 0.0

# ================================================================== props
SYR, SYRF, SYRP = O["Syringe"], O["SyringeFill"], O["SyringePlunger"]
SYR_L = sc["SYR_L"]
NEEDLE_TIP = Vector((SYR_L / 2 + 0.048, 0, 0))      # syringe local
def fill(f, v):
    """venom in the barrel: v = 0..1 of the barrel; the plunger head rides on top of it"""
    v = max(0.02, v)
    SYRF.scale = (v * (SYR_L - 0.004), 1, 1); SYRF.keyframe_insert("scale", frame=f)
    SYRP.location = (SYR_L / 2 - 0.004 - v * (SYR_L - 0.004) - 0.002, 0, 0); SYRP.keyframe_insert("location", frame=f)
R_PINCH = pinch_rel(MAN, "R")
clear_keys_at(MAN, CAL)
fs(1)

# ================================================================== SEG A: the snake room (1 .. B3)
MPOS = P(0.0, 0.66, 0.0)
JAR = Vector(sc["JAR"]); MEM_TOP = JAR + P(0, 0, 0.1215)
LF_W = P(0.10, 0.16, TT + 0.028)               # left wrist on the table (forearm palm down, fingers toward front-left)
LF_D = P(-0.55, -0.62, -0.02).normalized()
LF_POLE = P(0.75, 0.70, TT - 0.05)
def stand_man(f, pos=MPOS, yaw=0.0, flex=4.0):
    stand(HM, MR, f, pos, yaw, flex=flex)
def man_idle(f0, f1, flex=4.0, step=12):
    for f in list(range(f0, f1, step)) + [f1]:
        br = math.sin(2 * math.pi * f / 210.0)
        stand_man(f, MPOS + P(0.004 * math.sin(f / 41.0), 0, 0), flex=flex + 0.8 * br)

# left hand: resting on the table, then the forearm lies forward for the injection
def left_rest(f):
    surface_hand_safe(MR, "L", f, P(0.30, 0.30, TT), P(-0.3, -1, 0), TT, surfs=(O["ROOM_Table"],), pose="flat_palm", pole=P(0.75, 0.85, 1.0))
LA_W = P(0.13, 0.32, 1.07)                     # left forearm held out in front, horizontal, palm down
LA_D = P(-0.30, -1.0, 0.0).normalized()
def left_inject(f, dz=0.0):
    HM.key_hand("L", f, LA_W + P(0, 0, dz), LA_D, P(0, 0, -1), pole=P(0.75, 0.95, 0.85))
    apply_pose(MAN, "L", "power_fist", f)          # a clenched fist raises the vein
# syringe targets (world matrices: X = needle direction)
def syr_pose(center, xdir, up=(0, 0, 1)): return KM(center, xdir, up)
def rolled(Kw, deg):
    X = Kw.to_3x3().col[0].normalized(); R = Matrix.Rotation(math.radians(deg), 3, X)
    M = (R @ Kw.to_3x3()).to_4x4(); M.translation = Kw.translation; return M
ROLLS = {}
def syr_key(f, Kw, tag, pole, pose="pinch"):
    """key the right hand so the syringe (pinched) sits at Kw, choosing the roll about the needle axis that the wrist
    reaches best (cached per tag so a held pose keeps its roll)"""
    if tag not in ROLLS:
        best = None
        for deg in range(0, 360, 30):
            e, a_ = key_prop_hand(MR, "R", f, rolled(Kw, deg), R_PINCH, pose=pose, pole=pole, search=False, tol_deg=999)
            c = a_ + e * 300
            if best is None or c < best[0]: best = (c, deg)
        ROLLS[tag] = best[1]; log("roll", tag, best)
    return key_prop_hand(MR, "R", f, rolled(Kw, ROLLS[tag]), R_PINCH, pose=pose, pole=pole, search=True)
SYR_REST = syr_pose(P(-0.24, 0.30, TT + 0.07), P(-0.3, -0.8, 0.55))
def hand_rest(f):
    """right hand relaxed in front of the hip, the syringe pinched, needle pointing forward and down"""
    HM.key_hand("R", f, P(-0.20, 0.44, 1.02), P(0.15, -1.0, -0.35), P(0.55, 0.0, -0.8), pole=P(-0.65, 0.9, 0.95))
    apply_pose(MAN, "R", "pinch", f)
man_idle(1, B[5] + 8, flex=6.0)       # he stays in the room through the short blood cuts
left_rest(1); left_rest(B[2] + 10)
# hand holds the syringe from frame 1 (pinch): the prop is keyed to the hand pose, then owned by the wrist (Child Of)
hand_rest(1)
fs(1); SYR.matrix_world = W(MAN, "wrist.R") @ R_PINCH
owner_switch(SYR, 2, MAN, "wrist.R", log=log)
fill(1, 0.0); fill(B[1], 0.0)
hand_rest(B[2] - 10)
# the injection: needle to the top of the left forearm (dorsal vein), 20 deg to the skin, toward the elbow
surface_hand_safe(MR, "L", B[2] + 20, P(0.30, 0.30, TT + 0.05), P(-0.3, -1, 0), TT + 0.05, surfs=(), pose="flat_palm", pole=P(0.75, 0.85, 1.0))
left_inject(B[2] + 50); left_inject(B[3] + 20)
fs(B[2] + 50)
DOMB = dom_bones(O["Man.body"], MAN)
def forearm_top(rig, f, side="L", u=0.30):
    """the top of the forearm skin, from the forearm's own vertices only (never the other hand)"""
    fs(f); w_ = Wh(rig, "wrist." + side); e_ = Wh(rig, "lowerarm01." + side)
    p = w_.lerp(e_, u); ax = (e_ - w_).normalized()
    pts = eval_points(O["Man.body"], lambda i: (DOMB.get(i) or "").startswith("lowerarm") and (DOMB.get(i) or "").endswith("." + side))
    near = [q for _, q, n in pts if abs((q - p).dot(ax)) < 0.012]
    top = max(near, key=lambda q: q.z)
    return top, ax
INJ, TOWARD_ELBOW = forearm_top(MAN, B[2] + 50)
log("injection point", tuple(round(x, 3) for x in INJ))
NDIR = (TOWARD_ELBOW * math.cos(math.radians(22)) + P(0, 0, -1) * math.sin(math.radians(22))).normalized()
def syr_at(depth):
    tip = INJ + NDIR * depth
    return KM(tip - NDIR * NEEDLE_TIP.x, NDIR)
syr_key(B[2] + 35, KM(INJ - NDIR * 0.16 + P(0, 0, 0.06), NDIR), "inj", P(-0.75, 0.7, 1.0))
syr_key(B[2] + 70, syr_at(0.004), "inj", P(-0.75, 0.7, 1.0))
syr_key(B[2] + 95, syr_at(0.018), "inj", P(-0.75, 0.7, 1.0))
syr_key(B[3] + 20, syr_at(0.018), "inj", P(-0.75, 0.7, 1.0))
fill(B[2] + 95, 0.30); fill(B[2] + 175, 0.04)
fill(1, 0.30)                   # (the syringe is loaded from the start)
# face: watching the strike, then the arm
blinks(MAN, [60, 150, B[2] + 20, B[2] + 120, B[3] - 40])
for f, tgt in ((1, MEM_TOP + P(0.1, 0, 0.1)), (70, MEM_TOP), (98, P(0.5, -0.2, TT + 0.3)), (B[2] + 15, INJ), (B[3] + 20, INJ)):
    look_at(MR, f, tgt, limit=(60, 40))
for f, sm, br, sq in ((1, 0.4, 0.6, 0.0), (60, 0.8, 0.5, 0.0), (B[2], 0.3, 0.1, 0.0), (B[2] + 90, -0.5, -0.9, 0.8), (B[2] + 120, -0.2, -0.5, 0.4), (B[2] + 170, 0.7, 0.3, 0.0)):
    key_face(MAN, f, smile=sm, brow=br, squint=sq)

# between the short blood cuts (B3 .. B5) he stays with the needle in: a wince, watching his arm, a slow breath, a nod
for f, sm, br, sq in ((B[3] + 10, -0.5, -0.8, 0.7), (B[3] + 60, -0.2, -0.3, 0.3), (B[4] + 10, 0.0, 0.4, 0.0), (B[4] + 90, 0.3, 0.6, 0.0),
                      (B[4] + 170, 0.6, 0.3, 0.0), (B[5] + 5, 0.4, 0.2, 0.0)):
    key_face(MAN, f, smile=sm, brow=br, squint=sq)
for f, tgt in ((B[3] + 40, INJ), (B[4] + 40, INJ + P(0.0, -0.3, 0.25)), (B[4] + 120, INJ), (B[5] + 5, INJ)):
    look_at(MR, f, tgt, limit=(60, 40))
blinks(MAN, [B[3] + 90, B[4] + 60, B[4] + 200])
# ---- the cobra: lunging at frame 1, fangs through the membrane, venom drips, it pulls back and sways (hood open)
CC = P(0.48, -0.10, TT + 0.028)                 # its coil on the table, right front
def cob_tail(): return coil_tail(CC, TT + 0.028, 0.09, 0.22, 1.7, a0=math.pi, cw=-1)
def cob_body(head_pts): return catmull_pts(head_pts, 8) + cob_tail()
COCK = [P(0.08, -0.16, TT + 0.33), P(0.16, -0.16, TT + 0.36), P(0.25, -0.14, TT + 0.32), P(0.30, -0.12, TT + 0.20), P(0.31, -0.11, TT + 0.09), P(0.37, -0.10, TT + 0.035)]
REAR = [P(0.18, -0.20, TT + 0.42), P(0.26, -0.18, TT + 0.43), P(0.33, -0.15, TT + 0.37), P(0.35, -0.12, TT + 0.24), P(0.35, -0.11, TT + 0.11), P(0.39, -0.10, TT + 0.035)]
tip_bite = MEM_TOP + P(-0.050, 0.0, 0.016)
BITE = [tip_bite, tip_bite + P(0.075, 0.0, 0.050), P(-0.10, -0.15, TT + 0.27), P(0.05, -0.15, TT + 0.27), P(0.20, -0.13, TT + 0.17), P(0.30, -0.11, TT + 0.06), P(0.37, -0.10, TT + 0.035)]
REST = [P(0.30, -0.30, TT + 0.035), P(0.38, -0.30, TT + 0.035), P(0.46, -0.28, TT + 0.035), P(0.55, -0.24, TT + 0.035)]
def cobra_A(f):
    if f <= 32:                                  # reared at the lens, hood spread, mouth wide open (held 0.5 s)
        pts = [p + P(0.004 * math.sin(f * 0.35), 0, 0.003 * math.sin(f * 0.5)) * (1 if i < 12 else 0) for i, p in enumerate(cob_body(COCK))]
        jaw = 1.0; hood = 1.0
    elif f <= 40:
        u = ease((f - 32) / 8.0); pts = lerp_pts(cob_body(COCK), cob_body(BITE), u); jaw = 1.0; hood = 1.0
    elif f <= 80:
        pts = cob_body(BITE); jaw = 1.0; hood = 1.0
        pts = [p + P(0, 0, 0.003 * math.sin(f * 0.9)) * (1 if i < 10 else 0) for i, p in enumerate(pts)]
    elif f <= 104:
        u = ease((f - 80) / 24.0); pts = lerp_pts(cob_body(BITE), cob_body(REAR), u); jaw = 1.0 * (1 - u); hood = 1.0
    elif f <= B[2] + 40:
        pts = wiggle(cob_body(REAR), 0.012, f, per=90.0); jaw = 0.0; hood = 1.0
    elif f <= B[2] + 120:
        u = ease((f - B[2] - 40) / 80.0)
        pts = lerp_pts(cob_body(REAR), catmull_pts(REST, 8) + coil_tail(CC + P(0.05, 0, 0), TT + 0.028, 0.09, 0.22, 1.7, a0=math.pi, cw=-1), u)
        jaw = 0.0; hood = 1.0 - u
    else:
        pts = wiggle(catmull_pts(REST, 8) + coil_tail(CC + P(0.05, 0, 0), TT + 0.028, 0.09, 0.22, 1.7, a0=math.pi, cw=-1), 0.006, f, per=120.0)
        jaw = 0.0; hood = 0.0
    key_snake(COB, f, pts, jaw=jaw, hood=hood, tongue=tongue_flick(f, 104) if f > 104 else 0.0)
for f in list(range(1, 110)) + list(range(110, B[8] - 4, 3)) + [B[8] - 4]:
    cobra_A(f)
# venom: drops fall from the fangs into the jar, the pool rises
POOL = O["ROOM_VenomPool"]
for f, v in ((1, 0.15), (42, 0.15), (88, 2.6), (B[3] + 30, 2.6)):
    POOL.scale = (1, 1, v); POOL.keyframe_insert("scale", frame=f)
for k in range(4):
    d = O["ROOM_Drop%d" % k]; f0 = 44 + 11 * k
    st = MEM_TOP + P(0.004 * (k - 1.5), 0.003 * (k % 2), -0.006)
    for f in range(f0 - 1, f0 + 14):
        u = (f - f0) / 13.0
        z = st.z - 0.5 * 9.81 * (max(0, u) * 13 / 60) ** 2
        z = max(z, JAR.z + 0.012)
        d.location = (st.x, st.y, z if u >= 0 else st.z); d.keyframe_insert("location", frame=f)
    vis(d, 1, False); vis(d, f0, True); vis(d, f0 + 13, False)

# ================================================================== SEG B: the blood stream (B3 .. B5): venom, then antibodies
def vpath(t):
    return Vector((VX + t, 0.9 * math.sin(t / 4.0) + 0.25 * math.sin(t / 1.7), 0.5 * math.sin(t / 3.1)))
def vframe(t):
    c = vpath(t); d = (vpath(t + 0.05) - vpath(t - 0.05)).normalized()
    x = d.cross(P(0, 0, 1)).normalized(); z = x.cross(d).normalized(); return c, d, x, z
def vpt(t, a, r):
    c, d, x, z = vframe(t); return c + (x * math.cos(a) + z * math.sin(a)) * r
RBC0 = O["VES_RBC"]; VEN0 = O["VES_Venom"]; AB0 = O["VES_Antibody"]; AB20 = O["VES_AntibodyGold"]; BC = O["VES_BCell"]
VC = bpy.data.collections["VESSEL"]
def inst(src, name):
    o = src.copy(); o.data = src.data; o.name = name; VC.objects.link(o); o.animation_data_clear(); return o
FLOW = 0.55                                   # m/s of the blood (vessel units)
S_B0, S_B1 = B[3] - 10, B[5] + 20
S_E0, S_E1 = B[10] - 10, B[11] + 20
rr = random.Random(21)
NRBC = 70
for i in range(NRBC):
    o = inst(RBC0, "VES_RBC%02d" % i)
    t0 = rr.uniform(-1.0, 26.0); a = rr.uniform(0, 2 * math.pi); r = rr.uniform(0.38, 0.56); sp = FLOW * rr.uniform(0.8, 1.3)
    ax = Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))).normalized(); w = rr.uniform(0.6, 1.6)
    for (fa, fb) in ((S_B0, S_B1), (S_E0, S_E1)):
        for f in list(range(fa, fb, 10)) + [fb]:
            t = t0 + sp * (f - fa) / 60.0 + (12.0 if fa == S_E0 else 0.0)
            o.location = vpt(t, a + 0.15 * math.sin(f / 50.0 + i), r)
            o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Quaternion(ax, w * f / 60.0)
            o.keyframe_insert("location", frame=fb if f > fb else f); o.keyframe_insert("rotation_quaternion", frame=f)
    set_interp(o, 'LINEAR')
RBC0.hide_render = True; RBC0.hide_viewport = True
# venom: a cloud bursts in at the injection (glowing) and spreads with the flow; antibodies catch each molecule
NV_ = 10
VENOMS = []
T_IN = 1.6                                     # where the venom arrives in the tube
for i in range(NV_):
    o = inst(VEN0, "VES_Venom%02d" % i); VENOMS.append(o)
    a = rr.uniform(0, 2 * math.pi); r = rr.uniform(0.05, 0.40); dt = rr.uniform(0.3, 2.6); sp = FLOW * rr.uniform(0.85, 1.1)
    o["a"] = a; o["r"] = r; o["dt"] = dt; o["sp"] = sp
VEN0.hide_render = True; VEN0.hide_viewport = True
def ven_pos(o, f):
    fa = S_B0 + 6
    u = min(1.0, max(0.0, (f - fa) / 40.0))
    t = T_IN + o["dt"] * ease(u) + o["sp"] * max(0, f - fa) / 60.0 * 0.6
    return vpt(t, o["a"] + 0.2 * math.sin(f / 37.0), o["r"] * ease(u))
CATCH = {}
for i, o in enumerate(VENOMS):
    CATCH[o.name] = B[4] - 20 + 20 * i
for o in VENOMS:
    for f in list(range(S_B0, S_B1, 4)) + [S_B1]:
        o.location = ven_pos(o, f); o.keyframe_insert("location", frame=f)
        o.rotation_euler = (f * 0.03, f * 0.02, f * 0.025); o.keyframe_insert("rotation_euler", frame=f)
        sc_ = ease((f - S_B0 - 4) / 14.0) if f < S_B0 + 20 else 1.0
        o.scale = (sc_, sc_, sc_); o.keyframe_insert("scale", frame=f)
    set_interp(o, 'LINEAR')
# the antibody-making cell on the wall, ahead; it sheds antibodies that home in on each venom molecule
fs(B[4])
BC_T = 5.2
BC.location = vpt(BC_T, math.radians(200), 0.42); BC.keyframe_insert("location", frame=S_B0)
for f in range(S_B0, S_B1 + 1, 30):
    s_ = 1.0 + 0.04 * math.sin(f / 9.0); BC.scale = (s_, s_ * 0.97, s_); BC.keyframe_insert("scale", frame=f)
ABS = []
for i in range(36):
    o = inst(AB0, "VES_AB%02d" % i); ABS.append(o)
AB0.hide_render = True; AB0.hide_viewport = True
for i, o in enumerate(ABS):
    tgt = VENOMS[i % NV_]; f_rel = B[4] - 110 + 5 * i
    f_hit = CATCH[tgt.name] + (i // NV_) * 6
    start = BC.location.copy()
    ang = 2 * math.pi * i / 7.0
    o.rotation_mode = 'QUATERNION'
    vis(o, 1, False); vis(o, f_rel, True); vis(o, S_B1, False)
    for f in list(range(f_rel, S_B1, 3)) + [S_B1]:
        if f < f_hit:
            u = ease((f - f_rel) / max(1, f_hit - f_rel))
            vp = ven_pos(tgt, f)
            mid = start.lerp(vp, 0.5) + P(0.25 * math.cos(ang), 0.25 * math.sin(ang), 0.2 * math.sin(ang * 2))
            p = (start * (1 - u) ** 2 + mid * 2 * u * (1 - u) + vp * u * u)
            sc_ = min(1.0, (f - f_rel) / 10.0)
        else:
            vp = ven_pos(tgt, f)
            k = i // NV_
            off = Vector((math.cos(k * 2.1 + i), math.sin(k * 2.1 + i), math.cos(k * 1.3))).normalized() * 0.085
            p = vp + off; sc_ = 1.0
        o.location = p; o.keyframe_insert("location", frame=f)
        dirv = (ven_pos(tgt, f) - p)
        q = dirv.to_track_quat('-Z', 'Y') if dirv.length > 1e-5 else Quaternion()
        o.rotation_quaternion = q; o.keyframe_insert("rotation_quaternion", frame=f)
        o.scale = (sc_, sc_, sc_); o.keyframe_insert("scale", frame=f)
    set_interp(o, 'LINEAR')
# a caught molecule loses its glow (neutralised)
for o in VENOMS:
    m = o.data.materials[0]
mv = VEN0.data.materials[0]
VEN0.data.materials.clear()
for i, o in enumerate(VENOMS):
    mi = mv.copy(); mi.name = "M_VenomMol%02d" % i
    o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(mi)
    p_ = mi.node_tree.nodes["Principled BSDF"]
    fh = CATCH[o.name]
    for f, e, c in ((1, 2.5, (0.70, 0.95, 0.05)), (fh, 2.5, (0.70, 0.95, 0.05)), (fh + 40, 0.0, (0.25, 0.28, 0.25))):
        p_.inputs["Emission Strength"].default_value = e; p_.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
        p_.inputs["Base Color"].default_value = (*c, 1); p_.inputs["Base Color"].keyframe_insert("default_value", frame=f)

# ================================================================== SEG C: the 20 years (B5 .. B8) in the snake room
M0 = B[5] + 10
VB = P(-0.30, 0.20, TT)                          # the venom bottle he draws from
bpy.ops.mesh.primitive_cylinder_add(radius=0.028, depth=0.07, location=VB + P(0, 0, 0.035), vertices=32)
vb = bpy.context.active_object; vb.name = "ROOM_VenomBottle"; vb.data.materials.append(bpy.data.materials["M_Glass"]); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=0.05, location=VB + P(0, 0, 0.027), vertices=32)
vl = bpy.context.active_object; vl.name = "ROOM_VenomBottleLiquid"; vl.data.materials.append(bpy.data.materials["M_Venom"]); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cylinder_add(radius=0.016, depth=0.012, location=VB + P(0, 0, 0.076), vertices=24)
vc = bpy.context.active_object; vc.name = "ROOM_VenomBottleCap"; vc.data.materials.append(bpy.data.materials["M_Red"]); bpy.ops.object.shade_smooth()
for o in (vb, vl, vc): to_col(o, bpy.data.collections["PROPS"])
VB_TOP = VB + P(0, 0, 0.082)
DRAW = KM(VB_TOP + P(0, 0, -0.008) + P(0, 0, NEEDLE_TIP.x), P(0, 0, -1), P(0, 1, 0))      # the needle through the cap's septum     # needle straight down into the cap
LIFT = KM(VB_TOP + P(0.02, 0.06, 0.20), P(0.2, -0.5, -0.8), P(0, 1, 0))
# montage starts with the needle in the arm (matching the exit from the blood stream)
CYC = []
cy0 = M0
syr_key(M0, syr_at(0.018), "inj", P(-0.75, 0.7, 1.0))
fill(M0, 0.25); fill(M0 + 40, 0.04)
syr_key(M0 + 45, syr_at(-0.03), "inj", P(-0.75, 0.7, 1.0))
f = M0 + 70
doses = [0.45, 0.70, 0.95]
CL = min(235, (B[8] - 60 - f) // 3)           # one draw + inject cycle, fitted to the beat window
def cf(u): return int(round(u * CL / 235.0))
for k, dose in enumerate(doses):
    syr_key(f, LIFT, "lift", P(-0.8, 0.6, 1.0))
    syr_key(f + cf(25), DRAW, "draw", P(-0.8, 0.6, 1.0))
    fill(f + cf(25), 0.04); fill(f + cf(65), dose)
    syr_key(f + cf(70), DRAW, "draw", P(-0.8, 0.6, 1.0))
    syr_key(f + cf(95), LIFT, "lift", P(-0.8, 0.6, 1.0))
    syr_key(f + cf(115), KM(INJ - NDIR * 0.16 + P(0, 0, 0.06), NDIR), "inj", P(-0.75, 0.7, 1.0))
    syr_key(f + cf(130), syr_at(0.004), "inj", P(-0.75, 0.7, 1.0))
    syr_key(f + cf(145), syr_at(0.018), "inj", P(-0.75, 0.7, 1.0))
    fill(f + cf(145), dose); fill(f + cf(195), 0.04)
    syr_key(f + cf(200), syr_at(0.018), "inj", P(-0.75, 0.7, 1.0))
    syr_key(f + cf(220), syr_at(-0.03), "inj", P(-0.75, 0.7, 1.0))
    CYC.append(f); f += CL
C_END = f
hand_rest(C_END)
hand_rest(B[8] - 5)
left_inject(M0); left_inject(B[8] - 5)
man_idle(M0, B[8] - 5, flex=7.0)
for f_, tgt in ((M0, INJ), (M0 + 60, P(-0.4, -2.0, 1.5))):
    look_at(MR, f_, tgt, limit=(60, 40))
for k, c0 in enumerate(CYC):
    look_at(MR, c0 + cf(10), VB_TOP, limit=(60, 45)); look_at(MR, c0 + cf(120), INJ, limit=(60, 45)); look_at(MR, c0 + cf(205), P(-0.3, -2.0, 1.55), limit=(60, 40))
    key_face(MAN, c0 + cf(140), smile=-0.3 + 0.25 * k, brow=-0.7 + 0.3 * k, squint=0.7 - 0.25 * k); key_face(MAN, c0 + cf(210), smile=0.7 + 0.1 * k, brow=0.4)
look_at(MR, B[8] - 5, P(-0.3, -2.0, 1.55), limit=(60, 40))
blinks(MAN, [M0 + 30, M0 + 150, M0 + 290, M0 + 420, M0 + 560, M0 + 700])
# the counter rolls from 1 to 700 (hundreds, tens, units drums), the calendar sheds its pages, the window cycles day/night
N0, N1 = B[6] + 5, CYC[2] + cf(200)
def count(f):
    if f <= N0: return 1.0
    if f >= N1: return 700.0
    u = (f - N0) / (N1 - N0); return 1.0 + 699.0 * (u ** 1.3)
DIG = [[O["ROOM_Dig%d_%d" % (k, v)] for v in range(10)] for k in range(3)]
def digits(n):
    n = int(round(n)); return (n // 100 % 10, n // 10 % 10, n % 10)
cur = None
for f in [1] + list(range(N0, N1 + 1)):
    d = digits(count(f))
    for k in range(3):
        if cur is None or cur[k] != d[k]:
            for v in range(10):
                if cur is None or v in (d[k], cur[k]):
                    vis(DIG[k][v], f, v == d[k])
    cur = d
PG = [O[n] for n in sc["PAGES"]]
for k, pg in enumerate(reversed(PG[1:])):
    f0 = B[6] + 10 + k * 22
    for f_, rx, dy, dz in ((f0, 90, 0, 0), (f0 + 8, 120, -0.05, 0.02), (f0 + 20, 200, -0.30, 0.35)):
        pg.rotation_euler = (math.radians(rx), 0, math.radians(15 * (f_ - f0) / 20.0)); pg.keyframe_insert("rotation_euler", frame=f_)
        pg.location.y += 0; base = Vector(pg.location)
    vis(pg, 1, True); vis(pg, f0 + 21, False)
    loc0 = pg.location.copy()
    for f_, dy, dz in ((f0, 0, 0), (f0 + 8, -0.06, -0.05), (f0 + 20, -0.30, -1.10)):
        pg.location = loc0 + P(0.04 * (f_ - f0) / 20.0, dy, dz); pg.keyframe_insert("location", frame=f_)
SKY = bpy.data.materials["M_Sky"].node_tree.nodes["Emission"]
WIN = O["ROOM_Window"].data
for f_ in list(range(1, B[6], 60)) + list(range(B[6], B[7] + 60, 6)) + [B[8], END]:
    if B[6] <= f_ <= B[7] + 50:
        u = (f_ - B[6]) / 70.0
        day = 0.5 + 0.5 * math.cos(2 * math.pi * u)
    else:
        day = 1.0
    SKY.inputs["Strength"].default_value = 0.15 + 2.4 * day; SKY.inputs["Strength"].keyframe_insert("default_value", frame=f_)
    SKY.inputs["Color"].default_value = (0.45 * day + 0.05, 0.75 * day + 0.08, 1.0 * day + 0.35 * (1 - day), 1); SKY.inputs["Color"].keyframe_insert("default_value", frame=f_)
    WIN.energy = 40 + 340 * day; WIN.keyframe_insert("energy", frame=f_)
# the hair greys and the face ages over the 20 years
AG0, AG1 = B[6], B[7] + 60
for m_ in bpy.data.materials:
    nd = m_.node_tree.nodes.get("AGE_MIX") if m_.use_nodes else None
    if nd:
        tex = [n_ for n_ in m_.node_tree.nodes if n_.type == 'TEX_IMAGE']
        src = tex[0].outputs["Color"] if tex else None
        if src is not None:
            hs = m_.node_tree.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.0; hs.inputs["Value"].default_value = 2.3
            m_.node_tree.links.new(src, hs.inputs["Color"]); m_.node_tree.links.new(hs.outputs["Color"], nd.inputs['B'])
        for f_, v in ((1, 0.0), (AG0, 0.0), (AG1, 0.85), (END, 0.85)):
            nd.inputs["Factor"].default_value = v; nd.inputs["Factor"].keyframe_insert("default_value", frame=f_)
MB = O["Man.body"]
OLD = bpy.data.images.load("/root/.config/blender/5.2/extensions/.user/user_default/mpfb/data/skins/old_caucasian_male/old_lightskinned_male_diffuse.png")
OLD.name = "old_lightskinned_male_diffuse"
gnode = [n for n in MB.data.materials[0].node_tree.nodes if n.type == 'GROUP'][0]; gt = gnode.node_tree
dt = gt.nodes["DiffuseTexture"]
ot = gt.nodes.new("ShaderNodeTexImage"); ot.image = OLD; ot.name = "OldTexture"
if dt.inputs["Vector"].is_linked: gt.links.new(dt.inputs["Vector"].links[0].from_socket, ot.inputs["Vector"])
mx = gt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.name = "AGE_SKIN"
outs = list(dt.outputs["Color"].links)
gt.links.new(dt.outputs["Color"], mx.inputs["A"]); gt.links.new(ot.outputs["Color"], mx.inputs["B"])
for lk in outs: gt.links.new(mx.outputs["Result"], lk.to_socket)
for f_, v in ((1, 0.0), (AG0, 0.0), (AG1, 0.9), (END, 0.9)):
    mx.inputs["Factor"].default_value = v; mx.inputs["Factor"].keyframe_insert("default_value", frame=f_)
me = MB.data
if not me.shape_keys: MB.shape_key_add(name="Basis")
sag = MB.shape_key_add(name="age_sag")
eyeL = MR.BN["eye.L"].head_local; ez = eyeL.z; fy = eyeL.y
for i, v in enumerate(me.vertices):
    co = v.co; dx = abs(co.x)
    if co.y > fy + 0.06 or co.y < fy - 0.05: continue
    if ez - 0.135 < co.z < ez - 0.045 and 0.025 < dx < 0.075:
        w = min(1.0, (dx - 0.025) / 0.03) * math.sin(math.pi * (co.z - (ez - 0.135)) / 0.09)
        sag.data[i].co = co + Vector((0, 0.002 * w, -0.008 * w))
    elif ez - 0.032 < co.z < ez - 0.012 and 0.012 < dx < 0.048:
        w = math.sin(math.pi * (co.z - (ez - 0.032)) / 0.02) * math.sin(math.pi * (dx - 0.012) / 0.036)
        sag.data[i].co = co + Vector((0, -0.0026 * w, -0.0014 * w))
for f_, v in ((1, 0.0), (AG0, 0.0), (AG1, 1.0), (END, 1.0)):
    sag.value = v; sag.keyframe_insert("value", frame=f_)
for c_ in MAN.children:
    if c_.type == 'MESH' and "eyebrow" in c_.name.lower():
        for m_ in c_.data.materials:
            p_ = m_.node_tree.nodes.get("Principled BSDF")
            src_ = p_.inputs["Base Color"].links[0].from_socket if p_ and p_.inputs["Base Color"].is_linked else None
            if src_ is None: continue
            hs = m_.node_tree.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.0; hs.inputs["Value"].default_value = 3.0
            mxb = m_.node_tree.nodes.new("ShaderNodeMix"); mxb.data_type = 'RGBA'
            m_.node_tree.links.new(src_, hs.inputs["Color"]); m_.node_tree.links.new(src_, mxb.inputs["A"]); m_.node_tree.links.new(hs.outputs["Color"], mxb.inputs["B"])
            m_.node_tree.links.new(mxb.outputs["Result"], p_.inputs["Base Color"])
            for f_, v in ((1, 0.0), (AG0, 0.0), (AG1, 0.8), (END, 0.8)):
                mxb.inputs["Factor"].default_value = v; mxb.inputs["Factor"].keyframe_insert("default_value", frame=f_)
# the syringe leaves with him (hidden while the camera is outside / in the lab)
vis(SYR, 1, True); vis(SYRF, 1, True); vis(SYRP, 1, True)
for o in (SYR, SYRF, SYRP):
    vis(o, B[8] - 2, False)

# ================================================================== SEG D: 200 bites, outdoors (B8 .. B10)
CRATE = Vector(sc["CRATE"]); SEAT_TOP = 0.44 + 0.03
D0 = B[8] - 2
SPOS = P(CRATE.x, CRATE.y + 0.02, 0.0)
FEET = {"L": P(CRATE.x + 0.16, CRATE.y - 0.40, 0.0), "R": P(CRATE.x - 0.16, CRATE.y - 0.40, 0.0)}
def sit_man(f, flex=12.0):
    seat_root(HM, MR, f, (SPOS.x, SPOS.y, SEAT_TOP + 0.035 + (HM.root_head.z - 0.937) * 0), 0.0, flex=flex)
    pts = {s: FEET[s] + P(0, 0, MR.BN["foot." + s].head_local.z) for s in "LR"}
    plant_feet(MR, f, pts, 0.0, pole_fwd=0.8)
# seat snap on the jeans
SEATZ = seat_snap(HM, MR, D0, (SPOS.x, SPOS.y, 0.50), 0.0, O["Man.clothes"], SEAT_TOP, (SPOS.x, SPOS.y), r=0.14, flex=10.0)
def sit(f, flex=10.0):
    seat_root(HM, MR, f, (SPOS.x, SPOS.y, SEATZ), 0.0, flex=flex)
    pts = {s: FEET[s] + P(0, 0, MR.BN["foot." + s].head_local.z) for s in "LR"}
    plant_feet(MR, f, pts, 0.0, pole_fwd=0.8)
for f_ in range(D0, (B[11] - 5) + 2, 15):
    sit(f_, flex=10.0 + 1.0 * math.sin(f_ / 30.0))
# left forearm held out forward (palm down), right hand on the right thigh
KNEE_L = P(CRATE.x + 0.15, CRATE.y - 0.44, SEATZ + 0.025)
ARM_W = KNEE_L + P(0, 0, 0.10)
def arm_out(f, dz=0.0, dx=0.0):
    """left forearm resting along the thigh, the hand over the knee (palm down, elbow bent): the snakes strike it there"""
    surface_hand(MR, "L", f, KNEE_L + P(dx, 0, dz), P(-0.05, -1, -0.25), pose="relaxed", pole=P(CRATE.x + 0.75, CRATE.y + 0.35, 0.95))
def thigh_rest(f):
    # the right hand rests flat on the crate top at his right side (well clear of his lap)
    surface_hand(MR, "R", f, P(CRATE.x - 0.21, CRATE.y - 0.04, 0.472), P(-0.25, -1, 0), pose="relaxed", pole=P(CRATE.x - 0.75, CRATE.y + 0.3, 0.9))
# bites (director's last-pass staging): the mamba and the cobra are a fast montage -- the camera tilts down onto their
# patterned bodies sliding across the sand in front of his feet (heads always beyond the frame's side edges), then up
# to him: two dots each, a wince, a grin. The rattlesnake gets the full beat: its body slides past, it coils by his
# foot (out of frame), and a visible blurred dart (5 frames) hits the forearm; two dots; a long wince, then a grin.
YT0 = D0                                    # 1: down from the sky to him on the crate (level at YLEV)
YLEV = D0 + 28
YK2 = YLEV + 36                             # 2: tilted down onto the two bodies (hold)
YK2b = YK2 + 22
YK3 = YK2b + 40                             # 3: up over the forearm (his face above): the montage dots
BITES = [("mamba", YK3 + 6), ("cobra", YK3 + 28)]
YK3b = BITES[1][1] + 36
YK4 = YK3b + 30                             # 4: down onto the rattlesnake's body
YK4b = YK4 + 12
YK5 = YK4b + 32                             # 5: up over the forearm for the strike
FB_R = max(YK5 + 10, B[10] - 62)
BITES.append(("rattle", FB_R))
log("yard keys", dict(YT0=YT0, YLEV=YLEV, YK2=YK2, YK2b=YK2b, YK3=YK3, YK3b=YK3b, YK4=YK4, YK4b=YK4b, YK5=YK5, bites=BITES, TD=B[10]))
for f_ in (D0, B[10] + 30, (B[11] - 5)):
    arm_out(f_)
SHRUG = FB_R + 48
# right hand on his right hip (never in his lap)
def hip_rest(f):
    # hand on the front of the hip, elbow out to the side: the arm reads from the front and from his left
    surface_hand(MR, "R", f, P(CRATE.x - 0.17, CRATE.y - 0.08, SEATZ + 0.15), P(0.05, -0.6, -1), pose="relaxed",
                 pole=P(CRATE.x - 0.85, CRATE.y - 0.05, 1.0), normal=(0.8, -0.5, -0.1))
for f_ in (D0, B[10] + 30, (B[11] - 5)):
    hip_rest(f_)
for f_, u in ((SHRUG, 0.0), (SHRUG + 12, 1.0), (SHRUG + 30, 1.0), (SHRUG + 44, 0.0)):
    for s_ in "LR":
        MR.key_rot("clavicle." + s_, f_, [("Z", (12 if s_ == "L" else -12) * u)]) if "clavicle." + s_ in MR.PB else None
key_face(MAN, D0, smile=0.4, brow=0.2)
fbm, fbc = BITES[0][1], BITES[1][1]
for f_, sm, br, sq, jw in ((fbm - 6, 0.35, 0.1, 0.0, 0.0), (fbm + 2, -0.6, -0.9, 0.9, 0.15), (fbm + 16, -0.2, -0.4, 0.4, 0.0),
                           (fbc + 2, -0.6, -0.9, 0.9, 0.15), (fbc + 14, -0.5, -0.8, 0.7, 0.08), (fbc + 32, -0.4, -0.7, 0.6, 0.05), (fbc + 48, 0.9, 0.6, 0.0, 0.0),
                           (FB_R - 8, 0.4, 0.2, 0.0, 0.0), (FB_R + 2, -0.7, -1.0, 1.0, 0.18), (FB_R + 30, -0.5, -0.8, 0.8, 0.10),
                           (FB_R + 46, 1.0, 0.7, 0.0, 0.0)):
    key_face(MAN, f_, smile=sm, brow=br, squint=sq, jaw=jw)
key_face(MAN, B[10] + 30, smile=0.9, brow=0.4); key_face(MAN, B[10] + 70, smile=0.5, brow=0.8); key_face(MAN, B[10] + 120, smile=1.0, brow=0.5); key_face(MAN, (B[11] - 5), smile=0.9, brow=0.4)
look_at(MR, B[10] + 40, ARM_W + P(0.0, -0.4, -0.2), limit=(60, 45)); look_at(MR, B[10] + 120, P(CRATE.x + 0.3, CRATE.y - 2.5, 1.1), limit=(60, 45)); look_at(MR, (B[11] - 5), P(CRATE.x + 0.3, CRATE.y - 2.5, 1.1), limit=(60, 45))
blinks(MAN, [D0 + 20, YK3 + 2, FB_R + 60])
look_at(MR, D0, ARM_W + P(0.3, -0.8, 0.0), limit=(60, 45))
for nm, fb in BITES:
    look_at(MR, fb - 6, ARM_W + P(0.0, -0.5, -0.3), limit=(60, 45))
    look_at(MR, fb + 18, P(CRATE.x + 0.2, CRATE.y - 2.5, 1.0), limit=(60, 45))
fs(BITES[0][1])
def bite_point(f, u, side=0.0):
    fs(f); w_ = Wh(MAN, "wrist.L"); e_ = Wh(MAN, "lowerarm01.L")
    return w_.lerp(e_, u) + P(side, 0, 0.035)
BP = {}
BP["mamba"] = bite_point(BITES[0][1], 0.40, 0.02)
BP["cobra"] = bite_point(BITES[1][1], 0.25, 0.0)
BP["rattle"] = bite_point(BITES[2][1], 0.55, -0.02)
CX, CY = CRATE.x, CRATE.y
UP = P(0, 0, 1)
YG = []
def yard_shapes(bite, G, rise, R, coil_r=(0.07, 0.17), turns=1.6, cw=1):
    G = Vector((G[0], G[1], R)); d = (bite - G); d.z = 0; d.normalize(); sd = Vector((-d.y, d.x, 0)); YG.append((G.copy(), d.copy(), sd.copy()))
    ground = [G - d * 0.10 + sd * 0.06, G - d * 0.24 - sd * 0.07, G - d * 0.38 + sd * 0.06, G - d * 0.50 - sd * 0.02]
    for p_ in ground: p_.z = R
    tail = coil_tail(G - d * 0.62, R, coil_r[0], coil_r[1], turns, a0=math.atan2(d.y, d.x), cw=cw)
    cock = [G + d * 0.07 + UP * rise, G - d * 0.03 + UP * (rise + 0.01), G + sd * 0.035 + UP * rise * 0.62,
            G - d * 0.035 + UP * rise * 0.28, G + UP * 0.0]
    tip = bite + UP * 0.010
    back = (-d + UP * 0.55).normalized()
    strike = [tip, tip + back * 0.10, tip.lerp(G + UP * 0.12, 0.40) + sd * 0.12 + UP * 0.03, tip.lerp(G + UP * 0.05, 0.72) - sd * 0.10, G - d * 0.02 + UP * 0.03, G + UP * 0.0]
    for q in (cock, strike):
        q[-1].z = R
    base = catmull_pts(cock + ground, 8) + tail
    stk = catmull_pts(strike + ground, 8) + tail
    return (lambda f: base), (lambda f: stk)
def polyline(c, R):
    q = catmull_pts([Vector((p_.x, p_.y, R)) for p_ in c], 14)
    cum = [0.0]
    for a_, b_ in zip(q, q[1:]): cum.append(cum[-1] + (b_ - a_).length)
    return q, cum
def along(q, cum, s_):
    s_ = max(0.0, min(cum[-1], s_)); k = 0
    while k < len(q) - 2 and cum[k + 1] < s_: k += 1
    u = (s_ - cum[k]) / max(1e-9, cum[k + 1] - cum[k]); return q[k].lerp(q[k + 1], u)
def body_on(q, cum, h, L, f_, amp=0.03):
    n = 90; pts = [along(q, cum, h - L * i / n) for i in range(n + 1)]
    return wiggle(pts, amp, f_, per=34.0, keep_head=3, waves=2.6)
GL = {}
# lanes across the sand in front of his feet (x across the camera, heads always far to the side)
LANE = {"mamba": CY - 0.80, "cobra": CY - 1.05, "rattle": CY - 0.88}
def lane_snake(S, nm, x0, x1, fa, fb_, R, f0, f1, show0, hide1=None):
    """the head runs from x0 to x1 along the lane between fa and fb_ (eased), the body trailing; shown at show0"""
    L = S["rig"]["L"]; y = LANE[nm]; sgn = 1 if x1 > x0 else -1
    c = [P(x0 - sgn * (L + 0.6), y + 0.05, 0), P(x0 - sgn * L * 0.5, y - 0.04, 0), P(x0, y + 0.03, 0), P((x0 + x1) / 2, y - 0.03, 0), P(x1, y + 0.02, 0), P(x1 + sgn * 0.4, y, 0)]
    q, cum = polyline(c, R)
    # arc positions of x0 and x1 on the polyline
    def arc_at_x(x):
        best = min(range(len(q)), key=lambda i: abs(q[i].x - x)); return cum[best]
    a0, a1 = arc_at_x(x0), arc_at_x(x1)
    sh = lambda f: a0 + (a1 - a0) * smoothstep((f - fa) / max(1, fb_ - fa))
    GL[nm] = (q, cum, sh, L)
    for f_ in range(f0, f1 + 1):
        key_snake(S, f_, body_on(q, cum, sh(f_), L, f_), jaw=0.0, tongue=tongue_flick(f_, f0, every=36))
    if S is COB:                                   # the cobra is also the room's: hidden only in the yard until the tilt
        rig_vis(S["rig"], 1, True); rig_vis(S["rig"], D0, False)
    else:
        rig_vis(S["rig"], 1, False)
    rig_vis(S["rig"], show0, True)
    if hide1: rig_vis(S["rig"], hide1, False)
# mamba (right to left, nearer lane) and cobra (left to right, farther lane): revealed by the tilt, gone before YK3
lane_snake(MAM, "mamba", CX - 0.62, CX - 2.30, YLEV, YK3, 0.024, D0, YK3 + 2, YLEV, YK3 + 1)
lane_snake(COB, "cobra", CX + 0.62, CX + 2.30, YLEV, YK3, 0.030, D0, YK3 + 2, YLEV, YK3 + 1)
for S_ in (MAM, COB):
    for f_ in (YK3 + 2, B[10] + 30):
        key_snake(S_, f_, [P(CX + 8, CY - 8, 0.03) + P(0.02 * i, 0, 0) for i in range(91)])
# the rattlesnake: slides along its lane left to right (head past the frame edge before the tilt), coils by his foot
RAT_BASE, RAT_STR = yard_shapes(BP["rattle"], (BP["rattle"].x + 0.62, BP["rattle"].y - 0.62), 0.20, 0.036, coil_r=(0.07, 0.16), turns=2.0)
GR, dR, sdR = YG[-1]
def rattle_all():
    S = RAT; L = S["rig"]["L"]; y = LANE["rattle"]; xg = GR.x
    c = [P(CX - 2.6, y + 0.04, 0), P(CX - 1.6, y - 0.03, 0), P(CX - 0.6, y + 0.03, 0), P(CX + 0.2, y - 0.02, 0), P(xg + 0.15, y + 0.02, 0), P(xg + 0.25, GR.y - 0.10, 0), GR]
    q, cum = polyline(c, 0.036)
    fa, fbb = YK3 - 10, YK5 - 6
    sh = lambda f: (cum[-1] - L * 0.15 - 2.4) + 2.4 * smoothstep((f - fa) / max(1, fbb - fa))
    GL["rattle"] = (q, cum, sh, L)
    fbr = FB_R
    for f_ in range(D0, B[10] + 31):
        jaw = 0.0
        if f_ <= fbb:
            pts = body_on(q, cum, sh(f_), L, f_)
        elif f_ < fbr - 5:
            u = ease((f_ - fbb) / max(1, fbr - 5 - fbb)); pts = lerp_pts(body_on(q, cum, sh(fbb), L, fbb), RAT_BASE(f_), u)
        elif f_ < fbr:                                   # the dart: 5 frames in (linear, so every frame shows it)
            u = (f_ - fbr + 5) / 5.0; pts = lerp_pts(RAT_BASE(f_), RAT_STR(f_), 0.45 + 0.55 * u); jaw = 0.8 * u
        elif f_ <= fbr + 3:
            pts = RAT_STR(f_); jaw = 0.8
        elif f_ < fbr + 8:
            u = (f_ - fbr - 3) / 4.0; pts = lerp_pts(RAT_STR(f_), RAT_BASE(f_), min(1.0, u)); jaw = 0.8 * (1 - min(1.0, u))
        else:
            pts = wiggle(RAT_BASE(f_), 0.008, f_, per=60.0)
        pts = list(pts); n_ = len(pts)
        for i in range(n_ - 8, n_):
            pts[i] = pts[i] + P(0.008 * math.sin(f_ * 2.6), 0.0, 0.0)
        key_snake(S, f_, pts, jaw=jaw, tongue=tongue_flick(f_, D0, every=40))
    rig_vis(S["rig"], 1, False); rig_vis(S["rig"], YK3 + 1, True)
rattle_all()
# two puncture dots on the forearm skin at each bite (no blood), large enough to read in the medium shot
M_DOT = bpy.data.materials.new("M_Puncture"); M_DOT.use_nodes = True
M_DOT.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.30, 0.01, 0.02, 1)
DOMB2 = dom_bones(O["Man.body"], MAN)
for nm, fb in BITES:
    fs(fb + 1)
    pts_ = eval_points(O["Man.body"], lambda i: (DOMB2.get(i) or "").startswith("lowerarm") and (DOMB2.get(i) or "").endswith(".L"))
    ax = (Wh(MAN, "lowerarm01.L") - Wh(MAN, "wrist.L")).normalized()
    c_ = BP[nm] - P(0, 0, 0.035); vdir = P(0.24, -0.70, 0.20).normalized()        # toward the bite camera
    band = [t_ for t_ in pts_ if abs((t_[1] - c_).dot(ax)) < 0.012] or pts_
    near = max(band, key=lambda t_: t_[2].dot(vdir))                              # the skin facing the camera
    for k, off in enumerate((-0.011, 0.011)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0055, segments=10, ring_count=6, location=near[1] + near[2] * 0.0008 + ax * off)
        dt_ = bpy.context.active_object; dt_.name = "OUT_Puncture_%s%d" % (nm, k); dt_.data.materials.append(M_DOT); dt_.scale = (1, 1, 0.35)
        dt_.rotation_euler = near[2].to_track_quat('Z', 'Y').to_euler(); to_col(dt_, bpy.data.collections["OUT"])
        vis(dt_, 1, False); vis(dt_, fb + 1, True); vis(dt_, (B[11] - 5) + 2, False)
# the rattlesnake and the mamba wait off the yard until then (their first keys are already in the yard: they are only
# ever seen there); the mamba is not in the room
log("cycle len", CL, "C_END", C_END)
log("bites", {k: tuple(round(x, 3) for x in v) for k, v in BP.items()})

# ================================================================== SEG E: his unusual blood (B10 .. B11): golden antibodies
GOLD = []
for i in range(60):
    o = inst(AB20, "VES_ABG%02d" % i); GOLD.append(o)
AB20.hide_render = True; AB20.hide_viewport = True
for i, o in enumerate(GOLD):
    t0 = 14.0 + rr.uniform(-1.0, 9.0); a = rr.uniform(0, 2 * math.pi); r = rr.uniform(0.22, 0.55); sp = FLOW * rr.uniform(0.7, 1.2)
    ax = Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))).normalized()
    o.rotation_mode = 'QUATERNION'
    vis(o, 1, False); vis(o, S_E0, True); vis(o, S_E1, False)
    for f_ in list(range(S_E0, S_E1, 6)) + [S_E1]:
        t = t0 + sp * (f_ - S_E0) / 60.0
        o.location = vpt(t, a + 0.4 * math.sin(f_ / 40.0 + i), r); o.keyframe_insert("location", frame=f_)
        o.rotation_quaternion = Quaternion(ax, 1.5 * f_ / 60.0 + i); o.keyframe_insert("rotation_quaternion", frame=f_)
    set_interp(o, 'LINEAR')

# ================================================================== SEG F: the lab (B11 .. END)
BENCH_Y, BT = sc["BENCH_Y"], sc["BT"]
MIC = Vector(sc["MIC"])
F0 = B[11] - 5
LSC = (B[12] - 60 - F0) / 270.0          # the lab beat, fitted to the VO window (was 270 frames)
def FF(x): return F0 + int(round(x * LSC))
HV0 = Vector(sc["HISVIAL"]) + P(0, 0, 0.05)
RPOS_M = P(HV0.x + 0.05, BENCH_Y + 0.55, 0.0)               # behind the bench at the vial rack, turned 3/4 to the camera
RYAW = -18.0
idle_stand(HR, RR, F0, B[12] - 60, RPOS_M, RYAW, flex=4.0, step=12, sway=0.004, seed=1)
for f_, fl in ((F0, 4.0), (FF(50), 12.0), (FF(160), 12.0), (FF(200), 5.0), (B[12] - 60, 4.0)):
    stand(HR, RR, f_, RPOS_M, RYAW, flex=fl)
for f_ in (F0, FF(50), FF(160), FF(200), B[12] - 60):
    surface_hand_safe(RR, "L", f_, P(HV0.x + 0.26, BENCH_Y + 0.26, BT), P(0.2, -1, 0), BT, surfs=(O["LAB_Bench"],), pose="flat_palm", pole=P(HV0.x + 0.75, BENCH_Y + 0.9, 0.9))
for f_ in (F0, FF(40), B[12] - 60):
    surface_hand_safe(RR, "R", f_, P(HV0.x - 0.20, BENCH_Y + 0.26, BT), P(-0.2, -1, 0), BT, surfs=(O["LAB_Bench"],), pose="flat_palm", pole=P(HV0.x - 0.7, BENCH_Y + 0.9, 0.9))
surface_hand_safe(RR, "R", FF(52), P(HV0.x - 0.20, BENCH_Y + 0.26, BT + 0.06), P(-0.2, -1, 0), BT + 0.06, surfs=(), pose="flat_palm", pole=P(HV0.x - 0.7, BENCH_Y + 0.9, 0.9))
# she points at his glowing vial (no contact: the fingertip stops 6 cm short), holds, and lowers the hand
for f_ in (FF(70), FF(150)):
    HR.key_hand("R", f_, HV0 + P(-0.04, 0.17, 0.10), (HV0 - (HV0 + P(-0.04, 0.17, 0.10))).normalized(), P(0, 0, -1), pole=P(HV0.x - 0.6, BENCH_Y + 0.9, 1.0))
    apply_pose(RES, "R", "point", f_)
surface_hand_safe(RR, "R", FF(176), P(HV0.x - 0.20, BENCH_Y + 0.26, BT + 0.05), P(-0.2, -1, 0), BT + 0.05, surfs=(), pose="flat_palm", pole=P(HV0.x - 0.7, BENCH_Y + 0.9, 0.9))
surface_hand_safe(RR, "R", FF(190), P(HV0.x - 0.20, BENCH_Y + 0.26, BT), P(-0.2, -1, 0), BT, surfs=(O["LAB_Bench"],), pose="flat_palm", pole=P(HV0.x - 0.7, BENCH_Y + 0.9, 0.9))
for f_, tgt in ((F0, HV0), (FF(50), HV0), (FF(160), HV0 + P(0, 0, 0.02)), (FF(200), P(-0.3, BENCH_Y - 1.4, 1.35)), (B[12] - 60, P(-0.3, BENCH_Y - 1.4, 1.35))):
    look_at(RR, f_, tgt, limit=(60, 50))
for f_, sm, br, sq in ((F0, 0.2, 0.5, 0.0), (FF(60), 0.0, 0.8, 0.3), (FF(150), 0.3, 1.0, 0.0), (FF(200), 0.9, 0.7, 0.0), (B[12] - 60, 0.8, 0.4, 0.0)):
    key_face(RES, f_, smile=sm, brow=br, squint=sq)
blinks(RES, [FF(20), FF(120), FF(240)])
# hidden relocation (the camera is in the map macro): both at the map's far side, facing the camera, looking down at it
MAPC = Vector(sc["MAPC"]); MH = sc["MH"]; MT = sc["MT"]
GAP = MAPC.y + MH / 2 + 0.42
R2 = P(0.45, GAP, 0.0); M2 = P(-0.45, GAP, 0.0)
RELO = B[12] - 54
cut(RES, RELO - 1) if False else None
stand(HR, RR, RELO, R2, -8.0, flex=13.0); stand(HR, RR, END, R2, -8.0, flex=13.0)
for s, dx in (("L", 0.12), ("R", -0.12)):
    pass
# at the map: hands on the table's far edge, elbows bent, leaning in; she points at the spreading shield
EDGE_Y = MAPC.y + MH / 2 + 0.05
for f_ in (RELO, END):
    surface_hand_safe(RR, "L", f_, P(R2.x + 0.16, EDGE_Y, MT), P(0.1, -1, 0), MT, surfs=(O["LAB_MapTable"], O["LAB_Land"], O["LAB_Ocean"]), pose="flat_palm", pole=P(R2.x + 0.7, GAP + 0.3, 1.0))
surface_hand_safe(RR, "R", RELO, P(R2.x - 0.14, EDGE_Y, MT), P(-0.1, -1, 0), MT, surfs=(O["LAB_MapTable"], O["LAB_Land"], O["LAB_Ocean"]), pose="flat_palm", pole=P(R2.x - 0.7, GAP + 0.3, 1.0))
for f_ in (B[12] + 60, B[12] + 150):
    HR.key_hand("R", f_, P(R2.x - 0.12, EDGE_Y - 0.22, MT + 0.22), P(-0.35, -1, -0.45).normalized(), P(0, 0, -1), pole=P(R2.x - 0.7, GAP + 0.2, 1.0))
    apply_pose(RES, "R", "point", f_)
surface_hand_safe(RR, "R", B[12] + 190, P(R2.x - 0.14, EDGE_Y, MT), P(-0.1, -1, 0), MT, surfs=(O["LAB_MapTable"], O["LAB_Land"], O["LAB_Ocean"]), pose="flat_palm", pole=P(R2.x - 0.7, GAP + 0.3, 1.0))
surface_hand_safe(RR, "R", END, P(R2.x - 0.14, EDGE_Y, MT), P(-0.1, -1, 0), MT, surfs=(O["LAB_MapTable"], O["LAB_Land"], O["LAB_Ocean"]), pose="flat_palm", pole=P(R2.x - 0.7, GAP + 0.3, 1.0))
look_at(RR, RELO, MAPC + P(0.2, 0, MT), limit=(60, 50)); look_at(RR, B[12] + 40, MAPC + P(-0.3, 0.1, MT + 0.1), limit=(60, 50)); look_at(RR, B[12] + 110, P(-0.45, GAP, 1.62), limit=(70, 40)); look_at(RR, END - 60, P(-0.45, GAP, 1.62), limit=(70, 40)); look_at(RR, END - 30, P(0.0, MAPC.y - 0.5, 1.64), limit=(70, 40)); look_at(RR, END, P(0.0, MAPC.y - 0.5, 1.64), limit=(70, 40))
key_face(RES, RELO, smile=0.5, brow=0.4); key_face(RES, END, smile=0.7, brow=0.3)
# the man: old, at the map (he arrives while unseen)
stand(HM, MR, RELO, M2, 8.0, flex=13.0); stand(HM, MR, END, M2, 8.0, flex=13.0)
for f_ in (RELO, END):
    surface_hand_safe(MR, "L", f_, P(M2.x + 0.15, EDGE_Y, MT), P(0.1, -1, 0), MT, surfs=(O["LAB_MapTable"], O["LAB_Land"], O["LAB_Ocean"]), pose="flat_palm", pole=P(M2.x + 0.7, GAP + 0.3, 1.0))
    surface_hand_safe(MR, "R", f_, P(M2.x - 0.15, EDGE_Y, MT), P(-0.1, -1, 0), MT, surfs=(O["LAB_MapTable"], O["LAB_Land"], O["LAB_Ocean"]), pose="flat_palm", pole=P(M2.x - 0.7, GAP + 0.3, 1.0))
look_at(MR, RELO, MAPC + P(-0.4, 0, MT), limit=(60, 50)); look_at(MR, END - 110, MAPC + P(-0.6, 0.1, MT + 0.3), limit=(60, 50)); look_at(MR, END - 70, P(0.45, GAP, 1.6), limit=(70, 40)); look_at(MR, END - 30, P(0.0, MAPC.y - 0.5, 1.64), limit=(70, 40)); look_at(MR, END, P(0.0, MAPC.y - 0.5, 1.64), limit=(70, 40))
key_face(MAN, RELO, smile=0.6, brow=0.5); key_face(MAN, END - 110, smile=0.9, brow=0.7); key_face(MAN, END - 40, smile=1.0, brow=0.5); key_face(MAN, END, smile=1.0, brow=0.4)
blinks(MAN, [RELO + 30, END - 100]); blinks(RES, [RELO + 50, END - 70])
# relocation cuts (constant hold across each hidden jump): every channel is keyed at f with its value and held
def hold_cut(obj, f):
    ad = obj.animation_data
    if not ad or not ad.action: return
    for fc in iter_fcurves(ad.action):
        v = fc.evaluate(f)
        kp = fc.keyframe_points.insert(f, v, options={'FAST'})
        kp.interpolation = 'CONSTANT'
        for k in fc.keyframe_points:
            if abs(k.co.x - f) < 0.5: k.interpolation = 'CONSTANT'
        fc.update()
hold_cut(MAN, D0 - 3); hold_cut(MAN, (B[11] - 5) - 2); hold_cut(RES, B[12] - 60)
for S in (COB,):
    hold_cut(S["rig"], B[8] - 4)
    for o in [S["mesh"].data.shape_keys] + S["fangs"] + [S["tongue"]]:
        if o is not None: hold_cut(o, B[8] - 4)
# the glowing vial (his blood), then the shield over the world
BG = bpy.data.materials["M_BloodGlow"].node_tree.nodes["Principled BSDF"]
for f_, e in ((1, 0.0), (B[11] - 30, 0.0), (B[11] - 6, 8.0), (B[11] + 60, 2.5), (END, 2.5)):
    BG.inputs["Emission Strength"].default_value = e * 2.5; BG.inputs["Emission Strength"].keyframe_insert("default_value", frame=f_)
SH = O["LAB_Shield"]
G0 = B[12] + 10; G1 = END - 40
for f_ in range(G0 - 1, END + 1, 4):
    u = ease((f_ - G0) / max(1, (G1 - G0))) if f_ >= G0 else 0.0
    s_ = 0.01 + 1.22 * u
    SH.scale = (s_, s_ * 0.45, s_ * 0.11); SH.keyframe_insert("scale", frame=f_)
    SH.location = Vector(sc["SHIELD0"]).lerp(P(MAPC.x + 0.05, MAPC.y, MT + 0.01), u); SH.keyframe_insert("location", frame=f_)
vis(SH, 1, False); vis(SH, G0, True)
# the small snakes on the map: cobra in India, mamba in Africa, rattlesnake in North America; each recoils as the shield reaches it
MW = sc["MW"]
def ll(lon, lat): return P(MAPC.x + lon / 180.0 * MW / 2, MAPC.y + lat / 90.0 * MH / 2, MT + 0.03)
for S, lon, lat, kind, fr in ((MCOB, 79, 22, "cobra", 0.55), (MMAM, 30, -12, "mamba", 0.65), (MRAT, -105, 36, "rattle", 0.25)):
    c = ll(lon, lat); L = S["rig"]["L"]
    rise = [c + P(0.0, -0.04, 0.10), c + P(0.0, -0.02, 0.105), c + P(0, 0.0, 0.07), c + P(0, 0.005, 0.02), c + P(0.01, 0.01, 0.004)]
    low = [c + P(0.0, -0.05, 0.02), c + P(0.0, -0.03, 0.03), c + P(0, -0.0, 0.02), c + P(0, 0.005, 0.006), c + P(0.01, 0.01, 0.004)]
    tail = lambda: coil_tail(c + P(0.02, 0.02, 0), MT + 0.024 + S["rig"]["L"] * 0.0, 0.02, 0.05, 1.6, a0=-math.pi / 2, cw=1)
    fhit = G0 + int(fr * (G1 - G0))
    for f_ in range(G0 - 30, END + 1, 2):
        if f_ < fhit:
            pts = wiggle(catmull_pts(rise, 6) + tail(), 0.003, f_, per=50.0); jaw = 0.3; hood = 1.0
        else:
            u = ease((f_ - fhit) / 25.0); pts = lerp_pts(catmull_pts(rise, 6) + tail(), catmull_pts(low, 6) + tail(), u); jaw = 0.3 * (1 - u); hood = 1 - u
        key_snake(S, f_, pts, jaw=jaw, hood=hood if kind == "cobra" else None, tongue=tongue_flick(f_, G0, every=40))
for o_ in O:
    if o_.name.startswith(("MapCobra", "MapMamba", "MapRattle")): o_.hide_render = True; o_.hide_viewport = True
# glowing points (people protected) light up on the land as the shield spreads
M_PT = bpy.data.materials.new("M_MapPoint"); M_PT.use_nodes = True
for n_ in list(M_PT.node_tree.nodes):
    if n_.type != 'OUTPUT_MATERIAL': M_PT.node_tree.nodes.remove(n_)
ptE = M_PT.node_tree.nodes.new("ShaderNodeEmission"); ptE.inputs["Color"].default_value = (0.3, 0.95, 1.0, 1); ptE.inputs["Strength"].default_value = 14.0
M_PT.node_tree.links.new(ptE.outputs[0], M_PT.node_tree.nodes["Material Output"].inputs["Surface"])
CITIES = [(-74, 40.7), (-118, 34), (-99, 19.4), (-46.6, -23.5), (-58.4, -34.6), (-77, -12), (-0.1, 51.5), (2.3, 48.9), (13.4, 52.5), (37.6, 55.7),
          (31.2, 30), (3.4, 6.5), (36.8, -1.3), (28, -26.2), (18.4, -33.9), (55.3, 25.2), (51.4, 35.7), (72.9, 19.1), (77.2, 28.6), (88.4, 22.6),
          (90.4, 23.8), (100.5, 13.7), (106.8, -6.2), (116.4, 39.9), (121.5, 31.2), (139.7, 35.7), (126.9, 37.5), (151.2, -33.9), (144.9, -37.8), (-80.2, 25.8),
          (-87.6, 41.9), (-123.1, 49.3), (-43.2, -22.9), (39.2, 21.5), (67, 24.9), (103.8, 1.35), (120.9, 14.6), (-70.6, -33.4), (-3.7, 40.4), (12.5, 41.9)]
for i, (lo, la) in enumerate(CITIES):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.02, segments=12, ring_count=8, location=ll(lo, la) + P(0, 0, -0.004))
    pt = bpy.context.active_object; pt.name = "LAB_MapPoint%02d" % i; pt.data.materials.append(M_PT); to_col(pt, bpy.data.collections["LAB"])
    dist = (P(lo, la, 0) - P(-81, 27, 0)).length / 260.0
    fon = G0 + int(min(1.0, dist) * (G1 - G0) * 0.95)
    for f_, s_ in ((1, 0.01), (fon, 0.01), (fon + 8, 1.6), (fon + 20, 1.0)):
        pt.scale = (s_, s_, s_); pt.keyframe_insert("scale", frame=f_)
# ================================================================== hand-limit continuity, interpolation
for r in (MAN, RES):
    n = quat_continuity(r); log("quat continuity", r.name, n)

exec(open(HERE + "/02c_camera.py").read())
# event frames for the SFX bed (sfx.py)
EV = {"end": END, "strike": [1], "membrane": [10], "drops": [16 + 13 * k + 12 for k in range(4)], "flash": [TA, TB, TC, TD, TE],
      "vessel": [[TA, TB], [TD, TE]], "catch": sorted(CATCH.values()), "inject": [B[2] + 70] + [c0 + cf(130) for c0 in CYC],
      "pages": [B[6] + 10 + k * 22 for k in range(11)], "counter": [N0, N1], "draw": [c0 + cf(25) for c0 in CYC],
      "bites": [fb for nm, fb in BITES], "rattle": [YK4 - 24, B[10]], "glides": [YLEV + 8, YK4 - 20], "shrug": SHRUG, "yard": [TC, TD], "lab": [TE, END],
      "shield": [G0, G1], "room": [1, TA, TB, TC], "cobra_hiss": [6, 104, B[2] + 30]}
json.dump(EV, open(os.path.splitext(OUT)[0] + "_events.json", "w"))
sc.frame_set(1)
json.dump(LOG, open(os.path.splitext(OUT)[0] + "_log.json", "w"), indent=0)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("ANIM_OK", OUT)
