"""C24 animation: beats from TIMING.md (2.5 words/s + 0.5 s per sentence break), 60 fps, frame = round(t*60)+1."""
import bpy, math
from mathutils import Vector, Matrix, Euler

R = math.radians
FPS = 60
# Client VO (blender/briefs/batch3/vo/C24_VO.mp3) is the source of truth. The beats below were authored on the
# script timeline (2.5 words/s); TMAP maps script seconds -> VO seconds at every sentence start (VO word timestamps).
TMAP = [(0.0, 0.0), (5.8, 4.36), (7.3, 5.86), (11.0, 8.76), (13.5, 11.06), (23.2, 18.22), (26.1, 20.16), (33.0, 26.40),
        (35.9, 28.70), (43.6, 34.66), (47.7, 38.64), (49.0, 40.35), (53.4, 43.34), (55.5, 45.40), (60.0, 49.16),
        (66.5, 54.06), (68.0, 55.60)]
def vo_time(t):
    for (a0, b0), (a1, b1) in zip(TMAP, TMAP[1:]):
        if t <= a1:
            return b0 + (b1 - b0) * (t - a0) / (a1 - a0)
    a0, b0 = TMAP[-1]; return b0 + (t - a0)
def slope_at_frame(f):
    tn = (f - 1) / FPS
    for (a0, b0), (a1, b1) in zip(TMAP, TMAP[1:]):
        if tn <= b1:
            return (b1 - b0) / (a1 - a0)
    return 1.0
def F(t): return int(round(vo_time(t) * FPS)) + 1

FK_BONES = ["pelvis", "spine", "chest", "neck", "head"] + [f"{b}.{s}" for s in "LR" for b in ("clav", "upperarm", "forearm", "hand", "thigh", "shin", "foot", "toe")]


# ------------------------------------------------------------------ generic helpers
def key_pose(rig, f, pose):
    """pose: {bone: (x,y,z) degrees}; every FK bone is keyed (missing -> 0) so poses are absolute."""
    for b in FK_BONES:
        pb = rig.pose.bones[b]
        v = pose.get(b, (0, 0, 0))
        pb.rotation_euler = (R(v[0]), R(v[1]), R(v[2]))
        pb.keyframe_insert("rotation_euler", frame=f)
    if "pelvis_loc" in pose:
        pass


def key_obj(o, f, loc=None, rot=None, scale=None):
    if loc is not None:
        o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None:
        o.rotation_euler = [R(x) for x in rot]; o.keyframe_insert("rotation_euler", frame=f)
    if scale is not None:
        o.scale = scale if hasattr(scale, "__len__") else (scale,) * 3; o.keyframe_insert("scale", frame=f)


def key_infl(rig, f, bone, cname, val):
    c = rig.pose.bones[bone].constraints[cname]; c.influence = val; c.keyframe_insert("influence", frame=f)


def key_vis(o, f, show):
    o.hide_render = not show; o.hide_viewport = not show
    o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)


def key_node(mat, node, f, val):
    n = mat.node_tree.nodes[node]; n.outputs[0].default_value = val
    n.outputs[0].keyframe_insert("default_value", frame=f)


def set_interp(obj_or_data, kind='BEZIER', only_constant_paths=()):
    ad = obj_or_data.animation_data
    if not ad or not ad.action: return
    for fc in fcurves_of(ad.action):
        const = any(p in fc.data_path for p in only_constant_paths)
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT' if const else kind
            if not const:
                kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'


def fcurves_of(action):
    if hasattr(action, "fcurves") and action.fcurves is not None:
        try:
            return list(action.fcurves)
        except Exception:
            pass
    out = []
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags:
                out.extend(cb.fcurves)
    return out


def empty(name, loc=(0, 0, 0), parent=None, size=0.05):
    e = bpy.data.objects.new(name, None); e.empty_display_size = size
    bpy.context.scene.collection.objects.link(e); e.location = loc
    if parent: e.parent = parent
    return e


def ik_to_empties(rig, tag):
    """Re-target the rig's IK constraints to world-space empties. Returns dict of empties."""
    E = {}
    for s in "LR":
        sx = 1 if s == "L" else -1
        ft = empty(f"{tag}_foot_{s}"); kp = empty(f"{tag}_knee_{s}", (0.12 * sx, -0.7, 0.5), parent=rig)
        ht = empty(f"{tag}_hand_{s}"); ep = empty(f"{tag}_elbow_{s}", (0.45 * sx, 0.35, 1.0), parent=rig)
        pb = rig.pose.bones
        c = pb["shin." + s].constraints["IK"]; c.target = ft; c.subtarget = ""; c.pole_target = kp; c.pole_subtarget = ""
        c = pb["forearm." + s].constraints["IK"]; c.target = ht; c.subtarget = ""; c.pole_target = ep; c.pole_subtarget = ""
        pb["foot." + s].constraints["FootRot"].influence = 0
        pb["hand." + s].constraints["HandRot"].influence = 0
        E["foot_" + s], E["knee_" + s], E["hand_" + s], E["elbow_" + s] = ft, kp, ht, ep
    return E


def world_of(rig, bone, head=True):
    pb = rig.pose.bones[bone]
    return rig.matrix_world @ (pb.head if head else pb.tail)


def rest_world(rig, bone, loc, yaw, head=True):
    """World position of a bone's rest head when the rig sits at loc with yaw (deg)."""
    b = rig.data.bones[bone]
    p = b.head_local if head else b.tail_local
    return Vector(loc) + Matrix.Rotation(R(yaw), 3, 'Z') @ p


def pivot_keys(rig, f0, f1, loc0, rot0, loc1, rot1, n=6):
    """Rotate the whole rig between two root transforms while the hip joint travels in a straight line
    (people lie down / sit up around their hips, not around their feet)."""
    hip_local = rig.data.bones["pelvis"].head_local.copy()
    def hip_of(loc, rot):
        return Vector(loc) + Euler([R(x) for x in rot]).to_matrix() @ hip_local
    h0, h1 = hip_of(loc0, rot0), hip_of(loc1, rot1)
    for k in range(n + 1):
        u = k / n; u = u * u * (3 - 2 * u)
        rot = [a + (b - a) * u for a, b in zip(rot0, rot1)]
        hip = h0.lerp(h1, u)
        loc = hip - Euler([R(x) for x in rot]).to_matrix() @ hip_local
        f = int(round(f0 + (f1 - f0) * k / n))
        key_obj(rig, f, loc=loc, rot=rot)


# ------------------------------------------------------------------ poses (degrees). X+ = flex forward; upperarm.L Z+ = out, .R Z- = out
def P(**kw):
    d = {}
    for k, v in kw.items():
        d[k.replace("_L", ".L").replace("_R", ".R")] = v
    return d

RELAX = P(upperarm_L=(0, 0, 0), upperarm_R=(0, 0, 0), forearm_L=(14, 0, 0), forearm_R=(14, 0, 0))

def merge(*ds):
    o = {}
    for d in ds: o.update(d)
    return o


# ------------------------------------------------------------------ walk generator
def walk(rig, E, f0, pts, step=0.62, frames_per_step=17, yaw_fn=None, lift=0.09, arm_swing=14, crouch=0.025, base_pose=None,
         keep_arms=False, start_feet=None, start_yaw=None):
    """Foot-locked walk along polyline pts (x,y) starting at frame f0. Rig object follows the path; feet are IK-planted.
    Returns (end_frame, end_pos, end_yaw)."""
    base_pose = base_pose or RELAX
    # steps follow the VO retime, but never faster than a brisk real walk
    frames_per_step = max(14, int(round(frames_per_step * slope_at_frame(f0))))
    P0 = [Vector((p[0], p[1], 0)) for p in pts]
    segs = [(P0[i], P0[i + 1]) for i in range(len(P0) - 1)]
    total = sum((b - a).length for a, b in segs)
    n = max(2, int(math.ceil(total / step)))
    st = total / n
    def at(d):
        for a, b in segs:
            L = (b - a).length
            if d <= L + 1e-6:
                return a + (b - a) * (d / L if L else 0), (b - a).normalized()
            d -= L
        a, b = segs[-1]; return b, (b - a).normalized()
    def yaw_of(dirv): return math.degrees(math.atan2(dirv.x, -dirv.y))  # rest faces -Y
    sides = ["L", "R"]
    foot_off = {"L": 0.11, "R": -0.11}
    # initial planted feet
    def unwrap(y, prev): return prev + ((y - prev + 180) % 360 - 180)
    p, d = at(0); y0 = yaw_of(d)
    if start_yaw is not None: y0 = unwrap(y0, start_yaw)
    prev = start_yaw if start_yaw is not None else y0
    planted = {}
    for s in "LR":
        rot = Matrix.Rotation(R(y0), 3, 'Z')
        planted[s] = Vector(start_feet[s]) if start_feet else p + rot @ Vector((foot_off[s], 0.04, 0.095))
        key_obj(E["foot_" + s], f0, loc=planted[s])
    key_obj(rig, f0, loc=(p.x, p.y, -crouch * 0.5), rot=(0, 0, start_yaw if start_yaw is not None else y0))
    f = f0
    for i in range(1, n + 1):
        s = sides[(i - 1) % 2]
        dist = i * st
        p1, d1 = at(min(dist + st * 0.5, total)) if i < n else at(total)
        pc, dc = at(dist)
        yaw = unwrap(yaw_of(dc), prev); prev = yaw
        rot = Matrix.Rotation(R(yaw), 3, 'Z')
        # swing foot s to its next plant (half a step ahead of the body at the end of this step)
        land = at(min(dist + st * 0.0, total))[0] + rot @ Vector((foot_off[s], 0.04 - 0.0, 0.095))
        if i == n:
            land = pc + rot @ Vector((foot_off[s], 0.04, 0.095))
        mid = (planted[s] + land) / 2 + Vector((0, 0, lift))
        fs = f + frames_per_step
        key_obj(E["foot_" + s], f, loc=planted[s])
        key_obj(E["foot_" + s], f + frames_per_step // 2, loc=mid)
        key_obj(E["foot_" + s], fs, loc=land)
        planted[s] = land
        o = sides[i % 2]
        key_obj(E["foot_" + o], fs, loc=planted[o])
        # body: moves continuously, bob down at contact, up at passing
        bm = at(dist - st * 0.5)[0]
        key_obj(rig, f + frames_per_step // 2, loc=(bm.x, bm.y, -crouch * 0.3), rot=(0, 0, yaw))
        key_obj(rig, fs, loc=(pc.x, pc.y, -crouch), rot=(0, 0, yaw))
        # arms swing opposite to the swinging leg; slight torso counter-twist
        sw = arm_swing if s == "L" else -arm_swing
        pose = merge(base_pose, {})
        if not keep_arms:
            pose["upperarm.L"] = (base_pose.get("upperarm.L", (0, 0, -6))[0] - sw, 0, base_pose.get("upperarm.L", (0, 0, -6))[2])
            pose["upperarm.R"] = (base_pose.get("upperarm.R", (0, 0, 6))[0] + sw, 0, base_pose.get("upperarm.R", (0, 0, 6))[2])
        pose["spine"] = (4, -sw * 0.15, 0)
        key_pose(rig, f + frames_per_step // 2, pose)
        f = fs
    pose = dict(base_pose); key_pose(rig, f, pose)
    return f, pc, yaw


# ------------------------------------------------------------------ main
def animate(sc, A):
    leo, benny, judge = A["leo"], A["benny"], A["judge"]
    cam, tgt = A["cam"], A["tgt"]
    cell = A["cell"]; cards = A["cards"]; gavel = A["gavel"]
    EL = ik_to_empties(leo, "leo"); EB = ik_to_empties(benny, "benny"); EJ = ik_to_empties(judge, "judge")
    for r in (leo, benny, judge):
        r.rotation_mode = 'XYZ'

    # ================= JUDGE (courtroom, whole film there; only seen 0-11 s)
    JP = (0.0, 3.22, 0.24)
    key_obj(judge, 1, loc=JP, rot=(0, 0, 0))
    for s in "LR":
        key_obj(EJ["foot_" + s], 1, loc=rest_world(judge, "foot." + s, JP, 0))
        key_infl(judge, 1, "shin." + s, "IK", 1.0)
    # gavel in the right hand (Child Of hand.R); right arm IK drives the strike
    jp_lean = P(spine=(10, 0, 0), chest=(6, 0, 0), head=(-12, 0, 0), upperarm_L=(10, 0, -4), forearm_L=(70, 0, 0))
    key_infl(judge, 1, "forearm.R", "IK", 1.0)
    hR = EJ["hand_R"]
    up = Vector((-0.52, 2.92, 1.46)); down = Vector((-0.31, 2.97, 1.33)); rest = Vector((-0.36, 2.98, 1.30))
    key_obj(hR, 1, loc=up); key_obj(hR, F(0.32), loc=up + Vector((0, 0.02, 0.04)))
    key_obj(hR, F(0.40), loc=down); key_obj(hR, F(0.55), loc=down + Vector((0, 0, 0.03)))
    key_obj(hR, F(1.2), loc=rest)
    # "one condition" tap at 5.8 s
    key_obj(hR, F(5.4), loc=rest); key_obj(hR, F(5.65), loc=up - Vector((0, 0, 0.06))); key_obj(hR, F(5.8), loc=down); key_obj(hR, F(6.2), loc=rest)
    EJ["elbow_R"].location = (-0.5, 0.4, 1.0)
    key_pose(judge, 1, jp_lean)
    key_pose(judge, F(5.2), merge(jp_lean, P(spine=(10, 0, 0), head=(-12, -4, 0))))
    key_pose(judge, F(5.9), merge(jp_lean, P(spine=(18, 0, 0), chest=(8, 0, 0), head=(-18, 0, 0))))
    key_pose(judge, F(7.5), merge(jp_lean, P(spine=(12, 0, 0), head=(-14, 6, 0))))
    key_pose(judge, F(10.5), merge(jp_lean, P(spine=(10, 0, 0), head=(-10, -3, 0))))
    # bind gavel to the hand at frame 1
    sc.frame_set(1); bpy.context.view_layer.update()
    co = gavel.constraints.new('CHILD_OF'); co.target = judge; co.subtarget = "hand.R"
    hm = judge.matrix_world @ judge.pose.bones["hand.R"].matrix
    # gavel in the fist: grip 7 cm down the hand; head axis along the hand (strikes with the swing), handle across the palm
    import os
    gx = [float(x) for x in os.environ.get("GAVEL", "0,0.07,0.0,90,0,0").split(",")]
    local = Matrix.Translation(Vector(gx[:3])) @ Euler((R(gx[3]), R(gx[4]), R(gx[5]))).to_matrix().to_4x4()
    co.inverse_matrix = Matrix.Identity(4)
    gavel.matrix_basis = local

    # ================= LEO
    # courtroom: stands at the dock rail, hands resting on the rail
    LC = (0.0, -0.62, 0.0)
    key_obj(leo, 1, loc=LC, rot=(0, 0, 180))
    for s in "LR":
        key_obj(EL["foot_" + s], 1, loc=rest_world(leo, "foot." + s, LC, 180))
        key_infl(leo, 1, "shin." + s, "IK", 1.0)
        key_infl(leo, 1, "forearm." + s, "IK", 1.0)
    key_obj(EL["hand_L"], 1, loc=(-0.27, -0.28, 1.0)); key_obj(EL["hand_R"], 1, loc=(0.27, -0.28, 1.0))
    EL["elbow_L"].location = (0.5, 0.5, 1.0); EL["elbow_R"].location = (-0.5, 0.5, 1.0)
    court_pose = P(spine=(3, 0, 0), head=(-4, 0, 0))
    key_pose(leo, 1, court_pose)
    key_pose(leo, F(0.40), court_pose)
    key_pose(leo, F(0.55), merge(court_pose, P(spine=(-4, 0, 0), chest=(-3, 0, 0), head=(-8, 0, 0))))  # jolt at the slam
    key_pose(leo, F(1.1), merge(court_pose, P(head=(-6, 4, 0))))
    key_pose(leo, F(3.0), merge(court_pose, P(head=(-5, -3, 0))))
    key_pose(leo, F(6.5), merge(court_pose, P(spine=(5, 0, 0), head=(-2, 3, 0))))
    key_pose(leo, F(10.5), merge(court_pose, P(spine=(5, 0, 0), head=(-6, 0, 0))))
    # teleport to the cell while the camera is in the void (10.95 s), seated on the bunk edge facing the camera side (-X)
    seat_loc = Vector((14.60, -0.55, -0.345)); seat_yaw = -100
    SIT = P(pelvis=(0, 0, 0), spine=(10, 0, 0), chest=(4, 0, 0), head=(-14, 0, 0),
            thigh_L=(82, 0, -4), thigh_R=(82, 0, 4), shin_L=(-84, 0, 0), shin_R=(-84, 0, 0),
            foot_L=(4, 0, 0), foot_R=(4, 0, 0),
            upperarm_L=(-12, 0, 4), upperarm_R=(-12, 0, -4), forearm_L=(18, 0, 0), forearm_R=(18, 0, 0))
    f_tp = F(10.95)
    key_obj(leo, f_tp - 1, loc=LC, rot=(0, 0, 180)); key_obj(leo, f_tp, loc=seat_loc, rot=(0, 0, seat_yaw))
    for s in "LR":
        key_infl(leo, f_tp - 1, "shin." + s, "IK", 1.0); key_infl(leo, f_tp, "shin." + s, "IK", 0.0)
        key_infl(leo, f_tp - 1, "forearm." + s, "IK", 1.0); key_infl(leo, f_tp, "forearm." + s, "IK", 0.0)
    key_pose(leo, f_tp - 1, merge(court_pose, P(spine=(5, 0, 0), head=(-6, 0, 0))))
    key_pose(leo, f_tp, SIT)
    # thinking: head down, then lifts toward the calendar (up and to his right = toward the back wall)
    LOOK = merge(SIT, P(head=(-22, -24, 0), neck=(-6, -8, 0), chest=(2, -6, 0)))
    key_pose(leo, F(12.2), merge(SIT, P(head=(6, 0, 0), spine=(14, 0, 0))))
    key_pose(leo, F(13.2), LOOK)
    key_pose(leo, F(15.5), merge(LOOK, P(head=(-24, -28, 0))))
    key_pose(leo, F(17.4), merge(LOOK, P(head=(-26, -34, 4))))
    key_pose(leo, F(19.6), merge(LOOK, P(head=(-22, -30, 0), spine=(16, 0, 0))))
    # stand up 20.0-21.0
    stand_loc = Vector((14.18, -0.48, -0.012)); stand_yaw = -100
    key_obj(leo, F(20.0), loc=seat_loc, rot=(0, 0, seat_yaw))
    key_obj(leo, F(20.45), loc=seat_loc + Vector((-0.12, 0.0, 0.10)), rot=(0, 0, seat_yaw))
    key_obj(leo, F(21.0), loc=stand_loc, rot=(0, 0, stand_yaw))
    key_pose(leo, F(20.0), merge(SIT, P(spine=(24, 0, 0), chest=(8, 0, 0), head=(-20, -20, 0))))
    key_pose(leo, F(20.45), merge(SIT, P(spine=(30, 0, 0), thigh_L=(70, 0, -3), thigh_R=(70, 0, 3), shin_L=(-70, 0, 0), shin_R=(-70, 0, 0),
                                        upperarm_L=(14, 0, 12), upperarm_R=(14, 0, -12), forearm_L=(30, 0, 0), forearm_R=(30, 0, 0), head=(-24, -14, 0))))
    STAND_LOOK = merge(RELAX, P(head=(-24, 0, 0), neck=(-6, 0, 0), spine=(-2, 0, 0)))
    key_pose(leo, F(21.0), merge(STAND_LOOK, P(head=(-20, -30, 0))))
    for s in "LR":
        key_infl(leo, F(20.4), "shin." + s, "IK", 0.0); key_infl(leo, F(20.75), "shin." + s, "IK", 1.0)
        key_obj(EL["foot_" + s], F(20.4), loc=rest_world(leo, "foot." + s, stand_loc, stand_yaw))
    # walks to the back-right corner to face the calendar (21.1-22.9), turns square to it by 23.2
    sf = {s: rest_world(leo, "foot." + s, stand_loc, stand_yaw) for s in "LR"}
    watch = Vector((14.85, 1.05, -0.012)); watch_yaw = -127 - 360 if False else 233 - 360
    fw, pw, yw = walk(leo, EL, F(21.1), [(stand_loc.x, stand_loc.y), (14.45, 0.3), (watch.x, watch.y)], step=0.5, frames_per_step=19,
                      base_pose=STAND_LOOK, crouch=0.03, start_feet=sf, start_yaw=stand_yaw)
    watch_yaw = yw + ((watch_yaw - yw + 180) % 360 - 180)
    key_obj(leo, F(23.2), loc=watch, rot=(0, 0, watch_yaw))
    for s in "LR":
        key_obj(EL["foot_" + s], fw + 2, loc=EL["foot_" + s].location.copy())
        key_obj(EL["foot_" + s], F(23.2), loc=rest_world(leo, "foot." + s, watch, watch_yaw))
    WATCH = merge(RELAX, P(head=(-30, 0, 0), neck=(-8, 0, 0)))
    key_pose(leo, F(23.2), merge(WATCH, P(head=(-28, -14, 0))))          # FRI is to his right
    key_pose(leo, F(23.9), merge(WATCH, P(head=(-20, -12, 0), spine=(-5, 0, 0))))  # leans back as it burns
    key_pose(leo, F(25.8), merge(WATCH, P(head=(-26, -6, 0))))
    # paces two steps closer along the wall (26.2-27.6) and faces THU
    pace = Vector((14.5, 0.78, -0.012)); pace_yaw0 = watch_yaw
    wf = {s: rest_world(leo, "foot." + s, watch, watch_yaw) for s in "LR"}
    fp, pp, yp = walk(leo, EL, F(26.2), [(watch.x, watch.y), (pace.x, pace.y)], step=0.36, frames_per_step=20,
                      base_pose=WATCH, crouch=0.03, start_feet=wf, start_yaw=watch_yaw)
    pace_yaw = yp + ((-155 - yp + 180) % 360 - 180)
    key_obj(leo, F(28.3), loc=pace, rot=(0, 0, pace_yaw))
    for s in "LR":
        key_obj(EL["foot_" + s], fp + 2, loc=EL["foot_" + s].location.copy())
        key_obj(EL["foot_" + s], F(28.3), loc=rest_world(leo, "foot." + s, pace, pace_yaw))
    key_pose(leo, F(28.3), merge(WATCH, P(head=(-30, 4, 0))))
    key_pose(leo, F(30.6), merge(WATCH, P(head=(-30, 0, 0))))     # THU glows
    key_pose(leo, F(33.0), merge(WATCH, P(head=(-26, 2, 0))))
    key_pose(leo, F(33.6), merge(WATCH, P(head=(-12, 2, 0))))     # nod
    key_pose(leo, F(34.2), merge(WATCH, P(head=(-26, 4, 0))))
    # cascade: gaze sweeps left across WED, TUE, MON
    key_pose(leo, F(36.6), merge(WATCH, P(head=(-28, 10, 0))))
    key_pose(leo, F(38.6), merge(WATCH, P(head=(-28, 20, 0), chest=(0, 6, 0))))
    key_pose(leo, F(40.4), merge(WATCH, P(head=(-26, 30, 0), chest=(0, 10, 0))))
    key_pose(leo, F(41.8), merge(WATCH, P(head=(-10, 12, 0), spine=(-4, 0, 0))))  # satisfied, chin level
    # walks back to the bunk 42.0-43.6
    key_obj(leo, F(41.9), loc=pace, rot=(0, 0, pace_yaw))
    pf = {s: rest_world(leo, "foot." + s, pace, pace_yaw) for s in "LR"}
    f2, p2, y2 = walk(leo, EL, F(42.0), [(pace.x, pace.y), (14.2, 0.1), (14.25, -0.62)], step=0.5, frames_per_step=19,
                      base_pose=RELAX, crouch=0.03, start_feet=pf, start_yaw=pace_yaw)
    # turns his back to the bunk, sits 43.6-44.3, lies back 44.4-45.6 (head on the pillow at the front end)
    sit_yaw = y2 + ((-90 - y2 + 180) % 360 - 180)
    sit2 = Vector((14.62, -0.82, -0.345))
    key_obj(leo, F(43.6), loc=Vector((14.30, -0.70, -0.02)), rot=(0, 0, sit_yaw))
    for s in "LR":
        key_obj(EL["foot_" + s], f2 + 2, loc=EL["foot_" + s].location.copy())
        key_obj(EL["foot_" + s], F(43.6), loc=rest_world(leo, "foot." + s, Vector((14.30, -0.70, 0)), sit_yaw))
    key_obj(leo, F(44.3), loc=sit2, rot=(0, 0, sit_yaw))
    key_pose(leo, F(43.6), merge(RELAX, P(spine=(16, 0, 0))))
    key_pose(leo, F(44.3), merge(SIT, P(spine=(6, 0, 0), head=(-6, 0, 0))))
    for s in "LR":
        key_infl(leo, F(43.7), "shin." + s, "IK", 1.0); key_infl(leo, F(44.1), "shin." + s, "IK", 0.0)
    lie_rot_z = sit_yaw - 90          # facing -X -> lying with the head toward -Y (pillow)
    lie_loc = Vector((14.95, 0.10, 0.62)); lie_rot = (-90, 0, lie_rot_z)
    pivot_keys(leo, F(44.3), F(45.6), sit2, (0, 0, sit_yaw), lie_loc, lie_rot)
    key_pose(leo, F(44.9), merge(SIT, P(spine=(-8, 0, 0), head=(-4, 0, 0), thigh_L=(60, 0, 0), thigh_R=(60, 0, 0), shin_L=(-50, 0, 0), shin_R=(-50, 0, 0))))
    LIE = P(head=(22, 0, 0), neck=(8, 0, 0), thigh_L=(38, 0, 0), shin_L=(-70, 0, 0), foot_L=(30, 0, 0),
            upperarm_L=(4, 0, -2), upperarm_R=(4, 0, 2), forearm_L=(12, 0, 0), forearm_R=(12, 0, 0))
    key_pose(leo, F(45.6), LIE)
    key_pose(leo, F(47.3), merge(LIE, P(head=(20, -6, 0), chest=(2, 0, 0))))
    key_pose(leo, F(48.9), merge(LIE, P(head=(22, -2, 0))))
    key_obj(leo, F(48.9), loc=lie_loc, rot=lie_rot)
    # BANG 49.0 -> jolts up to a long sit, hands lifted open and apart
    LONG = P(pelvis=(78, 0, 0), thigh_L=(74, 0, 0), thigh_R=(74, 0, 0), spine=(4, 0, 0), head=(-6, 0, 0),
             upperarm_L=(46, 0, 20), upperarm_R=(46, 0, -20), forearm_L=(70, 0, 0), forearm_R=(70, 0, 0))
    key_obj(leo, F(49.35), loc=lie_loc + Vector((0, 0, -0.04)), rot=lie_rot)
    key_pose(leo, F(49.05), merge(LIE, P(head=(14, 0, 0))))
    key_pose(leo, F(49.35), LONG)
    key_pose(leo, F(49.8), merge(LONG, P(head=(-10, -26, 0))))   # stares toward the door (his right)
    # swings to the bunk edge 49.9-50.5 and stands 50.6-51.2
    pivot_keys(leo, F(49.9), F(50.5), lie_loc + Vector((0, 0, -0.04)), lie_rot, sit2, (0, 0, sit_yaw), n=4)
    key_pose(leo, F(50.5), merge(SIT, P(spine=(2, 0, 0), head=(-8, 0, 0), upperarm_L=(20, 0, 10), upperarm_R=(20, 0, -10), forearm_L=(50, 0, 0), forearm_R=(50, 0, 0))))
    stand2 = Vector((14.20, -0.82, -0.012))
    key_obj(leo, F(50.65), loc=sit2, rot=(0, 0, sit_yaw))
    key_pose(leo, F(50.65), merge(SIT, P(spine=(24, 0, 0), head=(-12, 0, 0))))
    key_obj(leo, F(51.2), loc=stand2, rot=(0, 0, sit_yaw))
    for s in "LR":
        key_infl(leo, F(50.7), "shin." + s, "IK", 0.0); key_infl(leo, F(51.0), "shin." + s, "IK", 1.0)
        key_obj(EL["foot_" + s], F(50.7), loc=rest_world(leo, "foot." + s, stand2, sit_yaw))
    STAND_SHOCK = merge(RELAX, P(head=(-6, 0, 0), spine=(-6, 0, 0), upperarm_L=(0, 0, -4), forearm_L=(16, 0, 0)))
    key_pose(leo, F(51.2), STAND_SHOCK)
    key_pose(leo, F(52.6), merge(STAND_SHOCK, P(head=(-4, 8, 0))))
    # "genuinely shocked" 53.4: twists back toward the empty wall, free left hand lifts open
    key_pose(leo, F(53.4), merge(STAND_SHOCK, P(head=(-14, -48, 0), neck=(0, -12, 0), chest=(0, -16, 0), spine=(-6, -6, 0),
                                                upperarm_L=(-6, 0, 10), forearm_L=(24, 0, 0))))
    key_pose(leo, F(54.6), merge(STAND_SHOCK, P(head=(-10, -40, 0), chest=(0, -12, 0), upperarm_L=(-4, 0, 6), forearm_L=(20, 0, 0))))
    key_obj(leo, F(54.6), loc=stand2, rot=(0, 0, sit_yaw))
    # led away off camera (the camera has turned to the wall): both hidden from 56.6
    key_vis(A["leo_body"], 1, True); key_vis(A["leo_body"], F(56.6), False)

    # ================= BENNY (corridor -> door bang -> walks in -> grips Leo's right upper arm with his left hand)
    BW = (11.55, 0.25, 0.0)
    B0 = (10.25, -1.25, 0.0)
    key_obj(benny, 1, loc=B0, rot=(0, 0, 40))
    for s in "LR":
        key_obj(EB["foot_" + s], 1, loc=rest_world(benny, "foot." + s, B0, 40))
        key_infl(benny, 1, "shin." + s, "IK", 1.0)
    key_pose(benny, 1, RELAX)
    # walks up the corridor to the cell door at dawn (47.4-48.5)
    b0f = {s: rest_world(benny, "foot." + s, B0, 40) for s in "LR"}
    fb0, pb0, yb0 = walk(benny, EB, F(47.4), [(B0[0], B0[1]), (10.9, -0.2), (BW[0], BW[1])], step=0.6, frames_per_step=17,
                         base_pose=RELAX, crouch=0.03, start_feet=b0f, start_yaw=40)
    yb1 = yb0 + ((90 - yb0 + 180) % 360 - 180)
    key_obj(benny, F(48.55), loc=BW, rot=(0, 0, yb1))
    for s in "LR":
        key_obj(EB["foot_" + s], fb0 + 2, loc=EB["foot_" + s].location.copy())
        key_obj(EB["foot_" + s], F(48.55), loc=rest_world(benny, "foot." + s, BW, yb1))
    # pushes the door open with his right hand 48.5-49.0
    key_infl(benny, F(48.5), "forearm.R", "IK", 0.0); key_infl(benny, F(48.75), "forearm.R", "IK", 1.0)
    key_obj(EB["hand_R"], F(48.5), loc=(11.85, 0.05, 1.12)); key_obj(EB["hand_R"], F(48.75), loc=(12.06, -0.05, 1.12))
    key_obj(EB["hand_R"], F(49.0), loc=(12.25, -0.15, 1.12))
    key_infl(benny, F(49.1), "forearm.R", "IK", 1.0); key_infl(benny, F(49.4), "forearm.R", "IK", 0.0)
    bf = {s: rest_world(benny, "foot." + s, BW, yb1) for s in "LR"}
    BG = Vector((13.70, -0.66, -0.015))
    fB, pB, yB = walk(benny, EB, F(49.3), [(BW[0], BW[1]), (12.2, 0.25), (13.0, -0.35), (BG.x, BG.y)], step=0.6, frames_per_step=16,
                      base_pose=RELAX, crouch=0.03, start_feet=bf, start_yaw=yb1)
    by = yB + ((90 - yB + 180) % 360 - 180)
    key_obj(benny, fB + 10, loc=BG, rot=(0, 0, by))
    for s in "LR":
        key_obj(EB["foot_" + s], fB + 2, loc=EB["foot_" + s].location.copy())
        key_obj(EB["foot_" + s], fB + 10, loc=rest_world(benny, "foot." + s, BG, by))
    GUARD_IDLE = P(upperarm_L=(0, 0, 10))
    key_pose(benny, F(51.0), GUARD_IDLE)
    key_pose(benny, F(52.0), merge(GUARD_IDLE, P(spine=(4, 0, 0), head=(-4, 0, 0))))
    key_pose(benny, F(54.6), merge(GUARD_IDLE, P(spine=(2, 0, 0), head=(-6, 4, 0))))
    # grip: second IK on Benny's LEFT forearm aims at an empty bound to Leo's RIGHT upper arm (camera side)
    sc.frame_set(F(51.3)); bpy.context.view_layer.update()
    grip = empty("benny_grip_target")
    ua = leo.matrix_world @ leo.pose.bones["upperarm.R"].matrix
    ua_head = leo.matrix_world @ leo.pose.bones["upperarm.R"].head
    ua_tail = leo.matrix_world @ leo.pose.bones["upperarm.R"].tail
    leo_rot = leo.matrix_world.to_3x3().normalized()
    rightv = (leo_rot @ Vector((-1, 0, 0))).normalized(); frontv = (leo_rot @ Vector((0, -1, 0))).normalized()
    p_grip = ua_head.lerp(ua_tail, 0.5) + rightv * 0.09 + frontv * 0.11
    cg = grip.constraints.new('CHILD_OF'); cg.target = leo; cg.subtarget = "upperarm.R"
    cg.inverse_matrix = Matrix.Identity(4)
    grip.location = ua.inverted() @ p_grip
    ik2 = benny.pose.bones["forearm.L"].constraints.new('IK'); ik2.name = "IK2"; ik2.target = grip
    ik2.pole_target = EB["elbow_L"]; ik2.pole_angle = R(-90); ik2.chain_count = 2
    key_infl(benny, 1, "forearm.L", "IK2", 0.0); key_infl(benny, F(50.95), "forearm.L", "IK2", 0.0); key_infl(benny, F(51.3), "forearm.L", "IK2", 1.0)
    key_vis(A["benny_body"], 1, False); key_vis(A["benny_body"], F(47.0), True); key_vis(A["benny_body"], F(56.6), False)

    # ================= DOOR
    door = cell["door"]
    key_obj(door, 1, rot=(0, 0, 0)); key_obj(door, F(48.75), rot=(0, 0, 0))
    key_obj(door, F(49.0), rot=(0, 0, 100)); key_obj(door, F(49.25), rot=(0, 0, 88)); key_obj(door, F(49.6), rot=(0, 0, 94))

    # ================= CARDS
    court_pos = [Vector((-0.92 + i * 0.46, 2.20, 2.28)) for i in range(5)]
    wall_pos = [Vector((12.62 + i * 0.46, 1.925, 2.05)) for i in range(5)]
    names = ["MON", "TUE", "WED", "THU", "FRI"]
    pop = [3.6, 3.85, 4.1, 4.35, 4.6]
    for i, (o, t, mat) in enumerate(cards):
        key_obj(o, 1, loc=court_pos[i], rot=(90, 0, 0), scale=0.001)
        key_obj(o, F(pop[i]), loc=court_pos[i], scale=0.001)
        key_obj(o, F(pop[i]) + 8, loc=court_pos[i] + Vector((0, 0, 0.03)), scale=1.15)
        key_obj(o, F(pop[i]) + 15, loc=court_pos[i], scale=1.0)
        # gentle float
        key_obj(o, F(7.0 + i * 0.2), loc=court_pos[i] + Vector((0, 0, 0.025)), rot=(90, 0, 2 - i))
        key_obj(o, F(10.75), loc=court_pos[i], rot=(90, 0, 0))
        # fly to the cell wall 10.8-11.55 (staggered by 2 frames), thud-settle
        fa = F(10.8) + i * 2
        key_obj(o, fa + 22, loc=wall_pos[i] + Vector((0, -0.25, 0.05)), rot=(90, 0, -8))
        key_obj(o, fa + 30, loc=wall_pos[i] + Vector((0, -0.01, 0)), rot=(90, 0, 0))
        key_obj(o, fa + 36, loc=wall_pos[i], rot=(90, 0, 0))
        key_node(mat, "burn", 1, 0.0); key_node(mat, "glow", 1, 0.0); key_node(mat, "dim", 1, 0.0)
    C = {n: cards[i] for i, n in enumerate(names)}
    tmats = {n: bpy.data.materials["cardtxtmat_" + n] for n in names}
    # '?' flicker on 'surprise' 9.6-10.5 -> glow pulses, WED longest
    for i, n in enumerate(names):
        m = C[n][2]; t0 = 9.6 + i * 0.12
        key_node(m, "glow", F(t0), 0.0); key_node(m, "glow", F(t0 + 0.12), 0.8); key_node(m, "glow", F(t0 + (0.5 if n == "WED" else 0.25)), 0.0)

    def burn(n, t0, glow_t, dur=1.0):
        m = C[n][2]
        key_node(m, "glow", F(glow_t), 0.0); key_node(m, "glow", F(glow_t + 0.3), 1.0); key_node(m, "glow", F(t0), 1.2)
        key_node(m, "burn", F(t0), 0.0); key_node(m, "burn", F(t0 + dur), 1.0)
        key_node(m, "glow", F(t0 + dur), 0.0)
        a = tmats[n].node_tree.nodes["alpha"].outputs[0]
        a.default_value = 1.0; a.keyframe_insert("default_value", frame=F(t0 + dur * 0.3))
        a.default_value = 0.0; a.keyframe_insert("default_value", frame=F(t0 + dur * 0.55))
        key_vis(C[n][0], F(t0 + dur) + 2, False); key_vis(C[n][1], F(t0 + dur) + 2, False)
        return m
    # Thursday night: THU dims (survived), FRI glows then burns
    key_node(C["THU"][2], "dim", F(14.4), 0.0); key_node(C["THU"][2], "dim", F(15.0), 0.85); key_node(C["THU"][2], "dim", F(26.4), 0.85); key_node(C["THU"][2], "dim", F(27.0), 0.0)
    burn("FRI", 23.3, 17.0, 1.2)
    key_node(C["WED"][2], "dim", F(28.4), 0.0); key_node(C["WED"][2], "dim", F(29.0), 0.85); key_node(C["WED"][2], "dim", F(35.0), 0.85); key_node(C["WED"][2], "dim", F(35.6), 0.0)
    burn("THU", 33.2, 30.4, 1.0)
    for n in ("WED", "TUE", "MON"):
        key_vis(C[n][0], 1, True); key_vis(C[n][1], 1, True)
    key_vis(C["FRI"][0], 1, True); key_vis(C["FRI"][1], 1, True); key_vis(C["THU"][0], 1, True); key_vis(C["THU"][1], 1, True)
    wm = burn("WED", 37.0, 36.5, 0.8)
    burn("TUE", 39.0, 38.5, 0.8)
    burn("MON", 40.6, 40.1, 0.8)
    # WED re-forms 55.8-58.0 (burn reversed) and gets the SURPRISE stamp at 59.2
    wo, wt, _ = C["WED"]
    key_vis(wo, F(55.55), True); key_vis(wt, F(56.8), True)
    key_node(wm, "burn", F(55.6), 1.0); key_node(wm, "burn", F(56.4), 0.5); key_node(wm, "burn", F(57.6), 0.0)
    key_node(wm, "glow", F(57.4), 0.0); key_node(wm, "glow", F(58.0), 1.0); key_node(wm, "glow", F(59.0), 0.5)
    a = tmats["WED"].node_tree.nodes["alpha"].outputs[0]
    a.default_value = 0.0; a.keyframe_insert("default_value", frame=F(57.0)); a.default_value = 1.0; a.keyframe_insert("default_value", frame=F(57.8))
    camera_and_fx(sc, A, C, wm)
    return EL, EB, EJ


def camera_and_fx(sc, A, C, wm):
    cam, tgt = A["cam"], A["tgt"]
    K = [  # t, cam pos, target, lens
        (0.00, (-1.55, 1.25, 1.78), (-0.12, 3.2, 1.52), 35),
        (0.40, (-1.55, 1.25, 1.78), (-0.12, 3.2, 1.52), 35),
        (0.47, (-1.55, 1.25, 1.77), (-0.12, 3.2, 1.46), 35),
        (0.58, (-1.54, 1.24, 1.76), (-0.13, 3.2, 1.51), 35),
        (0.78, (-1.50, 1.20, 1.74), (-0.16, 3.1, 1.50), 36),
        (0.98, (-1.42, 1.15, 1.70), (-3.0, 0.2, 1.62), 40),
        (1.16, (-1.25, 1.05, 1.64), (0.0, -0.62, 1.64), 45),
        (3.30, (-0.95, 0.85, 1.63), (0.0, -0.62, 1.62), 52),
        (3.95, (-1.30, -0.35, 1.72), (0.0, 2.4, 1.95), 36),
        (6.00, (-1.20, -2.40, 1.85), (-0.1, 2.5, 1.95), 36),
        (10.60, (-0.60, -2.40, 1.80), (0.05, 2.5, 2.0), 36),
        (10.80, (-0.45, -2.35, 1.82), (0.30, 2.5, 2.05), 36),
        (11.15, (5.00, -1.90, 3.40), (9.0, 1.2, 2.6), 30),
        (11.55, (12.60, -1.30, 3.35), (13.55, 1.9, 2.0), 28),
        (12.40, (13.15, -1.15, 1.60), (14.45, -0.45, 1.05), 28),
        (16.50, (13.45, -1.35, 1.45), (14.55, -0.50, 1.10), 32),
        (18.60, (13.30, -1.30, 1.55), (14.50, -0.10, 1.45), 18),
        (21.00, (13.25, -1.30, 1.50), (14.60, 0.60, 1.55), 22),
        (22.40, (13.45, -0.95, 1.50), (14.95, 1.80, 1.80), 26),
        (23.00, (13.60, -0.70, 1.50), (15.06, 2.17, 1.85), 28),
        (25.60, (13.75, -0.45, 1.50), (15.00, 2.20, 1.85), 28),
        (27.80, (13.45, -0.65, 1.45), (14.50, 1.95, 1.85), 22),
        (33.00, (13.50, -0.70, 1.45), (14.45, 1.95, 1.85), 22),
        (35.40, (13.40, -0.90, 1.55), (14.20, 1.90, 1.85), 20),
        (37.00, (13.25, -1.30, 1.60), (13.77, 1.65, 1.80), 18),
        (40.70, (13.45, -1.05, 1.66), (13.80, 1.65, 1.78), 18),
        (42.40, (13.30, -1.35, 1.65), (14.30, 0.20, 1.20), 22),
        (45.60, (13.55, -1.55, 2.20), (14.95, -1.15, 0.60), 26),
        (47.70, (13.60, -1.60, 2.15), (14.95, -1.15, 0.65), 28),
        (48.50, (14.60, 1.30, 1.75), (14.95, -1.00, 0.70), 26),
        (48.62, (14.60, 1.30, 1.72), (14.70, -1.00, 0.80), 26),
        (48.90, (14.60, 1.30, 1.65), (12.30, -0.10, 1.30), 24),
        (49.00, (14.60, 1.30, 1.65), (12.30, -0.10, 1.30), 24),
        (49.08, (14.55, 1.20, 1.64), (12.30, -0.10, 1.28), 24),
        (49.40, (14.50, 1.15, 1.65), (14.85, -0.95, 0.95), 26),
        (50.40, (14.45, 1.10, 1.62), (14.45, -0.85, 1.05), 26),
        (51.00, (14.50, 1.15, 1.62), (13.95, -0.75, 1.20), 26),
        (53.40, (14.45, 1.10, 1.62), (13.90, -0.80, 1.25), 28),
        (54.60, (14.45, 1.10, 1.62), (13.90, -0.75, 1.30), 28),
        (56.20, (14.25, 1.00, 1.80), (13.54, 1.92, 1.95), 30),
        (62.00, (13.90, 0.75, 1.92), (13.54, 1.92, 1.97), 36),
        (66.50, (13.65, 0.55, 1.95), (13.54, 1.92, 1.95), 40),
        (68.00, (13.62, 0.50, 1.96), (13.54, 1.92, 1.94), 40),
    ]
    for t, p, g, lens in K:
        f = F(t)
        key_obj(cam, f, loc=p); key_obj(tgt, f, loc=g)
        cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=f)
    # auto-aim: keep Leo's head at x≈0.72 of the frame on the calendar beats (cards fill the left side)
    leo = A["leo"]
    for t in (23.0, 25.6, 27.8, 33.0, 35.4, 37.0, 39.4, 40.7):
        f = F(t); sc.frame_set(f); bpy.context.view_layer.update()
        cpos = cam.matrix_world.translation.copy(); tp = tgt.location.copy()
        head = leo.matrix_world @ leo.pose.bones["head"].head
        half = math.atan(10.125 / cam.data.lens)
        th = math.atan((0.72 - 0.5) * 2 * math.tan(half))
        phiL = math.atan2(head.y - cpos.y, head.x - cpos.x)
        phiC = phiL + th
        d = math.hypot(tp.x - cpos.x, tp.y - cpos.y)
        key_obj(tgt, f, loc=(cpos.x + d * math.cos(phiC), cpos.y + d * math.sin(phiC), tp.z))
    # depth of field on the subject, generous f-stop (no blur stretches)
    cam.data.dof.use_dof = False

    # SURPRISE stamp on the WED card
    wo = C["WED"][0]
    import scene as S
    red = S.plain_mat("stamp_red", "#E3141B", rough=0.35, emit="#FF1A1A", estr=1.2)
    st = S.text_obj("stamp_text", "SURPRISE", 0.085, red, bpy.context.scene.collection, extrude=0.004)
    st.parent = wo; st.location = (0, -0.08, 0.03); st.rotation_euler = (0, 0, R(14))
    import bmesh
    me = bpy.data.meshes.new("stamp_frame"); bm = bmesh.new()
    for (x0, y0, x1, y1) in ((-0.2, 0.045, 0.2, 0.06), (-0.2, -0.06, 0.2, -0.045), (-0.2, -0.06, -0.185, 0.06), (0.185, -0.06, 0.2, 0.06)):
        vs = [bm.verts.new((x, y, 0)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        bm.faces.new(vs)
    bm.to_mesh(me); bm.free()
    fr = bpy.data.objects.new("stamp_frame", me); bpy.context.scene.collection.objects.link(fr); me.materials.append(red)
    fr.parent = st; fr.location = (0, 0, 0.002)
    sl = fr.modifiers.new("s", 'SOLIDIFY'); sl.thickness = 0.004
    key_vis(st, 1, False); key_vis(fr, 1, False); key_vis(st, F(59.15), True); key_vis(fr, F(59.15), True)
    key_obj(st, F(59.15), scale=1.6); key_obj(st, F(59.32), scale=0.92); key_obj(st, F(59.45), scale=1.0)

    # end logo on the wall under the card (66.5-68.0)
    lm = S.plain_mat("logo_mat", "#FFFFFF", rough=0.3, emit="#FFFFFF", estr=2.5)
    lg = S.text_obj("logo_end", "DA KRAS FILMS", 0.085, lm, bpy.context.scene.collection, extrude=0.006)
    lg.location = (13.54, 1.915, 1.62); lg.rotation_euler = (R(90), 0, 0)
    key_vis(lg, 1, False); key_vis(lg, F(66.45), True)
    key_obj(lg, F(66.45), scale=0.6); key_obj(lg, F(66.75), scale=1.04); key_obj(lg, F(66.9), scale=1.0)

    # window: day -> bright moonlit teal for the "nights" -> warm dawn on Wednesday morning
    wmat = bpy.data.materials["window_sky"]; b = wmat.node_tree.nodes["Principled BSDF"]
    ec = b.inputs["Emission Color"]
    import scene as S2
    for t, h in ((1, "#7FDCFF"), (14.2, "#7FDCFF"), (15.0, "#5A8CF0"), (17.5, "#5A8CF0"), (18.5, "#7FDCFF"), (28.2, "#7FDCFF"), (28.9, "#5A8CF0"),
                 (31.5, "#5A8CF0"), (32.5, "#7FDCFF"), (45.5, "#7FDCFF"), (46.5, "#5A8CF0"), (47.4, "#5A8CF0"), (48.4, "#FFC27A"), (68, "#FFC27A")):
        ec.default_value = S2.hexc(h); ec.keyframe_insert("default_value", frame=F(t) if t > 1 else 1)
    sun = A["sun"].data
    for t, e, h in ((1, 3.0, "#FFF2DC"), (46.8, 3.0, "#FFF2DC"), (48.4, 5.0, "#FFB86B"), (68, 5.0, "#FFB86B")):
        f = F(t) if t > 1 else 1
        sun.energy = e; sun.keyframe_insert("energy", frame=f); sun.color = S2.hexc(h)[:3]; sun.keyframe_insert("color", frame=f)
