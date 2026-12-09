"""PoolDrainTrap v001 stage B: acting, props, effects, the ONE camera, the underwater grade.
blender -b a.blend --python 02_animate.py -- <vo_or_none> <out.blend> [beats_json]
Each beat is keyed inside its own frame block (BEAT table) so it can be retimed per beat when the client VO arrives.
Characters relocate only while the camera cannot see them; the one scene change to the hospital happens inside the
ambulance's red light (a short flash)."""
import bpy, bmesh, sys, math, random, json, os
from mathutils import Vector, Matrix, Quaternion, Euler
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read())
exec(open(PIPE + "/hand_poses.py").read())
exec(open(HERE + "/lib_anim.py").read())
args = sys.argv[sys.argv.index("--") + 1:]
VO, OUT = args[0], args[1]
random.seed(10)
END = 2600
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print("LOG", s)
O = bpy.data.objects
for o in O:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
WZ, FZ = -0.15, -1.45
HX = 100.0
# ---- beat blocks (placeholder VO: 2.4 words/s from 0.3 s)
BEAT = dict(B1=(1, 150), B2=(150, 330), B3=(330, 590), B4=(590, 865), B5=(865, 1190), B6=(1190, 1640), B7=(1640, 1990),
            B8=(1990, 2340), B9=(2340, 2600))
BOY, DAD, GUARD, MEDIC, MOM = O["Boy"], O["Dad"], O["Guard"], O["Medic"], O["Mom"]
CTRL = {}
for r in (BOY, DAD, GUARD, MEDIC, MOM):
    CTRL[r.name] = make_human_ctrl(r)
    add_hand_limits(r)
    for pb in r.pose.bones: pb.rotation_mode = 'QUATERNION'
    for s in "LR":
        lo = r.pose.bones["lowerarm01." + s]; lo.use_ik_limit_x = True; lo.ik_min_x = math.radians(-40); lo.ik_max_x = math.radians(145)
HUM = {n: Human(c) for n, c in CTRL.items()}
exec(open(HERE + "/lib_story.py").read())
CB, CD, CG, CM, CMo = CTRL["Boy"], CTRL["Dad"], CTRL["Guard"], CTRL["Medic"], CTRL["Mom"]
HB, HD, HG, HM, HMo = HUM["Boy"], HUM["Dad"], HUM["Guard"], HUM["Medic"], HUM["Mom"]

def rig_vis(rig, f, show):
    for o in [rig] + [c for c in rig.children]:
        vis(o, f, show)

# ================================================================== body-space posing helpers
def RW(yaw=0.0, flex=0.0, side=0.0):
    return Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(flex), 3, 'X') @ Matrix.Rotation(math.radians(side), 3, 'Y')
def body_M(H, pos, Rw):
    return Matrix.Translation(Vector(pos)) @ Rw.to_4x4() @ Matrix.Translation(-H.root_head)
def key_body(H, f, pos, yaw=0.0, flex=0.0, side=0.0, spine=(0.0, 0.0, 0.0), head=(0.0, 0.0)):
    """root at pos (the hip centre), turned by yaw (Z), flex (X, + = forward/face down) and side (Y); spine flex/twist/side; head (pitch +down, yaw +left)"""
    H.key_root(f, Vector(pos), yaw=yaw, flex=flex, side=side)
    H.key_spine(f, flex=spine[0], twist=spine[1], side=spine[2], head=(head[0], head[1]))
def key_foot_body(H, s, f, pos, Rw, off=(0, 0, 0), pitch=0.0, knee=(0, -0.6, 0.1)):
    """IK foot as a rigid copy of the rest foot under the body transform, shifted by `off` (rest/body space)"""
    rig = H.r; Mb = body_M(H, pos, Rw)
    a = rig.BN["foot." + s].head_local
    M = Mb @ Matrix.Translation(Vector(off)) @ Matrix.Translation(a) @ Matrix.Rotation(math.radians(pitch), 4, 'X') @ Matrix.Translation(-a) @ rig.rest("IK_foot." + s)
    rig.key_world("IK_foot." + s, f, M)
    kn = rig.BN["lowerleg01." + s].head_local + Vector(off) * 0.5 + Vector(knee)
    pole = Mb @ kn
    key_pole(rig, s, f, pole, kind="knee")
def key_foot_world(H, s, f, ankle, yaw=0.0, pitch=0.0, pole=None):
    """IK foot with the ankle at a world point, foot turned by yaw and pitched (+ = toes down)"""
    rig = H.r; a = rig.BN["foot." + s].head_local
    M = Matrix.Translation(Vector(ankle)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(pitch), 4, 'X') @ Matrix.Translation(-a) @ rig.rest("IK_foot." + s)
    rig.key_world("IK_foot." + s, f, M)
    if pole is not None: key_pole(rig, s, f, Vector(pole), kind="knee")
def floor_foot(H, s, f, xy, yaw, z=FZ, pole_fwd=0.8):
    a = H.r.BN["foot." + s].head_local
    key_foot_world(H, s, f, (xy[0], xy[1], z + a.z), yaw, 0.0, pole=Vector((xy[0], xy[1], z + 0.5)) + yaw_dir(yaw) * pole_fwd)
def shoulder(rig, s, f): fs(f); return Wh(rig, "upperarm01." + s)
def hand_body(H, s, f, Rw, off, d_loc, n_loc, pose="relaxed", pole_loc=(0.0, 0.5, -0.2)):
    """hand (wrist) at shoulder + Rw@off; fingers along Rw@d_loc, palm toward Rw@n_loc; elbow pole in body space"""
    rig = H.r.o; sh = shoulder(rig, s, f)
    sg = 1 if s == "L" else -1
    W_ = sh + Rw @ Vector(off); d = Rw @ Vector(d_loc); n = Rw @ Vector(n_loc)
    pl = sh + Rw @ Vector((pole_loc[0] * sg + 0.25 * sg, pole_loc[1], pole_loc[2]))
    apply_pose(rig, s, pose, f)
    H.key_hand(s, f, W_, d, n, pole=pl)
def hand_world(H, s, f, W_, d, n, pose="relaxed", pole=None):
    apply_pose(H.r.o, s, pose, f)
    H.key_hand(s, f, Vector(W_), Vector(d), Vector(n), pole=Vector(pole) if pole is not None else None)
def palm_on(H, s, f, P, fdir, normal=(0, 0, -1), pose="relaxed", pole=None, skin=0.012):
    surface_hand(H.r, s, f, Vector(P), Vector(fdir), pose=pose, pole=Vector(pole) if pole is not None else None, skin=skin, normal=normal)
def eyes_mid(rig, f): fs(f); return (Wh(rig, "eye.L") + Wh(rig, "eye.R")) / 2
def face_axes(rig, f):
    fs(f); M = W(rig, "head"); up = M.col[1].to_3d().normalized()
    e = (Wh(rig, "eye.L") + Wh(rig, "eye.R")) / 2; fw = (e - Wh(rig, "head")); fw = (fw - up * fw.dot(up)).normalized()
    return e, fw, up
def mouth(rig, f):
    e, fw, up = face_axes(rig, f); return e - up * 0.065 + fw * 0.035

# ================================================================== FX: keyed bursts (bubbles / spray), flow lines
FXG = bpy.data.node_groups["FX_Burst"]
M_BUB = bpy.data.materials["M_Bubble"]; M_SPRAY = bpy.data.materials["M_Spray"]
C_FX = bpy.data.collections["FX"]
def mset(md, ident, v, f=None):
    """Blender 5.2: geometry-node modifier inputs live in md.properties.inputs.<identifier>.value"""
    sock = getattr(md.properties.inputs, ident); sock.value = v
    if f is not None: sock.keyframe_insert("value", frame=f)
NB = [0]
def burst(f0, pos, count=40, spread=0.06, rise=0.5, life=1.6, size=0.012, delay=0.4, gravity=0.0, push=0.0, wobble=0.015, spray=False, ages=None):
    NB[0] += 1
    me = bpy.data.meshes.new("Burst%d" % NB[0]); o = bpy.data.objects.new("Burst%02d_f%d" % (NB[0], f0), me); C_FX.objects.link(o)
    o.location = Vector(pos); md = o.modifiers.new("fx", 'NODES'); md.node_group = FXG
    o.data.materials.append(M_SPRAY if spray else M_BUB)
    ids = {it.name: it.identifier for it in FXG.interface.items_tree if it.in_out == 'INPUT'}
    for k, v in (("Count", count), ("Seed", NB[0] * 7), ("Spread", spread), ("Rise", rise), ("Gravity", gravity), ("Size", size),
                 ("Life", life), ("Delay", delay), ("Push", push), ("Wobble", wobble)):
        mset(md, ids[k], v)
    aid = ids["Age"]
    if ages is None:
        ages = [(f0 - 1, -0.01), (f0, 0.0), (f0 + int((life + delay) * 60) + 2, (life + delay) / 1.0 + 2 / 60.0), (f0 + int((life + delay) * 60) + 3, 99.0)]
    for f, v in ages:
        mset(md, aid, v, f)
    for fc in iter_fcurves(o.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        kp_last = fc.keyframe_points[-1]; kp_last.interpolation = 'CONSTANT'
        if len(fc.keyframe_points) >= 2: fc.keyframe_points[-2].interpolation = 'CONSTANT'
    return o
FLOW = O["FlowLines"]; FLG = FLOW.modifiers["flow"].node_group
FID = {it.name: it.identifier for it in FLG.interface.items_tree if it.in_out == 'INPUT'}
def flow_key(f, strength, interp='LINEAR'):
    mset(FLOW.modifiers["flow"], FID["Strength"], strength, f)
md = FLOW.modifiers["flow"]
for k_, v_ in (("Count", 70), ("Radius", 1.0), ("Height", 0.8), ("Speed", 0.55)): mset(md, FID[k_], v_)
mset(md, FID["Age"], 0.0, 1); mset(md, FID["Age"], END / 60.0, END)
for fc in iter_fcurves(FLOW.animation_data.action): 
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'


# ================================================================== props
GRATE = O["Grate"]; RING = O["BoyRing"]; GOG = O["Goggles"]; STRAP = O["GoggleStrap"]; STR = O["Stretcher"]
GRATE.rotation_mode = 'XYZ'
def key_grate(f, ang):
    GRATE.rotation_euler = (0, math.radians(ang), 0); GRATE.keyframe_insert("rotation_euler", frame=f)
def grate_grab(f):
    """world point of the grab spot on the grate's west frame bar (local x = -0.58 from the hinge)"""
    fs(f); return GRATE.matrix_world @ Vector((-0.575, 0.06, 0.0125))
def key_ring(f, pos, tilt=(0.0, 0.0)):
    RING.location = Vector(pos); RING.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), 0)
    RING.keyframe_insert("location", frame=f); RING.keyframe_insert("rotation_euler", frame=f)

# ================================================================== B1/B5/B6: the trapped pose (facing +x; left leg down the drain)
TRAP_ROOT = Vector((0.0, -0.084, FZ + 0.22))
def trap_pose(f, lift=0.0, lean=30.0, look=-25.0, hands="floor", phase=0.0, arms_up=0.0, leg_depth=0.40, twist=0.0):
    """kneeling on the right knee beside the drain, the left leg sucked into the pipe; lift raises the hips (pulls)"""
    pos = TRAP_ROOT + Vector((0.02 * math.sin(phase * 1.7), 0, lift))
    key_body(HB, f, pos, yaw=90, flex=lean * 0.35, spine=(lean * 0.65, twist, 0), head=(look, 0))
    Rw = RW(90, lean * 0.35)
    # left leg: ankle deep in the pipe, toes down
    key_foot_world(HB, "L", f, (0.03, 0.0, FZ - leg_depth + lift * 0.3), yaw=90, pitch=55, pole=(0.5, 0.05, FZ + 0.05))
    # right leg: knee on the floor in front-right, the shin back along the floor, toes tucked
    key_foot_world(HB, "R", f, (-0.30, -0.20, FZ + 0.07), yaw=90, pitch=-60, pole=(0.45, -0.25, FZ + 0.05))
    if arms_up > 0.0:
        return Rw
    if hands == "floor":
        for s, sg in (("L", 1), ("R", -1)):
            ph = phase + (0 if s == "L" else math.pi)
            reach = 0.30 + 0.07 * math.sin(ph)
            P = Vector((0.18 + reach * 0.6, sg * 0.24 + 0.03 * math.cos(ph), FZ))
            palm_on(HB, s, f, P, (1, sg * 0.25, 0), pose="relaxed", pole=P + Vector((-0.3, sg * 0.5, 0.4)))
    return Rw
def trap_arms_up(f, u=1.0, pose="open_alarm", wave=0.0):
    """both arms up toward the surface in a V (the adults grab the forearms)"""
    for s, sg in (("L", 1), ("R", -1)):
        sh = shoulder(BOY, s, f)
        tgt = sh + Vector((0.10, sg * (0.20 + 0.03 * wave), 0.42 * u + 0.05))
        d = (tgt - sh).normalized(); n = Vector((1, 0, 0)) if s == "L" else Vector((1, 0, 0))
        hand_world(HB, s, f, tgt, d, Vector((-0.2, -sg, 0)).normalized(), pose=pose, pole=sh + Vector((-0.5, sg * 0.4, -0.2)))

# ================================================================== the boy in the ring (facing +x)
def ring_center(f): return RING_PATH(f)
RING_PTS = [(150, (-2.7, 0.30)), (262, (-1.25, 0.22)), (330, (-0.95, 0.18)), (470, (-0.72, 0.12)), (590, (-0.62, 0.10))]
_rx = pchip([(f, p[0]) for f, p in RING_PTS]); _ry = pchip([(f, p[1]) for f, p in RING_PTS])
def RING_PATH(f): return Vector((_rx(f), _ry(f), WZ + 0.015 + 0.012 * math.sin(f / 23.0)))
def ring_pose(f, lean=6.0, look=0.0, kick=0.0, hands="ring", laugh=0.0, head_yaw=0.0, dz=0.0):
    c = ring_center(f)
    pos = Vector((c.x - 0.02, c.y, WZ - 0.33 + dz + 0.012 * math.sin(f / 23.0)))
    key_body(HB, f, pos, yaw=90, flex=lean * 0.4, spine=(lean * 0.6, 0, 0), head=(look, head_yaw))
    Rw = RW(90, lean * 0.4)
    for s, sg in (("L", 1), ("R", -1)):
        k = math.sin(f / 9.0 + (0 if s == "L" else math.pi)) * kick
        key_foot_body(HB, s, f, pos, Rw, off=(sg * 0.02, -0.10 + 0.08 * k, 0.10 + 0.06 * k), pitch=-35, knee=(0, -0.6, 0.2))
    if hands == "ring":
        for s, sg in (("L", 1), ("R", -1)):
            fwd = Vector((1, 0, 0)); lat = Vector((0, sg, 0))
            P = Vector((c.x, c.y, WZ + 0.015 + 0.093)) + fwd * 0.30 + lat * 0.20
            palm_on(HB, s, f, P, (fwd + lat * 0.3).normalized(), pose="relaxed", pole=P + Vector((-0.35, sg * 0.45, -0.1)))
    return pos, Rw

# ================================================================== the goggles: worn on the forehead, then free
def strap_fit(GW):
    """the worn strap: a flat band round the head at the goggles' height, from the outer edge of one eyecup round the
    back of the head to the other. Points are ray-cast inward onto the hair/scalp (outermost hit) + 3 mm. Built at the
    calibration frame in world space and carried by the head bone (Child Of)."""
    fs(CAL2)
    meshes = [c for c in BOY.children if c.type == 'MESH' and (c.name.endswith(".body") or "short" in c.name.lower())]
    bvhs = [world_bvh(m) for m in meshes]
    C = GW.translation; X = GW.col[0].to_3d().normalized(); Yb = GW.col[1].to_3d().normalized()   # X lateral, Y backward
    e, fw, up = face_axes(BOY, CAL2)
    centre = C - fw * 0.095
    pts = []
    for i in range(0, 41):
        t = math.radians(-150 + 300 * i / 40.0)          # 0 = straight back
        d = (Yb * math.cos(t) + X * math.sin(t)).normalized()
        o = centre + d * 0.30
        best = None
        for b in bvhs:
            hit = b.ray_cast(o, -d, 0.35)
            if hit[0] is not None and (best is None or (hit[0] - centre).length > (best - centre).length): best = hit[0]
        if best is not None: pts.append(best + d * 0.003)
    # join the ends to the outer edges of the eyecups
    pts = [C + X * 0.058] + pts[::-1] + [C - X * 0.058] if (pts[0] - (C - X)).length < (pts[0] - (C + X)).length else [C - X * 0.058] + pts + [C + X * 0.058]
    cu = bpy.data.curves.new("StrapWorn", 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for k, p_ in enumerate(pts): sp.points[k].co = (*p_, 1)
    cu.bevel_depth = 0.006; cu.bevel_resolution = 1
    ob = bpy.data.objects.new("GoggleStrapWorn", cu); bpy.data.collections["PROPS"].objects.link(ob)
    ob.scale = (1, 1, 1)
    bpy.context.view_layer.update()
    # flatten the round tube into a band (scale across the band normal ~ radial) is fiddly; a 6 mm round cord reads as a strap
    ob.data.materials.append(bpy.data.materials["M_Strap"])
    c = ob.constraints.new('CHILD_OF'); c.target = BOY; c.subtarget = "head"; c.inverse_matrix = Matrix.Identity(4)
    fs(CAL2); Hm = W(BOY, "head")
    ob.rotation_mode = 'QUATERNION'; key_basis(ob, 1, Hm.inverted())
    log("STRAP points", len(pts))
    return ob
GOG.rotation_mode = 'QUATERNION'
def gog_head_rel():
    """the goggles' frame relative to the head bone: on the forehead above the brows, tilted back 25 deg"""
    e, fw, up = face_axes(BOY, CAL2)
    lat = fw.cross(up).normalized()
    Hm = W(BOY, "head")
    pos = e + up * 0.072 + fw * 0.010
    X = -lat; Y = -fw; Z = X.cross(Y)
    R = Matrix((X, Y, Z)).transposed() @ Matrix.Rotation(math.radians(-28), 3, 'X')
    M = R.to_4x4(); M.translation = pos
    return Hm.inverted() @ M

# ================================================================== the camera rig
CAM = O["CAM_Film"]; cam_d = CAM.data
CAM.rotation_mode = 'QUATERNION'
if "FlashCard" in O: bpy.data.objects.remove(O["FlashCard"], do_unlink=True)

# ================================================================== ACTING (in time order)
CAL2 = -300
# ---- calibration frame for the goggles (the boy in his ring pose)
key_body(HB, CAL2, Vector((0, 0, HB.root_head.z)), yaw=0)
GREL = gog_head_rel()
# visibility: adults hidden until their beats
for rig, f_on, f_off in ((DAD, 1196, None), (GUARD, 1204, 2000), (MEDIC, 2000, 2345), (MOM, 2477, None)):
    rig_vis(rig, 1, False); rig_vis(rig, f_on, True)
    if f_off: rig_vis(rig, f_off, False)
# park the hidden rigs far away
PARK = {"Dad": (1195, (30, 30, 1.0)), "Guard": (1203, (32, 30, 0.82)), "Medic": (1999, (34, 30, 0.89)), "Mom": (2477, (36, 30, 0.82))}
for H_ in (HD, HG, HM, HMo):
    fp, p = PARK[H_.r.o.name]
    H_.key_root(1, Vector(p), yaw=0); H_.key_root(fp, Vector(p), yaw=0)

# ---------------------------------------------------------------- B1: OPEN - the leg yanked into the drain, then the rewind
b0, b1 = BEAT["B1"]
for f in range(b0, 96, 6):
    u = min(1.0, (f - b0) / 14.0)
    trap_pose(f, lift=0.05 * (1 - u) + 0.03 * math.sin(f / 5.0), lean=28 + 6 * math.sin(f / 7.0), look=-30 + 8 * math.sin(f / 9.0),
              phase=f / 6.0, leg_depth=0.18 + 0.22 * smoothstep(u))
    key_face(BOY, f, jaw=0.65 + 0.15 * math.sin(f / 6.0), brow=1.0)
# the rewind: everything runs backward (hips float up, the leg slides out, the body rises toward the surface)
for f, u in ((100, 0.0), (108, 0.25), (116, 0.55), (124, 0.85), (130, 1.0)):
    pos = TRAP_ROOT + Vector((0, 0, 0.9 * u))
    key_body(HB, f, pos, yaw=90, flex=10 * (1 - u), spine=(18 * (1 - u), 0, 0), head=(-20 * (1 - u), 0))
    key_foot_world(HB, "L", f, (0.03, 0.0, FZ - 0.40 + 1.0 * u), yaw=90, pitch=55 * (1 - u), pole=(0.5, 0.05, FZ + 0.05 + 0.9 * u))
    key_foot_world(HB, "R", f, (-0.30, -0.20, FZ + 0.07 + 0.8 * u), yaw=90, pitch=-60 * (1 - u), pole=(0.45, -0.25, FZ + 0.05 + 0.8 * u))
    key_face(BOY, f, jaw=0.6 * (1 - u), brow=1.0 - u)
for f in (100, 130):
    for s, sg in (("L", 1), ("R", -1)):
        fs(f); sh = Wh(BOY, "upperarm01." + s)
        hand_world(HB, s, f, sh + Vector((0.12, sg * 0.18, -0.30)), Vector((0.3, sg * 0.2, -1)), Vector((0, -sg, 0)), pose="relaxed",
                   pole=sh + Vector((-0.4, sg * 0.4, -0.2)))
burst(1, (0.02, 0.0, FZ + 0.02), count=60, spread=0.10, rise=0.7, life=1.5, size=0.014, delay=0.3)
mb = burst(4, mouth(BOY, 4), count=45, spread=0.03, rise=0.55, life=1.4, size=0.011, delay=0.9,
           ages=[(3, -0.01), (4, 0.0), (96, 1.53), (126, -0.2), (127, -0.2)])
burst(40, mouth(BOY, 40), count=25, spread=0.03, rise=0.6, life=1.0, size=0.010, delay=0.3)
flow_key(1, 1.0); flow_key(96, 1.0); flow_key(118, 0.0)

# ---------------------------------------------------------------- B2: the lazy river, laughing in the ring; the dunk; the goggles
b0, b1 = BEAT["B2"]
TP = 131     # teleport frame (the camera is at the surface looking up)
cut(BOY, 130)
for f in range(TP, 226, 8):
    ring_pose(f, lean=5 + 3 * math.sin(f / 17.0), look=-6 + 4 * math.sin(f / 13.0), kick=1.0, head_yaw=8 * math.sin(f / 21.0))
    key_face(BOY, f, smile=0.85, jaw=0.20 + 0.12 * math.sin(f / 7.0), brow=0.35)
for f in range(TP, 600, 8):
    c = ring_center(f); key_ring(f, c, tilt=(2.0 * math.sin(f / 19.0), 2.5 * math.sin(f / 15.0)))
# the dunk: lean far forward over the ring, the face into the water (f226-262), back up (f262-300)
for f, lean, look, dz in ((232, 30, 10, -0.02), (242, 58, 22, -0.05), (252, 62, 26, -0.06), (262, 55, 18, -0.05), (276, 20, 0, -0.02), (290, 8, -8, 0.0)):
    ring_pose(f, lean=lean, look=look, kick=0.6, hands="ring", dz=dz)
    key_face(BOY, f, smile=0.3 if f < 262 else 0.0, jaw=0.1, brow=0.6 if f >= 262 else 0.2, squint=0.8 if 238 <= f <= 262 else 0.0)
# surprised, looking down at the water for the goggles
for f in range(300, 470, 10):
    ring_pose(f, lean=14 + 4 * math.sin(f / 15.0), look=22, kick=0.8, head_yaw=10 * math.sin(f / 19.0))
    key_face(BOY, f, smile=0.0, jaw=0.25, brow=0.9)
# ---- the goggles: worn (Child Of the head bone) until f258, then free: they slide off, fall in front of the ring, sink
GOG.location = (0, 0, 0); GOG.rotation_quaternion = Quaternion()
c_ = GOG.constraints.new('CHILD_OF'); c_.name = "worn"; c_.target = BOY; c_.subtarget = "head"
c_.inverse_matrix = Matrix.Identity(4)
# with an identity inverse, the basis = GREL places the goggles relative to the head bone (pose space -> world via the rig)
fs(1)
key_basis(GOG, 1, GREL)
# head bone matrix is in armature space; the rig sits at the world origin with identity, so this is exact
GOG_FREE = 258
fs(CAL2); SW = strap_fit(W(BOY, "head") @ GREL)
vis(SW, 1, True); vis(SW, GOG_FREE, False); vis(STRAP, 1, False); vis(STRAP, GOG_FREE, True)
owner_switch(GOG, GOG_FREE, None)
fs(GOG_FREE); G0 = GOG.matrix_world.copy()
p0 = G0.translation.copy()
land = Vector((-0.02, 0.06, FZ + 0.03))
drop = [(GOG_FREE, p0), (270, p0 + Vector((0.20, 0.0, -0.10))), (284, Vector((p0.x + 0.30, p0.y, WZ - 0.05))),
        (330, Vector((p0.x + 0.45, 0.10, WZ - 0.42))), (370, Vector((-0.25, 0.08, WZ - 0.85))), (410, land + Vector((0, 0, 0.06))),
        (420, land), (436, Vector((0.0, 0.06, FZ - 0.08))), (450, Vector((0.01, 0.05, FZ - 0.24)))]
fxp = pchip([(f, p.x) for f, p in drop]); fyp = pchip([(f, p.y) for f, p in drop]); fzp = pchip([(f, p.z) for f, p in drop])
q0 = G0.to_quaternion()
for f in range(GOG_FREE + 2, 452, 2):
    u = (f - GOG_FREE)
    if f < 412:
        q = q0 @ Quaternion((1, 0, 0), math.radians(1.6 * u)) @ Quaternion((0, 0, 1), math.radians(0.9 * u + 20 * math.sin(f / 9.0)))
    else:   # edge-on: width along Y, thickness along X, to slip through a slot (the slats run along Y)
        qe = Quaternion((0, 0, 1), math.radians(90)) @ Quaternion((0, 1, 0), math.radians(90))
        q = qe
    M = q.to_matrix().to_4x4(); M.translation = Vector((fxp(f), fyp(f), fzp(f)))
    key_basis(GOG, f, M)
# smooth the edge-on turn: blend 402 -> 416
for f in range(402, 418, 2):
    u = smoothstep((f - 402) / 14.0)
    qa = q0 @ Quaternion((1, 0, 0), math.radians(1.6 * (f - GOG_FREE))) @ Quaternion((0, 0, 1), math.radians(0.9 * (f - GOG_FREE) + 20 * math.sin(f / 9.0)))
    qb = Quaternion((0, 0, 1), math.radians(90)) @ Quaternion((0, 1, 0), math.radians(90))
    if qa.dot(qb) < 0: qb = -qb
    M = qa.slerp(qb, u).to_matrix().to_4x4(); M.translation = Vector((fxp(f), fyp(f), fzp(f))); key_basis(GOG, f, M)
quat_continuity(GOG)
burst(242, (ring_center(242).x + 0.55, 0.22, WZ + 0.02), count=40, spread=0.12, rise=2.2, gravity=9.0, life=0.55, size=0.010, delay=0.15, spray=True)
burst(284, Vector((p0.x + 0.30, p0.y, WZ + 0.01)), count=30, spread=0.05, rise=1.8, gravity=9.0, life=0.45, size=0.008, delay=0.1, spray=True)
burst(286, Vector((p0.x + 0.30, p0.y, WZ - 0.06)), count=25, spread=0.04, rise=0.5, life=1.0, size=0.007, delay=0.3)
for f0_ in (160, 196):   # paddle splashes
    c = ring_center(f0_)
    burst(f0_, (c.x + 0.35, c.y + 0.32, WZ + 0.02), count=14, spread=0.05, rise=1.6, gravity=9.0, life=0.4, size=0.007, delay=0.1, spray=True)

# ---------------------------------------------------------------- B3: the face in the water, looking down at the grate (f470-590)
for f in range(470, 591, 10):
    ring_pose(f, lean=55, look=28, kick=0.5, dz=-0.06)
    key_face(BOY, f, jaw=0.05, brow=0.7)
burst(500, mouth(BOY, 500), count=8, spread=0.02, rise=0.5, life=0.8, size=0.006, delay=0.5)

# ---------------------------------------------------------------- B4: the dive, the grate lifted (right hand), kick down to the hole
b0, b1 = BEAT["B4"]
DIVE = [(600, (-0.60, 0.10, -0.47), 70, 30, 0.0), (618, (-0.58, 0.10, -0.62), 110, 20, 0.0), (636, (-0.70, 0.08, -0.88), 125, 10, 0.0),
        (656, (-0.86, 0.06, -1.10), 118, 0, 0.0), (676, (-0.92, 0.04, -1.20), 105, -5, 0.0)]
for f, pos, flex, look, _ in DIVE:
    Rw = RW(90, flex)
    key_body(HB, f, pos, yaw=90, flex=flex, spine=(8, 0, 0), head=(look - 10, 0))
    for s, sg in (("L", 1), ("R", -1)):
        k = math.sin(f / 6.0 + (0 if s == "L" else math.pi))
        key_foot_body(HB, s, f, pos, Rw, off=(sg * 0.03, 0.10 * k, 0.05), pitch=-45, knee=(0, 0.6, 0))
    for s, sg in (("L", 1), ("R", -1)):
        hand_body(HB, s, f, Rw, (sg * 0.05, -0.15, 0.40), (0, -0.2, 1), (0, -1, 0), pose="relaxed", pole_loc=(0.2, 0.3, 0.0))
    key_face(BOY, f, jaw=0.0, brow=0.4, squint=0.2)
burst(600, (-0.6, 0.1, WZ - 0.05), count=50, spread=0.15, rise=0.6, life=1.2, size=0.012, delay=0.4)
key_ring(600, ring_center(600)); key_ring(640, ring_center(600) + Vector((0.25, 0.15, 0.0)), tilt=(6, -4))
key_ring(700, ring_center(600) + Vector((0.55, 0.45, 0.0)), tilt=(-3, 2)); key_ring(865, ring_center(600) + Vector((1.6, 0.9, 0.0)))
key_ring(1190, ring_center(600) + Vector((3.2, 1.0, 0.0)))
# the grate lift: hinge rotation (0 -> 180), the right hand rides the west bar until 100 deg, then lets go
key_grate(1, 0); key_grate(684, 0)
LIFT = [(684, 0), (698, 22), (712, 55), (726, 92), (734, 106)]
for f, a in LIFT: key_grate(f, a)
key_grate(748, 165); key_grate(754, 180); key_grate(758, 176); key_grate(762, 180)
set_interp(GRATE, 'LINEAR')
for f in (676, 684, 698, 712, 726, 734):
    pos = Vector((-0.92 + 0.12 * smoothstep((f - 676) / 58.0), 0.04, -1.20 + 0.10 * smoothstep((f - 676) / 58.0)))
    flex = 105 - 25 * smoothstep((f - 676) / 58.0)
    key_body(HB, f, pos, yaw=90, flex=flex, spine=(10, 0, 0), head=(-10, 0))
    Rw = RW(90, flex)
    for s, sg in (("L", 1), ("R", -1)):
        key_foot_body(HB, s, f, pos, Rw, off=(sg * 0.03, 0.05 * math.sin(f / 7.0 + sg), 0.05), pitch=-45, knee=(0, 0.6, 0))
    G = grate_grab(f)
    hand_world(HB, "R", f, G + Vector((0, 0, 0.012)), Vector((1, -0.2, -0.3)), Vector((0, 0, -1)) if f <= 690 else (G - Vector((0.3, 0.06, FZ))).normalized() * -1,
               pose="wrap_grip", pole=G + Vector((-0.3, -0.5, 0.3)))
    palm_on(HB, "L", f, (-0.50, 0.28, FZ), (1, 0.3, 0), pose="relaxed", pole=(-0.7, 0.6, FZ + 0.3))
    key_face(BOY, f, jaw=0.05, brow=-0.3, squint=0.4)
burst(752, (0.62, 0.0, FZ + 0.02), count=60, spread=0.20, rise=0.15, life=1.4, size=0.010, delay=0.15, push=0.6, wobble=0.03)
# kick down beside the hole, prone, head over the opening, peering in (f750-865)
for f in (750, 780, 810, 840, 865):
    u = smoothstep((f - 750) / 115.0)
    pos = Vector((-0.80 + 0.05 * u, -0.02, -1.12 - 0.05 * u))
    flex = 92
    key_body(HB, f, pos, yaw=90, flex=flex, spine=(8, 0, 0), head=(18, 0))
    Rw = RW(90, flex)
    for s, sg in (("L", 1), ("R", -1)):
        k = math.sin(f / 8.0 + (0 if s == "L" else math.pi))
        key_foot_body(HB, s, f, pos, Rw, off=(sg * 0.04, 0.07 * k, 0.08), pitch=-40, knee=(0, 0.6, 0))
    palm_on(HB, "L", f, (-0.36, 0.20, FZ), (1, 0.2, 0), pose="relaxed", pole=(-0.6, 0.55, FZ + 0.35))
    if f < 840:
        palm_on(HB, "R", f, (-0.36, -0.22, FZ), (1, -0.2, 0), pose="relaxed", pole=(-0.6, -0.55, FZ + 0.35))
    else:
        hand_world(HB, "R", f, (-0.06, -0.02, FZ + 0.06), (0.3, 0.0, -1), (0, 1, 0), pose="relaxed", pole=(-0.6, -0.6, FZ + 0.4))
    key_face(BOY, f, jaw=0.05, brow=0.5)

# ---------------------------------------------------------------- B5: reaching in, the push-up, the leg sucked in, the struggle
for f in (880, 910, 940):
    pos = Vector((-0.75, -0.02, -1.17)); Rw = RW(90, 92)
    key_body(HB, f, pos, yaw=90, flex=92, spine=(8, 0, 0), head=(24, 0))
    for s, sg in (("L", 1), ("R", -1)):
        k = math.sin(f / 8.0 + (0 if s == "L" else math.pi))
        key_foot_body(HB, s, f, pos, Rw, off=(sg * 0.04, 0.06 * k, 0.08), pitch=-40, knee=(0, 0.6, 0))
    palm_on(HB, "L", f, (-0.36, 0.20, FZ), (1, 0.2, 0), pose="relaxed", pole=(-0.6, 0.55, FZ + 0.35))
    hand_world(HB, "R", f, (0.0, -0.02, FZ - 0.16 - 0.03 * math.sin(f / 9.0)), (0.2, 0.0, -1), (0, 1, 0), pose="relaxed", pole=(-0.6, -0.6, FZ + 0.4))
    key_face(BOY, f, jaw=0.05, brow=0.6, squint=0.3)
# arm out, both palms on the floor (f955-975), push up and swing the hips forward over the hole (975-1015)
for f in (958, 975):
    pos = Vector((-0.72, -0.02, -1.15)); Rw = RW(90, 88)
    key_body(HB, f, pos, yaw=90, flex=88, spine=(4, 0, 0), head=(5, 0))
    for s, sg in (("L", 1), ("R", -1)):
        key_foot_body(HB, s, f, pos, Rw, off=(sg * 0.04, 0.0, 0.08), pitch=-40, knee=(0, 0.6, 0))
        palm_on(HB, s, f, (-0.30, sg * 0.20, FZ), (1, sg * 0.2, 0), pose="relaxed", pole=(-0.55, sg * 0.6, FZ + 0.35))
    key_face(BOY, f, jaw=0.1, brow=0.2)
PUSH = [(990, (-0.48, -0.05, -1.08), 60), (1004, (-0.22, -0.07, -1.10), 35), (1014, (-0.05, -0.08, -1.12), 22)]
for f, pos, flex in PUSH:
    Rw = RW(90, flex * 0.35)
    key_body(HB, f, Vector(pos), yaw=90, flex=flex * 0.35, spine=(flex * 0.65, 0, 0), head=(-5, 0))
    u = (f - 990) / 24.0
    key_foot_world(HB, "L", f, (-0.05 + 0.08 * u, 0.0 + 0.0 * u, FZ + 0.20 - 0.20 * u), yaw=90, pitch=40, pole=(0.6, 0.05, FZ + 0.2))
    key_foot_world(HB, "R", f, (-0.45 + 0.15 * u, -0.20, FZ + 0.12 - 0.05 * u), yaw=90, pitch=-50, pole=(0.5, -0.25, FZ + 0.1))
    for s, sg in (("L", 1), ("R", -1)):
        palm_on(HB, s, f, (0.30, sg * 0.24, FZ), (1, sg * 0.2, 0), pose="relaxed", pole=(0.0, sg * 0.6, FZ + 0.35))
    key_face(BOY, f, jaw=0.1, brow=0.3)
YANK = 1019
for f in range(YANK, 1190, 6):
    u = smoothstep((f - YANK) / 12.0)
    trap_pose(f, lift=0.04 * math.sin(f / 5.0), lean=30 + 6 * math.sin(f / 7.0), look=-28 + 10 * math.sin(f / 11.0), phase=f / 6.0,
              leg_depth=0.05 + 0.35 * u)
    key_face(BOY, f, jaw=0.55 + 0.2 * math.sin(f / 6.0), brow=1.0)
burst(YANK, (0.02, 0.0, FZ + 0.02), count=70, spread=0.12, rise=0.7, life=1.5, size=0.014, delay=0.3)
for f0_ in (1030, 1080, 1130):
    burst(f0_, mouth(BOY, f0_), count=22, spread=0.03, rise=0.6, life=1.1, size=0.010, delay=0.35)
flow_key(1000, 0.0); flow_key(YANK, 1.4); flow_key(1940, 1.4); flow_key(1952, 0.0)

# ---------------------------------------------------------------- B6: the adults plunge in, grab his forearms, heave; he blacks out
b0, b1 = BEAT["B6"]
DPOS = Vector((0.08, -0.80, 0)); GPOS = Vector((0.08, 0.78, 0))
# Dad south facing +y (yaw 180), the lifeguard north facing -y (yaw 0)
def adult_stand(H, f, base, yaw, lean=20.0, dz=0.0, knee=0.0, look=(10, 0)):
    pos = Vector((base.x, base.y, FZ + H.root_head.z - 0.02 + dz - knee))
    key_body(H, f, pos, yaw=yaw, flex=lean * 0.3, spine=(lean * 0.7, 0, 0), head=look)
    fwd = yaw_dir(yaw); lat = Vector((-fwd.y, fwd.x, 0))
    for s, sg in (("L", 1), ("R", -1)):
        floor_foot(H, s, f, (base.x + lat.x * sg * 0.13 - fwd.x * 0.05, base.y + lat.y * sg * 0.13 - fwd.y * 0.05), yaw)
# plunge: from above the water (feet 0.4 m up) straight down to standing (f1196-1232)
for H_, base, yaw, fz in ((HD, DPOS, 180, 1196), (HG, GPOS, 0, 1204)):
    for f, dz in ((fz, 1.6), (fz + 10, 0.9), (fz + 22, 0.15), (fz + 30, -0.05), (fz + 36, 0.0)):
        adult_stand(H_, f, base, yaw, lean=10, dz=dz, look=(25, 0))
        rig = H_.r.o
        for s, sg in (("L", 1), ("R", -1)):
            fs(f); sh = Wh(rig, "upperarm01." + s); fw = yaw_dir(yaw); lat = Vector((-fw.y, fw.x, 0)) * sg
            hand_world(H_, s, f, sh + lat * 0.15 + Vector((0, 0, 0.25)) + fw * 0.1, Vector((0, 0, 1)), -lat, pose="relaxed", pole=sh + lat * 0.4 - fw * 0.3)
    burst(fz + 8, (base.x, base.y, WZ + 0.02), count=60, spread=0.25, rise=2.4, gravity=9.0, life=0.6, size=0.012, delay=0.1, spray=True)
    burst(fz + 12, (base.x, base.y, WZ - 0.4), count=140, spread=0.30, rise=0.8, life=1.6, size=0.014, delay=0.5)
# the boy raises his arms to them (f1200-1240)
for f in range(1190, 1250, 6):
    trap_pose(f, lift=0.03 * math.sin(f / 5.0), lean=10, look=-35, phase=f / 6.0, arms_up=1.0)
    trap_arms_up(f, u=smoothstep((f - 1190) / 40.0), wave=math.sin(f / 4.0))
    key_face(BOY, f, jaw=0.5, brow=1.0)
# grab (f1250): each adult wraps both hands round one of his forearms; the hands then ride the forearm bone
GRAB = 1250
trap_pose(GRAB, lift=0.0, lean=8, look=-35, arms_up=1.0); trap_arms_up(GRAB, u=1.0)
fs(GRAB)
def forearm_axis(s, f):
    fs(f); return Wh(BOY, "lowerarm01." + s), Wh(BOY, "wrist." + s)
def grip_forearm(H, s_adult, s_boy, u, f):
    """wrap one adult hand round the boy's forearm at fraction u (0 elbow -> 1 wrist); returns the adult wrist frame relative to the boy's lower-arm bone"""
    rig = H.r.o; a, b = forearm_axis(s_boy, f); P = a.lerp(b, u)
    ax = (b - a).normalized()
    fs(f); sh = Wh(rig, "upperarm01." + s_adult)
    appr = (P - sh); appr = (appr - ax * appr.dot(ax)).normalized()
    # a temporary proxy cylinder along the forearm for grip_object
    bpy.ops.mesh.primitive_cylinder_add(radius=0.032, depth=0.24, location=P, vertices=16)
    px = bpy.context.active_object; px.rotation_mode = 'QUATERNION'; px.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(ax)
    bpy.context.view_layer.update()
    rep = grip_object(rig, s_adult, f, px, P - appr * 0.032, appr)
    bpy.data.objects.remove(px, do_unlink=True)
    fs(f)
    rel = W(BOY, "lowerarm01." + s_boy).inverted() @ W(rig, "wrist." + s_adult)
    log("GRIP", rig.name, s_adult, "on boy", s_boy, rep)
    return rel
for H_, base, yaw in ((HD, DPOS, 180), (HG, GPOS, 0)):
    adult_stand(H_, GRAB, base, yaw, lean=28, look=(30, 0))
REL = {}
# Dad (south, -y) holds the boy's right forearm (-y side); the lifeguard holds his left
REL[("Dad", "R")] = grip_forearm(HD, "R", "R", 0.75, GRAB); REL[("Dad", "L")] = grip_forearm(HD, "L", "R", 0.30, GRAB)
REL[("Guard", "L")] = grip_forearm(HG, "L", "L", 0.75, GRAB); REL[("Guard", "R")] = grip_forearm(HG, "R", "L", 0.30, GRAB)
# heaves: hips up 0.10-0.14 and back (suction wins); the adults lean back and straighten their knees
HEAVE = []
for k, (fa, fb) in enumerate(((1265, 1300), (1320, 1355), (1375, 1410), (1430, 1465), (1490, 1525), (1550, 1585))):
    HEAVE += [(fa, 0.0), ((fa + fb) // 2, 0.12 - 0.01 * k), (fb, 0.02)]
heave = pchip([(GRAB, 0.0)] + HEAVE + [(1640, 0.0)])
KO0, KO1 = 1545, 1620           # eyes close slowly, arms go limp
def boy_arms_follow(f):
    """the boy's hands keep the V-up pose; after the black-out they hang from the adults' grips (same targets)"""
    trap_arms_up(f, u=1.0, pose="relaxed" if f > KO0 else "open_alarm", wave=0.3 * math.sin(f / 5.0) * (0 if f > KO0 else 1))
def adults_follow(f, lean_extra=0.0):
    for H_, base, yaw, nm in ((HD, DPOS, 180, "Dad"), (HG, GPOS, 0, "Guard")):
        h = heave(f)
        adult_stand(H_, f, base, yaw, lean=28 - 60 * h + lean_extra, knee=0.10 - 0.6 * h, look=(30 - 80 * h, 0))
        rig = H_.r.o
        for s in "LR":
            boy_s = "R" if nm == "Dad" else "L"
            fs(f); M = W(BOY, "lowerarm01." + boy_s) @ REL[(nm, s)]
            CTRL[nm].key_world("IK_hand." + s, f, M @ rig.data.bones["wrist." + s].matrix_local.inverted() @ rig.data.bones["IK_hand." + s].matrix_local)
for f in range(GRAB, 1641, 4):
    h = heave(f); ko = smoothstep((f - KO0) / (KO1 - KO0))
    trap_pose(f, lift=h, lean=8 - 4 * ko, look=-35 + 45 * ko, arms_up=1.0, twist=0)
    boy_arms_follow(f)
    adults_follow(f)
    if f < KO0: key_face(BOY, f, jaw=0.55 - 0.3 * ko, brow=1.0)
    else: key_face(BOY, f, jaw=0.15, brow=0.2 * (1 - ko))
    key_face(DAD, f, jaw=0.45 + 0.25 * h * 6, brow=-0.7, squint=0.6)
    key_face(GUARD, f, jaw=0.25 + 0.3 * h * 6, brow=-0.6, squint=0.5)
eyes_closed(BOY, KO0, 2475, ramp=70)
for f0_ in (1290, 1370, 1450, 1525):
    burst(f0_, mouth(BOY, f0_), count=18 if f0_ < 1500 else 6, spread=0.03, rise=0.5, life=1.2, size=0.010 if f0_ < 1500 else 0.006, delay=0.4)

# ---------------------------------------------------------------- B7: the clock (9 minutes), the final heave, the leg comes free, up through the surface
b0, b1 = BEAT["B7"]
HOUR, MINUTE, SECOND = O["ClockHour"], O["ClockMinute"], O["ClockSecond"]
for hnd, a0, a1 in ((MINUTE, -50 * 6, -59 * 6), (HOUR, -(2 + 50 / 60) * 30, -(2 + 59 / 60) * 30), (SECOND, 0, -9 * 360)):
    hnd.rotation_euler = (0, math.radians(a0), 0); hnd.keyframe_insert("rotation_euler", frame=1700)
    hnd.rotation_euler = (0, math.radians(a1), 0); hnd.keyframe_insert("rotation_euler", frame=1800)
    set_interp(hnd, 'LINEAR')
FREE = 1915
for f in range(1641, FREE + 1, 4):
    h = 0.06 * math.sin((f - 1641) / 18.0) ** 2 if f < 1880 else 0.14 * smoothstep((f - 1880) / 35.0)
    trap_pose(f, lift=h, lean=4, look=10, arms_up=1.0)
    boy_arms_follow(f)
    heave_v = h
    for H_, base, yaw, nm in ((HD, DPOS, 180, "Dad"), (HG, GPOS, 0, "Guard")):
        adult_stand(H_, f, base, yaw, lean=28 - 60 * heave_v, knee=0.10 - 0.6 * heave_v, look=(30 - 80 * heave_v, 0))
        rig = H_.r.o
        for s in "LR":
            boy_s = "R" if nm == "Dad" else "L"
            fs(f); M = W(BOY, "lowerarm01." + boy_s) @ REL[(nm, s)]
            CTRL[nm].key_world("IK_hand." + s, f, M @ rig.data.bones["wrist." + s].matrix_local.inverted() @ rig.data.bones["IK_hand." + s].matrix_local)
    key_face(BOY, f, jaw=0.15, brow=0.0)
    key_face(DAD, f, jaw=0.6, brow=-0.8, squint=0.7)
    key_face(GUARD, f, jaw=0.45, brow=-0.7, squint=0.6)
# freed: the hips shoot up, the leg slides out, he is hauled up until his head and shoulders break the surface (f1915-1975)
LIFT2 = [(FREE, 0.14), (1925, 0.35), (1940, 0.62), (1955, 0.78), (1975, 0.82), (1999, 0.84)]
lf2 = pchip(LIFT2)
for f in range(FREE, 2000, 3):
    h = lf2(f)
    pos = TRAP_ROOT + Vector((0.02, 0.0, h))
    key_body(HB, f, pos, yaw=90, flex=2, spine=(4, 0, 0), head=(18, 8))
    Rw = RW(90, 2)
    for s, sg in (("L", 1), ("R", -1)):
        key_foot_body(HB, s, f, pos, Rw, off=(sg * 0.02, 0.02, 0.02 + 0.05 * (s == "R")), pitch=-30, knee=(0, -0.6, 0.1))
    boy_arms_follow(f)
    for H_, base, yaw, nm in ((HD, DPOS, 180, "Dad"), (HG, GPOS, 0, "Guard")):
        u = smoothstep((f - FREE) / 60.0)
        adult_stand(H_, f, base, yaw, lean=10 - 18 * u, knee=0.0, look=(10 - 10 * u, 0))
        rig = H_.r.o
        for s in "LR":
            boy_s = "R" if nm == "Dad" else "L"
            fs(f); M = W(BOY, "lowerarm01." + boy_s) @ REL[(nm, s)]
            CTRL[nm].key_world("IK_hand." + s, f, M @ rig.data.bones["wrist." + s].matrix_local.inverted() @ rig.data.bones["IK_hand." + s].matrix_local)
    key_face(DAD, f, jaw=0.55, brow=0.6)
    key_face(GUARD, f, jaw=0.35, brow=0.6)
burst(FREE, (0.02, 0.0, FZ + 0.03), count=90, spread=0.14, rise=0.9, life=1.3, size=0.016, delay=0.25)
burst(1948, (0.05, -0.05, WZ + 0.02), count=70, spread=0.30, rise=2.0, gravity=9.0, life=0.6, size=0.012, delay=0.2, spray=True)

# ---------------------------------------------------------------- B8: the stretcher rush to the ambulance (boy teleported at 2000, the camera looks away)
b0, b1 = BEAT["B8"]
TP2 = 2000
SH = sc["STR_H"]; SL = sc["STR_L"]
REAR_Y = sc["AMB_REAR_Y"]
SPTS = [(TP2, (1.8, -3.1)), (2080, (3.6, -4.4)), (2160, (6.2, -6.2)), (2230, (8.0, -7.9)), (2250, (8.35, -8.35)), (2340, (8.45, -8.55))]
spx = pchip([(f, p[0]) for f, p in SPTS]); spy = pchip([(f, p[1]) for f, p in SPTS])
def str_xy(f): return Vector((spx(f), spy(f), 0.0))
def str_head(f):
    d = str_xy(min(f + 4, 2340)) - str_xy(max(f - 4, TP2))
    if d.length < 1e-3: d = Vector((0.1, -1, 0))
    return math.degrees(math.atan2(d.y, d.x))
def str_M(f):
    return Matrix.Translation(str_xy(f)) @ Matrix.Rotation(math.radians(str_head(f)), 4, 'Z')
STR.rotation_mode = 'XYZ'
vis(STR, 1, False); vis(STR, TP2, True)
for f in range(TP2, 2341, 2):
    p = str_xy(f); STR.location = p; STR.rotation_euler = (0, 0, math.radians(str_head(f)))
    STR.keyframe_insert("location", frame=f); STR.keyframe_insert("rotation_euler", frame=f)
STR.location = str_xy(TP2); STR.keyframe_insert("location", frame=TP2 - 1)
# the boy lies on his back, head at the push-bar end (local -x), feet forward (+x), arms by his sides
BOY_LIE_Z = SH + 0.10
def boy_lie(f):
    Ms = str_M(f); hd_ = str_head(f)
    # supine: flex -90 (face up); his head points along -x local, so yaw such that the body axis (head) = local -x
    yaw = hd_ + 90
    loc = Ms @ Vector((0.18, 0.0, BOY_LIE_Z))
    key_body(HB, f, loc, yaw=yaw, flex=-90, spine=(0, 0, 0), head=(-8, 10))
    Rw = RW(yaw, -90)
    for s, sg in (("L", 1), ("R", -1)):
        key_foot_body(HB, s, f, loc, Rw, off=(sg * 0.01, 0, 0), pitch=-15, knee=(0, -0.6, 0.0))
        sh = shoulder(BOY, s, f)
        fwd_local = Ms.to_3x3() @ Vector((1, 0, 0)); lat = Ms.to_3x3() @ Vector((0, 1, 0))
        side_ = (sh - loc); side_ = lat * (1 if side_.dot(lat) > 0 else -1)
        P = sh + fwd_local * 0.38 + side_ * 0.06; P.z = SH + 0.06
        palm_on(HB, s, f, P, fwd_local, pose="relaxed", pole=sh + side_ * 0.4)
for f in range(TP2, 2341, 4): boy_lie(f)
cut(BOY, TP2 - 1); cut(BOY, 2340)
key_face(BOY, TP2, jaw=0.08, brow=0.0); key_face(BOY, 2340, jaw=0.08, brow=0.0)
# the medic walks behind the push bar, both hands on it
def bar_pt(f, side):
    return str_M(f) @ Vector((-SL / 2 - 0.08, side * 0.17, SH + 0.12))
mpath = lambda f: str_M(f) @ Vector((-SL / 2 - 0.60, 0, 0))
HM.walk(mpath, lambda f: str_head(f) + 90 if True else 0, TP2, 2240, stride=1.0, lift=0.09, lean=12)
for f in range(2240, 2341, 10): stand(HM, CM, f, mpath(f), str_head(f) + 90, flex=8)
for f in range(TP2, 2341, 2):
    fwd = str_M(f).to_3x3() @ Vector((1, 0, 0))
    for s, sg in (("L", 1), ("R", -1)):
        lat = str_M(f).to_3x3() @ Vector((0, 1, 0))
        P = bar_pt(f, sg)
        palm_on(HM, s, f, P + Vector((0, 0, 0.02)), fwd * 0.5 + Vector((0, 0, -0.2)), normal=(0, 0, -1), pose="wrap_grip",
                pole=P - fwd * 0.4 + lat * sg * 0.35 - Vector((0, 0, 0.3)), skin=0.020)
key_face(MEDIC, TP2, brow=-0.4, jaw=0.1); key_face(MEDIC, 2340, brow=-0.4, jaw=0.1)
# Dad runs alongside (no contact), on the stretcher's left, looking at his son
dpath = lambda f: str_M(f) @ Vector((0.35, -0.85, 0))
HD.walk(dpath, lambda f: str_head(f) + 90, TP2, 2240, stride=1.0, lift=0.10, lean=10)
walk_arms(CD, dpath, TP2, 2240, stride=1.0, amp=0.16)
for f in range(2240, 2341, 10):
    stand(HD, CD, f, dpath(f), str_head(f) + 90, flex=6)
    hang_hand(CD, "L", f, swing=0.05); hang_hand(CD, "R", f, swing=0.05)
for f in range(TP2, 2341, 20):
    look_at(CD, f, eyes_mid(BOY, f), limit=(70, 45))
    key_face(DAD, f, jaw=0.4, brow=0.9)
cut(DAD, TP2 - 1); cut(DAD, 2340)
# the ambulance lights flash (red/blue alternate, 4 Hz)
M_LR = bpy.data.materials["M_LightRed"].node_tree.nodes["Principled BSDF"]; M_LB = bpy.data.materials["M_LightBlue"].node_tree.nodes["Principled BSDF"]
LR, LB = O["FlashRed"], O["FlashBlue"]
for f in range(1, 2345, 8):
    on = (f // 8) % 2 == 0
    M_LR.inputs["Emission Strength"].default_value = 25.0 if on else 1.0; M_LR.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    M_LB.inputs["Emission Strength"].default_value = 1.0 if on else 25.0; M_LB.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    LR.data.energy = 300.0 if on else 0.0; LR.data.keyframe_insert("energy", frame=f)
    LB.data.energy = 0.0 if on else 300.0; LB.data.keyframe_insert("energy", frame=f)
for idb in (bpy.data.materials["M_LightRed"].node_tree, bpy.data.materials["M_LightBlue"].node_tree, LR.data, LB.data):
    set_interp(idb, 'CONSTANT')

# ---------------------------------------------------------------- B9: the hospital - 11 days of sky, then the family walks out
b0, b1 = BEAT["B9"]
TL0, TL1 = 2345, 2468
SUN = O["Sun"]; SUN.rotation_mode = 'XYZ'
WBG = sc.world.node_tree.nodes["SkyBG"]
WIN = bpy.data.materials["M_HospWindow"].node_tree.nodes["Principled BSDF"]
def sky_key(f, day, sun_z):
    WBG.inputs["Strength"].default_value = 0.10 + 0.90 * day; WBG.inputs["Strength"].keyframe_insert("default_value", frame=f)
    SUN.data.energy = 0.05 + 4.15 * day; SUN.data.keyframe_insert("energy", frame=f)
    SUN.rotation_euler = (math.radians(42 + 30 * (1 - day)), 0, math.radians(sun_z)); SUN.keyframe_insert("rotation_euler", frame=f)
    WIN.inputs["Emission Strength"].default_value = 3.0 * (1 - day); WIN.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
sky_key(1, 1.0, -35); sky_key(TL0 - 1, 1.0, -35)
for i in range(0, 89):
    f = TL0 + round(i * (TL1 - TL0) / 88.0)
    ph = i / 88.0 * 11.0
    day = 0.5 + 0.5 * math.cos(2 * math.pi * ph)
    sky_key(f, day, -35 + 360 * ph)
sky_key(TL1 + 1, 1.0, 20); sky_key(END, 1.0, 20)
for idb in (sc.world.node_tree, SUN.data, SUN, bpy.data.materials["M_HospWindow"].node_tree):
    set_interp(idb, 'LINEAR')
# the doors slide open (f2470-2496)
for nm, sg in (("DoorL", -1), ("DoorR", 1)):
    d = O[nm]; d.keyframe_insert("location", frame=2470); x0 = d.location.x
    d.location.x = x0 + sg * 1.9; d.keyframe_insert("location", frame=2496)
# the family walks out toward the camera (-y): Mom (left of the boy as we see them = +x? -> she is on screen left), boy, Dad
WALK0, WALK1 = 2478, END
def fam_path(dx, y0=7.2, y1=3.3):
    return lambda f: Vector((HX + dx, y0 + (y1 - y0) * smoothstep((f - WALK0) / (WALK1 - WALK0 + 40)) , 0))
bpath, mpath2, dpath2 = fam_path(0.0), fam_path(-0.62), fam_path(0.66, y0=7.35)
for H_, C_, pth, rig in ((HB, CB, bpath, BOY), (HMo, CMo, mpath2, MOM), (HD, CD, dpath2, DAD)):
    H_.walk(pth, lambda f: 0.0, WALK0, WALK1, stride=0.55 if rig is BOY else 0.65, lift=0.06, lean=4)
    walk_arms(C_, pth, WALK0, WALK1, stride=0.55 if rig is BOY else 0.65, amp=0.10)
    cut(rig, WALK0 - 1)
for f in range(WALK0, END + 1, 15):
    key_face(BOY, f, smile=0.9, jaw=0.12, brow=0.4)
    key_face(MOM, f, smile=0.8, jaw=0.08, brow=0.3)
    key_face(DAD, f, smile=0.75, jaw=0.05, brow=0.3)
for f in range(WALK0, END + 1, 20):
    look_at(CMo, f, eyes_mid(BOY, f), limit=(60, 30), blend=0.7)
    look_at(CD, f, eyes_mid(BOY, f), limit=(60, 30), blend=0.6)
look_at(CB, 2560, Vector((HX, -5, 6.0)), limit=(40, 35)); look_at(CB, END, Vector((HX + 0.5, -4, 4.0)), limit=(40, 35))
blinks(BOY, [2508, 2570]); blinks(MOM, [2490, 2556]); blinks(DAD, [2300, 2520, 2588]); blinks(GUARD, [1330, 1470]); blinks(MEDIC, [2060, 2200])
cut(MOM, WALK0 - 1)
for rig in (BOY, DAD, GUARD, MEDIC, MOM): quat_continuity(rig)
for nm, (fp, p) in PARK.items(): cut(O[nm], fp)
log("acting done")
exec(open(HERE + "/02c_camera.py").read())
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(LOG, open(OUT + ".log.json", "w"), indent=0)
print("ANIM_OK", OUT)
