"""BulletHitTwice v002 stage B: acting, props, FX on the blocking timeline, then 02w_warp.py warps every key onto the VO.
blender -b a2.blend --python 02_animate.py -- <out.blend>        (the camera: 03_camera.py on the saved file)
Every beat is keyed inside its own frame block (B below, blocking at 2.4 words/s) so each block can be moved
to the client VO's word times at 1x. The man is ONE MPFB model; he relocates only while the camera cannot see him."""
import bpy, bmesh, sys, math, random, json, os
from mathutils import Vector, Matrix, Quaternion, Euler
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read())
exec(open(PIPE + "/hand_poses.py").read())
exec(open(HERE + "/lib_anim.py").read())
exec(open(HERE + "/lib_build.py").read())
args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]; VO = args[1] if len(args) > 1 else None
random.seed(9)
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print("LOG", s)
O = bpy.data.objects
for o in O:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
# ------------------------------------------------------------------ beat blocks (blocking timeline; retimed per beat to the VO)
B = dict(b1=1, b2=194, b3=519, b4=719, b5=1044, b6=1269, b7=1544, b8=1994, b9=2219, b10=2344, b11=2719, end=3024)
E = dict(GRAZE=110, IMPACT=375, CUT_ON=428, CUT_OFF=552, TL0=740, TL1=960, BACK=930, BLAST=1645, OUT=1795, BLACK=2196, BLACK_END=2208,
         WHITE=2356, NEWS=2362)
END = B["end"]; sc.frame_start, sc.frame_end = 1, END
LINE = Vector(sc["LINE"]); PERP = Vector((-LINE.y, LINE.x, 0)); UP = Vector((0, 0, 1))
TR = sc["TRUNK_R"]; Z1, Z2 = sc["Z1"], sc["Z2"]
def yaw_of(v): return math.degrees(math.atan2(v.x, -v.y))
YAW1 = yaw_of(-LINE); YAW2 = yaw_of(LINE)

# ================================================================== rig
MAN = O["Man"]; HAT = O["Man.hat"]
CTRL = {}
CTRL["Man"] = ctrl = make_human_ctrl(MAN)
add_hand_limits(MAN)
for pb in MAN.pose.bones: pb.rotation_mode = 'QUATERNION'
for s in "LR":
    lo = MAN.pose.bones["lowerarm01." + s]; lo.use_ik_limit_x = True; lo.ik_min_x = math.radians(-40); lo.ik_max_x = math.radians(145)
H = Human(ctrl); HUM = {"Man": H}
exec(open(HERE + "/lib_story.py").read())
def rig_vis(f, show):
    for o in [MAN] + [c for c in MAN.children]:
        if o is HAT: continue
        vis(o, f, show)
def eyes(f): fs(f); return (Wh(MAN, "eye.L") + Wh(MAN, "eye.R")) / 2
def hands_hang(f, swing=0.0, bend=0.0, out=0.0):
    for s_ in "LR": hang_hand(ctrl, s_, f, swing=swing, bend=bend, out=out)

# the man's first mark: shifted so the bullet line through the trunk axis passes his right temple
MAN1 = Vector(sc["MAN1"]) - PERP * 0.088
MAN2 = Vector(sc["MAN2"])
# ---- grip calibrations (prop relative to the wrist bone)
R_PINCH = pinch_rel(MAN, "R") @ Matrix.Translation((0.012, 0, 0)) @ Matrix.Rotation(math.radians(90), 4, 'Y')
clear_keys_at(MAN, CAL)
fs(1)

# ================================================================== b1-b3: the first shot (young)
f0 = B["b1"]
for f in (1, 60, 110):
    stand(H, ctrl, f, MAN1, YAW1, flex=2.0 + 0.6 * math.sin(f / 30.0)); hands_hang(f)
    key_head(ctrl, f, 0.0, 2.0)
key_face(MAN, 1, smile=0.0, jaw=0.10, brow=0.6, squint=0.0)
key_face(MAN, 60, smile=0.0, jaw=0.05, brow=0.3, squint=0.0)          # eyes snap wide as the bullet arrives
key_face(MAN, 110, smile=-0.2, jaw=0.25, brow=0.8, squint=0.0)
# the jerk away (slow motion), then the recoil at speed
key_head(ctrl, 150, -10.0, 4.0, roll=-4.0); key_face(MAN, 150, smile=-0.4, jaw=0.45, brow=-0.6, squint=0.6)
key_head(ctrl, 194, -18.0, 6.0, roll=-8.0)
stand(H, ctrl, 194, MAN1, YAW1, flex=4.0, side=-3.0); hands_hang(194, bend=0.1)
stand(H, ctrl, 240, MAN1 - PERP * 0.10, YAW1 - 8, flex=10.0, side=-6.0); hands_hang(240, swing=0.08, bend=0.25)
key_head(ctrl, 240, -25.0, 14.0, roll=-10.0); key_face(MAN, 240, smile=-0.5, jaw=0.35, brow=-0.8, squint=0.8)
stand(H, ctrl, 330, MAN1 - PERP * 0.18 + LINE * 0.05, YAW1 - 12, flex=14.0, side=-4.0); hands_hang(330, swing=0.10, bend=0.3)
key_head(ctrl, 330, -10.0, 18.0)
# b3: he straightens, looks back at the tree, then walks away (face to the camera on the look-back)
for f in (440, 540):
    stand(H, ctrl, f, MAN1 - PERP * 0.18 + LINE * 0.05, YAW1 - 12, flex=8.0 - 0.01 * (f - 440)); hands_hang(f, bend=0.15)
key_face(MAN, 440, smile=-0.3, jaw=0.15, brow=-0.5, squint=0.4)
TB = MAN1 - PERP * 0.18 + LINE * 0.05
for f, yw in ((548, YAW1 - 60), (566, YAW2 + 35), (596, YAW2 + 30)):
    stand(H, ctrl, f, TB, yw, flex=4.0)          # hands keyed below, every 3 frames
    look_at(ctrl, f, Vector(sc["HIT"]), limit=(70, 30))
# the hands follow the 95-degree turn every 3 frames, 3 cm out from the thighs (clip_scan: keyed only at the ends,
# they slid in a straight line through the left thigh)
for f in range(540, 597, 3): hands_hang(f, out=0.07 if f <= 572 else 0.07 - 0.04 * min(1.0, (f - 572) / 15.0), swing=0.03)
key_face(MAN, 570, smile=-0.2, jaw=0.25, brow=0.7, squint=0.0); key_face(MAN, 596, smile=-0.3, jaw=0.1, brow=-0.4, squint=0.3)
key_head(ctrl, 612, 0.0, 6.0)
W_DIR = (-LINE * 0.55 - PERP * 0.85).normalized()
W_A = MAN1 - PERP * 0.18 + LINE * 0.05; W_B = W_A + W_DIR * 4.8
wpath = path_fn([(600, (W_A.x, W_A.y)), (622, (W_A.x + W_DIR.x * 0.2, W_A.y + W_DIR.y * 0.2)), (724, (W_B.x, W_B.y))])
_y0 = YAW2 + 30; _y1 = yaw_of(W_DIR)
while _y1 - _y0 > 180: _y1 -= 360
while _y1 - _y0 < -180: _y1 += 360
wyaw = lambda f: _y1 if f > 622 else _y0 + (_y1 - _y0) * smoothstep((f - 600) / 22.0)
H.walk(wpath, wyaw, 600, 724, stride=0.72)
walk_arms(ctrl, wpath, 600, 724, amp=0.10, out=0.025)
key_face(MAN, 640, smile=-0.1, jaw=0.05, brow=-0.2, squint=0.2)
# the graze: a thin clean red line on the right temple, drawn as the bullet passes (Child Of the head bone)
fs(E["GRAZE"]); hc = eyes(E["GRAZE"]) - (-LINE) * 0.075 + UP * 0.02
dg = bpy.context.evaluated_depsgraph_get(); bo = O["Man.body"].evaluated_get(dg)
hit_ok, hit_loc, hit_n, _ = bo.ray_cast(O["Man.body"].matrix_world.inverted() @ (hc + PERP * 0.3), O["Man.body"].matrix_world.inverted().to_3x3() @ (-PERP))
TEMPLE = O["Man.body"].matrix_world @ hit_loc if hit_ok else hc + PERP * 0.075
log("temple", TEMPLE, hit_ok)
bpy.ops.mesh.primitive_cylinder_add(radius=0.0016, depth=0.045, vertices=8)
GRZ = bpy.context.active_object; GRZ.name = "Graze"; GRZ.data.materials.append(mat("M_Graze", (0.75, 0.04, 0.04), rough=0.4))
GRZ.matrix_world = Matrix.Translation(TEMPLE + PERP * 0.0005) @ LINE.to_track_quat('Z', 'Y').to_matrix().to_4x4()
c_ = GRZ.constraints.new('CHILD_OF'); c_.target = MAN; c_.subtarget = "head"; fs(E["GRAZE"]); c_.inverse_matrix = (MAN.matrix_world @ MAN.pose.bones["head"].matrix).inverted()
GRZ.matrix_world = Matrix.Translation(TEMPLE) @ LINE.to_track_quat('Z', 'Y').to_matrix().to_4x4()
GRZ.scale = (1, 1, 0.01); GRZ.keyframe_insert("scale", frame=E["GRAZE"] - 8)
GRZ.scale = (1, 1, 1.0); GRZ.keyframe_insert("scale", frame=E["GRAZE"] + 14)
vis(GRZ, 1, False); vis(GRZ, E["GRAZE"] - 8, True)

# ================================================================== the bullet: graze -> tree (b1, b2)
BUL = O["Bullet"]; BUL.rotation_mode = 'QUATERNION'
fs(E["GRAZE"]); TPATH0 = Vector((TEMPLE.x, TEMPLE.y, sc["ZC"])) + PERP * 0.08
# where the line meets the bark (ray onto the band)
band = O["Oak_Band"]; inv = band.matrix_world.inverted()
ok, loc, nrm, _ = band.ray_cast(inv @ TPATH0, inv.to_3x3() @ LINE)
BARK = band.matrix_world @ loc; BN_ = (band.matrix_world.to_3x3() @ nrm).normalized()
D_BARK = (BARK - TPATH0).length
LODGE = BARK + LINE * 0.085
log("bark", BARK, "dist", round(D_BARK, 3))
s_of = pchip([(1, -0.14), (E["GRAZE"], 0.0), (194, 0.10), (250, 0.45), (E["IMPACT"], D_BARK + 0.085)])
def bullet_pos(f):
    if f <= E["IMPACT"]: return TPATH0 + LINE * s_of(f)
    if f < E["BLAST"]: return LODGE
    return ret_pos(f)
QL = LINE.to_track_quat('Z', 'Y')
spin = 0.0
for f in range(1, E["IMPACT"] + 1, 1):
    BUL.location = bullet_pos(f)
    v = max(0.0, s_of(f + 1) - s_of(f)) if f < E["IMPACT"] else 0.0
    spin += 2 * math.pi * min(0.5, v / 0.18) + 0.06
    BUL.rotation_quaternion = QL @ Quaternion((0, 0, 1), spin)
    BUL.keyframe_insert("location", frame=f); BUL.keyframe_insert("rotation_quaternion", frame=f)
for r_ in [o for o in O if o.name.startswith("ShockRing")]:
    vis(r_, 1, False)
HZ = O["HazeTrail"]; vis(HZ, 1, False)
ST = O["HairStrand"]; fs(E["GRAZE"])
ST.matrix_world = Matrix.Translation(TEMPLE + UP * 0.035 + PERP * 0.004 - LINE * 0.01) @ Matrix((LINE, PERP, UP)).transposed().to_4x4()
cs_ = ST.constraints.new('CHILD_OF'); cs_.target = MAN; cs_.subtarget = "head"; cs_.inverse_matrix = (MAN.matrix_world @ MAN.pose.bones["head"].matrix).inverted()
ST.rotation_mode = 'XYZ'; r0 = ST.rotation_euler.copy()
for f, lift in ((1, 0), (E["GRAZE"] - 10, 0), (E["GRAZE"] + 20, 1), (E["GRAZE"] + 70, 0.6), (300, 0.2)):
    ST.rotation_euler = (r0.x + math.radians(-40 * lift), r0.y, r0.z); ST.keyframe_insert("rotation_euler", frame=f)
vis(ST, 1, False)
# impact: bark chips + a dust puff + the hole; the bullet rests lodged (the cutaway shows it on the cut face)
HOLE = O["BulletHole"]; HOLE.matrix_world = Matrix.Translation(BARK - BN_ * 0.012) @ BN_.to_track_quat('Z', 'Y').to_matrix().to_4x4()
vis(HOLE, 1, False); vis(HOLE, E["IMPACT"], True); vis(HOLE, E["CUT_ON"], False); vis(HOLE, E["CUT_OFF"], True)
CALL = O["BarkCallus"]; CALL.matrix_world = Matrix.Translation(BARK - BN_ * 0.03) @ BN_.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((0.001, 0.001, 0.001, 1))
CALL.keyframe_insert("scale", frame=E["TL0"])
CALL.scale = (1.0, 1.25, 0.45); CALL.keyframe_insert("scale", frame=E["TL1"])
vis(HOLE, E["TL0"] + 120, False)
SPL = sorted([o for o in O if o.name.startswith("Splinter")], key=lambda o: o.name)
CHIPS = []
for i in range(12):            # bark chips = small copies of the splinters
    o = SPL[i].copy(); o.data = SPL[i].data.copy(); sc.collection.objects.link(o); o.name = "BarkChip%02d" % i
    o.data.transform(Matrix.Scale(0.07, 4)); CHIPS.append(o)
def ballistic(o, f0, f1, p0, v0, spin_axis, spin_rate, g=9.8, floor=0.02, step=2, scale=None):
    o.rotation_mode = 'QUATERNION'
    for f in list(range(f0, f1, step)) + [f1]:
        t = (f - f0) / 60.0; p = p0 + v0 * t - Vector((0, 0, 0.5 * g * t * t))
        if p.z < floor: p.z = floor
        o.location = p; o.rotation_quaternion = Quaternion(spin_axis, spin_rate * t); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
        if scale: o.scale = (scale(f),) * 3; o.keyframe_insert("scale", frame=f)
for i, o in enumerate(CHIPS):
    vis(o, 1, False); vis(o, E["IMPACT"], True); vis(o, E["IMPACT"] + 80, False)
    dv = (BN_ + PERP * random.uniform(-0.8, 0.8) + UP * random.uniform(-0.3, 0.9)).normalized() * random.uniform(0.6, 1.6)
    ballistic(o, E["IMPACT"], E["IMPACT"] + 80, BARK + BN_ * 0.01, dv, Vector((random.random(), random.random(), random.random())).normalized(), 9.0, g=2.0)
SMK = sorted([o for o in O if o.name.startswith("Smoke") and not o.name.startswith("SmokeW")], key=lambda o: o.name)
for i in range(0):
    o = [x for x in O if x.name.startswith("SmokeW")][3 + i]
    vis(o, 1, False); vis(o, E["IMPACT"], True); vis(o, E["IMPACT"] + 70, False)
    for f, k, d in ((E["IMPACT"], 0.002, 0.0), (E["IMPACT"] + 20, 0.012, 0.10), (E["IMPACT"] + 69, 0.002, 0.22)):
        o.location = BARK + BN_ * (0.05 + d) + PERP * (0.05 * (i - 1)) + UP * (0.03 * i); o.scale = (k,) * 3
        o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
# the cutaway (a clean cross-section of the band) while the camera is inside the move
CUT = O["Oak_Cutaway"]; BAND = O["Oak_Band"]
for _o in (CUT, O["Oak_CutFace"]): vis(_o, 1, False); vis(_o, E["CUT_ON"], True); vis(_o, E["CUT_OFF"], False)
vis(BAND, 1, True); vis(BAND, E["CUT_ON"], False); vis(BAND, E["CUT_OFF"], True)
# the bullet's channel through the wood, drawn on the cut face
bpy.ops.mesh.primitive_cube_add(size=1)
CH = bpy.context.active_object; CH.name = "BulletChannel"; CH.data.materials.append(bpy.data.materials["M_Hole"])
CH.scale = ((LODGE - BARK).length - 0.012, 0.004, 0.0012); CH.matrix_world = Matrix.Translation((BARK + LINE * 0.012 + LODGE) / 2 + UP * 0.0006) @ Matrix((LINE, PERP, UP)).transposed().to_4x4() @ Matrix.Diagonal((*CH.scale, 1))
vis(CH, 1, False)
# the man leaves (b3) and is hidden while he ages (b4)
rig_vis(1, True); rig_vis(728, False); rig_vis(E["BACK"], True)
vis(HAT, 1, False); vis(HAT, E["BACK"], True)
AGE = []
for c in MAN.children:
    for m in (c.data.materials if c.type == 'MESH' else []):
        if m and m.use_nodes and "AGE_MIX" in m.node_tree.nodes:
            n = m.node_tree.nodes["AGE_MIX"].inputs["Factor"]; n.default_value = 0.0; n.keyframe_insert("default_value", frame=1); n.keyframe_insert("default_value", frame=800)
            n.default_value = 0.85; n.keyframe_insert("default_value", frame=801)

# ================================================================== b4: ten years (time-lapse), he comes back
LEAVES = [o for o in O if o.name.startswith("Oak_Leaves")]
LM = bpy.data.materials["M_Leaves"]; AUT = LM.node_tree.nodes["AUTUMN"].outputs[0]
SNOW_N = [m.node_tree.nodes["SNOW"].outputs[0] for m in bpy.data.materials if m.use_nodes and "SNOW" in m.node_tree.nodes]
def keyv(sock, pairs):
    for f, v in pairs: sock.default_value = v; sock.keyframe_insert("default_value", frame=f)
t0 = E["TL0"]; cyc = 110
aut, snow = [(1, 0.0)], [(1, 0.0)]
for k in range(2):
    a0 = t0 + k * cyc
    aut += [(a0, 0.0), (a0 + 25, 1.0), (a0 + 75, 1.0), (a0 + 80, 0.0)]
    snow += [(a0 + 35, 0.0), (a0 + 48, 0.85), (a0 + 66, 0.85), (a0 + 78, 0.0)]
    for o in LEAVES: vis(o, a0 + 30, False); vis(o, a0 + 78, True)
keyv(AUT, aut)
for sk in SNOW_N: keyv(sk, snow)
FALL = [o for o in O if o.name.startswith("FallLeaf")]
for i, o in enumerate(FALL):
    k = i % 2; a0 = t0 + k * cyc + 10 + random.randint(0, 20)
    p0 = Vector((random.uniform(-4, 4), random.uniform(-4, 4), random.uniform(3.5, 7.5)))
    vis(o, 1, False); vis(o, a0, True); vis(o, a0 + 45, False)
    for j, f in enumerate(range(a0, a0 + 46, 3)):
        u = (f - a0) / 45.0; o.location = p0 + Vector((0.4 * math.sin(f / 5.0 + i), 0.3 * math.cos(f / 6.0 + i), -u * (p0.z - 0.05)))
        o.rotation_euler = (f / 4.0 + i, f / 5.0, i); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
FLAKES = [o for o in O if o.name.startswith("Flake")]
for i, o in enumerate(FLAKES):
    k = i % 2; a0 = t0 + k * cyc + 32 + random.randint(0, 12)
    p0 = Vector((random.uniform(-9, 9), random.uniform(-9, 9), random.uniform(3, 8)))
    vis(o, 1, False); vis(o, a0, True); vis(o, a0 + 36, False)
    o.location = p0; o.keyframe_insert("location", frame=a0); o.location = p0 - Vector((0.5, 0.2, p0.z)); o.keyframe_insert("location", frame=a0 + 36)
    set_interp(o, 'LINEAR', "location")
SUN = O["Sun"]; SUN.rotation_mode = 'XYZ'
SUN.keyframe_insert("rotation_euler", frame=t0)
SUN.rotation_euler.z += math.radians(360); SUN.keyframe_insert("rotation_euler", frame=t0 + cyc); SUN.rotation_euler.z += math.radians(360); SUN.keyframe_insert("rotation_euler", frame=t0 + 2 * cyc)
CLOUD_PIV = bpy.data.objects.new("CloudPivot", None); sc.collection.objects.link(CLOUD_PIV)
for o in O:
    if o.name.startswith("Cloud") and o.type == 'MESH': o.parent = CLOUD_PIV
CLOUD_PIV.keyframe_insert("rotation_euler", frame=1); CLOUD_PIV.rotation_euler.z = math.radians(10); CLOUD_PIV.keyframe_insert("rotation_euler", frame=t0)
CLOUD_PIV.rotation_euler.z = math.radians(80); CLOUD_PIV.keyframe_insert("rotation_euler", frame=E["TL1"]); CLOUD_PIV.rotation_euler.z = math.radians(95); CLOUD_PIV.keyframe_insert("rotation_euler", frame=END)
# he walks back in (older, fedora on), stops at the scar
SCAR_STAND = Vector((BARK.x, BARK.y, 0)) - LINE * 0.62
R_A = SCAR_STAND - LINE * 3.4 - PERP * 2.6
rpath = path_fn([(E["BACK"], (R_A.x, R_A.y)), (1030, (SCAR_STAND.x, SCAR_STAND.y))])
d_ = (SCAR_STAND - R_A); ryaw = lambda f: yaw_of(d_) if f < 1018 else yaw_of(d_) + (YAW2 - yaw_of(d_)) * smoothstep((f - 1018) / 12.0)
H.walk(rpath, ryaw, E["BACK"], 1030, stride=0.70)
walk_arms(ctrl, rpath, E["BACK"], 1030, amp=0.09, out=0.03)
look_at(ctrl, 1000, BARK + UP * 0.2, limit=(60, 35))
key_face(MAN, 960, smile=0.0, jaw=0.0, brow=-0.3, squint=0.3)
stand(H, ctrl, 1040, SCAR_STAND, YAW2, flex=2.0); hands_hang(1040)
# ================================================================== b5: palm on the scar, the stuck axe, too thick
look_at(ctrl, 1050, BARK, limit=(60, 40)); key_face(MAN, 1050, smile=0.0, jaw=0.05, brow=-0.5, squint=0.4)
hang_hand(ctrl, "R", 1058); hang_hand(ctrl, "L", 1058)
hang_hand(ctrl, "R", 1044)
hang_hand(ctrl, "R", 1092); hang_hand(ctrl, "L", 1092)
stand(H, ctrl, 1092, SCAR_STAND, YAW2, flex=4.0)
hang_hand(ctrl, "R", 1108)
# the axe
AXH = O["AxeHandle"]; AXE_PARTS = [AXH, O["AxeHead"]]
G1, G2 = Vector(sc["AXE_GRIP"]), Vector(sc["AXE_GRIP2"])
HD = (G1 - G2).normalized()                       # along the handle, out toward the knob
HD2 = Vector((HD.x, HD.y, 0)).normalized()
AX_STAND = Vector((G1.x, G1.y, 0)) + HD2 * 0.36 + Vector((-HD2.y, HD2.x, 0)) * 0.05      # v002: 6 cm closer, the left hand reaches its grip
stand(H, ctrl, 1100, SCAR_STAND, YAW2, flex=3.0)
H.walk(path_fn([(1100, (SCAR_STAND.x, SCAR_STAND.y)), (1122, (AX_STAND.x, AX_STAND.y))]), lambda f: YAW2 + (yaw_of(-HD2) - YAW2) * smoothstep((f - 1100) / 22.0), 1100, 1122, stride=0.5)
proxy = bpy.data.objects.new("AxeGripProxy", AXH.data); sc.collection.objects.link(proxy); proxy.matrix_world = AXH.matrix_world.copy(); proxy.hide_render = True
for f, lean in ((1126, 6.0), (1140, 14.0), (1152, 5.0), (1168, 17.0), (1184, 6.0), (1196, 6.0)):
    stand(H, ctrl, f, AX_STAND - HD2 * (0.02 if lean < 10 else -0.04), yaw_of(-HD2), flex=lean * 0.6 + 10.0)
    if f in (1126,):
        grip_object(MAN, "R", f, proxy, G1, Vector((0, 0, -1)))
        grip_object(MAN, "L", f, proxy, G2, Vector((0, 0, -1)))
        for s_ in "LR": apply_pose(MAN, s_, "wrap_grip", f)
        # v002 (finger check): the open hands arrive 7 cm out from the handle (toward him) and close onto it
        for s_ in "LR":
            fs(1126); Mg = MAN.matrix_world @ MAN.pose.bones["IK_hand." + s_].matrix
            Ma = Mg.copy(); Ma.translation = Mg.translation + HD2 * 0.07 + Vector((0, 0, 0.02))
            ctrl.key_world("IK_hand." + s_, 1123, Ma, rot=True); apply_pose(MAN, s_, "relaxed", 1123)
            Mb = Mg.copy(); Mb.translation = Mg.translation + HD2 * 0.015 + Vector((0, 0, 0.005))
            ctrl.key_world("IK_hand." + s_, 1125, Mb, rot=True); apply_pose(MAN, s_, "relaxed", 1125)
        fs(1126); Mg = MAN.matrix_world @ MAN.pose.bones["IK_hand.L"].matrix          # as the lean starts the left palm stays 4 mm off
        Mc = Mg.copy(); Mc.translation = Mg.translation + HD2 * 0.004 + Vector((0, 0, 0.003)); ctrl.key_world("IK_hand.L", 1128, Mc, rot=True)
    key_head(ctrl, f, 0.0, 15.0 - lean * 0.3)
    key_face(MAN, f, smile=-0.3 if lean > 10 else 0.0, jaw=0.25 if lean > 10 else 0.0, brow=-0.8 if lean > 10 else -0.3, squint=0.9 if lean > 10 else 0.3)
for s_ in "LR":
    pb = MAN.pose.bones["IK_hand." + s_]
    for f in (1126, 1196):
        fs(1126); pb.keyframe_insert("location", frame=f); pb.keyframe_insert("rotation_quaternion", frame=f)
bpy.data.objects.remove(proxy, do_unlink=True)
fs(1126)
_fq = {pb.name: pb.rotation_quaternion.copy() for pb in MAN.pose.bones if pb.name.startswith("finger")}
for n_, q_ in _fq.items():
    pb = MAN.pose.bones[n_]; pb.rotation_quaternion = q_; pb.keyframe_insert("rotation_quaternion", frame=1198, group=n_)
# v002 (finger check): the release: both open hands lift 6 cm off the handle (toward him) before they drop
for s_ in "LR":
    fs(1198); Mg = MAN.matrix_world @ MAN.pose.bones["IK_hand." + s_].matrix
    Mr = Mg.copy(); Mr.translation = Mg.translation + HD2 * 0.06 + Vector((0, 0, 0.02))
    ctrl.key_world("IK_hand." + s_, 1201, Mr, rot=True); apply_pose(MAN, s_, "relaxed", 1201)
# axe wobbles on each yank (it stays stuck)
AXH.rotation_mode = 'QUATERNION'; M0 = AXH.matrix_basis.copy()
for f, a_ in ((1126, 0.0), (1140, 1.5), (1152, 0.0), (1168, 2.0), (1184, 0.0)):
    AXH.matrix_world = Matrix.Translation(Vector(sc["HIT"]) * 0 + M0.translation) @ Matrix.Rotation(math.radians(a_), 4, PERP) @ Matrix.Translation(-M0.translation) @ M0 if False else M0 @ Matrix.Rotation(math.radians(a_), 4, 'Y')
    AXH.keyframe_insert("location", frame=f); AXH.keyframe_insert("rotation_quaternion", frame=f)
AX_BACK = AX_STAND + HD2 * 0.55
H.walk(path_fn([(1200, (AX_STAND.x, AX_STAND.y)), (1222, (AX_BACK.x, AX_BACK.y))]), lambda f: yaw_of(-HD2), 1200, 1222, stride=0.45)
for f in range(1205, 1223, 4): hands_hang(f, out=0.03)
hands_hang(1222, out=0.03)
for f in range(1222, 1272, 8):
    stand(H, ctrl, f, AX_BACK, yaw_of(-HD2), flex=-2.0); hands_hang(f)
look_at(ctrl, 1226, Vector((0, 0, 6.0)), limit=(50, 45)); key_face(MAN, 1226, smile=-0.2, jaw=0.15, brow=0.4, squint=0.0)
for i, f in enumerate(range(1236, 1270, 8)):
    key_head(ctrl, f, (12 if i % 2 else -12), -28.0)
key_face(MAN, 1262, smile=-0.3, jaw=0.05, brow=-0.6, squint=0.3)

# ================================================================== b6: the bundle, the match, the fuse
DYN = O["Dynamite"]; STRAP = O["Strap"]; FUSE = O["Fuse"]
DP = Vector(sc["DYN_PT"]); DN = Vector(sc["DYN_N"])
DYN_STAND = Vector((DP.x, DP.y, 0)) + DN * 0.62
H.walk(path_fn([(1272, (AX_BACK.x, AX_BACK.y)), (1300, (DYN_STAND.x, DYN_STAND.y))]), lambda f: yaw_of(-HD2) + (yaw_of(-DN) - yaw_of(-HD2)) * smoothstep((f - 1272) / 28.0), 1272, 1300, stride=0.6)
walk_arms(ctrl, path_fn([(1272, (AX_BACK.x, AX_BACK.y)), (1300, (DYN_STAND.x, DYN_STAND.y))]), 1272, 1300, amp=0.06)
SIDE = Vector((-DN.y, DN.x, 0))
# v002 (director's finger check): v001's palms on the bundle put the fingers 59 mm into the band; after two re-stagings the
# simplify rule applies: he stands at the strapped bundle and checks it by eye (lean, look), hands free
_dg = bpy.context.evaluated_depsgraph_get()
def dyn_front(off):
    o_ = DP + off + DN * 0.30
    hit_, loc_, nrm_, idx_, ob_, *_ = sc.ray_cast(_dg, o_, -DN, distance=0.6)
    return (loc_ if hit_ and ob_ is not None and ob_.name.startswith(("Dynamite", "Strap")) else DP + off + DN * 0.035), ob_.name if hit_ and ob_ else None
for f, push in ((1300, 0.0), (1380, 0.0), (1392, 1.0), (1404, 0.4), (1414, 1.0), (1424, 0.0)):
    stand(H, ctrl, f, DYN_STAND + DN * 0.02 * (1 - push), yaw_of(-DN), flex=6.0 + 6.0 * push)
    hands_hang(f, out=0.05)       # v002 simplify rule: he checks the strapped bundle by eye; no hand contact, nothing sinks in
    look_at(ctrl, f, DP, limit=(50, 45))
key_face(MAN, 1392, smile=-0.2, jaw=0.1, brow=-0.6, squint=0.5)
# to the crates; pick a match from the box; strike it on the box side; back to the fuse end
CT = Vector(sc["CRATE_TOP"]); MBOX = Vector(sc["MBOX"])
_to = (Vector((DYN_STAND.x, DYN_STAND.y, 0)) - Vector((MBOX.x, MBOX.y, 0))).normalized()
CR_STAND = Vector((MBOX.x, MBOX.y, 0)) + _to * 0.75          # v002: no reach to the box any more; hands clear of the crates
cpath = path_fn([(1426, (DYN_STAND.x, DYN_STAND.y)), (1446, (CR_STAND.x, CR_STAND.y))])
cdir = -_to
H.walk(cpath, lambda f: yaw_of(-DN) + (yaw_of(cdir) - yaw_of(-DN)) * smoothstep((f - 1426) / 20.0), 1426, 1446, stride=0.55)
walk_arms(ctrl, cpath, 1426, 1446, amp=0.06)
MATCH = O["Match"]; MATCH.rotation_mode = 'QUATERNION'
cside = Vector((-cdir.y, cdir.x, 0))
def KMATCH(p, stick):           # the match frame: local Z along the stick (toward the head)
    z = Vector(stick).normalized(); x = (cside - z * cside.dot(z)).normalized(); y = z.cross(x)
    M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = p; return M
def best_match(f, place, dirs, pole_fn, tol=15):
    """key the pinch on the match placed by place(d) for the stick direction d that the hand reaches best"""
    best = None
    for d in dirs:
        e, a_ = key_prop_hand(ctrl, "R", f, KMATCH(place(d), d), R_PINCH, pose="pinch", pole=pole_fn(), search=True, tol_deg=999)
        if best is None or a_ + e * 400 < best[0]: best = (a_ + e * 400, d, e, a_)
    e, a_ = key_prop_hand(ctrl, "R", f, KMATCH(place(best[1]), best[1]), R_PINCH, pose="pinch", pole=pole_fn(), search=True, tol_deg=tol)
    log("MATCHGRIP", f, "mm", round(e * 1000, 1), "deg", round(a_, 1)); return best[1]
def dirs_around(base, tilts, step=20):
    out = []
    for t in tilts:
        for k in range(0, 360, step):
            h = Matrix.Rotation(math.radians(k), 3, 'Z') @ Vector((base.x, base.y, 0)).normalized()
            out.append((h * math.cos(math.radians(t)) + UP * math.sin(math.radians(t))).normalized())
    return out
for f, fl_ in ((1446, 14.0), (1452, 22.0), (1470, 18.0)):
    stand(H, ctrl, f, CR_STAND, yaw_of(cdir), flex=fl_); hang_hand(ctrl, "L", f, out=0.08)      # clear of the crate side
hang_hand(ctrl, "R", 1440); hang_hand(ctrl, "R", 1444, out=0.14, swing=-0.05, lift=0.22)      # out from the crate side before he raises the match
PRH = lambda: Wh(MAN, "upperarm01.R") + Vector((0, 0, -0.45)) + cdir * 0.1 - cside * 0.35
# v002 (director's finger check, simplify rule): no pinch off the box (the thumb went under the match into the box and
# the knuckles into the lid). The match is already in his right hand from the walk to the crate (it appears unseen,
# 03_camera.py); at the crate he raises it and lights it with a thumbnail flick in the air: no surface contact at all.
fs(1430); MATCH.matrix_world = W(MAN, "wrist.R") @ R_PINCH; MATCH.keyframe_insert("location", frame=1); MATCH.keyframe_insert("rotation_quaternion", frame=1)
owner_switch(MATCH, 1431, MAN, "wrist.R", log=log)
apply_pose(MAN, "R", "pinch", 1431)
HOLD = lambda: Wh(MAN, "upperarm01.R") + Vector((0, 0, -0.12)) + cdir * 0.22 - cside * 0.04      # well above the lid
SDIR = (cdir * 0.55 + UP * 0.83).normalized()
fs(1447); Kup = KMATCH(HOLD() - cdir * 0.16 + UP * 0.06, SDIR)          # up and back first: the hand rises clear of the lid edge
key_prop_hand(ctrl, "R", 1448, Kup, R_PINCH, pose="pinch", pole=PRH(), search=True, tol_deg=90)
for f, lift in ((1452, 0.0), (1457, 0.035), (1461, 0.0), (1468, 0.01)):
    fs(f - 1); Kw = KMATCH(HOLD() + UP * lift, SDIR)
    e, a_ = key_prop_hand(ctrl, "R", f, Kw, R_PINCH, pose="pinch", pole=PRH(), search=True, tol_deg=12)
    log("MATCHHOLD", f, round(e * 1000, 1), round(a_, 1))
look_at(ctrl, 1452, HOLD(), limit=(50, 45))
FL = O["MatchFlame"]; FL.scale = (0.01, 0.01, 0.02); FL.keyframe_insert("scale", frame=1462); FL.scale = (1.6, 1.6, 3.2); FL.keyframe_insert("scale", frame=1467); FL.scale = (1, 1, 2); FL.keyframe_insert("scale", frame=1473)
key_face(MAN, 1465, smile=0.0, jaw=0.0, brow=-0.4, squint=0.6)
# back to the fuse end (hangs from the bundle to ~0.9 m); the head touches it
FP = [Vector(p) for p in json.load(open(os.path.join(HERE, "fuse_pts.json")))]
FEND = FP[-1]
FU_STAND = Vector((FEND.x, FEND.y, 0)) + DN * 0.60
fpath = path_fn([(1470, (CR_STAND.x, CR_STAND.y)), (1488, (FU_STAND.x, FU_STAND.y))])
H.walk(fpath, lambda f: yaw_of(cdir) + (yaw_of(-DN) - yaw_of(cdir)) * smoothstep((f - 1470) / 18.0), 1470, 1488, stride=0.55)
hang_hand(ctrl, "L", 1470); hang_hand(ctrl, "L", 1488)
for f in (1492, 1502):
    stand(H, ctrl, f, FU_STAND, yaw_of(-DN), flex=16.0); hang_hand(ctrl, "L", f)
    base = (FEND - (Wh(MAN, "upperarm01.R") + Vector((0, 0, -0.25))))
    best_match(f, lambda d: FEND - d * 0.029, [d for d in dirs_around(base, (-60, -45, -30, -15), step=30)], PRH, tol=20)
look_at(ctrl, 1494, FEND, limit=(50, 45)); key_face(MAN, 1496, smile=0.0, jaw=0.1, brow=-0.5, squint=0.4)
# the spark starts; he flicks the match away and runs
FIRE_T = 1500
owner_switch(MATCH, 1504, None, log=log)
fs(1503); m0 = MATCH.matrix_world.copy()
ballistic(MATCH, 1504, 1530, m0.translation, (-DN + UP * 0.5) * 1.2, Vector((1, 0, 0)), 8.0, floor=0.03)
FL.scale = (1, 1, 2); FL.keyframe_insert("scale", frame=1522); FL.scale = (0.01, 0.01, 0.01); FL.keyframe_insert("scale", frame=1530)
SPARK = O["FuseSpark"]; FUSEC = FUSE.data
FUSEC.bevel_factor_end = 1.0; FUSEC.keyframe_insert("bevel_factor_end", frame=FIRE_T)
FUSEC.bevel_factor_end = 0.05; FUSEC.keyframe_insert("bevel_factor_end", frame=E["BLAST"] - 2)
set_interp(FUSEC, 'LINEAR')
SPB = [o for o in O if o.name.startswith("SparkBit")]
for f in range(FIRE_T, E["BLAST"], 2):
    u = 1.0 - (f - FIRE_T) / (E["BLAST"] - 2 - FIRE_T) * 0.95; i = min(len(FP) - 1, int(u * (len(FP) - 1)))
    SPARK.location = FP[i]; SPARK.keyframe_insert("location", frame=f)
    k = 1.0 + 0.4 * math.sin(f * 1.7); SPARK.scale = (k,) * 3; SPARK.keyframe_insert("scale", frame=f)
SPARK.location = (0, 0, -20); SPARK.keyframe_insert("location", frame=FIRE_T - 1); SPARK.keyframe_insert("location", frame=E["BLAST"])
set_interp(SPARK, 'CONSTANT', "location")
for j, o in enumerate(SPB):     # little sparks spitting off the burning point, each a short life, recycled
    for k in range(0, (E["BLAST"] - FIRE_T) // 12):
        fa = FIRE_T + k * 12 + (j % 12); fb = fa + 10
        if fb >= E["BLAST"]: break
        u = 1.0 - (fa - FIRE_T) / (E["BLAST"] - 2 - FIRE_T) * 0.95; i = min(len(FP) - 1, int(u * (len(FP) - 1)))
        dv = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(0.2, 1.5))).normalized() * random.uniform(0.25, 0.6)
        o.location = (0, 0, -20); o.keyframe_insert("location", frame=fa - 1)
        o.location = FP[i]; o.rotation_euler = dv.to_track_quat('Z', 'Y').to_euler(); o.keyframe_insert("location", frame=fa); o.keyframe_insert("rotation_euler", frame=fa)
        o.location = FP[i] + dv * 0.25 - Vector((0, 0, 0.02)); o.keyframe_insert("location", frame=fb)
        o.location = (0, 0, -20); o.keyframe_insert("location", frame=fb + 1)
    set_interp(o, 'LINEAR')
# the run (b6 -> b7) to his second mark, then he turns round to look
RUN_A = FU_STAND; RUN_B = MAN2
rp = path_fn([(1504, (RUN_A.x, RUN_A.y)), (1514, (RUN_A.x - LINE.x * 0.4, RUN_A.y - LINE.y * 0.4)), (1612, (RUN_B.x, RUN_B.y))])
H.walk(rp, lambda f: yaw_of(-DN) + (YAW1 - yaw_of(-DN)) * smoothstep((f - 1504) / 10.0), 1504, 1612, stride=1.15, lift=0.14, bob=0.035, lean=14.0, duty=0.45)
walk_arms(ctrl, rp, 1504, 1612, stride=1.15, amp=0.20, step=3)
key_face(MAN, 1540, smile=0.0, jaw=0.2, brow=0.2, squint=0.2)
for f, yw in ((1612, YAW1), (1630, YAW1 + 90), (1642, YAW2)):
    stand(H, ctrl, f, RUN_B, yw, flex=4.0); hands_hang(f)
look_at(ctrl, 1642, Vector((0, 0, 1.6)), limit=(60, 30))

# ================================================================== b7-b8: the blast, the bullet comes back
BL = E["BLAST"]
SPK_S, SPK_T = O["StumpSpikes"], O["CrownSpikes"]
vis(BAND, BL, False)
for o in (SPK_S, SPK_T): vis(o, 1, False); vis(o, BL, True)
for o in (DYN, STRAP, FUSE, HOLE, CALL): vis(o, BL, False)
# slow motion: time runs at 1x until BL+6, then the blast is shown at ~1/6 speed until the bullet is out, ~1/12 after
def tblast(f):
    return pchip([(BL, 0.0), (BL + 6, 6.0), (BL + 60, 16.0), (E["OUT"], 30.0), (E["BLACK"], 45.0), (E["BLACK"] + 1, 45.2)])(f)
FIRE_C = Vector((0, 0, 1.55))
def grow(o, f0, f1, p0, vel, r0, r1, step=3, rise=0.0):
    vis(o, 1, False); vis(o, f0, True)
    for f in list(range(f0, f1, step)) + [f1]:
        t = tblast(f) / 60.0; k = 1 - math.exp(-t * 6.0)
        o.location = p0 + vel * k + UP * rise * t; s_ = r0 + (r1 - r0) * k; o.scale = (s_,) * 3
        o.rotation_euler = (t * 0.6, t * 0.4, t * 0.5)
        o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f); o.keyframe_insert("rotation_euler", frame=f)
FCORE = sorted([o for o in O if o.name.startswith("FireCore")], key=lambda o: o.name)
FIREs = sorted([o for o in O if o.name.startswith("Fire") and not o.name.startswith("FireCore")], key=lambda o: o.name)
for i, o in enumerate(FCORE):
    a_ = 2 * math.pi * i / len(FCORE); dv = Vector((math.cos(a_), math.sin(a_), random.uniform(-0.2, 0.5))) * 0.5
    if dv.dot(-LINE) > 0.2: dv = dv - (-LINE) * 0.6       # keep the bullet's exit lane clear
    grow(o, BL, E["BLACK"], FIRE_C + dv * 0.2, dv, 0.1, 1.5, rise=0.25)
    o.scale = (1.5,) * 3; o.keyframe_insert("scale", frame=E["BLACK"]); o.scale = (0.35,) * 3; o.keyframe_insert("scale", frame=E["BLACK"] + 90)
for i, o in enumerate(FIREs):
    a_ = 2 * math.pi * i / len(FIREs) + 0.3; dv = Vector((math.cos(a_), math.sin(a_), random.uniform(-0.1, 0.6))) * 1.4
    if dv.dot(-LINE) > 0.3: dv = dv + PERP * (1.2 if dv.dot(PERP) >= 0 else -1.2)
    grow(o, BL, E["BLACK"], FIRE_C, dv, 0.1, 2.0, rise=0.4)
    o.scale = (2.0,) * 3; o.keyframe_insert("scale", frame=E["BLACK"]); o.scale = (0.02,) * 3; o.keyframe_insert("scale", frame=E["BLACK"] + 60)
for i, o in enumerate(SMK[:13]):
    a_ = 2 * math.pi * i / 13; dv = Vector((math.cos(a_), math.sin(a_), random.uniform(0.3, 1.3))) * 2.4
    if dv.dot(-LINE) > 0.3: dv = dv + PERP * (1.6 if dv.dot(PERP) >= 0 else -1.6)
    grow(o, BL + 4, END, FIRE_C + UP * 0.3, dv, 0.1, 2.6, rise=0.9)
# splinters: radial burst from the band (slow motion clock)
for i, o in enumerate(SPL[12:]):
    a_ = random.uniform(0, 2 * math.pi); z0 = random.uniform(Z1 + 0.05, Z2 - 0.05)
    p0 = Vector((TR * 0.8 * math.cos(a_), TR * 0.8 * math.sin(a_), z0))
    dv = Vector((math.cos(a_), math.sin(a_), random.uniform(-0.1, 0.7))).normalized() * random.uniform(6, 16)
    if dv.dot(-LINE) > 0.85 * dv.length: dv = dv + PERP * 6.0
    ax = Vector((random.random() - 0.5, random.random() - 0.5, random.random() - 0.5)).normalized()
    vis(o, 1, False); vis(o, BL, True)
    o.rotation_mode = 'QUATERNION'
    for f in list(range(BL, END, 3)) + [END]:
        t = tblast(f) / 60.0 if f < E["BLACK"] else (tblast(E["BLACK"]) + (f - E["BLACK"])) / 60.0
        p = p0 + dv * t - Vector((0, 0, 4.9 * t * t))
        if p.z < 0.03: p.z = 0.03
        o.location = p; o.rotation_quaternion = Quaternion(ax, 12.0 * min(t, 1.2)); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
SHK = O["Shockwave"]; vis(SHK, 1, False); vis(SHK, BL, True); vis(SHK, BL + 160, False)
for f in range(BL, BL + 161, 4):
    t = tblast(f) / 60.0; k = 0.4 + 14.0 * (1 - math.exp(-t * 4.0))
    SHK.location = (0, 0, 0.12); SHK.scale = (k, k, 0.25 + 0.5 * (1 - math.exp(-t * 4.0))); SHK.keyframe_insert("location", frame=f); SHK.keyframe_insert("scale", frame=f)
for i, o in enumerate([o for o in O if o.name.startswith("BlastLeaf")]):
    a_ = random.uniform(0, 2 * math.pi); p0 = Vector((random.uniform(-3, 3), random.uniform(-3, 3), random.uniform(3.0, 6.5)))
    dv = Vector((math.cos(a_), math.sin(a_), random.uniform(0.2, 1.0))) * random.uniform(3, 7)
    vis(o, 1, False); vis(o, BL + 2, True)
    for f in list(range(BL + 2, END, 4)):
        t = (tblast(f) if f < E["BLACK"] else tblast(E["BLACK"]) + (f - E["BLACK"]) * 0.5) / 60.0
        q = p0 + dv * (1 - math.exp(-t * 2.0)) * 1.2 - Vector((0, 0, 0.6 * t)); q.z = max(0.03, q.z)
        o.location = q; o.rotation_euler = (t * 7 + i, t * 5, i); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
# the crown drops and topples away from him (to +PERP), lands by the aftermath
TOP = O["Oak_Top"]; TOP.rotation_mode = 'QUATERNION'
T0w = TOP.matrix_world.copy(); pivot = Vector((0, 0, Z2)) + PERP * TR * 0.9
def top_at(drop, ang):
    R = Matrix.Translation(pivot - UP * drop) @ Matrix.Rotation(math.radians(ang), 4, LINE) @ Matrix.Translation(-pivot) @ T0w
    return R
# sign: which way does +ang tip the crown? pick the one moving its top toward +PERP
tst = top_at(0, 30).translation + (top_at(0, 30).to_3x3() @ Vector((0, 0, 3.0)))
SG = 1.0 if tst.dot(PERP) > 0 else -1.0
LAND = E["BLACK"] - 30
for f in list(range(BL, E["BLACK"] + 40, 3)):
    if f < E["BLACK"]: t = tblast(f) / 60.0
    else: t = 1.0
    u = min(1.0, max(0.0, (f - BL) / (LAND - BL)))
    drop = min(Z2 - Z1 + 0.05, 2.0 * t * t * 9.8)
    ang = SG * 80.0 * (u ** 2.2)
    TOP.matrix_world = top_at(drop, ang)
    TOP.keyframe_insert("location", frame=f); TOP.keyframe_insert("rotation_quaternion", frame=f)
# the crates are knocked over by the blast wave
CR1, CR2, LID = O["Crate"], O["Crate2"], O["CrateLid"]
for o, dv, sp in ((CR2, PERP * 1.4 - LINE * 0.6, 70.0), (LID, PERP * 2.2 - LINE * 1.0 + UP * 0.8, 160.0)):
    o.rotation_mode = 'QUATERNION'; fs(BL); M0 = o.matrix_world.copy()
    o.keyframe_insert("location", frame=BL); o.keyframe_insert("rotation_quaternion", frame=BL)
    for f in range(BL + 3, END, 6):
        t = (tblast(f) if f < E["BLACK"] else tblast(E["BLACK"]) + (f - E["BLACK"])) / 60.0; k = min(1.0, t / 0.8)
        p = M0.translation + dv * k; p.z = max(0.27 if o is CR2 else 0.04, M0.translation.z + dv.z * k - 4.9 * t * t * (1 if o is LID else 0.3))
        o.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(math.radians(sp * k), 4, LINE) @ M0.to_3x3().to_4x4()
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
for o in (O["Matchbox"],) + tuple(o for o in O if o.name.startswith("SpareDyn")): vis(o, BL, False)
# the old bullet: tumbles out of the splintering wood, straightens, flies at his forehead
fs(1642); HEAD2 = eyes(1642) + UP * 0.035 + (-LINE) * 0.0
EXIT = LODGE - LINE * 0.15
def ret_pos(f):
    if f <= E["OUT"]:
        u = (f - BL) / (E["OUT"] - BL); return LODGE.lerp(EXIT - LINE * 0.35, smoothstep(u))
    u = (f - E["OUT"]) / (E["BLACK"] - E["OUT"])
    a_ = EXIT - LINE * 0.35; b_ = HEAD2 - (HEAD2 - a_).normalized() * 0.11
    return a_.lerp(b_, u ** 1.15)
vis(BUL, 1, True); vis(BUL, E["CUT_OFF"], False); vis(BUL, BL, True); vis(BUL, E["BLACK"], False)
qback = (HEAD2 - EXIT).normalized().to_track_quat('Z', 'Y')
for f in range(BL, E["BLACK"] + 1, 2):
    BUL.location = ret_pos(f)
    if f < E["OUT"]:
        tum = Quaternion(PERP, math.radians(180 * (f - BL) / 60.0)) @ QL
        BUL.rotation_quaternion = QL.slerp(tum, 1.0) if f < E["OUT"] - 30 else tum.slerp(qback, (f - (E["OUT"] - 30)) / 30.0)
    else:
        BUL.rotation_quaternion = qback @ Quaternion((0, 0, 1), (f - E["OUT"]) * 0.18)
    BUL.keyframe_insert("location", frame=f); BUL.keyframe_insert("rotation_quaternion", frame=f)
quat_continuity(BUL)
# his face as it comes (slow motion: the fear grows)
for f, (yw, pt) in ((1650, (0, -2)), (1700, (-4, 2)), (1800, (-6, 4)), (1950, (-8, 6)), (2100, (-10, 8)), (E["BLACK"], (-12, 10))):
    u = (f - 1650) / 550.0
    stand(H, ctrl, f, RUN_B - LINE * 0.06 * u, YAW2 + yw * 0.6, flex=4.0 - 10.0 * u, side=-2.0 * u)
    hang_hand(ctrl, "L", f, bend=0.1 + 0.2 * u, out=0.04 * u)
    hang_hand(ctrl, "R", f, swing=0.10 * u, lift=0.22 * u, bend=0.15 + 0.35 * u, out=0.03)
    look_at(ctrl, f, bullet_pos(f) if f >= E["OUT"] else Vector((0, 0, 1.7)), limit=(40, 25))
key_face(MAN, 1650, smile=0.0, jaw=0.05, brow=0.2, squint=0.0)
key_face(MAN, 1720, smile=-0.2, jaw=0.25, brow=0.9, squint=0.0)
key_face(MAN, 1900, smile=-0.5, jaw=0.6, brow=1.0, squint=0.0)
key_face(MAN, 2100, smile=-0.6, jaw=0.85, brow=1.0, squint=0.0)
blinks(MAN, [200, 620, 1010, 1230, 1335, 1430, 1580])

# ================================================================== b9: aftermath (he lies in the grass; his hat rolled clear)
LIE = RUN_B - LINE * 0.45
LY = YAW2
def lie(f):
    """lying on his back, head away from the tree: the standing relaxed pose turned rigidly about the pelvis"""
    stand(H, ctrl, -300, Vector((0, 0, 0)), 0.0, flex=0.0); hands_hang(-300, bend=0.1); key_head(ctrl, -300, 8.0, -4.0)
    fs(-300)
    Mrot = Matrix.Translation(LIE + Vector((0, 0, 0.105))) @ Matrix.Rotation(math.radians(LY + 180), 4, 'Z') @ Matrix.Rotation(math.radians(-90), 4, 'X') @ Matrix.Translation(-H.root_head)
    for bn in ("root", "IK_foot.L", "IK_foot.R", "IK_hand.L", "IK_hand.R", "Pole_knee.L", "Pole_knee.R", "Pole_elbow.L", "Pole_elbow.R"):
        Mw = MAN.matrix_world @ MAN.pose.bones[bn].matrix
        ctrl.key_world(bn, f, Mrot @ Mw, rot=True) if not bn.startswith("Pole") else None
        if bn.startswith("Pole"):
            pb = MAN.pose.bones[bn]; tgt = Mrot @ Mw.translation
            pb.location = ctrl.rest(bn).to_3x3().inverted() @ (tgt - ctrl.BN[bn].head_local); pb.keyframe_insert("location", frame=f, group=bn)
    for k in ("neck01", "neck02", "neck03", "head"):
        pass
for f in (E["BLACK"] + 1, B["b10"]):
    lie(f); key_head(ctrl, f, 8.0, -4.0)
cut(MAN, E["BLACK"])
eyes_closed(MAN, E["BLACK"] + 2, B["b10"] + 40, ramp=2)
key_face(MAN, E["BLACK"] + 1, smile=0.0, jaw=0.08, brow=0.0, squint=0.0)
for b_ in ("root", "IK_foot.L", "IK_foot.R", "IK_hand.L", "IK_hand.R"):
    pass
# the hat: off the head at the black frame, a static copy rolls to a stop in the grass in front of the camera
fs(E["BLACK"] - 1)
dg = bpy.context.evaluated_depsgraph_get(); he = HAT.evaluated_get(dg); me = bpy.data.meshes.new_from_object(he)
HATP = bpy.data.objects.new("HatOnGrass", me); sc.collection.objects.link(HATP); HATP.matrix_world = HAT.matrix_world.copy()
cen = sum((Vector(v.co) for v in me.vertices), Vector()) / len(me.vertices)
me.transform(Matrix.Translation(-cen)); HATP.matrix_world = HAT.matrix_world @ Matrix.Translation(cen)
vis(HAT, E["BLACK"], False); vis(HATP, 1, False); vis(HATP, E["BLACK"], True)
HP0 = LIE - LINE * 0.95 + PERP * 0.85
HATP.rotation_mode = 'QUATERNION'
bb = [Vector(v.co) for v in me.vertices]; hz = -min(v.z for v in bb)
for f, u in ((E["BLACK"], 0.0), (E["BLACK"] + 40, 0.75), (E["BLACK"] + 70, 1.0)):
    p = (HP0 + PERP * 0.9).lerp(HP0, u); p.z = hz + 0.01 + 0.06 * math.sin(u * math.pi) * (1 - u)
    HATP.location = p; HATP.rotation_quaternion = Quaternion(UP, math.radians(260 * u)) @ Quaternion(LINE, math.radians(12 * (1 - u)))
    HATP.keyframe_insert("location", frame=f); HATP.keyframe_insert("rotation_quaternion", frame=f)
# dust where the crown landed
for i in range(3):
    o = [x for x in O if x.name.startswith("SmokeW")][3 + i]
    vis(o, 1, False); vis(o, LAND, True); vis(o, B["b10"], False)
    lp = PERP * (4.0 + 2.5 * i) + LINE * random.uniform(-1, 1)
    for f, k in ((LAND, 0.2), (LAND + 60, 0.9), (B["b10"], 1.2)):
        o.location = lp + UP * (0.4 + 0.3 * k); o.scale = (k * 1.4, k * 1.2, k * 0.6); o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
# the white smoke the camera rises into (to the newspaper)
WS = [x for x in O if x.name.startswith("SmokeW")][:3]
for i, o in enumerate(WS):
    vis(o, 1, False); vis(o, E["BLACK"], True); vis(o, E["NEWS"], False)
    o.location = LIE + UP * (4.6 + 0.5 * i) + PERP * (0.3 * i); o.scale = (0.9, 0.9, 0.6); o.keyframe_insert("location", frame=E["BLACK"]); o.keyframe_insert("scale", frame=E["BLACK"])
    o.location = LIE + UP * (5.0 + 0.5 * i) + PERP * (0.3 * i); o.scale = (1.2, 1.2, 0.8); o.keyframe_insert("location", frame=E["NEWS"]); o.keyframe_insert("scale", frame=E["NEWS"])

# ================================================================== b10-b11: the newspaper, the clippings
NEWSP = O["NEWS_Paper1905"]
bend = NEWSP.modifiers["bend"]
for f in range(E["NEWS"], END + 1, 12):
    bend.angle = math.radians(6 + 3 * math.sin(f / 9.0)); bend.keyframe_insert("angle", frame=f)
for i, c in enumerate([o for o in O if o.name.startswith("NEWS_Clip")]):
    c.rotation_mode = 'XYZ'; base = c.rotation_euler.copy()
    for f in range(E["NEWS"], END + 1, 10):
        c.rotation_euler = (base.x + math.radians(2.5 * math.sin(f / 7.0 + i)), base.y, base.z + math.radians(1.0 * math.sin(f / 11.0 + i)))
        c.keyframe_insert("rotation_euler", frame=f)
LG = bpy.data.materials["M_LampGlow"].node_tree.nodes["Emission"].inputs["Strength"]
for f in range(E["NEWS"], END + 1, 6):
    LG.default_value = 6.0 + 1.2 * math.sin(f * 0.9) + 0.6 * math.sin(f * 2.3); LG.keyframe_insert("default_value", frame=f)

quat_continuity(MAN)
sc["B"] = json.dumps(B); sc["E"] = json.dumps(E)
exec(open(HERE + "/02w_warp.py").read())          # v002: warp onto the VO; the camera is 03_camera.py
json.dump(LOG, open(os.path.join(HERE, "..", "review", "animate_log.json"), "w"), indent=0)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("ANIM_OK", OUT)
