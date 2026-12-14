"""JungleSoldier v003 stage B: staging, acting, props, planes, leaflets, time-lapse (keyed per beat, in time order).
blender -b a.blend --python 02_animate.py -- <out.blend>
Blocked at 2.4 words/s from 0.3 s (BATCH3_BRIEF) until the client VO arrives: beat frames in BEATS below, each beat keyed
inside its own block so it can be retimed per beat (beats.json). END 3392."""
import bpy, bmesh, sys, math, random, json, os
from mathutils import Vector, Matrix, Quaternion, Euler
from mathutils.bvhtree import BVHTree
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read())
exec(open(PIPE + "/hand_poses.py").read())
exec(open(HERE + "/lib_anim.py").read())
args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]
random.seed(18)
END = 3392
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print("LOG", s)
O = bpy.data.objects
# the strand hair is render-only while keying (every frame_set would rebuild ~180k strands); restored before saving
STRANDS = [m for o in bpy.data.objects for m in o.modifiers if o.type == 'CURVES' and m.type == 'NODES']
for m in STRANDS: m.show_viewport = False
SOL, COM = O["Soldier"], O["Commander"]
for o in O:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
# beats (2.4 words/s from 0.3 s); B[n] = (first frame, last frame)
BEATS = {1: (19, 368), 2: (369, 518), 3: (519, 893), 4: (894, 1243), 5: (1244, 1543), 6: (1544, 1968),
         7: (1969, 2168), 8: (2169, 2318), 9: (2319, 2618), 10: (2619, 2918), 11: (2919, 3118), 12: (3119, 3343)}
sc["BEATS"] = json.dumps(BEATS)

# ================================================================== rigs
CTRL = {}
for r in (SOL, COM):
    CTRL[r.name] = make_human_ctrl(r)
    add_hand_limits(r)
    for pb in r.pose.bones: pb.rotation_mode = 'QUATERNION'
    for s in "LR":
        lo = r.pose.bones["lowerarm01." + s]; lo.use_ik_limit_x = True; lo.ik_min_x = math.radians(-40); lo.ik_max_x = math.radians(145)
SC_, CC_ = CTRL["Soldier"], CTRL["Commander"]
HS_, HC_ = Human(SC_), Human(CC_)
HUM = {"Soldier": HS_, "Commander": HC_}
exec(open(HERE + "/lib_story.py").read())
SHD = O["LeafShield"]; cs_ = SHD.constraints.new('CHILD_OF'); cs_.target = SOL; cs_.subtarget = "spine03"; cs_.inverse_matrix = Matrix.Identity(4)
def lat_of(yaw): f_ = yaw_dir(yaw); return Vector((-f_.y, f_.x, 0))     # the rig's left

# ---- grips (prop relative to the wrist)
def fist_center(rig, s, wr, d, a):
    """v003: the tunnel through the RENDERED fist (evaluated body mesh in the wrap pose), not a bone estimate.
    Hand vertices (dominant group = finger2..5 / metacarpal of this side) are projected on the plane across the fist axis;
    the rod centre is the point of largest clearance that the fingers and palm surround."""
    body = O[rig.name + ".body"]
    off = [m for m in body.modifiers if m.type != 'ARMATURE' and m.show_viewport]
    for m in off: m.show_viewport = False                  # evaluate the deformed base mesh 1:1 (no masks, no subdivision)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); me = ev.to_mesh()
    names = {g.index: g.name for g in body.vertex_groups}; pts = []
    helper = {g.index for g in body.vertex_groups if g.name in ("HelperGeometry", "JointCubes") or g.name.startswith("joint-")}
    if len(me.vertices) == len(body.data.vertices):
        for v, v0 in zip(me.vertices, body.data.vertices):
            if not v0.groups or any(g.group in helper and g.weight > 0.5 for g in v0.groups): continue
            bg = [g for g in v0.groups if g.group not in helper and names[g.group] in rig.data.bones]
            if not bg: continue
            nm = names[max(bg, key=lambda g: g.weight).group]
            if nm.endswith("." + s) and (nm.startswith("metacarpal") or (nm.startswith("finger") and not nm.startswith("finger1"))):
                pts.append(ev.matrix_world @ v.co)
    ev.to_mesh_clear()
    for m in off: m.show_viewport = True
    bpy.context.view_layer.update()
    if len(pts) < 50: log("FIST mesh points missing", rig.name, s, len(pts)); return None
    A = a.normalized(); U = (d - A * d.dot(A)).normalized(); V_ = A.cross(U)
    ta = sorted((p - wr).dot(A) for p in pts); lo, hi = ta[int(len(ta) * 0.2)], ta[int(len(ta) * 0.8)]
    P2 = [((p - wr).dot(U), (p - wr).dot(V_)) for p in pts if lo <= (p - wr).dot(A) <= hi]
    cu = sum(p[0] for p in P2) / len(P2); cv = sum(p[1] for p in P2) / len(P2)
    best = None
    for i in range(-35, 36):
        for j in range(-35, 36):
            u = cu + i * 0.002; v = cv + j * 0.002
            ds = [math.hypot(x - u, y - v) for x, y in P2]; clr = min(ds)
            ang = sorted(math.atan2(y - v, x - u) for (x, y), dd in zip(P2, ds) if dd < 0.06)
            if len(ang) < 8: continue
            gap = max([b_ - a_ for a_, b_ in zip(ang, ang[1:])] + [ang[0] + 2 * math.pi - ang[-1]])
            sc_ = clr - 0.03 * max(0.0, gap - math.radians(140))
            if best is None or sc_ > best[0]: best = (sc_, u, v, clr, math.degrees(gap))
    pc = wr + U * best[1] + V_ * best[2] + A * ((lo + hi) / 2)
    log("FIST", rig.name, s, "clearance_mm", round(best[3] * 1000, 1), "open_gap_deg", round(best[4]), "pts", len(P2))
    return pc
def wrap_axis_rel(rig, s, grip_local, axis_local=Vector((1, 0, 0)), fwd_local=None, noff=0.022, mesh=True):
    Ww = calib(rig, s, "wrap_grip")
    wr, d, n, a = hand_frame_world(rig, s)
    pc = wr.lerp(Wh(rig, "finger3-1." + s), 0.85) + n * noff
    if mesh:
        pm = fist_center(rig, s, wr, d, a)
        if pm is not None: log("FIST shift_mm", rig.name, s, round((pm - pc).length * 1000, 1)); pc = pm
    A = a.normalized(); D = (d - A * d.dot(A)).normalized()
    al = Vector(axis_local).normalized()
    fl = Vector(fwd_local).normalized() if fwd_local is not None else (Vector((0, 1, 0)) if abs(al.y) < 0.9 else Vector((1, 0, 0)))
    fl = (fl - al * fl.dot(al)).normalized()
    Lp = Matrix((al, fl, al.cross(fl))).transposed(); Lw = Matrix((A, D, A.cross(D))).transposed()
    R = Lw @ Lp.inverted(); M = R.to_4x4(); M.translation = pc - R @ Vector(grip_local)
    return Ww.inverted() @ M
RIFLE, LEAF, BALL = O["Rifle"], O["Leaflet_Hero"], O["Leaflet_Crumpled"]
COCO, CA, CB = O["Coconut"], O["CocoHalfA"], O["CocoHalfB"]
SACK = O["RiceSack"]
# rifle: which end is the butt (deeper stock)
vs = RIFLE.data.vertices
def zspan(sel):
    z = [v.co.z for v in vs if sel(v.co.x)]; return (max(z) - min(z)) if z else 0
BUTT = -1.0 if zspan(lambda x: x < -0.4) > zspan(lambda x: x > 0.4) else 1.0     # sign of x at the butt end
def rifle_mid_z(x, r=0.03):
    """v003: the centre of the rifle's cross-section at x from the EDGES crossing the plane x (the barrel has long faces
    with no vertices near the commander's grip, and the old vertex window returned 0 = 7-8 cm off the barrel)"""
    me_ = RIFLE.data; zs = []
    for e in me_.edges:
        a_, b_ = vs[e.vertices[0]].co, vs[e.vertices[1]].co
        if (a_.x - x) * (b_.x - x) <= 0 and abs(a_.x - b_.x) > 1e-9:
            t = (x - a_.x) / (b_.x - a_.x); zs.append(a_.z + (b_.z - a_.z) * t)
    if not zs:
        zs = [v.co.z for v in vs if abs(v.co.x - x) < r]
    z = ((max(zs) + min(zs)) / 2) if zs else 0.0
    log("rifle section", round(x, 3), "z", round(min(zs), 3) if zs else None, round(max(zs), 3) if zs else None, "mid", round(z, 3))
    return z
X_FORE = -BUTT * 0.12; X_WRIST = BUTT * 0.20; X_C1 = -BUTT * 0.34; X_C2 = BUTT * 0.40
G_FORE = Vector((X_FORE, 0, rifle_mid_z(X_FORE))); G_WRIST = Vector((X_WRIST, 0, rifle_mid_z(X_WRIST)))
G_C1 = Vector((X_C1, 0, rifle_mid_z(X_C1))); G_C2 = Vector((X_C2, 0, rifle_mid_z(X_C2)))
log("rifle butt sign", BUTT, "grips", G_FORE, G_WRIST, G_C1, G_C2)
GRIP_ROTS = {}       # id(rel matrix) -> finger/thumb rotations closed onto the rifle mesh (keyed with the grip)
def rifle_section(x):
    """(ymin, ymax, zmin, zmax) of the rifle cross-section at local x, from the edges crossing the plane"""
    ys, zs = [], []
    for e in RIFLE.data.edges:
        a_, b_ = vs[e.vertices[0]].co, vs[e.vertices[1]].co
        if (a_.x - x) * (b_.x - x) <= 0 and abs(a_.x - b_.x) > 1e-9:
            t = (x - a_.x) / (b_.x - a_.x); ys.append(a_.y + (b_.y - a_.y) * t); zs.append(a_.z + (b_.z - a_.z) * t)
    return min(ys), max(ys), min(zs), max(zs)
def hand_mesh_pts(rig, s):
    """evaluated base-mesh vertices of this hand (world), with their dominant bone (armature only, no masks/subdivision)"""
    body = O[rig.name + ".body"]
    off = [m for m in body.modifiers if m.type != 'ARMATURE' and m.show_viewport]
    for m in off: m.show_viewport = False
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); me = ev.to_mesh()
    names = {g.index: g.name for g in body.vertex_groups}; out = []
    if len(me.vertices) == len(body.data.vertices):
        for v, v0 in zip(me.vertices, body.data.vertices):
            bg = [g for g in v0.groups if names[g.group] in rig.data.bones]
            if not bg: continue
            nm = names[max(bg, key=lambda g: g.weight).group]
            if nm.endswith("." + s) and (nm.startswith("finger") or nm.startswith("metacarpal")):
                out.append((ev.matrix_world @ v.co, nm))
    ev.to_mesh_clear()
    for m in off: m.show_viewport = True
    bpy.context.view_layer.update()
    return out
def contact_rod_rel(rig, s, x_g, axis_local, fwd_local, fr=0.0085, tag=""):
    """v003 round 2: the rifle section at x_g is laid across the palm at the knuckle crease (palm skin measured on the
    evaluated mesh), then every finger curls from open until its phalanges touch the RIFLE MESH and the thumb closes over
    them; the closed fist is checked on the evaluated mesh (coverage round the stock, penetration). Returns rel (prop in wrist)."""
    Ww = calib(rig, s, "shield"); fs(CAL)
    H = _Hand(rig, s); wr, d, n, a = H.frame()
    open_ = _pose_rots(rig, s, "shield"); closed = _pose_rots(rig, s, "power_fist")
    rot = dict(_pose_rots(rig, s, "relaxed")); rot.update(open_)
    F = H.fk(rot); k3 = F[_b(3, 1, s)][0]
    A = a.normalized(); D = (d - A * d.dot(A)).normalized()
    Pp = wr.lerp(k3, 0.80)
    pal = []
    for p, nm in hand_mesh_pts(rig, s):
        q = p - Pp; qn = q.dot(n); qi = q - n * qn
        if abs(qi.dot(A)) < 0.035 and abs(qi.dot(D)) < 0.012 and not nm.startswith("finger1"): pal.append(qn)
    palm_off = max(pal) if pal else 0.012
    y0, y1, z0, z1 = rifle_section(x_g); hw = (y1 - y0) / 2
    gl = Vector((x_g, (y0 + y1) / 2, (z0 + z1) / 2))
    al = Vector(axis_local).normalized(); fl = Vector(fwd_local).normalized(); fl = (fl - al * fl.dot(al)).normalized()
    Lp = Matrix((al, fl, al.cross(fl))).transposed(); Lw = Matrix((A, D, A.cross(D))).transposed()
    R = Lw @ Lp.inverted()
    # the section half-depth along n (rifle local axis that maps to n)
    nl = R.inverted() @ n; hn = abs(nl.y) * hw + abs(nl.z) * (z1 - z0) / 2
    Pc = Pp + n * (palm_off + hn + 0.001)
    M = R.to_4x4(); M.translation = Pc - R @ gl
    RIFLE.matrix_world = M; bpy.context.view_layer.update()
    rep = {}
    for k in FING:
        chain = [_b(k, j, s) for j in (1, 2, 3)]; hit = None
        for i in range(0, 41):
            u = i / 40.0; trial = dict(rot)
            for bn in chain: trial[bn] = open_[bn].slerp(closed[bn], u)
            Ft = H.fk(trial)
            if any(_dist_to(RIFLE, Ft[bn][0].lerp(Ft[bn][1], uu)) < fr for bn in chain for uu in (0.35, 0.7, 1.0)): hit = u; break
            rot = trial
        rep[k] = hit
    wr_, d_, n_, a_ = H.frame(); F = H.fk(rot)
    side_ = (F[_b(2, 1, s)][0] - F[_b(3, 1, s)][0]).normalized()
    guess = F[_b(2, 1, s)][0] + side_ * 0.02 + n_ * 0.035
    ok, loc, nrm, idx = RIFLE.closest_point_on_mesh(RIFLE.matrix_world.inverted() @ guess)
    tgt = RIFLE.matrix_world @ loc
    rot.update(_solve_thumb(H, rot, ("point", fr + 0.002), wr_, d_, n_, a_, target=tgt, obj=RIFLE, radius=fr))
    _key(rig, s, rot, CAL, 1.0); fs(CAL)
    # check the closed fist on the evaluated mesh, in the rifle's local frame
    Mi = RIFLE.matrix_world.inverted(); yc, zc = gl.y, gl.z; ang = []; pen = 0; worst = 0.0; near = 0
    for p, nm in hand_mesh_pts(rig, s):
        pl = Mi @ p
        if abs(pl.x - x_g) > 0.045: continue
        r_ = math.hypot(pl.y - yc, pl.z - zc)
        if r_ < max(hw, (z1 - z0) / 2) + 0.022:
            near += 1; ang.append(math.atan2(pl.z - zc, pl.y - yc))
            dd = _dist_to(RIFLE, p)
            if dd < -0.002: pen += 1; worst = min(worst, dd)
    ang.sort(); gap = max([b_ - a_ for a_, b_ in zip(ang, ang[1:])] + [ang[0] + 2 * math.pi - ang[-1]]) if len(ang) > 2 else 7.0
    log("GRIP", tag, rig.name, s, "x", x_g, "palm_off_mm", round(palm_off * 1000, 1), "curl_at_contact", rep,
        "verts_round_stock", near, "open_gap_deg", round(math.degrees(gap)), "inside>2mm", pen, "worst_mm", round(worst * 1000, 1))
    rel = Ww.inverted() @ M
    GRIP_ROTS[id(rel)] = dict(rot)
    return rel
REL = {}
REL["S_L_fore"] = contact_rod_rel(SOL, "L", X_FORE, axis_local=Vector((-BUTT, 0, 0)), fwd_local=Vector((0, 0, 1)), tag="S_L_fore")
REL["C_R_up"] = contact_rod_rel(COM, "R", X_C1, axis_local=Vector((-BUTT, 0, 0)), fwd_local=Vector((0, 0, 1)), tag="C_R_up")
def _sec_c(x): y0, y1, z0, z1 = rifle_section(x); return Vector((x, (y0 + y1) / 2, (z0 + z1) / 2))
G_FORE = _sec_c(X_FORE); G_C1 = _sec_c(X_C1)      # the grip points = the section centres the fists closed on
REL["S_R_pinch"] = pinch_rel(SOL, "R")
REL["S_R_coco"] = wrap_axis_rel(SOL, "R", Vector((0, 0, 0.0)), axis_local=Vector((0, 0, 1)), fwd_local=Vector((1, 0, 0)), mesh=False)
REL["S_L_sack"] = wrap_axis_rel(SOL, "L", Vector((0, 0, 0.0)), axis_local=Vector((0, 0, 1)), fwd_local=Vector((1, 0, 0)), mesh=False)
for r in (SOL, COM): clear_keys_at(r, CAL)
fs(1)

# ================================================================== helpers
def ball_rel(rig, s, r):
    Ww = calib(rig, s, "cup_hold"); wr, d, n, a = hand_frame_world(rig, s)
    pc = wr.lerp(Wh(rig, "finger3-1." + s), 0.62) + n * (r + 0.010)
    M = Ww.to_3x3().to_4x4(); M.translation = pc
    return Ww.inverted() @ M
REL["S_R_ball"] = ball_rel(SOL, "R", 0.078)
clear_keys_at(SOL, CAL)
def rod_hand(H, rig, s, f, P, n_dir, rel, grip_local, pose="wrap_grip", pole=None, up=Vector((0, 0, 1)), it=5):
    """a wrap grip on a (near) vertical rod: the palm faces n_dir (toward the rod), the thumb up; the hand is moved until
    the rod's grip point lands on P. Returns the rod's world matrix (= wrist @ rel)."""
    n = Vector(n_dir); n.z = 0; n.normalize()
    d0 = n.cross(up).normalized()
    best = None
    for d in (d0, -d0):
        a = d.cross(n) if s == "R" else n.cross(d)
        if best is None or a.dot(up) > best[1]: best = (d, a.dot(up))
    d = (best[0] + n * 0.15).normalized()
    Wg = Vector(P) - n * 0.05 - d * 0.05
    for i in range(it):
        H.key_hand(s, f, Wg, d, n, pole=pole)
        if i == 0 and id(rel) in GRIP_ROTS: _key(rig, s, GRIP_ROTS[id(rel)], f, 1.0)
        elif i == 0 and pose: apply_pose(rig, s, pose, f)
        fs(f); Mp = W(rig, "wrist." + s) @ rel; err = Vector(P) - Mp @ Vector(grip_local)
        Wg = Wg + err
        if err.length < 0.002: break
    log("rod_hand", rig.name, s, f, "err_mm", round(err.length * 1000, 1), "tilt_deg", round(math.degrees((Mp.to_3x3() @ Vector((-BUTT, 0, 0))).angle(up)), 1))
    return Mp
def ball_hand(H, rig, s, f, C, d, n, rel, pose="cup_hold", pole=None, it=5, search=False):
    """palm round a ball (coconut) whose centre must land on C"""
    if search:
        best = None
        for nn in (Vector(n), (Vector(n) + Vector(d) * 0.6).normalized(), (Vector(n) + Vector((0, 0, -0.5))).normalized()):
            for dd in (Vector(d), (Vector(d) + Vector((0, 0, -0.7))).normalized()):
                e = ball_hand(H, rig, s, f, C, dd, nn, rel, pose, pole, it, False)
                err = (Vector(C) - e.translation).length
                if best is None or err < best[0]: best = (err, dd, nn)
        d, n = best[1], best[2]
    Wg = Vector(C) - Vector(n).normalized() * 0.09
    for i in range(it):
        H.key_hand(s, f, Wg, Vector(d), Vector(n), pole=pole)
        if i == 0 and pose: apply_pose(rig, s, pose, f)
        fs(f); Mp = W(rig, "wrist." + s) @ rel; err = Vector(C) - Mp.translation; Wg = Wg + err
        if err.length < 0.002: break
    log("ball_hand", rig.name, s, f, "err_mm", round(err.length * 1000, 1))
    return Mp
def crouch(f, pos, yaw, depth=0.30, flex=22.0, stance=0.17, side=0.0):
    """a soldier's low crouch: pelvis down, knees bent forward, feet planted wide"""
    pos = Vector(pos)
    HS_.key_root(f, Vector((pos.x, pos.y, HS_.root_head.z - 0.015 - depth)), yaw=yaw, flex=flex, side=side)
    fw = yaw_dir(yaw); lf = lat_of(yaw); pts = {}
    for s, sg in (("L", 1), ("R", -1)):
        a = SC_.BN["foot." + s].head_local
        pts[s] = pos + lf * sg * stance + Vector((0, 0, a.z)) + fw * (0.08 if s == "L" else -0.10)
    plant_feet(SC_, f, pts, yaw, pole_fwd=1.2)
def knees_hands(f, yaw, rig=SOL, ctrl=None):
    """both hands resting on the knees"""
    ctrl = ctrl or CTRL[rig.name]; fs(f)
    lv = Wh(rig, "upperleg01.L") - Wh(rig, "upperleg01.R"); lv.z = 0; lv.normalize(); fw = lv.cross(Vector((0, 0, 1))).normalized()
    for s in "LR":                       # forearms over the knees, hands hanging just in front of them (clear of the thighs)
        sg = 1 if s == "L" else -1
        k = Wh(rig, "lowerleg01." + s)
        surface_hand(ctrl, s, f, k + fw * 0.13 + Vector((0, 0, 0.02)) + lv * sg * 0.02, (Vector((0, 0, -1)) + fw * 0.4).normalized(),
                     pose="relaxed", normal=-lv * sg, skin=0.012)
def knee_hand(f, side, rig=SOL, ctrl=None):
    ctrl = ctrl or CTRL[rig.name]; fs(f)
    lv = Wh(rig, "upperleg01.L") - Wh(rig, "upperleg01.R"); lv.z = 0; lv.normalize(); fw = lv.cross(Vector((0, 0, 1))).normalized()
    sg = 1 if side == "L" else -1; k = Wh(rig, "lowerleg01." + side)
    surface_hand(ctrl, side, f, k + fw * 0.13 + Vector((0, 0, 0.02)) + lv * sg * 0.02, (Vector((0, 0, -1)) + fw * 0.4).normalized(), pose="relaxed", normal=-lv * sg, skin=0.012)
def path_walk(H, ctrl, pts, f0, f1, end_yaw=None, stride=0.62, lift=0.07, crouch_=0.03, lean=6.0, arms=True):
    p = path_fn(pts); yf = yaw_from_path(p, f0, f1, end_yaw=end_yaw)
    H.walk(p, yf, f0, f1, stride=stride, lift=lift, crouch=crouch_, lean=lean)
    if arms: walk_arms(ctrl, p, f0, f1, stride=stride)
    return p, yf
def head_to(ctrl, f, target, blend=1.0): look_at(ctrl, f, Vector(target), limit=(70, 30), blend=blend)
def face(rig, f, **kw): key_face(rig, f, **kw)

# ================================================================== B1-B2: the leaflet storm; he snatches one, crumples it
S1 = Vector((0.55, 2.1, 0.0)); Y1 = -12.0
for f in (1, 60, 120, 180, 240):
    crouch(f, S1 + Vector((0.01 * math.sin(f / 30), 0, 0)), Y1 + 4 * math.sin(f / 50), depth=0.34 + 0.02 * math.sin(f / 23), flex=18)
    knees_hands(f, Y1)
for f, t in ((1, (8, 10, 38)), (60, (14, 6, 34)), (120, (20, 4, 30)), (180, (6, 2, 18)), (240, (1.0, 0.0, 5.0))):
    head_to(SC_, f, t)            # tracks the plane, then the leaflets coming down
face(SOL, 1, brow=0.6, jaw=0.25); face(SOL, 120, brow=0.8, jaw=0.35); face(SOL, 240, brow=0.3, jaw=0.1)
# the hero leaflet falls in front of him and he snatches it at f300 (right-hand pinch)
FG = 300
crouch(FG, S1, Y1 + 6, depth=0.30, flex=12); fs(FG)
fw1 = yaw_dir(Y1 + 6); lf1 = lat_of(Y1 + 6)
sh = Wh(SOL, "upperarm01.R")
shm0 = (Wh(SOL, "upperarm01.R") + Wh(SOL, "upperarm01.L")) / 2
grab = shm0 + fw1 * 0.40 + Vector((0, 0, -0.17)) - lf1 * 0.02
HS_.key_hand("R", FG, grab - fw1 * 0.06, fw1 + Vector((0, 0, 0.25)), Vector((0, 0, -1)) - lf1 * 0.3, pole=sh - lf1 * 0.35 + Vector((0, 0, -0.35)))
apply_pose(SOL, "R", "pinch", FG)
HS_.key_hand("R", FG - 22, grab - fw1 * 0.12 + Vector((0, 0, -0.22)) - lf1 * 0.06, fw1 + Vector((0, 0, 0.4)), Vector((0, 0, -1)) - lf1 * 0.3, pole=sh - lf1 * 0.35 + Vector((0, 0, -0.35)))
apply_pose(SOL, "R", "open_alarm", FG - 22)
knees_hands(FG - 40, Y1); apply_pose(SOL, "L", "relaxed", FG)
fs(FG); Mg = W(SOL, "wrist.R") @ REL["S_R_pinch"] @ Matrix.Rotation(math.radians(-90), 4, 'Z') @ Matrix.Translation((0, -0.012, 0))
# the free fall (flutter) into the grab
LEAF.rotation_mode = 'QUATERNION'
for f in range(200, FG + 1, 4):
    u = (FG - f) / 100.0
    off = Vector((0.35 * math.sin(f / 9.0) * u, 0.12 * math.cos(f / 7.0) * u, 2.4 * u)) + fw1 * 0.35 * min(1.0, u * 3)
    R = Mg.to_quaternion() @ Quaternion(Vector((1, 0.3, 0)).normalized(), 1.4 * math.sin(f / 6.0) * u)
    M = R.to_matrix().to_4x4(); M.translation = Mg.translation + off
    key_basis(LEAF, f, M)
vis(LEAF, 1, False); vis(LEAF, 199, False); vis(LEAF, 200, True)
owner_switch(LEAF, FG, SOL, "wrist.R", log=log)
# he brings it up to his face and reads it (f300-368), then glares (B2)
crouch(330, S1, Y1, depth=0.26, flex=8)
fs(330); sh = Wh(SOL, "upperarm01.R"); eye = (Wh(SOL, "eye.L") + Wh(SOL, "eye.R")) / 2; fw1 = yaw_dir(Y1); lf1 = lat_of(Y1)
shm = (Wh(SOL, "upperarm01.R") + Wh(SOL, "upperarm01.L")) / 2
read_pt = shm + fw1 * 0.40 + Vector((0, 0, -0.05)) - lf1 * 0.03
for f in (330, 368, 400):
    HS_.key_hand("R", f, read_pt - fw1 * 0.05 + Vector((0, 0, -0.02 + 0.004 * math.sin(f / 9))), fw1 * 1.0 + Vector((0, 0, 0.45)), -fw1 * 0.4 + Vector((0, 0, 1)) * -0.9, pole=sh - lf1 * 0.4 + Vector((0, 0, -0.45)))
for f in (330, 368):
    head_to(SC_, f, read_pt + Vector((0, 0, 0.08)))
face(SOL, 330, brow=0.2, squint=0.2); face(SOL, 368, brow=-0.3, squint=0.5)
crouch(368, S1, Y1, depth=0.26, flex=6)
knees_hands(330, Y1); apply_pose(SOL, "L", "relaxed", 330)
# B2: eyes narrow, the fist closes on it (crumple: the sheet swaps for the crumpled ball inside the fist), he flings it down
crouch(420, S1, Y1 - 3, depth=0.24, flex=4)
head_to(SC_, 400, read_pt + Vector((0, 0, 0.1))); head_to(SC_, 440, read_pt + fw1 * 0.6 + Vector((0, 0, 0.3)))
face(SOL, 400, brow=-0.8, squint=0.85); face(SOL, 440, brow=-1.0, squint=0.9, jaw=0.1)
apply_pose(SOL, "R", "pinch", 418); apply_pose(SOL, "R", "power_fist", 432)
fs(426); BALL.location = W(SOL, "wrist.R").translation
vis(BALL, 1, False); vis(BALL, 427, False); vis(BALL, 428, True); vis(LEAF, 428, False)
for f_, s_ in ((414, 1.0), (427, 0.30)):
    LEAF.scale = (s_, s_, s_); LEAF.keyframe_insert('scale', frame=f_)       # the sheet balls up inside the closing fist
# the ball rides the fist (calibrated inside the curled fingers)
fs(432); wr, d, n, a = hand_frame_world(SOL, "R"); ball_c = Wh(SOL, "wrist.R").lerp(Wh(SOL, "finger3-1.R"), 1.05) + n * 0.035
REL["ball"] = W(SOL, "wrist.R").inverted() @ Matrix.Translation(ball_c)
key_basis(BALL, 425, W(SOL, "wrist.R") @ REL["ball"])
HS_.key_hand("R", 440, read_pt + fw1 * 0.02 + Vector((0, 0, -0.06)) - lf1 * 0.04, fw1 * 1.0 + Vector((0, 0, 0.45)), -fw1 * 0.4 + Vector((0, 0, 1)) * -0.9, pole=sh - lf1 * 0.4 + Vector((0, 0, -0.45)))
# fling down to his right (f455-470)
fs(440); sh = Wh(SOL, "upperarm01.R")
HS_.key_hand("R", 462, sh + fw1 * 0.38 - lf1 * 0.30 + Vector((0, 0, -0.42)), fw1 * 0.5 + Vector((0, 0, -1)) - lf1 * 0.4, -lf1, pole=sh - lf1 * 0.5 + Vector((0, 0, -0.3)))
apply_pose(SOL, "R", "power_fist", 458); apply_pose(SOL, "R", "open_alarm", 466)
fs(464); Mrel = W(SOL, "wrist.R") @ REL["ball"]
BAKE_BALL = (BALL, SOL, "wrist.R", REL["ball"], 428, 464)
land = Mrel.translation + fw1 * 0.55 - lf1 * 0.45; land.z = 0.035
for i, f in enumerate(range(465, 487, 3)):
    u = (f - 465) / 21.0
    p = Mrel.translation.lerp(land, u); p.z = Mrel.translation.z * (1 - u) ** 2 + land.z * (1 - (1 - u) ** 2)
    M = (Euler((u * 6, u * 3, 0)).to_matrix()).to_4x4(); M.translation = p; key_basis(BALL, f, M)
M = Euler((6, 3, 0)).to_matrix().to_4x4(); M.translation = land; key_basis(BALL, 488, M)
# head shake, contempt
for f, yw in ((470, -18), (482, 16), (494, -14), (506, 8), (518, 0)):
    key_head(SC_, f, yw, 8)
face(SOL, 480, brow=-0.9, squint=0.6, jaw=0.15); face(SOL, 518, brow=-0.6, squint=0.4)
hang_hand(SC_, "R", 490, swing=0.05, lift=0.12, bend=0.2); knees_hands(518, Y1 - 3)
crouch(470, S1, Y1 - 3, depth=0.26, flex=10); crouch(518, S1, Y1, depth=0.28, flex=12)

# ================================================================== B3: he rises, scans the sky, and pulls back into the jungle (stomps a leaflet)
crouch(540, S1, Y1, depth=0.24, flex=10)
stand(HS_, SC_, 575, S1, Y1 + 20, flex=4)
for f, t in ((540, (0, -6, 6)), (575, (-6, -4, 14)), (610, (6, -6, 16)), (640, (3, 0, 20))):
    head_to(SC_, f, t)
face(SOL, 560, brow=-0.7, squint=0.5); face(SOL, 640, brow=-0.5, squint=0.6)
for f in (575, 640): hang_hand(SC_, "L", f, bend=0.25); hang_hand(SC_, "R", f, bend=0.25)
stand(HS_, SC_, 640, S1 + Vector((0.0, 0.05, 0)), Y1 + 40, flex=6)
# the walk (a crouched, careful pace) to the hideout entrance, through the leaflets
WALK1 = [(650, (S1.x, S1.y)), (720, (-0.3, 2.6)), (800, (-1.4, 3.0)), (880, (-2.3, 3.05))]
p1, yf1 = path_walk(HS_, SC_, WALK1, 650, 880, end_yaw=-60.0, stride=0.58, crouch_=0.04, lean=7)
for f in range(660, 880, 40):
    head_to(SC_, f, path_fn(WALK1)(min(880, f + 60)) + Vector((-0.4, -2.5, 6.0)) * (1 if (f // 40) % 2 else 0.3), blend=0.7)
face(SOL, 700, brow=-0.6, squint=0.5); face(SOL, 860, brow=-0.4, squint=0.4)

# ================================================================== B4: hidden at his hideout, watching (the logo crate beside him)
H4 = Vector((-2.3, 3.05, 0)); Y4 = -15.0          # faces out of the hideout toward the clearing / camera
crouch(900, H4, -40.0, depth=0.30, flex=8)
crouch(930, H4, Y4, depth=0.32, flex=8)
knees_hands(930, Y4)
for f in (960,):
    crouch(f, H4 + Vector((0.01 * math.sin(f / 40), 0, 0)), Y4 + 10 * math.sin(f / 70), depth=0.32 + 0.02 * math.sin(f / 31), flex=8 + 3 * math.sin(f / 45))
    knees_hands(f, Y4)
for f, t in ((930, (2, -3, 1.4)), (975, (-1, -4, 3))):
    head_to(SC_, f, t)
face(SOL, 930, brow=-0.5, squint=0.5); face(SOL, 1100, brow=-0.7, squint=0.7); face(SOL, 1230, brow=-0.4, squint=0.4)

# ================================================================== B5: the coconut on the rock; the stolen rice; aircraft overhead
ROCK = O["CoconutRock"]
bpy.context.view_layer.update(); rb = BVHTree.FromObject(ROCK, bpy.context.evaluated_depsgraph_get())
RV = [ROCK.matrix_world @ v.co for v in ROCK.data.vertices]
RBV = BVHTree.FromPolygons(RV, [p.vertices[:] for p in ROCK.data.polygons])
def rock_top(x, y, r=None):
    hit = RBV.ray_cast(Vector((x, y, 5.0)), Vector((0, 0, -1)), 10.0)
    return hit[0].z if hit[0] is not None else 0.0
log("rock world box", tuple(round(min(v[i] for v in RV), 2) for i in range(3)), tuple(round(max(v[i] for v in RV), 2) for i in range(3)))
S5 = Vector((-1.35, 0.36, 0)); Y5 = 180.0           # faces +Y, toward the rock (the camera beyond the rock sees his face)
# relocation while the camera is up above the canopy (B4 crane, f1150-1250): hold, then jump
fs(990); fw4 = yaw_dir(Y4); lf4 = lat_of(Y4)
CG = H4 + fw4 * 0.34 - lf4 * 0.30; CG.z = 0.084                      # the coconut on the ground by his right knee
crouch(990, H4, Y4, depth=0.34, flex=14); knee_hand(990, "L")
fs(990); sh_ = Wh(SOL, "upperarm01.R")
Mg_ = ball_hand(HS_, SOL, "R", 990, CG, fw4 + Vector((0, 0, -0.3)), (fw4 + Vector((0, 0, 0.6))).normalized(), REL["S_R_ball"], pole=sh_ - lf4 * 0.5 + Vector((0, 0, -0.2)))
stand(HS_, SC_, 1004, H4, Y4 + 40, flex=4)
WALK45 = [(1010, (H4.x, H4.y)), (1035, (-1.95, 1.75)), (1062, (S5.x + 0.05, S5.y - 0.10))]
path_walk(HS_, SC_, WALK45, 1010, 1062, end_yaw=Y5, stride=0.60, lean=5, arms=False)
for f in range(1080, 1244, 40):
    crouch(f, S5, Y5 + 6 * math.sin(f / 50), depth=0.33 + 0.02 * math.sin(f / 31), flex=12 + 3 * math.sin(f / 45)); knee_hand(f, "L")
for f in range(1004, 1063, 6): hang_hand(SC_, "L", f, swing=0.07 * math.sin(f / 5), bend=0.15)
def coco_carry(f):
    fs(f); sh = Wh(SOL, "upperarm01.R"); lv = Wh(SOL, "upperleg01.L") - Wh(SOL, "upperleg01.R"); lv.z = 0; lv.normalize()
    fw = lv.cross(Vector((0, 0, 1))).normalized()
    P = sh + fw * 0.26 + Vector((0, 0, -0.33)) - lv * 0.03
    ball_hand(HS_, SOL, "R", f, P, fw + Vector((0, 0, 0.5)), (fw + Vector((0, 0, 0.6))).normalized(), REL["S_R_ball"], pole=sh - lv * 0.5 + Vector((0, 0, -0.2)))
for f in list(range(1000, 1070, 5)) + list(range(1080, 1244, 40)): coco_carry(f)
for f, t in ((1010, (-1.3, 1.2, 0.6)), (1062, (-1.3, 1.25, 0.5)), (1120, (0, -5, 3)), (1180, (-3, -3, 10)), (1230, (-1.3, 1.25, 0.5))): head_to(SC_, f, t)
crouch(1244, S5, Y5, depth=0.34, flex=12); knee_hand(1244, "L")
vtop = max(RV, key=lambda v: v.z - 0.6 * max(0.0, ((v.x + 1.3) ** 2 + (v.y - 1.0) ** 2) ** 0.5 - 0.25))
top = vtop.z; STRIKE = Vector((vtop.x, vtop.y, top + 0.075)); log('strike point', tuple(round(x, 3) for x in STRIKE))
log("rock top", round(top, 3))
# the coconut sits on the ground by his right knee; he picks it up (f1262), raises it (f1290), smashes it down (f1318)
fs(1244); fw5 = yaw_dir(Y5); lf5 = lat_of(Y5)
COCO.rotation_mode = 'QUATERNION'
knee_hand(1244, "L")
crouch(1262, S5, Y5 - 8, depth=0.36, flex=16, side=-4)
fs(1262); sh = Wh(SOL, "upperarm01.L"); knee_hand(1262, "L")
fs(1262); sh = Wh(SOL, "upperarm01.R")
# he arrives with the coconut already in his hand (relocated while the camera is in the sky; it is not seen before f1244)
fs(1262); hold = Wh(SOL, "upperarm01.R") + fw5 * 0.34 + Vector((0, 0, -0.30)) - lf5 * 0.02
Mhold = ball_hand(HS_, SOL, "R", 1262, hold, fw5 + Vector((0, 0, 0.5)), (fw5 + Vector((0, 0, 0.6))).normalized(), REL["S_R_ball"], pole=sh - lf5 * 0.5 + Vector((0, 0, -0.2)))
fs(1244); hold0 = Wh(SOL, "upperarm01.R") + fw5 * 0.30 + Vector((0, 0, -0.34))
Mh0 = ball_hand(HS_, SOL, "R", 1244, hold0, fw5 + Vector((0, 0, 0.5)), (fw5 + Vector((0, 0, 0.6))).normalized(), REL["S_R_ball"], pole=sh - lf5 * 0.5 + Vector((0, 0, -0.2)))
key_basis(COCO, 1, Mg_); key_basis(COCO, 989, Mg_)
vis(COCO, 1, True)
BAKE = [(COCO, SOL, "wrist.R", REL["S_R_ball"], 990, 1318), BAKE_BALL]
BAKE_RIFLE = True
coco_ground = hold
crouch(1290, S5, Y5, depth=0.26, flex=6)
fs(1290); sh = Wh(SOL, "upperarm01.R")
up_pt = sh + fw5 * 0.34 + Vector((0, 0, 0.0)) - lf5 * 0.12
ball_hand(HS_, SOL, "R", 1290, up_pt, Vector((0, 0, 1)) + fw5 * 0.3, fw5 + Vector((0, 0, 0.4)), REL["S_R_ball"], pole=sh - lf5 * 0.6)
crouch(1306, S5, Y5, depth=0.30, flex=10)
fs(1306); mid_pt = up_pt.lerp(STRIKE, 0.5) + Vector((0, 0, 0.05))
ball_hand(HS_, SOL, "R", 1306, mid_pt, fw5 + Vector((0, 0, 0.3)), (fw5 + Vector((0, 0, -1))).normalized(), REL["S_R_ball"], pole=Wh(SOL, "upperarm01.R") - lf5 * 0.6)
crouch(1318, S5, Y5, depth=0.36, flex=20)
fs(1318)
ball_hand(HS_, SOL, "R", 1318, STRIKE, fw5, Vector((0, 0, -1)), REL["S_R_ball"], pole=Wh(SOL, "upperarm01.R") - lf5 * 0.6)
fs(1290); knee_hand(1290, "L")
fs(1318); knee_hand(1318, "L")
# crack: the whole nut hides, the two halves fall apart, white flesh up, a splash of water
fs(1318); Mstrike = W(SOL, "wrist.R") @ REL["S_R_ball"]; log('coconut at strike', tuple(round(x, 3) for x in Mstrike.translation), 'rock top', round(top, 3))
vis(COCO, 1318, True); vis(COCO, 1319, False)
for h_, sg in ((CA, 1), (CB, -1)):
    vis(h_, 1, False); vis(h_, 1318, False); vis(h_, 1319, True)
    h_.rotation_mode = 'QUATERNION'
    p0 = Mstrike.translation.copy()
    for f in range(1319, 1350, 3):
        u = (f - 1319) / 30.0
        p = p0 + lf5 * sg * 0.08 * math.sqrt(u) + Vector((0, 0, -(p0.z - top - 0.03) * min(1.0, u * 2.0) ** 2))
        R = Euler((0, sg * 1.9 * min(1, u * 1.4), 0)).to_matrix()
        M = R.to_4x4(); M.translation = p; key_basis(h_, f, M)
    M = Euler((0, sg * 1.9, 0)).to_matrix().to_4x4(); M.translation = p0 + lf5 * sg * 0.08 + Vector((0, 0, -(p0.z - top - 0.03))); key_basis(h_, 1352, M)
# the splash: small water droplets thrown out from the strike (hand-keyed, then gone)
M_WATER = bpy.data.materials.new("M_CocoWater"); M_WATER.use_nodes = True
pw = M_WATER.node_tree.nodes["Principled BSDF"]; pw.inputs["Base Color"].default_value = (0.9, 0.95, 1.0, 1); pw.inputs["Roughness"].default_value = 0.05
pw.inputs["Emission Color"].default_value = (0.8, 0.9, 1.0, 1); pw.inputs["Emission Strength"].default_value = 0.6
for i in range(26):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=random.uniform(0.004, 0.009), location=Mstrike.translation)
    dr = bpy.context.active_object; dr.name = "Splash_%02d" % i; dr.data.materials.append(M_WATER)
    for c in list(dr.users_collection): c.objects.unlink(dr)
    bpy.data.collections["PROPS"].objects.link(dr)
    v0 = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(0.6, 1.6))) * random.uniform(0.8, 1.8)
    vis(dr, 1, False); vis(dr, 1318, False); vis(dr, 1319, True); vis(dr, 1345, False)
    for f in range(1319, 1346, 3):
        t = (f - 1319) / 60.0; p = Mstrike.translation + v0 * t + Vector((0, 0, -4.9 * t * t)); p.z = max(p.z, top)
        dr.location = p; dr.keyframe_insert("location", frame=f)

HS_.key_hand("R", 1330, STRIKE + Vector((0, 0, 0.16)) - fw5 * 0.1, fw5 * 0.6 + Vector((0, 0, -0.6)), Vector((0, 0, -1)), pole=Wh(SOL, "upperarm01.R") - lf5 * 0.6)
apply_pose(SOL, "R", "open_alarm", 1322)
face(SOL, 1290, brow=0.0, squint=0.6, jaw=0.2); face(SOL, 1318, brow=-0.6, squint=0.9, jaw=0.45); face(SOL, 1340, brow=0.4, squint=0.2, jaw=0.15, smile=0.35)
for f, t in ((1262, coco_ground), (1290, up_pt), (1318, STRIKE), (1345, STRIKE)): head_to(SC_, f, t)
fs(1345); knee_hand(1345, "L")
# the stolen rice: the camera whips to the rice pile at his hideout (f1360-1420); he stays crouched at the rock
vis(SACK, 1, False)
crouch(1380, S5, Y5 + 10, depth=0.34, flex=20); knees_hands(1380, Y5 + 10)
crouch(1440, S5, Y5, depth=0.32, flex=14); knees_hands(1440, Y5)
sack0 = dst = S5
for f, t in ((1380, (-3.5, 4.0, 0.5)), (1440, (-1.4, 1.2, 0.5))): head_to(SC_, f, t)
face(SOL, 1380, brow=-0.3, squint=0.5); face(SOL, 1440, brow=-0.2, squint=0.3, smile=0.2)
# engine roar: he freezes and looks up (f1470-1543)
crouch(1470, S5, Y5 + 5, depth=0.32, flex=14); knees_hands(1475, Y5 + 5)
crouch(1543, S5, Y5 - 5, depth=0.36, flex=6)
crouch(1562, S5, Y5 - 8, depth=0.20, flex=6)
for f, t in ((1470, (-1, 3, 2)), (1495, (-6, 8, 25)), (1520, (2, 10, 30)), (1543, (8, 8, 26))): head_to(SC_, f, t)
face(SOL, 1480, brow=0.9, jaw=0.3); face(SOL, 1543, brow=0.6, squint=0.4, jaw=0.2)

# ================================================================== B6: the fighter screams over the canopy; he runs to the tree, back to the trunk
tb = BVHTree.FromObject(O["TheTree"], bpy.context.evaluated_depsgraph_get())
def trunk_y(x, z):
    Mt = O["TheTree"].matrix_world; Mi = Mt.inverted()
    hit = tb.ray_cast(Mi @ Vector((x, 1.0, z)), (Mi.to_3x3() @ Vector((0, 1, 0))).normalized(), 20)
    return (Mt @ hit[0]).y if hit[0] is not None else 7.2
TY = min(trunk_y(0.0, 1.0), trunk_y(0.0, 0.5), trunk_y(0.0, 0.25))
log("trunk front y", round(TY, 3))
S6 = Vector((0.0, TY - 0.20, 0)); Y6 = 0.0
stand(HS_, SC_, 1575, S5 + fw5 * -0.15, Y5 - 10, flex=8)
for s in "LR": hang_hand(SC_, s, 1575, bend=0.3)
RUN = [(1585, (S5.x, S5.y + 0.05)), (1615, (-1.0, 2.2)), (1650, (-0.5, 4.2)), (1690, (S6.x + 0.35, S6.y - 1.25))]
path_walk(HS_, SC_, RUN, 1585, 1690, end_yaw=-170.0, stride=0.95, lift=0.10, crouch_=0.12, lean=16)
# he spins round and presses his back to the trunk
stand(HS_, SC_, 1700, S6 + Vector((0.35, -1.25, 0)), -150.0, flex=-2)
stand(HS_, SC_, 1718, S6 + Vector((0.30, -1.20, 0)), -90.0, flex=-2)
stand(HS_, SC_, 1732, S6 + Vector((0.20, -0.95, 0)), -30.0, flex=-3)
stand(HS_, SC_, 1750, S6 + Vector((0.08, -0.45, 0)), -5.0, flex=-4)
stand(HS_, SC_, 1766, S6, Y6, flex=-6)
for f in range(1782, 1969, 38):
    dz_ = -0.20 if 1780 <= f <= 1860 else 0.0          # he slides down the trunk, pressed flat, then back up (feet stay planted)
    stand(HS_, SC_, f, S6 + Vector((0.01 * math.sin(f / 23), 0, 0)), Y6 + 6 * math.sin(f / 41), flex=-6 + 1.5 * math.sin(f / 17), dz=dz_)
for f in (1700, 1709, 1718, 1725, 1732, 1741, 1750, 1758, 1766) + tuple(range(1782, 1969, 20)):
    for s in "LR": hang_hand(SC_, s, f, bend=0.15, out=0.0 if f <= 1766 else 0.06, swing=0.05 if f <= 1766 else -0.08, pose="flat_palm" if f > 1766 else "relaxed")
for f, t in ((1600, (8, 12, 26)), (1650, (14, 2, 26)), (1720, (2, -6, 14)), (1745, (-10, -4, 16)), (1770, (8, -6, 18)), (1795, (-6, -8, 12)), (1820, (10, -5, 20)), (1850, (-8, -6, 18)), (1880, (4, -8, 24)), (1920, (2, -8, 30)), (1968, (0, -6, 30))):
    head_to(SC_, f, t)
face(SOL, 1600, brow=0.9, jaw=0.4); face(SOL, 1720, brow=-0.3, squint=0.7, jaw=0.1); face(SOL, 1860, brow=-0.8, squint=0.8); face(SOL, 1968, brow=-0.6, squint=0.6)

# ================================================================== B7-B8: thirty years under the same tree (sitting against the trunk, ageing)
S8 = Vector((0.0, TY - 0.32, 0)); Y8 = 0.0
def sit(f, pos, yaw, lean=-14.0, knee=0.42, side=0.0):
    pos = Vector(pos); fw = yaw_dir(yaw); lf = lat_of(yaw)
    HS_.key_root(f, Vector((pos.x, pos.y, 0.17)), yaw=yaw, flex=lean, side=side)
    pts = {}
    for s, sg in (("L", 1), ("R", -1)):
        a = SC_.BN["foot." + s].head_local
        pts[s] = pos + fw * knee + lf * sg * 0.09 + Vector((0, 0, a.z))
    plant_feet(SC_, f, pts, yaw, pole_fwd=0.3)
    for s in "LR":
        pb = SC_.PB["Pole_knee." + s]
        key_pole(SC_, s, f, pos + fw * 0.7 + lf * (0.06 if s == "L" else -0.06) + Vector((0, 0, 1.2)), kind="knee")
stand(HS_, SC_, 1940, S6, Y6, flex=-6)
crouch(1958, S6 + Vector((0, -0.05, 0)), Y6, depth=0.30, flex=4); knees_hands(1958, Y6)     # he slides down the bark and sits (on camera)
def sit_hands(f, pos, yaw):
    fw = yaw_dir(yaw); lf = lat_of(yaw)
    for s_, sg in (("L", 1), ("R", -1)):
        fs(f); k_ = Wh(SOL, "lowerleg01." + s_)
        surface_hand(SC_, s_, f, k_ + Vector((0, 0, 0.085)) - fw * 0.03 + lf * sg * 0.01, fw * 0.9 + Vector((0, 0, -0.35)), pose="relaxed", normal=(0, 0, 1), skin=0.012)
for f in range(1978, 2320, 30):
    sit(f, S8, Y8 + 5 * math.sin(f / 60), lean=-14 + 2 * math.sin(f / 33))
    sit_hands(f, S8, Y8)
for f, t in ((1978, (0, -5, 1)), (2080, (2, -6, 1.2)), (2160, (-2, -6, 0.9)), (2240, (0, -6, 1.4)), (2290, (0, -6, 2)), (2318, (4, -5, 1.6))): head_to(SC_, f, t)
face(SOL, 2200, brow=0.5, squint=0.3, jaw=0.15); face(SOL, 2290, brow=-0.2, squint=0.4)
# ageing: short hair -> long grey hair (the swap happens at f1969 while the camera is in the sky), uniform fades, old skin
AGE = []
for nt in [m.node_tree for m in bpy.data.materials if m.use_nodes] + list(bpy.data.node_groups):
    for n in nt.nodes:
        if n.name.startswith("AGE_MIX"): AGE.append((nt, n))
log("AGE nodes", len(AGE))
for nt, n in AGE:
    for f, v in ((1, 0.0), (1975, 0.0), (2290, 1.0)):
        n.inputs['Factor'].default_value = v; n.inputs['Factor'].keyframe_insert("default_value", frame=f)
# the sun races across the sky (time-lapse) and settles back to the day light
SUN = O["Sun"]; SUN.rotation_mode = 'XYZ'
e0 = SUN.rotation_euler.copy()
for f, rz in ((1, 0.0), (2169, 0.0), (2230, 2.2), (2290, 4.4), (2318, 2 * math.pi)):
    SUN.rotation_euler = (e0.x, e0.y, e0.z + rz); SUN.keyframe_insert("rotation_euler", frame=f)
for f, en in ((2169, 5.0), (2200, 3.0), (2230, 5.0), (2260, 3.0), (2290, 5.0)):
    SUN.data.energy = en; SUN.data.keyframe_insert("energy", frame=f)

# ================================================================== B9: the commander walks in; the soldier rises and takes his rifle from the trunk
RIFLE.rotation_mode = 'QUATERNION'
COM_START = Vector((9.5, -2.6, 0)); C9 = Vector((2.20, 1.0, 0))
WALKC = [(2330, (COM_START.x, COM_START.y)), (2420, (6.0, -1.4)), (2520, (C9.x, C9.y))]
HC_.key_root(1, Vector((COM_START.x, COM_START.y, HC_.root_head.z - 0.015)), yaw=60)
for o_ in [COM] + list(COM.children):
    vis(o_, 1, False); vis(o_, 2299, False); vis(o_, 2300, True)
stand(HC_, CC_, 2320, COM_START, 60.0)
pc_, ycf = path_walk(HC_, CC_, WALKC, 2330, 2520, end_yaw=-90.0, stride=0.66, lean=4)
stand(HC_, CC_, 2540, C9, -90.0, flex=2)
for f, t in ((2340, (0, 4, 1.2)), (2420, (0.5, 3, 1.2)), (2520, (0.5, 1.6, 1.4)), (2560, (1.25, 1.0, 1.5))): head_to(CC_, f, t)
face(COM, 2480, brow=0.3); face(COM, 2540, brow=0.6, jaw=0.5); face(COM, 2575, brow=0.5, jaw=0.1); face(COM, 2600, brow=0.4, jaw=0.4)
for s in "LR": hang_hand(CC_, s, 2540, bend=0.2)
# soldier: startled, gets up, takes the rifle (it stood against the trunk all along) with his left hand
sit(2330, S8, Y8, lean=-14)
sit_hands(2330, S8, Y8)
for f, t in ((2330, (6, -2, 1.6)), (2380, (4, -0.5, 1.6))): head_to(SC_, f, t)
face(SOL, 2340, brow=0.9, jaw=0.35)
sit(2362, S8, Y8, lean=-10); sit_hands(2362, S8, Y8)
crouch(2392, S8 + Vector((0.15, -0.25, 0)), 60.0, depth=0.42, flex=20)
knees_hands(2392, 60.0)
YG = 180.0
AX_R = Vector((0, 0.21, 0.98)).normalized()           # the rifle leans back onto the bark
P_g = Vector((0.30, 0, 0.67 * AX_R.z + 0.015)); P_g.y = trunk_y(0.30, 1.10) - 0.43 * AX_R.y + 0.045; log('rifle top contact: trunk y at top', round(trunk_y(0.30, 1.10), 3))
SG = Vector((P_g.x + 0.22, P_g.y - 0.52, 0))
crouch(2420, SG, YG, depth=0.40, flex=8)
fs(2420); sh = Wh(SOL, "upperarm01.L"); lfg = lat_of(YG); fwg = yaw_dir(YG)
apply_pose(SOL, "L", "open_alarm", 2404)
RIF_hand = rod_hand(HS_, SOL, "L", 2420, P_g, -lfg, REL["S_L_fore"], G_FORE, pole=sh + lfg * 0.45 + Vector((0, 0, -0.35)), up=AX_R)
# the rifle stands upright against the trunk exactly where the hand closes on it
RIF0 = RIF_hand
log("rifle at trunk", tuple(round(x, 3) for x in RIF0.translation), "trunk y", round(TY, 3), "butt z", round((RIF0 @ Vector((BUTT * 0.555, 0, 0))).z, 3))
key_basis(RIFLE, 1, RIF0)
# the rifle follows his left hand from the grab (baked per frame at the end; the Child Of switch misplaced it)
hang_hand(SC_, "R", 2420, bend=0.25)
def carry(f, rig, ctrl, H, s, rel, grip_local, yaw, fwd=0.30, drop=0.36, side=0.12):
    """the rifle carried upright in front of the hip (forearm forward, thumb up, muzzle up)"""
    fs(f); sh = Wh(rig, "upperarm01." + s); sg = 1 if s == "L" else -1
    lf = Wh(rig, "upperleg01.L") - Wh(rig, "upperleg01.R"); lf.z = 0; lf.normalize(); fw = lf.cross(Vector((0, 0, 1))).normalized()
    P = sh + Vector((0, 0, -drop)) + fw * fwd - lf * sg * 0.02 + lf * sg * (side - 0.12)
    return rod_hand(H, rig, s, f, P, -lf * sg, rel, grip_local, pole=sh + lf * sg * 0.35 + Vector((0, 0, -0.35)) - fw * 0.2, it=4)
stand(HS_, SC_, 2445, SG, 120.0, flex=6)
WALKS = [(2455, (SG.x, SG.y)), (2510, (0.9, 3.6)), (2575, (1.25, 1.0))]
ps_, ysf = path_walk(HS_, SC_, WALKS, 2455, 2575, end_yaw=90.0, stride=0.55, lean=8, arms=False)
for f in list(range(2425, 2500, 3)) + list(range(2500, 2576, 6)):
    carry(f, SOL, SC_, HS_, "L", REL["S_L_fore"], G_FORE, 0.0, fwd=0.30 if f >= 2445 else 0.36)
    hang_hand(SC_, "R", f, swing=0.06 * math.sin(f / 9), bend=0.2)
for f, t in ((2440, (2.45, 1.0, 1.55)), (2500, (2.45, 1.0, 1.55)), (2570, (2.45, 1.0, 1.55))): head_to(SC_, f, t)
face(SOL, 2450, brow=0.7, squint=0.0, jaw=0.2); face(SOL, 2560, brow=0.8, jaw=0.15)

# v003 round 2: from the walk-carry (in front of his hip) the rifle swings OUT to his side before it settles beside his leg
# (the straight interpolation to the B10 side-carry swept it through his thigh and hip, f2032-2041 retimed)
for f, fw_, sd_ in ((2583, 0.30, 0.27), (2591, 0.20, 0.31)):
    carry(f, SOL, SC_, HS_, "L", REL["S_L_fore"], G_FORE, 90.0, fwd=fw_, side=sd_)
# ================================================================== B10: the order (commander points, then the flat-hand "stop"); the soldier at attention
S10 = Vector((1.25, 1.0, 0)); Y10 = 90.0; Y10C = -90.0
for f in range(2600, 2919, 30):
    stand(HS_, SC_, f, S10, Y10 + 4 * math.sin(f / 19), flex=-1 + 2.0 * math.sin(f / 21), stance=0.08)
    carry(f, SOL, SC_, HS_, "L", REL["S_L_fore"], G_FORE, Y10, fwd=0.06, side=0.24)       # at his side, out of the commander's way
    hang_hand(SC_, "R", f, bend=0.08, out=-0.01)
for f in range(2560, 2919, 30):
    stand(HC_, CC_, f, C9, Y10C + 6 * math.sin(f / 37), flex=2 + (6 if 2640 <= f <= 2860 else 0) + 1.5 * math.sin(f / 25))
for f in range(2560, 2919, 40): head_to(SC_, f, (C9.x, C9.y, 1.52)); head_to(CC_, f, (S10.x, S10.y, 1.56))
fs(2640); shc = Wh(COM, "upperarm01.R"); fwc = yaw_dir(Y10C); lfc = lat_of(Y10C)
apply_pose(COM, "R", "relaxed", 2625); hang_hand(CC_, "R", 2625, bend=0.2)
for f, fwd_ in ((2650, 0.26), (2675, 0.34), (2700, 0.27), (2725, 0.34), (2745, 0.28)):      # a jabbing point at his face, elbow bent
    HC_.key_hand("R", f, shc + fwc * fwd_ + Vector((0, 0, 0.03)) - lfc * 0.05, fwc + Vector((0, 0, 0.30)), Vector((0, 0, -1)), pole=shc - lfc * 0.35 + Vector((0, 0, -0.45)))
    apply_pose(COM, "R", "point", f)
for f, fwd_ in ((2775, 0.24), (2800, 0.30), (2825, 0.25), (2850, 0.30)):                     # then the raised palm: stop
    HC_.key_hand("R", f, shc + fwc * fwd_ + Vector((0, 0, -0.02)) - lfc * 0.06, Vector((0, 0, 1)) + fwc * 0.25, fwc, pole=shc - lfc * 0.35 + Vector((0, 0, -0.45)))
    apply_pose(COM, "R", "flat_palm", f)
hang_hand(CC_, "R", 2890, bend=0.2); apply_pose(COM, "R", "relaxed", 2890)
for f in (2600, 2918): hang_hand(CC_, "L", f, bend=0.15)
face(COM, 2650, brow=-0.5, jaw=0.45); face(COM, 2690, brow=-0.6, jaw=0.15); face(COM, 2720, brow=-0.7, jaw=0.5)
face(COM, 2780, brow=-0.4, jaw=0.45); face(COM, 2820, brow=-0.3, jaw=0.1); face(COM, 2860, brow=0.2, jaw=0.35); face(COM, 2900, brow=0.3, jaw=0.0)
face(SOL, 2640, brow=0.9, jaw=0.1); face(SOL, 2720, brow=0.7, squint=0.2); face(SOL, 2800, brow=0.95, jaw=0.25); face(SOL, 2900, brow=0.5, squint=0.4)

# ================================================================== B11: the salute; he holds the rifle out upright and the commander takes it above his hand
fs(2925); shr = Wh(SOL, "upperarm01.R"); fwS = yaw_dir(Y10); lfS = lat_of(Y10)
stand(HS_, SC_, 2930, S10, Y10, flex=-2, stance=0.07)
carry(2930, SOL, SC_, HS_, "L", REL["S_L_fore"], G_FORE, Y10)
fs(2945); shr = Wh(SOL, "upperarm01.R")
up_ = Vector((0, 0, 1)); rgt = -lfS
tip = Wh(SOL, "eye.R") + rgt * 0.035 + up_ * 0.035 + fwS * 0.085
dsal = (lfS * 0.55 + up_ * 0.30 + fwS * 0.15).normalized()
palm_c = tip - dsal * 0.095 + rgt * 0.015
for f in (2948, 2978):
    surface_hand(SC_, "R", f, palm_c, dsal, pose="flat_palm", pole=shr + rgt * 0.6 + up_ * 0.05, skin=0.0, normal=(-up_ * 0.75 + fwS * 0.35 - rgt * 0.2))
    carry(f, SOL, SC_, HS_, "L", REL["S_L_fore"], G_FORE, Y10)
log("salute tip", tuple(round(x, 3) for x in tip))
hang_hand(SC_, "R", 2995, bend=0.1)
face(SOL, 2945, brow=0.2, squint=0.3, jaw=0.0); face(SOL, 2985, brow=0.4, squint=0.5)
MID = (S10 + C9) / 2
P_off = Vector((MID.x + 0.03, MID.y + 0.16, 0.86))
stand(HS_, SC_, 3000, S10, Y10, flex=4, stance=0.07)
carry(3000, SOL, SC_, HS_, "L", REL["S_L_fore"], G_FORE, Y10)
stand(HS_, SC_, 3040, S10, Y10, flex=10, stance=0.07)
for f in (3040, 3070, 3095):
    fs(f); sh = Wh(SOL, "upperarm01.L")
    rod_hand(HS_, SOL, "L", f, P_off + Vector((0, 0, 0.004 * math.sin(f))), -lfS, REL["S_L_fore"], G_FORE, pole=sh + lfS * 0.4 + Vector((0, 0, -0.4)))
hang_hand(SC_, "R", 3040, bend=0.15)
# the commander's right hand closes round the barrel above his (0.22 m higher)
stand(HC_, CC_, 3040, C9, Y10C, flex=4)
stand(HC_, CC_, 3075, C9 + Vector((-0.06, 0, 0)), Y10C, flex=10)
hang_hand(CC_, "R", 3045, bend=0.35, lift=0.10, swing=0.12); apply_pose(COM, "R", "open_alarm", 3058)
fs(3075); Mr_ = (W(SOL, "wrist.L") @ REL["S_L_fore"]); P_c = Mr_ @ G_C1; shc = Wh(COM, "upperarm01.R")
rod_hand(HC_, COM, "R", 3075, P_c, -lfc * -1 * -1 if False else lat_of(Y10C), REL["C_R_up"], G_C1, pole=shc - lfc * 0.4 + Vector((0, 0, -0.4)))
fs(3092); P_c = (W(SOL, "wrist.L") @ REL["S_L_fore"]) @ G_C1
rod_hand(HC_, COM, "R", 3092, P_c, lat_of(Y10C), REL["C_R_up"], G_C1, pole=shc - lfc * 0.4 + Vector((0, 0, -0.4)))
fs(3092); log("handover gap mm", round(((W(COM, "wrist.R") @ REL["C_R_up"]) @ G_C1 - (W(SOL, "wrist.L") @ REL["S_L_fore"]) @ G_C1).length * 1000, 1))
# from here the rifle follows the commander's right hand (baked)
apply_pose(SOL, "L", "open_alarm", 3104)
fs(3104); sh = Wh(SOL, "upperarm01.L")
HS_.key_hand("L", 3104, W(SOL, "wrist.L").translation - fwS * 0.06, fwS, -lfS, pole=sh + lfS * 0.4 + Vector((0, 0, -0.4)))
hang_hand(SC_, "L", 3125, bend=0.15)
for f, t in ((3000, P_off), (3060, P_off + Vector((0, 0, 0.2))), (3093, P_off), (3118, (C9.x, C9.y, 1.5))): head_to(SC_, f, t)
for f, t in ((2930, (S10.x, S10.y, 1.55)), (3060, P_off + Vector((0, 0, 0.2))), (3100, (S10.x, S10.y, 1.55))): head_to(CC_, f, t)
face(SOL, 3040, brow=0.5, squint=0.5); face(SOL, 3100, brow=0.8, squint=0.3, jaw=0.1)
face(COM, 3040, brow=0.4); face(COM, 3100, brow=0.6, smile=0.3)

# ================================================================== B12: relief; the commander carries the rifle upright; they walk out of the jungle together
# the commander keeps the rifle in his fist and steps back half a pace with it held upright at his chest,
# so he and the rifle leave the frame together on the push-in (the rifle is never seen without his hand)
C12 = C9 + Vector((0.55, 0.05, 0))
stand(HC_, CC_, 3118, C9, Y10C, flex=4)
stand(HC_, CC_, 3135, C9 + Vector((0.28, 0.02, 0)), Y10C, flex=3)
stand(HC_, CC_, 3152, C12, Y10C, flex=3)
for f in (3118, 3127, 3135, 3143, 3152, 3170, 3210, 3260, 3320, 3392):
    if f > 3152: stand(HC_, CC_, f, C12, Y10C + 3 * math.sin(f / 40), flex=3 + 1.5 * math.sin(f / 27))
    carry(f, COM, CC_, HC_, "R", REL["C_R_up"], G_C1, Y10C, fwd=0.26, drop=0.30)
for f in (3120, 3200, 3290, 3392): hang_hand(CC_, "L", f, bend=0.2)
# the soldier turns from the commander towards the lens: relief, eyes closed, then tears and a small smile (final close-up)
Y12 = 150.0
stand(HS_, SC_, 3130, S10, Y10, flex=3)
stand(HS_, SC_, 3180, S10, 118.0, flex=4)
stand(HS_, SC_, 3225, S10, Y12, flex=5)
for f in range(3260, 3393, 33): stand(HS_, SC_, f, S10, Y12 + 3 * math.sin(f / 31), flex=5 + 1.5 * math.sin(f / 23))
for f in (3130, 3180, 3225, 3290, 3350, 3392):
    hang_hand(SC_, "L", f, bend=0.15, swing=0.03 * math.sin(f / 13)); hang_hand(SC_, "R", f, bend=0.15, swing=-0.03 * math.sin(f / 13))
face(SOL, 3140, brow=0.6, squint=0.8, jaw=0.05); eyes_closed(SOL, 3150, 3196)
face(SOL, 3215, brow=0.6, squint=0.5, jaw=0.1); face(SOL, 3265, brow=0.7, squint=0.6, smile=0.3)
face(SOL, 3320, brow=0.6, squint=0.7, smile=0.5, jaw=0.05); face(SOL, 3392, brow=0.55, squint=0.65, smile=0.45)
face(COM, 3160, brow=0.4, smile=0.45); face(COM, 3300, brow=0.3, smile=0.5)
head_to(SC_, 3140, P_off + Vector((0, 0, 0.1))); head_to(SC_, 3195, (C9.x, C9.y, 1.5))
fwE = yaw_dir(Y12)
head_to(SC_, 3250, S10 + fwE * 2.0 + Vector((0, 0, 1.2))); head_to(SC_, 3310, S10 + fwE * 2.0 + Vector((0, 0, 1.75))); head_to(SC_, 3392, S10 + fwE * 2.0 + Vector((0, 0, 1.6)))
head_to(CC_, 3180, (S10.x, S10.y, 1.55)); head_to(CC_, 3392, (S10.x, S10.y, 1.55))
# tears: two small wet drops form under the eyes and run down the cheeks (follow the head bone, baked per frame)
M_TEAR = bpy.data.materials.new("M_Tear"); M_TEAR.use_nodes = True
pt_ = M_TEAR.node_tree.nodes["Principled BSDF"]; pt_.inputs["Base Color"].default_value = (0.95, 0.97, 1.0, 1); pt_.inputs["Roughness"].default_value = 0.02
pt_.inputs["Transmission Weight"].default_value = 0.85; pt_.inputs["IOR"].default_value = 1.33
pt_.inputs["Transmission Weight"].default_value = 1.0; pt_.inputs["Alpha"].default_value = 0.85
F0 = 3240; fs(F0)
Hm0 = W(SOL, "head"); eL, eR = Wh(SOL, "eye.L"), Wh(SOL, "eye.R"); em = (eL + eR) / 2
fwH = (em - Hm0.translation); fwH.z = 0; fwH.normalize()
for nm, e_, sg in (("Tear_L", eL, 1), ("Tear_R", eR, -1)):
    lat_ = (e_ - em); lat_.z = 0; lat_.normalize()
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=1.0)
    tr = bpy.context.active_object; tr.name = nm; tr.data.materials.append(M_TEAR); bpy.ops.object.shade_smooth()
    for c in list(tr.users_collection): c.objects.unlink(tr)
    bpy.data.collections["PROPS"].objects.link(tr)
    tr.rotation_mode = 'QUATERNION'
    vis(tr, 1, False); vis(tr, F0 - 1, False); vis(tr, F0, True)
    for f in range(F0, END + 1, 2):
        u = min(1.0, (f - F0) / 120.0)
        pw_ = e_ - Vector((0, 0, 0.013 + 0.040 * u)) + fwH * (0.011 - 0.002 * u) + lat_ * (0.002 + 0.004 * u)
        loc_ = Hm0.inverted() @ pw_
        fs(f); Hm = W(SOL, "head")
        sz = 0.0008 + 0.0009 * min(1.0, (f - F0) / 30.0)
        M = Hm @ Matrix.Translation(loc_) @ Matrix.Diagonal((sz, sz * 0.7, sz * 2.4, 1.0))
        key_basis(tr, f, M)
log("tears from", F0)

# ================================================================== blinks
blinks(SOL, [80, 260, 520, 690, 980, 1160, 1420, 1700, 1890, 2250, 2470, 2660, 2860, 3050, 3280])
blinks(COM, [2360, 2470, 2600, 2760, 2950, 3120, 3330])

# ================================================================== aircraft
def nose_sign(obj, axis=1):
    vs = [v.co for v in obj.data.vertices]; zt = sorted(v.z for v in vs)[int(len(vs) * 0.985)]
    top = [v[axis] for v in vs if v.z >= zt]; c = (min(v[axis] for v in vs) + max(v[axis] for v in vs)) / 2
    return -1.0 if sum(top) / len(top) > c else 1.0          # the fin (highest point) is at the tail
def fly(obj, keys, bank=None):
    obj.rotation_mode = 'XYZ'
    trk = 'Y' if nose_sign(obj) > 0 else '-Y'; log("nose", obj.name, trk)
    for i, (f, p) in enumerate(keys):
        p = Vector(p); obj.location = p
        q = keys[min(i + 1, len(keys) - 1)][1]; r_ = keys[max(i - 1, 0)][1]
        d = (Vector(q) - Vector(r_)).normalized()
        obj.rotation_euler = d.to_track_quat(trk, 'Z').to_euler()
        if bank: obj.rotation_euler.rotate_axis('Y', bank[i])
        obj.keyframe_insert("location", frame=f); obj.keyframe_insert("rotation_euler", frame=f)
    for fc in iter_fcurves(obj.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
DROP, FTR, JET = O["DropPlane"], O["Fighter"], O["Jet"]
for o_ in (DROP, FTR, JET):
    for oo in [o_] + list(o_.children_recursive): oo.cycles.use_motion_blur = False      # fast aircraft ghosted into doubled wings
# the drop plane: x = -10 + 38 t at z 42 (the leaflet door path), y 3; fuselage along x
fly(DROP, [(1, (-10.0 - 0.0, 3.0, 42.0)), (600, (-10.0 + 38 * 10, 3.0, 42.0))])
DROP.rotation_mode = 'XYZ'
for f in (1, 600):
    fs(f); DROP.rotation_euler = (0, 0, 0 if nose_sign(DROP, 0) > 0 else math.pi); DROP.keyframe_insert("rotation_euler", frame=f)
vis(DROP, 1, True); vis(DROP, 620, False)
# check which way the fighter/jet models point (nose = +Y after fly's track) is solved in stage C if needed
fly(FTR, [(1490, (-150, 30, 22)), (1555, (-40, -4, 14)), (1585, (-2, -8, 12)), (1615, (38, -14, 14)), (1660, (100, -20, 30)), (1760, (130, -10, 70)),
          (1880, (40, -25, 34)), (1915, (12, -10, 32)), (1969, (5, 60, 90)), (2050, (-30, 260, 172))], bank=[0.2, 0.3, 0.1, 0.4, 0.6, 0.9, 0.8, 0.6, 0.3, 0.1])
vis(FTR, 1, False); vis(FTR, 1489, False); vis(FTR, 1490, True); vis(FTR, 2046, True); vis(FTR, 2047, False)
fly(JET, [(2047, (-34, 268, 173)), (2100, (-60, 330, 160)), (2168, (-40, 300, 120)), (2210, (10, 120, 80)), (2240, (18, 10, 70)), (2290, (50, -150, 130))],
    bank=[0.0, 0.5, 1.2, 0.6, 0.2, 0.0])
vis(JET, 1, False); vis(JET, 2046, False); vis(JET, 2047, True); vis(JET, 2300, False)
# a cloud bank the fighter dives into (the jet comes out): placed on the path at f2046
fs(2046); cb = FTR.matrix_world.translation.copy()
for i in range(0):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1, location=cb + Vector((random.uniform(-3, 3), random.uniform(-3, 3), random.uniform(-2, 2))))
    c = bpy.context.active_object; c.name = "CloudBank_%d" % i
    for v in c.data.vertices: v.co *= 1 + 0.35 * math.sin(v.co.x * 3 + i) * math.cos(v.co.y * 2)
    c.scale = (12, 10, 7.5); c.data.materials.append(bpy.data.materials["M_Cloud"]); bpy.ops.object.shade_smooth()
    for cc in list(c.users_collection): cc.objects.unlink(c)
    bpy.data.collections["SKY"].objects.link(c)
# sky clouds that the fighter or jet would graze are removed (geometry clipping through the aircraft)
path_pts = []
for f in range(1490, 2300, 4):
    fs(f)
    for o_ in (FTR, JET):
        if (o_.hide_render is False) and o_.matrix_world.translation.z > 40: path_pts.append(o_.matrix_world.translation.copy())
gone = 0
for c in [o_ for o_ in bpy.data.objects if o_.name.startswith("Cloud_")]:
    rad = max(c.scale) * 1.5 + 18
    if any((c.location - q).length < rad for q in path_pts):
        bpy.data.objects.remove(c); gone += 1
log("clouds removed near aircraft path", gone)
# the leaflet clock (seconds since frame 1)
CLK = O["RainClock"]
CLK.location.x = 0.0; CLK.keyframe_insert("location", index=0, frame=1)
CLK.location.x = (END - 1) / 60.0; CLK.keyframe_insert("location", index=0, frame=END)
for fc in iter_fcurves(CLK.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
# the leaflets are gone in the decades (B8 on): hide the rain from the time-lapse on
vis(O["LeafletRain"], 1, True); vis(O["LeafletRain"], 2168, True); vis(O["LeafletRain"], 2169, False)
vis(BALL, 2169, False)

# island vegetation only while the camera is high (it costs a full instance sync per frame)
vm = O["Island"].modifiers["veg"]
for f, on in ((1, False), (1060, False), (1061, True), (1300, True), (1301, False), (1870, False), (1871, True), (2280, True), (2281, False)):
    vm.show_render = on; vm.show_viewport = on
    vm.keyframe_insert("show_render", frame=f); vm.keyframe_insert("show_viewport", frame=f)
for fc in iter_fcurves(O["Island"].animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
for r in (SOL, COM):
    n = quat_continuity(r)
BAKE += [(RIFLE, SOL, "wrist.L", REL["S_L_fore"], 2420, 3092), (RIFLE, COM, "wrist.R", REL["C_R_up"], 3093, END)]
for obj, rig, bone, rel, f0, f1 in BAKE:
    obj.constraints.clear() if False else None
    for f in range(f0, f1 + 1):
        fs(f); key_basis(obj, f, W(rig, bone) @ rel)
    log("baked", obj.name, f0, f1)
for _ in [0]:
    pass
if False:
    n = 0; log("quat flips fixed", r.name, n)
for o in (LEAF, BALL, COCO, RIFLE, SACK): quat_continuity(o)
sc.frame_start, sc.frame_end = 1, END
sc["LOG"] = "\n".join(LOG[-200:])
for m in STRANDS: m.show_viewport = True
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("ANIM_OK", OUT)
