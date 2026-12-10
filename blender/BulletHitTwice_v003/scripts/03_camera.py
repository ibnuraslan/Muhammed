"""BulletHitTwice v002 stage C: the ONE camera, designed on the client-VO timeline (frames 1-2320), after the warp.
blender -b anim.blend --python 03_camera.py -- <out.blend> <vo.mp3>
Director round 1: a person in frame all the time (no stretch without one longer than 0.7 s), no whips (target <= 12 deg
per frame outside the black and the flash), no picture faster or slower than 1.3x (the warp in 02w_warp.py). Also here:
the visibility overrides (no cross-section any more), props appearing unseen, the reader's acting, DOF, the flash card,
the catchlight, the VO strip and the output path."""
import bpy, sys, math, json, os, random
from mathutils import Vector, Matrix, Quaternion, Euler
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read())
exec(open(PIPE + "/hand_poses.py").read())
exec(open(HERE + "/lib_anim.py").read())
exec(open(HERE + "/lib_build.py").read())
args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]; VO = args[1] if len(args) > 1 else None
random.seed(11)
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print("LOG", s)
sc = bpy.context.scene; O = bpy.data.objects
B = json.loads(sc["B"]); E = json.loads(sc["E"]); B0 = json.loads(sc["B0"]); E0 = json.loads(sc["E0"]); ANCH = json.loads(sc["ANCH"])
END = B["end"]
def warpf(x):
    if x <= ANCH[0][0]: return ANCH[0][1] + (x - ANCH[0][0]) * (ANCH[1][1] - ANCH[0][1]) / (ANCH[1][0] - ANCH[0][0])
    for (a0, b0), (a1, b1) in zip(ANCH, ANCH[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return ANCH[-1][1] + (x - ANCH[-1][0])
def nf(x): return int(round(warpf(x)))
V = {k: Vector(v) for k, v in json.loads(sc["V"]).items()}
globals().update(V)
UP = Vector((0, 0, 1))
def yaw_of(v): return math.degrees(math.atan2(v.x, -v.y))
YAW1 = yaw_of(-LINE); YAW2 = yaw_of(LINE)
MAN = O["Man"]; BUL = O["Bullet"]

def eyes(f): fs(f); return (Wh(MAN, "eye.L") + Wh(MAN, "eye.R")) / 2
def bp(f): fs(f); return BUL.matrix_world.translation.copy()
def hd(f): return eyes(f)
def root_w(f): fs(f); return Wh(MAN, "root")
def P(*v): return Vector(v)
HIT = Vector(sc["HIT"])
LOGO = Vector(sc["LOGO_PT"]); LOGO_N = Vector(sc["LOGO_N"])
NEWS = Vector((300.0, 0.0, 0.0)); def_room = lambda *v: NEWS + Vector(v)
NP = Vector(sc["NEWS_PAPER"]); RP = Vector(sc["READ_POS"]) - Vector((0.08, 0, 0)); _bp_shift = Vector((-0.08, 0, 0)); BPOS = Vector(sc["BOARD_POS"]) + Vector((-0.08, 0, 0)); QM = Vector(sc["QMARK"])
SIDEX = Vector((-HD2.y, HD2.x, 0))
R_A = SCAR_STAND - LINE * 3.4 - PERP * 2.6
def chase2(f, back=0.16, lat=0.08, up=0.03):
    b = bp(f); d = (HEAD2 - b).normalized(); side = Vector((-d.y, d.x, 0)).normalized()
    return b - d * back - side * lat + UP * up
def borb(f, theta, r):
    t = math.radians(theta); return bp(f) + (-LINE * math.cos(t) + PERP * math.sin(t)) * r + UP * 0.012
BDIR = (HEAD2 - EXIT); BDIR.z = 0; BDIR.normalize(); BSIDE = Vector((-BDIR.y, BDIR.x, 0))
# ------------------------------------------------------------------ visibility overrides (v002: no cross-section)
def clear_vis(o):
    ad = o.animation_data
    if ad and ad.action:
        for layer in ad.action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    for fc in [x for x in cb.fcurves if x.data_path in ("hide_render", "hide_viewport")]:
                        cb.fcurves.remove(fc)
    o.hide_render = False; o.hide_viewport = False
for n_ in ("Oak_Cutaway", "Oak_CutFace", "BulletChannel"):
    if n_ in O: clear_vis(O[n_]); O[n_].hide_render = True; O[n_].hide_viewport = True
BAND = O["Oak_Band"]; clear_vis(BAND); vis(BAND, 1, True); vis(BAND, E["BLAST"], False)
HOLE = O["BulletHole"]; clear_vis(HOLE); vis(HOLE, 1, False); vis(HOLE, E["IMPACT"], True); vis(HOLE, nf(E0["TL0"] + 120), False)
for o in [O["Oak_Top"]] + [o for o in O if o.name.startswith("Oak_Leaves")]:
    pass                                   # the crown is never lifted any more (no top-down slice)
READER = O["Reader"]
RKIDS = [READER] + [c for c in READER.children]
for o in RKIDS: vis(o, 1, False); vis(o, E["NEWS"], True)
# ------------------------------------------------------------------ the reader: reads the 1905 page, steps to the board, studies the "?"
CTRL_R = make_human_ctrl(READER)
add_hand_limits(READER)
for s_ in "LR":
    lo = READER.pose.bones["lowerarm01." + s_]; lo.use_ik_limit_x = True; lo.ik_min_x = math.radians(-40); lo.ik_max_x = math.radians(145)
HR = Human(CTRL_R); HUM = {"Reader": HR}; CTRL = {"Reader": CTRL_R}
exec(open(HERE + "/lib_story.py").read())
ctrl = CTRL_R
YR = yaw_of(Vector((1, 0, 0)))                         # reading: facing +x along the desk
YB = yaw_of((QM - BPOS) * Vector((1, 1, 0)))           # at the board: facing the "?"
N0 = E["NEWS"]
for f in (N0 - 2, N0 + 60, N0 + 120, N0 + 180):
    stand(HR, CTRL_R, f, RP, YR, flex=8.0 + 2.0 * math.sin(f / 25.0)); hang_hand(CTRL_R, "L", f, bend=0.15, out=0.04); hang_hand(CTRL_R, "R", f, bend=0.15, out=0.04)
for k, f in enumerate(range(N0 - 2, N0 + 181, 30)):     # her eyes run along the lines of the page
    look_at(CTRL_R, f, NP + Vector((0.10 * (-1) ** k, 0.06 * (-1) ** k, 0)), limit=(50, 60))
key_face(READER, N0, smile=0.0, jaw=0.05, brow=0.1, squint=0.1)
LIFT = N0 + 182                                        # on "repeated ever since" she lifts her eyes to the board
look_at(CTRL_R, LIFT + 18, QM - Vector((0, 0, 0.12)), limit=(60, 25)); key_face(READER, LIFT + 18, smile=-0.1, jaw=0.1, brow=0.5, squint=0.0)
stand(HR, CTRL_R, LIFT + 12, RP, YR, flex=4.0)
STEP0, STEP1 = LIFT + 22, LIFT + 66
sp = path_fn([(STEP0, (RP.x, RP.y)), (STEP1, (BPOS.x, BPOS.y))])
HR.walk(sp, lambda f: YR + (YB - YR) * smoothstep((f - STEP0) / float(STEP1 - STEP0)), STEP0, STEP1, stride=0.45)
walk_arms(CTRL_R, sp, STEP0, STEP1, stride=0.45, amp=0.06, out=0.035)
for i, f in enumerate(range(STEP1 + 4, END + 1, 40)):
    stand(HR, CTRL_R, f, BPOS, YB + 3.0 * math.sin(i * 1.3), flex=2.0 + 1.0 * math.sin(i)); hang_hand(CTRL_R, "L", f, bend=0.15, out=0.035); hang_hand(CTRL_R, "R", f, bend=0.15, out=0.035)
    look_at(CTRL_R, f, QM + Vector((0.06 * math.sin(i * 1.7), 0, -0.14 + 0.05 * math.cos(i * 1.1))), limit=(60, 25))
stand(HR, CTRL_R, END, BPOS, YB, flex=2.0)
key_face(READER, STEP1 + 30, smile=-0.25, jaw=0.15, brow=-0.6, squint=0.5)
key_face(READER, STEP1 + 150, smile=-0.35, jaw=0.25, brow=-0.8, squint=0.6)
key_face(READER, END, smile=-0.2, jaw=0.2, brow=0.7, squint=0.0)
blinks(READER, [N0 + 70, N0 + 150, LIFT + 40, STEP1 + 60, STEP1 + 170])
quat_continuity(READER)
# ------------------------------------------------------------------ the bark hit reads behind his head (3 m away): big chips + a dust puff
src = O["BarkChip00"] if "BarkChip00" in O else None
DUSTSRC = [o for o in O if o.name.startswith("SmokeW")][0]
IMP = E["IMPACT"]
if src:
    for i in range(18):
        o = src.copy(); o.data = src.data.copy(); o.data.transform(Matrix.Scale(6.0, 4)); sc.collection.objects.link(o); o.name = "BarkChipBig%02d" % i
        o.animation_data_clear(); o.rotation_mode = 'QUATERNION'
        vis(o, 1, False); vis(o, IMP, True); vis(o, IMP + 70, False)
        dv = (BN_ + PERP * random.uniform(-0.9, 0.9) + UP * random.uniform(-0.2, 1.0)).normalized() * random.uniform(1.2, 2.6)
        ax = Vector((random.random(), random.random(), random.random())).normalized()
        for f in list(range(IMP, IMP + 70, 2)) + [IMP + 70]:
            t = (f - IMP) / 60.0; p = BARK + BN_ * 0.01 + dv * t - Vector((0, 0, 0.5 * 6.0 * t * t))
            p.z = max(p.z, 0.02); o.location = p; o.rotation_quaternion = Quaternion(ax, 14.0 * t)
            o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
for i in range(0):
    o = DUSTSRC.copy(); sc.collection.objects.link(o); o.name = "BarkDust%d" % i; o.animation_data_clear()
    vis(o, 1, False); vis(o, IMP, True); vis(o, IMP + 75, False)
    for f, k, d in ((IMP, 0.02, 0.0), (IMP + 18, 0.16, 0.12), (IMP + 74, 0.05, 0.35)):
        o.location = BARK + BN_ * (0.06 + d) + PERP * (0.08 * (i - 0.5)) + UP * (0.05 * i + d * 0.3); o.scale = (k, k, k * 0.8)
        o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
log("bark burst at", IMP)
# ------------------------------------------------------------------ the camera: keys on the VO timeline
# ------------------------------------------------------------------ fingers never under a surface (director's mandatory check)
# for every frame where a finger joint or tip of a hand is > 1.5 mm under a surface, the hand's IK target moves out along the
# surface normal to a 2.5 mm gap; the push is smoothed (max over +-5 frames, tapered) and written on the original motion
CONTACT = [O[n] for n in ("Oak_Band", "Oak_Stump", "Crate", "Crate2", "CrateLid", "Matchbox", "Dynamite", "Strap", "NEWS_Desk", "AxeHandle", "AxeHead") if n in O]
FLAT = ("CrateLid", "Matchbox", "Crate", "Crate2", "NEWS_Desk")
def finger_pts(rig, s_):
    out = []
    for pb in rig.pose.bones:
        if (pb.name.startswith("finger") or pb.name.startswith("metacarpal")) and pb.name.endswith("." + s_):
            out.append(rig.matrix_world @ pb.head); out.append(rig.matrix_world @ pb.tail)
    return out
def deepest(rig, s_, dg_):
    pts = finger_pts(rig, s_); best = (0.0, None)
    wr = rig.matrix_world @ rig.pose.bones["wrist." + s_].head
    for o in CONTACT:                      # hidden props count too: they appear (unseen) before any hand reaches them
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        lo = Vector([min(v[i] for v in bb) for i in range(3)]) - Vector((0.3, 0.3, 0.3)); hi = Vector([max(v[i] for v in bb) for i in range(3)]) + Vector((0.3, 0.3, 0.3))
        if not all(lo[i] <= wr[i] <= hi[i] for i in range(3)): continue
        ev = o.evaluated_get(dg_); inv = o.matrix_world.inverted(); M3 = o.matrix_world.to_3x3()
        if o.name in FLAT:                 # thin box props: a point just under the top comes OUT OF THE TOP (the nearest face can be the far one)
            top = max(v.z for v in bb); x0 = min(v.x for v in bb); x1 = max(v.x for v in bb); y0 = min(v.y for v in bb); y1 = max(v.y for v in bb)
            for p in pts:
                if x0 <= p.x <= x1 and y0 <= p.y <= y1 and top - 0.045 < p.z < top:
                    ok, loc, nrm, _ = ev.closest_point_on_mesh(inv @ p, distance=0.08)
                    if ok and (p - o.matrix_world @ loc).dot((M3 @ nrm).normalized()) < 0 and top - p.z > best[0]: best = (top - p.z, Vector((0, 0, 1)))
        for p in pts:
            try: ok, loc, nrm, _ = ev.closest_point_on_mesh(inv @ p, distance=0.08)
            except RuntimeError: break
            if not ok: continue
            nw = (M3 @ nrm).normalized(); d = -(p - o.matrix_world @ loc).dot(nw)
            if d > best[0]: best = (d, nw)
    return best
def clear_fingers(rig, f0, f1, label):
    for s_ in "LR":
        raw = {}
        for f in range(f0, f1 + 1):
            fs(f)
            if rig.hide_render: continue
            d, n = deepest(rig, s_, bpy.context.evaluated_depsgraph_get())
            if d > 0.0015: raw[f] = n * (d + 0.0025)
        if not raw: continue
        sm = {}
        for f in range(min(raw) - 6, max(raw) + 7):
            best = None
            for k in range(-5, 6):
                v = raw.get(f + k)
                if v is None: continue
                w_ = 1.0 if abs(k) <= 1 else (1 - (abs(k) - 1) / 5.0)
                if best is None or (v * w_).length > best.length: best = v * w_
            if best is not None: sm[f] = best
        pb = rig.pose.bones["IK_hand." + s_]; orig = {}
        for f in sm: fs(f); orig[f] = pb.matrix.copy()
        inv3 = rig.matrix_world.inverted().to_3x3()
        for f in sorted(sm):
            fs(f); pb.matrix = Matrix.Translation(inv3 @ sm[f]) @ orig[f]; pb.keyframe_insert("location", frame=f, group="IK_hand." + s_)
        log("finger clear", label, s_, "frames", min(raw), "-", max(raw), "max push mm", round(max(v.length for v in raw.values()) * 1000, 1))
for o in CONTACT: o.hide_viewport = False             # an object hidden in the viewport has no evaluated mesh
# the axe grip: open the thumbs (keys in the yank range) just enough that no thumb joint is inside the handle
def thumb_depth(rig, s_, f):
    fs(f); dg_ = bpy.context.evaluated_depsgraph_get(); best = 0.0
    for o in (O["AxeHandle"], O["AxeHead"]):
        ev = o.evaluated_get(dg_); inv = o.matrix_world.inverted(); M3 = o.matrix_world.to_3x3()
        for n_ in ("finger1-1.", "finger1-2.", "finger1-3.", "metacarpal1."):
            pb_ = rig.pose.bones[n_ + s_]
            for q in (pb_.head, pb_.tail):
                p = rig.matrix_world @ q
                ok, loc, nrm, _ = ev.closest_point_on_mesh(inv @ p, distance=0.06)
                if ok: best = max(best, -(p - o.matrix_world @ loc).dot((M3 @ nrm).normalized()))
    return best
AXR = (nf(1126) - 2, nf(1198) + 2)
for s_ in "LR":
    pbn = MAN.pose.bones["finger1-1." + s_]
    fc_keys = []
    for fc in iter_fcurves(MAN.animation_data.action):
        if fc.data_path == 'pose.bones["finger1-1.%s"].rotation_quaternion' % s_:
            fc_keys.append(fc)
    samp = [f for f in range(AXR[0] + 4, AXR[1] - 2, 12)]
    d0 = max(thumb_depth(MAN, s_, f) for f in samp)
    if d0 < 0.002: log("thumb", s_, "clear", round(d0 * 1000, 1)); continue
    frames = sorted({round(kp.co.x) for fc in fc_keys for kp in fc.keyframe_points if AXR[0] <= kp.co.x <= AXR[1]})
    base = {}
    for f in frames: fs(f); base[f] = pbn.rotation_quaternion.copy()
    chosen = None
    for ang in range(5, 61, 5):
        for sgn in (1, -1):
            for f in frames:
                pbn.rotation_quaternion = base[f] @ Quaternion(Vector((0, 0, 1)), math.radians(ang * sgn)); pbn.keyframe_insert("rotation_quaternion", frame=f, group="finger1-1." + s_)
            d = max(thumb_depth(MAN, s_, f) for f in samp)
            if d < 0.002: chosen = (ang * sgn, d); break
        if chosen: break
    if not chosen:
        for f in frames: pbn.rotation_quaternion = base[f]; pbn.keyframe_insert("rotation_quaternion", frame=f, group="finger1-1." + s_)
    log("thumb", s_, "was mm", round(d0 * 1000, 1), "open deg", chosen)
for _pass in (1, 2, 3, 4, 5):
    clear_fingers(MAN, 1, E["BLACK"], "man%d" % _pass)
    clear_fingers(READER, E["NEWS"], END, "reader%d" % _pass)
RD = lambda f: (Wh(READER, "eye.L") + Wh(READER, "eye.R")) / 2 if (fs(f) or True) else None
SEG = [
    # b1 (VO 0.0-1.9 s): bullet time at his temple, the camera orbits from his face to his ear; the graze on "head"
    (1, lambda: borb(1, 58, 0.16), lambda: bp(1).lerp(hd(1), 0.30), 30),
    (E["GRAZE"], lambda: borb(E["GRAZE"], 78, 0.15), lambda: bp(E["GRAZE"]).lerp(hd(E["GRAZE"]), 0.2), 30),
    (86, lambda: borb(86, 96, 0.14), lambda: bp(86).lerp(hd(86), 0.15), 30),
    # b2: the bullet leaves him; the camera eases out to his front-right: his face in the foreground, the oak behind
    # him, the bullet a dot flying away to the trunk, the bark burst behind his head on "burying itself"
    (114, lambda: borb(114, 112, 0.20), lambda: bp(114).lerp(hd(114), 0.35), 30),
    (140, lambda: hd(140) - LINE * 0.45 + PERP * 0.42 + UP * 0.03, lambda: hd(140).lerp(BARK, 0.15), 28),
    (180, lambda: hd(180) - LINE * 1.00 + PERP * 0.55 + UP * 0.06, lambda: hd(180).lerp(BARK, 0.32), 24),
    (E["IMPACT"], lambda: hd(E["IMPACT"]) - LINE * 1.15 + PERP * 0.58 + UP * 0.08, lambda: hd(E["IMPACT"]).lerp(BARK, 0.36), 24),
    (300, lambda: hd(300) - LINE * 0.95 + PERP * 0.50 + UP * 0.05, lambda: hd(300).lerp(BARK, 0.18), 26),
    # b3: he straightens and turns to the tree; the camera orbits round him to stay on his face; he walks away
    (340, lambda: hd(340) - LINE * 0.90 + PERP * 0.55 + UP * 0.05, lambda: hd(340), 28),
    (360, lambda: hd(360) + PERP * 1.05 - LINE * 0.35 + UP * 0.05, lambda: hd(360), 28),
    (372, lambda: hd(372) + PERP * 0.95 + LINE * 0.45 + UP * 0.02, lambda: hd(372), 30),
    (nf(590), lambda: hd(nf(590)) + (HIT - hd(nf(590))).normalized() * 1.2 - PERP * 0.35 - UP * 0.05, lambda: hd(nf(590)), 32),
    (nf(650), lambda: root_w(nf(650)) - W_DIR * 1.2 - PERP * 1.7 + UP * 0.8, lambda: hd(nf(650)), 30),
    (505, lambda: root_w(505) - W_DIR * 3.0 - PERP * 1.4 + UP * 2.2, lambda: hd(505), 26),
    # b4: crane up and round to the oak (the seasons strobe, <= 0.7 s with nobody), down to where he walks back in
    (520, lambda: root_w(505) - W_DIR * 3.2 - PERP * 1.0 + UP * 2.9, lambda: root_w(505) - W_DIR * 3.2 - PERP * 1.0 + UP * 2.9 + Vector((0.405, -0.72, -0.25)) * 5.0, 25),
    (541, lambda: root_w(505) - W_DIR * 3.4 - PERP * 0.6 + UP * 3.2, lambda: Vector((BARK.x, BARK.y, 3.0)), 24),
    (550, lambda: R_A - (SCAR_STAND - R_A).normalized() * 1.6 + PERP * 0.9 + UP * 1.7, lambda: SCAR_STAND + UP * 2.2, 24),
    (590, lambda: root_w(590) - (SCAR_STAND - R_A).normalized() * 1.4 + PERP * 0.9 + UP * 1.5, lambda: hd(590).lerp(BARK, 0.35), 26),
    (nf(1000), lambda: SCAR_STAND - LINE * 3.2 + PERP * 2.4 + UP * 1.6, lambda: hd(nf(1000)).lerp(BARK, 0.4), 26),
    (nf(1044), lambda: SCAR_STAND + PERP * 1.35 - LINE * 0.25 + UP * 1.6, lambda: hd(nf(1044)).lerp(BARK, 0.5), 30),
    # b5: the palm on the scar (side), the stuck axe from low beside him, then he looks up the trunk
    (nf(1092), lambda: SCAR_STAND + PERP * 1.15 - LINE * 0.10 + UP * 1.55, lambda: hd(nf(1092)).lerp(BARK, 0.5), 32),
    (nf(1108), lambda: SCAR_STAND + PERP * 2.4 - LINE * 1.4 + UP * 1.75, lambda: hd(nf(1108)), 26),
    (788, lambda: Vector((-2.95, -0.75, 1.45)), lambda: hd(788), 26),
    (nf(1126), lambda: AX_STAND - HD2 * 0.45 + SIDEX * 1.25 + UP * 1.05, lambda: hd(nf(1126)).lerp(G1, 0.45), 26),
    (nf(1190), lambda: AX_STAND - HD2 * 0.55 + SIDEX * 1.15 + UP * 0.95, lambda: hd(nf(1190)).lerp(G1, 0.45), 26),
    (nf(1240), lambda: AX_BACK - HD2 * 1.1 + SIDEX * 0.9 + UP * 1.15, lambda: hd(nf(1240)), 24),
    # b6: rise back past him to the crates: the logo low in the frame, him pressing the bundle on the trunk behind
    (930, lambda: Vector((-2.73, -1.49, 1.50)), lambda: hd(930), 26),
    (943, lambda: Vector((-4.05, -0.17, 1.60)), lambda: hd(943).lerp(LOGO, 0.3), 26),
    (954, lambda: Vector((-3.95, 2.05, 1.85)), lambda: hd(954).lerp(LOGO, 0.45), 26),
    (nf(1285), lambda: LOGO + LOGO_N * 2.6 + UP * 0.85, lambda: LOGO.lerp(DP, 0.42) - UP * 0.10, 26),
    (nf(1365), lambda: LOGO + LOGO_N * 2.3 + UP * 0.80 + SIDE * 0.25, lambda: LOGO.lerp(DP, 0.45) - UP * 0.10, 27),
    (1062, lambda: Vector((-2.40, 0.90, 0.0)) + Vector((math.cos(math.radians(135)), math.sin(math.radians(135)), 0)) * 2.6 + UP * 1.45, lambda: hd(1062).lerp(LOGO, 0.25), 27),
    (1082, lambda: Vector((-2.40, 0.90, 0.0)) + Vector((math.cos(math.radians(178)), math.sin(math.radians(178)), 0)) * 2.2 + UP * 1.70, lambda: hd(1082), 28),
    (nf(1444), lambda: MBOX + cside * 1.4 + UP * 1.0, lambda: hd(nf(1444)), 30),
    (nf(1458), lambda: MBOX + cside * 0.75 + cdir * 0.35 + UP * 0.35, lambda: MBOX.lerp(hd(nf(1458)), 0.45), 32),
    (nf(1494), lambda: FEND + DN * 0.55 + SIDE * 0.95 + UP * 0.45, lambda: FEND.lerp(hd(nf(1494)), 0.45), 30),
    (nf(1524), lambda: FEND + DN * 0.9 + SIDE * 1.6 + UP * 0.45, lambda: hd(nf(1524)), 26),
    # b7: alongside the run; over his shoulder for the blast (<= 0.7 s of fire); round to his lit face; back along
    # the line toward the tree, looking at him, until the old bullet comes past the lens and flies at him
    (nf(1565), lambda: root_w(nf(1565)) - PERP * 2.1 + LINE * 0.4 + UP * 0.35, lambda: root_w(nf(1565)) + UP * 0.5, 28),
    (nf(1612), lambda: root_w(nf(1612)) - PERP * 2.0 - LINE * 0.6 + UP * 0.45, lambda: root_w(nf(1612)) + UP * 0.55, 28),
    (E["BLAST"] - 4, lambda: hd(E["BLAST"] - 4) - LINE * 1.80 + PERP * 0.55 + UP * 0.25, lambda: P(0, 0, 1.75), 26),
    (E["BLAST"] + 26, lambda: hd(E["BLAST"] + 26) - LINE * 0.95 + PERP * 0.45 + UP * 0.12, lambda: hd(E["BLAST"] + 26).lerp(P(0, 0, 1.7), 0.6), 26),
    (E["OUT"] + 28, lambda: hd(E["OUT"] + 28) + PERP * 1.1 + LINE * 0.55 + UP * 0.02, lambda: hd(E["OUT"] + 28), 30),
    (E["OUT"] + 52, lambda: hd(E["OUT"] + 52) + LINE * 1.15 + PERP * 0.35 + UP * 0.03, lambda: hd(E["OUT"] + 52), 30),
    (1386, lambda: hd(1386) + (EXIT - hd(1386)).normalized() * 3.0 + BSIDE * 0.25 + UP * 0.03, lambda: hd(1386), 28),
    (1416, lambda: chase2(1416, back=0.30, lat=0.10, up=0.04), lambda: hd(1416), 27),
    # b8: chasing it at his face; the brief's smash to black before contact
    (nf(1960), lambda: chase2(nf(1960), back=0.08, lat=0.045, up=0.012), lambda: bp(nf(1960)) + (HEAD2 - bp(nf(1960))).normalized() * 0.07, 26),
    (nf(2000), lambda: chase2(nf(2000), back=0.08, lat=0.045, up=0.012), lambda: bp(nf(2000)) + (HEAD2 - bp(nf(2000))).normalized() * 0.07, 26),
    (nf(2040), lambda: chase2(nf(2040), back=0.08, lat=0.045, up=0.012), lambda: bp(nf(2040)) + (HEAD2 - bp(nf(2040))).normalized() * 0.07, 26),
    (1518, lambda: hd(1518) + BSIDE * 1.3 - BDIR * 0.9 + UP * 0.05, lambda: hd(1518) - BDIR * 0.2, 24),
    (nf(2090), lambda: hd(nf(2090)) + BSIDE * 0.75 - BDIR * 0.25 + UP * 0.03, lambda: hd(nf(2090)) - BDIR * 0.20, 22),
    (E["BLACK"], lambda: hd(E["BLACK"]) + BSIDE * 0.70 - BDIR * 0.25 + UP * 0.03, lambda: hd(E["BLACK"]) - BDIR * 0.20, 22),
    # b9: the hat in the grass, crane up over him and the fallen crown, up into the smoke
    (E["BLACK_END"], lambda: HP0 - LINE * 1.0 + PERP * 0.25 + UP * 0.28, lambda: HP0.lerp(LIE, 0.35) + UP * 0.08, 28),
    (nf(2270), lambda: HP0 - LINE * 1.6 + PERP * 0.6 + UP * 1.6, lambda: LIE + LINE * 1.0, 26),
    (nf(2330), lambda: LIE - LINE * 1.6 + UP * 3.4, lambda: LIE + LINE * 1.5, 26),
    (E["NEWS"] - 1, lambda: LIE - LINE * 1.4 + UP * 3.9, lambda: LIE + LINE * 1.8 + UP * 0.6, 26),
    # b10-b11: over her right shoulder onto the 1905 page; she looks up and steps to the board; round to her
    # profile with the "?" beside her; a slow push in on the "?" with her face in the foreground
    (E["NEWS"], lambda: RP + Vector((-0.46, -0.40, 1.80)), lambda: NP + Vector((0.02, 0.0, 0.03)), 30),
    (E["NEWS"] + 120, lambda: RP + Vector((-0.38, -0.44, 1.72)), lambda: NP + Vector((0.08, 0.0, 0.03)), 32),
    (LIFT + 4, lambda: RP + Vector((-0.30, -0.62, 1.70)), lambda: RP + Vector((0.40, 0.20, 1.42)), 28),
    (STEP1, lambda: NEWS + Vector((0.45, -1.75, 1.62)), lambda: NEWS + Vector((-0.30, 0.45, 1.55)), 24),
    (B["b11"], lambda: NEWS + Vector((0.30, -1.25, 1.62)), lambda: NEWS + Vector((-0.33, 0.60, 1.57)), 24),
    (END, lambda: NEWS + Vector((-0.20, -0.48, 1.58)), lambda: NEWS + Vector((-0.27, 0.60, 1.57)), 23),
]
SEG.sort(key=lambda k: k[0])
cam_d = bpy.data.cameras.new("CAM_Film"); CAM = bpy.data.objects.new("CAM_Film", cam_d); sc.collection.objects.link(CAM); sc.camera = CAM
cam_d.clip_start = 0.004; cam_d.clip_end = 900; cam_d.dof.use_dof = False; cam_d.sensor_width = 36
CAM.rotation_mode = 'QUATERNION'
keys = [(f, Vector(pf()), Vector(tf()), lens) for f, pf, tf, lens in SEG]
_pd = None
for f, p_, t_, l_ in keys:
    d_ = (t_ - p_).normalized(); ang_ = round(math.degrees(_pd.angle(d_)), 1) if _pd is not None else 0; _pd = d_
    h_ = hd(f) if f < E["NEWS"] else (Wh(READER, "eye.L") + Wh(READER, "eye.R")) / 2
    log("KEY", f, "cam", tuple(round(x, 2) for x in p_), "dir", tuple(round(x, 2) for x in d_), "turn", ang_, "head_dist", round((h_ - p_).length, 2))
LAST_H = [Vector((0, 1, 0))]
parts = [[k for k in keys if k[0] < E["NEWS"]], [k for k in keys if k[0] >= E["NEWS"]]]
TGT = {}
for ks in parts:
    fx = [pchip([(k[0], k[1][i]) for k in ks]) for i in range(3)]
    ft = [pchip([(k[0], k[2][i]) for k in ks]) for i in range(3)]
    fl = pchip([(k[0], k[3]) for k in ks])
    for f in range(ks[0][0], ks[-1][0] + 1):
        p = Vector([fx[i](f) for i in range(3)]); t = Vector([ft[i](f) for i in range(3)]); TGT[f] = t
        dn = (t - p).normalized(); hz = Vector((dn.x, dn.y, 0))
        if hz.length < 0.25:
            hz = (hz.normalized() if hz.length > 1e-4 else LAST_H[0]); dn = (hz * 0.25 + Vector((0, 0, math.copysign(0.968, dn.z))))
        LAST_H[0] = Vector((dn.x, dn.y, 0)).normalized()
        CAM.location = p; CAM.rotation_quaternion = dn.to_track_quat('-Z', 'Y'); cam_d.lens = fl(f)
        CAM.keyframe_insert("location", frame=f); CAM.keyframe_insert("rotation_quaternion", frame=f); cam_d.keyframe_insert("lens", frame=f)
# clearance: keep the lens off his body, the crates and the trunk outside the deliberate macros (b1, the chase, b8)
CLEAR = [(O["Man.body"], 0.60), (O["Man.clothes"], 0.58), (O["Crate"], 0.30), (O["Crate2"], 0.30), (O["Oak_Stump"], 0.40), (O["Oak_Band"], 0.40), (O["Oak_Top"], 0.40),
         (O["Reader.body"], 0.45), (O["Reader.clothes"], 0.43)]
push = {}
for f in range(1, END + 1):
    if f < 150 or 1400 <= f < E["BLACK_END"]: continue
    fs(f); cp = CAM.matrix_world.translation.copy(); dg_ = bpy.context.evaluated_depsgraph_get(); tot = Vector()
    for o, cl in CLEAR:
        if o.hide_render: continue
        e_ = o.evaluated_get(dg_); inv = o.matrix_world.inverted()
        ok, loc, nrm, _ = e_.closest_point_on_mesh(inv @ cp)
        if not ok: continue
        wp = o.matrix_world @ loc; d = (cp - wp).length
        if d < cl:
            n_ = (cp - wp).normalized() if d > 1e-4 else (o.matrix_world.to_3x3() @ nrm).normalized()
            if (cp - wp).dot(o.matrix_world.to_3x3() @ nrm) < 0: n_ = (o.matrix_world.to_3x3() @ nrm).normalized(); d = -d
            tot += n_ * (cl - d)
    if tot.length > 0: push[f] = tot
if push:
    log("camera clearance frames", len(push), "max", round(max(v.length for v in push.values()), 3))
    sm = {}
    for f in range(1, END + 1):
        acc = Vector(); wsum = 0.0
        for k in range(-14, 15):
            v = push.get(f + k)
            if v is not None: acc += v * (1 - abs(k) / 15.0)
            wsum += (1 - abs(k) / 15.0)
        if acc.length > 0: sm[f] = acc / wsum * 1.6
    for f, v in sm.items():
        if E["NEWS"] - 1 <= f <= E["NEWS"]: continue
        fs(f); CAM.location = CAM.location + v; CAM.keyframe_insert("location", frame=f)
quat_continuity(CAM)
# DOF on the subject (depth along the view axis)
cam_d.dof.use_dof = True
for f in range(1, END + 1):
    fs(f); cp = CAM.matrix_world.translation
    if f < 114: foc = BUL.matrix_world.translation.lerp(eyes(f), 0.45)
    elif f < E["NEWS"] and (f < 300 or E["BLAST"] - 30 <= f < 1412): foc = eyes(f)
    elif 1412 <= f < E["BLACK"]: foc = BUL.matrix_world.translation
    elif f >= E["NEWS"]: foc = RD(f).lerp(TGT[f], 0.35 if f > LIFT else 0.85)
    else: foc = TGT[f]
    vdir = (CAM.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
    d = max(0.03, (foc - cp).dot(vdir))
    cam_d.dof.focus_distance = d
    cam_d.dof.aperture_fstop = 22.0 if d < 0.2 else ((11.0 if 1412 <= f < E["BLACK"] else 5.6) if d < 0.5 else (8.0 if d < 1.5 else 11.0))
    if f >= E["NEWS"]: cam_d.dof.aperture_fstop = 11.0
    if f < 340 and f >= 114: cam_d.dof.aperture_fstop = 11.0          # his face and the trunk behind him both read
    cam_d.dof.keyframe_insert("focus_distance", frame=f); cam_d.dof.keyframe_insert("aperture_fstop", frame=f)
set_interp(CAM, 'LINEAR'); set_interp(cam_d, 'LINEAR')
# flash card: the 12 black frames and the short white into the newspaper room
bpy.ops.mesh.primitive_plane_add(size=0.05)
FC = bpy.context.active_object; FC.name = "FlashCard"; FC.parent = CAM; FC.location = (0, 0, -0.008); FC.visible_shadow = False
mf = bpy.data.materials.new("M_FlashCard"); mf.use_nodes = True; nt_ = mf.node_tree
for n_ in list(nt_.nodes):
    if n_.type != 'OUTPUT_MATERIAL': nt_.nodes.remove(n_)
em_ = nt_.nodes.new("ShaderNodeEmission"); tr_ = nt_.nodes.new("ShaderNodeBsdfTransparent"); mx_ = nt_.nodes.new("ShaderNodeMixShader")
nt_.links.new(tr_.outputs[0], mx_.inputs[1]); nt_.links.new(em_.outputs[0], mx_.inputs[2]); nt_.links.new(mx_.outputs[0], nt_.nodes["Material Output"].inputs["Surface"])
FC.data.materials.append(mf)
def flash(f, fac, strength):
    mx_.inputs["Fac"].default_value = fac; mx_.inputs["Fac"].keyframe_insert("default_value", frame=f)
    em_.inputs["Strength"].default_value = strength; em_.inputs["Strength"].keyframe_insert("default_value", frame=f)
em_.inputs["Color"].default_value = (1, 1, 1, 1)
flash(1, 0.0, 0.0); flash(E["BLACK"] - 1, 0.0, 0.0); flash(E["BLACK"], 1.0, 0.0); flash(E["BLACK_END"] - 1, 1.0, 0.0); flash(E["BLACK_END"], 0.0, 0.0)
flash(E["NEWS"] - 4, 0.0, 1.4); flash(E["NEWS"] - 2, 1.0, 1.4); flash(E["NEWS"] + 1, 1.0, 1.4); flash(E["NEWS"] + 4, 0.0, 1.4)
for fc_ in iter_fcurves(mf.node_tree.animation_data.action):
    for kp in fc_.keyframe_points: kp.interpolation = 'CONSTANT' if kp.co.x in (E["BLACK"] - 1, E["BLACK"], E["BLACK_END"] - 1) else 'LINEAR'
ld = bpy.data.lights.new("Catchlight", 'POINT'); ld.energy = 2.0; ld.shadow_soft_size = 0.02
CL = bpy.data.objects.new("Catchlight", ld); sc.collection.objects.link(CL); CL.parent = CAM; CL.location = (0, 0.05, 0)
if VO and os.path.exists(VO):
    if not sc.sequence_editor: sc.sequence_editor_create()
    se = sc.sequence_editor; strips = se.strips if hasattr(se, "strips") else se.sequences
    for s_ in list(strips): strips.remove(s_)
    strips.new_sound("VO", VO, channel=1, frame_start=1)
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = "//render/BulletHitTwice_v003_####.png"
# ------------------------------------------------------------------ props and people appear / leave only while unseen
from bpy_extras.object_utils import world_to_camera_view
def in_view(objs, f, margin=0.05):
    fs(f); dg_ = bpy.context.evaluated_depsgraph_get(); cp = CAM.matrix_world.translation
    for o in objs:
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]; pts.append(sum(pts, Vector()) / 8)
        for q in pts:
            v = world_to_camera_view(sc, CAM, q)
            if v.z > 0 and -margin <= v.x <= 1 + margin and -margin <= v.y <= 1 + margin:
                d = q - cp; o0 = cp + d.normalized() * 0.03          # start past the flash card (8 mm in front of the lens)
                hit, loc, *_ = sc.ray_cast(dg_, o0, d.normalized(), distance=d.length - 0.06)
                if not hit: return True
    return False
PB_PTS = ("head", "neck01", "spine03", "pelvis.L", "pelvis.R", "wrist.L", "wrist.R", "foot.L", "foot.R", "lowerarm01.L", "lowerarm01.R", "lowerleg01.L", "lowerleg01.R")
def person_in_view(rigs, f, margin=0.0, need=2):
    """bone points of the deformed rig inside the frame and not hidden behind scenery (>= need points)"""
    fs(f); dg_ = bpy.context.evaluated_depsgraph_get(); cp = CAM.matrix_world.translation; n = 0
    for r in rigs:
        if r.hide_render: continue
        for b in PB_PTS:
            q = Wh(r, b); v = world_to_camera_view(sc, CAM, q)
            if v.z > 0 and -margin <= v.x <= 1 + margin and -margin <= v.y <= 1 + margin:
                d = q - cp; o0 = cp + d.normalized() * 0.03
                hit, loc, nrm, idx, ob, *_ = sc.ray_cast(dg_, o0, d.normalized(), distance=d.length - 0.11)
                if not hit or (ob is not None and (ob.parent == r or ob == r)): n += 1
        if n >= need: return True
    return False
def appear_unseen(objs, f0, f1, label):
    for o in objs: o.hide_viewport = False; o.hide_render = False
    for f in range(f0, f1):
        if not in_view(objs, f):
            for o in objs: vis(o, 1, False); vis(o, f, True)
            log("appear", label, f); return f
    for o in objs: vis(o, 1, False); vis(o, f1, True)
    log("APPEAR_SEEN", label, f1); return f1
AXH = O["AxeHandle"]; DYN = O["Dynamite"]; STRAP = O["Strap"]; FUSE = O["Fuse"]
appear_unseen([AXH, O["AxeHead"]] + [o for o in O if o.name.startswith("AxeChip")], nf(800), nf(990), "axe")
appear_unseen([O["Crate"], O["Crate2"], O["CrateLid"], O["Matchbox"], O["Logo_Crate"]] + [o for o in O if o.name.startswith("SpareDyn")], nf(1046), nf(1262), "crates")
for o in (DYN, STRAP, FUSE): o.hide_viewport = False; o.hide_render = False
appear_unseen([O["Match"]], nf(1426), nf(1452), "match in hand")
# the strap ring and the sticks each appear on a frame the camera cannot see them (no common frame exists)
_sf = None
def geo_in_view(o, f, every=6):
    """points ON the object's evaluated geometry (a curve's bound box has corners hanging in the air)"""
    o.hide_viewport = False; o.hide_render = False
    fs(f); dg_ = bpy.context.evaluated_depsgraph_get(); cp = CAM.matrix_world.translation
    if o.type == 'CURVE':                  # a bare curve has no mesh: its spline points
        pts = [o.matrix_world @ Vector(bp_.co[:3]) for sp in o.data.splines for bp_ in (list(sp.bezier_points) + list(sp.points))]
    else:
        ev = o.evaluated_get(dg_); me = ev.to_mesh()
        if me is None: return True
        pts = [o.matrix_world @ v.co for v in me.vertices][::every]; ev.to_mesh_clear()
    for q in pts:
        v = world_to_camera_view(sc, CAM, q)
        if v.z > 0 and 0 <= v.x <= 1 and 0 <= v.y <= 1:
            d = q - cp; o0 = cp + d.normalized() * 0.03
            hit, loc, n_, i_, ob, *_ = sc.ray_cast(dg_, o0, d.normalized(), distance=d.length - 0.01)
            if not hit or ob in (o,): return True
    return False
_sf = next((f for f in range(740, 972) if not geo_in_view(STRAP, f, every=3)), None)       # a ring: its bound box hides its front
_bf = next((f for f in range(max(_sf or 740, 776), 972) if not geo_in_view(DYN, f) and not geo_in_view(FUSE, f)), None)
if _sf is None: _sf = 972; log("APPEAR_SEEN strap", _sf)
if _bf is None: _bf = 972; log("APPEAR_SEEN bundle", _bf)
vis(STRAP, 1, False); vis(STRAP, _sf, True)
for o in (DYN, FUSE): vis(o, 1, False); vis(o, _bf, True)
log("appear strap", _sf, "bundle", _bf)
for _o in (O["StrapBand"],): vis(_o, 1, False)
for o in [O["Matchbox"]] + [o for o in O if o.name.startswith("SpareDyn")]: vis(o, E["BLAST"], False)
for o in (DYN, STRAP, FUSE): vis(o, E["BLAST"], False)
# the young man leaves (to age) only once the camera has turned off him; the old man arrives unseen
MKIDS = [MAN] + [c for c in MAN.children if c.name != "Man.hat"]
BODY = [O["Man.body"]]
for o in MKIDS: clear_vis(o)
for o in MKIDS: vis(o, 1, True)
gone = None
for f in range(nf(724) - 6, E["BACK"] - 2):
    if not person_in_view([MAN], f, margin=0.08, need=1): gone = f; break
if gone is None: gone = E["BACK"] - 3; log("LEAVE_SEEN", gone)
for o in MKIDS: vis(o, gone, False)
back = None
for f in range(E["BACK"], E["BACK"] + 40):
    if not person_in_view([MAN], f, margin=0.08, need=1): back = f; break
if back is None: back = E["BACK"]; log("BACK_SEEN", back)
for o in MKIDS: vis(o, back, True)
log("man leaves", gone, "returns", back)
# ------------------------------------------------------------------ report: the turn rate and the no-person stretches
_prev = None; worst = []
for f in range(1, END + 1):
    fs(f); M = CAM.matrix_world.copy()
    if _prev is not None and f != E["NEWS"]:
        ang = math.degrees(_prev.to_quaternion().rotation_difference(M.to_quaternion()).angle)
        worst.append((round(min(ang, 360 - ang), 1), f))
    _prev = M
worst.sort(reverse=True); log("camera worst turns", worst[:8])
PEOPLE = [MAN, READER]
run = None; runs = []
for f in range(1, END + 1):
    seen = (E["BLACK"] <= f < E["BLACK_END"]) or person_in_view(PEOPLE, f)
    if not seen and run is None: run = f
    if seen and run is not None:
        if f - run > 6: runs.append((run, f - 1, round((f - run) / 60, 2)))
        run = None
log("no-person stretches", runs)
sc["V3"] = json.dumps({"LIFT": LIFT, "STEP1": STEP1})
json.dump(LOG, open(os.path.join(HERE, "..", "review", "camera_log.json"), "w"), indent=0)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("CAMERA_OK", OUT)
