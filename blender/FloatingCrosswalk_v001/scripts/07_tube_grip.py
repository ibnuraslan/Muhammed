"""Tube grip (render-check round): every holding hand wraps the roller pole / steering-wheel rim it holds.

blender -b in.blend --python 07_tube_grip.py -- out.blend [f0 f1]

The v1 grips came from 03_animate: wrap_grip fists closed tighter than the pole and pole_through_palms put the
pole axis 5-60 mm off the fist hole (through knuckles or beside the hand); the drivers' hands lay on top of the
rim. Re-aiming the props (05) could not fix both hands of every frame, so here the props stay where they are and
the hands go onto them:
1. Roller poles are thinned to 1.3 cm radius (2.6 cm, a real extension pole).
2. For each hand a fist is solved ONCE around a virtual cylinder of the tube's radius lying across the palm
   (fingers and thumb close until each phalanx touches it). Its axis is stored in the wrist bone's space.
3. Every frame a hand holds a tube, the wrist gets the smallest rotation + shift that lays that stored axis on
   the tube's centre line (the pole axis; the nearest point and tangent of the rim's centre circle). The roll of
   the hand round the tube and its slide along it stay as animated, so the wrist limits are not fought.
   IK_hand is keyed every frame (re-measured 3 times so the IK/limit result lands on the target).
4. The red car's driver sat too far back to reach the rim: his root is moved toward the wheel per root key
   until both wrists reach their IK targets.
Fingers of each held run are keyed to the solved fist at the run's ends (in-run finger keys removed).
"""
import bpy, sys, os, math
from mathutils import Vector, Matrix, Quaternion

a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]
sc = bpy.context.scene
F0, F1 = (int(a[1]), int(a[2])) if len(a) > 2 else (sc.frame_start, sc.frame_end)
O = bpy.data.objects
PIPE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "pipeline")
exec(open(os.path.join(PIPE, "hand_poses.py")).read())     # _Hand, _pose_rots, _b, FING, add_hand_limits

POLE_END = 1.20; POLE_R = 0.013
FINGER_R = 0.0085        # half-thickness of a finger round its bone
SKIN = 0.026             # palm bone plane -> palm skin
FINGER_GAP = 0.006       # fingertips stop this far outside the tube surface (edges crossed the rim at +1 mm)
FULL_GRIP = {"Driver1"}   # POV driver keeps both hands on the wheel all film (his resting hands sank into the rim)
RIM_EXTRA = {4: 0.004, 5: 0.010}   # the rim curves away from a straight fist: ring and little fingers stop earlier

def fcurves(obj):
    out = []; ad = obj.animation_data
    if not (ad and ad.action): return out
    for l in ad.action.layers:
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out

# 1. thin the poles ---------------------------------------------------------------------
for rn in ("Roller1", "Roller2"):
    me = O[rn].data
    if not O[rn].get("pole_thinned"):
        for v in me.vertices:
            if v.co.y < POLE_END + 0.02:
                r = math.hypot(v.co.x, v.co.z)
                if r > 1e-6 and r > POLE_R * 0.6:
                    s = min(1.0, POLE_R / r) if r > POLE_R else POLE_R / 0.0175
                    v.co.x *= s; v.co.z *= s
        me.update(); O[rn]["pole_thinned"] = 1

# tubes -----------------------------------------------------------------------------------
import numpy as _np
def rim_circle(wheel):
    """wheel-local centre, unit normal, centreline radius, tube radius of the rim"""
    V = _np.array([v.co[:] for v in wheel.data.vertices]); c = V.mean(0)
    _, _, vt = _np.linalg.svd(V - c, full_matrices=False); n = vt[2]
    r = _np.linalg.norm((V - c) - _np.outer((V - c) @ n, n), axis=1)
    rim = V[r > r.max() * 0.80]; h = (rim - c) @ n; c = c + n * float(_np.median(h))
    rr = _np.linalg.norm((rim - c) - _np.outer((rim - c) @ n, n), axis=1)
    return Vector(c.tolist()), Vector(n.tolist()).normalized(), float((rr.max() + rr.min()) / 2), float((rr.max() - rr.min()) / 2)
RIM = {}
def tube_at(kind, obj, p):
    """nearest centre-line point and unit direction of the tube near world point p"""
    if kind == "pole":
        M = obj.matrix_world; d = (M.to_3x3() @ Vector((0, 1, 0))).normalized(); h = M.translation
        t = max(0.0, min(POLE_END * M.to_scale().y, (p - h).dot(d))); return h + d * t, d
    c, n, R, tr = RIM[obj.name]; M = obj.matrix_world; cw = M @ c; nw = (M.to_3x3() @ n).normalized()
    v = p - cw; v = v - nw * v.dot(nw)
    if v.length < 1e-6: v = nw.orthogonal()
    rd = v.normalized(); return cw + rd * R * M.to_scale().x, nw.cross(rd).normalized()
def tube_r(kind, obj):
    return POLE_R if kind == "pole" else RIM[obj.name][3] * obj.matrix_world.to_scale().x

# 2. fist around a cylinder -----------------------------------------------------------
def solve_fist(rig, s, radius, extra=None):
    """finger rotations + the cylinder axis (point, direction) in the wrist bone's space"""
    H = _Hand(rig, s); wr, d, n, acr = H.frame()
    PB = rig.pose.bones; BN = rig.data.bones
    palm = wr.lerp(H.fk({})[_b(3, 1, s)][0], 0.6)
    p0 = palm + n * (SKIN + radius); ax = acr.normalized()
    def dist(q):                 # distance from armature-space point to the cylinder surface
        v = q - p0; return (v - ax * v.dot(ax)).length - radius
    open_ = _pose_rots(rig, s, "shield"); closed = _pose_rots(rig, s, "power_fist")
    rot = dict(_pose_rots(rig, s, "relaxed")); rot.update(open_)
    def touching(bones, R, gap=0.0):
        F = H.fk(R)
        return any(dist(F[bn][0].lerp(F[bn][1], u)) < FINGER_R + gap for bn in bones for u in (0.35, 0.7, 1.0))
    rep = {}
    th = [_b(1, j, s) for j in (1, 2, 3)]; best = None
    for i in range(41):
        u = i / 40.0; trial = dict(rot)
        for bn in th: trial[bn] = open_[bn].slerp(closed[bn], u)
        F = H.fk(trial)
        pen = sum(max(0.0, FINGER_R - dist(F[bn][0].lerp(F[bn][1], w))) for bn in th[1:] for w in (0.35, 0.7, 1.0))
        if best is None or pen <= best[0] + 1e-5: best = (pen, u, trial)
    thumb = {bn: best[2][bn] for bn in th}
    for k in FING:
        chain = [_b(k, j, s) for j in (1, 2, 3)]; probe = chain; hit = None
        for i in range(41):
            u = i / 40.0; trial = dict(rot)
            for bn in chain: trial[bn] = open_[bn].slerp(closed[bn], u)
            if touching(probe, trial, (extra or {}).get(k, 0.0)): hit = u; break
            rot = trial
        rep[k] = hit
    rot.update(thumb); rep[1] = (best[1], round(best[0] * 1000, 1))
    Wm = PB["wrist." + s].matrix
    loc = Wm.inverted() @ p0; dl = (Wm.to_3x3().inverted() @ ax).normalized()
    return rot, loc, dl, rep

def key_fingers(rig, s, rot, f):
    for bn, q in rot.items():
        pb = rig.pose.bones[bn]; pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = q
        pb.keyframe_insert("rotation_quaternion", frame=f, group=bn)
def clear_finger_keys(rig, s, f0, f1):
    for fc in fcurves(rig):
        if ("finger" in fc.data_path) and ('.%s"]' % s) in fc.data_path:
            for kp in [k for k in fc.keyframe_points if f0 <= k.co.x <= f1][::-1]: fc.keyframe_points.remove(kp)

# holders -------------------------------------------------------------------------------
JOBS = [("W1", "pole", "Roller1"), ("W2", "pole", "Roller2"),
        ("Driver1", "rim", "Car1_Steering_wheel_GEN4DR_INTERIOR_0"), ("Driver", "rim", "Car2_Steering_wheel_GEN4DR_INTERIOR_0")]
for _, kind, on in JOBS:
    if kind == "rim": RIM[on] = rim_circle(O[on])
def ik_range(rig):
    fr = sorted({round(k.co.x) for fc in fcurves(rig) if "IK_hand" in fc.data_path for k in fc.keyframe_points})
    return fr[0], fr[-1]
def holds(rig, kind, obj, s):
    w = rig.matrix_world @ rig.pose.bones["IK_hand." + s].matrix.translation
    if kind == "rim": return True
    M = obj.matrix_world; d = (M.to_3x3() @ Vector((0, 1, 0))).normalized(); t = (w - M.translation).dot(d)
    return -0.05 < t < POLE_END and ((w - M.translation) - d * t).length < 0.12

# 4. red driver reach (before the per-frame pass: it moves his body) ----------------------
def reach(rn, kind, on):
    rig = O[rn]; pb = rig.pose.bones["root"]
    RL = {fc.array_index: fc for fc in fcurves(rig) if fc.data_path == 'pose.bones["root"].location'}
    if not RL: return 0.0
    worst = 0.0
    for j in range(len(RL[0].keyframe_points)):
        f = round(RL[0].keyframe_points[j].co.x)
        for it in range(8):
            sc.frame_set(f)
            W0 = {sd: rig.pose.bones["wrist." + sd].matrix.copy() for sd in "LR"}
            for sd in "LR":                       # IK targets onto the rim (from the animated wrist)
                rig.pose.bones["IK_hand." + sd].matrix = place(rig, sd, kind, O[on], W0[sd])[0]
            bpy.context.view_layer.update()
            err = Vector()
            for sd in "LR":
                e = rig.pose.bones["IK_hand." + sd].matrix.translation - rig.pose.bones["wrist." + sd].matrix.translation
                if e.length > 0.003: err += e
            if err.length < 0.003: break
            sc.frame_set(f)                       # back to the keyed pose, move the body by 80 % of the shortfall
            M = pb.matrix.copy(); M.translation += err * 0.8; pb.matrix = M; bpy.context.view_layer.update()
            for i in range(3):
                kp = RL[i].keyframe_points[j]; v = pb.location[i]; dy = v - kp.co.y
                kp.co.y = v; kp.handle_left.y += dy; kp.handle_right.y += dy; RL[i].update()
        worst = max(worst, err.length)
    return worst

# 3. per-frame placement ------------------------------------------------------------------
FIST = {}
RUNS = {}
ARM = {}
def arm_len(rig, s):
    if (rig.name, s) not in ARM:
        ARM[(rig.name, s)] = sum(rig.data.bones[n + "." + s].length for n in ("upperarm01", "upperarm02", "lowerarm01", "lowerarm02"))
    return ARM[(rig.name, s)]
def place(rig, s, kind, obj, W0):
    """wrist matrix (armature space) for this hand on the tube: the fist axis on the tube's centre line, at the
    hand's animated slide position (pulled within reach), rolled round the tube to the most neutral wrist"""
    _, loc, dl, _ = FIST[(rig.name, s)]; Mw = rig.matrix_world; Mi = Mw.inverted(); PB = rig.pose.bones; BN = rig.data.bones
    LA = PB["lowerarm02." + s].matrix
    N = LA.to_3x3() @ (BN["lowerarm02." + s].matrix_local.inverted() @ BN["wrist." + s].matrix_local).to_3x3()
    sh = PB["upperarm01." + s].head; L = arm_len(rig, s) * 0.96
    tgt = PB["IK_hand." + s].matrix.translation
    c, u = tube_at(kind, obj, Mw @ tgt); c = Mi @ c; u = (Mi.to_3x3() @ u).normalized()
    if kind == "pole":                                   # slide along the pole toward the shoulder until reachable
        M = obj.matrix_world; d = (Mi.to_3x3() @ (M.to_3x3() @ Vector((0, 1, 0)))).normalized(); h0 = Mi @ M.translation
        t = (c - h0).dot(d)
        if s == "L" and any(r0 <= sc.frame_current <= r1 for r0, r1 in RUNS.get((rig.name, "R"), [])):
            tR = (PB["IK_hand.R"].matrix.translation - h0).dot(d)      # two hands: left below the right
            t = max(0.02, min(POLE_END - 0.05, tR + LEFT_GAP)); c = h0 + d * t
        for _ in range(60):
            if (c - sh).length <= L: break
            tn = (sh - h0).dot(d); t += max(-0.01, min(0.01, tn - t)); t = max(0.02, min(POLE_END - 0.05, t)); c = h0 + d * t
    cands = []
    for sg in (1, -1):
        B = (N @ dl).rotation_difference(u * sg).to_matrix() @ N
        for i in range(36):
            R = Matrix.Rotation(math.radians(i * 10), 3, u) @ B
            T = c - R @ Vector(loc)
            ang = (N.inverted() @ R).to_quaternion().angle
            pen = 0.0
            if kind == "rim":                            # the hand stays on the driver's side of the rim
                cw, nw, *_ = rim_frame_arm(rig, obj)
                pen = max(0.0, -(T - c).dot(nw)) * 20
            if (T - sh).length > arm_len(rig, s): pen += 5
            cands.append((ang + pen, R, T))
    cands.sort(key=lambda x: x[0]); out = []
    for _, R, T in cands:
        if any((R.to_quaternion().rotation_difference(o.to_quaternion())).angle < math.radians(15) for o in out): continue
        M = R.to_4x4(); M.translation = T; out.append(M)
        if len(out) == K: break
    return out
K = 4
EASE = 12
PREV = {}
PREV_ALL = {}
def rim_frame_arm(rig, obj):
    c, n, R, tr = RIM[obj.name]; Mi = rig.matrix_world.inverted(); M = obj.matrix_world
    cw = Mi @ (M @ c); nw = (Mi.to_3x3() @ (M.to_3x3() @ n)).normalized()
    if nw.dot(rig.pose.bones["head"].head - cw) < 0: nw = -nw
    return cw, nw

# 3b. painter reach: where a held pole is beyond the arms, tilt the roller about its sleeve (which stays on the
# ground) until both grip points are within reach; the tilt is smoothed over +-8 frames and keyed every frame
SLEEVE_Y = 1.45; REACH = 0.86; TILT_MAX = 25
def roller_reach(rn, on):
    rig = O[rn]; obj = O[on]; PB = rig.pose.bones; Mw = rig.matrix_world
    DQ = {}
    for f in range(F0, F1 + 1):
        hands = [s for s in "LR" if any(r0 <= f <= r1 for r0, r1 in RUNS.get((rn, s), []))]
        if not hands: continue
        sc.frame_set(f); M = obj.matrix_world.copy(); S = M @ Vector((0, SLEEVE_Y, 0)); q = Quaternion()
        for _ in range(6):
            R = q.to_matrix().to_4x4(); Mn = Matrix.Translation(S) @ R @ Matrix.Translation(-S) @ M
            d = (Mn.to_3x3() @ Vector((0, 1, 0))).normalized(); h = Mn.translation; worst = None
            for s in hands:
                tgt = Mw @ PB["IK_hand." + s].matrix.translation; sh = Mw @ PB["upperarm01." + s].head
                L = arm_len(rig, s) * REACH * Mw.to_scale().x
                t = max(0.0, min(POLE_END, (tgt - h).dot(d))); G = h + d * t
                if t > SLEEVE_Y - 0.4: continue          # too close to the pivot to help
                m = (G - sh).length - L
                if m > 0.002 and (worst is None or m > worst[0]): worst = (m, G, sh)
            if worst is None: break
            m, G, sh = worst; Gt = G - (G - sh).normalized() * m
            q = (G - S).rotation_difference(Gt - S) @ q
            if q.angle > math.radians(TILT_MAX): q = Quaternion(q.axis, math.radians(TILT_MAX)); break
        if q.angle > 1e-4: DQ[f] = q
    if not DQ: return 0, 0.0
    a, b = max(F0, min(DQ) - 10), min(F1, max(DQ) + 10); ident = Quaternion()
    raw = {f: DQ.get(f, ident) for f in range(a, b + 1)}; mx = 0.0
    ORIG = {}
    for f in range(a, b + 1):                            # original transforms first: keying changes nearby frames
        sc.frame_set(f); ORIG[f] = obj.matrix_world.copy()
    for f in range(a, b + 1):
        acc = Vector((0, 0, 0, 0))
        for g in range(f - 8, f + 9):
            qq = raw.get(g, ident); v = Vector(qq)
            if v.dot(Vector(ident)) < 0: v = -v
            acc += v * (9 - abs(g - f))
        raw_s = Quaternion(tuple(acc / acc.length)); mx = max(mx, math.degrees(raw_s.angle))
        M = ORIG[f]; S = M @ Vector((0, SLEEVE_Y, 0))
        Mn = Matrix.Translation(S) @ raw_s.to_matrix().to_4x4() @ Matrix.Translation(-S) @ M
        loc, rot, _ = Mn.decompose(); obj.location = loc; obj.rotation_quaternion = rot
        obj.keyframe_insert("location", frame=f); obj.keyframe_insert("rotation_quaternion", frame=f)
    return len(DQ), mx

# 3c. two-handed painting: while the left hand holds, the roller is aimed from its sleeve (on the ground, where the
# paint goes) at the right wrist, axle level; the left hand grips LEFT_GAP further down the pole (see place())
LEFT_GAP = 0.35; TOP_GRIP = 1.39       # sleeve -> right fist: the right hand holds the pole's top end
def roller_aim(rn, on):
    rig = O[rn]; obj = O[on]; Mw = rig.matrix_world; PB = rig.pose.bones
    runsL = RUNS.get((rn, "L"), [])
    if not runsL: return 0
    def wgt(f):
        dmin = min((0 if r0 <= f <= r1 else min(abs(f - r0), abs(f - r1))) for r0, r1 in runsL)
        w = max(0.0, 1 - dmin / (EASE + 1)); return w * w * (3 - 2 * w)
    fr = [f for f in range(F0, F1 + 1) if wgt(f) > 0]
    ORIG = {}
    for f in fr:
        sc.frame_set(f)
        P = PB["IK_hand.R"].matrix.translation; sh = PB["upperarm01.R"].head; L = arm_len(rig, "R") * 0.9
        if (P - sh).length > L: P = sh + (P - sh).normalized() * L      # aim at a point the arm can reach
        ORIG[f] = (obj.matrix_world.copy(), Mw @ P)
    up = Vector((0, 0, 1))
    for f in fr:
        M, P = ORIG[f]; S = M @ Vector((0, SLEEVE_Y, 0)); o_off = M.inverted() @ S   # local sleeve point
        dv = S - P; hz = Vector((dv.x, dv.y, 0)); dz = dv.z    # sleeve slides on the ground so that the pole
        if hz.length > 1e-6 and abs(dz) < TOP_GRIP:             # from it reaches exactly the right hand's top grip
            S = Vector((P.x, P.y, S.z)) + hz.normalized() * math.sqrt(TOP_GRIP ** 2 - dz ** 2)
        d = (S - P).normalized()
        x0 = M.to_3x3().col[0].normalized(); x = d.cross(up)
        if x.length < 1e-6: x = x0
        x.normalize()
        if x.dot(x0) < 0: x = -x
        z = x.cross(d).normalized()
        R = Matrix((x, d, z)).transposed()
        Ma = R.to_4x4(); Ma.translation = S - R @ Vector((0, SLEEVE_Y, 0))
        w = wgt(f); lo, ro, _ = M.decompose(); la, ra, _ = Ma.decompose()
        obj.location = lo.lerp(la, w); obj.rotation_quaternion = ro.slerp(ra, w)
        obj.keyframe_insert("location", frame=f); obj.keyframe_insert("rotation_quaternion", frame=f)
    return len(fr)

def main():
    # speed: mesh modifiers (subdiv, armature skinning) are not needed to solve bones; restored before saving
    MODS = [(m, m.show_viewport) for o in bpy.data.objects if o.type == 'MESH' for m in o.modifiers]
    for m, _ in MODS: m.show_viewport = False
    RANGE, HELD, GROUND = {}, {}, {}
    for rn, kind, on in JOBS:
        add_hand_limits(O[rn])
        f0, f1 = ik_range(O[rn]); f0 = max(f0, F0); f1 = min(f1, F1)
        RANGE[rn] = (F0, F1) if kind == "pole" or rn in FULL_GRIP else (f0, f1)
    for f in range(F0, F1 + 1):                          # one pass over the film for every hand
        sc.frame_set(f)
        for rn, kind, on in JOBS:
            if RANGE[rn][0] <= f <= RANGE[rn][1]:
                for s in "LR":
                    if holds(O[rn], kind, O[on], s): HELD.setdefault((rn, s), []).append(f)
                if kind == "pole" and (O[on].matrix_world @ Vector((0, SLEEVE_Y, 0))).z < 0.3: GROUND.setdefault(rn, set()).add(f)
    for rn, kind, on in JOBS:
        rig = O[rn]; obj = O[on]
        for s in "RL":                                  # right first: the left-hand pole runs copy it
            fr = HELD.get((rn, s), [])
            runs = []
            gap = 61 if kind == "pole" else 21
            for f in fr:                                  # gaps up to 60 (pole) / 20 frames are filled, runs under 10 dropped
                if runs and f <= runs[-1][1] + gap: runs[-1][1] = f
                else: runs.append([f, f])
            runs = [r for r in runs if r[1] - r[0] >= 9]
            if kind == "pole" and s == "L":               # painting: both hands on the pole whenever the right
                runs = []                                 # hand holds it and the roller is on the ground
                for r0, r1 in RUNS.get((rn, "R"), []):
                    for f in range(r0, r1 + 1):
                        if f in GROUND.get(rn, ()):
                            if runs and f == runs[-1][1] + 1: runs[-1][1] = f
                            else: runs.append([f, f])
                runs = [r for r in runs if r[1] - r[0] >= 9]
            RUNS[(rn, s)] = runs
            if not runs: continue
            sc.frame_set(runs[0][0])
            FIST[(rn, s)] = solve_fist(rig, s, tube_r(kind, obj) + FINGER_GAP, RIM_EXTRA if kind == "rim" else None)
            print("TUBE", rn, s, "runs", runs[:6], "fist contact", FIST[(rn, s)][3], flush=True)
        if rn == "Driver" and (rn, "L") in FIST and (rn, "R") in FIST:
            print("TUBE", rn, "reach worst residual mm", round(reach(rn, kind, on) * 1000, 1), flush=True)
    for rn, kind, on in JOBS:
        if kind == "pole":
            n = roller_aim(rn, on); print("TUBE", rn, on, "aimed frames", n, flush=True)
    # original IK targets just outside each held run, to ease in/out instead of snapping (read before any keying)
    EDGE = {}
    for (rn, s), runs in RUNS.items():
        for r0, r1 in runs:
            for f in list(range(r0 - EASE, r0)) + list(range(r1 + 1, r1 + EASE + 1)):
                if F0 <= f <= F1 and not any(a <= f <= b for a, b in runs): EDGE.setdefault((rn, s, r0, r1), {})[f] = None
    for f in sorted({f for d in EDGE.values() for f in d}):
        sc.frame_set(f)
        for (rn, s, r0, r1), d in EDGE.items():
            if f in d: d[f] = O[rn].pose.bones["IK_hand." + s].matrix.copy()
    # per frame: all hands of all rigs together (one depsgraph pass per iteration)
    worst = {}
    for f in range(F0, F1 + 1):
        sc.frame_set(f)
        todo = []
        for rn, kind, on in JOBS:
            rig = O[rn]
            for s in "LR":
                if any(r0 <= f <= r1 for r0, r1 in RUNS.get((rn, s), [])):
                    W0 = rig.pose.bones["wrist." + s].matrix.copy()
                    todo.append((rig, s, place(rig, s, kind, O[on], W0)))
        if not todo: continue
        best = [None] * len(todo)
        def err(rig, s, Wd):
            Wm = rig.pose.bones["wrist." + s].matrix
            return math.degrees(Wm.to_quaternion().rotation_difference(Wd.to_quaternion()).angle) + (Wm.translation - Wd.translation).length * 1000
        for k in range(K):
            for rig, s, C in todo: rig.pose.bones["IK_hand." + s].matrix = C[min(k, len(C) - 1)]
            bpy.context.view_layer.update()
            for i, (rig, s, C) in enumerate(todo):
                Wd = C[min(k, len(C) - 1)]; e = err(rig, s, Wd)
                pv = PREV.get((rig.name, s))
                if pv is not None and pv[0] == f - 1:     # no roll flips between frames
                    e += 0.5 * math.degrees(pv[1].to_quaternion().rotation_difference(Wd.to_quaternion()).angle)
                if best[i] is None or e < best[i][0] - 0.5: best[i] = (e, Wd)
        todo = [(rig, s, best[i][1]) for i, (rig, s, C) in enumerate(todo)]
        for rig, s, Wd in todo: rig.pose.bones["IK_hand." + s].matrix = Wd; PREV[(rig.name, s)] = (f, Wd); PREV_ALL.setdefault((rig.name, s), {})[f] = Wd.copy()
        bpy.context.view_layer.update()
        for rig, s, Wd in todo:
            pi = rig.pose.bones["IK_hand." + s]; Wm = rig.pose.bones["wrist." + s].matrix
            e_mm = (Wm.translation - Wd.translation).length * 1000
            e_deg = math.degrees(Wm.to_quaternion().rotation_difference(Wd.to_quaternion()).angle)
            k = (rig.name, s); worst[k] = max(worst.get(k, (0, 0, 0)), (round(e_mm, 1), round(e_deg, 1), f))
            pi.keyframe_insert("location", frame=f, group=pi.name); pi.keyframe_insert("rotation_quaternion", frame=f, group=pi.name)
        if f % 100 == 0: print("TUBE f", f, len(todo), flush=True)
    for k, v in worst.items(): print("TUBE residual", k, "worst (mm, deg, frame)", v)
    for (rn, s, r0, r1), d in EDGE.items():               # ease: solved grip at the run edge -> original target
        pi = O[rn].pose.bones["IK_hand." + s]
        for f, Mo in d.items():
            edge = r0 if f < r0 else r1
            if (rn, s) not in PREV_ALL or edge not in PREV_ALL[(rn, s)]: continue
            Ms = PREV_ALL[(rn, s)][edge]; w = abs(f - edge) / (EASE + 1); w = w * w * (3 - 2 * w)
            loc = Ms.translation.lerp(Mo.translation, w); rot = Ms.to_quaternion().slerp(Mo.to_quaternion(), w)
            M = rot.to_matrix().to_4x4(); M.translation = loc; pi.matrix = M
            pi.keyframe_insert("location", frame=f, group=pi.name); pi.keyframe_insert("rotation_quaternion", frame=f, group=pi.name)
    # fingers: solved fist over every held run
    for (rn, s), runs in RUNS.items():
        if (rn, s) not in FIST: continue
        rig = O[rn]; rot = FIST[(rn, s)][0]
        for r0, r1 in runs:
            clear_finger_keys(rig, s, r0, r1); key_fingers(rig, s, rot, r0); key_fingers(rig, s, rot, r1)
    for rn, _, _ in JOBS:
        for fc in fcurves(O[rn]):
            if "IK_hand" in fc.data_path:
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    for m, v in MODS: m.show_viewport = v
main()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
