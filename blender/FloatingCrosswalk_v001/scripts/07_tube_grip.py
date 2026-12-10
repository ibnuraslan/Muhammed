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
SKIN = 0.012             # palm bone plane -> palm skin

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
def solve_fist(rig, s, radius):
    """finger rotations + the cylinder axis (point, direction) in the wrist bone's space"""
    H = _Hand(rig, s); wr, d, n, acr = H.frame()
    PB = rig.pose.bones; BN = rig.data.bones
    palm = wr.lerp(H.fk({})[_b(3, 1, s)][0], 0.6)
    p0 = palm + n * (SKIN + radius); ax = acr.normalized()
    def dist(q):                 # distance from armature-space point to the cylinder surface
        v = q - p0; return (v - ax * v.dot(ax)).length - radius
    open_ = _pose_rots(rig, s, "shield"); closed = _pose_rots(rig, s, "power_fist")
    rot = dict(_pose_rots(rig, s, "relaxed")); rot.update(open_)
    def touching(bones, R):
        F = H.fk(R)
        return any(dist(F[bn][0].lerp(F[bn][1], u)) < FINGER_R for bn in bones for u in (0.35, 0.7, 1.0))
    rep = {}
    for k in FING + (1,):
        chain = [_b(k, j, s) for j in (1, 2, 3)]; probe = chain[1:] if k == 1 else chain; hit = None
        for i in range(41):
            u = i / 40.0; trial = dict(rot)
            for bn in chain: trial[bn] = open_[bn].slerp(closed[bn], u)
            if touching(probe, trial): hit = u; break
            rot = trial
        rep[k] = hit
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
    w = rig.matrix_world @ rig.pose.bones["wrist." + s].matrix.translation
    if kind == "rim": return True
    M = obj.matrix_world; d = (M.to_3x3() @ Vector((0, 1, 0))).normalized(); t = (w - M.translation).dot(d)
    return -0.05 < t < POLE_END and ((w - M.translation) - d * t).length < 0.10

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
                pi = rig.pose.bones["IK_hand." + sd]; Wd = place(rig, sd, kind, O[on], W0[sd])
                pi.matrix = Wd @ W0[sd].inverted() @ pi.matrix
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
def place(rig, s, kind, obj, W0):
    """IK_hand matrix (armature space) that lays this hand's fist axis on the tube, from wrist matrix W0"""
    _, loc, dl, _ = FIST[(rig.name, s)]; Mw = rig.matrix_world; Mi = Mw.inverted()
    h = W0 @ loc; a = (W0.to_3x3() @ dl).normalized()
    c, u = tube_at(kind, obj, Mw @ h); c = Mi @ c; u = (Mi.to_3x3() @ u).normalized()
    if a.dot(u) < 0: u = -u
    Q = a.rotation_difference(u).to_matrix().to_4x4()
    Wd = Matrix.Translation(h) @ Q @ Matrix.Translation(-h) @ W0
    hd = Wd @ loc; Wd.translation += c - hd
    return Wd

def main():
    for rn, kind, on in JOBS:
        rig = O[rn]; obj = O[on]; add_hand_limits(rig)
        f0, f1 = ik_range(rig); f0 = max(f0, F0); f1 = min(f1, F1)
        if kind == "pole": f0, f1 = F0, F1
        for s in "LR":
            fr = []
            for f in range(f0, f1 + 1):
                sc.frame_set(f)
                if holds(rig, kind, obj, s): fr.append(f)
            runs = []
            for f in fr:
                if runs and f == runs[-1][1] + 1: runs[-1][1] = f
                else: runs.append([f, f])
            RUNS[(rn, s)] = runs
            if not runs: continue
            sc.frame_set(runs[0][0])
            FIST[(rn, s)] = solve_fist(rig, s, tube_r(kind, obj) + 0.001)
            print("TUBE", rn, s, "runs", runs[:6], "fist contact", FIST[(rn, s)][3], flush=True)
        if rn == "Driver" and (rn, "L") in FIST and (rn, "R") in FIST:
            print("TUBE", rn, "reach worst residual mm", round(reach(rn, kind, on) * 1000, 1), flush=True)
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
        for it in range(3):
            for rig, s, Wd in todo:
                pi = rig.pose.bones["IK_hand." + s]; Wm = rig.pose.bones["wrist." + s].matrix
                pi.matrix = Wd @ Wm.inverted() @ pi.matrix
            bpy.context.view_layer.update()
        for rig, s, Wd in todo:
            pi = rig.pose.bones["IK_hand." + s]; Wm = rig.pose.bones["wrist." + s].matrix
            e_mm = (Wm.translation - Wd.translation).length * 1000
            e_deg = math.degrees(Wm.to_quaternion().rotation_difference(Wd.to_quaternion()).angle)
            k = (rig.name, s); worst[k] = max(worst.get(k, (0, 0, 0)), (round(e_mm, 1), round(e_deg, 1), f))
            pi.keyframe_insert("location", frame=f, group=pi.name); pi.keyframe_insert("rotation_quaternion", frame=f, group=pi.name)
        if f % 100 == 0: print("TUBE f", f, len(todo), flush=True)
    for k, v in worst.items(): print("TUBE residual", k, "worst (mm, deg, frame)", v)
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
main()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
