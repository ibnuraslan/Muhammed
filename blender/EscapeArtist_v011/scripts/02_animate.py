"""EscapeArtist v011 stage B: staging, acting, props (keyed in time order), then 02c_camera.py (the ONE camera, flashes, VO).
blender -b a.blend --python 02_animate.py -- <vo.mp3> <out.blend> [no_camera]
Built to the client's VO from the start (vo_words.json, frame = 1 + round(t*60)); END 2815.
Scene changes happen inside the camera move, through a light that fills the frame (lamp, police light, searchlight, slot,
doorway) or a matched key macro; characters relocate only while the camera cannot see them."""
import bpy, bmesh, sys, math, random, json, os
from mathutils import Vector, Matrix, Quaternion, Euler
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read())
exec(open(PIPE + "/hand_poses.py").read())
exec(open(HERE + "/lib_anim.py").read())
args = sys.argv[sys.argv.index("--") + 1:]
VO, OUT = args[0], args[1]
NOCAM = len(args) > 2
random.seed(34)
END = 2815
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print("LOG", s)
O = bpy.data.objects
PRIS, GUARD, BOY = O["Pris"], O["Guard"], O["Boy"]
P_CL, G_CL, B_CL = O["Pris.clothes"], O["Guard.clothes"], O["Boy.clothes"]
for o in O:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
def F(t): return 1 + round(t * 60)
WX = 40.0
BENCH_TOP, BENCH_Y = sc["BENCH_TOP"], sc["BENCH_Y"]

# ================================================================== rigs
CTRL = {}
PROTS = [O["Prot%d" % i] for i in range(1, 5)]
for r in [PRIS, GUARD, BOY] + PROTS:
    CTRL[r.name] = make_human_ctrl(r)
    add_hand_limits(r)
    for pb in r.pose.bones: pb.rotation_mode = 'QUATERNION'
    for s in "LR":
        lo = r.pose.bones["lowerarm01." + s]; lo.use_ik_limit_x = True; lo.ik_min_x = math.radians(-40); lo.ik_max_x = math.radians(145)
PR, GRc, BRc = CTRL["Pris"], CTRL["Guard"], CTRL["Boy"]
HP, HG, HB = Human(PR), Human(GRc), Human(BRc)
HUM = {"Pris": HP, "Guard": HG, "Boy": HB}
for r in PROTS: HUM[r.name] = Human(CTRL[r.name])
exec(open(HERE + "/lib_story.py").read())

def rig_vis(rig, f, show):
    for o in [rig] + [c for c in rig.children]:
        vis(o, f, show)

# ---- grip calibrations (prop relative to the wrist bone)
R_PINCH_PR = pinch_rel(PRIS, "R"); R_PINCH_PL = pinch_rel(PRIS, "L")
R_PINCH_BR = pinch_rel(BOY, "R"); R_PINCH_BOY = R_PINCH_BR
def wrap_axis_rel(rig, s, grip_local, axis_local=Vector((1, 0, 0)), fwd_local=None):
    """prop frame in the wrist frame for a wrap grip whose handle axis (prop local `axis_local`) runs across the palm
    (toward the index side) and whose grip point `grip_local` sits inside the curled fingers"""
    Ww = calib(rig, s, "wrap_grip")
    wr, d, n, a = hand_frame_world(rig, s)
    pc = wr.lerp(Wh(rig, "finger3-1." + s), 0.85) + n * 0.022
    A = a.normalized(); D = (d - A * d.dot(A)).normalized()
    # build the prop rotation: prop axis_local -> A ; prop fwd_local (or a perpendicular) -> D
    al = Vector(axis_local).normalized()
    fl = Vector(fwd_local).normalized() if fwd_local is not None else (Vector((0, 1, 0)) if abs(al.y) < 0.9 else Vector((1, 0, 0)))
    fl = (fl - al * fl.dot(al)).normalized()
    Lp = Matrix((al, fl, al.cross(fl))).transposed()
    Lw = Matrix((A, D, A.cross(D))).transposed()
    R = Lw @ Lp.inverted()
    M = R.to_4x4(); M.translation = pc - R @ Vector(grip_local)
    return Ww.inverted() @ M
# the file (made here): a flat steel file with a wooden handle; local +X = along the file toward the tip, origin = handle centre
M_WOOD = bpy.data.materials["M_Wood"]; M_STEEL = bpy.data.materials["M_Steel"]
fp = []
bpy.ops.mesh.primitive_cylinder_add(radius=0.011, depth=0.085, location=(0, 0, 0), rotation=(0, math.radians(90), 0), vertices=16)
h_ = bpy.context.active_object; h_.data.materials.append(M_WOOD); fp.append(h_)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0.100, 0, 0)); b_ = bpy.context.active_object; b_.scale = (0.13, 0.018, 0.0045)
bpy.ops.object.transform_apply(scale=True); b_.data.materials.append(bpy.data.materials.new("M_FileSteel")); fp.append(b_)
fm = b_.data.materials[0]; fm.use_nodes = True; p_ = fm.node_tree.nodes["Principled BSDF"]
p_.inputs["Base Color"].default_value = (0.35, 0.37, 0.40, 1); p_.inputs["Metallic"].default_value = 1.0; p_.inputs["Roughness"].default_value = 0.55
wv = fm.node_tree.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 400; bp_ = fm.node_tree.nodes.new("ShaderNodeBump")
bp_.inputs["Strength"].default_value = 0.6; fm.node_tree.links.new(wv.outputs["Fac"], bp_.inputs["Height"]); fm.node_tree.links.new(bp_.outputs["Normal"], p_.inputs["Normal"])
bpy.ops.object.select_all(action='DESELECT')
for o in fp: o.select_set(True)
bpy.context.view_layer.objects.active = fp[0]; bpy.ops.object.join(); FILE = bpy.context.active_object; FILE.name = "MetalFile"
def wrap_diag_rel(rig, s_, tdeg, roll):
    """a diagonal tool grip (the handle in the palm at tdeg between across-the-palm and along-the-fingers): the wrist
    stays neutral for a push/draw stroke (chosen by a reachability + wrist-bend search, see README)"""
    Ww = calib(rig, s_, "wrap_grip")
    wr, d, n, a = hand_frame_world(rig, s_)
    pc = wr.lerp(Wh(rig, "finger3-1." + s_), 0.80) + n * 0.022
    A = a.normalized(); D = (d - A * d.dot(A)).normalized(); N = A.cross(D)
    t = math.radians(tdeg)
    Xw = (A * math.cos(t) + D * math.sin(t)).normalized()
    perp = (D * math.cos(t) - A * math.sin(t)).normalized()
    Zw = (perp * math.cos(math.radians(roll)) + N * math.sin(math.radians(roll))).normalized()
    R = Matrix((Xw, Zw.cross(Xw), Zw)).transposed(); M = R.to_4x4(); M.translation = pc
    return Ww.inverted() @ M
R_FILE = wrap_diag_rel(PRIS, "R", 40, 0)
SAW = O["MakeshiftSaw"]
SAW.data.transform(Matrix.Scale(1.5, 4)); SAW_S = 1.5
R_SAW = wrap_axis_rel(PRIS, "R", Vector((0, 0, 0)), axis_local=Vector((1, 0, 0)), fwd_local=Vector((0, -1, 0)))
TUBE = O["ToothpasteTube"]
TUBE.data.transform(Matrix.Scale(1.45, 4))
TG = Vector(sc["TUBE_GRIP"]) * 1.45
R_TUBE = wrap_axis_rel(PRIS, "R", TG, axis_local=Vector((0, 0, 1)), fwd_local=Vector((1, 0, 0)))
SCREW = O["WS_Screwdriver"]
R_SD = wrap_axis_rel(BOY, "R", Vector((-0.02, 0, 0)), axis_local=Vector((-1, 0, 0)), fwd_local=Vector((0, 0, -1)))
for r in (PRIS, BOY): clear_keys_at(r, CAL)
R_PINCH_BR = R_SD
fs(1)

def grip_proxy(name, loc, r, h):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, vertices=24)
    o = bpy.context.active_object; o.name = name; o.hide_render = True
    return o
GP_A5 = grip_proxy("GP_A5", (-1.38 + 5 * 0.153, 0.0, 1.30), 0.0135, 0.6)
GP_A7 = grip_proxy("GP_A7", (-1.38 + 7 * 0.153, 0.0, 1.30), 0.0135, 0.6)
GP_S1 = grip_proxy("GP_S1", (4.97, 3.125, 1.44), 0.014, 0.6)
GP_S2 = grip_proxy("GP_S2", (5.23, 3.125, 1.44), 0.014, 0.6)
RBAR = {}
def pose_grip(rig, s_, f, C, axis, n, pose="wrap_grip", hole=None, pole=None):
    """a calibrated wrap grip round a vertical cylinder (bar, pole) whose axis passes through C: the axis runs across
    the palm inside the curled fingers (as the saw and file grips), thumb up, the fingers pointing along n"""
    key = (rig.name, s_)
    if key not in RBAR:
        RBAR[key] = wrap_axis_rel(rig, s_, Vector((0, 0, 0)), axis_local=Vector((0, 0, 1)), fwd_local=Vector((1, 0, 0)))
        clear_keys_at(rig, CAL)
    X = Vector(n); X = (X - Vector(axis) * X.dot(Vector(axis))).normalized()
    Kw = KM(Vector(C), X, Vector(axis))
    key_prop_hand(CTRL[rig.name], s_, f, Kw, RBAR[key], pose=pose, pole=pole, search=False, tol_deg=40)

# ---- bar power grip thumb (fix after round 3: the thumb stuck out sideways; director's option B: hidden behind the bar)
THUMB_PHAL = (-10, 80)     # thumb MCP/IP flex range used for the bar power grip (anatomical: MCP ~60, IP ~80)
def bar_thumb(rig, s, f, proxy, z, key=True):
    """power grip on a bar: the thumb wraps behind the bar (palm side, hidden by the bar and the
    fingers from the knuckle side), its silhouette inside the fist outline, never inside the bar or the fingers"""
    bpy.context.scene.frame_set(int(f))
    H = _Hand(rig, s); wr, d, n, a = H.frame()
    PB = rig.pose.bones
    rot = {nm: PB[nm].rotation_quaternion.copy() for nm in _chain(s) if not nm.startswith("finger1")}
    F = H.fk(rot)
    Mw = rig.matrix_world; inv = Mw.inverted(); ax = (inv.to_3x3() @ Vector((0, 0, 1))).normalized()
    C = inv @ Vector((proxy.location.x, proxy.location.y, z))
    R_BAR = proxy.dimensions.x / 2
    def rad(p): r = p - C; return r - ax * r.dot(ax)
    mid2 = lambda k: (F[_b(k, 2, s)][0] + F[_b(k, 2, s)][1]) / 2
    dors = -n - ax * (-n).dot(ax); dors.normalize()        # toward the back of the hand (the knuckle side)
    # director's option B: the thumb wraps BEHIND the bar (the palm side, away from the knuckles the camera sees), its
    # tip pressing on the far face of the bar at index height, and its whole silhouette stays inside the fist outline
    m2 = mid2(2)
    tgt = C - dors * (R_BAR + 0.010) + ax * (m2 - C).dot(ax)
    tgt_ip = tgt
    lat = ax.cross(dors).normalized()
    pts = [p for k in FING for j in (1, 2, 3) for p in F[_b(k, j, s)]]
    Lmin = min((p - C).dot(lat) for p in pts) + 0.004; Lmax = max((p - C).dot(lat) for p in pts) - 0.004
    Amin = min((p - C).dot(ax) for p in pts) + 0.004; Amax = max((p - C).dot(ax) for p in pts) - 0.004
    b1, b2, b3 = _b(1, 1, s), _b(1, 2, s), _b(1, 3, s)
    (xl, xh), (yl, yh), (zl, zh) = LIMITS["thumb"]
    fl, fh = THUMB_PHAL
    def q_of(x1, y1, z1, f2, f3):
        return {b1: Quaternion(Euler((_R(x1), _R(y1), _R(z1)), 'XYZ')), b2: Quaternion((1, 0, 0), _R(f2)), b3: Quaternion((1, 0, 0), _R(f3))}
    segs = [F[_b(k, j, s)] for k in FING for j in (1, 2, 3)]
    def cost(x):
        G = H.fk({**rot, **q_of(*x)}); tip = G[b3][1]
        c = (tip - tgt).length
        for bn in (b1, b2, b3):                                            # inside the fist outline seen from the front
            h, t = G[bn]
            for u in ((0.5, 1.0) if bn == b1 else (0.35, 0.7, 1.0)):
                q = h.lerp(t, u) - C; l_ = q.dot(lat); a_ = q.dot(ax)
                c += 8 * (max(0, Lmin - l_) + max(0, l_ - Lmax) + max(0, Amin - a_) + max(0, a_ - Amax))
        for bn in (b2, b3):
            h, t = G[bn]
            for u in (0.35, 0.7, 1.0):
                q = h.lerp(t, u); rr = rad(q).length
                if rr < R_BAR + 0.009: c += (R_BAR + 0.009 - rr) * 6          # thumb flesh outside the bar
                for (sh, st) in segs:                                          # and outside the fingers
                    w = max(0, min(1, (q - sh).dot(st - sh) / max(1e-9, (st - sh).length_squared)))
                    dd = (q - sh.lerp(st, w)).length
                    if dd < 0.0115: c += (0.0115 - dd) * 4
        return c
    best = None
    for x1 in range(xl, xh + 1, 15):
        for y1 in (yl, 0, yh):
            for z1 in range(zl, zh + 1, 10):
                for f2 in range(fl, fh + 1, 30):
                    for f3 in range(fl, fh + 1, 30):
                        x = (x1, y1, z1, f2, f3); c = cost(x)
                        if best is None or c < best[0]: best = (c, list(x))
    x = best[1]; step = [6, 6, 6, 8, 8]; lo = [xl, yl, zl, fl, fl]; hi = [xh, yh, zh, fh, fh]
    for _ in range(4):
        improved = True
        while improved:
            improved = False
            for i in range(5):
                for sg in (-1, 1):
                    y = list(x); y[i] = max(lo[i], min(hi[i], y[i] + sg * step[i])); c = cost(y)
                    if c < best[0] - 1e-7: best = (c, y); x = y; improved = True
        step = [v / 2 for v in step]
    Q = q_of(*x); G = H.fk({**rot, **Q})
    out_mm = 0.0                    # audit: how far the thumb's two outer bones pass the curled-finger outline (front view)
    for bn in (b2, b3):
        h, t = G[bn]
        for u in (0.5, 1.0):
            q = h.lerp(t, u) - C; l_ = q.dot(lat); a_ = q.dot(ax)
            out_mm = max(out_mm, Lmin - l_, l_ - Lmax, Amin - a_, a_ - Amax)
    if key: _key(rig, s, Q, f, 1.0)
    return out_mm, [round(v) for v in x]
def widen_thumb(rig):
    for s in "LR":
        for j in (2, 3):
            c = rig.pose.bones[_b(1, j, s)].constraints.get("HandLimit")
            if c: c.min_x, c.max_x = _R(THUMB_PHAL[0]), _R(THUMB_PHAL[1])

THUMB_AUDIT = []
widen_thumb(PRIS)
print('THUMB_LIMITS', [round(math.degrees(PRIS.pose.bones[_b(1, j, sd)].constraints['HandLimit'].max_x)) for sd in 'LR' for j in (2, 3)])

def hold_bar(ctrl, s, f, proxy, z, pole):
    rig = ctrl.o; fs(f)
    C = Vector((proxy.location.x, proxy.location.y, z))
    sh = Wh(rig, "upperarm01." + s)
    appr = (C - sh); appr.z = 0; appr.normalize()
    pose_grip(rig, s, f, C, (0, 0, 1), appr, pose="wrap_grip", pole=pole)
    e, x = bar_thumb(rig, s, f, proxy, z)          # director's fix: the thumb wraps behind the bar, inside the fist outline
    THUMB_AUDIT.append((f, s, round(e * 1000, 1), x))

# ================================================================== S1-S3  CELL A (1-545): one place, no relocation.
# He sits at the desk beside the cell door (facing the right wall, the bars at his right). The guard stands just outside
# with his keys on his hip. He glances through the bars, memorises the key, files the blank held in his left hand,
# stands, takes two steps to the door, turns the new key in the lock and pushes the door open.
DESK, STOOL = O["CELLA_Desk"], O["CELLA_Stool"]
DESK.location.y -= 1.25; STOOL.location = STOOL.location + Vector((0.03, -1.25, 0.0))
upd()
P_SEAT = Vector((0.55, 0.80, 0.62)); S_YAW = 90.0
fs(1)
PZ = seat_snap(HP, PR, 1, P_SEAT, S_YAW, P_CL, 0.46, (0.55, 0.80)); P_SEAT.z = PZ
FEET_S = {"L": Vector((0.76, 0.91, PR.BN["foot.L"].head_local.z)), "R": Vector((0.76, 0.69, PR.BN["foot.R"].head_local.z))}
def pris_seated(f0, f1, flexf, seat, yaw, feet, twistf=lambda f: 0.0, step=10):
    for f in list(range(f0, f1, step)) + [f1]:
        br = 1.2 * math.sin(2 * math.pi * f / 210.0)
        seat_root(HP, PR, f, seat, yaw, flex=flexf(f) * 0.35)
        key_spine(PR, f, flex=flexf(f) * 0.65 + br, twist=twistf(f))
        plant_feet(PR, f, feet, yaw)
pris_seated(1, 410, pchip([(1, 8.0), (200, 8.0), (260, 16.0), (390, 18.0), (410, 14.0)]), P_SEAT, S_YAW, FEET_S,
            twistf=pchip([(1, -14.0), (220, -12.0), (250, 0.0), (410, 0.0)]))
# the guard, just outside the door bars, side-on; idle
PG = Vector((0.80, -0.64, 0.0)); G_YAW = -90.0
for f in list(range(1, 300, 12)) + [300]:
    br = math.sin(2 * math.pi * f / 230.0 + 1.0)
    stand(HG, GRc, f, PG + Vector((0, 0.004 * math.sin(f / 37.0), 0)), G_YAW, flex=2.5 + 0.8 * br)
    key_spine(GRc, f, flex=2.0 + 0.8 * br, twist=-4.0)
    hang_hand(GRc, "L", f, swing=0.03, out=0.01, bend=0.18)
    hang_hand(GRc, "R", f, swing=-0.08, out=0.07, bend=0.20)
for f, yw, pt in ((1, 10, 4), (60, 18, 6), (110, 30, 8), (170, 24, 4), (240, 8, 2), (300, 6, 2)):
    key_head(GRc, f, yw, pt)
for f, sm, br in ((1, 0.15, 0.0), (120, 0.25, 0.1), (300, 0.15, 0.0)):
    key_face(GUARD, f, smile=sm, brow=br)
blinks(GUARD, [40, 150, 260])
saccades(GRc, 1, 300, every=50, amp=(2, 4), seed=5)
rig_vis(GUARD, 1, True); rig_vis(GUARD, 301, False)
# the key ring on the guard's right hip (belt, front-side): keys hang flat, faces toward the cell
RING, GKEY, OUTL = O["KeyRing"], O["GuardKey"], O["GuardKeyOutline"]
fs(1)
fwd_g = yaw_dir(G_YAW); right_g = -Vector((-fwd_g.y, fwd_g.x, 0))
hipc = Wh(GUARD, "root")
from mathutils.bvhtree import BVHTree
def bvh_eval(obj):
    upd(); dg = bpy.context.evaluated_depsgraph_get(); e = obj.evaluated_get(dg); me = e.to_mesh(); Mw = obj.matrix_world
    b = BVHTree.FromPolygons([Mw @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); e.to_mesh_clear(); return b
probe = hipc + right_g * 0.5 + fwd_g * 0.10 + Vector((0, 0, -0.03))
hit = bvh_eval(G_CL).ray_cast(probe, -right_g, 1.0)
clip_pt = (hit[0] if hit[0] is not None else hipc + right_g * 0.19 + fwd_g * 0.10) + right_g * 0.010
RING.rotation_mode = 'XYZ'; RING.location = clip_pt; RING.rotation_euler = (0, 0, 0)
upd()
# key frames in world (X blade down, Z face normal toward the cell = +y), then parented with the world kept
def kmat(p, ang_deg):
    X = Matrix.Rotation(math.radians(ang_deg), 3, 'Y') @ Vector((0, 0, -1)); Z = Vector((0, 1, 0)); Y = Z.cross(X)
    M = Matrix((X, Y, Z)).transposed().to_4x4(); M.translation = p; return M
loop_bot = clip_pt + Vector((0, 0, -0.052))
for o, dx, ang, dy in ((GKEY, 0.0, 0.0, 0.006), (O["RingKey0"], -0.012, -22.0, 0.003), (O["RingKey1"], 0.012, 24.0, 0.0), (O["RingKey2"], 0.004, 10.0, -0.003)):
    o.parent = None; o.matrix_world = kmat(loop_bot + Vector((dx, dy, -0.013)), ang)
    o.parent = RING; o.matrix_parent_inverse = RING.matrix_world.inverted()
c = RING.constraints.new('CHILD_OF'); c.target = GUARD; c.subtarget = "root"
fs(1); c.inverse_matrix = (GUARD.matrix_world @ GUARD.pose.bones["root"].matrix).inverted()
log("ring clip", tuple(round(v, 3) for v in clip_pt))
for f in range(1, 301, 10):
    RING.rotation_euler = (0.0, math.radians(5 * math.sin(f / 23.0)), 0.0); RING.keyframe_insert("rotation_euler", frame=f)
# "memorise every notch": the outline traces the teeth, the key glows warm
cdat = OUTL.data
for f, v in ((1, 0.0), (66, 0.0), (116, 1.0), (240, 1.0)):
    cdat.bevel_factor_end = v; cdat.keyframe_insert("bevel_factor_end", frame=f)
gm = bpy.data.materials["M_KeyOutline"].node_tree.nodes["Emission"]
for f, v in ((1, 0.0), (60, 0.0), (70, 9.0), (215, 9.0), (240, 0.0)):
    gm.inputs["Strength"].default_value = v; gm.inputs["Strength"].keyframe_insert("default_value", frame=f)
km = bpy.data.materials["M_GuardKey"].node_tree.nodes["Principled BSDF"]
for f, v in ((1, 0.0), (62, 0.0), (95, 1.2), (215, 1.2), (240, 0.0)):
    km.inputs["Emission Strength"].default_value = v; km.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
# ---- the blank is clamped upright in the bench vise, teeth toward him; he files the teeth edge with the file in his
# right hand (diagonal grip, neutral wrist), drawing it along the edge; filings drop. Left hand rests on the desk.
FILED = O["FiledKey"]
VX, VY = 0.99, 0.82
KEY_VISE = KM(Vector((VX, VY, 0.8325)), Vector((0, 0, 1)), (0, 1, 0))
key_basis(FILED, 1, KEY_VISE)
sk = FILED.data.shape_keys.key_blocks["filed"]
SKK = [(1, 0.0), (275, 0.0), (300, 0.12), (340, 0.45), (370, 0.80), (390, 1.0)]
for f, v in SKK:
    sk.value = v; sk.keyframe_insert("value", frame=f)
skf = pchip(SKK)
def edge_x(f): return VX - (0.017 - 0.0065 * max(0.0, min(1.0, skf(f))))
def cz(f): return 0.871 + 0.011 * math.sin((f - 275) / 35.0)
def stroke(f): return 0.0 if (f < 275 or f > 390) else 0.022 * math.sin((f - 275) * 2 * math.pi / 22.0)
def file_pose(f):
    """file X = +y (along the edge), face normal +x against the teeth edge, the contact on the blade at 10 cm -stroke"""
    return KM(Vector((edge_x(f) - 0.00225 - 0.0003, VY + 0.0013 - 0.100 + stroke(f), cz(f))), Vector((0, 1, 0)), (1, 0, 0))
FILE_REST = KM(Vector((0.915, 0.70, 0.7605 + 0.0092)), Vector((0, 1, 0)), (1, 0, 0))
def file_path(f):
    if f < 232: return FILE_REST
    if f < 268: return interp_mats([(232, FILE_REST), (252, Matrix.Translation((-0.02, 0, 0.05)) @ file_pose(268)), (268, file_pose(268))], f)
    if f <= 392: return file_pose(f)
    return interp_mats([(392, file_pose(392)), (400, Matrix.Translation((-0.03, 0, 0.04)) @ file_pose(392)), (405, FILE_REST)], f)
FILE.rotation_mode = 'QUATERNION'
for f in sorted(set(list(range(1, 230, 12)) + list(range(230, 406, 2)) + [405])):
    key_prop_hand(PR, "R", f, file_path(f), R_FILE, pose="wrap_grip", pole=Vector((0.62, 0.30, 0.70)), search=(f % 20 == 0))
# the file follows its exact path (keyed in world): it always meets the teeth edge; the hand holds it (audited below)
for f in sorted(set(list(range(1, 406, 1)))):
    key_basis(FILE, f, file_path(f))
key_basis(FILE, 406, FILE_REST); set_interp(FILE, 'LINEAR')
vis(FILE, 1, True); vis(FILE, 548, False)
# filings: an emitter rides the contact point
bpy.ops.mesh.primitive_plane_add(size=0.006, location=(0, 0, 0))
FEM = bpy.context.active_object; FEM.name = "CELLA_FilingEmitter"
for f in range(270, 396, 3):
    FEM.location = (edge_x(f) - 0.001, VY + 0.0013, cz(f) - 0.004); FEM.keyframe_insert("location", frame=f)
bpy.ops.mesh.primitive_ico_sphere_add(radius=0.0008, subdivisions=1, location=(0, -50, -50)); FDUST = bpy.context.active_object; FDUST.name = "CELLA_Filing"
FDUST.data.materials.append(M_STEEL)
psf = FEM.modifiers.new("filings", 'PARTICLE_SYSTEM').particle_system.settings
psf.count = 320; psf.frame_start = 276; psf.frame_end = 390; psf.lifetime = 22; psf.emit_from = 'FACE'
psf.normal_factor = 0.0; psf.factor_random = 0.12; psf.object_align_factor = (-0.06, 0.0, -0.02); psf.render_type = 'OBJECT'
psf.instance_object = FDUST; psf.particle_size = 1.0; psf.size_random = 0.7; psf.effector_weights.gravity = 0.25
psf.use_rotations = True; psf.rotation_factor_random = 1.0
FEM.show_instancer_for_render = False
# left hand: rests on the desk beside the vise (1-394), then pinches the key's top to pull it out (404-482)
for f in (1, 120, 240, 330, 394):
    surface_hand(PR, "L", f, Vector((0.93, 0.98, 0.7605)), Vector((1.0, 0.25, 0)), pose="relaxed", pole=Vector((0.85, 1.35, 0.75)))
for f in (402, 406, 408):
    key_prop_hand(PR, "L", f, KEY_VISE, R_PINCH_PL, pose="pinch", pole=Vector((0.85, 1.30, 0.80)), search=True, tol_deg=90)
fs(408); REL_L = W(PRIS, "wrist.L").inverted() @ KEY_VISE
K_LIFT = KM(Vector((0.62, 0.62, 1.12)), Vector((0, -1, 0)), (1, 0, 0))
LOCK_IN = Vector((0.36, 0.0451, 1.065))
def key_lock(ang):
    R0 = Matrix((Vector((0, -1, 0)), Vector((0, 0, -1)), Vector((1, 0, 0)))).transposed()
    return Matrix.Translation(LOCK_IN + Vector((0, 0.021, 0))) @ Matrix.Rotation(math.radians(ang), 4, Vector((0, -1, 0))) @ R0.to_4x4()
def turn(f): return pchip([(462, 0.0), (466, 0.0), (482, 45.0), (545, 45.0)])(f)
def key_path(f):
    if f >= 462: return key_lock(turn(f))
    return interp_mats([(408, KEY_VISE), (418, Matrix.Translation((0, 0, 0.08)) @ KEY_VISE), (436, K_LIFT),
                        (456, Matrix.Translation((0, 0.05, 0)) @ key_lock(0.0)), (462, key_lock(0.0))], f)
for f in sorted(set(list(range(410, 483, 3)) + [482])):
    pole = Vector((0.85, 1.30, 0.80)) if f < 430 else Vector((0.75, 0.95, 0.85))
    key_prop_hand(PR, "L", f, key_path(f), REL_L, pose="pinch", pole=pole, search=False, tol_deg=90)
c = FILED.constraints.new('CHILD_OF'); c.name = "hand"; c.target = PRIS; c.subtarget = "wrist.L"
c.inverse_matrix = Matrix.Identity(4)
c.influence = 0.0; c.keyframe_insert("influence", frame=1); c.keyframe_insert("influence", frame=407)
c.influence = 1.0; c.keyframe_insert("influence", frame=408); c.keyframe_insert("influence", frame=482)
c.influence = 0.0; c.keyframe_insert("influence", frame=483)
key_basis(FILED, 407, KEY_VISE); key_basis(FILED, 408, REL_L)
DOOR = O["CellDoor"]
def door_ang(f): return pchip([(1, 0.0), (488, 0.0), (500, 15.0), (520, 55.0), (545, 75.0)])(f)
DOOR.rotation_mode = 'XYZ'
for f in (1, 488, 494, 500, 506, 512, 520, 530, 545):
    DOOR.rotation_euler = (0, 0, math.radians(door_ang(f))); DOOR.keyframe_insert("rotation_euler", frame=f)
DOOR.rotation_euler = (0, 0, math.radians(75)); DOOR.keyframe_insert("rotation_euler", frame=1000)
DOOR.rotation_euler = (0, 0, 0.0); DOOR.keyframe_insert("rotation_euler", frame=1001)
fs(483); KL = key_lock(45.0)
c2 = FILED.constraints.new('CHILD_OF'); c2.name = "door"; c2.target = DOOR
c2.influence = 0.0; c2.keyframe_insert("influence", frame=482); c2.influence = 1.0; c2.keyframe_insert("influence", frame=483)
c2.inverse_matrix = DOOR.matrix_world.inverted()
key_basis(FILED, 482, REL_L); key_basis(FILED, 483, KL); set_interp(FILED, 'CONSTANT')
set_interp(FILED, 'CONSTANT', "constraints")
# ---- he stands (410-436), two steps to the door (436-462), the key turns (462-482), the door is pushed open (486-512)
PD = Vector((0.22, 0.52, 0.0))
stand(HP, PR, 436, Vector((0.70, 0.80, 0.0)), S_YAW, flex=6.0)
key_spine(PR, 436, flex=4.0)
for f in (420, 428):
    u = (f - 410) / 26.0
    seat_root(HP, PR, f, P_SEAT.lerp(Vector((0.70, 0.80, HP.root_head.z - 0.015)), smoothstep(u)), S_YAW, flex=(14.0 * (1 - u) + 6 * u) * 0.5)
    key_spine(PR, f, flex=14.0 * (1 - u) + 4.0 * u)
    plant_feet(PR, f, FEET_S, S_YAW)
WALKP = path_fn([(436, (0.70, 0.80)), (440, (0.66, 0.78)), (452, (0.38, 0.62)), (462, (0.22, 0.52))])
def wyaw(f): return pchip([(436, 90.0), (444, 60.0), (456, 10.0), (462, 0.0)])(f)
HP.walk(WALKP, wyaw, 436, 462, stride=0.55, duty=0.62, lift=0.06, bob=0.012, lean=4.0, step=1)
for f in list(range(462, 546, 6)) + [545]:
    br = math.sin(2 * math.pi * f / 200.0)
    lean = pchip([(462, 5.0), (486, 5.0), (500, 9.0), (545, 6.0)])(f)
    stand(HP, PR, f, PD + Vector((0, -0.05 * smoothstep((f - 492) / 30.0), 0)), 0.0, flex=lean + 0.6 * br)
    key_spine(PR, f, flex=3.0 + 0.6 * br, twist=6.0)
for f in (412, 436, 450, 462, 500, 545):
    hang_hand(PR, "R", f, swing=0.04, bend=0.25, out=0.02)
def door_pt(f, local_rest):
    a = math.radians(door_ang(f)); h = Vector((1.15, 0.0, 0.0)); v = Vector(local_rest) - h
    return h + Vector((v.x * math.cos(a) - v.y * math.sin(a), v.x * math.sin(a) + v.y * math.cos(a), v.z))
RAIL = Vector((0.47, 0.018, 1.25))
for f in (486, 490, 494, 498, 502):
    P = door_pt(f, RAIL); a = math.radians(door_ang(f))
    nrm = Vector((math.sin(a), -math.cos(a), 0.0))
    surface_hand(PR, "L", f, P, Vector((0, 0, 1)), pose="flat_palm", pole=PD + Vector((0.55, 0.3, 0.9)), normal=nrm, skin=0.026)
hang_hand(PR, "L", 516, swing=0.10, bend=0.35); hang_hand(PR, "L", 545, swing=0.05, bend=0.2)
# head + face
fs(1); KEYPT = lambda f: (fs(f), GKEY.matrix_world @ Vector((0.03, 0, 0)))[1]
for f in (1, 17, 40, 63, 120, 181, 215):
    tgt = KEYPT(f) if f >= 17 else Vector((1.38, 0.85, 1.0))
    look_at(PR, f, tgt, blend=0.85)
for f in (245, 280, 330, 390):
    look_at(PR, f, Vector((edge_x(f), VY, cz(f))), blend=0.95)
for f, tgt in ((412, Vector((VX, VY, 0.90))), (440, LOCK_IN), (482, LOCK_IN), (498, Vector((0.6, -1.0, 1.4))), (545, Vector((0.0, -2.0, 1.8)))):
    look_at(PR, f, tgt, blend=0.9)
for f, sm, br, sq in ((1, 0.0, 0.0, 0.0), (30, 0.0, -0.3, 0.3), (120, 0.05, -0.5, 0.45), (181, 0.2, -0.3, 0.3), (240, 0.15, -0.4, 0.3),
                      (330, 0.05, -0.6, 0.45), (392, 0.5, 0.1, 0.1), (420, 0.55, 0.3, 0.0), (482, 0.5, 0.3, 0.0), (545, 0.4, 0.4, 0.0)):
    key_face(PRIS, f, smile=sm, brow=br, squint=sq)
blinks(PRIS, [8, 100, 200, 262, 352, 430, 505])
rig_vis(PRIS, 1, True); rig_vis(PRIS, 548, False); rig_vis(PRIS, 1140, True)
vis(FILED, 1, True); vis(FILED, 548, False)
log("S1-3 done")

# ================================================================== S4-S6  WORKSHOP (543-1147): the boy, the gears, his father's tools, the police lights
rig_vis(BOY, 1, False); rig_vis(BOY, 536, True); rig_vis(BOY, 1152, False)
O["WS_Stool"].hide_render = True; O["WS_Stool"].hide_viewport = True
PBY = Vector((WX + 0.06, BENCH_Y - 0.46, 0.0)); B_YAW = 180.0
for f in list(range(530, 1152, 12)) + [1151]:
    br = math.sin(2 * math.pi * f / 190.0)
    lean = pchip([(530, 9.0), (760, 9.0), (800, 6.0), (930, 5.0), (1000, 2.0), (1151, 2.0)])(f)
    stand(HB, BRc, f, PBY + Vector((0, -0.05 * smoothstep((f - 990) / 40.0), 0)), B_YAW, flex=lean + 0.7 * br, stance=0.09)
    key_spine(BRc, f, flex=4.0 + 0.7 * br, twist=pchip([(530, 0), (780, 0), (820, -10), (920, -8), (960, 0), (1151, 0)])(f))
G1, G2, G3 = O["WS_Gear1"], O["WS_Gear2"], O["WS_Gear3"]
for g, rate in ((G1, 1.0), (G2, -60 / 36.0), (G3, 60 / 24.0)):
    g.rotation_mode = 'XYZ'
    for f in (1, 2815):
        g.rotation_euler = (0, 0, math.radians(rate * 0.9 * (f - 1))); g.keyframe_insert("rotation_euler", frame=f)
    set_interp(g, 'LINEAR')
# right hand: screwdriver tip on the big gear's hub screw (a small turning motion); left hand flat on the bench
HUB = G1.location + Vector((0, 0, 0.0095))
def sd_pose(f):
    tw = 6.0 * math.sin((f - 560) / 9.0) if 590 <= f <= 760 else 0.0
    X = Vector((-0.10, 0.45, -1.0)).normalized()            # shaft: down onto the hub, leaning toward him
    R = Matrix.Rotation(math.radians(tw), 4, X)
    tip_local = 0.1125
    lift = 0.0 if 580 <= f <= 770 else 0.03
    P0 = HUB - X * tip_local + Vector((0, 0, lift))
    return Matrix.Translation(P0) @ R @ KM((0, 0, 0), X, (0.0, -1.0, 0.0))
SD_REST = KM(Vector((WX + 0.20, BENCH_Y - 0.115, BENCH_TOP + 0.0215 + 0.008)), Vector((-1, 0.3, 0)), (0, 0, 1))
key_basis(SCREW, 1, SD_REST); set_interp(SCREW, 'CONSTANT')
SCREW.hide_render = True; SCREW.hide_viewport = True
GBY_ = BENCH_Y - 0.10
# his right hand holds the wooden crank handle on the big gear in a wrap grip (palm toward his left, fingers round the
# handle, thumb on the near side, wrist straight) and turns it: the hand follows the handle round (575-780)
KNOB = O["WS_GearKnob"]
for f in (536, 556, 566):
    surface_hand(BRc, "R", f, Vector((WX + 0.235, GBY_ - 0.055, BENCH_TOP + 0.021)), Vector((-0.15, 1.0, 0.0)), pose="relaxed",
                 pole=PBY + Vector((-0.35, 0.10, 0.55)), normal=Vector((0, 0, -1)), skin=0.012)
APPR = Vector((-1.0, 0.0, 0.0))
def knob_contact(f):
    fs(f); P = KNOB.matrix_world @ Vector((0, 0, 0.008))
    return P - APPR * 0.0085
for f in list(range(576, 781, 4)) + [780]:
    fs(f); sh = Wh(BOY, "upperarm01.R")
    key_pole(BRc, "R", f, sh + Vector((0.30, -0.25, -0.30)))
    grip_object(BOY, "R", f, KNOB, knob_contact(f), APPR, finger_dir=Vector((0.0, 1.0, 0.0)))
for f in (792, 799):
    surface_hand(BRc, "R", f, Vector((WX + 0.235, GBY_ - 0.055, BENCH_TOP + 0.021)), Vector((-0.15, 1.0, 0.0)), pose="relaxed",
                 pole=PBY + Vector((-0.35, 0.10, 0.55)), normal=Vector((0, 0, -1)), skin=0.012)
# the hand that laid it down: lower it onto the board beside the tool at 800 (hidden by the camera move to the toolbox)
surface_hand(BRc, "R", 806, Vector((WX + 0.22, BENCH_Y - 0.16, BENCH_TOP + 0.022)), Vector((0.3, 1, 0)), pose="relaxed", pole=PBY + Vector((-0.4, 0.1, 0.5)))
surface_hand(BRc, "R", 1151, Vector((WX + 0.22, BENCH_Y - 0.16, BENCH_TOP + 0.022)), Vector((0.3, 1, 0)), pose="relaxed", pole=PBY + Vector((-0.4, 0.1, 0.5)))
# left hand: flat on the bench (536-790), then on the toolbox end (820-1151): his father's box
for f in (536, 640, 760, 790):
    surface_hand(BRc, "L", f, Vector((WX - 0.06, BENCH_Y - 0.20, BENCH_TOP)), Vector((0.1, 1, 0)), pose="relaxed", pole=PBY + Vector((0.45, 0.1, 0.5)))
TB = O["WS_Toolbox"]
upd()
LID = TB.matrix_world @ Vector((0.15, 0.0, sc["TB_LID_Z"] - BENCH_TOP + 0.001))
log("toolbox lid hand", tuple(round(v, 3) for v in LID))
for f in (822, 870, 930, 1000, 1080, 1151):
    surface_hand(BRc, "L", f, LID + Vector((0, 0.008 * math.sin(f / 40.0), 0)), (TB.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized(), pose="flat_palm",
                 pole=PBY + Vector((0.45, 0.05, 0.5)), normal=Vector((0, 0, -1)), skin=0.012)
# head + face: absorbed by the gears (smile) -> turns to the toolbox -> looks up at the flashing window, worried
GEARPT = G1.location + Vector((0.03, 0, 0.01)); TBPT = (TB.matrix_world.translation + Vector((0, 0, 0.18)))
WINPT = Vector((WX, 1.3, 1.6))
for f, tgt in ((536, GEARPT), (700, GEARPT), (770, GEARPT), (800, TBPT), (900, TBPT), (930, TBPT), (950, WINPT), (985, WINPT + Vector((0.5, 0, -0.2))), (1012, Vector((WX + 1.5, -1.5, 1.2))), (1040, Vector((WX + 1.2, -1.0, 1.1))), (1068, WINPT), (1100, WINPT + Vector((-0.2, 0, 0))), (1151, WINPT)):
    look_at(BRc, f, tgt, blend=0.9)
for f, sm, br, sq, jw in ((536, 0.35, 0.2, 0.0, 0.0), (650, 0.55, 0.3, 0.1, 0.0), (760, 0.45, 0.2, 0.0, 0.0), (800, 0.1, -0.2, 0.0, 0.0),
                          (880, -0.1, -0.4, 0.0, 0.0), (950, -0.2, 0.7, 0.0, 0.15), (1050, -0.35, 0.5, 0.0, 0.1), (1151, -0.3, 0.6, 0.0, 0.1)):
    key_face(BOY, f, smile=sm, brow=br, squint=sq, jaw=jw)
blinks(BOY, [600, 690, 820, 905, 1010, 1095])
saccades(BRc, 536, 1150, every=45, amp=(2, 3), seed=9)
# police lights: red/blue alternate (6 per s) from 930
pr = bpy.data.materials["M_PolRed"].node_tree.nodes["Emission"]; pbm = bpy.data.materials["M_PolBlue"].node_tree.nodes["Emission"]
LR_, LB_ = O["WS_PolRedL"], O["WS_PolBlueL"]
for f in range(1, 1160, 5):
    on = f >= 930
    ph = ((f - 930) // 10) % 2 if on else -1
    rv = 30.0 if ph == 0 else (1.0 if on else 0.0); bv = 30.0 if ph == 1 else (1.0 if on else 0.0)
    pr.inputs["Strength"].default_value = rv; pr.inputs["Strength"].keyframe_insert("default_value", frame=f)
    pbm.inputs["Strength"].default_value = bv; pbm.inputs["Strength"].keyframe_insert("default_value", frame=f)
    LR_.data.energy = 500.0 if ph == 0 else 0.0; LR_.data.keyframe_insert("energy", frame=f)
    LB_.data.energy = 700.0 if ph == 1 else 0.0; LB_.data.keyframe_insert("energy", frame=f)
for d_ in (LR_.data, LB_.data): set_interp(d_, 'CONSTANT')
log("S4-6 done")

# ================================================================== S7  CELL A (1148-1242): four years. At the bars again.
cut(PRIS, 1147)
PA = Vector((-0.40, 0.42, 0.0))
for f in list(range(1148, 1243, 12)) + [1242]:
    br = math.sin(2 * math.pi * f / 200.0)
    stand(HP, PR, f, PA, 0.0, flex=4.0 + 0.8 * br)
    key_spine(PR, f, flex=3.0 + 0.8 * br)
for f in (1148, 1242):
    hold_bar(PR, "L", f, GP_A7, 1.40, PA + Vector((0.45, 0.25, 1.05)))
    hold_bar(PR, "R", f, GP_A5, 1.36, PA + Vector((-0.45, 0.25, 1.05)))
for f, yw, pt in ((1148, -8, -4), (1200, -4, -8), (1242, 0, -12)):
    key_head(PR, f, yw, pt)
for f, sm, br, sq in ((1148, -0.3, -0.5, 0.2), (1242, -0.35, 0.3, 0.0)):
    key_face(PRIS, f, smile=sm, brow=br, squint=sq)
blinks(PRIS, [1170, 1225])
log("S7 done")

# ================================================================== S8  YARD (1243-1495): over the wire, he runs
cut(PRIS, 1242)
PC = Vector((-4.05, 10.75, 0.0)); Y_RUN = 90.0
def run_arms(f, ph, amp=1.0):
    """pumping running arms: elbows ~90 deg, hands swing fore/aft at chest-waist height, close to the body but clear of it"""
    fs(f); fwd = yaw_dir(HP_yaw(f))
    for s in "LR":
        sg = 1 if s == "L" else -1
        sh = Wh(PRIS, "upperarm01." + s); lat = Vector((-fwd.y, fwd.x, 0)) * sg
        sw = math.sin(ph + (0 if s == "L" else math.pi)) * amp
        Wp = sh + fwd * (0.10 + 0.20 * sw) + Vector((0, 0, -0.34 + 0.10 * max(0, sw))) + lat * 0.10
        d = (fwd * 0.9 + Vector((0, 0, 0.25 + 0.3 * sw)) - lat * 0.25).normalized()
        apply_pose(PRIS, s, "relaxed", f, amount=1.0)
        apply_pose(PRIS, s, "power_fist", f, amount=0.5)
        HP.key_hand(s, f, Wp, d, -lat, pole=sh + Vector((0, 0, -0.30)) - fwd * 0.45 + lat * 0.20)
RUNP = path_fn([(1391, (-4.05, 10.75)), (1400, (-3.92, 10.80)), (1420, (-3.2, 11.0)), (1495, (0.6, 11.6))])
_yr = yaw_from_path(RUNP, 1391, 1495, end_yaw=80.0)
def HP_yaw(f): return 70.0 if f < 1391 else _yr(f)
# crouched at the fence foot (he has just dropped down): rise 1292-1380, turn to run
for f in (1243, 1292, 1310, 1330, 1350, 1370, 1385, 1391):
    u = smoothstep((f - 1300) / 80.0)
    stand(HP, PR, f, PC, 70.0, flex=28.0 * (1 - u) + 6.0, dz=-0.30 * (1 - u) - 0.02)
    key_spine(PR, f, flex=22.0 * (1 - u) + 4.0, twist=-8.0 * (1 - u))
    for s in "LR":
        sg = 1 if s == "L" else -1
        fs(f); fwd = yaw_dir(70.0); lat = Vector((-fwd.y, fwd.x, 0)) * sg
        knee = Wh(PRIS, "lowerleg01." + s)
        # hands rest on the knees while crouched, then drop to the sides as he stands
        if f < 1350:
            surface_hand(PR, s, f, knee + fwd * 0.05 + Vector((0, 0, 0.06)), fwd * 0.6 + Vector((0, 0, -0.3)), pose="relaxed",
                         pole=knee + lat * 0.35 + Vector((0, 0, 0.3)), normal=Vector((0, 0, -1)), skin=0.03)
        else:
            hang_hand(PR, s, f, swing=0.06, bend=0.35, out=0.03)
HP.walk(RUNP, HP_yaw, 1391, 1495, stride=1.15, duty=0.42, lift=0.14, bob=0.03, crouch=0.06, lean=12.0, step=1)
dist = 0.0; prev = RUNP(1391)
for f in range(1391, 1496):
    p = RUNP(f); dist += (p - prev).length; prev = p
    if (f - 1391) % 2 and f != 1495: continue
    run_arms(f, 2 * math.pi * dist / 1.15, amp=min(1.0, (f - 1391) / 12.0))
for f, tgt in ((1243, Vector((-4.0, 10.0, 3.4))), (1300, Vector((-4.0, 10.0, 3.0))), (1360, Vector((6.0, 13.0, 1.5))), (1430, Vector((6.0, 12.0, 1.6))), (1470, Vector((-8.0, 6.5, 6.5))), (1495, Vector((-8.0, 6.5, 6.5)))):
    look_at(PR, f, tgt, blend=0.8)
for f, sm, br, jw in ((1243, -0.2, 0.6, 0.2), (1340, -0.1, 0.4, 0.3), (1420, 0.0, 0.2, 0.35), (1470, -0.3, 0.9, 0.3)):
    key_face(PRIS, f, smile=sm, brow=br, jaw=jw)
blinks(PRIS, [1280, 1360, 1440])
# the searchlight sweeps the yard, finds him at 1445
SEARCH = O["YARD_SearchPivot"]; SEARCH.rotation_mode = 'XYZ'
def aim_search(f, tgt):
    d = Vector(tgt) - SEARCH.location
    yaw = math.atan2(-d.x, d.y) + math.pi       # pivot local -Y faces the target
    pitch = math.atan2(d.z, d.to_2d().length)
    SEARCH.rotation_euler = (-pitch, 0, yaw); SEARCH.keyframe_insert("rotation_euler", frame=f)
for f, tgt in ((1, (2.0, 14.0, 0.0)), (1243, (-4.0, 10.0, 3.0)), (1300, (-1.0, 12.0, 0.0)), (1380, (2.5, 14.0, 0.0)), (1430, (0.0, 11.5, 0.5)), (1450, (-0.2, 11.4, 1.0)), (1495, (0.6, 11.6, 1.2)), (1820, (0.6, 11.6, 1.2)), (1848, (5.05, 4.6, 1.75)), (1860, (5.0, 4.7, 1.8)), (1900, (0.6, 11.6, 1.2)), (2400, (0.6, 11.6, 1.2)), (2560, (-9.0, 16.0, 0.0)), (2815, (-12.0, 15.0, 0.0))):
    fs(f); tg = Vector(tgt)
    if 1450 <= f < 1496: tg = Wh(PRIS, "spine03")
    aim_search(f, tg)
log("S8 done")

# ================================================================== S9-S10  SOLITARY (1496-1856): at the window; the saw; the bars
cut(PRIS, 1495)
PS = Vector((5.13, 2.74, 0.0)); W_YAW = 180.0
for f in list(range(1496, 1857, 10)) + [1856]:
    br = math.sin(2 * math.pi * f / 210.0)
    sawing = 1725 <= f <= 1810
    stand(HP, PR, f, PS, W_YAW, flex=3.0 + 0.8 * br + (2.0 if sawing else 0.0))
    key_spine(PR, f, flex=2.0 + 0.6 * br, twist=(-5.0 if f > 1700 else 0.0))
for f in (1496, 1700, 1856):
    hold_bar(PR, "L", f, GP_S1, 1.46, PS + Vector((-0.55, -0.15, 0.95)))
# right hand: rests on the sill beside the saw (1496-1690), grips it (1700), lifts it to the bar and saws (1725-1807)
SILL_Z = 1.12
SAW_REST = KM(Vector((5.44, 3.04, SILL_Z + 0.0165 * 1.5)), Vector((-1, -0.12, 0)), (0, 0, 1))
key_basis(SAW, 1, SAW_REST)
for f in (1496, 1600, 1680):
    surface_hand(PR, "R", f, Vector((5.42, 2.97, SILL_Z + 0.002)), Vector((0.1, 1, 0)), pose="relaxed", pole=PS + Vector((0.6, -0.2, 0.9)), skin=0.012)
BAR_X = 5.23; CUT_Z = 1.30
def saw_pose(f):
    if f <= 1700: return SAW_REST
    if f < 1724:
        u = smoothstep((f - 1700) / 24.0)
        A = SAW_REST
        B = saw_pose(1724)
        la, qa, _ = A.decompose(); lb, qb, _ = B.decompose()
        if qa.dot(qb) < 0: qb = -qb
        M = qa.slerp(qb, u).to_matrix().to_4x4(); M.translation = la.lerp(lb, u) + Vector((0, -0.06, 0.05)) * math.sin(math.pi * u); return M
    depth = 0.0 if f < 1730 else min(0.024, 0.024 * (f - 1730) / 77.0)
    stroke = 0.0 if f > 1808 else 0.045 * math.sin((f - 1724) * 2 * math.pi / 16.0)
    # blade horizontal, teeth toward +y into the bar; contact at blade local x = 0.14 +- stroke
    X = Vector((-1, 0, 0)); Y = Vector((0, -1, 0)); Z = X.cross(Y)
    R = Matrix((X, Y, Z)).transposed().to_4x4()
    contact = Vector((BAR_X, 3.125 - 0.014 + depth + 0.0078 * SAW_S, CUT_Z))
    R.translation = contact - Matrix((X, Y, Z)).transposed() @ Vector((0.14 * SAW_S + stroke, 0.0, 0.0))
    return R
SAW.rotation_mode = 'QUATERNION'
for f in sorted(set(list(range(1700, 1857, 2)) + [1856])):
    key_prop_hand(PR, "R", f, saw_pose(f), R_SAW, pose="wrap_grip", pole=PS + Vector((0.65, -0.1, 0.8)), search=True)
for f in (1690, 1696):
    surface_hand(PR, "R", f, Vector((5.40, 3.00, SILL_Z + 0.03)), Vector((0.1, 1, 0)), pose="relaxed", pole=PS + Vector((0.6, -0.2, 0.9)))
upd()
c = SAW.constraints.new('CHILD_OF'); c.target = PRIS; c.subtarget = "wrist.R"
c.influence = 0.0; c.keyframe_insert("influence", frame=1699); c.influence = 1.0; c.keyframe_insert("influence", frame=1700)
fs(1700); c.inverse_matrix = (PRIS.matrix_world @ PRIS.pose.bones["wrist.R"].matrix).inverted() @ SAW_REST
key_basis(SAW, 1699, SAW_REST); key_basis(SAW, 1700, Matrix.Identity(4)); set_interp(SAW, 'CONSTANT')
set_interp(SAW, 'CONSTANT', "constraints")
vis(SAW, 1, False); vis(SAW, 1490, True); vis(SAW, 1860, False)
# the cut: a dark groove ring that deepens on the bar; filings drop as he saws
M_GROOVE = bpy.data.materials.new("M_Groove"); M_GROOVE.use_nodes = True
M_GROOVE.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.75, 0.78, 0.82, 1)
M_GROOVE.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
bpy.ops.mesh.primitive_cylinder_add(radius=0.0146, depth=0.0016, location=(BAR_X, 3.125, CUT_Z), vertices=24)
GRV = bpy.context.active_object; GRV.name = "SOL_CutRing"; GRV.data.materials.append(M_GROOVE)
GRV.scale = (1, 1, 0.01); GRV.keyframe_insert("scale", frame=1730); GRV.scale = (1, 1, 1.0); GRV.keyframe_insert("scale", frame=1760)
vis(GRV, 1, False); vis(GRV, 1730, True); vis(GRV, 1860, False)
# filings: a small particle emitter at the cut
bpy.ops.mesh.primitive_plane_add(size=0.01, location=(BAR_X, 3.10, CUT_Z - 0.004))
EM = bpy.context.active_object; EM.name = "SOL_FilingEmitter"
bpy.ops.mesh.primitive_ico_sphere_add(radius=0.0012, subdivisions=1, location=(0, -50, -50)); DUST = bpy.context.active_object; DUST.name = "SOL_Filing"
DUST.data.materials.append(M_STEEL)
ps = EM.modifiers.new("filings", 'PARTICLE_SYSTEM').particle_system.settings
ps.count = 260; ps.frame_start = 1732; ps.frame_end = 1806; ps.lifetime = 40; ps.emit_from = 'FACE'
ps.normal_factor = 0.0; ps.factor_random = 0.25; ps.object_align_factor = (0, -0.3, -0.2); ps.render_type = 'OBJECT'; ps.instance_object = DUST
ps.particle_size = 1.0; ps.size_random = 0.6; ps.effector_weights.gravity = 1.0; ps.use_rotations = True; ps.rotation_factor_random = 1.0
EM.show_instancer_for_render = False
for f, tgt in ((1496, Vector((5.1, 3.6, 1.9))), (1560, Vector((5.1, 3.8, 1.8))), (1620, Vector((5.3, 3.3, 1.3))), (1690, Vector((5.36, 3.04, 1.14))),
               (1720, Vector((5.25, 3.1, 1.30))), (1810, Vector((5.23, 3.12, 1.30))), (1856, Vector((5.1, 3.8, 1.6)))):
    look_at(PR, f, tgt, blend=0.9)
for f, sm, br, sq in ((1496, -0.3, -0.5, 0.1), (1590, -0.4, -0.3, 0.0), (1640, 0.0, -0.4, 0.3), (1700, 0.2, -0.5, 0.4), (1800, 0.1, -0.6, 0.4), (1850, 0.45, 0.2, 0.0)):
    key_face(PRIS, f, smile=sm, brow=br, squint=sq)
blinks(PRIS, [1530, 1610, 1680, 1770, 1840])
log("S9-10 done")

# ================================================================== S11  CORRIDOR (1858-2178): the toothpaste "gun", silhouetted in the doorway, then out
cut(PRIS, 1857)
PT = Vector((-7.85, -1.20, 0.0)); T_YAW = 90.0           # facing +x, down the corridor toward the guards (the camera)
for f in list(range(1858, 2106, 10)) + [2105]:
    br = math.sin(2 * math.pi * f / 180.0)
    back = 0.10 * smoothstep((f - 2040) / 60.0)            # a half step back as he points
    stand(HP, PR, f, PT + Vector((-back, 0, 0)), T_YAW, flex=1.0 + 0.8 * br - 4.0 * smoothstep((f - 2030) / 30.0))
    key_spine(PR, f, flex=1.0 + 0.6 * br, twist=-8.0 * smoothstep((f - 2030) / 30.0))
def tube_hand(f, phase=None):
    """hand-first: a fist with the thumb up (pistol grip); the tube rides the wrist (Child Of), barrel along the fingers"""
    fs(f); fwd = yaw_dir(T_YAW if phase != "run" else out_yaw(f)); up = Vector((0, 0, 1))
    sh = Wh(PRIS, "upperarm01.R"); lat_in = Vector((-fwd.y, fwd.x, 0))      # toward his left (medial for the right hand)
    if phase == "run":
        Wp = sh + fwd * 0.16 + Vector((0, 0, -0.32)) + lat_in * 0.06; d = (fwd + up * 0.35).normalized()
    elif f < 2030:   # held in front of his chest, turned slowly as he looks at it
        tw = math.radians(14.0 * math.sin((f - 1858) / 35.0))
        Wp = sh + fwd * 0.26 + lat_in * 0.12 + Vector((0, 0, -0.17))
        d = (fwd * math.cos(0.7 + tw) + lat_in * math.sin(0.7 + tw)).normalized()
    else:            # raised and pointed at the guards (the camera line), arm almost straight, at shoulder height
        u = smoothstep((f - 2030) / 16.0)
        W0 = sh + fwd * 0.26 + lat_in * 0.12 + Vector((0, 0, -0.17)); W1 = sh + fwd * 0.46 + lat_in * 0.05 + Vector((0, 0, -0.07))
        Wp = W0.lerp(W1, u)
        d0 = (fwd * math.cos(0.7) + lat_in * math.sin(0.7)).normalized(); d = d0.lerp(fwd, u).normalized()
        if f > 2046: Wp = Wp + fwd * 0.01 * math.sin((f - 2046) / 9.0)
    n = up.cross(d).normalized()
    HP.key_hand("R", f, Wp, d, n, pole=sh + Vector((0, 0, -0.5)) - lat_in * 0.35 - fwd * 0.1)
    apply_pose(PRIS, "R", "wrap_grip", f)
TUBE.rotation_mode = 'QUATERNION'
for f in sorted(set(list(range(1858, 2106, 3)) + [2105])):
    tube_hand(f)
for f in (1858, 1960, 2040, 2105):
    hang_hand(PR, "L", f, swing=0.04, bend=0.3, out=0.02)
c = TUBE.constraints.new('CHILD_OF'); c.target = PRIS; c.subtarget = "wrist.R"
fs(1900); TUBE.matrix_world = W(PRIS, "wrist.R") @ R_TUBE
c.inverse_matrix = (PRIS.matrix_world @ PRIS.pose.bones["wrist.R"].matrix).inverted() @ TUBE.matrix_world
TUBE.matrix_basis = Matrix.Identity(4)
vis(TUBE, 1, False); vis(TUBE, 1850, True); vis(TUBE, 2185, False)
# turn and run out through the bright doorway (2105-2178)
OUTP = path_fn([(2105, (-7.95, -1.20)), (2118, (-8.05, -1.20)), (2178, (-9.55, -1.18))])
def out_yaw(f): return pchip([(2105, 90.0), (2122, -90.0), (2178, -90.0)])(f)
HP.walk(OUTP, out_yaw, 2105, 2178, stride=0.95, duty=0.5, lift=0.11, bob=0.025, crouch=0.04, lean=9.0, step=1)
for f in range(2106, 2179, 3):
    hang_hand(PR, "L", f, swing=0.12 * math.sin((f - 2106) / 6.0), bend=0.45)
    tube_hand(f, phase="run")
for f, tgt in ((1858, None), (1960, None), (2040, Vector((-3.0, -1.2, 1.55))), (2100, Vector((-3.0, -1.2, 1.55))), (2125, Vector((-12.0, -1.2, 1.5)))):
    if tgt is None:
        fs(f); tgt = O["ToothpasteTube"].matrix_world.translation if f > 1858 else Vector((-6.0, -1.2, 1.1))
    look_at(PR, f, tgt, blend=0.9)
for f, sm, br, sq in ((1858, 0.1, -0.2, 0.2), (1960, 0.25, -0.2, 0.3), (2040, -0.1, -0.7, 0.5), (2100, -0.1, -0.7, 0.5), (2150, 0.0, 0.3, 0.0)):
    key_face(PRIS, f, smile=sm, brow=br, squint=sq)
blinks(PRIS, [1890, 1990, 2080])
log("S11 done")

# ================================================================== S12-S13  SOLITARY (2179-2620): the decades. He sits on the bunk; his hair greys.
cut(PRIS, 2178)
P_BUNK = Vector((5.72, 1.45, 0.60)); B2_YAW = -90.0
fs(2179)
PZ2 = seat_snap(HP, PR, 2179, P_BUNK, B2_YAW, P_CL, 0.53, (5.72, 1.45), r=0.14); P_BUNK.z = PZ2
FEET_B = {"L": Vector((5.28, 1.33, PR.BN["foot.L"].head_local.z)), "R": Vector((5.28, 1.58, PR.BN["foot.R"].head_local.z))}
pris_seated(2179, 2620, lambda f: pchip([(2179, 16.0), (2300, 20.0), (2450, 24.0), (2560, 20.0), (2620, 18.0)])(f) + 5.0 * math.sin((f - 2179) / 17.0),
            P_BUNK, B2_YAW, FEET_B, twistf=lambda f: 9.0 * math.sin(f / 45.0), step=8)
# forearms on the thighs, hands loosely together over the knees
for f in list(range(2179, 2621, 40)) + [2620]:
    fs(f)
    for s in "LR":
        sg = 1 if s == "L" else -1
        kn = Wh(PRIS, "lowerleg01." + s)
        fwd = yaw_dir(B2_YAW); lat = Vector((-fwd.y, fwd.x, 0)) * sg
        surface_hand(PR, s, f, kn + fwd * 0.07 - lat * 0.03 + Vector((0, 0, 0.055)), (fwd * 0.7 - lat * 0.5).normalized(), pose="relaxed",
                     pole=kn + lat * 0.4 + Vector((0, 0, 0.35)) - fwd * 0.2, normal=Vector((0, 0, -1)), skin=0.03)
for f, yw, pt in ((2179, 0, 3), (2225, -30, -12), (2270, -10, 6), (2310, 22, -8), (2350, 5, 8), (2395, -28, -14), (2440, 8, 4), (2480, 25, -10), (2520, 0, 6), (2560, -20, -6), (2620, 0, 0)):
    key_head(PR, f, yw, pt)
for f, sm, br, sq in ((2179, -0.2, -0.3, 0.1), (2300, -0.3, -0.4, 0.2), (2450, -0.35, -0.2, 0.2), (2560, -0.1, 0.1, 0.1), (2620, 0.0, 0.0, 0.0)):
    key_face(PRIS, f, smile=sm, brow=br, squint=sq)
blinks(PRIS, [2215, 2290, 2370, 2440, 2520, 2590])
saccades(PR, 2179, 2620, every=60, amp=(2, 3), seed=4)
# the hair greys over the decades (one model, one hair mesh): toward a desaturated, lighter copy of the same strand texture
for m_ in bpy.data.materials:
    nd = m_.node_tree.nodes.get("AGE_MIX") if m_.use_nodes else None
    if nd:
        tex = [n_ for n_ in m_.node_tree.nodes if n_.type == 'TEX_IMAGE']
        src = tex[0].outputs["Color"] if tex else (nd.inputs['A'].links[0].from_socket if nd.inputs['A'].is_linked else None)
        if src is not None:
            hs = m_.node_tree.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.0
            hs.inputs["Value"].default_value = 2.3
            m_.node_tree.links.new(src, hs.inputs["Color"]); m_.node_tree.links.new(hs.outputs["Color"], nd.inputs['B'])
        for f, v in ((1, 0.0), (2240, 0.0), (2520, 0.85), (2815, 0.85)):
            nd.inputs["Factor"].default_value = v; nd.inputs["Factor"].keyframe_insert("default_value", frame=f)
# ageing his face with the decades (2240-2520): MPFB's old skin texture (wrinkles, spots) blended into the same
# skin, and a small sag shape key (jowls and cheeks a few mm down, under-eye bags); his eyebrows grey with the hair
PB_ = O["Pris.body"]
OLD = bpy.data.images.load("/root/.config/blender/5.2/extensions/.user/user_default/mpfb/data/skins/old_caucasian_male/old_lightskinned_male_diffuse.png")
OLD.name = "old_lightskinned_male_diffuse"
gnode = [n for n in PB_.data.materials[0].node_tree.nodes if n.type == 'GROUP'][0]; gt = gnode.node_tree
dt = gt.nodes["DiffuseTexture"]
ot = gt.nodes.new("ShaderNodeTexImage"); ot.image = OLD; ot.name = "OldTexture"
if dt.inputs["Vector"].is_linked: gt.links.new(dt.inputs["Vector"].links[0].from_socket, ot.inputs["Vector"])
mx = gt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.name = "AGE_SKIN"
outs = list(dt.outputs["Color"].links)
gt.links.new(dt.outputs["Color"], mx.inputs["A"]); gt.links.new(ot.outputs["Color"], mx.inputs["B"])
for lk in outs: gt.links.new(mx.outputs["Result"], lk.to_socket)
for f, v in ((1, 0.0), (2240, 0.0), (2520, 1.0), (2815, 1.0)):
    mx.inputs["Factor"].default_value = v; mx.inputs["Factor"].keyframe_insert("default_value", frame=f)
me = PB_.data
if not me.shape_keys: PB_.shape_key_add(name="Basis")
sag = PB_.shape_key_add(name="age_sag")
eyeL = PR.BN["eye.L"].head_local; hd_ = PR.BN["head"].head_local
ez = eyeL.z; fy = eyeL.y
for i, v in enumerate(me.vertices):
    co = v.co; dx = abs(co.x)
    if co.y > fy + 0.06 or co.y < fy - 0.05: continue           # face front only
    # jowls / lower cheeks: between mouth and chin, lateral
    if ez - 0.135 < co.z < ez - 0.045 and 0.025 < dx < 0.075:
        w = min(1.0, (dx - 0.025) / 0.03) * math.sin(math.pi * (co.z - (ez - 0.135)) / 0.09)
        sag.data[i].co = co + Vector((0, 0.002 * w, -0.008 * w))
    # under-eye bags
    elif ez - 0.032 < co.z < ez - 0.012 and 0.012 < dx < 0.048:
        w = math.sin(math.pi * (co.z - (ez - 0.032)) / 0.02) * math.sin(math.pi * (dx - 0.012) / 0.036)
        sag.data[i].co = co + Vector((0, -0.0026 * w, -0.0014 * w))
for f, v in ((1, 0.0), (2240, 0.0), (2520, 1.0), (2815, 1.0)):
    sag.value = v; sag.keyframe_insert("value", frame=f)
for c_ in PRIS.children:
    if c_.type == 'MESH' and "eyebrow" in c_.name.lower():
        for m_ in c_.data.materials:
            p_ = m_.node_tree.nodes.get("Principled BSDF")
            src_ = p_.inputs["Base Color"].links[0].from_socket if p_ and p_.inputs["Base Color"].is_linked else None
            if src_ is None: continue
            hs = m_.node_tree.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.0; hs.inputs["Value"].default_value = 3.0
            mxb = m_.node_tree.nodes.new("ShaderNodeMix"); mxb.data_type = 'RGBA'
            m_.node_tree.links.new(src_, hs.inputs["Color"]); m_.node_tree.links.new(src_, mxb.inputs["A"]); m_.node_tree.links.new(hs.outputs["Color"], mxb.inputs["B"])
            m_.node_tree.links.new(mxb.outputs["Result"], p_.inputs["Base Color"])
            for f, v in ((1, 0.0), (2240, 0.0), (2520, 0.8), (2815, 0.8)):
                mxb.inputs["Factor"].default_value = v; mxb.inputs["Factor"].keyframe_insert("default_value", frame=f)
log("ageing: skin mix, sag shape key, eyebrows")
for m_ in bpy.data.materials:
    if m_.name.startswith("M_Slot"): m_.node_tree.nodes["Emission"].inputs["Strength"].default_value = 2.5
# time-lapse light through the window: day/night cycles (sun patch sweeps), then dusk for the ending
SW = O["SOL_Win"]
for f in range(1, 2816, 6):
    if f < 2190: e, col_ = 120.0, (0.85, 0.92, 1.0)
    elif f < 2570:
        ph = ((f - 2190) % 76) / 76.0; dayv = max(0.0, math.sin(2 * math.pi * ph))
        e = 40.0 + 520.0 * dayv; col_ = (1.0, 0.85 + 0.1 * dayv, 0.65 + 0.3 * dayv)
    else: e, col_ = 160.0, (1.0, 0.60, 0.35)
    SW.data.energy = e; SW.data.keyframe_insert("energy", frame=f)
    SW.data.color = col_; SW.data.keyframe_insert("color", frame=f)
    ang = ((f - 2190) % 76) / 76.0 if 2190 <= f < 2570 else 0.5
    SW.location = (5.10 + 0.9 * (ang - 0.5), 3.6, 1.6 + 0.6 * math.sin(math.pi * ang)); SW.keyframe_insert("location", frame=f)
log("S12-13 done")

# ================================================================== S15  SOLITARY window (2621-2815): an old man at the bars, still inside
cut(PRIS, 2620)
PS2 = Vector((5.11, 2.76, 0.0))
for f in list(range(2621, 2816, 12)) + [2815]:
    br = math.sin(2 * math.pi * f / 220.0)
    stand(HP, PR, f, PS2, W_YAW, flex=5.0 + 0.8 * br)
    key_spine(PR, f, flex=5.0 + 0.7 * br)
for f in (2621, 2815):
    hold_bar(PR, "L", f, GP_S1, 1.46, PS2 + Vector((-0.55, -0.15, 0.95)))
    hold_bar(PR, "R", f, GP_S2, 1.46, PS2 + Vector((0.55, -0.15, 0.95)))
for f, tgt in ((2621, Vector((5.2, 10.4, 0.3))), (2700, Vector((5.2, 10.4, 0.3))), (2760, Vector((5.1, 9.0, 1.2))), (2815, Vector((5.1, 8.0, 1.4)))):
    look_at(PR, f, tgt, blend=0.85)
for f, sm, br in ((2621, 0.0, 0.2), (2720, 0.15, 0.3), (2815, 0.25, 0.2)):
    key_face(PRIS, f, smile=sm, brow=br)
blinks(PRIS, [2660, 2740, 2800])
log("S15 done")

# ================================================================== S14  THE PROTEST (2560-2722): a real street outside the prison
# Four people on the pavement outside the fence, facing the street (the prison and his lit window behind them), each
# holding a blank sign on a pole with both hands (grip_object on the pole), pumping it as they chant; candles at their feet.
PROT_POS = [(4.30, 11.30, 186.0), (5.10, 11.45, 177.0), (5.90, 11.32, 184.0), (6.70, 11.48, 172.0)]
PZ0 = 0.12                                        # the pavement top
for i, r in enumerate(PROTS):
    ctrl = CTRL[r.name]; H = HUM[r.name]; x, y, yaw = PROT_POS[i]; pos = Vector((x, y, PZ0))
    pole = O["PROT_Pole%d" % (i + 1)]; pole.rotation_mode = 'XYZ'
    ph = i * 1.7; per = 52.0 + 6 * i
    KEYS_P = list(range(2556, 2726, 8)) + [2725]
    MP = {}
    for f in KEYS_P:
        br = math.sin(2 * math.pi * f / 190.0 + ph)
        stand(H, ctrl, f, pos + Vector((0.006 * math.sin(f / 31.0 + ph), 0, 0)), yaw, flex=1.5 + 0.8 * br, dz=PZ0)
        key_spine(ctrl, f, flex=1.0 + 0.6 * br, twist=3.0 * math.sin(f / 40.0 + ph))
        fs(f); fwd = yaw_dir(yaw); chest = Wh(r, "spine03")
        shz = (Wh(r, "upperarm01.L").z + Wh(r, "upperarm01.R").z) / 2
        bob = 0.05 * max(0.0, math.sin(2 * math.pi * (f - 2556) / per + ph))
        rgt = -Vector((-fwd.y, fwd.x, 0))                # the person's right
        P = chest + fwd * (0.25 if i != 1 else 0.15) + rgt * (0.12 if i != 1 else 0.07)   # the pole at their right side, within both hands' reach
        base = shz - 0.05 - 1.00 + bob                  # upper hand just below the shoulders (pole z 1.00), lower hand at 0.76
        MP[f] = Matrix.Translation((P.x, P.y, base)) @ Matrix.Rotation(math.radians(yaw - 180.0), 4, 'Z')
        for s_ in "RL":
            sg = 1 if s_ == "L" else -1
            sh = Wh(r, "upperarm01." + s_); lat = Vector((-fwd.y, fwd.x, 0)) * sg
            key_pole(ctrl, s_, f, sh + Vector((0, 0, -0.35)) + lat * 0.30 - fwd * 0.15)
    # the right hand is posed round the upright pole path at every key (thumb up, fingers wrapped), the pole follows it
    for f in KEYS_P:
        fs(f); C = MP[f] @ Vector((0, 0, 1.00)); sh = Wh(r, "upperarm01.R")
        appr = (C - sh); appr.z = 0; appr.normalize()
        pose_grip(r, "R", f, C, (0, 0, 1), appr, pose="wrap_grip", hole=0.026,
                  pole=sh + Vector((0, 0, -0.35)) - Vector((-yaw_dir(yaw).y, yaw_dir(yaw).x, 0)) * 0.30 - yaw_dir(yaw) * 0.15)
    f0 = KEYS_P[0]
    pole.animation_data_clear()
    # Child Of the right wrist for LOCATION only: the pole goes wherever the hand goes and stays upright
    cP = pole.constraints.new('CHILD_OF'); cP.target = r; cP.subtarget = "wrist.R"; cP.inverse_matrix = Matrix.Identity(4)
    cP.use_rotation_x = cP.use_rotation_y = cP.use_rotation_z = False
    cP.use_scale_x = cP.use_scale_y = cP.use_scale_z = False
    fs(f0); wpos = W(r, "wrist.R").translation.copy()
    pole.matrix_basis = Matrix.Translation(MP[f0].translation - wpos) @ MP[f0].to_3x3().to_4x4()
    if i == 1:     # Prot2 carries his sign one-handed (right hand on the pole), left arm relaxed at his side
        for f in KEYS_P:
            hang_hand(ctrl, "L", f, swing=0.03 * math.sin(f / 30.0), bend=0.25, out=0.02)
    for f in ([] if i == 1 else KEYS_P):
        fs(f); Mp = pole.matrix_world
        C = Mp @ Vector((0, 0, 0.84)); sh = Wh(r, "upperarm01.L")
        appr = (C - sh); appr.z = 0; appr.normalize()
        pose_grip(r, "L", f, C, (0, 0, 1), appr, pose="wrap_grip", hole=0.026,
                  pole=sh + Vector((0, 0, -0.35)) + Vector((-yaw_dir(yaw).y, yaw_dir(yaw).x, 0)) * 0.30 - yaw_dir(yaw) * 0.15)
        if f in (2556, 2636, 2716):
            fs(f); log("POLE grips", r.name, f, "L palm-axis mm", round((Wh(r, "wrist.L").lerp(Wh(r, "finger3-1.L"), 0.55) - C).length * 1000))
    for f, yw, pt in ((2556, 4 * (i % 2) - 2, -2), (2600, -10 + 6 * i, 0), (2640, 8 - 5 * i, -3), (2680, -6 + 4 * i, -1), (2725, 0, -2)):
        key_head(ctrl, f, yw, pt)
    for f in range(2556, 2726, 20):
        chant = 0.35 if ((f // 20) + i) % 2 == 0 else 0.08
        key_face(r, f, smile=-0.05, brow=-0.35, jaw=chant)
    blinks(r, [2575 + 13 * i, 2640 + 7 * i, 2700 - 5 * i])
    rig_vis(r, 1, False); rig_vis(r, 2560, True); rig_vis(r, 2722, False)
    for o in (pole, O["PROT_Sign%d" % (i + 1)]):
        vis(o, 1, False); vis(o, 2560, True); vis(o, 2722, False)
# a warm street light on their faces
ld = bpy.data.lights.new("PROT_Key", 'AREA'); ld.energy = 420; ld.size = 2.2; ld.color = (1.0, 0.80, 0.58)
LK = bpy.data.objects.new("PROT_Key", ld); sc.collection.objects.link(LK); LK.location = (4.6, 14.6, 3.4)
LK.rotation_euler = (Vector((5.4, 11.3, 1.5)) - LK.location).to_track_quat('-Z', 'Y').to_euler()
log("S14 protest done")

# ================================================================== audit: the file on the teeth edge, the hands on the file, the wrist bend
def wbend(rig, s_):
    fa = (Wh(rig, "wrist." + s_) - Wh(rig, "lowerarm02." + s_)).normalized(); hd_ = (Wh(rig, "finger3-1." + s_) - Wh(rig, "wrist." + s_)).normalized()
    return math.degrees(fa.angle(hd_))
mx_gap = mx_hand = mx_bend = 0.0
for f in range(268, 393, 2):
    fs(f)
    Mf = FILE.matrix_world; face_x = (Mf @ Vector((0.1, 0, 0.00225))).x
    gap = abs(face_x - edge_x(f))
    hand_err = ((W(PRIS, "wrist.R") @ R_FILE).translation - Mf.translation).length
    mx_gap = max(mx_gap, gap); mx_hand = max(mx_hand, hand_err); mx_bend = max(mx_bend, wbend(PRIS, "R"))
log("AUDIT filing 268-392: file face to teeth edge max %.1f mm, handle to grip max %.1f mm, right wrist bend max %.0f deg" % (mx_gap * 1000, mx_hand * 1000, mx_bend))
mb = 0.0; mk = 0.0
for f in range(576, 781, 4):
    fs(f); mb = max(mb, wbend(BOY, "R"))
    hp = Wh(BOY, "wrist.R").lerp(Wh(BOY, "finger3-1.R"), 0.55); ka = KNOB.matrix_world @ Vector((0, 0, 0.008))
    mk = max(mk, (Vector((hp.x, hp.y, 0)) - Vector((ka.x, ka.y, 0))).length)
log("AUDIT knob 576-780: palm centre to handle axis max %.1f mm, wrist bend max %.0f deg" % (mk * 1000, mb))
def palm_pt(rig, s_):
    return Wh(rig, "wrist." + s_).lerp(Wh(rig, "finger3-1." + s_), 0.55)
worst = {}
for f in range(2560, 2722, 2):
    fs(f)
    for i, r in enumerate(PROTS):
        pole = O["PROT_Pole%d" % (i + 1)]; Pi = pole.matrix_world.inverted(); bd = O["PROT_Sign%d" % (i + 1)]
        for s_ in ("R" if i == 1 else "RL"):
            pl = Pi @ palm_pt(r, s_); d = Vector((pl.x, pl.y)).length
            worst[(r.name, s_)] = max(worst.get((r.name, s_), 0.0), d)
        bl = [Pi @ (bd.matrix_world @ v.co) for v in bd.data.vertices]; zmin = min(v.z for v in bl)
        bot = [v for v in bl if v.z < zmin + 0.01]; c = sum(bot, Vector()) / len(bot)
        worst[(r.name, "board")] = max(worst.get((r.name, "board"), 0.0), Vector((c.x, c.y)).length)
        ax = (pole.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
        worst[(r.name, "tilt_deg")] = max(worst.get((r.name, "tilt_deg"), 0.0), math.degrees(ax.angle(Vector((0, 0, 1)))) / 1000.0)
log("AUDIT poles 2560-2720 (palm centre / sign-board bottom to the pole axis in mm; tilt in deg): " +
    ", ".join("%s %s %.0f" % (k[0], k[1], v * 1000) for k, v in sorted(worst.items())))

for r in [PRIS, GUARD, BOY] + PROTS:
    n = quat_continuity(r); log("quat flips fixed", r.name, n)

if not NOCAM:
    exec(open(HERE + "/02c_camera.py").read())
for o_ in O:
    for m_ in getattr(o_, "modifiers", []):
        if m_.type == 'SUBSURF': m_.show_viewport = True
open(OUT + ".log.txt", "w").write("\n".join(LOG))
if THUMB_AUDIT: print("THUMB_AUDIT n", len(THUMB_AUDIT), "thumb outer bones past the curled-finger outline (front view) max_mm", max(t[2] for t in THUMB_AUDIT), [t[:3] for t in THUMB_AUDIT])
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("ANIM_OK", OUT)
