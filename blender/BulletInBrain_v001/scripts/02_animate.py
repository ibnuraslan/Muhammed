"""BulletInBrain v001 stage B: acting, props, FX, the ONE camera, flashes.
blender -b a.blend --python 02_animate.py -- <out.blend> [vo.mp3]
Blocked at 2.4 words/s from 0.3 s (frame = 1 + round(t*60)); END 2550. Each beat is keyed inside its own frame block
(BEATS below) so it can be retimed per beat to the client VO.
Scene changes happen inside the camera move through a light that fills the frame for <= 0.2 s (the explosion flash,
the lantern flare, the window sun); characters relocate only while the camera cannot see them."""
import bpy, bmesh, sys, math, random, json, os
from mathutils import Vector, Matrix, Quaternion, Euler
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read())
exec(open(PIPE + "/hand_poses.py").read())
exec(open(HERE + "/lib_anim.py").read())
args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]; VO = args[1] if len(args) > 1 else None
random.seed(11)
END = 2550
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print("LOG", s)
O = bpy.data.objects
SOL, D1, D2 = O["Sol"], O["Doc1"], O["Doc2"]
for o in O:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
def F(t): return 1 + round(t * 60)
XX, HX = -60.0, 60.0
SKZ = 1.55
W0 = Vector((XX, 0, SKZ))
BEATS = {"b1_face": 19, "b2_bone": 194, "b3_brain": 494, "b4_swelling": 669, "b5_hold": 819, "b6_hospital": 1144,
         "b6b_doctors": 1294, "b7_survived": 1644, "b8_30years": 1869, "b8b_pieces": 2019, "b10_forehead": 2319, "end": END}

# ================================================================== rigs
CTRL = {}
for r in (SOL, D1, D2):
    CTRL[r.name] = make_human_ctrl(r)
    add_hand_limits(r)
    for pb in r.pose.bones: pb.rotation_mode = 'QUATERNION'
    for s in "LR":
        lo = r.pose.bones["lowerarm01." + s]; lo.use_ik_limit_x = True; lo.ik_min_x = math.radians(-40); lo.ik_max_x = math.radians(145)
CS, C1, C2 = CTRL["Sol"], CTRL["Doc1"], CTRL["Doc2"]
HS, H1, H2 = Human(CS), Human(C1), Human(C2)
HUM = {"Sol": HS, "Doc1": H1, "Doc2": H2}
exec(open(HERE + "/lib_story.py").read())

def lid(rig, s, f, u):
    """upper lid closure 0 (open) .. 1 (shut) on one eye"""
    b = "orbicularis03." + s; pb = rig.pose.bones[b]; q = nudge_q(rig, b, Vector((0, 0, -1)), 26)
    pb.rotation_quaternion = Quaternion().slerp(q, u); pb.keyframe_insert("rotation_quaternion", frame=f)

def head_pt(rig, f): fs(f); return (Wh(rig, "eye.L") + Wh(rig, "eye.R")) / 2
def facing(rig, f):
    fs(f); d = (Wh(rig, "eye.L") + Wh(rig, "eye.R")) / 2 - Wh(rig, "head"); d.z = 0; return d.normalized()

# ================================================================== SOLDIER: forest walk (669-1180), eye held open (819-1150)
YAW_N = 180.0                                    # facing +Y (north, toward the tent)
P0 = Vector((0.0, -4.2, 0)); P1 = Vector((0.0, 5.0, 0))
# stagger path: slow and swaying at first (the eye shut), then a determined stumble north
path_keys = [(669, (0.00, -4.20)), (760, (0.08, -3.75)), (830, (-0.05, -3.30)), (930, (0.10, -1.60)),
             (1040, (-0.05, 0.60)), (1100, (0.05, 2.10)), (1138, (0.0, 3.30))]
SPATH = path_fn(path_keys)
syaw = lambda f: YAW_N + 4.0 * math.sin(f / 23.0)
# the x-ray beats: he stands at the start of the path (never seen; the camera is on the island)
stand(HS, CS, 1, P0, YAW_N); stand(HS, CS, 600, P0, YAW_N)
HS.walk(SPATH, syaw, 669, 1138, stride=0.62, lean=10.0, crouch=0.05, bob=0.03)
# extra stagger: a lurch at 700 and 900 (spine side-lean pulses over the walk keys)
for f in range(669, 1191, 4):
    lurch = 6.0 * math.exp(-((f - 712) / 18.0) ** 2) - 5.0 * math.exp(-((f - 905) / 16.0) ** 2)
    if abs(lurch) > 0.3:
        key_spine(CS, f, flex=10.0, side=lurch, twist=0.0)
# head: down and dazed at first, then up and searching
for f, yaw, pitch in ((669, 8, 22), (720, -10, 14), (780, 4, 10), (830, 0, 4), (900, -12, 2), (960, 10, 0), (1020, -6, 2), (1100, 4, 0), (1138, 0, 4)):
    key_head(CS, f, yaw, pitch)
# the lost right eye: shut the whole film; the swollen left eye: sagging shut, then held open by his finger
lid(SOL, "R", 1, 1.0); lid(SOL, "R", END, 1.0)
for f, u in ((1, 0.0), (669, 0.55), (700, 0.75), (740, 0.92), (790, 0.92), (812, 0.80), (826, 0.03), (1136, 0.03), (1146, 0.55),
             (1200, 0.45), (1700, 0.40), (1760, 0.30), (2131, 0.25), (END, 0.25)):
    lid(SOL, "L", f, u)
# face: pain/strain while walking (brows down, squint), relief later
for f, sm, jw, br, sq in ((669, -0.3, 0.25, -0.6, 0.6), (760, -0.4, 0.35, -0.8, 0.7), (830, -0.2, 0.2, -0.5, 0.4),
                          (1000, -0.3, 0.3, -0.6, 0.4), (1136, -0.2, 0.15, -0.4, 0.3)):
    key_face(SOL, f, smile=sm, jaw=jw, brow=br, squint=sq)
# arms: right arm swings / reaches blindly forward early; left hand comes up to hold the eye open (819 on)
def eye_target(f):
    """the left index fingertip target: the pad on the upper lid, just above the iris (lifting it)"""
    fs(f)
    e = Wh(SOL, "eye.L"); hd = Wh(SOL, "head"); fw = (e - hd); fw.z = 0; fw.normalize()
    left = Vector((-fw.y, fw.x, 0))                        # the rig's left
    o_ = e + fw * 0.12 + Vector((0, 0, 0.0080)) - left * 0.006
    b_ = world_bvh(O["Sol.body"]); h_ = b_.ray_cast(o_, -fw, 0.2)
    T = h_[0] if h_[0] is not None else e + fw * 0.017 + Vector((0, 0, 0.0105))
    return T, fw, left
def fix_tip(ctrl, s, f, desired, iters=4):
    """shift the IK hand so the index fingertip bone end sits at `desired` (world)"""
    rig = ctrl.o; pb = rig.pose.bones["IK_hand." + s]
    for _ in range(iters):
        fs(f); d = Vector(desired) - Wt(rig, "finger2-3." + s)
        if d.length < 0.0008: break
        M = W(rig, "IK_hand." + s).copy(); M.translation += d; key_ik_world(ctrl, s, f, M)
    fs(f); return (Vector(desired) - Wt(rig, "finger2-3." + s)).length
EYE_HOLD = []
R_PRESS_L = press_rel(SOL, "L"); R_PRESS_R = press_rel(SOL, "R"); clear_keys_at(SOL, CAL)
def key_eye_hand(f, amount=1.0):
    """the left index finger lies across the upper lid (pointing to the nose), its pad lifting the lid at the brow;
    solved as a pressed contact (press_rel frame: X along the finger, Z = the skin normal) with the elbow pole searched"""
    T, fw, left = eye_target(f)
    up = Vector((0, 0, 1))
    X = (up * 0.72 - left * 0.62 + fw * 0.10).normalized()      # finger up and in from beside the cheek
    Z = (fw * 0.90 + up * 0.30).normalized()
    Kw = KM(T, X, Z)
    sh = Wh(SOL, "upperarm01.L")
    e, a_ = key_prop_hand(CS, "L", f, Kw, R_PRESS_L, pose="point", pole=sh + left * 0.35 + Vector((0, 0, -0.45)) + fw * 0.35)
    e2 = fix_tip(CS, "L", f, T + X * 0.006 + Z * 0.008)
    EYE_HOLD.append((f, round(e2 * 1000, 1), round(a_, 1)))
walk_arms(CS, SPATH, 669, 1138, stride=0.62, sides="R", amp=0.12, step=4)
for f in range(669, 776, 6):
    hang_hand(CS, "L", f, swing=0.10 + 0.06 * math.sin(f / 9.0), out=0.06, lift=0.10, bend=0.25, pose="open_alarm")
for f in list(range(826, 1137, 3)) + [1138]:
    key_eye_hand(f)
# the hand rises from the reach to the eye (776-826): two in-betweens
for f, u in ((790, 0.35), (806, 0.7)):
    T, fw, left = eye_target(f)
    sh = Wh(SOL, "upperarm01.L")
    W_ = sh.lerp(T - Vector((0, 0, 0.17)), 0.5 + 0.5 * u) + fw * 0.12 * (1 - u)
    apply_pose(SOL, "L", "point", f, amount=u)
    HS.key_hand("L", f, W_, (Vector((0, 0, 1)) + fw * (1 - u)).normalized(), (-left - fw).normalized(),
                pole=sh + left * 0.45 + Vector((0, 0, -0.35)))
log("eye-hold contact error mm/deg (max)", max(x[1] for x in EYE_HOLD), max(x[2] for x in EYE_HOLD), "frames", len(EYE_HOLD))
# ---- hidden relocation (1196): he sits on the seat crate in the tent (the camera looks at the lightbox, away)
SEAT_XY = Vector(sc["SEAT_XY"]); SEAT_TOP = sc["SEAT_TOP"]
SYAW = 36.9
TROUS = O["Sol.uniform"]
def seat_pose(f, flex=8.0, side=0.0):
    z = seat_snap(HS, CS, f, (SEAT_XY.x, SEAT_XY.y, 0.60), SYAW, TROUS, SEAT_TOP, SEAT_XY, r=0.14, flex=flex)
    fw = yaw_dir(SYAW); lf = Vector((-fw.y, fw.x, 0))
    pts = {}
    for s, sg in (("L", 1), ("R", -1)):
        a = CS.BN["foot." + s].head_local
        pts[s] = Vector((SEAT_XY.x, SEAT_XY.y, 0.03)) + fw * 0.42 + lf * sg * 0.13 + Vector((0, 0, a.z))
    plant_feet(CS, f, pts, SYAW)
    return z
def thigh_hands(f, rig=SOL, ctrl=CS):
    fs(f)
    for s in "LR":
        hp = Wh(rig, "upperleg01." + s); kn = Wh(rig, "lowerleg01." + s)
        P = hp.lerp(kn, 0.62) + Vector((0, 0, 0.075))
        fd = (kn - hp); fd.z = 0; fd.normalize()
        surface_hand(ctrl, s, f, P, fd, pose="relaxed", pole=Wh(rig, "upperarm01." + s) + Vector((0, 0, -0.25)) + (Vector((-fd.y, fd.x, 0)) * (0.3 if s == "L" else -0.3)), skin=0.018)
cut(SOL, 1195) if False else None
for f in (1142, 1300, 1420, 1560, 1700, 1790):
    seat_pose(f, flex=8.0 + 3.0 * math.sin(f / 40.0))
# breathing on the seated holds
for f in range(1142, 1790, 30):
    key_spine(CS, f, flex=8.0 + 1.5 * math.sin(2 * math.pi * f / 200.0))
for f in (1142, 1300, 1420, 1560, 1700, 1790):
    thigh_hands(f)
# head: looks up at the doctors, flinches at the blast, then exhales, looks to the lantern, nods
for f, tgt in ((1196, (0.34, 8.98, 1.6)), (1300, (-0.25, 8.75, 1.28)), (1440, (0.34, 8.98, 1.6)), (1470, (0.1, 8.5, 1.0)),
               (1520, (0.34, 8.98, 1.6)), (1640, (0.05, 8.3, 1.35)), (1700, (0.10, 7.9, 1.75)), (1760, (0.05, 8.2, 1.45)), (1790, (0.02, 8.3, 1.32))):
    look_at(CS, f, Vector(tgt))
for f, sm, jw, br, sq in ((1196, -0.1, 0.1, -0.3, 0.2), (1420, -0.2, 0.2, -0.5, 0.2), (1470, -0.3, 0.4, -0.8, 0.5),
                          (1560, -0.2, 0.1, -0.4, 0.2), (1660, 0.0, 0.25, 0.1, 0.0), (1720, 0.35, 0.0, 0.3, 0.1), (1790, 0.4, 0.0, 0.3, 0.1)):
    key_face(SOL, f, smile=sm, jaw=jw, brow=br, squint=sq)
# ---- hidden relocation (1800, during the x-ray beats): 30 years later, in the armchair at home
ARM = Vector(sc["ARM_LOC"])
def arm_seat_top():
    best = None
    for o in (O["HOME_Armchair"],):
        b = world_bvh(o); hit = b.ray_cast(Vector((ARM.x, ARM.y - 0.12, 2.0)), Vector((0, 0, -1)), 3.0)
        if hit[0] is not None: best = hit[0].z
    return best
AST = arm_seat_top() or 0.45
log("armchair seat top", round(AST, 3))
AYAW = 0.0
def arm_pose(f, flex=-4.0):
    seat_snap(HS, CS, f, (ARM.x, ARM.y - 0.10, 0.6), AYAW, TROUS, AST, (ARM.x, ARM.y - 0.12), r=0.14, flex=flex)
    fw = yaw_dir(AYAW); lf = Vector((-fw.y, fw.x, 0)); pts = {}
    for s, sg in (("L", 1), ("R", -1)):
        a = CS.BN["foot." + s].head_local
        pts[s] = Vector((ARM.x, ARM.y - 0.12, 0.0)) + fw * 0.50 + lf * sg * 0.14 + Vector((0, 0, a.z))
    plant_feet(CS, f, pts, AYAW)
for f in (1800, 1950, 2131, 2250, 2330, 2450, END):
    arm_pose(f, flex=-2.0 + 2.0 * math.sin(f / 50.0))
cut(SOL, 1799)
cut(SOL, 1141)
for f in range(1800, END + 1, 20):
    key_spine(CS, f, flex=2.0 + 3.0 * math.sin(2 * math.pi * f / 160.0), side=2.5 * math.sin(2 * math.pi * f / 230.0))
# old man's head: looks at the window, then down, then up to the camera with the touch; slow nod
for f, yaw, pitch in ((2131, 28, 2), (2165, 30, 12), (2200, -15, 6), (2235, -22, 14), (2270, 8, -4), (2300, 25, 4), (2330, 0, -2), (2400, 2, -4), (2470, 0, 4), (2510, 0, -2), (END, 0, 0)):
    key_head(CS, f, yaw, pitch)
for f in (1800, 2131, 2250):
    thigh_hands(f)
# left hand stays on the thigh to the end
for f in (2330, 2450, END):
    fs(f); s = "L"
    hp = Wh(SOL, "upperleg01." + s); kn = Wh(SOL, "lowerleg01." + s); P = hp.lerp(kn, 0.62) + Vector((0, 0, 0.075))
    fd = (kn - hp); fd.z = 0; fd.normalize()
    surface_hand(CS, s, f, P, fd, pose="relaxed", pole=Wh(SOL, "upperarm01.L") + Vector((0.3, 0, -0.25)), skin=0.018)
# the touch: the right index fingertip on the scar (2350-2470), then the hand settles back on the thigh
SCAR = O["Sol.scar"]; SCAR.hide_viewport = False; bpy.context.view_layer.update()
def scar_pt(f):
    fs(f); return SCAR.matrix_world @ Vector((0, 0, 0)) if False else SCAR.matrix_world @ (sum((v.co for v in SCAR.data.vertices), Vector()) / len(SCAR.data.vertices))
TOUCH = []
fs(2400); log('scar world', tuple(round(x,3) for x in scar_pt(2400)), 'head', tuple(round(x,3) for x in head_pt(SOL, 2400)))
def key_touch(f, off=Vector((0, 0, 0))):
    fs(f)
    T = scar_pt(f) + off; fw = facing(SOL, f); right = Vector((fw.y, -fw.x, 0)); up = Vector((0, 0, 1))
    X = (-up * 0.75 - right * 0.45 + fw * 0.10).normalized()    # finger down onto the scar from above-right, the palm clear of the face
    Z = (fw * 0.90 + up * 0.35).normalized()
    sh = Wh(SOL, "upperarm01.R")
    e, a_ = key_prop_hand(CS, "R", f, KM(T, X, Z), R_PRESS_R, pose="point", pole=sh + right * 0.50 + Vector((0, 0, 0.10)) + fw * 0.25)
    e2 = fix_tip(CS, "R", f, T + X * 0.006 + Z * 0.008)
    TOUCH.append((f, round(e2 * 1000, 1), round(a_, 1)))
# in-between rise (2330 on the thigh -> 2365 at the scar)
fs(2330); s = "R"
hp = Wh(SOL, "upperleg01.R"); kn = Wh(SOL, "lowerleg01.R"); P_ = hp.lerp(kn, 0.62) + Vector((0, 0, 0.075)); fd = (kn - hp); fd.z = 0; fd.normalize()
surface_hand(CS, "R", 2330, P_, fd, pose="relaxed", pole=Wh(SOL, "upperarm01.R") + Vector((-0.3, 0, -0.25)), skin=0.018)
for f_, o_r, o_u in ((2350, 0.26, 0.10), (2372, 0.16, 0.30)):        # reach over from the side, high, outside the face
    fs(f_); fw = facing(SOL, f_); right = Vector((fw.y, -fw.x, 0))
    key_touch(f_, off=right * o_r + Vector((0, 0, o_u)) + fw * 0.04)
for f in range(2393, 2448, 3):
    tr = 0.0025 * math.sin((f - 2366) / 10.0)
    key_touch(f, off=Vector((0, 0, tr)))
fs(2462); fw_ = facing(SOL, 2462); rt_ = Vector((fw_.y, -fw_.x, 0)); sh_ = Wh(SOL, "upperarm01.R")
apply_pose(SOL, "R", "relaxed", 2462)
HS.key_hand("R", 2462, sh_ + rt_ * 0.12 + fw_ * 0.22 + Vector((0, 0, -0.30)), (fw_ * 0.6 + Vector((0, 0, -0.4)) - rt_ * 0.3).normalized(), (-rt_ - Vector((0, 0, 1)) * 0.3).normalized(),
            pole=sh_ + rt_ * 0.4 + Vector((0, 0, -0.4)))
fs(2500); hp = Wh(SOL, "upperleg01.R"); kn = Wh(SOL, "lowerleg01.R"); P_ = hp.lerp(kn, 0.62) + Vector((0, 0, 0.075)); fd = (kn - hp); fd.z = 0; fd.normalize()
surface_hand(CS, "R", 2490, P_, fd, pose="relaxed", pole=Wh(SOL, "upperarm01.R") + Vector((-0.3, 0, -0.25)), skin=0.018)
surface_hand(CS, "R", END, P_, fd, pose="relaxed", pole=Wh(SOL, "upperarm01.R") + Vector((-0.3, 0, -0.25)), skin=0.018)
log("touch contact error mm/deg (max)", max(x[1] for x in TOUCH), max(x[2] for x in TOUCH))
for f, sm, jw, br, sq in ((2131, 0.1, 0.0, 0.0, 0.1), (2330, 0.0, 0.05, 0.3, 0.0), (2420, 0.25, 0.0, 0.2, 0.1), (END, 0.3, 0.0, 0.1, 0.1)):
    key_face(SOL, f, smile=sm, jaw=jw, brow=br, squint=sq)
for bf in (2200, 2290, 2520):
    for df, u in ((0, 0.25), (3, 1.0), (6, 1.0), (11, 0.25)): lid(SOL, "L", bf + df, u)
# outfit + age + bruise + scar swaps behind the x-ray flash (1781)
UNI, OLDC = O["Sol.uniform"], O.get("Sol.oldclothes")
vis(UNI, 1, True); vis(UNI, 1790, False)
if OLDC: vis(OLDC, 1, False); vis(OLDC, 1790, True)
vis(SCAR, 1, False); vis(SCAR, 1790, True)
vis(O["Sol.kepi"], 1, True); vis(O["Sol.kepi"], 1790, False)
for c_ in SOL.children:
    km_ = c_.modifiers.get("kepi_mask") if c_.type == 'MESH' else None
    if km_:
        for f_, v_ in ((1, True), (1789, True), (1790, False)):
            km_.show_render = v_; km_.show_viewport = v_; km_.keyframe_insert("show_render", frame=f_); km_.keyframe_insert("show_viewport", frame=f_)
gnode = [n for n in O["Sol.body"].data.materials[0].node_tree.nodes if n.type == 'GROUP'][0]; gt = gnode.node_tree
ba = gt.nodes["BRUISE_AMT"]
for f, v in ((1, 0.85), (1789, 0.85), (1790, 0.30), (END, 0.30)):
    ba.inputs[1].default_value = v; ba.inputs[1].keyframe_insert("default_value", frame=f)
set_interp(gt, 'CONSTANT') if False else None
for c in SOL.children:
    if c.type == 'MESH' and any(k in c.name.lower() for k in ("short02", "eyebrow")):
        for m in c.data.materials:
            nd = m.node_tree.nodes.get("AGE_MIX")
            if nd:
                for f, v in ((1, 0.0), (1789, 0.0), (1790, 0.35), (2131, 0.40), (2300, 0.92), (END, 0.92)):
                    nd.inputs["Factor"].default_value = v; nd.inputs["Factor"].keyframe_insert("default_value", frame=f)
PB_ = O["Sol.body"]
OLD = bpy.data.images.load("/root/.config/blender/5.2/extensions/.user/user_default/mpfb/data/skins/old_caucasian_male/old_lightskinned_male_diffuse.png")
OLD.name = "old_lightskinned_male_diffuse"
dt = gt.nodes["DiffuseTexture"]
ot = gt.nodes.new("ShaderNodeTexImage"); ot.image = OLD; ot.name = "OldTexture"
if dt.inputs["Vector"].is_linked: gt.links.new(dt.inputs["Vector"].links[0].from_socket, ot.inputs["Vector"])
mx = gt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.name = "AGE_SKIN"
bmix = gt.nodes["BRUISE_MIX"]
src = bmix.inputs["A"].links[0].from_socket
gt.links.new(src, mx.inputs["A"]); gt.links.new(ot.outputs["Color"], mx.inputs["B"]); gt.links.new(mx.outputs["Result"], bmix.inputs["A"])
for f, v in ((1, 0.0), (1789, 0.0), (1790, 0.30), (2131, 0.35), (2300, 1.0), (END, 1.0)):
    mx.inputs["Factor"].default_value = v; mx.inputs["Factor"].keyframe_insert("default_value", frame=f)
me = PB_.data
if not me.shape_keys: PB_.shape_key_add(name="Basis")
sag = PB_.shape_key_add(name="age_sag")
eyeL = CS.BN["eye.L"].head_local; ez = eyeL.z; fy = eyeL.y
for i, v in enumerate(me.vertices):
    co = v.co; dx = abs(co.x)
    if co.y > fy + 0.06 or co.y < fy - 0.05: continue
    if ez - 0.135 < co.z < ez - 0.045 and 0.025 < dx < 0.075:
        w = min(1.0, (dx - 0.025) / 0.03) * math.sin(math.pi * (co.z - (ez - 0.135)) / 0.09)
        sag.data[i].co = co + Vector((0, 0.002 * w, -0.008 * w))
    elif ez - 0.032 < co.z < ez - 0.012 and 0.012 < dx < 0.048:
        w = math.sin(math.pi * (co.z - (ez - 0.032)) / 0.02) * math.sin(math.pi * (dx - 0.012) / 0.036)
        sag.data[i].co = co + Vector((0, -0.0026 * w, -0.0014 * w))
for f, v in ((1, 0.0), (1789, 0.0), (1790, 0.3), (2131, 0.35), (2300, 1.0), (END, 1.0)):
    sag.value = v; sag.keyframe_insert("value", frame=f)
log("soldier done")

# ================================================================== DOCTORS (in the tent 1144-1790): a candle exam, no x-ray (1860s)
fwS = yaw_dir(SYAW); lfS = Vector((-fwS.y, fwS.x, 0))
D1P = Vector((SEAT_XY.x, SEAT_XY.y, 0)) + fwS * 0.55 + lfS * 0.70; D1P.z = 0.03
D2P = Vector((SEAT_XY.x, SEAT_XY.y, 0)) + fwS * 0.55 - lfS * 0.80; D2P.z = 0.03
KITP = O["TENT_Kit"].location.copy() + Vector((0, 0, 1.0))
def yaw_to(p, t):
    d = Vector(t) - Vector(p); return math.degrees(math.atan2(d.x, -d.y))
SEAT_HEAD = Vector((SEAT_XY.x, SEAT_XY.y, 1.25))
for ctrl, H, P in ((C1, H1, D1P), (C2, H2, D2P)):
    yw = yaw_to(P, SEAT_HEAD)
    idle_stand(H, ctrl, 1, END, P, yw, flex=6.0, step=24, seed=hash(ctrl.o.name) % 7)
    for s in "LR":
        for f in range(1, END + 1, 40):
            hang_hand(ctrl, s, f, swing=0.02 * math.sin(f / 31.0), bend=0.15)
# doctor 1 holds a brass chamberstick in his left hand (wrap grip on the stem, Child Of the wrist): raised beside
# the soldier's face to look at the wound (1190-1430), lowered to his chest for the verdict
CANDLE = O["TENT_Candle"]
R_CANDLE = wrap_rel(D1, "L", handle_local=Vector((0.05, 0, 0))); clear_keys_at(D1, CAL)
cc = CANDLE.constraints.new('CHILD_OF'); cc.target = D1; cc.subtarget = "wrist.L"; cc.inverse_matrix = Matrix.Identity(4)
loc_, q_, s_ = R_CANDLE.decompose(); CANDLE.rotation_mode = 'QUATERNION'; CANDLE.location = loc_; CANDLE.rotation_quaternion = q_; CANDLE.scale = s_
fs(1200); SH0 = head_pt(SOL, 1300)
D1F = (SEAT_HEAD - D1P); D1F.z = 0; D1F.normalize()
def candle_world(f, high):
    if high:
        p = SH0 + fwS * 0.20 + lfS * 0.14 + Vector((0, 0, 0.03 * math.sin(f / 23.0))) + lfS * 0.02 * math.sin(f / 17.0)
    else:
        fs(f); p = Wh(D1, "spine03") + D1F * 0.30 + Vector((0, 0, 0.02)) - Vector((-D1F.y, D1F.x, 0)) * -0.12
    z_ = (D1P - p); z_.z = 0; z_.normalize()
    return KM(p - Vector((0, 0, 0.215)), (0, 0, 1), z_)      # the object origin is the dish; the flame 21.5 cm above
CGRIP = []
for f in list(range(1150, 1191, 10)) + list(range(1200, 1431, 6)) + list(range(1446, 1801, 20)):
    high = 1200 <= f <= 1430
    e, a_ = key_prop_hand(C1, "L", f, candle_world(f, high), R_CANDLE, pose="wrap_grip", pole=Wh(D1, "upperarm01.L") + Vector((0, 0, -0.45)) + D1F * -0.2)
    CGRIP.append((f, round(e * 1000, 1), round(a_, 1)))
log("candle grip error mm/deg (max)", max(x[1] for x in CGRIP), max(x[2] for x in CGRIP))
for o in (CANDLE, O["TENT_CandleFlame"]):
    vis(o, 1, False); vis(o, 1140, True); vis(o, 1800, False)
cl = O["TENT_CandleL"].data
for f, e in ((1, 0.0), (1139, 0.0), (1140, 6.0), (1799, 6.0), (1800, 0.0)):
    cl.energy = e; cl.keyframe_insert("energy", frame=f)
# heads: doctor 1 studies the wound by candlelight then shakes his head; doctor 2 looks at the kit, at doctor 1, shakes his head
def shake(ctrl, rig, f0, f1, target, amp=14, per=22):
    for f in range(f0, f1 + 1, 6):
        look_at(ctrl, f, target, base=(amp * math.sin(2 * math.pi * (f - f0) / per), 0.0))
fs(1300); EYE_S = (Wh(SOL, "eye.L") + Wh(SOL, "eye.R")) / 2
for f in (1150, 1200, 1300, 1420): look_at(C1, f, EYE_S)
for f in (1150, 1250): look_at(C2, f, KITP)
fs(1300); h1 = head_pt(D1, 1300); h2 = head_pt(D2, 1300)
look_at(C2, 1300, h1); shake(C2, D2, 1316, 1400, h1, amp=12)
look_at(C1, 1440, h2); shake(C1, D1, 1450, 1500, h2, amp=10)
look_at(C2, 1430, SEAT_HEAD)
shake(C1, D1, 1510, 1610, SEAT_HEAD, amp=10, per=26); shake(C2, D2, 1520, 1620, SEAT_HEAD, amp=9, per=28)
for c_ in (C1, C2): look_at(c_, 1660, SEAT_HEAD); look_at(c_, 1790, SEAT_HEAD)
for rig, ctrl in ((D1, C1), (D2, C2)):
    for f, sm, jw, br, sq in ((1150, 0.0, 0.05, -0.4, 0.2), (1320, -0.2, 0.15, -0.6, 0.2), (1460, 0.0, 0.3, 0.5, 0.0), (1520, -0.2, 0.1, -0.5, 0.2), (1790, -0.1, 0.05, -0.3, 0.1)):
        key_face(rig, f, smile=sm, jaw=jw, brow=br, squint=sq)
    blinks(rig, [1230 + (7 if rig is D2 else 0), 1380, 1540, 1700])
    for o in [rig] + list(rig.children):
        vis(o, 1, False); vis(o, 1140, True); vis(o, 1800, False)
# the shell outside (1460): lanterns swing, dust falls, canvas shudders, everyone flinches
for i, piv in enumerate((O["TENT_LanternPivot0"], O["TENT_LanternPivot1"])):
    piv.rotation_mode = 'XYZ'
    for f in range(1, END + 1, 3):
        t = (f - 1460) / 60.0
        a = 0.0 if t < 0 else 0.30 * math.exp(-1.2 * t) * math.sin(2 * math.pi * t / 1.25 + i)
        b = 0.0 if t < 0 else 0.12 * math.exp(-1.2 * t) * math.sin(2 * math.pi * t / 1.1 + 0.7 * i)
        piv.rotation_euler = (a, b, 0); piv.keyframe_insert("rotation_euler", frame=f)
for o in O:
    if o.name.startswith("TENT_Dust"):
        z0 = o.location.z; o.keyframe_insert("location", frame=1460)
        dz = z0 - 0.05; o.location.z = 0.05; o.keyframe_insert("location", frame=1460 + int(120 + 60 * random.random()))
        o.location.z = z0
d_ = O["TENT_Canvas"].modifiers["folds"]
for f, v in ((1, 0.03), (1460, 0.03), (1464, 0.07), (1470, 0.02), (1478, 0.05), (1490, 0.03)):
    d_.strength = v; d_.keyframe_insert("strength", frame=f)
for ctrl in (C1, C2):
    pass
log("doctors done")

# ================================================================== X-RAY island animation (1-668 and 1781-2130)
XRR = O["XR_Root"]; BUL = O["XR_Bullet"]; GLOW = O["XR_BulletGlow"]
CK = Vector(sc["XR_CHEEK"]); LODGE = Vector(sc["XR_LODGE"]); CUTZ = sc["XR_CUTZ"]
def XW(local): return XRR.matrix_world @ Vector(local)
DIRN = Vector((0.30, 1.0, 0.10)).normalized()
def bdist(f):
    if f <= 140: return 0.20 - 0.12 * (f - 1) / 139.0
    if f <= 168: return 0.08 * (1 - (f - 140) / 28.0) ** 1.4
    return 0.0
def bullet_rot(d, spin):
    q = Vector((0, 1, 0)).rotation_difference(d); return (q @ Quaternion(Vector((0, 1, 0)), spin)).to_euler()
BUL.rotation_mode = 'XYZ'
fs(1)
for f in range(1, 171, 2):
    p = CK - DIRN * bdist(f)
    BUL.location = W0 + p; BUL.rotation_euler = bullet_rot(DIRN, f * 0.18)
    BUL.keyframe_insert("location", frame=f); BUL.keyframe_insert("rotation_euler", frame=f)
vis(BUL, 1, True); vis(BUL, 172, False); vis(GLOW, 1, False)
mg = GLOW.data.materials[0].node_tree.nodes["Emission"]
for f, v in ((1, 6.0), (168, 9.0), (172, 9.0), (540, 9.0), (600, 12.0), (640, 6.0), (668, 14.0), (1781, 3.0), (1870, 4.0), (2130, 1.5)):
    mg.inputs["Strength"].default_value = v; mg.inputs["Strength"].keyframe_insert("default_value", frame=f)
# the skull recoils on impact (rotation about the neck pivot)
XRR.rotation_mode = 'XYZ'
for f, ax in ((1, 0.0), (169, 0.0), (176, -12.0), (200, -7.0), (240, -2.0), (300, 0.0), (END, 0.0)):
    XRR.rotation_euler = (math.radians(ax), 0, math.radians(0.6 * ax)); XRR.keyframe_insert("rotation_euler", frame=f)
# cracks race out from the impact; glow fades to embers
for o in O:
    if o.name.startswith("XR_Crack"):
        cu = o.data; k = int(o.name[-1])
        for f, v in ((1, 0.0), (171 + 2 * k, 0.0), (205 + 6 * k, 1.0)):
            cu.bevel_factor_end = v; cu.keyframe_insert("bevel_factor_end", frame=f)
mc = bpy.data.materials["M_Crack"].node_tree.nodes["Emission"]
for f, v in ((1, 0.0), (170, 0.0), (174, 30.0), (260, 10.0), (668, 4.0), (1781, 2.0), (2130, 0.3)):
    mc.inputs["Strength"].default_value = v; mc.inputs["Strength"].keyframe_insert("default_value", frame=f)
# bone chips burst out of the cheek (ballistic), then leave the frame
for i, o in enumerate(sorted([o for o in O if o.name.startswith("XR_Chip")], key=lambda o: o.name)):
    vel = Vector((-0.25 - 0.4 * random.random(), -0.35 - 0.5 * random.random(), -0.2 + 0.6 * random.random()))
    spin = Vector((random.uniform(-0.4, 0.4) for _ in range(3)))
    o.rotation_mode = 'XYZ'
    vis(o, 1, False); vis(o, 170, True); vis(o, 330, False)
    for f in range(170, 331, 4):
        t = (f - 170) / 60.0
        p = CK + vel * t * 0.5 + Vector((0, 0, -0.6 * t * t))
        o.location = W0 + p; o.rotation_euler = spin * (f - 170); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
# the right eyeball is punched out of the orbit (344-470) and tumbles down out of frame
ER = O["XR_EyeR"]; e0 = ER.location.copy(); ER.rotation_mode = 'XYZ'
for f, p, r in ((1, e0, (0, 0, 0)), (340, e0, (0, 0, 0)), (352, e0 + Vector((-0.004, -0.030, 0.004)), (0.2, 0, 0.1)),
                (364, e0 + Vector((-0.020, -0.085, 0.004)), (1.4, 0.3, 0.7)), (384, e0 + Vector((-0.045, -0.150, -0.060)), (3.4, 0.8, 1.8)),
                (404, e0 + Vector((-0.060, -0.190, -0.200)), (5.6, 1.3, 2.9)), (424, e0 + Vector((-0.070, -0.210, -0.420)), (7.8, 1.8, 3.9))):
    ER.location = p; ER.rotation_euler = r; ER.keyframe_insert("location", frame=f); ER.keyframe_insert("rotation_euler", frame=f)
vis(ER, 1, True); vis(ER, 430, False); vis(ER, 1781, False)
# the bullet resurfaces in the brain's cut face and ploughs to the lodge point (540-600); the red channel follows it
TRK = O["XR_Track"]
for f, v in ((1, 0.0), (536, 0.0), (600, 1.0)):
    TRK.data.bevel_factor_end = v; TRK.data.keyframe_insert("bevel_factor_end", frame=f)
mt = bpy.data.materials["M_Track"].node_tree.nodes["Emission"]
for f, v in ((1, 0.0), (535, 0.0), (540, 20.0), (600, 25.0), (630, 8.0), (668, 15.0), (1781, 5.0), (1870, 4.0), (2130, 1.0)):
    mt.inputs["Strength"].default_value = v; mt.inputs["Strength"].keyframe_insert("default_value", frame=f)
tp = [Vector(p.co) for p in TRK.data.splines[0].bezier_points]
def track_at(u):
    L = [0.0]
    for a_, b_ in zip(tp, tp[1:]): L.append(L[-1] + (b_ - a_).length)
    s = u * L[-1]
    for i in range(len(tp) - 1):
        if L[i + 1] >= s: v = (s - L[i]) / max(1e-6, L[i + 1] - L[i]); return tp[i].lerp(tp[i + 1], v), (tp[i + 1] - tp[i]).normalized()
    return tp[-1], (tp[-1] - tp[-2]).normalized()
BUL.parent = None
vis(BUL, 538, True)
for f in range(538, 603, 2):
    u = smoothstep((f - 538) / 62.0) if f < 600 else 1.0
    p, d = track_at(u)
    d3 = (d + Vector((0, 0, -0.45))).normalized()
    rise = -0.022 * (1 - smoothstep((f - 538) / 16.0))          # it surfaces out of the cut face, never pops in
    BUL.location = W0 + p + Vector((0, 0, -0.0035 + rise)); BUL.rotation_euler = bullet_rot(d3, 0.0)
    BUL.keyframe_insert("location", frame=f); BUL.keyframe_insert("rotation_euler", frame=f)
BUL_LODGE_W = W0 + tp[-1] + Vector((0, 0, -0.0035))
# the brain jolts as it stops
for o in (O["XR_Brain"],):
    for f, s_ in ((1, 1.0), (598, 1.0), (603, 1.025), (609, 0.985), (616, 1.008), (624, 1.0)):
        o.scale = (s_, s_, s_); o.keyframe_insert("scale", frame=f)
# second x-ray visit (1781-2130): the bullet is still there; flakes drift out to the forehead, the bullet slowly shrinks
BS = BUL.scale.copy()
for f, s_ in ((1, 1.0), (1870, 1.0), (2120, 0.72)):
    BUL.scale = (s_, s_, s_); BUL.keyframe_insert("scale", frame=f)
BROW = Vector((0.0, -0.070, CUTZ - 0.006))
for i, o in enumerate(sorted([o for o in O if o.name.startswith("XR_Frag")], key=lambda o: o.name)):
    f0 = 1880 + i * 24; f1 = f0 + 120
    a_ = tp[-1] + Vector((random.uniform(-0.004, 0.004), random.uniform(-0.004, 0.004), 0.002))
    b_ = BROW + Vector((random.uniform(-0.006, 0.006), random.uniform(-0.003, 0.003), random.uniform(-0.004, 0.002)))
    vis(o, 1, False); vis(o, f0, True); vis(o, min(f1 + 10, 2129), False)
    for f in range(f0, f1 + 1, 6):
        u = smoothstep((f - f0) / (f1 - f0))
        p = a_.lerp(b_, u) + Vector((0, 0, 0.006 * math.sin(math.pi * u)))
        o.location = p; o.keyframe_insert("location", frame=f)
# time-lapse in the dome: the light pulses day/night (1870-2120)
de = O["XR_Dome"].data.materials[0].node_tree.nodes["DomeEmit"]
for f in range(1, END + 1, 5):
    v = 1.0
    if 1870 <= f <= 2120: v = 0.75 + 0.45 * math.sin(2 * math.pi * (f - 1870) / 40.0)
    de.inputs["Strength"].default_value = v; de.inputs["Strength"].keyframe_insert("default_value", frame=f)
log("xray done")

# ================================================================== FOREST FX (669-1190)
EXPL_T = {0: 690, 1: 820, 2: 960, 3: 1075}
for i in range(4):
    fb, sm, lo = O["FX_Fireball%d" % i], O["FX_Smoke%d" % i], O["FX_FireLight%d" % i]
    t0 = EXPL_T[i]; em_ = fb.data.materials[0].node_tree.nodes["Emission"]
    for f, s_, e_, l_ in ((1, 0.01, 0.0, 0.0), (t0 - 1, 0.01, 0.0, 0.0), (t0, 0.6, 60.0, 9000.0), (t0 + 8, 2.6, 40.0, 7000.0),
                          (t0 + 25, 3.6, 12.0, 2500.0), (t0 + 60, 3.9, 2.0, 400.0), (t0 + 90, 4.0, 0.0, 0.0)):
        fb.scale = (s_, s_, s_ * 0.9); fb.keyframe_insert("scale", frame=f)
        em_.inputs["Strength"].default_value = e_; em_.inputs["Strength"].keyframe_insert("default_value", frame=f)
        lo.data.energy = l_; lo.data.keyframe_insert("energy", frame=f)
    vis(fb, 1, False); vis(fb, t0, True); vis(fb, t0 + 92, False)
    z0 = sm.location.z
    for f, s_, z in ((1, 0.01, z0), (t0 + 4, 0.01, z0), (t0 + 20, 2.8, z0 + 1.0), (t0 + 140, 4.5, z0 + 4.0)):
        sm.scale = (s_, s_, s_); sm.location.z = z; sm.keyframe_insert("scale", frame=f); sm.keyframe_insert("location", frame=f)
    vis(sm, 1, False); vis(sm, t0 + 4, True)
# a near blast to his right (730): dirt clods arc past, fall
clods = sorted([o for o in O if o.name.startswith("FX_Clod")], key=lambda o: o.name)
NB = Vector((4.2, -7.0, 0.1))
for o in clods:
    v = Vector((random.uniform(-2.4, 0.6), random.uniform(-0.5, 2.8), random.uniform(3.5, 6.5)))
    o.rotation_mode = 'XYZ'; sp = Vector((random.uniform(-0.3, 0.3) for _ in range(3)))
    vis(o, 1, False); vis(o, 731, True)
    for f in range(731, 851, 3):
        t = (f - 731) / 60.0
        p = NB + v * t + Vector((0, 0, -4.9 * t * t))
        if p.z < 0.03: p.z = 0.03
        o.location = p; o.rotation_euler = sp * (f - 731); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    vis(o, 1200, False)
# flares drift down over the treetops
for i, fl in enumerate(sorted([o for o in O if o.name.startswith("FX_Flare") and o.type == 'MESH'], key=lambda o: o.name)):
    f0 = 700 + 120 * i; x = (-6.0, 5.0, -2.0)[i]; y = (-10.0, -4.0, 2.0)[i]
    em_ = fl.data.materials[0].node_tree.nodes["Emission"]; li = fl.children[0]
    for f, z, e_, l_ in ((1, 20.0, 0.0, 0.0), (f0 - 1, 20.0, 0.0, 0.0), (f0, 20.0, 40.0, 600.0), (f0 + 300, 13.0, 40.0, 600.0), (f0 + 320, 12.5, 0.0, 0.0)):
        fl.location = (x + 0.4 * math.sin(f / 30.0), y, z); fl.keyframe_insert("location", frame=f)
        em_.inputs["Strength"].default_value = e_; em_.inputs["Strength"].keyframe_insert("default_value", frame=f)
        li.data.energy = l_; li.data.keyframe_insert("energy", frame=f)
# tracers streak across behind him
for i, o in enumerate(sorted([o for o in O if o.name.startswith("FX_Tracer")], key=lambda o: o.name)):
    f0 = 690 + 70 * i; y = -9.0 - 2.5 * i; z = 2.0 + 1.2 * (i % 3)
    a_ = Vector((-14.0, y, z)); b_ = Vector((14.0, y + 3.0, z + 0.6))
    d = (b_ - a_).normalized()
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    for f, p in ((1, Vector((0, 0, -50))), (f0 - 1, Vector((0, 0, -50))), (f0, a_), (f0 + 22, b_), (f0 + 23, Vector((0, 0, -50)))):
        o.location = p; o.keyframe_insert("location", frame=f)
    set_interp(o, 'LINEAR')
# the forest key lights follow his face (cool moon key in front, warm fire rim behind) only in the forest
def follow_light(name, off, power, col_, size=0.8):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power; ld.size = size; ld.color = col_
    o = bpy.data.objects.new(name, ld); sc.collection.objects.link(o)
    c = o.constraints.new('COPY_LOCATION'); c.target = SOL; c.subtarget = "head"; c.use_offset = True
    o.location = off
    t = o.constraints.new('TRACK_TO'); t.target = SOL; t.subtarget = "head"; t.track_axis = 'TRACK_NEGATIVE_Z'; t.up_axis = 'UP_Y'
    for f, e in ((1, 0.0), (668, 0.0), (669, power), (1150, power), (1151, 0.0)):
        ld.energy = e; ld.keyframe_insert("energy", frame=f)
    return o
follow_light("FOR_FaceKey", (0.9, 1.4, 0.5), 70.0, (0.70, 0.82, 1.0))
follow_light("FOR_FireRim", (-0.8, -1.6, 0.6), 160.0, (1.0, 0.50, 0.18))
# tent door spill outward (the glowing doorway in the forest)
sp_ = O["TENT_Spill"].data
for f, e in ((1, 120.0), (1190, 120.0), (1191, 0.0)):
    sp_.energy = e; sp_.keyframe_insert("energy", frame=f)
log("forest done")

# ================================================================== HOME time-lapse window light (2131-2300), then warm afternoon
WS = O["HOME_WinSun"]
for f in range(1, END + 1, 5):
    if 2131 <= f < 2300:
        ph = ((f - 2131) % 56) / 56.0; dayv = max(0.0, math.sin(2 * math.pi * ph))
        e = 40.0 + 700.0 * dayv; col_ = (1.0, 0.80 + 0.12 * dayv, 0.55 + 0.35 * dayv)
        WS.location.x = HX - 1.15 + 0.9 * (ph - 0.5)
    else:
        e, col_ = 450.0, (1.0, 0.78, 0.52); WS.location.x = HX - 0.85
    WS.data.energy = e; WS.data.keyframe_insert("energy", frame=f); WS.data.color = col_; WS.data.keyframe_insert("color", frame=f)
    WS.keyframe_insert("location", frame=f)
ms_ = bpy.data.materials["M_WinSky"].node_tree.nodes["Emission"]
for f in range(2131, 2305, 5):
    ph = ((f - 2131) % 56) / 56.0; dayv = max(0.0, math.sin(2 * math.pi * ph))
    ms_.inputs["Color"].default_value = (0.08 + 0.5 * dayv, 0.10 + 0.7 * dayv, 0.35 + 0.65 * dayv, 1); ms_.inputs["Color"].keyframe_insert("default_value", frame=f)
ms_.inputs["Color"].default_value = (1.0, 0.75, 0.45, 1); ms_.inputs["Color"].keyframe_insert("default_value", frame=2310)

exec(open(HERE + "/02c_camera.py").read())
qn = sum(quat_continuity(o) for o in (SOL, D1, D2))
log("quat flips fixed", qn)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
json.dump({"beats": BEATS, "eye_hold_mm": EYE_HOLD, "touch_mm": TOUCH, "log": LOG}, open(OUT + ".log.json", "w"), indent=1)
print("ANIM_OK", OUT)
