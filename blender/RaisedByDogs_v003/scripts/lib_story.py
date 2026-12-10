# EscapeArtist v011: staging helpers (exec'd by 02_animate.py after anim_lib, hand_poses, lib_anim and CTRL/HUM setup).
# Copied from the client-approved PrisonKeyCake v011 (rebuild06) 02_animate.py / 02b_story.py, unchanged.
def key_pole(ctrl, side, f, target, kind="elbow"):
    n = ("Pole_elbow." if kind == "elbow" else "Pole_knee.") + side; pb = ctrl.PB[n]
    pb.location = ctrl.rest(n).to_3x3().inverted() @ (Vector(target) - ctrl.BN[n].head_local)
    pb.keyframe_insert("location", frame=f, group=n)

def key_spine(ctrl, f, flex=0.0, twist=0.0, side=0.0):
    for n, w in Human.SPINE_W.items():
        ctrl.key_rot(n, f, [("X", flex * w), ("Y", side * w), ("Z", twist * w)])

# ---- head aiming: signs solved numerically once per rig
_HS = {}
def head_signs(rig):
    if rig.name in _HS: return _HS[rig.name]
    ctrl = CTRL[rig.name]; pb = rig.pose.bones["head"]; q0 = pb.rotation_quaternion.copy(); upd()
    e0 = Wh(rig, "eye.L"); h0 = Wh(rig, "head")
    out = {}
    for ax, i in (("X", 0), ("Z", 2)):
        pb.rotation_quaternion = Quaternion(Vector([1 if k == i else 0 for k in range(3)]), math.radians(10)); upd()
        d = Wh(rig, "eye.L") - e0
        out[ax] = d
        pb.rotation_quaternion = q0; upd()
    # X rotation: + moves the eye down? ; Z rotation: + moves the eye to the rig's left (+x at rest)?
    _HS[rig.name] = (1 if out["X"].z < 0 else -1, 1 if out["Z"].x > 0 else -1)
    return _HS[rig.name]

def key_head(ctrl, f, yaw, pitch, roll=0.0):
    """yaw +: turn toward the rig's own left; pitch +: look down (signs fixed per rig)"""
    rig = ctrl.o if hasattr(ctrl, "o") else None
    sx, sz = head_signs(ctrl.o)
    for n, w in (("neck01", 0.25), ("neck02", 0.25), ("neck03", 0.2), ("head", 0.3)):
        ctrl.key_rot(n, f, [("X", sx * pitch * w), ("Y", roll * w), ("Z", sz * yaw * w)])

def look_at(ctrl, f, target, limit=(70, 45), blend=1.0, base=(0.0, 0.0)):
    """key the neck/head so the face turns toward target (world). Evaluated after the root/spine keys of f."""
    rig = ctrl.o
    key_head(ctrl, f, base[0], base[1]); fs(f)
    hd = Wh(rig, "head"); eye = (Wh(rig, "eye.L") + Wh(rig, "eye.R")) / 2
    fwd = (eye - hd); fwd.z = 0
    if fwd.length < 1e-4: return
    fwd.normalize()
    left = Vector((-fwd.y, fwd.x, 0))      # rig's left when facing fwd (rest faces -Y, its left is +X)
    v = Vector(target) - eye
    yaw = math.degrees(math.atan2(v.dot(left), v.dot(fwd)))
    pitch = math.degrees(math.atan2(-v.z, Vector((v.x, v.y)).length))
    # eye forward already points slightly down at rest
    yaw = max(-limit[0], min(limit[0], yaw)) * blend + base[0]
    pitch = max(-limit[1], min(limit[1], pitch - 4.0)) * blend + base[1]
    # EscapeArtist v011: verify the yaw sign on this rig (the solved sign was mirrored on the seated prisoner)
    def _err(yv):
        key_head(ctrl, f, yv, pitch); fs(f)
        e2 = (Wh(rig, "eye.L") + Wh(rig, "eye.R")) / 2; h2 = Wh(rig, "head"); d2 = (e2 - h2); d2.z = 0; t2 = Vector(target) - e2; t2.z = 0
        return d2.normalized().angle(t2.normalized()) if d2.length > 1e-5 and t2.length > 1e-5 else 0.0
    alt = 2 * base[0] - yaw
    if _err(alt) < _err(yaw) - 1e-3: yaw = alt
    key_head(ctrl, f, yaw, pitch)

def yaw_dir(yaw):   # facing direction of a rig turned by yaw degrees (rest faces -Y)
    a = math.radians(yaw); return Vector((math.sin(a), -math.cos(a), 0))

# ---- seated / standing roots
def seat_root(H, ctrl, f, pos, yaw, flex=0.0, side=0.0):
    H.key_root(f, Vector(pos), yaw=yaw, flex=flex, side=side)

def plant_feet(ctrl, f, pts, yaw, pole_fwd=0.8):
    for s in "LR":
        a = ctrl.BN["foot." + s].head_local; tgt = Vector(pts[s])
        M = Matrix.Translation(tgt) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Translation(-a) @ ctrl.rest("IK_foot." + s)
        ctrl.key_world("IK_foot." + s, f, M)
        key_pole(ctrl, s, f, tgt + yaw_dir(yaw) * pole_fwd + Vector((0, 0, 0.45)), kind="knee")

def stand(H, ctrl, f, pos, yaw, flex=3.0, side=0.0, feet=True, stance=0.11, dz=None):
    pos = Vector(pos); dz = pos.z if dz is None else dz
    H.key_root(f, Vector((pos.x, pos.y, H.root_head.z - 0.015 + dz)), yaw=yaw, flex=flex, side=side)
    if feet:
        fw = yaw_dir(yaw); lf = Vector((-fw.y, fw.x, 0))
        pts = {}
        for s, sg in (("L", 1), ("R", -1)):
            a = ctrl.BN["foot." + s].head_local
            pts[s] = pos + lf * sg * stance + Vector((0, 0, a.z)) + fw * 0.02
        plant_feet(ctrl, f, pts, yaw)

# ---- hands
def hand_frame_world(rig, s):
    """(wrist, d, n, a) in world for the current pose (rigs sit at the world origin, identity)"""
    H = _Hand(rig, s); return H.frame()

def key_ik_world(ctrl, s, f, Mw):
    ctrl.key_world("IK_hand." + s, f, Mw)

def key_prop_hand(ctrl, s, f, Kw, Rkh, pose=None, pole=None, amount=1.0, search=True, tol_deg=4.0):
    """key the hand so the prop gripped with Rkh (prop relative to wrist) sits at world Kw.
    The wrist limits may clamp the hand: search the elbow pole for the closest reachable orientation, then
    correct the IK position so the prop lands exactly where asked (logged if the angle error stays large)."""
    rig = ctrl.o
    if pose: apply_pose(rig, s, pose, f, amount=amount)
    tgt = Kw @ Rkh.inverted()
    def err():
        fs(f); K = W(rig, "wrist." + s) @ Rkh
        q = K.to_quaternion().rotation_difference(Kw.to_quaternion())
        return (K.translation - Kw.translation).length, math.degrees(abs(q.angle if q.angle <= math.pi else 2 * math.pi - q.angle))
    key_ik_world(ctrl, s, f, tgt)
    best = None
    cands = [None] if pole is None else [Vector(pole) + Vector(o) for o in ((0, 0, 0), (0.3, 0, 0), (-0.3, 0, 0), (0, 0.3, 0), (0, -0.3, 0), (0, 0, 0.3), (0, 0, -0.3))]
    if not search: cands = cands[:1]
    for pl in cands:
        if pl is not None: key_pole(ctrl, s, f, pl)
        e, a = err()
        if best is None or a + e * 300 < best[0]: best = (a + e * 300, pl, e, a)
        if a < 1.0: break
    if best[1] is not None: key_pole(ctrl, s, f, best[1])
    pb = rig.pose.bones["IK_hand." + s]
    for _ in range(3):
        fs(f); K = W(rig, "wrist." + s) @ Rkh; d = Kw.translation - K.translation
        if d.length < 0.0005: break
        M = W(rig, "IK_hand." + s).copy(); M.translation += d; key_ik_world(ctrl, s, f, M)
    e, a = err()
    if e > 0.004 or a > tol_deg: log("GRIP_ERR", rig.name, s, f, "mm", round(e * 1000, 1), "deg", round(a, 1))
    return e, a

def hang_hand(ctrl, s, f, swing=0.0, out=0.0, lift=0.0, pose="relaxed", bend=0.0):
    """a relaxed hanging arm (elbow slightly bent), hand by the thigh; swing + = forward"""
    rig = ctrl.o; fs(f)
    sh = Wh(rig, "upperarm01." + s); pel = Wh(rig, "root")
    fwd = (Wh(rig, "eye.L") + Wh(rig, "eye.R")) / 2 - Wh(rig, "head"); fwd.z = 0; fwd.normalize()
    sg = 1 if s == "L" else -1
    lat = Vector((-fwd.y, fwd.x, 0)) * sg          # outward for this side
    Wp = sh + Vector((0, 0, -0.50 + lift)) + lat * (0.035 + out) + fwd * (0.05 + swing + bend * 0.5)
    d = (Vector((0, 0, -1)) + fwd * (0.25 + swing * 1.5 + bend)).normalized()
    n = -lat
    apply_pose(rig, s, pose, f)
    HUM[rig.name].key_hand(s, f, Wp, d, n, pole=sh + Vector((0, 0, -0.3)) - fwd * 0.5 + lat * 0.25)

def surface_hand(ctrl, s, f, P, fdir, pose="relaxed", pole=None, skin=0.012, normal=(0, 0, -1)):
    rig = ctrl.o
    apply_pose(rig, s, pose, f)
    place_hand(rig, s, f, P, Vector(normal), Vector(fdir), skin=skin)
    if pole is not None: key_pole(ctrl, s, f, pole)

def clear_keys_at(rig, f):
    ad = rig.animation_data
    if not ad or not ad.action: return
    for fc in iter_fcurves(ad.action):
        for kp in [k for k in fc.keyframe_points if abs(k.co.x - f) < 0.5]:
            fc.keyframe_points.remove(kp)

# ================================================================== grip calibration (prop relative to the wrist bone)
CAL = -200
def calib(rig, s, pose):
    ctrl = CTRL[rig.name]; fs(CAL)
    HUM[rig.name].key_root(CAL, Vector((0, 0, HUM[rig.name].root_head.z)), yaw=0)
    sh = Wh(rig, "upperarm01." + s)
    sg = 1 if s == "L" else -1
    HUM[rig.name].key_hand(s, CAL, sh + Vector((0.15 * sg, -0.35, -0.25)), Vector((0, -1, -0.3)), Vector((0, 0, -1)))
    apply_pose(rig, s, pose, CAL); fs(CAL)
    return W(rig, "wrist." + s)

def pinch_rel(rig, s):
    Ww = calib(rig, s, "pinch")
    th = Wt(rig, "finger1-3." + s); ix = Wt(rig, "finger2-3." + s); P = (th + ix) / 2
    a = (th - ix).normalized()
    d = (ix - Wh(rig, "wrist." + s)); d = (d - a * d.dot(a)).normalized()
    X = d; Z = a; Y = Z.cross(X)
    M = Matrix((X, Y, Z)).transposed().to_4x4(); M.translation = P - X * 0.011
    return Ww.inverted() @ M

def press_rel(rig, s):
    Ww = calib(rig, s, "point")
    wr, d, n, a = hand_frame_world(rig, s)
    b = Wh(rig, "finger2-1." + s); t = Wt(rig, "finger2-3." + s); X = (t - b).normalized()
    Z = -n; Z = (Z - X * Z.dot(X)).normalized(); Y = Z.cross(X)
    M = Matrix((X, Y, Z)).transposed().to_4x4(); M.translation = t + n * 0.0125 - X * 0.012
    return Ww.inverted() @ M

def wrap_rel(rig, s, handle_local=Vector((0, 0, 0.25))):
    Ww = calib(rig, s, "wrap_grip")
    wr, d, n, a = hand_frame_world(rig, s)
    pc = wr.lerp(Wh(rig, "finger3-1." + s), 0.85) + n * 0.022
    X = a.normalized(); Z = (-d - X * (-d).dot(X)).normalized(); Y = Z.cross(X)
    M = Matrix((X, Y, Z)).transposed().to_4x4(); M.translation = pc - Matrix((X, Y, Z)).transposed() @ handle_local
    return Ww.inverted() @ M


def lerpv(a, b, u): return Vector(a).lerp(Vector(b), u)
def KM(pos, xdir, zup=(0, 0, 1)):
    X = Vector(xdir).normalized(); Z = Vector(zup); Z = (Z - X * Z.dot(X)).normalized(); Y = Z.cross(X)
    M = Matrix((X, Y, Z)).transposed().to_4x4(); M.translation = Vector(pos); return M
def pchip_keys(keys):
    """keys: [(f, value)] -> f(x) monotone cubic"""
    return pchip(keys)
def interp_mats(keys, f):
    """keys [(frame, Matrix)] -> slerp/lerp between neighbours (smoothstep)"""
    if f <= keys[0][0]: return keys[0][1]
    if f >= keys[-1][0]: return keys[-1][1]
    for (f0, M0), (f1, M1) in zip(keys, keys[1:]):
        if f0 <= f <= f1:
            u = smoothstep((f - f0) / (f1 - f0))
            l0, q0, _ = M0.decompose(); l1, q1, _ = M1.decompose()
            if q0.dot(q1) < 0: q1 = -q1
            M = q0.slerp(q1, u).to_matrix().to_4x4(); M.translation = l0.lerp(l1, u); return M

def seat_snap(H, ctrl, f, pos, yaw, trousers, seat_top, xy, r=0.12, flex=0.0):
    z = pos[2]
    for _ in range(4):
        seat_root(H, ctrl, f, (pos[0], pos[1], z), yaw, flex=flex); fs(f)
        low = min(p[1].z for p in eval_points(trousers) if (p[1].to_2d() - Vector(xy)).length < r)
        z += (seat_top + 0.004) - low
    seat_root(H, ctrl, f, (pos[0], pos[1], z), yaw, flex=flex)
    log("seat snapped", ctrl.o.name, f, round(z, 4)); return z

def path_fn(pts):
    """pts [(f, (x, y))] -> f -> Vector (monotone cubic per axis)"""
    fx = pchip([(f, p[0]) for f, p in pts]); fy = pchip([(f, p[1]) for f, p in pts])
    return lambda f: Vector((fx(f), fy(f), 0.0))
def yaw_from_path(path, f0, f1, end_yaw=None, look=6):
    def yf(f):
        a = path(max(f0, f - look)); b = path(min(f1, f + look)); d = b - a
        if d.length < 0.02:
            return end_yaw if end_yaw is not None else 0.0
        return math.degrees(math.atan2(d.x, -d.y))
    return yf
def cut(rig, f):
    """a hidden relocation between f and f+1: hold f, no overshoot from f+1 on"""
    ad = rig.animation_data
    for fc in iter_fcurves(ad.action):
        for kp in fc.keyframe_points:
            if abs(kp.co.x - f) < 0.5: kp.interpolation = 'CONSTANT'
            if abs(kp.co.x - (f + 1)) < 0.5: kp.handle_left_type = kp.handle_right_type = 'VECTOR'
        fc.update()
def walk_arms(ctrl, path, f0, f1, stride=0.7, sides="LR", amp=0.10, step=4):
    d = 0.0; prev = path(f0)
    for f in range(f0, f1 + 1):
        p = path(f); d += (p - prev).length; prev = p
        if (f - f0) % step and f != f1: continue
        ph = 2 * math.pi * d / (2 * stride)
        for s_ in sides:
            sg = 1 if s_ == "L" else -1
            hang_hand(ctrl, s_, f, swing=amp * math.sin(ph) * sg * -1, bend=0.12)
def idle_stand(H, ctrl, f0, f1, pos, yaw, flex=3.0, step=12, sway=0.006, seed=0):
    for f in list(range(f0, f1, step)) + [f1]:
        br = math.sin(2 * math.pi * f / 200.0 + seed)
        stand(H, ctrl, f, pos + Vector((sway * math.sin(f / 37.0 + seed), 0, 0)), yaw, flex=flex + 0.8 * br)
def ktween(keys, f):
    return interp_mats(keys, f)
def actual_rel(rig, s, obj, f):
    fs(f); return W(rig, "wrist." + s).inverted() @ obj.matrix_world


def wrap_diag_rel(rig, s_, tdeg, roll):
    """(EscapeArtist v011) a diagonal tool grip: the handle sits in the palm at tdeg between across-the-palm and
    along-the-fingers, so the wrist stays near neutral when the prop points along the forearm"""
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
