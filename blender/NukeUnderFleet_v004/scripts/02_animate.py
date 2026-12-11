"""NukeUnderFleet v004 stage B: every event keyed in time blocks (one per VO beat), the sailors, the ONE camera.
blender -b a.blend --python 02_animate.py -- <out.blend> [vo.mp3]

Blocked at 2.4 words/s from 0.3 s (frame = 1 + round(t*60)) until the client VO arrives; BEATS below hold each beat's
first frame, so the VO retime moves every event with its words. Everything is keyed (no Scene Time, no particles)."""
import bpy, bmesh, sys, math, random, json, os
from mathutils import Vector, Matrix, Quaternion, Euler
from mathutils.bvhtree import BVHTree
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read())
exec(open(PIPE + "/hand_poses.py").read())
exec(open(HERE + "/lib_anim.py").read())
args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]; VO = args[1] if len(args) > 1 else None
random.seed(60)
O = bpy.data.objects
R_ = math.radians
def F(t): return 1 + round(t * 60)
def log(*a): print("LOG", " ".join(str(x) for x in a))

# ------------------------------------------------------------------ beats (blocking at 2.4 words/s; replaced by VO times)
# built to the client VO (word timings from pipeline/transcribe.py): every beat and event sits on its word
VOW = json.load(open(os.path.join(os.path.dirname(HERE), "NukeUnderFleet_v004_VO.words.json")))
def wi(word, after=0):
    for i in range(after, len(VOW)):
        if VOW[i][2].lower().strip(".,!?").startswith(word.lower()): return i
    raise KeyError(word)
BEAT_W = [0, wi("then"), wi("Navy") - 1, wi("so"), wi("sitting") - 2, wi("Other"), wi("and"), wi("experiment") - 1, wi("Instead")]
BEAT_T = [VOW[i][0] for i in BEAT_W]
END_T = VOW[-1][1] + 0.5
B = [F(x) for x in BEAT_T] + [F(END_T)]
END = B[-1]
sc.frame_start, sc.frame_end = 1, END
log("BEATS", B, "END", END, [VOW[i][2] for i in BEAT_W])
def WF(word, after=0): return F(VOW[wi(word, after)][0])
DET = WF("detonated")
LSMW = WF("LSM")
PULV = WF("pulverized")
RAD = WF("radiation")
DESTR = WF("destroyed")
ERASE = WF("erased")
FE = WF("was", wi("closest")) + 2      # the "60" fragment is gone on "bomb was"; "practically erased" plays on the crew's faces
WORDS = [BEAT_W[i + 1] - BEAT_W[i] for i in range(len(BEAT_W) - 1)] + [len(VOW) - BEAT_W[-1]]; WPS = None
log("EVENTS det", DET, "lsm", LSMW, "pulv", PULV, "rad", RAD, "destr", DESTR, "erase", ERASE)

def key_vec(obj, path, f, v, interp=None):
    setattr(obj, path, v); obj.keyframe_insert(path, frame=f)
def key_series(obj, path, keys, interp='BEZIER'):
    for f, v in keys:
        setattr(obj, path, v); obj.keyframe_insert(path, frame=f)
    if obj.animation_data and obj.animation_data.action:
        for fc in iter_fcurves(obj.animation_data.action):
            if fc.data_path == path:
                for kp in fc.keyframe_points: kp.interpolation = interp
def node_val(mat_or_tree, node, keys, sock=None, interp='BEZIER'):
    nt = mat_or_tree.node_tree if hasattr(mat_or_tree, "node_tree") else mat_or_tree
    n = nt.nodes[node]
    s_ = n.outputs[0] if sock is None and n.type == 'VALUE' else (n.inputs[sock] if sock is not None else n.inputs[0])
    for f, v in keys:
        s_.default_value = v; s_.keyframe_insert("default_value", frame=f)
    ad = nt.animation_data
    if ad and ad.action:
        for fc in iter_fcurves(ad.action):
            for kp in fc.keyframe_points: kp.interpolation = interp if kp.co.x in [k[0] for k in keys] else kp.interpolation
def vis(obj, f, show):
    obj.hide_render = not show; obj.hide_viewport = not show
    obj.keyframe_insert("hide_render", frame=f); obj.keyframe_insert("hide_viewport", frame=f)
    for fc in iter_fcurves(obj.animation_data.action):
        if fc.data_path in ("hide_render", "hide_viewport"):
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

# ================================================================== FX clock (idle waves)
FX_T = O["FX_Time"]
key_series(FX_T, "location", [(1, Vector((0, 0, 0))), (END + 60, Vector(((END + 59) / 60.0, 0, 0)))], 'LINEAR')

# ================================================================== B1: the bomb sinks on its cable (f1 .. B[1])
CT = Vector(sc["CABLE_TOP"])
BOMB = O["Bomb"]
def bomb_z(f):
    # already moving at frame 1 (falling fast), the winch brakes it to 27 m by ~B1 end, a small bounce, then it hangs
    return pchip([(1, -7.0), (60, -15.5), (150, -24.6), (B[1] - 10, -27.25), (B[1] + 20, -26.9), (B[1] + 60, -27.0)])(f)
def bomb_swing(f):
    return 3.0 * math.sin((f - 1) / 38.0) * math.exp(-(f - 1) / 260.0)
for f in range(1, B[1] + 80, 2):
    BOMB.location = (CT.x, CT.y, bomb_z(f)); BOMB.rotation_euler = (R_(bomb_swing(f)), R_(bomb_swing(f + 20) * 0.6), 0)
    BOMB.keyframe_insert("location", frame=f); BOMB.keyframe_insert("rotation_euler", frame=f)
# the cable: point 0 on the bomb's lifting eye, point 1 at the davit tip
CAB = O["Cable"]; pts = CAB.data.splines[0].points
pts[1].co = (CT.x, CT.y, CT.z, 1)
for f in list(range(1, B[1] + 80, 2)) + [DET]:
    z_ = bomb_z(min(f, B[1] + 79)) + 1.86
    pts[0].co = (CT.x, CT.y, z_, 1); pts[0].keyframe_insert("co", frame=f)
pts[1].keyframe_insert("co", frame=1)
# bubbles stream up from the falling caisson (each released at a time, rising and wobbling; above the surface they are hidden)
for i, b_ in enumerate(O[n] for n in sorted(x.name for x in O if x.name.startswith("Bubble"))):
    f0 = 1 + int(i * (B[1] - 20) / 36.0) - 40
    ox, oy = random.uniform(-0.9, 0.9), random.uniform(-0.9, 0.9)
    for f in range(max(1, f0), min(f0 + 260, B[1] + 200), 4):
        z0 = bomb_z(max(1, f0)) + 2.2
        z_ = z0 + (f - f0) * 0.11
        b_.location = (CT.x + ox + 0.25 * math.sin(f * 0.21 + i), CT.y + oy + 0.25 * math.cos(f * 0.17 + i), min(z_, -0.25))
        b_.keyframe_insert("location", frame=f)
    b_.hide_render = False
    vis(b_, 1, True); vis(b_, min(f0 + 260, B[1] + 200), False)

# ================================================================== B2-B3: the three sailors cross the well deck, then leave
SAILORS = [O["Sailor1"], O["Sailor2"], O["Sailor3"]]
CTRL = {}; HUM = {}
for r in SAILORS:
    CTRL[r.name] = make_human_ctrl(r)
    add_hand_limits(r)
    for pb in r.pose.bones: pb.rotation_mode = 'QUATERNION'
    for s in "LR":
        lo = r.pose.bones["lowerarm01." + s]; lo.use_ik_limit_x = True; lo.ik_min_x = R_(-40); lo.ik_max_x = R_(145)
    HUM[r.name] = Human(CTRL[r.name])
WELL_Z = 0.9
WALK0, WALK1 = B[1] + 60, B[2] + 175          # they walk forward along the well toward the bow (camera ahead of them)
LANES = {"Sailor1": (1.5, -2.6, 0.0), "Sailor2": (0.1, -1.4, 18.0), "Sailor3": (-1.3, -3.4, 34.0)}
def walk_path(name):
    y, x0, df = LANES[name]
    def p(f):
        u = max(0.0, min(1.0, (f - WALK0 - df) / float(WALK1 - WALK0)))
        return Vector((x0 + 8.6 * u, y, 0.0))
    return p
for r in SAILORS:
    r.location = (0, 0, WELL_Z); r.keyframe_insert("location", frame=1)
    H = HUM[r.name]; p = walk_path(r.name); df = LANES[r.name][2]
    yaw = lambda f: 90.0
    # standing at the start (weight shift), then a brisk walk
    for f in range(1, WALK0 + int(df) + 1, 20):
        H.key_root(f, Vector((p(f).x, p(f).y, H.root_head.z - 0.01)), yaw=90.0, flex=1.0, side=1.5 * math.sin(f / 40.0))
        H.key_spine(f, flex=2.0, head=(0.0, 0.0))
        for s in "LR": H.key_foot(s, f, H.foot_xy(s, p(f), 90.0), 90.0)
    H.walk(p, yaw, WALK0 + int(df), WALK1 + int(df), stride=0.78, duty=0.6, lift=0.08, bob=0.02, crouch=0.02, lean=5.0, step=2)
    # relaxed arm swing: IK hand targets beside the thighs, elbows softly bent and pointing back
    BN = r.data.bones; rh = H.root_head
    for f in range(1, min(WALK1 + int(df) + 30, B[2] + 208), 3):
        pf = p(f); Ry = Matrix.Rotation(R_(90.0), 3, 'Z')
        walking = f > WALK0 + df
        ph = 2 * math.pi * max(0.0, (pf.x - LANES[r.name][1])) / (2 * 0.78)
        for s, sx in (("L", 1), ("R", -1)):
            sh = BN["upperarm01." + s].head_local
            swing = (0.13 * math.sin(ph + (0 if s == "L" else math.pi))) if walking else 0.0
            off = Vector((sx * 0.10, -swing, -0.60))
            shw = Vector((pf.x, pf.y, 0)) + Ry @ Vector((sh.x - rh.x, sh.y - rh.y, sh.z))
            Wp = shw + Ry @ off
            d_ = Ry @ Vector((0, -0.15 - swing * 0.6, -1.0)); n_ = Ry @ Vector((-sx, 0.0, 0.0))
            pole = shw + Ry @ Vector((sx * 0.25, 0.6, -0.35))
            H.key_hand(s, f, Wp, d_, n_, pole=pole)
    for s in "LR": apply_pose(r, s, "relaxed", 1)
# Sailor2 glances up at the camera, worried (brows up), then looks ahead again
S2 = CTRL["Sailor2"]
GL = pchip([(B[2] + 60, 0.0), (B[2] + 90, 1.0), (B[2] + 150, 0.85), (B[2] + 180, 0.0)])
w0 = WALK0 + int(LANES["Sailor2"][2])
for f in range(B[2] + 60 + ((B[2] + 60 - w0) % 2), B[2] + 182, 2):      # same frames as the walk's spine keys (no interleave)
    u = GL(f)
    for n, w in Human.HEAD_W.items():
        S2.key_rot(n, f, [("X", -22.0 * u * w), ("Z", 10.0 * u * w)])     # chin up toward the camera, a slight turn
try:
    key_face(O["Sailor2"], B[2] + 60, brow=0.0, jaw=0.0)
    key_face(O["Sailor2"], B[2] + 90, brow=0.9, jaw=0.2)
    key_face(O["Sailor2"], B[2] + 150, brow=0.8, jaw=0.1)
    key_face(O["Sailor2"], B[2] + 185, brow=0.2, jaw=0.0)
    blinks(O["Sailor2"], [B[2] + 40, B[2] + 125])
except Exception as e:
    log("face keys skipped", e)

# hats: Child Of the head bone, the inner rim seated on the hair
def seat_hat(rig, hat, yaw_deg=90.0):
    body = [c for c in rig.children if c.type == 'MESH' and c.name.endswith(".body")][0]
    sc.frame_set(1)
    gi = body.vertex_groups["head"].index
    top_rest = max((v.co for v in body.data.vertices if any(g.group == gi and g.weight > 0.5 for g in v.groups)), key=lambda c: c.z)
    hb0 = rig.pose.bones["head"]
    top = rig.matrix_world @ (hb0.matrix @ hb0.bone.matrix_local.inverted()) @ (body.matrix_local @ top_rest)
    hb = rig.pose.bones["head"]; Mh = rig.matrix_world @ hb.matrix
    fwd = (Mh.to_3x3() @ Vector((0, 0, -1))).normalized() if False else None
    hat.parent = rig; hat.parent_type = 'BONE'; hat.parent_bone = "head"
    yaw = Matrix.Rotation(R_(yaw_deg), 4, 'Z')
    hat.matrix_world = Matrix.Translation(top + Vector((-0.012, 0, -0.068))) @ yaw @ Matrix.Rotation(R_(-9), 4, 'X')
    log("HAT", rig.name, tuple(round(x, 3) for x in top))
for r in SAILORS: seat_hat(r, O[r.name + "_Hat"])

# two deck hands at the starboard bow rail, watching the bomb go down; hands relaxed at their sides (no rail contact), heads
# down to the water; parented to the bow section; hidden once the camera has turned aft over the rail
DECKS = [O["Deck1"], O["Deck2"]]
RAILB = O["Rail_LSM_Bow_-1"]
def rail_y(x):
    pts = [RAILB.matrix_world @ Vector(p_.co[:3]) for sp in RAILB.data.splines for p_ in sp.points]
    near = sorted(pts, key=lambda q: abs(q.x - x))[:2]; return sum(q.y for q in near) / 2
for i_, r in enumerate(DECKS):
    c_ = make_human_ctrl(r); add_hand_limits(r)
    for pb in r.pose.bones: pb.rotation_mode = 'QUATERNION'
    for s_ in "LR":
        lo = r.pose.bones["lowerarm01." + s_]; lo.use_ik_limit_x = True; lo.ik_min_x = R_(-40); lo.ik_max_x = R_(145)
    H = Human(c_); x_ = 22.0 + 1.6 * i_; y_ = rail_y(x_) + 0.55; yw = 0.0
    bow = O["LSM_Bow"]; r.location = (0, 0, 2.95)
    r.parent = bow; r.matrix_parent_inverse = bow.matrix_world.inverted()
    Ry = Matrix.Rotation(R_(yw), 3, 'Z'); rh = H.root_head; BN = r.data.bones
    for f, hd in ((1, (16.0, 0.0)), (230, (18.0, -14.0 if i_ == 0 else 10.0)), (300, (20.0, -10.0 if i_ == 0 else 6.0)), (400, (18.0, 0.0))):
        H.key_root(f, Vector((x_, y_, rh.z - 0.01)), yaw=yw, flex=4.0)
        H.key_spine(f, flex=8.0, head=hd)
        for s_ in "LR": H.key_foot(s_, f, H.foot_xy(s_, Vector((x_, y_, 0)), yw), yw)
        for s_, sx in (("L", 1), ("R", -1)):
            sh = BN["upperarm01." + s_].head_local
            shw = Vector((x_, y_, 0)) + Ry @ Vector((sh.x - rh.x, sh.y - rh.y, sh.z))
            H.key_hand(s_, f, shw + Ry @ Vector((sx * 0.10, -0.04, -0.60)), Ry @ Vector((0, -0.15, -1.0)), Ry @ Vector((-sx, 0.0, 0.0)),
                       pole=shw + Ry @ Vector((sx * 0.25, 0.6, -0.35)))
    for s_ in "LR": apply_pose(r, s_, "relaxed", 1)
    seat_hat(r, O[r.name + "_Hat"], yaw_deg=yw)
    vis(r, 1, True); vis(r, 400, False)
    for c in r.children:
        vis(c, 1, True); vis(c, 400, False)
    log("DECK", r.name, "at", round(x_, 2), round(y_, 2))

# into the whaleboat (while the camera looks away): Child Of the boat, seated on the thwarts
WB = O["Whaleboat"]
BOARD = B[2] + 210
# the boat pulls away from LSM-60 and runs 175 m south-west, swings round to face ground zero and waits there with the crew
# watching (the detonation, the flash and the dome happen in front of them); while the camera whips out over the column at B4
# the boat jumps (off screen) to its far stop 1.15 km out, where it stays for the aftermath
STOP_NEAR = Vector((-165.0, -58.3, 0.0)); T_JUMP = B[4] + 8; TURN0 = B[3] + 62
BOAT_PATH = [(1, Vector((12.0, -14.5, 0.0))), (BOARD, Vector((12.0, -14.5, 0.0))), (BOARD + 25, Vector((2.0, -28.0, 0.0))),
             (BOARD + 60, Vector((-50.0, -48.0, 0.0))), (B[3] + 40, Vector((-125.0, -58.0, 0.0))), (B[3] + 70, Vector((-162.0, -58.0, 0.0))),
             (T_JUMP - 1, STOP_NEAR)]
BOAT_STOP = Vector((-1090.6, 364.9, 0.0));     # 1.15 km out (outside the surge), 500 m beyond the carrier: every event happens behind the crew
# at both stops the bow (the way the crew faces) points along +x: ground zero lies within 20 degrees of it, and the aftermath
# framing was built round that heading. (The boat was in QUATERNION mode before, so its yaw keys never applied.)
WB.rotation_mode = 'XYZ'
YAW_GZ = 0.0; YAW_NEAR = 0.0
_bp = [pchip([(k[0], k[1][i]) for k in BOAT_PATH]) for i in range(3)]
def boat_pos(f):
    if f >= T_JUMP: return BOAT_STOP + (Vector((-1091.5, 365.2, 0.0)) - BOAT_STOP) * ((f - T_JUMP) / max(1, END - T_JUMP))
    return Vector([_bp[i](min(f, T_JUMP - 1)) for i in range(3)])
prev_yaw = None; last_yaw = None
for f in sorted(set(range(1, END + 1, 2)) | {T_JUMP - 1, T_JUMP, END}):
    pv = boat_pos(f)
    if f < TURN0:
        hd_ = boat_pos(f + 4) - pv; yaw_ = math.atan2(hd_.y, hd_.x) if hd_.length > 0.05 else R_(40); prev_yaw = yaw_
    elif f < T_JUMP:
        k_ = min(1.0, (f - TURN0) / 45.0); k_ = k_ * k_ * (3 - 2 * k_)
        d_ = (YAW_NEAR - prev_yaw + math.pi) % (2 * math.pi) - math.pi
        yaw_ = prev_yaw + d_ * k_
    else:
        yaw_ = YAW_GZ
    if last_yaw is not None:      # unwrap so the rotation keys never spin through 2 pi
        yaw_ = last_yaw + ((yaw_ - last_yaw + math.pi) % (2 * math.pi) - math.pi)
    last_yaw = yaw_
    WB.location = pv + Vector((0, 0, 0.08 * math.sin(f / 23.0)))
    WB.rotation_euler = (R_(1.2 * math.sin(f / 31.0)), R_(-2.0 if f > BOARD else 0.0), yaw_)
    WB.keyframe_insert("location", frame=f); WB.keyframe_insert("rotation_euler", frame=f)
for fc in iter_fcurves(WB.animation_data.action):
    if fc.data_path in ("location", "rotation_euler"):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT' if abs(kp.co[0] - (T_JUMP - 1)) < 0.5 else 'LINEAR'
log("BOAT near stop", tuple(round(v, 1) for v in STOP_NEAR), "jump to far stop at", T_JUMP)
# the wake grows in as the boat pulls away and dies as it stops
WK = O["WB_Wake"]
for f_, sc_, hd in ((1, 0.02, True), (BOARD - 1, 0.02, True), (BOARD, 0.02, False), (BOARD + 30, 1.0, False),
                     (B[3] + 55, 1.0, False), (B[3] + 85, 0.02, False), (B[3] + 86, 0.02, True)):
    WK.scale = (sc_, sc_ ** 0.5, 1.0); WK.hide_render = hd; WK.hide_viewport = hd
    WK.keyframe_insert("scale", frame=f_); WK.keyframe_insert("hide_render", frame=f_); WK.keyframe_insert("hide_viewport", frame=f_)
HAND_FW, HAND_SIDE, HAND_Z = 0.30, 1.25, 0.52      # first guess (keyed below, then replaced by the surface-placed palms)
PALM_FW, PALM_SIDE, PALM_SKIN = 0.20, 0.10, 0.012
SEATS = {"Sailor1": (1.4, 0.0, 100.0), "Sailor2": (-0.2, 0.0, 100.0), "Sailor3": (-1.8, 0.0, 100.0)}
for r in SAILORS:
    cn = r.constraints.new('CHILD_OF'); cn.target = WB; cn.name = "InBoat"
    cn.inverse_matrix = Matrix.Identity(4)
    cn.influence = 0.0; cn.keyframe_insert("influence", frame=BOARD - 1)
    cn.influence = 1.0; cn.keyframe_insert("influence", frame=BOARD)
    r.location = (0, 0, WELL_Z); r.keyframe_insert("location", frame=BOARD - 1)
    r.location = (0, 0, 0.0); r.keyframe_insert("location", frame=BOARD)
    for fc in iter_fcurves(r.animation_data.action):
        if fc.data_path in ("location", 'constraints["InBoat"].influence'):
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    H = HUM[r.name]; sx, sy, yw = SEATS[r.name]
    for f in (BOARD, END):
        seat = Vector((sx, sy, 0.0))
        H.key_root(f, Vector((sx, sy, 0.56)), yaw=yw, flex=-4.0)
        H.key_spine(f, flex=10.0, head=(-12.0, 25.0 if r.name == "Sailor2" else -10.0))
        fw = Vector((math.cos(R_(yw - 90)), math.sin(R_(yw - 90)), 0))
        for s, so in (("L", 0.13), ("R", -0.13)):
            side = Vector((-fw.y, fw.x, 0)) * so
            fp = seat + fw * 0.48 + side
            H.key_foot(s, f, Vector((fp.x, fp.y)), yw, lift=-0.05)
            # seated: hands resting on the thighs, palms down, elbows soft and pointing back-out
            hp = seat + fw * HAND_FW + side * HAND_SIDE + Vector((0, 0, HAND_Z))     # palm down ON the thigh (finger scan: no sinking into the bench)
            H.key_hand(s, f, hp, fw, Vector((0, 0, -1.0)), pole=seat + side * 3.0 - fw * 0.4 + Vector((0, 0, 0.7)))

# hold every pose curve at its last on-deck value until the off-screen hand-off into the boat (no sliding together on the
# deck between the end of the walk and BOARD; the finger scan found a hand brushing a hat there)
for r in SAILORS:
    for fc in iter_fcurves(r.animation_data.action):
        if not fc.data_path.startswith("pose.bones"): continue
        before = [k for k in fc.keyframe_points if k.co[0] < BOARD - 1]
        if not before or any(abs(k.co[0] - (BOARD - 1)) < 0.5 for k in fc.keyframe_points): continue
        last = max(before, key=lambda k: k.co[0])
        if not any(k.co[0] >= BOARD for k in fc.keyframe_points): continue
        kp = fc.keyframe_points.insert(BOARD - 1, last.co[1]); kp.interpolation = 'CONSTANT'
        last.interpolation = 'CONSTANT'
    log("HOLD", r.name, "pose held from the end of the walk to BOARD-1")

# the crew's reaction in the boat: wide eyes (brows up), jaws dropping, as the column goes up
for r in SAILORS:
    key_face(r, DET - 8, brow=0.0, jaw=0.0)
    key_face(r, DET + 14, brow=0.95, jaw=0.45)     # the flash in front of them
    key_face(r, B[4] + 30, brow=0.95, jaw=0.45)
    key_face(r, B[4] + 100, brow=0.85, jaw=0.35)
    key_face(r, PULV + 12, brow=1.0, jaw=0.5)      # "pulverized"
    key_face(r, B[5], brow=0.6, jaw=0.2)
    key_face(r, B[5] + 70, brow=0.75, jaw=0.3)
    key_face(r, B[6] + 10, brow=1.0, jaw=0.5)      # the ships going down
    key_face(r, B[6] + 62, brow=0.9, jaw=0.45)

# relaxed hands beside the thighs, as before, but every hand is measured (director's finger scan: no finger may sink into the
# bench, the clothes or the body): its wrist target is raised in 4 mm steps until its evaluated vertices clear the boat by
# >= 0.5 mm and the body / outfit (arms and sleeves excluded) by >= -2.5 mm (inside the 3 mm tolerance); that target is keyed
# at every seated frame
REF = B[4] + 70
HANDG_ = ("finger", "thumb", "metacarpal", "hand", "palm"); ARMG_ = HANDG_ + ("wrist", "lowerarm", "upperarm", "clavicle", "shoulder")
def dom_groups(r, ob, dg_):
    bones = set(b.name for b in r.data.bones); gname = {i: g.name for i, g in enumerate(ob.vertex_groups) if g.name in bones}
    ev = ob.evaluated_get(dg_); me_ = ev.to_mesh(); out = []
    for v in me_.vertices:
        ws = [(g.weight, gname[g.group]) for g in v.groups if g.group in gname]; out.append(max(ws)[1].lower() if ws else "")
    ev.to_mesh_clear(); return out
def bvh_of(ob, dg_, drop=None):
    ev = ob.evaluated_get(dg_); me_ = ev.to_mesh(); mw_ = ob.matrix_world
    vs = [mw_ @ v.co for v in me_.vertices]; ps = [tuple(p.vertices) for p in me_.polygons if drop is None or not any(i in drop for i in p.vertices)]
    ev.to_mesh_clear(); return BVHTree.FromPolygons(vs, ps)
sc.frame_set(REF); dg_ = bpy.context.evaluated_depsgraph_get()
HAND_KEYS = {}
for r in SAILORS:
    H = HUM[r.name]; sx, sy, yw = SEATS[r.name]
    seat = Vector((sx, sy, 0.0)); fw = Vector((math.cos(R_(yw - 90)), math.sin(R_(yw - 90)), 0)); sideL = Vector((-fw.y, fw.x, 0))
    body = bpy.data.objects[r.name + ".body"]; suit = next(o for o in bpy.data.objects if o.name.startswith(r.name + ".") and "casualsuit" in o.name)
    bdom = dom_groups(r, body, dg_); sdom = dom_groups(r, suit, dg_)
    arm_b = set(i for i, n in enumerate(bdom) if any(k in n for k in ARMG_)); arm_s = set(i for i, n in enumerate(sdom) if any(k in n for k in ARMG_))
    SOFT = [bvh_of(body, dg_, arm_b), bvh_of(suit, dg_, arm_s)]; HARD = bvh_of(WB, dg_)
    for s_, so in (("L", 0.13), ("R", -0.13)):
        side = sideL * so
        probes = [i for i, n in enumerate(bdom) if n.endswith("." + s_.lower()) and any(k in n for k in HANDG_)]
        pole = seat + side * 3.0 - fw * 0.4 + Vector((0, 0, 0.7))
        def clearance(lift):
            hp = seat + fw * 0.30 + side * 1.25 + Vector((0, 0, 0.52 + lift))
            H.key_hand(s_, REF, hp, fw, Vector((0, 0, -1.0)), pole=pole)
            sc.frame_set(REF - 1); sc.frame_set(REF); dg2 = bpy.context.evaluated_depsgraph_get()
            ev = body.evaluated_get(dg2); me_ = ev.to_mesh(); mw_ = body.matrix_world; soft = hard = 9.0
            for i in probes:
                p = mw_ @ me_.vertices[i].co
                for t in SOFT:
                    loc, nrm, _, _ = t.find_nearest(p, 0.3)
                    if loc is not None: soft = min(soft, (p - loc).dot(nrm))
                loc, nrm, _, _ = HARD.find_nearest(p, 0.3)
                if loc is not None: hard = min(hard, (p - loc).dot(nrm))
            ev.to_mesh_clear(); return soft, hard
        lift = 0.0
        for k in range(60):
            soft, hard = clearance(lift)
            if soft >= -0.0025 and hard >= 0.0005: break
            lift += 0.004
        pb = r.pose.bones["IK_hand." + s_]; HAND_KEYS[(r.name, s_)] = (pb.location.copy(), pb.rotation_quaternion.copy())
        for f in (BOARD, END):
            H.key_hand(s_, f, seat + fw * 0.30 + side * 1.25 + Vector((0, 0, 0.52 + lift)), fw, Vector((0, 0, -1.0)), pole=pole)
        log("HAND", r.name, s_, "lift %.3f m: body/outfit %.1f mm, boat %.1f mm" % (lift, soft * 1000, hard * 1000))
def key_rest_hand(r, s_, f):
    pb = r.pose.bones["IK_hand." + s_]; pb.location, pb.rotation_quaternion = HAND_KEYS[(r.name, s_)]
    pb.keyframe_insert("location", frame=f, group=pb.name); pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)

def key_rest_up(r, s_, f, dz, back, fw):
    # the resting hand raised dz and drawn back from the thwart in front of the seat, in its resting orientation (the
    # finger scan found the fingertips swinging forward into the thwart's back face as the hand rose)
    sc.frame_set(f)          # first: frame_set re-applies the animation to the pose
    pb = r.pose.bones["IK_hand." + s_]; pb.location, pb.rotation_quaternion = HAND_KEYS[(r.name, s_)]
    bpy.context.view_layer.update()
    Mw = r.matrix_world @ pb.matrix
    Mw.translation += (WB.matrix_world.to_3x3() @ fw).normalized() * (-back) + Vector((0, 0, dz))
    pb.matrix = r.matrix_world.inverted() @ Mw
    pb.keyframe_insert("location", frame=f, group=pb.name); pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)

SHADE0, SHADE1 = B[6] + 205, B[6] + 285          # around the surge reaching the carrier
for i_, r in enumerate(SAILORS):
    H = HUM[r.name]; sx, sy, yw = SEATS[r.name]
    seat = Vector((sx, sy, 0.0)); fw = Vector((math.cos(R_(yw - 90)), math.sin(R_(yw - 90)), 0))
    sideL = Vector((-fw.y, fw.x, 0)); sideR = -sideL
    rest_hp = seat + fw * HAND_FW + sideR * 0.13 * HAND_SIDE + Vector((0, 0, HAND_Z))
    rest_pole = seat + sideR * 0.13 * 3.0 - fw * 0.4 + Vector((0, 0, 0.7))
    sc.frame_set(SHADE0 + 10); pb = r.pose.bones["head"]; hc = (pb.head + pb.tail) / 2
    W = hc + fw * 0.23 + Vector((0, 0, 0.06)) + sideR * 0.09      # in front of the brow, clear of the hat brim (finger scan: +2 cm)
    d_ = (sideL + fw * 0.35).normalized(); n_ = Vector((0, 0, -1.0))
    pole = hc + sideR * 0.55 - Vector((0, 0, 0.30)) + fw * 0.10
    o_ = (i_ - 1) * 4
    W_mid = hc + fw * 0.34 + Vector((0, 0, -0.10)) + sideR * 0.12      # the hand arcs up in front of the chin (clear of hair, face, brim)
    for f, up_ in ((SHADE0 - 15 + o_, False), (SHADE0 - 11 + o_, "lift"), (SHADE0 - 5 + o_, "mid"), (SHADE0 + 5 + o_, True), (SHADE1 + o_, True),
                   (SHADE1 + 15 + o_, "mid"), (SHADE1 + 24 + o_, "lift"), (SHADE1 + 30 + o_, False)):
        if up_ == "lift": key_rest_up(r, "R", f, 0.14, 0.0, fw)
        elif up_ == "mid": H.key_hand("R", f, W_mid, d_, n_, pole=pole)
        elif up_: H.key_hand("R", f, W, d_, n_, pole=pole)
        else:
            H.key_hand("R", f, rest_hp, fw, Vector((0, 0, -1.0)), pole=rest_pole)    # keys the elbow pole back to rest
            key_rest_hand(r, "R", f)                                               # then the surface-placed palm
    key_face(r, SHADE0 - 10, brow=0.6, jaw=0.2)
    key_face(r, SHADE0 + 8, brow=-0.5, jaw=0.15, squint=0.7)
    key_face(r, SHADE1, brow=-0.4, jaw=0.15, squint=0.6)
    key_face(r, SHADE1 + 40, brow=0.5, jaw=0.2)
    key_face(r, B[7] - 10, brow=0.6, jaw=0.2)
    key_face(r, B[7] + 10, brow=0.85, jaw=0.35)    # the carrier listing
    key_face(r, B[7] + 60, brow=0.8, jaw=0.3)
    key_face(r, END - 110, brow=0.6, jaw=0.2)
    key_face(r, END - 70, brow=0.95, jaw=0.4)
    key_face(r, END, brow=0.85, jaw=0.35)

# ================================================================== B4: detonation (flash, slick, dome)
M_W = bpy.data.materials["M_Water"]
node_val(M_W, "FLASH", [(1, 0.0), (DET - 1, 0.0), (DET + 2, 30.0), (DET + 14, 6.0), (DET + 60, 0.0)])
node_val(M_W, "SLICK_R", [(1, 0.0), (DET, 0.0), (DET + 40, 320.0), (DET + 90, 700.0)])
node_val(M_W, "SLICK_A", [(1, 0.0), (DET, 0.0), (DET + 3, 0.9), (DET + 70, 0.5), (DET + 110, 0.0)])
node_val(M_W, "FOAM_R", [(1, 0.0), (DET + 30, 0.0), (DET + 160, 160.0), (B[5], 420.0), (B[6], 560.0), (B[7], 300.0), (B[8] - 40, 40.0), (B[8] + 40, 0.0)])
FL = O["FX_FlashCore"]
# the detonation flash seen from the surface: a white-orange bloom at ground zero for a few frames (keyed, no pop)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0, location=(0, 0, 0))
SF = bpy.context.active_object; SF.name = "FX_SurfaceFlash"; bpy.data.collections["FX"].objects.link(SF) if SF.name not in bpy.data.collections["FX"].objects else None
msf = bpy.data.materials.new("M_SurfaceFlash"); msf.use_nodes = True
pf = msf.node_tree.nodes["Principled BSDF"]; pf.inputs["Emission Color"].default_value = (1.0, 0.88, 0.65, 1); pf.inputs["Emission Strength"].default_value = 25.0
pf.inputs["Base Color"].default_value = (1, 1, 1, 1); SF.data.materials.append(msf); SF.visible_shadow = False
# v004: a soft glow (bright core fading to nothing at the rim), not a hard white disk
_N, _L = msf.node_tree.nodes, msf.node_tree.links
_out = next(n for n in _N if n.bl_idname == "ShaderNodeOutputMaterial")
for _n in list(_N):
    if _n.name != _out.name: _N.remove(_n)
_lw = _N.new("ShaderNodeLayerWeight"); _lw.inputs["Blend"].default_value = 0.5
_pw = _N.new("ShaderNodeMath"); _pw.operation = 'POWER'; _pw.inputs[1].default_value = 1.6; _L.new(_lw.outputs["Facing"], _pw.inputs[0])
_inv = _N.new("ShaderNodeMath"); _inv.operation = 'SUBTRACT'; _inv.inputs[0].default_value = 1.0; _L.new(_pw.outputs[0], _inv.inputs[1])
_em = _N.new("ShaderNodeEmission"); _em.inputs["Color"].default_value = (1.0, 0.88, 0.65, 1); _c3 = _N.new("ShaderNodeMath"); _c3.operation = 'POWER'; _c3.inputs[1].default_value = 4.0; _L.new(_inv.outputs[0], _c3.inputs[0])
_cs = _N.new("ShaderNodeMath"); _cs.operation = 'MULTIPLY'; _cs.inputs[1].default_value = 5.0; _L.new(_c3.outputs[0], _cs.inputs[0]); _L.new(_cs.outputs[0], _em.inputs["Strength"])
_tr = _N.new("ShaderNodeBsdfTransparent"); _mx = _N.new("ShaderNodeMixShader")
_al = _N.new("ShaderNodeMath"); _al.operation = 'MULTIPLY'; _al.inputs[1].default_value = 0.6; _L.new(_c3.outputs[0], _al.inputs[0]); _L.new(_al.outputs[0], _mx.inputs[0]); _L.new(_tr.outputs[0], _mx.inputs[1]); _L.new(_em.outputs[0], _mx.inputs[2]); _L.new(_mx.outputs[0], _out.inputs["Surface"])
for _p in SF.data.polygons: _p.use_smooth = True
_ss = SF.modifiers.new("smooth", 'SUBSURF'); _ss.levels = _ss.render_levels = 2
key_series(SF, "scale", [(1, Vector((0.001,) * 3)), (DET - 1, Vector((0.001,) * 3)), (DET + 2, Vector((30.0, 30.0, 5.0))), (DET + 7, Vector((55.0, 55.0, 8.0))), (DET + 16, Vector((0.001,) * 3))])
vis(SF, 1, False); vis(SF, DET - 1, True); vis(SF, DET + 17, False)
key_series(FL, "scale", [(1, Vector((0.001,) * 3)), (DET - 1, Vector((0.001,) * 3)), (DET + 2, Vector((6.0,) * 3)), (DET + 18, Vector((18.0,) * 3)), (DET + 40, Vector((0.001,) * 3))])
DOME_K = [(1, (0.001, 0.001)), (DET + 6, (0.001, 0.001)), (DET + 30, (55.0, 30.0)), (DET + 62, (105.0, 52.0)), (DET + 110, (140.0, 34.0)),
          (DET + 170, (165.0, 12.0)), (DET + 240, (175.0, 0.0))]
for f, (r_, h_) in DOME_K:
    O["FX_Dome"].scale = (r_, r_, h_); O["FX_Dome"].keyframe_insert("scale", frame=f)
dome = O["FX_DomeMesh"]
vis(dome, 1, False); vis(dome, DET + 6, True); vis(dome, DET + 240, False)
vis(FL, 1, False); vis(FL, DET - 1, True); vis(FL, DET + 40, False)

# ================================================================== B5: the column, LSM-60 lifted and torn apart
COLK = [(1, (0.001, 0.001)), (DET + 50, (0.001, 0.001)), (DET + 90, (38.0, 120.0)), (B[4] + 60, (50.0, 185.0)), (LSMW, (62.0, 250.0)), (LSMW + 80, (85.0, 480.0)), (PULV, (125.0, 760.0)), (B[5], (130.0, 980.0)),
        (B[6], (140.0, 1150.0)), (B[7], (150.0, 1250.0)), (END, (160.0, 1300.0))]
for f, (r_, h_) in COLK:
    O["FX_Column"].scale = (r_, r_, h_); O["FX_Column"].keyframe_insert("scale", frame=f)
CAPK = [(1, 0.001, 0.0), (PULV - 40, 0.001, 600.0), (B[5], 380.0, 1000.0), (B[6], 560.0, 1180.0), (B[7], 720.0, 1260.0), (END, 820.0, 1300.0)]
for f, r_, z_ in CAPK:
    O["FX_Cap"].scale = (r_, r_, r_); O["FX_Cap"].location = (0, 0, z_)
    O["FX_Cap"].keyframe_insert("scale", frame=f); O["FX_Cap"].keyframe_insert("location", frame=f)
SPK = [(1, 0.001, 0), (DET + 10, 0.001, 0), (DET + 60, 45.0, 1), (LSMW - 12, 60.0, 0), (LSMW + 40, 110.0, 1), (PULV + 40, 260.0, 1), (B[5] + 40, 180.0, 1), (B[6] - 20, 0.001, 1), (END, 0.001, 1)]
for f, l_, _ in SPK:
    O["FX_Spray"].scale = (l_, 1, 1); O["FX_Spray"].keyframe_insert("scale", frame=f)
FALLK = [(1, 0.0, 0.0), (B[5] + 10, 0.0, 0.0), (B[6], 0.35, 0.0), (B[6] + 300, 0.6, 0.0), (B[7] + 60, 0.7, 0.0), (B[7] + 190, 0.8, 1.0), (END, 0.85, 1.0)]
for f, v, d in FALLK:
    O["FX_Fall"].location = (v, d, 0); O["FX_Fall"].keyframe_insert("location", frame=f)
SURK = [(1, 0.001, 0.001), (B[6] - 30, 0.001, 0.001), (B[6] + 30, 260.0, 26.0), (B[6] + 150, 560.0, 28.0), (B[6] + 300, 820.0, 26.0),
        (B[7], 1000.0, 22.0), (B[7] + 60, 1010.0, 0.3), (END, 1100.0, 0.3)]
for f, r_, h_ in SURK:
    O["FX_Surge"].scale = (r_, r_, h_); O["FX_Surge"].keyframe_insert("scale", frame=f)
RINGK = [(1, (0.0, 0.0, 10.0)), (DET + 30, (0.0, 0.0, 10.0)), (PULV, (380.0, 14.0, 22.0)), (B[5], (520.0, 11.0, 26.0)),
         (B[6], (820.0, 6.0, 30.0)), (B[6] + 240, (1500.0, 3.0, 34.0)), (B[7], (2400.0, 0.0, 34.0))]
for f, v in RINGK:
    O["FX_Ring"].location = v; O["FX_Ring"].keyframe_insert("location", frame=f)
# v003: the ring's height fades out before it reaches the far-stop whaleboat (r ~1150 m, ~B6+160); at full height (~4 m) it
# rolled over the boat and the hull vanished under the sea surface for ~20 frames. Radius/width keys are unchanged.
for f, _ in RINGK:
    O["FX_Ring"].keyframe_delete("location", index=1, frame=f)
for f, a_ in [(1, 0.0), (DET + 30, 0.0), (PULV, 14.0), (B[5], 11.0), (B[6], 6.0), (B[6] + 100, 0.3), (B[6] + 240, 0.0), (B[7], 0.0)]:
    O["FX_Ring"].location.y = a_; O["FX_Ring"].keyframe_insert("location", index=1, frame=f)
for nm in ("FX_ColumnCloud", "FX_CapCloud", "FX_SprayJets", "FX_SurgeCloud"):
    vis(O[nm], 1, False)
vis(O["FX_ColumnCloud"], DET + 50, True); vis(O["FX_SprayJets"], DET + 10, True); vis(O["FX_CapCloud"], PULV - 40, True); vis(O["FX_SurgeCloud"], B[6] - 30, False)       # the surge is the continuous mist bank only (crest puffs read as beads)
vis(O["FX_SurgeBody"], 1, False); vis(O["FX_SurgeBody"], B[6] - 30, True); vis(O["FX_SurgeBody"], B[7] + 62, False); vis(O["FX_SurgeCloud"], B[7] + 62, False)
for nm in ("FX_ColumnCloud", "FX_CapCloud", "FX_SprayJets", "FX_SurgeCloud"):
    vis(O[nm], B[7] + 194, False)
vis(O["FX_FallSpray"], 1, False); vis(O["FX_FallSpray"], PULV, True); vis(O["FX_FallSpray"], B[7] + 194, False)
vis(O["FX_ColumnShell"], 1, False)   # v004: the fused smoke has its own soft haze; the smooth shells read as glass
vis(O["FX_CapShell"], 1, False)
# the clouds thin out over the aftermath (a slow fade on the cloud materials, never a pop)
for mn in ("M_Spray", "M_CapCloud", "M_Surge", "M_SurgePuff"):
    m = bpy.data.materials[mn]; nt = m.node_tree; out = nt.nodes["Material Output"]
    src = out.inputs["Surface"].links[0].from_socket
    node_val(m, "SPRAY_GREEN", [(1, 0.0), (B[6] + 20, 0.0), (RAD, 0.8), (DESTR, 0.7)], sock=0)

# LSM-60 rides up on the dome, then breaks apart on "LSM sixty" and its pieces are flung up into the column
LSM = O["LSM60"]
def dome_h(f):
    ks = [(k[0], k[1][1]) for k in DOME_K]; return pchip(ks)(f)
def col_h(f):
    ks = [(k[0], k[1][1]) for k in COLK]; return pchip(ks)(f)
def col_r(f):
    ks = [(k[0], k[1][0]) for k in COLK]; return pchip(ks)(f)
def lsm_h(f): return max(dome_h(f), col_h(f) + 0.30 * col_r(f) + 2.0 if col_h(f) > 2 else 0.0) + 1.5        # riding the dome, then on top of the column
LSMK = [(1, 0.0, 0, 0), (DET + 6, 0.0, 0, 0)] + [(f, max(0.0, lsm_h(f)), 10 * (f - DET) / (LSMW - DET), -16 * (f - DET) / (LSMW - DET)) for f in range(DET + 12, LSMW + 1, 6)]
for f, z_, rx, ry in LSMK:
    LSM.location = (0, 0, z_); LSM.rotation_euler = (R_(rx), R_(ry), 0)
    LSM.keyframe_insert("location", frame=f); LSM.keyframe_insert("rotation_euler", frame=f)
TAU, GRAV = 1.1, 19.6
def fly(base, v0, tt):
    # air drag on the throw (pieces fall back into the spray round the column), heavy stylised gravity
    k = TAU * (1 - math.exp(-tt / TAU))
    return base + Vector((v0.x * k, v0.y * k, v0.z * k - 0.5 * GRAV * tt * tt))
parts = [o for o in O if o.parent == LSM and o.type in ('MESH',)]
sc.frame_set(LSMW); LSM_M = LSM.matrix_world.copy(); LSM_Mi = LSM_M.inverted()
for i, p in enumerate(parts):
    sc.frame_set(LSMW); Mw = p.matrix_world.copy()
    # each piece: its own ballistic arc up and out, tumbling (keyed in the LSM frame, which holds still after LSMW)
    hv = Vector((Mw.translation.x, Mw.translation.y, 0)); hv = hv.normalized() if hv.length > 1 else Vector((random.uniform(-1, 1), random.uniform(-1, 1), 0)).normalized()
    side = random.choice((-1, 1))
    hv = Vector((-0.9, side * random.uniform(0.25, 0.65), 0)).normalized()   # out toward the camera and across the frame
    v0 = hv * random.uniform(85, 130) + Vector((0, 0, random.uniform(35, 70)))
    spin = Vector((random.uniform(-3, 3), random.uniform(-3, 3), random.uniform(-2, 2)))
    base = Mw.translation.copy(); R0 = Mw.to_3x3()
    p.keyframe_insert("location", frame=1); p.keyframe_insert("rotation_euler", frame=1)
    p.keyframe_insert("location", frame=LSMW); p.keyframe_insert("rotation_euler", frame=LSMW)
    for f in range(LSMW + 4, LSMW + 1500, 4):
        tt = (f - LSMW) / 60.0
        pos = fly(base, v0, tt)
        if pos.z < -10: break
        Rt = Euler((spin.x * tt, spin.y * tt, spin.z * tt)).to_matrix() @ R0
        Ml = LSM_Mi @ (Matrix.Translation(pos) @ Rt.to_4x4())
        loc_, q_, _ = Ml.decompose()
        p.location = loc_; p.rotation_euler = q_.to_euler('XYZ', p.rotation_euler)
        p.keyframe_insert("location", frame=f); p.keyframe_insert("rotation_euler", frame=f)
    fend = next(f for f in range(LSMW, LSMW + 3000, 2) if fly(base, v0, (f - LSMW) / 60.0).z < -1.0)     # lands back in the spray
    vis(p, 1, True); vis(p, fend, False)
    for c in p.children_recursive:
        vis(c, 1, True); vis(c, fend, False)
for i, d_ in enumerate(O[n] for n in sorted(x.name for x in O if x.name.startswith("Debris"))):
    v0 = Vector((random.uniform(-40, 40), random.uniform(-40, 40), random.uniform(60, 160)))
    spin = Vector((random.uniform(-6, 6), random.uniform(-6, 6), random.uniform(-6, 6)))
    base = Vector((random.uniform(-25, 25), random.uniform(-6, 6), 92.0))
    v0 = Vector((random.uniform(-60, 10), random.uniform(-70, 70), random.uniform(30, 110)))
    for f in range(LSMW, LSMW + 1500, 4):
        tt = (f - LSMW) / 60.0
        if fly(base, v0, tt).z < -10: break
        d_.location = fly(base, v0, tt); d_.rotation_euler = spin * tt
        d_.keyframe_insert("location", frame=f); d_.keyframe_insert("rotation_euler", frame=f)
    fe = next(f for f in range(LSMW, LSMW + 3000, 2) if fly(base, v0, (f - LSMW) / 60.0).z < -1.0)
    vis(d_, 1, False); vis(d_, LSMW, True); vis(d_, fe, False)
for nm in ("Cable", "Bomb"):
    vis(O[nm], 1, True); vis(O[nm], DET + 2, False)
for c in O["Bomb"].children:
    vis(c, 1, True); vis(c, DET + 2, False)
vis(O["Crate"], 1, True)
for c in O["Crate"].children_recursive:
    vis(c, 1, True); vis(c, LSMW, False)

# ================================================================== B6-B8: the fleet: sinking, listing, contamination
def ship_keys(name, keys):
    ob = O[name]; x0, y0 = ob.location.x, ob.location.y; h0 = ob.rotation_euler.z
    for f, dz, roll, pitch, dyaw in keys:
        ob.location = (x0, y0, dz); ob.rotation_euler = (R_(roll), R_(pitch), h0 + R_(dyaw))
        ob.keyframe_insert("location", frame=f); ob.keyframe_insert("rotation_euler", frame=f)
def rock(name, f0, f1, amp):
    ks = [(1, 0.0, 0.0, 0.0, 0.0)]
    for f in range(f0, f1, 30):
        a_ = amp * math.exp(-(f - f0) / 300.0)
        ks.append((f, 0.6 * a_ / 10.0 * math.sin((f - f0) / 15.0), a_ * math.sin((f - f0) / 22.0), 0.3 * a_ * math.cos((f - f0) / 25.0), 0.0))
    return ks
# the ring wave reaches each ship at about frame ARR(r)
def ARR(rad): return int(PULV + (rad - 380.0) / (820.0 - 380.0) * (B[6] - PULV)) if rad > 380 else int(LSMW + (rad / 380.0) * (PULV - LSMW))
# DD_A (closest destroyer): heaves, rolls hard and goes down stern-first
fa = ARR(260)
ship_keys("DD_A", [(1, 0, 0, 0, 0), (fa, 0, 0, 0, 0), (fa + 20, 1.5, -25, 4, 4), (B[5] + 60, -1.0, -55, 10, 8), (B[6], -4.0, -80, 18, 10), (B[6] + 120, -14.0, -95, 26, 12), (B[7], -40.0, -100, 30, 12)])
# BB_A: lifted, slammed, rolls over and sinks (capsizes)
fb = ARR(280)
ship_keys("BB_A", [(1, 0, 0, 0, 0), (fb, 0, 0, 0, 0), (fb + 30, 3.0, 12, -2, 0), (B[6], -1.0, 45, -3, 2), (B[6] + 150, -6.0, 120, -4, 4), (B[7] - 30, -14.0, 170, -5, 5), (B[7] + 60, -45.0, 178, -6, 5)])
# the others rock as the wave passes, then the carrier settles by the stern and goes down ("eventually destroyed")
for nm in ("CA_A", "BB_B", "DD_B", "CA_B"):
    ob = O[nm]; rad = ob.location.to_2d().length; ship_keys(nm, rock(nm, ARR(rad), END, 7.0))
fc_ = ARR(650)
ship_keys("CV_A", rock("CV_A", fc_, B[6] + 40, 9.0) + [(B[6] + 70, -0.3, 2.5, 0.8, 0), (RAD - 30, -1.2, 5.0, 2.0, 0), (RAD, -2.0, 6.5, 3.0, 0), (DESTR, -4.0, 8.0, 5.0, 1),
                                                       (B[7] + 150, -7.0, 12.0, 8.0, 2), (END, -9.0, 14.0, 9.0, 3)])
# contamination: the survivors' paint picks up a glowing green stain as the base surge rolls over them
SURGE_AT = lambda rad: int(B[6] - 30 + (rad / 820.0) * 330)
for nm in ("CA_A", "BB_B", "DD_B", "CA_B", "CV_A", "DD_A", "BB_A"):
    ob = O[nm]; m = ob.data.materials[0]; rad = ob.location.to_2d().length
    if m.node_tree.animation_data and m.node_tree.animation_data.action: continue
    f0 = SURGE_AT(rad)
    node_val(m, "GREEN", [(1, 0.0), (f0, 0.0), (f0 + 90, 0.9), (DESTR, 0.75), (END, 0.6)])
node_val(M_W, "GREEN_TINT", [(1, 0.0), (B[5], 0.0), (RAD, 0.25), (END, 0.12)], sock=0)
# light: day -> late afternoon in the aftermath (sky tint + warmer, lower sun)
SKY = sc.world.node_tree.nodes["SKY_TINT"]
for f, v in ((1, 0.0), (B[7], 0.0), (B[8] + 60, 0.30), (END, 0.35)):
    SKY.inputs["Factor"].default_value = v; SKY.inputs["Factor"].keyframe_insert("default_value", frame=f)
SUN = O["Sun"]
for f, rx, col_, en in ((1, 38, (1.0, 0.95, 0.86), 4.2), (B[7], 38, (1.0, 0.95, 0.86), 4.2), (END, 66, (1.0, 0.72, 0.45), 3.6)):
    SUN.rotation_euler = (R_(rx), 0, R_(-35)); SUN.data.color = col_; SUN.data.energy = en
    SUN.keyframe_insert("rotation_euler", frame=f); SUN.data.keyframe_insert("color", frame=f); SUN.data.keyframe_insert("energy", frame=f)

# ================================================================== B9: the water settles over the empty spot
key_series(O["FX_Rings"], "location", [(1, Vector((0, 0, 0))), (B[8] - 80, Vector((0, 0, 0))), (B[8], Vector((70.0, 1.2, 0))), (END, Vector((210.0, 0.9, 0)))], 'LINEAR')
# the last floating fragment of LSM-60 (a bent hull plate with part of its number) slips under on "erased"
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=10, y_segments=6, size=1.0)
for v in bm.verts:
    v.co.x *= 5.2; v.co.y *= 3.2; v.co.z = 0.24 * math.sin(v.co.x * 1.3) + 0.06 * v.co.y * v.co.y
    v.co.x += random.uniform(-0.05, 0.05)
FRAG = bpy.data.objects.new("LSM_Fragment", bpy.data.meshes.new("LSM_Fragment")); bm.to_mesh(FRAG.data); bm.free()
bpy.data.collections["FX"].objects.link(FRAG); FRAG.data.materials.append(bpy.data.materials["M_LSM"])
so = FRAG.modifiers.new("t", 'SOLIDIFY'); so.thickness = 0.06
cu = bpy.data.curves.new("FragNum", 'FONT'); cu.body = "60"; cu.size = 3.0; cu.extrude = 0.02; cu.align_x = 'CENTER'
FN = bpy.data.objects.new("LSM_FragmentNum", cu); bpy.data.collections["FX"].objects.link(FN); cu.materials.append(bpy.data.materials["M_HullNumber"])
FN.parent = FRAG; FN.location = (0.6, -1.0, 0.35)
for f, z_, rx in ((1, 0.15, 0.0), (B[8] + 40, 0.15, 3.0), (FE - 35, 0.05, 8.0), (FE, -1.6, 25.0), (FE + 40, -5.0, 40.0)):
    FRAG.location = (24.0, -14.0, z_ + 1.2); FRAG.rotation_euler = (R_(62 + rx), R_(0), R_(-120))     # tilted up, its painted 60 toward the camera
    FRAG.keyframe_insert("location", frame=f); FRAG.keyframe_insert("rotation_euler", frame=f)
vis(FRAG, 1, False); vis(FRAG, B[7] + 100, True); vis(FRAG, FE + 40, False)
vis(FN, 1, False); vis(FN, B[7] + 100, True); vis(FN, FE + 40, False)

# ================================================================== THE CAMERA (one camera, one continuous move)
exec(open(HERE + "/02c_camera.py").read())

# ================================================================== VO strip, save
if VO:
    if not sc.sequence_editor: sc.sequence_editor_create()
    se = sc.sequence_editor; strips = se.strips if hasattr(se, "strips") else se.sequences
    strips.new_sound("VO", VO, 1, 1)
sc["BEATS"] = B
json.dump({"beats": B, "beat_words": [VOW[i][2] for i in BEAT_W], "beat_times": BEAT_T, "end": END, "events": {"det": DET, "lsm": LSMW, "pulv": PULV, "rad": RAD, "destr": DESTR, "erase": ERASE}},
          open(os.path.join(os.path.dirname(HERE), "beats.json"), "w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("ANIM_DONE", OUT)
