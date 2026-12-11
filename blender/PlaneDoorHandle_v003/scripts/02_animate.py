"""C07 PlaneDoorHandle v001, stage B: acting, props, FX, the plane/world, the grade and the ONE camera.
Every beat is keyed in its own block from the beat table (scripts/beats.py): a VO retime = new beat starts + re-run.
Character actions run at 1x from their beat start; longer beats get longer idles, never stretched motion.
blender -b set.blend --python 02_animate.py -- <out.blend> [vo.mp3] [vo_beats.json]"""
import bpy, sys, math, random, os, json
from mathutils import Vector, Matrix, Quaternion, Euler
from mathutils.bvhtree import BVHTree
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read())
exec(open(PIPE + "/hand_poses.py").read())
exec(open(HERE + "/lib_anim.py").read())
sys.path.insert(0, HERE); import beats as BT_
def ground_z(x, y): return 0.0
def vpchip(keys):
    d_ = {}
    for k_ in keys: d_[k_[0]] = k_
    keys = [d_[k_] for k_ in sorted(d_)]
    n = len(keys[0][1]); fns = [pchip([(k[0], k[1][i]) for k in keys]) for i in range(n)]
    return lambda x: Vector([fn(x) for fn in fns])
args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]; VO = args[1] if len(args) > 1 and args[1] else None
VOB = json.load(open(args[2])) if len(args) > 2 else None
TAB = BT_.table(VOB["starts"], VOB["end"]) if VOB else BT_.table()
B = {d["beat"]: d for d in TAB}
END = TAB[-1]["end"]
TAB0 = {d["beat"]: d for d in BT_.table()}                              # the 2.4 wps blocking every offset was authored on
def S(beat, sec=0.0):
    """frame at `sec` (blocking seconds) into `beat`; with a VO the offset scales with the beat's VO length"""
    d0 = TAB0[beat]; k = (B[beat]["end"] - B[beat]["start"] + 1) / float(d0["end"] - d0["start"] + 1)
    return int(round(B[beat]["start"] + sec * 60 * k))
def E(beat): return B[beat]["end"]
random.seed(7)
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print("LOG", s)
O = bpy.data.objects
UP = Vector((0, 0, 1))
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, END
log("beats", [(d["beat"], d["start"], d["end"]) for d in TAB])

# ================================================================== key frames of the big events (all from the beat table)
F_BLOW = 46                        # the door blows out (B1 "pulls" ... the hand is already yanking at frame 1)
F_SUCK = S("B2", 4.6)              # "...sucked outside": his legs are sucked out of the doorway
F_SP0 = F_SUCK - 40
F_REW0 = S("B2", 5.45)             # rewind starts
F_REW1 = S("B3", 0.15)             # reality from here (= the myth state of frame REW_TO)
REW_TO = 20
F_RISE0 = S("B3", 1.9); F_TOP = S("B3", 3.0); F_ORB = S("B3", 3.8); F_DOWN = S("B3", 4.4)   # overhead <= ~1.5 s (director)
F_ALARM = S("B4", 0.6)
F_FA0 = S("B5", 0.0); F_GRAB = S("B5", 1.55); F_LEAVE = S("B5", 2.25)     # the logo hold (LEAVE+30 .. DOORWAY) must read >= 1.5 s
F_DOORWAY = S("B6", 1.0); F_CK = S("B6", 1.45); F_WS = S("B6", 4.8); F_OUT = S("B6", 5.2)
# the ending (director, v002): ~1 s flyby -> back in through the windscreen to the captain's face as he lands -> out over the
# runway (<= 1 s) -> touchdown (<= 0.7 s) -> in through a cabin window to the man in red, relieved, in his seat
F_IN1 = F_OUT + 62                 # the camera re-enters the cockpit through the windscreen
F_CLOUD = F_IN1 + 50               # (the descent through the clouds is seen through the windscreen)
F_OUT2 = S("B7", 4.3) + 20         # out through the windscreen again, ahead of the plane (v002: more pilot, less exterior)
F_LOW = F_OUT2 - 30
F_TD = F_OUT2 + 60                 # touchdown (plane over the runway <= 1 s)
F_IN2 = F_TD + 38                  # in through a cabin window (touchdown <= 0.7 s)
F_SEAT = F_WS + 7                  # the hero is in his seat from here (off camera until F_IN2)
log("events", dict(BLOW=F_BLOW, SUCK=F_SUCK, REW=(F_REW0, F_REW1), RISE=F_RISE0, TOP=F_TOP, ORB=F_ORB, DOWN=F_DOWN, ALARM=F_ALARM,
                   GRAB=F_GRAB, DOORWAY=F_DOORWAY, WS=F_WS, OUT=F_OUT, CLOUD=F_CLOUD, LOW=F_LOW, TD=F_TD, END=END))

# ================================================================== speed: no mesh evaluation while keying poses
CHAR_MESHES = [o for o in bpy.data.collections["CHARACTERS"].objects if o.type == 'MESH']
def meshes(on):
    for o in CHAR_MESHES: o.hide_viewport = not on
    upd()
meshes(False)

# ================================================================== characters (NoPilotPlane v012 helpers)
class Char:
    def __init__(self, name):
        self.n = name; self.rig = O[name]; self.body = O[name + ".body"]; self.cl = O[name + ".clothes"]
        self.CT = make_human_ctrl(self.rig)
        add_hand_limits(self.rig)
        for pb in self.rig.pose.bones: pb.rotation_mode = 'QUATERNION'
        for s in "LR":
            lo = self.rig.pose.bones["lowerarm01." + s]; lo.use_ik_limit_x = True; lo.ik_min_x = math.radians(-40); lo.ik_max_x = math.radians(145)
        self.H = Human(self.CT)
        pb = self.rig.pose.bones["head"]; upd(); e0 = Wh(self.rig, "eye.L"); out = {}
        for ax, i in (("X", 0), ("Z", 2)):
            pb.rotation_quaternion = Quaternion(Vector([1 if k == i else 0 for k in range(3)]), math.radians(10)); upd()
            out[ax] = Wh(self.rig, "eye.L") - e0; pb.rotation_quaternion = Quaternion(); upd()
        self.hs = (1 if out["X"].z < 0 else -1, 1 if out["Z"].x > 0 else -1)
        self.fit = Vector((0, 0, 0))
    def root(self, f, pos, yaw=180.0, flex=0.0, side=0.0):
        self.H.key_root(f, Vector(pos) + self.fit, yaw=yaw, flex=flex, side=side)
    def spine(self, f, flex=0.0, twist=0.0, side=0.0):
        for n, w in Human.SPINE_W.items():
            self.CT.key_rot(n, f, [("X", flex * w), ("Y", side * w), ("Z", twist * w)])
    def head(self, f, yaw, pitch, roll=0.0):
        sx, sz = self.hs
        for n, w in (("neck01", 0.25), ("neck02", 0.25), ("neck03", 0.2), ("head", 0.3)):
            self.CT.key_rot(n, f, [("X", sx * pitch * w), ("Y", roll * w), ("Z", -sz * yaw * w)])   # sign checked on this cast: + = his left
    def foot(self, s, f, xy, yaw=180.0, lift=0.0, pitch=0.0):
        self.H.key_foot(s, f, Vector((xy[0], xy[1])), yaw, lift, pitch)
    def pole(self, s, f, target, kind="elbow"):
        n = ("Pole_elbow." if kind == "elbow" else "Pole_knee.") + s; pb = self.CT.PB[n]
        pb.location = self.CT.rest(n).to_3x3().inverted() @ (Vector(target) - self.CT.BN[n].head_local)
        pb.keyframe_insert("location", frame=f, group=n)
    def ikw(self, s, f, M): self.CT.key_world("IK_hand." + s, f, M)
    def ik_world(self, s): return self.rig.pose.bones["IK_hand." + s].matrix.copy()
    def wh(self, b): return Wh(self.rig, b)
    def eyes(self): return (Wh(self.rig, "eye.L") + Wh(self.rig, "eye.R")) / 2
def yaw_vec(yaw):
    a = math.radians(yaw); return Vector((math.sin(a), -math.cos(a), 0.0))
NAMES = ("HERO", "PAX4", "CAPT", "FO", "PAX1", "PAX2", "PAX3", "PAX5", "PAX6", "PAX7", "PAX8", "PAX9", "PAX10")
C = {n: Char(n) for n in NAMES}
HERO, FA, CAPT, FO = C["HERO"], C["PAX4"], C["CAPT"], C["FO"]

def bvh_of(objs):
    upd(); dg = bpy.context.evaluated_depsgraph_get(); V = []; P = []
    for obj in objs:
        e = obj.evaluated_get(dg); me = e.to_mesh(); Mw = obj.matrix_world; k = len(V)
        V += [Mw @ v.co for v in me.vertices]; P += [[k + i for i in p.vertices] for p in me.polygons]; e.to_mesh_clear()
    return BVHTree.FromPolygons(V, P)
def ray(objs, origin, direction, dist=3.0):
    return bvh_of(objs).ray_cast(Vector(origin), Vector(direction).normalized(), dist)
SEAT = lambda r, i: O["SEAT_r%d_%d" % (r, i)]
SEAT_X = (-1.12, -0.62, 0.62, 1.12)
ROW_Y = {r: -4.55 + 0.95 * (r - 1) for r in range(1, 7)}
def cushion_top(seat, x, y):
    h = ray([seat], (x, y, 2.0), (0, 0, -1), 3.0); return h[0].z if h[0] else 0.46
def body_pts(ch, prefixes):
    meshes(True)
    dom = dom_bones(ch.body, ch.rig)
    pts = [p for i, p, n in eval_points(ch.body, lambda i: dom.get(i) and dom[i].startswith(prefixes))]
    domc = dom_bones(ch.cl, ch.rig)
    pts += [p for i, p, n in eval_points(ch.cl, lambda i: domc.get(i) and domc[i].startswith(prefixes))]
    meshes(False)
    return pts
def sit_keys(ch, f, P, yaw=180.0, recline=-6.0, side=0.0, feet_fwd=0.50, feet_w=0.13, flex=0.0, twist=0.0, sside=0.0, feet=True):
    fw = yaw_vec(yaw); rt = Vector((fw.y, -fw.x, 0))
    ch.root(f, P, yaw=yaw, flex=recline, side=side)
    ch.spine(f, flex=flex, twist=twist, side=sside)
    if feet:
        for s, sg in (("L", -1), ("R", 1)):
            xy = Vector(P).to_2d() + fw.to_2d() * feet_fwd + rt.to_2d() * sg * feet_w
            ch.foot(s, f, xy, yaw)
            ch.pole(s, f, Vector((xy.x, xy.y, 0.5)) + fw * 0.5 + UP * 0.3, kind="knee")
def measure_seat_offset(ch, f, P, cushion_z, **kw):
    sit_keys(ch, f, P, **kw); fs(f)
    pts = body_pts(ch, ("pelvis", "upperleg01", "upperleg02"))
    return cushion_z + 0.004 - min(p.z for p in pts)
def hand_on_thigh(ch, s, f, u=0.55, inward=0.25, lift=0.0):
    fs(f)
    hip = ch.wh("upperleg01." + s); knee = ch.wh("lowerleg01." + s)
    p = hip.lerp(knee, u)
    meshes(True); h = ray([ch.cl, ch.body], p + UP * 0.30, (0, 0, -1), 0.6); meshes(False)
    top = h[0] if h[0] else p + UP * 0.08
    fd = (knee - hip); fd.z = 0; fd.normalize()
    rt = Vector((fd.y, -fd.x, 0)); sg = -1 if s == "L" else 1
    fdir = (fd - rt * sg * inward - UP * 0.15).normalized()
    place_hand(ch.rig, s, f, top + UP * (0.004 + lift), Vector((0, 0, -1)), fdir, skin=0.012)
    sh = ch.wh("upperarm01." + s)
    ch.pole(s, f, sh + rt * sg * 0.35 - fd * 0.35 - UP * 0.25)
    apply_pose(ch.rig, s, "relaxed", f)
def hang_hand(ch, s, f, fwd_v, swing=0.0, drop=0.52, out=0.07):
    fs(f); sh = ch.wh("upperarm01." + s)
    rt = Vector((fwd_v.y, -fwd_v.x, 0)); sg = -1 if s == "L" else 1
    wrist = sh - UP * drop + fwd_v * (0.06 + swing) + rt * sg * out
    d = (-UP * 1.0 + fwd_v * 0.25).normalized(); n = -rt * sg
    ch.H.key_hand(s, f, wrist, d, n, pole=sh + rt * sg * 0.25 - fwd_v * 0.45 - UP * 0.25)
    apply_pose(ch.rig, s, "relaxed", f)
def chest_hand(ch, s, f, fwd_v, height=-0.05, ahead=0.30, out=0.16, pose="open_alarm", amount=1.0):
    fs(f); sh = ch.wh("upperarm01." + s)
    rt = Vector((fwd_v.y, -fwd_v.x, 0)); sg = -1 if s == "L" else 1
    wrist = Vector((sh.x, sh.y, sh.z)) + fwd_v * ahead + rt * sg * (out - 0.18) + UP * height - UP * 0.12
    d = (fwd_v * 0.8 + UP * 0.4).normalized(); n = (-rt * sg * 0.6 + fwd_v * 0.4).normalized()
    ch.H.key_hand(s, f, wrist, d, n, pole=sh + rt * sg * 0.35 - UP * 0.45)
    apply_pose(ch.rig, s, pose, f, amount=amount)
GRIP_BACK = 0.0
def grip_rel(ch, s, f, grip_obj, approach, finger_dir=None, point=None, back=None, radial=False):
    fs(f)
    rep = grip_object(ch.rig, s, f, grip_obj, point if point is not None else grip_obj.matrix_world.translation, approach, finger_dir=finger_dir)
    fs(f)
    _rb = back if back is not None else 0.0
    back = Matrix.Translation(-Vector(approach).normalized() * (GRIP_BACK if back is None else back)) if grip_obj.name != "FX_ForearmGripHelper" else Matrix()
    if radial:                   # cylinder grips: move the fist straight OUT from the grip axis (knuckle side)
        pb_ = ch.rig.pose.bones; Mw_ = ch.rig.matrix_world
        K_ = sum((Mw_ @ pb_["finger%d-1.%s" % (i, s)].head for i in (2, 3, 4, 5)), Vector()) / 4.0
        ax_ = (grip_obj.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized(); v_ = K_ - grip_obj.matrix_world.translation
        rad_ = v_ - ax_ * v_.dot(ax_)
        log("radial back", grip_obj.name, "knuckle r mm", round(rad_.length * 1000, 1))
        back = Matrix.Translation(rad_.normalized() * _rb)
    Mik = ch.rig.matrix_world @ ch.ik_world(s)                       # the IK target in world
    Mik = back @ Mik                                                  # backed off along the approach: the closed fist sat ~1-2 cm deep
    rel = grip_obj.matrix_world.inverted() @ (ch.rig.matrix_world.inverted() @ Mik)
    log("grip", ch.n, s, grip_obj.name, f, rep)
    return rel
def hold(ch, s, grip_obj, rel, f0, f1, step=2):
    for f in list(range(f0, f1 + 1, step)) + [f1]:
        fs(f); ch.ikw(s, f, grip_obj.matrix_world @ rel)
def keyrange(f0, f1, step): return list(range(f0, f1 + 1, step)) + ([f1] if (f1 - f0) % step else [])
FINGERS = lambda s: ["finger%d-%d.%s" % (i, j, s) for i in range(1, 6) for j in range(1, 4)]
def grab_fingers(ch, s, f):
    """the finger rotations grip_object found (each finger closed until it touches the object): re-keyed while holding,
    instead of the fixed wrap_grip curl, which drove the fingers into thin bars and grips"""
    fs(f); return {b: ch.rig.pose.bones[b].rotation_quaternion.copy() for b in FINGERS(s) if b in ch.rig.pose.bones}
GRIP_OPEN = 0.45
# ---- contact-fitted fist (director's finger rule: no fingertip below a surface). Every finger curls from straight toward
# the wrap_grip fist and stops at the deepest curl where none of its phalanges (bone axis inside the finger, + tip pad)
# crosses or lies inside a nearby surface: a full fist where the grip allows it, never through the bar/yoke/jamb.
_FS_SKIP = ("FX_", "FOG_", "ARW_", "CUT_Cap", "MASK_tube", "RWY_", "GROUND", "CLOUD", "SKY", "EXT_", "WORLD")
_FIT_PAD = 0.012                                       # 6 mm tip pad (as the scan) + 6 mm margin for IK drift between keys (v003)
_FIT_RAYS = [Vector((0.267, 0.535, 0.802)).normalized(), Vector((-0.71, 0.12, 0.69)).normalized(), Vector((0.31, -0.88, -0.36)).normalized()]
_CHAR_RIGS = None
FIT_LOG = []
def _is_char_mesh(o):
    p = o
    while p is not None:
        if p.type == 'ARMATURE': return True
        p = p.parent
    return any(m.type == 'ARMATURE' for m in getattr(o, "modifiers", []))
def _near_bvhs(lo, hi):
    dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.hide_render or o.name.startswith(_FS_SKIP) or _is_char_mesh(o): continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        if max(c.x for c in bb) < lo.x or min(c.x for c in bb) > hi.x or max(c.y for c in bb) < lo.y or min(c.y for c in bb) > hi.y \
           or max(c.z for c in bb) < lo.z or min(c.z for c in bb) > hi.z: continue
        ev = o.evaluated_get(dg); me = ev.to_mesh(); M = o.matrix_world
        vs = [M @ v.co for v in me.vertices]; ps = [tuple(pp.vertices) for pp in me.polygons]; ev.to_mesh_clear()
        if ps: out.append((o.name, BVHTree.FromPolygons(vs, ps, all_triangles=False)))
    return out
def _finger_hits(rig, s, i, bvhs):
    M = rig.matrix_world; pb = rig.pose.bones
    for j in (1, 2, 3):
        b = pb.get("finger%d-%d.%s" % (i, j, s))
        if b is None: continue
        h = M @ b.head; t_ = M @ b.tail
        if j == 3: t_ = t_ + (t_ - h).normalized() * _FIT_PAD
        d = t_ - h; L = d.length
        if L < 1e-6: continue
        for nm, t in bvhs:
            if t.ray_cast(h, d / L, L)[0] is not None: return nm
            for q_ in (h.lerp(t_, 0.5), t_):
                nl = t.find_nearest(q_, 0.04)
                if nl[0] is None: continue
                odd = 0
                for dv in _FIT_RAYS:
                    c_ = 0; o_ = q_.copy()
                    for _ in range(30):
                        hh = t.ray_cast(o_, dv)
                        if hh[0] is None: break
                        c_ += 1; o_ = hh[0] + dv * 1e-4
                    odd += c_ % 2
                if odd >= 3: return nm
    return None
def _key_fingers_once(ch, s, f):
    fs(f)
    apply_pose(ch.rig, s, "wrap_grip", f, amount=1.0)
    pb = ch.rig.pose.bones
    names = {i: [n for n in ("finger%d-%d.%s" % (i, j, s) for j in (1, 2, 3)) if n in pb] for i in range(1, 6)}
    Q1 = {n: pb[n].rotation_quaternion.copy() for i in names for n in names[i]}
    Q0 = {n: Quaternion() for n in Q1}
    upd()
    Mw = ch.rig.matrix_world; pts = [Mw @ pb[n].tail for n in Q1] + [Mw @ pb[n].head for n in Q1]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))) - Vector((0.06, 0.06, 0.06))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))) + Vector((0.06, 0.06, 0.06))
    bvhs = _near_bvhs(lo, hi)
    def setp(ts):
        for i, t in ts.items():
            for n in names[i]: pb[n].rotation_quaternion = Q0[n].slerp(Q1[n], t)
        upd()
    full = {i: 1.0 for i in names}; setp(full)
    hit1 = {i: _finger_hits(ch.rig, s, i, bvhs) for i in names}
    ok = {i: (1.0 if hit1[i] is None else 0.0) for i in names}; bad = {i: 1.0 for i in names if hit1[i] is not None}
    if bad:                                            # a finger that touches even straight: placement problem, keep the fist (logged)
        setp({**ok, **{i: 0.0 for i in bad}})
        for i in list(bad):
            if _finger_hits(ch.rig, s, i, bvhs) is not None:
                del bad[i]; ok[i] = 1.0; hit1[i] = "UNFIXED:" + hit1[i]
                for tt in (0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1):     # both ends cross: look for a clear curl in between
                    setp({**ok, i: tt})
                    if _finger_hits(ch.rig, s, i, bvhs) is None: ok[i] = tt; hit1[i] = "MIDCURL:" + hit1[i][8:]; break
    thumb_out = None
    if isinstance(hit1.get(1), str) and hit1[1].startswith("UNFIXED") and names.get(1):
        # the thumb lies across the grip even straight (the wrist limit turned the hand): swing it out at its base until clear
        setp({**ok, 1: 0.0}); b1 = names[1][0]
        best_ = None; idx_ = "finger2-2." + s
        for ang in (15, 30, 45, 60):
            for axv in (Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0))):
                for sg in (1, -1):
                    q_ = Quaternion(axv, math.radians(ang * sg))
                    for tc in (0.6, 0.3, 0.0):                 # also curl the thumb's outer joints over the fist
                        pb[b1].rotation_quaternion = q_
                        for n_ in names[1][1:]: pb[n_].rotation_quaternion = Q0[n_].slerp(Q1[n_], tc)
                        upd()
                        if _finger_hits(ch.rig, s, 1, bvhs) is None:
                            tip_ = ch.rig.matrix_world @ pb[names[1][-1]].tail; d_ = (tip_ - ch.rig.matrix_world @ pb[idx_].head).length
                            if best_ is None or d_ < best_[0]: best_ = (d_, q_.copy(), tc)
        if best_ is not None:
            thumb_out = (best_[1], best_[2])
        if thumb_out is not None: ok[1] = 0.0; hit1[1] = "THUMB_OUT:" + hit1[1][8:]
    finger_out = {}
    for i in [i for i in names if i != 1 and isinstance(hit1.get(i), str) and hit1[i].startswith("UNFIXED")]:
        # (v003) a finger that crosses even straight: swing it a little at its base (spread/lift), keep the clear pose
        # closest to its fist tip so the hand still reads as a grip
        setp({**ok, i: 1.0}); tip0 = ch.rig.matrix_world @ pb[names[i][-1]].tail; b0 = names[i][0]; best_ = None
        for ang in (6, 12, 20, 30):
            for axv in (Vector((1, 0, 0)), Vector((0, 0, 1))):
                for sg in (1, -1):
                    for tc in (1.0, 0.6, 0.3, 0.0):
                        setp({**ok, i: tc}); pb[b0].rotation_quaternion = Q0[b0].slerp(Q1[b0], tc) @ Quaternion(axv, math.radians(ang * sg)); upd()
                        if _finger_hits(ch.rig, s, i, bvhs) is None:
                            d_ = ((ch.rig.matrix_world @ pb[names[i][-1]].tail) - tip0).length
                            if best_ is None or d_ < best_[0]: best_ = (d_, tc, pb[b0].rotation_quaternion.copy())
            if best_ is not None: break
        if best_ is not None:
            ok[i] = best_[1]; finger_out[i] = best_[2]; hit1[i] = "SWUNG:" + hit1[i][8:]
    if bad:
        for _ in range(8):
            mid = {i: 0.5 * (ok[i] + bad[i]) for i in bad}; setp({**ok, **mid})
            for i in list(bad):
                if _finger_hits(ch.rig, s, i, bvhs) is None: ok[i] = mid[i]
                else: bad[i] = mid[i]
    setp(ok)
    for i, q_ in finger_out.items(): pb[names[i][0]].rotation_quaternion = q_
    if finger_out: upd()
    if thumb_out is not None:
        pb[names[1][0]].rotation_quaternion = thumb_out[0]
        for n_ in names[1][1:]: pb[n_].rotation_quaternion = Q0[n_].slerp(Q1[n_], thumb_out[1])
        upd()
    for i in names:
        for n in names[i]: pb[n].keyframe_insert("rotation_quaternion", frame=f)
    FIT_LOG.append((ch.n, s, int(f), {i: round(ok[i], 2) for i in names}, sorted({v for v in hit1.values() if v}), [i for i, v in hit1.items() if isinstance(v, str) and v.startswith("UNFIXED")]))
    return [v[8:] for v in hit1.values() if isinstance(v, str) and v.startswith("UNFIXED:")], bvhs
UNCLIP_LOG = []
def key_fingers(ch, s, f, rots=None, open_extra=()):
    """(v003) fit the fingers; if a finger still crosses a surface even straight (the palm sits too deep), step the hand
    target 4 mm at a time straight away from that surface (nearest-point direction from the palm) and fit again"""
    bad, bvhs = _key_fingers_once(ch, s, f)
    n_ = 0
    while bad and n_ < 10:
        t = dict(bvhs).get(bad[0])
        if t is None: break
        pb = ch.rig.pose.bones; Mw = ch.rig.matrix_world
        palm = sum((Mw @ pb["finger%d-1.%s" % (i, s)].head for i in (2, 3, 4, 5)), Vector()) / 4.0
        nl = t.find_nearest(palm)
        if nl[0] is None: break
        d_ = (palm - nl[0]); d_ = d_.normalized() if d_.length > 1e-6 else nl[1]
        ch.ikw(s, f, Matrix.Translation(d_ * 0.004) @ (Mw @ ch.ik_world(s))); upd()
        bad, bvhs = _key_fingers_once(ch, s, f); n_ += 1
    if n_: UNCLIP_LOG.append((ch.n, s, int(f), n_ * 4, bad))

# ================================================================== PASSENGERS (one model each), awake; react in the myth and at the alarm
PAX = [  # name, row, seat, base head (yaw, pitch, roll), side
    ("PAX5", 6, 1, (5, 6, 0), 0), ("PAX10", 5, 0, (-10, 8, 0), 0), ("PAX6", 6, 3, (-20, 14, -6), -3),
    ("PAX1", 5, 2, (12, 10, 4), 2), ("PAX2", 5, 3, (-15, 18, -8), -4), ("PAX3", 4, 1, (8, 12, 0), 0),
    ("PAX7", 4, 3, (-25, 20, -12), -5), ("PAX8", 3, 3, (20, 16, 8), 3), ("PAX9", 3, 2, (-10, 10, 0), 0)]
SEATED = {}
for (nm, row, si, hd, sd) in PAX:
    ch = C[nm]; sx = SEAT_X[si]; sy = ROW_Y[row]; seat = SEAT(row, si)
    cz = cushion_top(seat, sx, sy - 0.02)
    P = Vector((sx, sy + 0.02, cz + 0.10))
    dz = measure_seat_offset(ch, 1, P, cz, recline=-8.0, side=sd)
    P.z += dz; SEATED[nm] = P
door_c = Vector((-1.79, 1.07, 1.0))
def pax_head_to(ch, f, target, extra_pitch=0.0):
    """yaw/pitch of the head (deg) that looks at `target`, relative to the seated facing (+Y)"""
    fs(f); e = ch.eyes(); d = target - e
    yaw = math.degrees(math.atan2(-d.x, d.y)); pitch = -math.degrees(math.atan2(d.z, d.to_2d().length)) + extra_pitch
    return max(-70, min(70, yaw)), max(-25, min(35, pitch))
for (nm, row, si, hd, sd) in PAX:
    ch = C[nm]; P = SEATED[nm]; ph = random.uniform(0, 6.28); per = random.uniform(200, 260)
    near = nm in ("PAX5", "PAX10", "PAX3")
    # spine: idle breathing; myth (BLOW..REW0): lean + duck toward/away; alarm (B4): turn toward the hero
    for f in keyrange(1, END, 12):
        br = 1.2 * math.sin(2 * math.pi * f / per + ph)
        myth = F_BLOW + 4 <= f <= F_REW0
        side = sd + (-7.0 if myth else 0.0) + (1.8 * math.sin(f * 0.9 + ph) if myth else 0.0)
        flex = (16.0 if myth else 5.0) + br
        sit_keys(ch, f, P, recline=-8.0, side=sd, flex=flex, sside=side, feet=(f == 1 or f >= END - 11))
    # heads
    look_door = Vector((-1.6, 1.07, 1.2))
    for f in keyrange(1, END, 10):
        y_, p_, r_ = hd
        if F_BLOW + 6 <= f <= F_REW0:
            y_, p_ = pax_head_to(ch, f, look_door if (f // 60) % 2 == 0 or near else Vector((-1.2, 3.0, 1.5)))
            y_ += 4 * math.sin(f * 0.7 + ph); r_ = 0
        elif near and F_ALARM + 10 <= f <= F_LEAVE + 60:
            y_, p_ = pax_head_to(ch, f, HERO.eyes() if False else Vector((-1.15, 1.2, 1.55)))
            r_ = 0
        ch.head(f, y_ + 2 * math.sin(f / 90 + ph), p_ + 1.0 * math.sin(2 * math.pi * f / per + ph), r_)
    for s in "LR":
        hand_on_thigh(ch, s, 1, u=0.55 if s == "L" else 0.5, inward=0.3)
        hand_on_thigh(ch, s, END, u=0.55 if s == "L" else 0.5, inward=0.3)
    if nm in ("PAX5", "PAX10", "PAX1"):       # myth: hands up to shield the face from the flying debris, then back to the lap
        fw = Vector((0, 1, 0))
        for s in "LR":
            hand_on_thigh(ch, s, F_BLOW + 2, u=0.55, inward=0.3)
            chest_hand(ch, s, F_BLOW + 16, fw, height=0.10, ahead=0.24, out=0.12, pose="shield")
            chest_hand(ch, s, F_REW0 - 6, fw, height=0.08, ahead=0.24, out=0.12, pose="shield")
            hand_on_thigh(ch, s, F_REW0 + 4, u=0.55, inward=0.3)
    blinks(ch.rig, [f for f in range(int(40 + ph * 20), END, int(per))], close_deg=24)
    key_face(ch.rig, 1, smile=0.0, brow=0.0, jaw=0.0)
    key_face(ch.rig, F_BLOW + 2, brow=0.0, jaw=0.0); key_face(ch.rig, F_BLOW + 10, brow=1.0, jaw=0.45, squint=0.0)
    key_face(ch.rig, F_REW0, brow=1.0, jaw=0.45); key_face(ch.rig, F_REW1, brow=0.0, jaw=0.0)
    if near:
        key_face(ch.rig, F_ALARM + 8, brow=0.0); key_face(ch.rig, F_ALARM + 20, brow=0.9, jaw=0.12)
        key_face(ch.rig, F_LEAVE + 60, brow=0.6, jaw=0.05)
log("passengers seated", len(PAX))

# ================================================================== the DOOR handle (lever swings about X), the door blow-out, the lamps
HPIV = O["DOOR_HandlePivot"]; DROOT = O["DOOR_ROOT"]; HGRIP = O["DOOR_HandleGrip"]
def handle(f, deg):
    HPIV.rotation_euler = (math.radians(deg), 0, 0); HPIV.keyframe_insert("rotation_euler", frame=f)
# myth: already yanking at f1, swings up, door blows out at F_BLOW
for f, d in ((1, 12), (14, 30), (30, 62), (40, 92), (F_BLOW, 100)):
    handle(f, d)
D0 = DROOT.matrix_world.copy()
DROOT.rotation_mode = 'XYZ'
def droot(f, loc, rot):
    DROOT.location = loc; DROOT.rotation_euler = [math.radians(r) for r in rot]
    DROOT.keyframe_insert("location", frame=f); DROOT.keyframe_insert("rotation_euler", frame=f)
L0 = D0.translation.copy()
droot(1, L0, (0, 0, 0)); droot(F_BLOW - 4, L0, (0, 0, 0)); droot(F_BLOW - 2, L0 + Vector((-0.02, 0, 0.01)), (0, 0, 1))
droot(F_BLOW + 4, L0 + Vector((-0.45, -0.05, 0.05)), (4, -6, 8))           # the plug door bursts outward and tumbles away IN view
droot(F_BLOW + 12, L0 + Vector((-1.5, -0.6, 0.1)), (14, -30, 35))
droot(F_BLOW + 24, L0 + Vector((-4.0, -2.6, -0.5)), (35, -75, 85))
droot(F_BLOW + 45, L0 + Vector((-12, -16, -5)), (80, -150, 160))
droot(F_BLOW + 70, L0 + Vector((-30, -60, -22)), (170, -320, 330))
droot(F_SUCK + 40, L0 + Vector((-90, -260, -110)), (420, -720, 700))
# door lamps: green (armed, normal) -> red flashing in the myth and from the reality alarm
LR_ = bpy.data.materials["M_DoorLampRed"].node_tree.nodes["Emission"].inputs["Strength"]
LG_ = bpy.data.materials["M_DoorLampGreen"].node_tree.nodes["Emission"].inputs["Strength"]
MOOD = bpy.data.materials["M_MoodLight"].node_tree.nodes["Emission"].inputs["Color"]
MOODS = bpy.data.materials["M_MoodLight"].node_tree.nodes["Emission"].inputs["Strength"]
def lamps(f, red, green, mood_red):
    LR_.default_value = red; LR_.id_data.keyframe_insert if False else None
    bpy.data.materials["M_DoorLampRed"].node_tree.nodes["Emission"].inputs["Strength"].keyframe_insert("default_value", frame=f)
    LG_.default_value = green; LG_.id_data and None
    bpy.data.materials["M_DoorLampGreen"].node_tree.nodes["Emission"].inputs["Strength"].keyframe_insert("default_value", frame=f)
    MOOD.default_value = (1.0, 0.03, 0.02, 1) if mood_red else (0.65, 0.10, 1.0, 1)
    bpy.data.materials["M_MoodLight"].node_tree.nodes["Emission"].inputs["Color"].keyframe_insert("default_value", frame=f)
def flash(f0, f1, period=24):
    for f in range(f0, f1, period):
        lamps(f, 14.0, 0.0, True); lamps(f + period // 2, 0.4, 0.0, False)
lamps(1, 0.4, 3.0, False)
flash(4, F_REW0, 20)
lamps(F_REW1, 0.4, 3.0, False)
lamps(F_ALARM - 1, 0.4, 3.0, False)
flash(F_ALARM, E("B5") - 30, 24)
lamps(E("B5") - 28, 0.4, 0.0, False); lamps(END, 0.4, 0.0, False)
for m_ in ("M_DoorLampRed", "M_DoorLampGreen", "M_MoodLight"):
    set_interp(bpy.data.materials[m_].node_tree, 'CONSTANT')

# ================================================================== HERO: at the door. Facing the door = yaw -90 (faces -X); his right is +Y.
HYAW = -115.0
HPOS = Vector((-1.22, 0.76, 0.0))
STAND_Z = HERO.H.root_head.z - 0.015
fwH = yaw_vec(HYAW); rtH = Vector((fwH.y, -fwH.x, 0))
def hero_feet(f, spread=0.15, fwd_l=0.0, fwd_r=0.0, base=HPOS, yaw=HYAW, lift=(0.0, 0.0)):
    fw = yaw_vec(yaw); rt = Vector((fw.y, -fw.x, 0))
    HERO.foot("L", f, base.to_2d() - rt.to_2d() * spread + fw.to_2d() * fwd_l, yaw, lift[0])
    HERO.foot("R", f, base.to_2d() + rt.to_2d() * spread + fw.to_2d() * fwd_r, yaw, lift[1])
    for s in "LR":
        fs(f); kn = HERO.wh("lowerleg01." + s); HERO.pole(s, f, kn + fw * 0.5 + UP * 0.1, kind="knee")
def hero_stance(f, flex=18.0, crouch=0.06, lean_side=0.0, twist=0.0, sflex=10.0, pos=None, yaw=HYAW):
    p = (pos or HPOS).copy(); p.z = STAND_Z - crouch
    HERO.root(f, p, yaw=yaw, flex=flex, side=lean_side)
    HERO.spine(f, flex=sflex, twist=twist)
# the grip on the handle (right hand, palm UP under the bar = an underhand lift) and the brace (left palm flat on the door)
handle(REW_TO, 0)        # temp key so grip_rel sees the lever at rest
for f in (1, REW_TO):
    hero_stance(f); hero_feet(f, fwd_l=-0.06, fwd_r=0.06)
fs(REW_TO)
fs(REW_TO); _hax = (HGRIP.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()   # the grip axis: slide the fist off the lever arm
relH = grip_rel(HERO, "R", REW_TO, HGRIP, Vector((0, 0.15, 1.0)).normalized(), finger_dir=Vector((0, 1, 0)), point=HGRIP.matrix_world.translation + _hax * 0.045, back=0.02, radial=True); GF_H = grab_fingers(HERO, "R", REW_TO)
# remove the temp handle key at REW_TO (myth keys own that frame range)
for fc in iter_fcurves(HPIV.animation_data.action):
    for kp in list(fc.keyframe_points):
        if abs(kp.co.x - REW_TO) < 0.5: fc.keyframe_points.remove(kp)
handle(REW_TO, 20)
PROFZ = [(1.70, 0.0), (1.78, 0.45), (1.80, 0.85), (1.76, 1.25), (1.66, 1.55), (1.50, 1.80)]
def prof_x(z):
    for (x0, z0), (x1, z1) in zip(PROFZ[:-1], PROFZ[1:]):
        if z0 <= z <= z1: return x0 + (x1 - x0) * (z - z0) / (z1 - z0)
    return 1.5
def _door_face_x(y, z):
    """x of the cabin-side face of the door panel / wall at (y, z): the brace palm sits there (the wall profile line is ~5 cm
    behind the door panel's inner face, which buried the palm and fingertips in the door)"""
    fs(1); best = None
    for n_ in ("DOOR_Panel", "DOOR_FrameAft", "CAB_SideL"):
        o_ = O[n_]; Mi = o_.matrix_world.inverted()
        org = Mi @ Vector((-1.0, y, z)); dr = (Mi.to_3x3() @ Vector((-1, 0, 0))).normalized()
        hit, loc, nrm, _ = o_.ray_cast(org, dr)
        if hit:
            xw = (o_.matrix_world @ loc).x
            best = xw if best is None else max(best, xw)
    return best if best is not None else -prof_x(z)
BRACE_P = Vector((_door_face_x(0.74, 1.10) + 0.004, 0.74, 1.10))     # low on the near-vertical run of the door: the fingers (pointing up) end below ~1.3 m, where it starts to curve inward
log("brace face x", round(BRACE_P.x, 3), "wall line", round(-prof_x(1.40), 3))
_BR = {}
def brace(f, lift=0.0):
    """his left hand braces on the door's aft assist bar while he yanks (a flat palm on the curved door panel could not lie
    flat within the wrist limits: the fingers ended inside the panel)"""
    BAR_ = O["DOOR_AssistBar"]
    if not _BR:
        _BR["rel"] = grip_rel(HERO, "L", 1, BAR_, Vector((-1.0, 0.2, 0.0)).normalized(), point=BAR_.matrix_world.translation + Vector((0, 0, -0.02)))
        _BR["gf"] = grab_fingers(HERO, "L", 1)
    fs(f); HERO.ikw("L", f, BAR_.matrix_world @ _BR["rel"])
    sh = HERO.wh("upperarm01.L"); HERO.pole("L", f, sh - rtH * 0.45 - UP * 0.35)
    key_fingers(HERO, "L", f, _BR["gf"])
for f in (1, F_BLOW):
    hero_stance(f, flex=14.0, sflex=6.0); hero_feet(f, fwd_l=-0.06, fwd_r=0.06)
hero_stance(30, flex=4.0, crouch=0.02, sflex=-4.0)                        # the yank: rises up
hold(HERO, "R", HGRIP, relH, 1, F_BLOW - 2, step=1)
for f in keyrange(1, F_BLOW - 2, 1):
    fs(f); sh = HERO.wh("upperarm01.R"); HERO.pole("R", f, sh + rtH * 0.40 - UP * 0.35 + fwH * 0.1)
    key_fingers(HERO, "R", f, GF_H, open_extra=("finger5-",))
    brace(f)
# blow-out: the right hand is torn off the handle; he's thrown toward the hole and catches the aft assist bar (left hand)
BAR = O["DOOR_AssistBar"]
fs(F_BLOW + 10)
HANG = Vector((-1.40, 0.70, 0.0)); HANG_YAW = -100.0
for f, fl, sfl, side, cr, tw in ((F_BLOW + 4, 30, 14, -8, 0.10, 10), (F_BLOW + 10, 36, 18, -14, 0.16, 20), (F_BLOW + 22, 30, 14, -12, 0.20, 26)):
    hero_stance(f, flex=fl, crouch=cr, lean_side=side, twist=0, sflex=sfl, pos=HPOS.lerp(HANG, min(1, (f - F_BLOW) / 20)), yaw=HYAW + (HANG_YAW - HYAW) * min(1, (f - F_BLOW) / 20))
hero_feet(F_BLOW + 6, fwd_l=0.10, fwd_r=0.14, base=HPOS.lerp(HANG, 0.4), yaw=-108)
relB = grip_rel(HERO, "L", F_BLOW + 14, BAR, Vector((-1.0, -0.25, 0.0)).normalized(), point=BAR.matrix_world.translation + Vector((0, 0, 0.06)), back=0.03); GF_B = grab_fingers(HERO, "L", F_BLOW + 14)
fs(F_BLOW + 4); HERO.ikw("L", F_BLOW + 6, Matrix.Translation(Vector((0.08, 0.10, 0.02))) @ (BAR.matrix_world @ relB)); apply_pose(HERO.rig, "L", "open_alarm", F_BLOW + 6)
# (v003) the blast tears the brace hand straight OFF the bar, opening (no half-open fist dragged through the bar)
fs(F_BLOW + 1); _bb = O["DOOR_AssistBar"]
HERO.ikw("L", F_BLOW + 1, Matrix.Translation(Vector((1.0, -0.2, 0.0)).normalized() * 0.05) @ (_bb.matrix_world @ _BR["rel"])); apply_pose(HERO.rig, "L", "relaxed", F_BLOW + 1)
# the hang (BLOW+22 .. SUCK): buffeted, feet sliding to the sill, looking back at the cabin, right arm flailing
for f in keyrange(F_BLOW + 22, F_SP0, 6):
    k = (f - F_BLOW) / max(1, (F_SUCK - F_BLOW))
    wob = math.sin(f * 0.55) * 4 + math.sin(f * 1.3) * 2
    hero_stance(f, flex=28 + 6 * k + wob * 0.5, crouch=0.20 + 0.06 * k, lean_side=-10 - 5 * k + wob, twist=wob, sflex=12, pos=HANG + Vector((-0.10 * k, 0, 0)), yaw=HANG_YAW)
for f in keyrange(F_BLOW + 30, F_SP0, 30):
    k = (f - F_BLOW) / max(1, (F_SUCK - F_BLOW))
    hero_feet(f, spread=0.16, fwd_l=0.12 + 0.12 * k, fwd_r=0.18 + 0.14 * k, base=HANG, yaw=HANG_YAW)
hold(HERO, "L", BAR, relB, F_BLOW + 14, F_SP0, step=1)
for f in keyrange(F_BLOW + 14, F_SP0, 1):
    fs(f); sh = HERO.wh("upperarm01.L"); HERO.pole("L", f, sh - rtH * 0.45 - UP * 0.30 - fwH * 0.2)
    key_fingers(HERO, "L", f, GF_B)
fwB = Vector((-0.25, 0.97, 0)).normalized()                                # flailing right arm: reaching forward along the cabin, to his right
for i, f in enumerate(keyrange(F_BLOW, F_SP0, 18)):
    chest_hand(HERO, "R", f, fwB, height=0.12 + 0.10 * math.sin(i * 1.7), ahead=0.30 + 0.05 * math.sin(i * 2.3), out=0.02, pose="open_alarm")   # flailing, clear of the wall
for f in keyrange(F_BLOW + 4, F_SP0, 8):
    HERO.head(f, -62 + 8 * math.sin(f * 0.21), -8 + 6 * math.sin(f * 0.37), 0)
# sucked out (SP0 .. REW0): a medium shot: he is spread across the doorway, one hand on each jamb, his legs sucked out
# of the hole and whipping in the slipstream, screaming toward the cabin. (No fall: the rewind takes it back.)
JA, JF = O["DOOR_FrameAft"], O["DOOR_FrameFwd"]
def jamb_pt(o, z):
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector((sum(v.x for v in bb) / 8, sum(v.y for v in bb) / 8, z))
SP = Vector((-1.66, 1.03, STAND_Z - 0.10))
for f in keyrange(F_SP0, F_REW0, 4):
    u = smooth((f - F_SP0) / 26.0); w1 = math.sin(f * 0.9); w2 = math.sin(f * 1.7 + 1.0)
    p = Vector((HANG.x, HANG.y, STAND_Z - 0.26)).lerp(SP, u)
    HERO.root(f, p, yaw=HANG_YAW + (-90 - HANG_YAW) * u, flex=(30 * (1 - u)) + u * (-14 + 3 * w1), side=4 * w2 * u)
    HERO.spine(f, flex=12 * (1 - u) + u * (-6 + 2 * w2), twist=0, side=3 * w1 * u)
    HERO.head(f, -58 + 6 * w1, -6 + 3 * w2, 0)
    for s_, sg in (("L", -1), ("R", 1)):
        xy = (p.x - 0.80 * u + 0.05 * w1 * sg, p.y + sg * 0.13 + 0.04 * w2)
        HERO.foot(s_, f, xy, -90, lift=max(0.0, (0.86 - HERO.H.ankle[s_].z) * u + 0.06 * w2 * u), pitch=-40 * u)
        fs(f); kn = HERO.wh("lowerleg01." + s_); HERO.pole(s_, f, kn + UP * 0.6 + Vector((-0.2, 0, 0)), kind="knee")
fs(F_SP0 + 14)
# (v002) his LEFT hand keeps its grip on the aft assist bar through the spread: on the aft jamb the wrist limit turned the
# hand into the jamb as his body was pulled out (fingers inside the frame). The bar is right beside the jamb.
_jfy = min((JF.matrix_world @ Vector(c)).y for c in JF.bound_box)   # the face toward the hole (its bbox centre is inside the wall)
relJF = grip_rel(HERO, "R", F_SP0 + 10, JF, Vector((0, 1.0, -0.1)).normalized(), finger_dir=Vector((1, 0, 0)), point=Vector((-1.79, _jfy - 0.03, 1.32)), back=0.02); GF_JF = grab_fingers(HERO, "R", F_SP0 + 10)
hold(HERO, "L", BAR, relB, F_SP0, F_REW0, step=1)
hold(HERO, "R", JF, relJF, F_SP0 + 10, F_REW0, step=1)
apply_pose(HERO.rig, "R", "relaxed", F_SP0 + 6)   # reaching for the jamb: open hand (a fitted fist in the air read as a claw)
for f in keyrange(F_SP0 + 14, F_REW0, 1):
    for s_, sg in (("L", -1), ("R", 1)):
        fs(f); sh = HERO.wh("upperarm01." + s_); HERO.pole(s_, f, sh + Vector((0.35, sg * 0.15, -0.35)))
        key_fingers(HERO, s_, f, GF_B if s_ == "L" else GF_JF)
log("IK err mm HERO jambs", ik_err(HERO, "L", [F_SP0 + 20, F_SUCK, F_REW0]) if 'ik_err' in globals() else None)
key_face(HERO.rig, 1, brow=-0.6, squint=0.5, jaw=0.0)
key_face(HERO.rig, 30, brow=-0.9, squint=0.7, jaw=0.08)
key_face(HERO.rig, F_BLOW + 6, brow=1.0, squint=0.0, jaw=0.55)
for f in keyrange(F_BLOW + 20, F_SP0, 10):                          # the hang: screaming, gasping against the wind
    key_face(HERO.rig, f, brow=0.9 + 0.1 * math.sin(f * 0.3), squint=0.25 + 0.2 * math.sin(f * 0.17), jaw=0.45 + 0.25 * abs(math.sin(f * 0.11)))
key_face(HERO.rig, F_SP0, brow=1.0, jaw=0.5); key_face(HERO.rig, F_SUCK, brow=1.0, jaw=0.7)
key_face(HERO.rig, F_REW0, brow=1.0, jaw=0.7)

# ================================================================== myth debris: torn toward the hole and out (staggered over B1-B2)
DEB = [o for o in O if o.name.startswith("DEB_")]
REST = {"DEB_pillow": None}
# place the rest spots that collided with people: pillows on the empty seats, the blanket on the aisle floor
fix_spots = {"DEB_pillow": [(-1.12, ROW_Y[6] + 0.05, 0.56), (1.12, ROW_Y[4] + 0.05, 0.56), (-1.12, ROW_Y[4] + 0.05, 0.56)]}
k_p = 0
for o in DEB:
    if o.name.startswith("DEB_pillow"):
        o.location = fix_spots["DEB_pillow"][k_p % 3]; o["rest"] = list(o.location); k_p += 1
    if o.name.startswith("DEB_blanket"):
        o.location = (0.25, -1.6, 0.012); o.scale = (0.65, 0.65, 0.65); o["rest"] = list(o.location)
    if o.name.startswith("DEB_mag"):
        o.location.z = 0.012; o.location.x = o.location.x * 0.0 + (-0.12 + 0.24 * random.random()); o["rest"] = list(o.location)
random.seed(11)
HOLE = Vector((-1.85, 1.07, 0.95))
for i, o in enumerate(sorted(DEB, key=lambda o: (Vector(o["rest"]) - HOLE).length)):
    p0 = Vector(o["rest"]); o.rotation_mode = 'XYZ'
    d0 = (p0 - HOLE).length
    t0 = F_BLOW + 2 + int(d0 * 9) + (0 if i % 3 else random.randint(0, 220))
    t0 = min(t0, F_SUCK - 30)
    dur = max(10, int(d0 * 8))
    o.location = p0; o.rotation_euler = (0, 0, 0)
    o.keyframe_insert("location", frame=1); o.keyframe_insert("rotation_euler", frame=1)
    o.keyframe_insert("location", frame=t0); o.keyframe_insert("rotation_euler", frame=t0)
    mid = p0.lerp(HOLE, 0.5) + Vector((0, 0, 0.25 + 0.3 * random.random())) + Vector((0, random.uniform(-0.3, 0.3), 0))
    path = [(t0 + 3, p0 + Vector((0, 0, 0.16))), (t0 + max(dur * 0.5, 6), mid), (t0 + dur, HOLE + Vector((0, random.uniform(-0.3, 0.3), random.uniform(-0.4, 0.5)))),
            (t0 + dur + 8, HOLE + Vector((-4.0, -3.0 - 2 * random.random(), -1.0 - random.random()))),
            (t0 + dur + 30, HOLE + Vector((-14.0, -16.0, -6.0)))]
    rot = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))) * 14
    for (ff, pp) in path:
        o.location = pp; o.rotation_euler = rot * ((ff - t0) / (dur + 30)); o.keyframe_insert("location", frame=int(ff)); o.keyframe_insert("rotation_euler", frame=int(ff))
    vis(o, 1, True); vis(o, int(t0 + dur + 32), False); vis(o, F_REW0, False)
    o["myth"] = [t0, t0 + dur + 32]
# oxygen masks: drop and swing toward the hole
for r in [o for o in O if o.name.startswith("MASK_root")]:
    cup_ = O[r["cup"]]; tube = O[r["tube"]]
    vis(cup_, 1, False); vis(tube, 1, False); vis(cup_, F_BLOW + 6, True); vis(tube, F_BLOW + 6, True)
    vis(cup_, F_REW0, True); vis(tube, F_REW0, True)
    for f, drop, sw in ((F_BLOW + 6, 0.02, 0), (F_BLOW + 14, 0.50, 10), (F_BLOW + 30, 0.46, -18), (F_REW0, 0.46, -22)):
        cup_.location = (0, 0, -drop); cup_.keyframe_insert("location", frame=f)
        tube.scale = (1, 1, max(0.02, drop / 0.02)); tube.location = (0, 0, -drop / 2); tube.keyframe_insert("scale", frame=f); tube.keyframe_insert("location", frame=f)
        r.rotation_euler = (math.radians(sw * 0.3), math.radians(-sw), 0); r.keyframe_insert("rotation_euler", frame=f)
    for f in keyrange(F_BLOW + 30, F_REW0, 9):
        r.rotation_euler = (math.radians(4 * math.sin(f * 0.8)), math.radians(-22 + 6 * math.sin(f * 0.6)), 0); r.keyframe_insert("rotation_euler", frame=f)
# decompression fog: bursts from the seams just before the door goes, fills the cabin, thins
FOG = sorted([o for o in O if o.name.startswith("FOG_")], key=lambda o: o.name)
for i, o in enumerate(FOG):
    p0 = o.location.copy()
    for f, s_, dp in ((1, 0.01, 0), (F_BLOW - 8 + i, 0.20, 0), (F_BLOW + 4 + i, 0.8, 0.2), (F_BLOW + 30 + 3 * i, 1.2, 0.8), (F_BLOW + 70 + 4 * i, 0.01, 1.6)):
        o.scale = (s_, s_, s_); o.location = p0 + Vector((-dp * 1.5, 0, 0.1 * dp)); o.keyframe_insert("scale", frame=f); o.keyframe_insert("location", frame=f)
    vis(o, 1, True); vis(o, F_BLOW + 92 + 4 * i, False)

# ================================================================== REWIND: every myth channel played backwards fast (F_REW0 -> F_REW1 = myth SUCK..REW_TO)
def rew_src(f):
    u = (f - F_REW0) / (F_REW1 - F_REW0); u = u * u * (3 - 2 * u)
    return F_REW0 + (REW_TO - F_REW0) * u
REW_IDS = [HERO.rig, DROOT, HPIV] + DEB + FOG + [o for o in O if o.name.startswith(("MASK_", "PAX"))] + \
          [C[n].rig for n in C if n.startswith("PAX")]
REW_IDS += [bpy.data.materials[m_].node_tree for m_ in ("M_DoorLampRed", "M_DoorLampGreen", "M_MoodLight")]
seen_ = set()
for idb in REW_IDS:
    if idb is None or idb.name in seen_: continue
    seen_.add(idb.name)
    ad = idb.animation_data
    if not ad or not ad.action: continue
    fcs = list(iter_fcurves(ad.action))
    samples = {}
    for fc in fcs:
        samples[fc] = [(f, fc.evaluate(rew_src(f))) for f in range(F_REW0 + 1, F_REW1 + 1, 1)]   # (v003) every frame: no blended in-between hand poses
    for fc, smp in samples.items():
        for kp in list(fc.keyframe_points):
            if F_REW0 < kp.co.x <= F_REW1 + 0.5: fc.keyframe_points.remove(kp)
        for f, v in smp:
            k = fc.keyframe_points.insert(f, v, options={'FAST'}); k.interpolation = 'LINEAR'
        fc.update()
log("rewind channels done", len(seen_))
# from F_REW1 on: reality. Close the myth state explicitly for the debris (rest, visible), masks (stowed), fog (gone).
for o in DEB:
    o.location = Vector(o["rest"]); o.rotation_euler = (0, 0, 0); o.keyframe_insert("location", frame=F_REW1); o.keyframe_insert("rotation_euler", frame=F_REW1)
    vis(o, F_REW1, True)
for r in [o for o in O if o.name.startswith("MASK_root")]:
    vis(O[r["cup"]], F_REW1, False); vis(O[r["tube"]], F_REW1, False)
for o in FOG: vis(o, F_REW1, False)
droot(F_REW1, L0, (0, 0, 0))

# ================================================================== HERO reality (B3 .. B5): he heaves and the door won't budge; the FA stops him
R0 = F_REW1
PULLS = [(R0 + 20, R0 + 70), (R0 + 110, R0 + 165), (S("B3", 4.6), S("B3", 5.6)), (S("B3", 6.6), S("B3", 7.5)), (S("B3", 8.2), S("B3", 9.0)),
         (S("B4", 0.2), S("B4", 1.6))]
PULLS = [(a_, b_) for a_, b_ in PULLS if b_ < F_GRAB - 10]
def heave_u(f):
    for a_, b_ in PULLS:
        if a_ <= f <= b_:
            u = (f - a_) / (b_ - a_); return math.sin(math.pi * u) ** 0.7
    return 0.0
F_REL = F_GRAB - 14                       # he lets go of the lever as she arrives and turns to her
def yh(f): return HYAW + (-135.0 - HYAW) * smooth((f - F_REL) / 45.0)
for f in keyrange(R0, END, 4):
    h = heave_u(f) if f < F_REL else 0.0
    after = f > F_REL
    hero_stance(f, flex=(12.0 - 8 * h) if not after else 6.0, crouch=(0.07 + 0.03 * h) if not after else 0.03,
                lean_side=1.5 * math.sin(f * 0.11), twist=-4 * h, sflex=(8.0 - 10 * h) if not after else 3.0 + 1.2 * math.sin(f / 37.0), yaw=yh(f))
    if f <= F_GRAB + 40: handle(f, 20 + 7 * h + 1.2 * math.sin(f * 2.1) * h)
    if not after: HERO.head(f, -14 + 6 * h + 3 * math.sin(f / 50), -12 - 6 * h, 4 * h)
    else: HERO.head(f, -22 + 4 * math.sin(f / 23.0), 8, 0)
for f in keyrange(R0, F_REL, 40): hero_feet(f, fwd_l=-0.06, fwd_r=0.06)
hero_feet(F_REL, fwd_l=-0.06, fwd_r=0.06)
hero_feet(F_REL + 18, fwd_l=-0.04, fwd_r=0.04, yaw=yh(F_REL + 18), lift=(0.0, 0.05))
hero_feet(F_REL + 36, fwd_l=-0.03, fwd_r=0.03, yaw=yh(F_REL + 36), lift=(0.05, 0.0))
hero_feet(F_REL + 50, fwd_l=-0.02, fwd_r=0.02, yaw=yh(F_REL + 50)); hero_feet(END, fwd_l=-0.02, fwd_r=0.02, yaw=yh(END))
hold(HERO, "R", HGRIP, relH, R0, F_REL, step=1)
for f in keyrange(R0, F_REL, 1):
    fs(f); sh = HERO.wh("upperarm01.R"); HERO.pole("R", f, sh + rtH * 0.40 - UP * 0.35 + fwH * 0.1)
    key_fingers(HERO, "R", f, GF_H, open_extra=("finger5-",))
for f in keyrange(R0, F_REL, 1): brace(f, lift=0.0)
fs(F_REL); _Mg = HERO.rig.matrix_world @ HERO.ik_world("R"); _gax = (HGRIP.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
if _gax.x < 0: _gax = -_gax                                  # toward the free end (the lever arm is at -x, by the wall)
HERO.ikw("R", F_REL + 5, Matrix.Translation(_gax * 0.13) @ _Mg)  # (v003) he lets go: the closed fist slides off the free end of the grip
for f in range(F_REL + 1, F_REL + 13): key_fingers(HERO, "R", f)   # fitted every frame while the fist leaves the grip; it opens on the way to her (F_REL+14)
for f in (F_REL + 14, F_REL + 40, END):
    fw_ = yaw_vec(yh(f)); hang_hand(HERO, "L", f, fw_, swing=0.04, out=0.10)
# right forearm raised at his waist as he turns to her: she wraps it there, in the shot (it would hang out of frame)
for f in (F_REL + 14, F_REL + 40, F_LEAVE + 20):
    chest_hand(HERO, "R", f, yaw_vec(yh(f)), height=-0.10, ahead=0.34, out=0.16, pose="relaxed")
for f in (F_LEAVE + 50, END):
    hang_hand(HERO, "R", f, yaw_vec(yh(f)), swing=0.08, out=0.12)
for f in keyrange(R0, F_REL, 6):
    h = heave_u(f)
    key_face(HERO.rig, f, brow=-0.4 - 0.6 * h, squint=0.2 + 0.7 * h, jaw=0.02 + 0.04 * (1 - h))
key_face(HERO.rig, F_REL + 10, brow=0.6, squint=0.0, jaw=0.10); key_face(HERO.rig, F_GRAB + 40, brow=0.4, squint=0.0, jaw=0.04)
key_face(HERO.rig, F_LEAVE, brow=0.2, jaw=0.02); key_face(HERO.rig, END, brow=0.2, jaw=0.02)
blinks(HERO.rig, [R0 + 90, S("B3", 3.2), S("B3", 6.0), S("B3", 9.5), S("B4", 2.4), S("B5", 1.0), S("B5", 3.2)])

# ================================================================== FLIGHT ATTENDANT (PAX4): from the forward galley to his right side, grips his forearm
FA_START = Vector((0.20, 1.72, 0.0)); FA_STAND = Vector((-0.95, 1.22, 0.0))
FA_Z = FA.H.root_head.z - 0.015
def fa_pos(f):
    u = smooth(max(0.0, min(1.0, (f - F_FA0) / (F_GRAB - 12 - F_FA0)))); p = FA_START.lerp(FA_STAND, u); return Vector((p.x, p.y, 0.0))
FA_YAW0, FA_YAW1 = -62.0, -45.0         # walking toward the door (-X, aft a little), then turned to him
vis_fa = FA.rig
for f in (1, F_FA0 - 1):
    FA.root(f, Vector((0.20, 1.72, FA_Z)), yaw=FA_YAW0, flex=2)
    FA.foot("L", f, (0.17, 1.62), FA_YAW0); FA.foot("R", f, (0.23, 1.82), FA_YAW0)
    hang_hand(FA, "L", f, yaw_vec(FA_YAW0)); hang_hand(FA, "R", f, yaw_vec(FA_YAW0))
FA.H.walk(fa_pos, lambda f: FA_YAW0 + (FA_YAW1 - FA_YAW0) * smooth((f - F_FA0) / max(1, F_GRAB - 12 - F_FA0)), F_FA0, F_GRAB - 12, stride=0.55, lift=0.06)
for f in keyrange(F_GRAB - 12, END, 20):
    FA.root(f, Vector((FA_STAND.x, FA_STAND.y, FA_Z - 0.01)), yaw=FA_YAW1, flex=2)
    FA.spine(f, flex=1, twist=0)
FA.foot("L", F_GRAB - 10, FA_STAND.to_2d() + Vector((-0.10, -0.06)), FA_YAW1); FA.foot("R", F_GRAB - 10, FA_STAND.to_2d() + Vector((0.08, 0.08)), FA_YAW1)
FA.foot("L", END, FA_STAND.to_2d() + Vector((-0.10, -0.06)), FA_YAW1); FA.foot("R", END, FA_STAND.to_2d() + Vector((0.08, 0.08)), FA_YAW1)
for f in keyrange(F_FA0, F_GRAB - 14, 16):
    hang_hand(FA, "L", f, yaw_vec(FA_YAW0), swing=0.05 * math.sin(f * 0.3)); hang_hand(FA, "R", f, yaw_vec(FA_YAW0), swing=-0.05 * math.sin(f * 0.3))
# her left hand on his right forearm: a helper sleeve ring following his forearm bone (rendered invisible)
bpy.ops.mesh.primitive_cylinder_add(radius=0.052, depth=0.16, vertices=24)
SLV = bpy.context.active_object; SLV.name = "FX_ForearmGripHelper"; SLV.hide_render = True
SLV.rotation_mode = 'QUATERNION'
def sleeve_at(f):
    fs(f); a_ = HERO.wh("lowerarm01.R"); b_ = Wt(HERO.rig, "lowerarm02.R")
    c_ = a_.lerp(b_, 0.62); q = Vector((0, 0, 1)).rotation_difference(b_ - a_)
    SLV.location = c_; SLV.rotation_quaternion = q; SLV.keyframe_insert("location", frame=f); SLV.keyframe_insert("rotation_quaternion", frame=f)
for f in keyrange(F_GRAB - 20, END, 2): sleeve_at(f)
fs(F_GRAB)
_sd = (SLV.matrix_world.translation - FA.wh("upperarm01.R")).normalized()
_cd = (SLV.matrix_world.translation - Vector((-1.52, 1.86, 1.42))).normalized()   # from the B5 camera: her hand wraps on the visible side
relFA = grip_rel(FA, "R", F_GRAB, SLV, (_sd * 0.45 + _cd * 0.55).normalized())
fs(F_GRAB - 14); FA.ikw("R", F_GRAB - 14, Matrix.Translation(Vector((0.10, 0.12, 0.05))) @ (SLV.matrix_world @ relFA)); apply_pose(FA.rig, "R", "shield", F_GRAB - 14)
hold(FA, "R", SLV, relFA, F_GRAB, F_LEAVE + 20, step=2)
for f in keyrange(F_GRAB - 14, F_LEAVE + 20, 20):
    fs(f); sh = FA.wh("upperarm01.R"); fwf = yaw_vec(FA_YAW1); rtf = Vector((fwf.y, -fwf.x, 0)); FA.pole("R", f, sh + rtf * 0.40 - UP * 0.35)
apply_pose(FA.rig, "R", "wrap_grip", F_GRAB + 2, amount=0.85)
fs(F_LEAVE + 40); hang_hand(FA, "R", F_LEAVE + 40, yaw_vec(FA_YAW1), swing=0.10, out=0.08); hang_hand(FA, "R", END, yaw_vec(FA_YAW1), swing=0.06, out=0.08)
# her left hand: palm out "calm down" at chest height, then down
chest_hand(FA, "L", F_GRAB + 10, yaw_vec(FA_YAW1), height=0.02, ahead=0.26, out=0.20, pose="shield")
chest_hand(FA, "L", F_LEAVE, yaw_vec(FA_YAW1), height=0.04, ahead=0.28, out=0.22, pose="shield")
hang_hand(FA, "L", F_LEAVE + 40, yaw_vec(FA_YAW1)); hang_hand(FA, "L", END, yaw_vec(FA_YAW1))
for f in keyrange(1, END, 12):
    tgt = HERO.eyes() if f > F_GRAB - 30 else Vector((-1.2, 1.1, 1.5))
    fs(f); e = FA.eyes(); d = tgt - e
    rel_yaw = math.degrees(math.atan2(-d.x, d.y)) - (FA_YAW1 if f > F_GRAB - 12 else FA_YAW0) + 180
    while rel_yaw > 180: rel_yaw -= 360
    while rel_yaw < -180: rel_yaw += 360
    FA.head(f, max(-45, min(45, rel_yaw)) if f > F_FA0 else 0, 6, 0)
key_face(FA.rig, 1, brow=0.0); key_face(FA.rig, F_FA0 + 10, brow=-0.25, jaw=0.0); key_face(FA.rig, F_GRAB + 20, brow=-0.35, jaw=0.06)
key_face(FA.rig, F_LEAVE, brow=-0.15, jaw=0.02, smile=0.05)
blinks(FA.rig, [F_FA0 + 30, F_GRAB + 60, F_LEAVE + 40])
# before she enters she is out of shot in the galley; hidden until B4 so no frame ever shows her idle
for o in [FA.rig] + [c for c in FA.rig.children]:
    vis(o, 1, False); vis(o, F_REW1, True)
for f in keyrange(1, F_FA0 - 1, 12):
    FA.spine(f, flex=3 + 1.2 * math.sin(2 * math.pi * f / 230), twist=6 * math.sin(f / 170.0))

# ================================================================== COCKPIT: captain radios (headset), right hand to the throttles; FO turns to him
PS_L, PS_R = O["PSEAT_L"], O["PSEAT_R"]
for ch, seat, x in ((CAPT, PS_L, -0.56), (FO, PS_R, 0.56)):
    cz = cushion_top(seat, x, 3.98); P = Vector((x, 4.02, cz + 0.10))
    P.z += measure_seat_offset(ch, 1, P, cz, recline=-6.0, feet_fwd=0.58, feet_w=0.12)
    ch.seatP = P
    for f in keyrange(1, END, 16):
        br = 1.0 * math.sin(2 * math.pi * f / 220 + x)
        sit_keys(ch, f, P, recline=-6.0, flex=6 + br, twist=0, feet_fwd=0.58, feet_w=0.12, feet=(f == 1 or f >= END - 15))
GRIP = {"L": O["YOKE_gripLL"], "R": O["YOKE_gripLR"]}
# the yokes bank left for the diversion (keyed BEFORE the hands are held, so the hands follow the grips)
for f, r in ((1, 0), (S("B6", 2.6), 0), (S("B6", 3.4), -14), (S("B7", 2.0), -10), (END, 0)):
    for t in "LR":
        O["YOKE_wheel" + t].rotation_euler = (0, math.radians(r), 0); O["YOKE_wheel" + t].keyframe_insert("rotation_euler", frame=f)
relC = grip_rel(CAPT, "L", 1, GRIP["L"], Vector((1, 0.15, 0)).normalized()); GF_CL = grab_fingers(CAPT, "L", 1)
hold(CAPT, "L", GRIP["L"], relC, 1, END, step=1)
relT = grip_rel(CAPT, "R", 1, GRIP["R"], Vector((-1, 0.15, 0)).normalized()); GF_CR = grab_fingers(CAPT, "R", 1)
# (throttles stay put: no hand on them)
hold(CAPT, "R", GRIP["R"], relT, 1, END, step=1)
for s in "LR":
    for f in (1, END):
        fs(f); sh = CAPT.wh("upperarm01." + s); sg = -1 if s == "L" else 1
        CAPT.pole(s, f, sh + Vector((sg * 0.40, 0.05, -0.45)))
for f in keyrange(1, END, 1):
    key_fingers(CAPT, "L", f, GF_CL); key_fingers(CAPT, "R", f, GF_CR)
# talking on the radio: jaw flaps over B6 words, head small nods, eyes forward then to the FO
for f in keyrange(1, END, 8):
    talk = S("B6", 0.6) <= f <= S("B6", 4.6)
    key_face(CAPT.rig, f, brow=-0.2 if talk else 0.0, jaw=(0.10 + 0.12 * abs(math.sin(f * 0.55))) if talk else 0.02)
    CAPT.head(f, (-14 if S("B6", 2.0) < f < S("B6", 3.0) else 4) + 2 * math.sin(f / 40), 4 + (3 * math.sin(f * 0.3) if talk else 0), 0)
blinks(CAPT.rig, [S("B6", 1.5), S("B6", 3.5), S("B6", 5.5), F_IN1 + 70, F_OUT2 - 70])
for f in keyrange(F_IN1, F_OUT2 + 10, 8):                       # landing: eyes on the runway, a firm nod
    key_face(CAPT.rig, f, brow=-0.35, squint=0.35, jaw=0.03)
    nod = 7.0 * math.sin(math.pi * min(1, max(0, (f - (F_OUT2 - 110)) / 40.0)))
    CAPT.head(f, 2 + 1.5 * math.sin(f / 30), 6 + nod, 0)
relF = {}
for s in "LR": hand_on_thigh(FO, s, 1, u=0.55); hand_on_thigh(FO, s, END, u=0.55)
for f in keyrange(1, END, 10):
    look = S("B6", 1.0) < f < S("B6", 3.8)
    FO.head(f, 40 if look else 2, 6 + (4 * math.sin(f * 0.25) if look else 0), 0)
key_face(FO.rig, 1, brow=0.0); key_face(FO.rig, S("B6", 1.2), brow=0.7, jaw=0.04); key_face(FO.rig, S("B6", 4.0), brow=0.0)
blinks(FO.rig, [S("B6", 0.8), S("B6", 2.9), S("B6", 5.0)])
# the captain's headset: band over the head, ear cups, boom mic at the mouth (Child Of the head bone)
fs(1)
hb = CAPT.wh("head"); ht = Wt(CAPT.rig, "head"); upv = (ht - hb).normalized(); eye = CAPT.eyes()
fdir = (eye - hb); fdir = (fdir - upv * fdir.dot(upv)).normalized(); rt_ = fdir.cross(upv).normalized()
M_HS = bpy.data.materials.get("M_Black"); M_HS2 = bpy.data.materials.get("M_Chrome")
hs_parts = []
c0 = eye - fdir * 0.085 + upv * 0.005
for sg in (-1, 1):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.040, depth=0.028, vertices=24, location=c0 + rt_ * sg * 0.088)
    o = bpy.context.active_object; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(rt_)
    bv = o.modifiers.new("b", 'BEVEL'); bv.width = 0.008; bv.segments = 3; o.data.materials.append(M_HS); hs_parts.append(o)
bpy.ops.mesh.primitive_torus_add(major_radius=0.099, minor_radius=0.008, location=c0 + upv * 0.03)
o = bpy.context.active_object; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(fdir)
o.data.materials.append(M_HS); hs_parts.append(o)
bpy.context.view_layer.update()
# keep only the upper half of the band
bm_ = bmesh.new() if False else None
import bmesh as _bm
bm2 = _bm.new(); bm2.from_mesh(o.data)
kill = [v for v in bm2.verts if (o.matrix_world @ v.co - c0).dot(upv) < 0.02]
_bm.ops.delete(bm2, geom=kill, context='VERTS'); bm2.to_mesh(o.data); bm2.free()
mouth = eye - upv * 0.085 + fdir * 0.035
boom_a = c0 + rt_ * (-0.10) - upv * 0.01; boom_b = mouth + fdir * 0.02 + rt_ * (-0.035)
bpy.ops.mesh.primitive_cylinder_add(radius=0.004, depth=(boom_b - boom_a).length, vertices=10, location=(boom_a + boom_b) / 2)
o = bpy.context.active_object; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(boom_b - boom_a)
o.data.materials.append(M_HS); hs_parts.append(o)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.011, location=boom_b)
o = bpy.context.active_object; o.data.materials.append(M_HS); hs_parts.append(o)
bpy.ops.object.select_all(action='DESELECT')
for o in hs_parts: o.select_set(True)
bpy.context.view_layer.objects.active = hs_parts[0]; bpy.ops.object.join()
HSET = bpy.context.active_object; HSET.name = "CAPT_Headset"
for cc in list(HSET.users_collection): cc.objects.unlink(HSET)
bpy.data.collections["COCKPIT"].objects.link(HSET)
cn = HSET.constraints.new('CHILD_OF'); cn.target = CAPT.rig; cn.subtarget = "head"
fs(1); cn.inverse_matrix = (CAPT.rig.matrix_world @ CAPT.rig.pose.bones["head"].matrix).inverted()

def ik_err(ch, s_, frames):
    out = []
    for f in frames:
        fs(f); out.append(round((ch.wh("wrist." + s_) - (ch.rig.matrix_world @ ch.rig.pose.bones["IK_hand." + s_].head)).length * 1000))
    return out
log("IK err mm HERO L brace bar", ik_err(HERO, "L", [1, 30, R0 + 40, S("B3", 7), F_REL - 2]))
log("IK err mm HERO R lever", ik_err(HERO, "R", [1, 20, 40, F_REW1 + 30, S("B3", 3), S("B3", 7), F_GRAB]))
log("IK err mm HERO L bar", ik_err(HERO, "L", list(range(F_BLOW + 14, F_SUCK, 40))))
log("IK err mm FA R forearm", ik_err(FA, "R", list(range(F_GRAB, F_LEAVE + 20, 20))))
log("IK err mm HERO jambs", ik_err(HERO, "L", [F_SP0 + 20, F_SUCK, F_REW0 - 2]), ik_err(HERO, "R", [F_SP0 + 20, F_SUCK, F_REW0 - 2]))
log("IK err mm CAPT", ik_err(CAPT, "L", [1, 1900, END]), ik_err(CAPT, "R", [1, 1900, END]))
# rim light behind the man (warm sunset spill from the aft cabin windows) and a cool fill from the galley
for nm_, loc_, col_, en_ in (("L_RimHero", (-1.05, -0.35, 1.95), (1.0, 0.55, 0.30), 70.0), ("L_FillCool", (-0.6, 2.2, 1.6), (0.45, 0.65, 1.0), 25.0)):
    Ld = bpy.data.lights.new(nm_, 'AREA'); Ld.energy = en_; Ld.color = col_; Ld.size = 0.5
    Lo = bpy.data.objects.new(nm_, Ld); bpy.data.collections["DOOR"].objects.link(Lo); Lo.location = loc_
    Lo.rotation_mode = 'QUATERNION'; Lo.rotation_quaternion = (Vector((-1.25, 0.85, 1.45)) - Vector(loc_)).to_track_quat('-Z', 'Y')
    Lo.visible_camera = False; Lo.visible_glossy = False
# ================================================================== the pressure arrows (B3 cutaway): grow, pulse outward, shrink
ARW = [o for o in O if o.name.startswith("ARW_")]
for o in ARW:
    base = Vector(o["base"]); d = Vector(o["dir"]); kind = o["kind"]
    t_in = F_TOP - 40 + (0 if kind == "wall" else 15 if kind == "door" else 30) + int(random.uniform(0, 15))
    t_out = F_DOWN - 24 + (30 if kind == "door" else 0) + int(random.uniform(0, 10))
    sc_ = 1.0
    keys_ = [(1, 0.001), (t_in, 0.001), (t_in + 14, sc_), (t_out, sc_), (t_out + 14, 0.001)]
    for f, s_ in keys_:
        o.scale = (s_, s_, s_); o.keyframe_insert("scale", frame=f)
    for f in keyrange(t_in, t_out + 14, 6):
        amp = 0.05 if kind == "door" else 0.03
        o.location = base + d * amp * (0.5 + 0.5 * math.sin(2 * math.pi * f / 40 + base.y * 2)); o.keyframe_insert("location", frame=f)
    vis(o, 1, False); vis(o, t_in, True); vis(o, t_out + 15, False)

# ================================================================== visibility of the sets: cutaway top, interior vs exterior
CUT = list(bpy.data.collections["CUTAWAY_TOP"].objects) + [O[n] for n in ("CAB_MoodL", "CAB_MoodR", "DOOR_FrameTop", "DOOR_LampRed", "DOOR_LampGreen")]
CAPS_ = [O["CUT_CapL"], O["CUT_CapR"]]
F_CUT_HIDE = F_RISE0 + 14; F_CUT_SHOW = F_DOWN + 64
for o in CUT:
    vis(o, 1, True); vis(o, F_CUT_HIDE, False); vis(o, F_CUT_SHOW, True)
for o in CAPS_:
    vis(o, 1, False); vis(o, F_CUT_HIDE, True); vis(o, F_CUT_SHOW, False)
INTERIOR = [o for c in ("CABIN", "COCKPIT", "CHARACTERS", "DOOR", "FX", "CUTAWAY_TOP") for o in bpy.data.collections[c].all_objects]
F_EXT = F_WS + 3
for o in INTERIOR:
    if o.animation_data and o.animation_data.action and any(fc.data_path == "hide_render" for fc in iter_fcurves(o.animation_data.action)):
        vis(o, F_EXT, False)
    else:
        vis(o, 1, True); vis(o, F_EXT, False)
for o in list(bpy.data.collections["EXTERIOR"].all_objects):
    vis(o, 1, False); vis(o, F_EXT, True)
# the stand-in engines/pylons under the cabin windows read as plain tubes and sat right under the forward door: removed
for o in [O[n] for n in ("ENGINE_L", "ENGINE_R", "PYLON_L", "PYLON_R")] + [o for o in O if o.name.startswith("ENGINE_lip")]:
    o.animation_data_clear(); o.hide_render = True; o.hide_viewport = True
# the windscreen pane the camera flies through
WSG = O["CK_WSGlass1"]; vis(WSG, 1, True); vis(WSG, F_WS - 6, False)
for o in [o for o in O if o.name.startswith("CK_WSGlass")]:      # the panes mirrored the sun as a white blob on the way out
    vis(o, 1, True); vis(o, F_WS - 40, False)
for n_ in ("L_CockCeil", "L_CockFront", "L_PanelGlow"):     # their reflection in the windscreen read as a white blob
    if n_ in O: O[n_].visible_glossy = False
# the door's status lamps are separate objects: they hung in mid-air in the hole after the blow-out -> gone with the door
for n_ in ("DOOR_LampRed", "DOOR_LampGreen"):
    vis(O[n_], F_BLOW + 1, False); vis(O[n_], F_REW1, True)
for o in [o for o in O if o.name.startswith("CK_WSGlass") and o.type == 'MESH']:
    for ms in o.data.materials:
        if ms and ms.use_nodes and "Principled BSDF" in ms.node_tree.nodes:
            ms.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = max(0.35, ms.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value)
O["CK_Door"].animation_data_clear(); O["CK_Door"].hide_render = True; O["CK_Door"].hide_viewport = True

# ================================================================== the WORLD: cruise (the ground scrolls under the hole), then the descent and the landing
W_ROT, W_POS = O["WORLD_ROT"], O["WORLD_POS"]
EXT_ROOT = O["EXT_ROOT"]; EXT = O["EXT_Airliner"]
fs(1)
# lowest gear point (plane frame) -> the touchdown height of the world
upd(); dg = bpy.context.evaluated_depsgraph_get(); e_ = EXT.evaluated_get(dg); me_ = e_.to_mesh()
wv = [EXT.matrix_world @ v.co for v in me_.vertices]; e_.to_mesh_clear()
gear_z = min(v.z for v in wv); low = [v for v in wv if v.z < gear_z + 0.3 and v.y < -6.0] or [v for v in wv if v.z < gear_z + 0.3]
lowL = [v for v in low if v.x < 0] or low; GEAR_L = sum(lowL, Vector()) / len(lowL); gear_y_m = sum(v.y for v in low) / len(low)
log("gear bottom z", round(gear_z, 3))
W_POS0 = W_POS.location.copy(); W_ROT0 = W_ROT.location.copy()
RWY_Y0 = 6000.0; TD_LOCAL = RWY_Y0 + 380.0
# runway boxes built with the add-location baked into the mesh sit at twice their offset: re-centre them (idempotent)
for o in list(bpy.data.collections["RUNWAY"].objects):
    if o.type != 'MESH' or len(o.data.vertices) == 0 or o.data.users > 1: continue
    cen = sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
    if o.location.length > 50 and (cen - o.location).length < 1e-3 * o.location.length:
        o.data.transform(Matrix.Translation(-cen)); log("runway re-centred", o.name)
# the airfield grass: brighter (it read near-black at dusk) and only shown from the approach (from cruise it was a hard green slab)
_g = bpy.data.materials["M_AirfieldGrass"].node_tree.nodes
for nd in _g:
    if nd.type == 'VALTORGB':
        nd.color_ramp.elements[0].color = (0.20, 0.42, 0.10, 1); nd.color_ramp.elements[1].color = (0.34, 0.58, 0.16, 1)
for nd in bpy.data.materials["M_Asphalt"].node_tree.nodes:            # the asphalt read near-black at dusk: lighter grey so the markings read
    if nd.type == 'VALTORGB':
        nd.color_ramp.elements[0].color = (0.16, 0.16, 0.18, 1); nd.color_ramp.elements[1].color = (0.24, 0.24, 0.26, 1)
_mk = bpy.data.materials["M_RwyMark"].node_tree.nodes["Principled BSDF"]
_mk.inputs["Emission Color"].default_value = (1, 1, 1, 1); _mk.inputs["Emission Strength"].default_value = 0.6
_gp = bpy.data.materials["M_AirfieldGrass"].node_tree.nodes["Principled BSDF"]   # grazing low sun left the grass black: a soft self-glow
_gp.inputs["Emission Color"].default_value = (0.26, 0.50, 0.14, 1); _gp.inputs["Emission Strength"].default_value = 0.35
for o in [o for o in bpy.data.collections["RUNWAY"].objects if o.name.startswith("RWY_L") and o.type == 'MESH']:
    if o.location.x < 0 and TD_LOCAL - 120 < o.location.y < TD_LOCAL + 160: o.hide_render = True   # beside the low touchdown camera
for nd in bpy.data.materials["M_EdgeLight"].node_tree.nodes:      # edge lights flared into glare balls beside the low camera
    if nd.type == 'EMISSION': nd.inputs["Strength"].default_value = 4.0
# speed profile (m/s along -Y for the world): cruise 220, the descent 380 (speed ramp through the clouds), approach 75, rollout
def wspeed(f):
    if f < F_OUT: return 220.0
    if f < F_LOW: return 380.0
    if f < F_TD: return 75.0
    return 75.0 - 30.0 * smooth((f - F_TD) / 120.0)
dist = {}; acc = 0.0
for f in range(1, END + 1): acc += wspeed(f) / 60.0; dist[f] = acc
# world z (W_POS.z): cruise -1300; F_OUT..F_LOW dive through the cloud layer to 120 m; then the approach to the gear on the runway at F_TD
_gr = O["RWY_Grass"]; _gr.scale.x = 80.0 / 700.0          # an airfield strip around the runway, farmland beyond
for f_, h_ in ((1, True), (F_LOW - 90, True), (F_LOW - 89, False)):
    _gr.hide_render = h_; _gr.hide_viewport = h_; _gr.keyframe_insert("hide_render", frame=f_); _gr.keyframe_insert("hide_viewport", frame=f_)
z_keys = [(1, -1300.0), (F_OUT, -1300.0), (F_CLOUD, -900.0), (F_LOW, -40.0), (F_TD - 40, gear_z - 4.0), (F_TD, gear_z - 0.10), (END, gear_z - 0.10)]
zf = pchip(z_keys)
# y: the touchdown point (TD_LOCAL in world-pos space) passes under the main gear (plane y ~ -6) at F_TD
gear_y = gear_y_m
Y_TD = gear_y - TD_LOCAL - W_ROT0.y
log("touchdown: gear y", round(gear_y, 2), "gear z", round(gear_z, 2))
for f in list(range(1, END + 1, 2)) + [END]:
    W_POS.location = (W_POS0.x, Y_TD + (dist[F_TD] - dist[f]) if True else 0, zf(f) - W_ROT0.z)
    W_POS.keyframe_insert("location", frame=f)
set_interp(W_POS, 'LINEAR')
# W_ROT: level in cruise (tiny turbulence), during the exterior the PLANE banks instead (EXT_ROOT), world stays level
for f in range(1, END + 1, 4):
    turb = 0.2 * math.sin(f * 0.05) + 0.12 * math.sin(f * 0.13) if f < F_OUT else 0.0
    W_ROT.rotation_euler = (math.radians(turb), math.radians(turb * 0.6), 0); W_ROT.keyframe_insert("rotation_euler", frame=f)
# the plane's own attitude outside: bank left to divert, level, slight nose-down descent, the flare, the touchdown
EXT_ROOT.rotation_mode = 'XYZ'
ATT = [(1, 0, 0, 0), (F_OUT, 0, 0, 0), (F_OUT + 34, -2, -20, 8), (F_IN1 - 16, 0, 0, 0), (F_OUT2 + 12, 0, 0, 0),   # level while the camera crosses the skin
       (F_OUT2 + 26, -3, 0, 0), (F_TD - 20, 4, 0, 0), (F_TD, 3, 0, 0), (F_TD + 30, 0, 0, 0), (END, 0, 0, 0)]
apx = pchip([(a[0], a[1]) for a in ATT]); arl = pchip([(a[0], a[2]) for a in ATT]); ahd = pchip([(a[0], a[3]) for a in ATT])
for f in keyrange(1, END, 2):
    EXT_ROOT.rotation_euler = (math.radians(apx(f)), math.radians(arl(f)), 0)
    EXT_ROOT.keyframe_insert("rotation_euler", frame=f)
# tyre smoke at the touchdown (fog cards at the main gear, in the world frame so they stay on the runway)
M_SMOKE = bpy.data.materials["M_Fog"].copy(); M_SMOKE.name = "M_TyreSmoke"
M_SMOKE.node_tree.nodes["FOG_ALPHA"].inputs[1].default_value = 3.2
M_SMOKE.node_tree.nodes["Emission"].inputs["Color"].default_value = (0.85, 0.82, 0.80, 1)
random.seed(707)
CAMO = O["CAM_Film"]
for i in range(64):
    bpy.ops.mesh.primitive_plane_add(size=1.0)
    sm = bpy.context.active_object; sm.name = "FX_TyreSmoke%d" % i; sm.data.materials.append(M_SMOKE)
    for cc in list(sm.users_collection): cc.objects.unlink(sm)
    bpy.data.collections["RUNWAY"].objects.link(sm); sm.visible_shadow = False
    sm.parent = W_POS
    bb_ = sm.constraints.new('TRACK_TO'); bb_.target = CAMO; bb_.track_axis = 'TRACK_Z'; bb_.up_axis = 'UP_Y'   # billboards: always face the lens
    row = i // 2                                           # the spinning-up tyres smoke for ~0.7 s, a trail that stays on the runway
    t0 = F_TD - 1 + row * 2
    gy = TD_LOCAL + (dist[min(t0, END)] - dist[F_TD]) + max(0, t0 - END) * 0.75   # rows past the last frame never show
    gx = (GEAR_L.x if i % 2 else -GEAR_L.x) + random.uniform(-0.7, 0.7)
    lp = Vector((gx, gy + random.uniform(-1.0, 1.0), 0.4))
    smax = (10.0 if row < 4 else 5.0 * (1.0 - row / 34.0)) * random.uniform(0.8, 1.15)   # a big contact burst, then a thinning trail
    for f, s_, dy in ((1, 0.01, 0), (t0, 0.01, 0), (t0 + 3, 0.5 * smax, 0), (t0 + 20, 0.85 * smax, -3), (t0 + 50, smax, -6), (t0 + 130, 0.01, -12)):
        sm.location = lp + Vector((0, dy, 0.42 * s_)); sm.scale = (s_, s_, s_)
        sm.keyframe_insert("location", frame=f); sm.keyframe_insert("scale", frame=f)

_fs = bpy.data.lights.new("L_ExtFill", 'SUN'); _fs.energy = 2.2; _fs.color = (1.0, 0.93, 0.86)
_fo = bpy.data.objects.new("L_ExtFill", _fs); bpy.data.collections["EXTERIOR"].objects.link(_fo)
_fo.rotation_mode = 'QUATERNION'; _fo.rotation_quaternion = Vector((0.8, -0.9, -0.5)).normalized().to_track_quat('-Z', 'Y')
try:
    _lk = bpy.data.collections.new("EXT_FillRecv"); [_lk.objects.link(o) for o in bpy.data.collections["EXTERIOR"].all_objects if o.type == 'MESH']
    _fo.light_linking.receiver_collection = _lk
except Exception as e_: log("light linking failed", e_)
HERO_OBJS = [o for o in O if o.name.startswith("HERO")]
for o in HERO_OBJS:
    ad = o.animation_data
    if not (ad and ad.action): continue
    for fc in list(iter_fcurves(ad.action)):
        for i_ in range(len(fc.keyframe_points) - 1, -1, -1):
            if fc.keyframe_points[i_].co.x >= F_SEAT - 1: fc.keyframe_points.remove(fc.keyframe_points[i_], fast=True)
        fc.update()
_hmute = [fc for o in HERO_OBJS if o.animation_data and o.animation_data.action for fc in iter_fcurves(o.animation_data.action) if fc.data_path in ("hide_viewport", "hide_render")]
for fc in _hmute: fc.mute = True                                  # hidden rigs are not evaluated: unhide while posing the seat
for o in HERO_OBJS: o.hide_viewport = False
HSEAT_X = SEAT_X[0]; HSEAT_Y = ROW_Y[4]; hseat = SEAT(4, 0)
hcz = cushion_top(hseat, HSEAT_X, HSEAT_Y - 0.02)
HP = Vector((HSEAT_X, HSEAT_Y + 0.02, hcz + 0.10))
HP.z += measure_seat_offset(HERO, F_SEAT, HP, hcz, recline=-12.0, side=0)
for f in keyrange(F_SEAT, END, 10):
    rel_ = smooth((f - (F_IN2 + 25)) / 45.0)                       # he sinks back into the seat, the tension going out of him
    sit_keys(HERO, f, HP, recline=-12.0 - 6.0 * rel_, side=0, flex=6.0 - 4.0 * rel_ + 1.2 * math.sin(f / 21.0), sside=0, feet=(f in (F_SEAT, END)))
    HERO.head(f, 22 - 6 * rel_, 4 - 12 * rel_ + 1.5 * math.sin(f / 17.0), 2 * rel_)   # toward the window, then head back
for s_ in "LR":
    hand_on_thigh(HERO, s_, F_SEAT, u=0.55 if s_ == "L" else 0.5, inward=0.3)
    hand_on_thigh(HERO, s_, END, u=0.55 if s_ == "L" else 0.5, inward=0.3)
key_face(HERO.rig, F_SEAT, brow=0.3, jaw=0.04)
# relief, played on the eyes and breath (the bone 'smile' reads as a grimace on this face): wide-eyed, a long
# eyes-closed exhale as he sinks back, then the eyes open calm, mouth closed
key_face(HERO.rig, F_IN2 + 10, brow=0.45, jaw=0.04)
key_face(HERO.rig, F_IN2 + 40, brow=0.25, jaw=0.12)                          # the long exhale
key_face(HERO.rig, F_IN2 + 75, brow=0.0, jaw=0.0)
key_face(HERO.rig, END, brow=0.05, jaw=0.0)
eyes_closed(HERO.rig, F_IN2 + 38, F_IN2 + 92, ramp=10)
blinks(HERO.rig, [F_IN2 + 18, F_IN2 + 140])
for fc in _hmute: fc.mute = False
log("unclip", len(UNCLIP_LOG), UNCLIP_LOG[:40])
log("finger fit", len(FIT_LOG), "thumb_out", sum(1 for e in FIT_LOG if any(str(x).startswith("THUMB_OUT") for x in e[4])), "unfixed", [(c, s_, f_, o_) for c, s_, f_, t_, o_, *_u in FIT_LOG if any(str(x).startswith("UNFIXED") for x in o_)])
log("finger fit low", [(c, s_, f_, t_) for c, s_, f_, t_, o_, *_u in FIT_LOG if min(t_.values()) < 0.6])
log("finger fit unfixed detail", [(c, s_, f_, _u) for c, s_, f_, t_, o_, *_u in FIT_LOG if any(str(x).startswith("UNFIXED") for x in o_)])
log("hero seat", [round(v, 2) for v in HP], "eyes END", [round(v, 2) for v in (fs(END), HERO.eyes())[1]])
# ================================================================== the GRADE: imagination (myth), rewind, reality
NG = bpy.data.node_groups["C07_Grade"]
IMF = [NG.nodes["IMAG_CB"].inputs["Factor"], NG.nodes["IMAG_HS"].inputs["Factor"]]; RWF = NG.nodes["REW_HS"].inputs["Factor"]
for f, im, rw in ((1, 1.0, 0.0), (F_REW0 - 2, 1.0, 0.0), (F_REW0 + 4, 0.6, 1.0), (F_REW1 - 6, 0.0, 1.0), (F_REW1 + 2, 0.0, 0.0), (END, 0.0, 0.0)):
    for s_ in IMF: s_.default_value = im; s_.keyframe_insert("default_value", frame=f)
    RWF.default_value = rw; RWF.keyframe_insert("default_value", frame=f)

for f, ev_ in ((1, -0.45), (F_OUT, -0.45), (F_OUT + 30, -0.15), (F_IN1 - 4, -0.15), (F_IN1 + 6, -0.45), (F_OUT2, -0.45), (F_OUT2 + 12, 0.35),
               (F_TD - 40, 0.25), (F_IN2 - 4, 0.25), (F_IN2 + 8, -0.45), (END, -0.45)):
    sc.view_settings.exposure = ev_; sc.view_settings.keyframe_insert("exposure", frame=f)
# ================================================================== the ONE camera
meshes(False)
def face_of(ch, f): fs(f); return ch.eyes()
def face_live(ch, f):
    """eyes at f even where the rig is keyed hidden (a hidden rig is not re-evaluated, its pose is stale)"""
    fcs = [fc for fc in iter_fcurves(ch.rig.animation_data.action) if fc.data_path in ("hide_viewport", "hide_render")] if ch.rig.animation_data and ch.rig.animation_data.action else []
    for fc in fcs: fc.mute = True
    ch.rig.hide_viewport = False; e = face_of(ch, f)
    for fc in fcs: fc.mute = False
    fs(f); return e
CAMK = []
def K(f, loc, tgt, lens): CAMK.append((int(f), Vector(loc), Vector(tgt), lens))
def mid(a, b, u=0.5): return a.lerp(b, u)
HND = lambda f: (fs(f), HGRIP.matrix_world.translation.copy())[1]
# --- B1 myth: frame 1 already on the yank (3/4 front: his face + the red lever), the blow-out, pull back through the storm
DOORC = Vector((-1.70, 1.07, 1.10))
CORNER = Vector((-1.52, 1.86, 1.42))          # forward door corner (galley side): looks aft across his face
eh = face_of(HERO, 1); K(1, CORNER + Vector((0.02, 0.0, 0.0)), mid(eh, HND(1), 0.35), 23)
eh = face_of(HERO, REW_TO); CAM20 = (CORNER + Vector((0.03, -0.02, 0.02)), mid(eh, HND(REW_TO), 0.33), 23); K(REW_TO, *CAM20)
K(F_REW1, *CAM20)
eh = face_of(HERO, 30); K(30, CORNER + Vector((0.05, -0.04, 0.04)), mid(eh, HND(30), 0.30), 22)
K(F_BLOW + 4, Vector((-1.25, 1.92, 1.42)), Vector((-1.70, 0.80, 1.10)), 19)
K(F_BLOW + 40, Vector((-0.35, 1.85, 1.42)), Vector((-1.55, 0.75, 1.10)), 17)
eh = face_of(HERO, E("B1") - 70); K(E("B1") - 70, eh + Vector((0.95, 0.55, 0.06)), mid(eh, HOLE, 0.18), 22)        # push in on his face
eh = face_of(HERO, E("B1") - 10); K(E("B1") - 10, eh + Vector((0.55, 0.32, 0.02)), mid(eh, HOLE, 0.08), 26)
# --- B2: round to the row-5/6 passengers (their faces, the hole behind), the hero clinging, then he's sucked out
e5 = face_of(C["PAX5"], S("B2", 1.6)); K(S("B2", 1.6), Vector((-0.10, 1.35, 1.36)), mid(e5, HOLE, 0.40), 18)
e10 = face_of(C["PAX10"], S("B2", 3.0)); eh = face_of(HERO, S("B2", 3.0)); K(S("B2", 3.0), Vector((-0.45, 1.80, 1.42)), mid(eh, e10, 0.40), 20)
eh = face_of(HERO, F_SP0); K(F_SP0, Vector((-0.80, 1.72, 1.42)), mid(eh, HOLE, 0.3), 21)
HR = lambda f: (fs(f), HERO.wh("spine03"))[1]
eh = face_of(HERO, F_SUCK); K(F_SUCK, Vector((-1.08, 1.92, 1.45)), mid(eh, HR(F_SUCK), 0.5), 21)
eh = face_of(HERO, F_REW0); K(F_REW0, Vector((-1.18, 1.86, 1.40)), mid(eh, HR(F_REW0), 0.5), 23)
# --- the rewind: the camera runs its own myth path backwards (filled below), lands on the frame-REW_TO framing
# --- B3 reality: the strain close-up, the rise through the (hidden) ceiling to the top-down cutaway, the orbit, back down
eh = face_of(HERO, F_REW1 + 10); K(F_REW1 + 10, CORNER + Vector((0.02, 0.06, 0.0)), mid(eh, HND(F_REW1 + 10), 0.25), 21)
eh = face_of(HERO, F_RISE0 - 30); K(F_RISE0 - 30, CORNER + Vector((0.06, -0.02, 0.02)), mid(eh, HND(F_RISE0 - 30), 0.30), 22)
K(F_RISE0 + 12, Vector((-1.40, 1.75, 1.40)), Vector((-1.45, 1.05, 0.70)), 22)       # tilted down (no ceiling in view) when it hides
K((F_RISE0 + 12 + F_TOP) // 2, Vector((-1.25, 1.50, 2.60)), Vector((-1.40, 0.95, 0.70)), 20)
K(F_TOP, Vector((-0.85, 1.00, 4.90)), Vector((-1.15, 0.95, 0.75)), 21)
K(F_ORB, Vector((-2.05, 0.25, 6.40)), Vector((-1.25, 0.85, 1.30)), 26)            # outside, high above: over the wall top to his face
K(F_DOWN, Vector((-1.60, 1.80, 3.20)), Vector((-1.40, 1.00, 1.10)), 22)
K(F_DOWN + 40, Vector((-1.05, 1.80, 2.40)), Vector((-1.40, 1.15, 0.85)), 22)
K(F_DOWN + 62, Vector((-1.25, 1.82, 1.52)), Vector((-1.45, 1.15, 0.80)), 22)       # looking steeply down when the ceiling returns
eh = face_of(HERO, F_DOWN + 110); K(F_DOWN + 110, CORNER + Vector((0.02, -0.04, 0.04)), mid(eh, DOORC, 0.30), 21)   # his strained face, the arrows still pressing the door
eh = face_of(HERO, F_DOWN + 220); K(F_DOWN + 220, CORNER + Vector((0.08, -0.12, 0.02)), mid(eh, DOORC, 0.20), 24)       # slow push-in
eh = face_of(HERO, E("B3") - 10); K(E("B3") - 10, CORNER, eh + Vector((0, 0, -0.10)), 23)
# --- B4 + B5: from the forward door corner: his face, the passengers turning, the FA arriving; he turns to her (frontal)
eh = face_of(HERO, S("B4", 1.2)); K(S("B4", 1.2), CORNER + Vector((0.0, 0.0, 0.03)), mid(eh, face_of(C["PAX5"], S("B4", 1.2)), 0.22), 19)
eh = face_of(HERO, E("B4") - 40); K(E("B4") - 40, CORNER + Vector((0.04, 0.02, 0.0)), mid(eh, face_of(C["PAX10"], E("B4") - 40), 0.25), 19)
eh = face_of(HERO, F_GRAB - 20); K(F_GRAB - 20, CORNER + Vector((0.06, 0.03, 0.02)), mid(eh, Vector((-1.0, 1.1, 1.35)), 0.35), 19)
ef = face_of(FA, F_GRAB + 30); eh = face_of(HERO, F_GRAB + 30); K(F_GRAB + 30, CORNER + Vector((0.10, 0.02, 0.04)), mid(eh, ef, 0.40), 19)
ef = face_of(FA, F_LEAVE); eh = face_of(HERO, F_LEAVE); K(F_LEAVE, CORNER + Vector((0.14, 0.0, 0.06)), mid(eh, ef, 0.45), 20)
# --- B5 end -> B6: up over the FA's head and round to the DA KRAS FILMS panel (held ~1.6 s), through the open cockpit doorway
K(F_LEAVE + 16, Vector((-1.10, 1.55, 1.95)), Vector((0.40, 1.30, 1.55)), 20)
K(F_LEAVE + 34, Vector((-0.50, 1.00, 1.85)), Vector((0.90, 1.94, 1.50)), 22)
K(F_LEAVE + 52, Vector((0.02, 0.80, 1.60)), Vector((0.85, 1.95, 1.48)), 24)
K(F_DOORWAY - 28, Vector((0.05, 1.18, 1.56)), Vector((0.60, 1.95, 1.50)), 22)
K(F_DOORWAY, Vector((0.0, 2.05, 1.52)), Vector((-0.2, 3.6, 1.35)), 20)
# --- B6 cockpit: the captain radios (face), both hands on the yoke rolling it left, the FO turns to him; then out through the windscreen
ec = face_of(CAPT, F_CK); K(F_CK, Vector((0.14, 3.40, 1.56)), ec, 22)
ec = face_of(CAPT, S("B6", 2.0)); K(S("B6", 2.0), Vector((0.12, 4.60, 1.46)), ec + Vector((0.08, 0, -0.06)), 20)
ec = face_of(CAPT, S("B6", 3.2)); efo = face_of(FO, S("B6", 3.2)); K(S("B6", 3.2), Vector((0.05, 4.65, 1.48)), mid(ec, efo, 0.35), 19)
ec = face_of(CAPT, S("B6", 4.35)); K(S("B6", 4.35), Vector((-0.10, 4.55, 1.55)), mid(ec, Vector((-0.27, 6.0, 1.75)), 0.5), 22)
K(F_WS - 14, Vector((-0.25, 4.80, 1.62)), Vector((-0.27, 7.0, 1.70)), 20)
K(F_WS, Vector((-0.27, 5.12, 1.64)), Vector((-0.27, 7.5, 1.68)), 20)
K(F_WS + 2, Vector((-0.27, 5.40, 1.65)), Vector((-0.27, 8.0, 1.66)), 20)
K(F_OUT + 10, Vector((-1.6, 9.8, 3.1)), Vector((0.0, 4.5, 0.9)), 20)
# after the windscreen exit: one continuous path through three frames of reference
#   P1 (plane frame; the cockpit is level with it while the camera is inside): ~1 s flyby, back in through the windscreen to the
#      captain's face while he lands, out through the windscreen ahead of the plane
#   G  (ground frame, the runway): the plane over the runway, the touchdown
#   P2 (plane frame = the cabin, level after the touchdown): in through a cabin window to the man in red, relieved, in his seat
EXTK = []
def KE(f, loc, tgt, lens): EXTK.append((int(f), Vector(loc), Vector(tgt), lens))
ecap = face_live(CAPT, F_IN1 + 30)
WSC = Vector((-0.27, 5.42, 1.64))                                   # the windscreen crossing point
KE(F_OUT + 10, Vector((-1.6, 9.8, 3.1)), Vector((0.0, 4.5, 0.9)), 20)
KE(F_OUT + 38, Vector((-8.5, 13.5, 3.4)), Vector((0.0, 3.0, 0.7)), 22)          # the hero flyby: the banking jet, nose on (~1 s)
KE(F_IN1 - 16, Vector((-2.2, 11.5, 2.3)), WSC + Vector((0, -1.0, -0.1)), 22)     # swing back to the nose
KE(F_IN1, WSC, ecap, 22)                                                          # in through the windscreen, onto the captain
KE(F_IN1 + 30, ecap + Vector((0.58, 0.36, 0.10)), ecap, 26)                      # his face, eyes on the runway
KE(F_OUT2 - 60, ecap + Vector((0.60, 0.22, 0.12)), mid(ecap, WSC + Vector((0, 2, -0.4)), 0.08), 26)
KE(F_OUT2 - 24, Vector((0.06, 3.90, 1.62)), mid(ecap, WSC + Vector((0.0, 3.0, -0.5)), 0.18), 20)   # over his shoulder: his head + the runway through the windscreen
KE(F_OUT2, WSC, WSC + Vector((0.0, 6.0, -0.6)), 20)                               # out through the windscreen
KE(F_OUT2 + 14, Vector((-0.4, 16.0, 2.2)), Vector((0.0, 40.0, 0.0)), 20)
EXTK.sort(key=lambda k: k[0])
EXTG = []      # ground keys (relative to the touchdown point): the plane over the runway, the wheels hitting, it thunders past
def KG(f, loc, lens): EXTG.append((int(f), Vector(loc), lens))
KG(F_TD - 30, Vector((-13.5, 30.0, 2.0)), 26)
KG(F_TD, Vector((-12.5, 14.0, 0.5)), 24)
KG(F_TD + 10, Vector((-12.5, 11.5, 0.6)), 22)
EXTP2 = []     # the cabin (plane frame): outside the window, through the wall, onto his face
def KP2(f, loc, tgt, lens): EXTP2.append((int(f), Vector(loc), Vector(tgt), lens))
eh_end = face_live(HERO, END)
log("eh_end at camera", [round(v, 2) for v in eh_end], "ecap", [round(v, 2) for v in ecap])
KP2(F_TD + 24, Vector((-4.6, eh_end.y + 1.6, eh_end.z + 0.5)), eh_end, 24)
KP2(F_IN2, Vector((-1.70, eh_end.y + 0.70, eh_end.z + 0.09)), eh_end, 24)   # already inside: the wall is crossed at speed
KP2(F_IN2 + 14, eh_end + Vector((-0.20, 0.50, 0.05)), eh_end, 26)
KP2(END, eh_end + Vector((-0.17, 0.44, 0.04)), eh_end + Vector((0, 0, -0.02)), 27)
def plane_M(f):
    fs(f); return EXT_ROOT.matrix_world.copy()
def ground_M(f):
    fs(f); return W_POS.matrix_world @ Matrix.Translation((0, TD_LOCAL, 0))
log("CAMK order", [k[0] for k in CAMK]); CAMK.sort(key=lambda k: k[0])
cl = vpchip([(f, l) for f, l, t, n in CAMK]); ctg = vpchip([(f, t) for f, l, t, n in CAMK]); cln = pchip(sorted({f: (f, n) for f, l, t, n in CAMK}.values()))
el = vpchip([(f, l) for f, l, t, n in EXTK]); etg = vpchip([(f, t) for f, l, t, n in EXTK]); eln = pchip([(f, n) for f, l, t, n in EXTK])
gl = vpchip([(f, l) for f, l, n in EXTG]); gln = pchip([(f, n) for f, l, n in EXTG])
pl2 = vpchip([(f, l) for f, l, t, n in EXTP2]); pt2 = vpchip([(f, t) for f, l, t, n in EXTP2]); pn2 = pchip([(f, n) for f, l, t, n in EXTP2])
CAM = O["CAM_Film"]; CTG = O["CAM_Target"]
# rewind of the camera: the myth path backwards
def cam_raw(f):
    if F_REW0 < f < F_REW1:
        s_ = rew_src(f); return cl(s_), ctg(s_), cln(s_)
    return cl(f), ctg(f), cln(f)
G0, G1 = EXTG[0][0], EXTG[-1][0]
def seg_P1(f): M = plane_M(f); return M @ el(f), M @ etg(f), eln(f)
def seg_G(f):
    Mg = ground_M(f); M = plane_M(f)
    t = (M @ (GEAR_L + Vector((0, 8.0, 2.0)))).lerp(M @ (GEAR_L + Vector((0, 0, 1.2))), smooth((f - (F_TD - 40)) / 30.0))
    t = t.lerp(M @ (GEAR_L + Vector((0, -2.0, 2.2))), smooth((f - F_TD) / 14.0))
    return Mg @ gl(f), t, gln(f)
def seg_P2(f): M = plane_M(f); return M @ pl2(f), M @ pt2(f), pn2(f)
def blend(a, b, w):
    """position lerp; the aim turns by angle (slerp of the view direction), so a whip never jumps through the lens"""
    p = a[0].lerp(b[0], w)
    da = (a[1] - a[0]); db = (b[1] - b[0]); ra = max(da.length, 1e-6); rb = max(db.length, 1e-6)
    ua, ub = da.normalized(), db.normalized()
    if ua.angle(ub, 0.0) > math.radians(110):              # a big whip turns sideways (yaw), never over the top: no roll flip
        ha = Vector((ua.x, ua.y, 0)); hb = Vector((ub.x, ub.y, 0))
        side = Vector((ha.y, -ha.x, 0)) if ha.length > 1e-3 else Vector((1, 0, 0))
        if hb.length > 1e-3 and side.dot(hb) < 0: side = -side
        um = (side.normalized() + Vector((0, 0, -0.15))).normalized()
        d = (ua.lerp(um, w * 2) if w < 0.5 else um.lerp(ub, w * 2 - 1)).normalized()
    else:
        qa_ = ua.to_track_quat('-Z', 'Z'); qb_ = ub.to_track_quat('-Z', 'Z')
        d = qa_.slerp(qb_, w) @ Vector((0, 0, -1))
    return p, p + d * (ra + (rb - ra) * w), a[2] + (b[2] - a[2]) * w
POS = {}; TGT = {}; LENS = {}
for f in range(1, END + 1):
    if f <= F_OUT + 10:
        p, t, n = cam_raw(f)
    elif f <= EXTK[-1][0]:
        p, t, n = seg_P1(f)
    elif f < G0:                                                    # whip round from ahead of the nose onto the runway frame
        w_ = smooth((f - EXTK[-1][0]) / float(G0 - EXTK[-1][0]))
        a_ = seg_P1(EXTK[-1][0]); b_ = seg_G(f)                     # both ends evaluated at this frame's world
        M1 = plane_M(f); a_ = (M1 @ el(EXTK[-1][0]), M1 @ etg(EXTK[-1][0]), a_[2]); b_ = (ground_M(f) @ gl(G0), b_[1], b_[2])
        p, t, n = blend(a_, b_, w_)
    elif f <= G1:
        p, t, n = seg_G(f)
    elif f < EXTP2[0][0]:                                           # chase the cabin window
        w_ = smooth((f - G1) / float(EXTP2[0][0] - G1)); a_ = seg_G(G1); a_ = (ground_M(f) @ gl(G1), a_[1], a_[2])
        p, t, n = blend(a_, seg_P2(EXTP2[0][0]), w_)
    else:
        p, t, n = seg_P2(f)
    if F_OUT + 10 < f <= F_OUT + 40:                       # ease the interior path into the plane-frame path (no hop at the hand-over)
        pr, tr, nr = cam_raw(f); w_ = smooth((f - F_OUT - 10) / 30.0)
        p, t, n = pr.lerp(p, w_), tr.lerp(t, w_), nr + (n - nr) * w_
    POS[f] = p; TGT[f] = t; LENS[f] = n
# interior / exterior swaps exactly where the camera crosses the skin
def plane_local(f): return plane_M(f).inverted() @ POS[f]
F_SW1 = next((f for f in range(F_IN1 - 30, F_IN1 + 1) if plane_local(f).y < 8.4), F_IN1)          # into the nose
F_SW2 = next((f for f in range(F_OUT2, F_OUT2 + 30) if plane_local(f).y > 8.9), F_OUT2 + 8)        # out past the nose tip
F_SW3 = next((f for f in range(F_TD + 20, END) if plane_local(f).x > -2.05), F_IN2)               # through the cabin wall
log("skin swaps", F_SW1, F_SW2, F_SW3)
EXTERIOR = list(bpy.data.collections["EXTERIOR"].all_objects)
fs(F_EXT - 1); _was = {o.name: o.hide_render for o in INTERIOR}
for o in INTERIOR:
    vis(o, F_SW1, not _was[o.name]); vis(o, F_SW2, False); vis(o, F_SW3, not _was[o.name])
for o in EXTERIOR:
    if o.type in ('MESH', 'CURVE', 'EMPTY'):
        vis(o, F_SW1, False); vis(o, F_SW2, True); vis(o, F_SW3, False)
CAM.constraints.clear() if hasattr(CAM.constraints, "clear") else None
for c_ in list(CAM.constraints): CAM.constraints.remove(c_)
# aim = Track-To (-Z at the target, world-up), keyed as quaternions so the roll can be smoothed where the camera passes
# overhead in the cutaway (a plain Track-To spun the frame ~130 deg in 40 frames there)
Q0 = {}; ANG = {}
for f in range(1, END + 1):
    d_ = TGT[f] - POS[f]
    if d_.length < 1e-6: d_ = Vector((0, 1, 0))
    q_ = d_.normalized().to_track_quat('-Z', 'Y'); Q0[f] = q_
    up_ = q_ @ Vector((0, 1, 0)); ANG[f] = math.atan2(up_.x, up_.y)
R0_, R1_ = F_TOP - 40, F_DOWN + 70
seq = [ANG[f] for f in range(R0_, R1_ + 1)]
for i in range(1, len(seq)):
    while seq[i] - seq[i - 1] > math.pi: seq[i] -= 2 * math.pi
    while seq[i] - seq[i - 1] < -math.pi: seq[i] += 2 * math.pi
W_ = 90; sm_ = []
for i in range(len(seq)):
    lo, hi = max(0, i - W_), min(len(seq), i + W_ + 1); sm_.append(sum(seq[lo:hi]) / (hi - lo))
ROLL = {}
for i, f in enumerate(range(R0_, R1_ + 1)):
    taper = min(1.0, (f - R0_) / 30.0, (R1_ - f) / 30.0)
    ROLL[f] = (sm_[i] - seq[i]) * max(0.0, taper)
CAM.rotation_mode = 'QUATERNION'; _qprev = Quaternion()
def _cam_q(f):
    r_ = ROLL.get(f, 0.0); q_ = Q0[f] @ Quaternion((0, 0, 1), r_)
    up_ = q_ @ Vector((0, 1, 0)); got = math.atan2(up_.x, up_.y)
    if r_ and abs(math.atan2(math.sin(got - ANG[f] - r_), math.cos(got - ANG[f] - r_))) > 0.01 and abs(r_) > 0.02:
        q_ = Q0[f] @ Quaternion((0, 0, 1), -r_)
    return q_
for f in range(1, END + 1):
    CAM.location = POS[f]; CAM.keyframe_insert("location", frame=f)
    q_ = _cam_q(f)
    if f > 1 and q_.dot(_qprev) < 0: q_ = -q_
    _qprev = q_; CAM.rotation_quaternion = q_; CAM.keyframe_insert("rotation_quaternion", frame=f)
    CTG.location = TGT[f]; CTG.keyframe_insert("location", frame=f)
    CAM.data.lens = LENS[f]; CAM.data.keyframe_insert("lens", frame=f)
CAM.data.clip_start = 0.02
dof = CAM.data.dof; dof.use_dof = True; dof.focus_object = CTG
for f, st in ((1, 4.0), (F_RISE0, 4.0), (F_RISE0 + 30, 11.0), (F_DOWN + 60, 11.0), (F_DOWN + 90, 4.0), (F_DOORWAY - 40, 4.0),
              (F_DOORWAY - 10, 8.0), (F_CK + 10, 4.5), (F_WS - 20, 4.5), (F_WS, 11.0), (F_IN1 - 6, 11.0), (F_IN1 + 16, 4.0), (F_OUT2 - 10, 4.5),
              (F_OUT2 + 6, 11.0), (F_TD - 40, 5.6), (F_TD + 30, 5.6), (F_IN2 + 4, 8.0), (F_IN2 + 20, 3.2), (END, 3.2)):
    dof.aperture_fstop = st; dof.keyframe_insert("aperture_fstop", frame=f)
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.35
for f, sh_ in ((1, 0.35), (F_WS - 14, 0.35), (F_WS - 6, 0.08), (F_OUT + 16, 0.08), (F_OUT + 30, 0.35), (F_IN1 - 24, 0.35), (F_IN1 - 16, 0.08),
               (F_IN1 + 8, 0.08), (F_IN1 + 20, 0.35), (F_OUT2 - 8, 0.35), (F_OUT2, 0.08), (G0 + 6, 0.08), (G0 + 16, 0.35),
               (F_TD + 20, 0.35), (F_TD + 26, 0.1), (F_IN2 + 10, 0.1), (F_IN2 + 20, 0.35), (END, 0.35)):
    sc.render.motion_blur_shutter = sh_; sc.render.keyframe_insert("motion_blur_shutter", frame=f)
log("camera keyed", len(CAMK), len(EXTK), len(EXTG), len(EXTP2))

# ================================================================== tidy + VO + save
for ch in C.values(): quat_continuity(ch.rig)
meshes(True)
if VO:
    if not sc.sequence_editor: sc.sequence_editor_create()
    try: st = sc.sequence_editor.strips.new_sound("VO", VO, 1, 1)
    except AttributeError: st = sc.sequence_editor.sequences.new_sound("VO", VO, 1, 1)
sc.frame_start, sc.frame_end = 1, END
fs(1)
json.dump(dict(beats=TAB, pulls=PULLS, events=dict(BLOW=F_BLOW, SP0=F_SP0, SUCK=F_SUCK, REW0=F_REW0, REW1=F_REW1, RISE=F_RISE0, TOP=F_TOP, DOWN=F_DOWN, ALARM=F_ALARM, ALARM_END=E("B5") - 30, FA0=F_FA0, GRAB=F_GRAB, REL=F_REL, DOORWAY=F_DOORWAY, CK=F_CK, TALK0=S("B6", 0.6), TALK1=S("B6", 4.6), WS=F_WS, OUT=F_OUT, IN1=F_IN1, OUT2=F_OUT2, LOW=F_LOW, TD=F_TD, IN2=F_IN2, END=END)), open(os.path.join(os.path.dirname(OUT), "beats_used.json"), "w"), indent=1)
json.dump(LOG, open(os.path.join(os.path.dirname(OUT), "animate_log.json"), "w"), indent=0)
# ================================================================== (v003) final finger pass on the FINISHED animation
# every grip frame was fitted when it was keyed, but later keys (arm moves, release, chest_hand) change the in-betweens.
# Re-check every intended grip frame now and refit any whose fingers cross a surface (tip pad + margin).
def _hand_hits(ch, s, f):
    fs(f); pb = ch.rig.pose.bones; Mw = ch.rig.matrix_world
    pts = [Mw @ pb["finger%d-%d.%s" % (i, j, s)].tail for i in range(1, 6) for j in (1, 2, 3)] + [Mw @ pb["finger%d-1.%s" % (i, s)].head for i in range(1, 6)]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))) - Vector((0.03, 0.03, 0.03))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))) + Vector((0.03, 0.03, 0.03))
    bv = _near_bvhs(lo, hi)
    return bv and any(_finger_hits(ch.rig, s, i, bv) for i in range(1, 6))
GRIP_SPANS = [(HERO, "R", 1, F_BLOW - 2), (HERO, "L", 1, F_BLOW), (HERO, "L", F_BLOW + 14, F_REW0), (HERO, "R", F_SP0 + 10, F_REW0),
              (HERO, "R", R0, F_REL + 13), (HERO, "L", R0, F_REL), (CAPT, "L", 1, END), (CAPT, "R", 1, END)]
FINAL_FIX = []
for _pass in range(2):
    n_fix = 0
    for ch_, s_, f0_, f1_ in GRIP_SPANS:
        for f_ in range(f0_, f1_ + 1):
            if _hand_hits(ch_, s_, f_):
                key_fingers(ch_, s_, f_); n_fix += 1; FINAL_FIX.append((ch_.n, s_, f_))
    log("final finger pass", _pass, "refit", n_fix)
    if not n_fix: break
log("final finger refits", FINAL_FIX[:60])
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("ANIM_DONE", OUT)
