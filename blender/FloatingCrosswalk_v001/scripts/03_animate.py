"""FloatingCrosswalk v001 stage B: cars, painters, driver, paint reveal, tyre smoke and the ONE camera.
blender -b chars.blend --python 03_animate.py -- out.blend
Timing: design.BEATS (2.4 words/s blocking until the client VO arrives; every beat keyed in its own block)."""
import bpy, sys, os, math, random, json
from mathutils import Vector, Matrix, Quaternion, Euler
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read())
exec(open(PIPE + "/hand_poses.py").read())
exec(open(HERE + "/lib_anim.py").read())
exec(open(HERE + "/design.py").read())
OUT = sys.argv[sys.argv.index("--") + 1]
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print("LOG", s)
O = bpy.data.objects
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, FRAME_END
# speed: meshes are not evaluated while keying (only armatures/empties matter); restored before saving
_HIDDEN = [(o.name, o.hide_viewport) for o in O if o.type in ('MESH', 'CURVE')]
for n_, _ in _HIDDEN: O[n_].hide_viewport = True
import time as _time; _T0 = _time.time()
for o in O:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
T = {b[0]: b[1] for b in BEATS}
def FT(name, d=0.0): return FW(T_BLOCK[name] + d)
F_DARK_ALL = FW(6.3)    # all other dark shapes appear (camera looks away from the crosswalk; checked in preview)

# ================================================================== cars: 1-D motion along +Y from a speed profile
def integrate(profile, y_end, f0, f1):
    """profile(t_seconds) -> speed m/s; returns {frame: y} with y(f1) = y_end"""
    ys = {}; y = 0.0; ys[f0] = 0.0
    for f in range(f0, f1):
        t0, t1 = (f - 1) / FPS, f / FPS
        y += 0.5 * (profile(t0) + profile(t1)) / FPS; ys[f + 1] = y
    off = y_end - ys[f1]
    return {f: v + off for f, v in ys.items()}

def key_car(root, body, wheels, ys, x, f0, f1, pitch_fn=None, eye_local=Vector((-0.34, -0.25, 1.18)), step=1):
    """ys = eye y per frame; the car root sits so that its driver's eye has that y"""
    rr = root["wheel_r"]; ang = 0.0; prev = None
    for f in range(f0, f1 + 1, step):
        y = ys[f] - eye_local.y
        root.location = (x, y, 0.0); root.keyframe_insert("location", frame=f)
        if prev is not None: ang += (y - prev) / rr
        prev = y
        for w in wheels:
            w.rotation_mode = 'XYZ'; w.rotation_euler = (ang, 0, 0); w.keyframe_insert("rotation_euler", frame=f)
        if pitch_fn:
            body.rotation_mode = 'XYZ'; body.rotation_euler = (math.radians(pitch_fn(f)), 0, 0); body.keyframe_insert("rotation_euler", frame=f)

def set_body_pivot(root, body, pivot):
    body.location = pivot
    for c in [o for o in O if o.parent == body]:
        c.matrix_parent_inverse = Matrix.Translation(-Vector(pivot))

CAR1, CAR1B = O["Car1"], O["Car1_body"]; CAR2, CAR2B = O["Car2"], O["Car2_body"]
CAR1W = [o for o in O if o.parent == CAR1 and o.name.endswith("_piv")]
CAR2W = [o for o in O if o.parent == CAR2 and o.name.endswith("_piv")]
PIV = Vector((0.0, -0.1, 0.55))
set_body_pivot(CAR1, CAR1B, PIV); set_body_pivot(CAR2, CAR2B, PIV)
EYE_L = Vector((-0.34, -0.25, 1.18))      # driver's eye in car-local coords (checked against the posed driver below)
# car1 windshield: removed (the camera flies out through it)
for o in list(O):
    if o.name.startswith("Car1_") and "Windshield" in o.name: bpy.data.objects.remove(o, do_unlink=True)

# ---- Car1: the opening brake. Eye passes E_A at about frame 11, hard brake from frame 1, stops 4-5 m past E_A
V1 = 11.5; DEC1 = 10.5; TSTOP1 = V1 / DEC1
def prof1(t): return max(0.0, V1 - DEC1 * t)
F1_STOP = F(TSTOP1)
ys1 = integrate(prof1, 0.0, 1, F1_STOP)
d1 = ys1[F1_STOP] - ys1[1]
Y1_START = E_A.y - 2.0; ys1 = {f: v - ys1[1] + Y1_START for f, v in ys1.items()}
for f in range(F1_STOP + 1, FRAME_END + 1): ys1[f] = ys1[F1_STOP]
log("car1 stops at eye y", round(ys1[F1_STOP], 2), "frame", F1_STOP, "E_A", E_A.y)
def pitch1(f):
    t = (f - 1) / FPS
    if t < TSTOP1: return -3.2 * smooth(min(1.0, t / 0.18))                      # nose dives under braking
    u = (t - TSTOP1)
    return -3.2 * math.exp(-u * 4.0) * math.cos(u * 11.0)                     # rocks back and settles
key_car(CAR1, CAR1B, CAR1W, ys1, 1.75, 1, FW(4.0), pitch1)

# ---- Car2: speeds in, hard brake on "suddenly think", creeps, stops with its eye 1.3 m behind E_B; drives over at the end
F2_IN = FT("B5_drivers", 0.0)
T2 = lambda f: (f - F2_IN) / FPS
TB = T["B5b_think"] - T["B5_drivers"] + 0.25      # brake starts (s after F2_IN)
TB2 = TB + 1.15                                          # hard brake ends
TC = T["B5c_slow"] - T["B5_drivers"]               # creep -> stop
TS = TC + 1.3
def prof2(t):
    if t < TB: return 13.0
    if t < TB2: return 13.0 + (3.2 - 13.0) * smooth((t - TB) / (TB2 - TB))
    if t < TC: return 3.2
    if t < TS: return 3.2 * (1 - smooth((t - TC) / (TS - TC)))
    return 0.0
F2_STOP = F2_IN + round(TS * FPS) + 2
EYE2_STOP = E_B.y - 1.6
ys2 = integrate(lambda t: prof2(t - (F2_IN - 1) / FPS), EYE2_STOP, F2_IN, F2_STOP)
F2_GO = FT("B6b_disappears", 2.9)
def prof3(t):   # pulls away gently over the flat paint
    return 3.6 * smooth(t / 1.4)
y = EYE2_STOP
for f in range(F2_STOP + 1, FRAME_END + 1):
    if f > F2_GO: y += prof3((f - F2_GO) / FPS) / FPS
    ys2[f] = y
log("car2 in at", F2_IN, "eye y", round(ys2[F2_IN], 2), "stop frame", F2_STOP, "go", F2_GO, "end eye y", round(ys2[FRAME_END], 2))
def pitch2(f):
    t = T2(f)
    if t < TB: return 0.0
    if t < TB2 + 0.3: return -3.0 * smooth((t - TB) / 0.25)
    if t < TS: return -3.0 * math.exp(-(t - TB2 - 0.3) * 3.0) * math.cos((t - TB2 - 0.3) * 9.0) - 0.8
    u = t - TS
    if f < F2_GO: return -0.8 * math.exp(-u * 3.0) * math.cos(u * 10.0)
    return 0.7 * smooth((f - F2_GO) / 40.0) * math.exp(-max(0, f - F2_GO - 40) / 60.0)    # squats back as it pulls away
CAR2.location = (1.75, -300, 0); CAR2.keyframe_insert("location", frame=1); CAR2.keyframe_insert("location", frame=F2_IN - 1)
key_car(CAR2, CAR2B, CAR2W, ys2, 1.75, F2_IN, FRAME_END, pitch2)
for fc in iter_fcurves(CAR2.animation_data.action):
    for kp in fc.keyframe_points:
        if kp.co.x < F2_IN - 0.5: kp.interpolation = 'CONSTANT'
for car in (CAR1, CAR1B, CAR2, CAR2B):
    set_interp(car, 'LINEAR')
for w in CAR1W + CAR2W: set_interp(w, 'LINEAR')

def car_world(root, body, f):
    fs(f); return body.matrix_world.copy()

# ================================================================== people
CTRL = {}; HUM = {}
W1, W2, DRV = O["W1"], O["W2"], O["Driver"]
for r in (W1, W2, DRV, O["Driver1"]):
    CTRL[r.name] = make_human_ctrl(r); add_hand_limits(r)
    for pb in r.pose.bones: pb.rotation_mode = 'QUATERNION'
    for s in "LR":
        lo = r.pose.bones["lowerarm01." + s]; lo.use_ik_limit_x = True; lo.ik_min_x = math.radians(-40); lo.ik_max_x = math.radians(145)
    HUM[r.name] = Human(CTRL[r.name])
exec(open(HERE + "/lib_story.py").read())

# grip: the pole axis runs across the palm inside the curled fingers (EscapeArtist v011 wrap_axis_rel)
def wrap_axis_rel(rig, s, grip_local, axis_local=Vector((1, 0, 0)), fwd_local=None):
    Ww = calib(rig, s, "wrap_grip")
    wr, d, n, a = hand_frame_world(rig, s)
    pc = wr.lerp(Wh(rig, "finger3-1." + s), 0.85) + n * 0.022
    A_ = a.normalized(); D_ = (d - A_ * d.dot(A_)).normalized()
    al = Vector(axis_local).normalized()
    fl = Vector(fwd_local).normalized() if fwd_local is not None else (Vector((0, 1, 0)) if abs(al.y) < 0.9 else Vector((1, 0, 0)))
    fl = (fl - al * fl.dot(al)).normalized()
    Lp = Matrix((al, fl, al.cross(fl))).transposed(); Lw = Matrix((A_, D_, A_.cross(D_))).transposed()
    R = Lw @ Lp.inverted(); M = R.to_4x4(); M.translation = pc - R @ Vector(grip_local)
    return Ww.inverted() @ M
RG = {}
def grip_axis(rig, s, f, C, axis, n, pole=None, pose="wrap_grip", tol=35, search=True):
    key = (rig.name, s)
    if key not in RG:
        RG[key] = wrap_axis_rel(rig, s, Vector((0, 0, 0)), axis_local=Vector((0, 0, 1)), fwd_local=Vector((1, 0, 0)))
        clear_keys_at(rig, CAL)
    X = Vector(n); X = (X - Vector(axis) * X.dot(Vector(axis))).normalized()
    Kw = KM(Vector(C), X, Vector(axis))
    return key_prop_hand(CTRL[rig.name], s, f, Kw, RG[key], pose=pose, pole=pole, search=(pole is not None) and search, tol_deg=tol)
for r in (W1, W2, DRV, O["Driver1"]):
    for s in "LR": grip_axis(r, s, CAL, Vector((0, -0.4, 1.0)), Vector((1, 0, 0)), Vector((0, -1, 0)))
    clear_keys_at(r, CAL)

# ---------------------------------------------------------------- painters
# The roller object: origin at the handle end, local +Y along the pole toward the roller, sleeve centre at SLEEVE.
# (02_chars joined the parts with the origin at the pole's middle: move it to the handle end, and shorten the pole to 1.25 m)
for _rn in ("Roller1", "Roller2"):
    _me = O[_rn].data
    if not O[_rn].get("origin_fixed"):
        # the join kept the pole cylinder's 90-degree X rotation in the object: bake it so local +Y runs along the pole
        _me.transform(Matrix.Translation((0, 1.55 / 2, 0)) @ O[_rn].matrix_world.to_3x3().normalized().to_4x4())
        O[_rn].rotation_euler = (0, 0, 0); O[_rn].rotation_mode = 'QUATERNION'; O[_rn].rotation_quaternion = (1, 0, 0, 0)
        for _v in _me.vertices:
            if _v.co.y > 0.40: _v.co.y -= 0.30
        _me.update(); O[_rn]["origin_fixed"] = 1
POLE_L = 1.25
SLEEVE = Vector((0.0, POLE_L + 0.20, 0.10))
SLEN = SLEEVE.length
def pole_matrix(sleeve_c, fw, handle_z):
    """the roller frame for a sleeve centre on the road (z = sleeve radius) and the handle end at height handle_z,
    the pole rising back toward the painter along -fw"""
    side = fw.cross(Vector((0, 0, 1))).normalized()
    dz = handle_z - sleeve_c.z
    # the sleeve sits off the pole line (frame bend): solve the pole pitch so the handle end lands at handle_z
    best = None
    for k in range(0, 900):
        a = math.radians(5 + k * 0.1)
        yv = (fw * math.cos(a) - Vector((0, 0, 1)) * math.sin(a)).normalized()   # handle -> roller, pointing down-forward
        zv = side.cross(yv).normalized()
        if zv.z < 0: zv = -zv
        xv = yv.cross(zv)
        R = Matrix((xv, yv, zv)).transposed()
        h = sleeve_c - R @ SLEEVE
        e = abs(h.z - handle_z)
        if best is None or e < best[0]: best = (e, R, h)
    e, R, h = best
    M = R.to_4x4(); M.translation = h
    return M

def vertical_matrix(grip_pt, fw, grip_y=0.30):
    """pole held upright beside the body, sleeve up, the frame bend facing forward; local (0, grip_y, 0) at grip_pt"""
    yv = Vector((0, 0, 1)); zv = Vector((fw.x, fw.y, 0)).normalized(); xv = yv.cross(zv)
    R = Matrix((xv, yv, zv)).transposed(); M = R.to_4x4(); M.translation = grip_pt - R @ Vector((0, grip_y, 0))
    return M

def stripe(kind, i):
    return [o for o in O if o.name.startswith("XwalkB_%s_%d" % (kind, i)) and o.get("kind") == kind][0]
def shape_axis(o, reveal):
    """(start point, end point) of the reveal along `reveal` (u 0 -> 1), through the middle of the shape"""
    pts = [o.matrix_world @ v.co for v in o.data.vertices]
    d = Vector(reveal).normalized()
    ds = [p.to_2d().dot(d.to_2d()) for p in pts]; lo, hi = min(ds), max(ds)
    a = [p for p, x in zip(pts, ds) if x < lo + 0.05]; b = [p for p, x in zip(pts, ds) if x > hi - 0.05]
    pa = sum(a, Vector()) / len(a); pb = sum(b, Vector()) / len(b)
    pa.z = pb.z = 0.0
    return pa, pb
TOP8 = stripe("top", 8); FR3 = stripe("front", 3)
for o in O:
    if o.name.startswith("XwalkB_") and "prog" in o.keys():
        if o.get("kind") == "top" and o is not TOP8:
            o["prog"] = 1.01; o.keyframe_insert('["prog"]', frame=1)
        elif o.get("kind") != "top" and o is not FR3:
            o["prog"] = -0.01; o.keyframe_insert('["prog"]', frame=1)
            o["prog"] = 1.01; o.keyframe_insert('["prog"]', frame=F_DARK_ALL)

R1, R2 = O["Roller1"], O["Roller2"]
BEST_N = {}
def best_finger_dir(rig, s, f, C, axis, ref, pole):
    """try 8 finger directions around the pole axis; keep the one the wrist reaches with the least error"""
    key = (rig.name, s)
    if key in BEST_N: return BEST_N[key]
    a0 = (ref - axis * ref.dot(axis)).normalized(); b0 = axis.cross(a0)
    best = None
    for k in range(8):
        ang = k * math.pi / 4; n = a0 * math.cos(ang) + b0 * math.sin(ang)
        e, a = grip_axis(rig, s, f, C, axis, n, pole=pole)
        sc_ = a + e * 1000
        if best is None or sc_ < best[0]: best = (sc_, k)
    BEST_N[key] = best[1]; log("BEST_GRIP", rig.name, s, "k", best[1], "score", round(best[0], 1))
    return best[1]
def finger_dir(rig, s, axis, ref):
    a0 = (ref - axis * ref.dot(axis)).normalized(); b0 = axis.cross(a0); ang = BEST_N[(rig.name, s)] * math.pi / 4
    return a0 * math.cos(ang) + b0 * math.sin(ang)
def palm_centre(rig, s):
    return (W(rig, "wrist." + s) @ RG[(rig.name, s)]).translation      # the calibrated point inside the curled fingers
PALM_LOG = []
def pole_through_palms(rig, f, fw, M_plan):
    fs(f)
    A = palm_centre(rig, "R"); B = palm_centre(rig, "L")
    d = (B - A)
    if d.length < 0.08 or d.normalized().z > -0.25:
        PALM_LOG.append((rig.name, f, "fallback")); return M_plan
    d.normalize()
    side = d.cross(Vector((0, 0, 1))).normalized(); zv = side.cross(d).normalized()
    if zv.z < 0: zv = -zv; side = -side
    R = Matrix((side, d, zv)).transposed()
    off = R @ SLEEVE
    t = (0.035 - A.z - off.z) / d.z          # handle end = A + d*t ; t<0 means the handle end is above/behind the right palm
    h = A + d * t
    if not (-0.45 < t < 0.02): PALM_LOG.append((rig.name, f, round(t, 3)))
    M = R.to_4x4(); M.translation = h
    return M
def painter(rig, roller, shape, reveal, u0, f0, f1, back, strokes_per_s=0.85, amp=0.24, side_off=0.0, handle_z=1.08):
    """walks slowly backward along the shape's axis while rolling the sleeve back and forth on it; the paint frontier is the
    point nearest the painter the sleeve has reached"""
    H = HUM[rig.name]; ctrl = CTRL[rig.name]
    pa, pb = shape_axis(shape, reveal)                 # u=0 at pa, u=1 at pb (the painter stands beyond pb, facing pa)
    L = (pb - pa).length; ax = (pb - pa).normalized()
    fw = -ax                                           # the painter faces back along the shape toward pa
    yaw = math.degrees(math.atan2(fw.x, -fw.y))
    lf = Vector((-fw.y, fw.x, 0))
    reach0 = 1.45
    # where the frontier is at the start: u0 -> point on the axis
    p_front0 = pa + ax * (L * u0)
    foot0 = p_front0 - fw * (reach0 - amp) ; foot0 = foot0 + lf * side_off * 0
    foot0 = p_front0 + ax * (reach0 - amp) + lf * side_off
    back = L * (1.0 - u0) + 0.10
    foot1 = foot0 + ax * back
    path = path_fn([(f0, foot0.to_2d()), (f1, foot1.to_2d())])
    path3 = lambda f: Vector((path(f).x, path(f).y, 0.0))
    stand(H, ctrl, f0 - 1, foot0, yaw, flex=14.0)
    H.walk(lambda f: path3(f), lambda f: yaw, f0, f1, stride=0.42, lift=0.05, bob=0.008, crouch=0.07, lean=16.0)
    prog = u0
    shape["prog"] = u0; shape.keyframe_insert('["prog"]', frame=1)
    for f in range(f0, f1 + 1, 2):
        t = (f - f0) / FPS
        ph = math.sin(2 * math.pi * strokes_per_s * t)
        foot = path3(f)
        key_spine(ctrl, f, flex=12.0 + 5.0 * ph, twist=-5.0)
        sleeve = foot + fw * (reach0 + amp * ph) + lf * 0.0
        sleeve.z = 0.035
        M = pole_matrix(sleeve, fw, handle_z + 0.03 * ph)
        key_basis(roller, f, M)
        axis = (M.to_3x3() @ Vector((0, 1, 0))).normalized()
        down = (M.to_3x3() @ Vector((0, 0, -1))).normalized()
        cR = M @ Vector((0, 0.12, 0)); cL = M @ Vector((0, 0.40, 0))
        hip = foot + Vector((0, 0, 0.95))
        poR = cR - lf * 0.30 + Vector((0, 0, -0.35)) - fw * 0.25; poL = cL + lf * 0.30 + Vector((0, 0, -0.45)) - fw * 0.15
        if f == f0:
            best_finger_dir(rig, "R", f, cR, axis, lf, poR); best_finger_dir(rig, "L", f, cL, axis, lf, poL)
        grip_axis(rig, "R", f, cR, axis, finger_dir(rig, "R", axis, lf), pole=poR, search=(f - f0) % 8 == 0)
        grip_axis(rig, "L", f, cL, axis, finger_dir(rig, "L", axis, lf), pole=poL, search=(f - f0) % 8 == 0)
        # exact contact: the pole runs through both actual palm centres, extended to the road
        M = pole_through_palms(rig, f, fw, M)
        key_basis(roller, f, M)
        sleeve = M @ SLEEVE
        near = sleeve - fw * 0.035
        u = (near - pa).dot(ax) / L
        if u > prog:
            prog = min(1.01, u)
            shape["prog"] = prog; shape.keyframe_insert('["prog"]', frame=f)
        if f % 8 == 1 or f == f0:
            look_at(ctrl, f, sleeve + Vector((0, 0, 0.15)), limit=(60, 26), blend=0.7)
    if prog < 1.0: log("PAINT_INCOMPLETE", shape.name, round(prog, 3))
    bad = [x for x in PALM_LOG if x[0] == rig.name]; log("PALM_POLE", rig.name, "flagged", len(bad), bad[:6])
    set_interp(roller, 'LINEAR')
    return foot1, yaw, M

def straighten_and_walk(rig, roller, M_last, f_rel, foot, yaw, walk_pts, f_w0, f_w1, end_yaw):
    """last stroke -> pole swung upright in the right hand (left hand lets go) -> walk -> stand and watch"""
    H = HUM[rig.name]; ctrl = CTRL[rig.name]
    fw = yaw_dir(yaw); lf = Vector((-fw.y, fw.x, 0))
    def grip_side(foot_, yaw_):
        fw_ = yaw_dir(yaw_); lf_ = Vector((-fw_.y, fw_.x, 0))
        return foot_ + lf_ * -0.27 + fw_ * 0.12 + Vector((0, 0, 0.98)), fw_, lf_
    g, fw_, lf_ = grip_side(foot, yaw)
    M_up = vertical_matrix(g, fw_)
    for f in range(f_rel, f_rel + 25, 2):
        u = smooth((f - f_rel) / 24.0)
        M = interp_mats([(0, M_last), (1, M_up)], u)
        key_basis(roller, f, M)
        axis = (M.to_3x3() @ Vector((0, 1, 0))).normalized()
        grip_axis(rig, "R", f, M @ Vector((0, 0.12 + (0.30 - 0.12) * u, 0)), axis, (M.to_3x3() @ Vector((0, 0, -1))).normalized().lerp(-lf, u),
                  pole=g - lf * 0.3 + Vector((0, 0, -0.35)) - fw * 0.3)
    H.key_root(f_rel + 24, Vector((foot.x, foot.y, H.root_head.z - 0.015)), yaw=yaw, flex=3.0)
    key_spine(ctrl, f_rel + 24, flex=2.0)
    hang_hand(ctrl, "L", f_rel + 14, out=0.06)
    path = path_fn([(f_w0 + (f_w1 - f_w0) * i / len(walk_pts), p.to_2d()) for i, p in enumerate([foot] + walk_pts)])
    p3 = lambda f: Vector((path(f).x, path(f).y, 0.0))
    yf = yaw_from_path(lambda f: path(f), f_w0, f_w1, end_yaw)
    def yaw_at(f):
        if f <= f_w0: return yaw + ((yf(f_w0 + 6) - yaw + 180) % 360 - 180) * smooth((f - f_rel - 24) / max(1, f_w0 - f_rel - 24))
        if f >= f_w1: return end_yaw
        return yf(f)
    stand(H, ctrl, f_w0 - 1, foot, yaw_at(f_w0 - 1), flex=3.0)
    H.walk(p3, yaw_at, f_w0, f_w1, stride=0.62)
    walk_arms(ctrl, lambda f: p3(f), f_w0, f_w1, stride=0.62, sides="L")
    end = p3(f_w1)
    idle_stand(H, ctrl, f_w1 + 2, FRAME_END, end, end_yaw, flex=2.0, seed=1 if rig is W1 else 2)
    frames_ = list(range(f_rel + 26, f_w0, 8)) + list(range(f_w0, f_w1 + 1, 2)) + list(range(f_w1 + 2, FRAME_END + 1, 10)) + [FRAME_END]
    for f in frames_:
        fo = foot if f < f_w0 else (p3(f) if f <= f_w1 else end)
        g, fw_, lf_ = grip_side(fo, yaw_at(f))
        M = vertical_matrix(g, fw_)
        key_basis(roller, f, M)
        grip_axis(rig, "R", f, M @ Vector((0, 0.30, 0)), Vector((0, 0, 1)), -lf_, pole=g - lf_ * 0.3 + Vector((0, 0, -0.35)) - fw_ * 0.3, tol=40)
    for f in range(f_w1 + 30, FRAME_END, 100):
        look_at(ctrl, f, Vector((0.5, -1.2, 0.2)) + Vector((random.uniform(-2, 2), random.uniform(-1.5, 1.5), 0)), limit=(60, 30), blend=0.8)
    set_interp(roller, 'LINEAR')

random.seed(15)
F_P0 = FT("B1_open_brake", 3.0)
fW1b = FT("B1b_dark_shapes", 2.6); fW2b = FT("B2_above", 0.1)
foot1, yaw1, M1 = painter(W1, R1, TOP8, (0, 1, 0), 0.60, F_P0, fW1b, 0.75, side_off=-0.28)
foot2, yaw2, M2 = painter(W2, R2, FR3, (0, -1, 0), 0.55, F_P0, fW2b, 0.85, strokes_per_s=0.8, side_off=0.45)
log("W1 foot", foot1, "yaw", round(yaw1, 1), "W2 foot", foot2, "yaw", round(yaw2, 1))
W1_END = Vector((4.6, 3.2, 0.0))
straighten_and_walk(W1, R1, M1, fW1b + 2, foot1, yaw1, [W1_END], FT("B2_above", -0.2), FT("B2_above", 2.2), 215.0)
W2_END = Vector((-4.2, -6.6, 0.0))
straighten_and_walk(W2, R2, M2, fW2b + 2, foot2, yaw2, [Vector((-2.2, foot2.y - 0.45, 0)), W2_END],
                    FT("B2_above", 0.75), FT("B2_above", 3.7), 150.0)
for o in (W1, W2):
    key_face(o, 1, brow=-0.3, squint=0.35)
    key_face(o, FT("B2_above", 0.6), brow=-0.3, squint=0.35)
    key_face(o, FT("B2_above", 1.2), smile=0.3, brow=0.15)
    blinks(o, list(range(37 if o is W1 else 101, FRAME_END - 20, 173)))
# paint trays beside the painters
fs(F_P0)
for tray, rig, off in ((O["Tray1"], W1, Vector((0.55, 0.45, 0))), (O["Tray2"], W2, Vector((-0.6, 0.35, 0)))):
    p = Wh(rig, "root"); tray.location = Vector((p.x, p.y, 0.035)) + off

# ---------------------------------------------------------------- the driver (posed in car-local space at the world origin,
# then parented to the car body: the rig rides along with the car)
def seat_driver(rig, car_root, car_body, prefix):
    """returns a pose function posing `rig` in car-local space (rig at the world origin), hands ten-to-two on the rim"""
    HD = HUM[rig.name]; CD = CTRL[rig.name]
    SW = [x for x in O if x.name.startswith(prefix + "_") and "Steering_wheel" in x.name][0]
    SW.hide_viewport = False; fs(1); bpy.context.view_layer.update()
    Mrel = car_body.matrix_world.inverted() @ SW.matrix_world
    SW.hide_viewport = True
    pts_l = [Matrix.Translation(PIV) @ Mrel @ v.co for v in SW.data.vertices]
    cen_l = sum(pts_l, Vector()) / len(pts_l)
    import numpy as _np
    _, _, vt = _np.linalg.svd(_np.array([[p.x - cen_l.x, p.y - cen_l.y, p.z - cen_l.z] for p in pts_l]), full_matrices=False)
    nrm = Vector(vt[2].tolist()).normalized()
    if nrm.y > 0: nrm = -nrm
    rad = max((p - cen_l - nrm * (p - cen_l).dot(nrm)).length for p in pts_l) * 0.93
    log(rig.name, "steering wheel centre (car-local)", cen_l, "normal", nrm, "rim r", round(rad, 3))
    UPW = (Vector((0, 0, 1)) - nrm * nrm.z).normalized(); RTW = UPW.cross(nrm).normalized()
    if RTW.x < 0: RTW = -RTW
    SEAT_L = Vector((-0.34, -0.08, 0.33))
    def pose(f, lean=0.0, head=(0.0, 0.0), clench=1.0):
        HD.key_root(f, Vector((SEAT_L.x, SEAT_L.y, SEAT_L.z + 0.10)), yaw=180.0, flex=-14.0 + lean)
        key_spine(CD, f, flex=6.0 + lean * 0.5)
        for s, dx in (("L", -0.11), ("R", 0.13)):
            foot = Vector((SEAT_L.x + dx, 0.64, 0.22))
            a = CD.BN["foot." + s].head_local
            M = Matrix.Translation(foot) @ Matrix.Rotation(math.radians(180), 4, 'Z') @ Matrix.Rotation(math.radians(-25), 4, 'X') @ Matrix.Translation(-a) @ CD.rest("IK_foot." + s)
            CD.key_world("IK_foot." + s, f, M)
            key_pole(CD, s, f, foot + Vector((0, -0.15, 0.6)), kind="knee")
        for s, sg in (("L", -1), ("R", 1)):
            rdir = (RTW * sg * math.cos(math.radians(30)) + UPW * math.sin(math.radians(30))).normalized()
            P = cen_l + rdir * rad
            tang = nrm.cross(rdir).normalized()
            grip_axis(rig, s, f, P, tang, -rdir, pole=P + Vector((0.28 * sg, -0.25, -0.35)), tol=45)
        key_head(CD, f, head[0], head[1])
    return pose

# ---- the red car's driver (acting face at the open window)
pose2 = seat_driver(DRV, CAR2, CAR2B, "Car2")
F_DRV0 = F2_IN
for f in list(range(F_DRV0, FRAME_END + 1, 6)) + [FRAME_END]:
    t = (f - FT("B5b_think")) / FPS
    lean = 0.0; head = (0.0, -4.0)
    if 0 <= t < 0.5: lean = -6.0 * smooth(t / 0.25); head = (0.0, -10.0)
    elif 0.5 <= t < 3.6: lean = 6.0; head = (math.sin(t * 2.5) * 4, -2.0)
    elif t >= 3.6 and f < F2_STOP: lean = 9.0 * smooth((t - 3.6) / 0.4); head = (0.0, -2.0)
    elif f >= F2_STOP: lean = 2.0; head = (8.0 * math.sin((f - F2_STOP) / 50.0), -6.0)
    pose2(f, lean, head)
key_face(DRV, F_DRV0, brow=0.0)
key_face(DRV, FT("B5b_think", -0.05), brow=0.0)
key_face(DRV, FT("B5b_think", 0.25), brow=1.0, jaw=0.45)
key_face(DRV, FT("B5b_think", 2.8), brow=0.8, jaw=0.25)
key_face(DRV, F2_STOP + 30, brow=0.3, jaw=0.05)
key_face(DRV, F2_STOP + 120, smile=0.25, brow=0.2)
blinks(DRV, [F_DRV0 + 30, FT("B5b_think", 3.0), F2_STOP + 60, F2_STOP + 230, F2_STOP + 420])
fs(FT("B5b_think", 1.0)); sc["EYE2_L"] = list((Wh(DRV, "eye.L") + Wh(DRV, "eye.R")) / 2); log("Driver eye car-local", sc["EYE2_L"])
DRV.parent = CAR2B; DRV.matrix_parent_inverse = Matrix.Translation(-PIV)

# ---- the blue car's driver: only his arms and hands are seen (the opening POV is his eyes); his head is masked out
D1 = O["Driver1"]
pose1 = seat_driver(D1, CAR1, CAR1B, "Car1")
for f in range(1, FW(4.0) + 1, 4):
    t = (f - 1) / FPS
    lean = 7.0 * smooth(t / 0.2) if t < TSTOP1 else 7.0 * math.exp(-(t - TSTOP1) * 3.0)
    pose1(f, lean, (0.0, -3.0))
fs(1)
EYE1 = (Wh(D1, "eye.L") + Wh(D1, "eye.R")) / 2           # car-local (rig still at the origin)
sc["EYE1_L"] = list(EYE1); log("Driver1 eye car-local", EYE1)
D1.parent = CAR1B; D1.matrix_parent_inverse = Matrix.Translation(-PIV)
body1 = [c for c in D1.children if c.type == 'MESH' and c.name.endswith(".body")][0]
names = {b.name for b in D1.data.bones}; i2n = {g.index: g.name for g in body1.vertex_groups if g.name in names}
hv = []
for v in body1.data.vertices:
    best = max(((g.weight, i2n.get(g.group)) for g in v.groups if g.group in i2n), default=(0, None))
    if best[1] and best[1].startswith(("head", "neck", "jaw", "eye", "orbic", "oris", "levator", "risor", "temporal", "tongue", "special", "oculi", "nose", "cheek")):
        hv.append(v.index)
vg = body1.vertex_groups.new(name="POV_head"); vg.add(hv, 1.0, 'REPLACE')
mk = body1.modifiers.new("POV_head", 'MASK'); mk.vertex_group = "POV_head"; mk.invert_vertex_group = True
for c in D1.children:
    if c.type == 'MESH' and not c.name.endswith(".body") and not c.name.endswith(".clothes") and "shoes" not in c.name.lower():
        c.hide_render = True; c.hide_viewport = True
log("Driver1 head verts masked", len(hv))
quat_continuity(DRV); quat_continuity(D1); quat_continuity(W1); quat_continuity(W2)

# ================================================================== tyre smoke (car1 skid): puffs from the front tyres
puffs = sorted([o for o in O if o.name.startswith("Puff")], key=lambda o: o.name)
rnd = random.Random(15)
for i, p in enumerate(puffs):
    side = -1 if i % 2 == 0 else 1
    fb = 6 + i * 4; life = 80
    fs(fb)
    wheel = Vector((0.74 * side, 1.38, 0.15))
    base = CAR1.matrix_world @ wheel
    p.location = base; p.scale = (0.25, 0.25, 0.2); p["opacity"] = 0.0
    p.keyframe_insert("location", frame=fb - 1); p.keyframe_insert("scale", frame=fb - 1); p.keyframe_insert('["opacity"]', frame=fb - 1)
    p.keyframe_insert("location", frame=1); p.keyframe_insert("scale", frame=1); p.keyframe_insert('["opacity"]', frame=1)
    p["opacity"] = 0.85; p.keyframe_insert('["opacity"]', frame=fb + 3)
    drift = Vector((side * rnd.uniform(0.5, 1.2), rnd.uniform(-0.6, 0.6), rnd.uniform(0.5, 0.9)))
    p.location = base + drift; p.scale = (1.0, 1.0, 0.8); p.keyframe_insert("location", frame=fb + life); p.keyframe_insert("scale", frame=fb + life)
    p["opacity"] = 0.0; p.keyframe_insert('["opacity"]', frame=fb + life)
    p.rotation_euler = (0, 0, rnd.uniform(0, 6));
    for fc in iter_fcurves(p.animation_data.action):
        for kp in fc.keyframe_points:
            if kp.co.x < fb - 0.5: kp.interpolation = 'CONSTANT'

for n_, hv in _HIDDEN:
    if n_ in O: O[n_].hide_viewport = hv
log("anim seconds", round(_time.time() - _T0))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(dict(car1_stop=F1_STOP, car2_in=F2_IN, car2_stop=F2_STOP, car2_go=F2_GO, ys1={k: ys1[k] for k in (1, F1_STOP)},
               w1=[F_P0, fW1b], w2=[F_P0, fW2b], log=[str(x) for x in LOG]), open(OUT + ".anim.json", "w"), indent=1)
print("ANIM_SAVED", OUT)
