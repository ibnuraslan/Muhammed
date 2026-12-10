"""InsuranceLegs v002 stage B: staging, acting, props and effects (keyed per beat), then 02c_camera.py (the ONE camera).
blender -b A.blend --python 02_animate.py -- <out.blend> [vo.mp3]
Blocked at 2.4 words/s from 0.3 s (beats.json); every beat is keyed inside its own frame block so it can be retimed per beat.
Characters relocate only inside a light that fills the frame (red OR lamp, headlight, bulb, dream sun)."""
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
random.seed(14)
END = 2855
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print("LOG", s)
O = bpy.data.objects
RK, DR, AG = O["Rick"], O["Doc"], O["Agent"]
for o in O:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF' and o.type == 'MESH' and o.parent in (RK, DR, AG): m.show_viewport = False
RX = 14.0
OX, OY = 32.0, 70.0
def T(x, y, z=0.0): return Vector((x - 17.0, y + 70.0, z))     # old town coordinates -> world
B = dict(B1=1, B1b=270, B2=519, B3=819, B4=994, B4b=1215, B5=1444, B5b=1700, B6=1969, B7=2269, B8=2494, END=END)
# relocation flashes (camera inside a light): (frame of the jump, what)
# hidden relocations (the camera is elsewhere, no cut): Rick gurney->bike 476, Doc ER->scan 600, Rick bike->garage 830, Rick garage->office 2003
JUMP_RIDE, JUMP_DOC, JUMP_GAR, JUMP_DREAM = 476, 600, 830, 1980

# ================================================================== rigs
CTRL = {}
for r in (RK, DR, AG):
    CTRL[r.name] = make_human_ctrl(r)
    add_hand_limits(r)
    for pb in r.pose.bones: pb.rotation_mode = 'QUATERNION'
    for s in "LR":
        lo = r.pose.bones["lowerarm01." + s]; lo.use_ik_limit_x = True; lo.ik_min_x = math.radians(-40); lo.ik_max_x = math.radians(145)
CR, CD, CA = CTRL["Rick"], CTRL["Doc"], CTRL["Agent"]
HR, HD, HA = Human(CR), Human(CD), Human(CA)
HUM = {"Rick": HR, "Doc": HD, "Agent": HA}
exec(open(HERE + "/lib_story.py").read())
# v002: record the hidden relocations. Blender gives a new key the interpolation of the key before it, so once cut()
# made a relocation key CONSTANT every later key of that rig came out CONSTANT too (Rick and Dr. Hale animated in
# steps from their first relocation on; on the bike Rick slid up to 35 cm against the linearly moving bike between
# keys). The keys are normalised to BEZIER at the end, except the recorded relocation keys.
CUTS = []
_cut0 = cut
def cut(rig, f):
    CUTS.append((rig.name, int(round(f)))); _cut0(rig, f)
for r in (RK, DR, AG): head_signs(r)     # solved once on the standing rest pose
# face/lid nudge directions are cached per rig: solve them all NOW on the standing rest pose (Rick's were first solved
# while lying on the gurney, which mirrored his lids: his 'blinks' widened the eyes)
CALF = -300
for r in (RK, DR, AG):
    fs(CALF)
    key_face(r, CALF, smile=0.5, jaw=0.5, brow=0.5, squint=0.5); key_face(r, CALF, smile=-0.5, jaw=0.0, brow=-0.5, squint=0.0)
    for s_ in "LR": nudge_q(r, "orbicularis03." + s_, Vector((0, 0, -1)), 26)
    clear_keys_at(r, CALF)

# ---- calibrated wrap grips (from EscapeArtist v011, director-approved)
exec(open(HERE + "/barwrap.py").read())          # v002: grips fitted to the bar radius (finger scan)
# v002: a flatter resting hand for desk and lap contacts (the "relaxed" curl dropped the fingertips 1-6 cm below the palm)
POSES["desk_rest"] = dict(curl={2: (6, 9, 5), 3: (7, 10, 5), 4: (8, 11, 6), 5: (10, 12, 6)}, spread=2.0, thumb=("beside_index", 0.012))
def wrap_axis_rel(rig, s, grip_local, axis_local=Vector((1, 0, 0)), fwd_local=None, h=0.022):
    Ww = calib(rig, s, "wrap_grip")
    wr, d, n, a = hand_frame_world(rig, s)
    pc = wr.lerp(Wh(rig, "finger3-1." + s), 0.85) + n * h
    A = a.normalized(); D = (d - A * d.dot(A)).normalized()
    al = Vector(axis_local).normalized()
    fl = Vector(fwd_local).normalized() if fwd_local is not None else (Vector((0, 1, 0)) if abs(al.y) < 0.9 else Vector((1, 0, 0)))
    fl = (fl - al * fl.dot(al)).normalized()
    Lp = Matrix((al, fl, al.cross(fl))).transposed()
    Lw = Matrix((A, D, A.cross(D))).transposed()
    R = Lw @ Lp.inverted()
    M = R.to_4x4(); M.translation = pc - R @ Vector(grip_local)
    return Ww.inverted() @ M
RBAR = {}
def pose_grip(rig, s_, f, C, axis, n, R, pole=None, L=0.06, avoid=()):
    """a wrap grip FITTED to a cylinder of radius R whose axis passes through C: the bar lies on the palm skin, the fingers
    close onto it (barwrap.py), the fingers pointing along n"""
    pose, h = bar_pose_name(rig, s_, R)
    key = (rig.name, s_, pose)
    if key not in RBAR:
        RBAR[key] = wrap_axis_rel(rig, s_, Vector((0, 0, 0)), axis_local=Vector((0, 0, 1)), fwd_local=Vector((1, 0, 0)), h=h)
        clear_keys_at(rig, CAL)
    X = Vector(n); X = (X - Vector(axis) * X.dot(Vector(axis))).normalized()
    Kw = KM(Vector(C), X, Vector(axis))
    r_ = key_prop_hand(CTRL[rig.name], s_, f, Kw, RBAR[key], pose=pose, pole=pole, search=True, tol_deg=40)
    refit_grip(rig, s_, f, C, axis, R, L, avoid=avoid)  # v002: fingers fitted to the real bar on every keyed frame
    return r_

def rig_vis(rig, f, show):
    for o in [rig] + [c for c in rig.children]:
        vis(o, f, show)

def body_M(H, pos, yaw=0.0, flex=0.0, side=0.0):
    Rw = Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(flex), 3, 'X') @ Matrix.Rotation(math.radians(side), 3, 'Y')
    return Matrix.Translation(Vector(pos)) @ Rw.to_4x4() @ Matrix.Translation(-H.root_head)

def key_rigid(ctrl, f, Mb, feet=True, hands=False):
    """the whole body moved rigidly by Mb (rest -> world): root, IK feet (+ knee poles), optionally IK hands"""
    ctrl.key_world("root", f, Mb @ ctrl.rest("root"))
    for s in "LR":
        if feet:
            ctrl.key_world("IK_foot." + s, f, Mb @ ctrl.rest("IK_foot." + s))
            key_pole(ctrl, s, f, Mb @ ctrl.BN["Pole_knee." + s].head_local, kind="knee")
        if hands:
            ctrl.key_world("IK_hand." + s, f, Mb @ ctrl.rest("IK_hand." + s))

def lin(keys):
    return pchip(keys)

# ================================================================== props
GUR = O["Gurney"]; GTOP = GUR["top"]; MOTO = O["Moto"]; WCH = O["Wheelchair"]; DESK = O["Desk"]; DTOP = DESK["top"]
CHEQUE, FRAUD, STAMP = O["Cheque"], O["Cheque_fraud"], O["Stamp"]
COOLER, STOOL = O["Cooler"], O["Stool_seat"]
# v002 (finger scan): the ink pad hung half off the desk's back edge, right under the agent's resting right hand
# (REST_R), so her wrist sank 11 mm into it. Set it fully on the desk, clear of both hand rests and the stamp.
O["Desk_inkpad"].location = (OX - 0.42, OY + 0.70, DTOP + 0.0075)

# ================================================================== B1: ER run (1..519)
# the gurney runs feet first along -y; Rick lies on it, Dr. Hale pushes the head bar
gy = lin([(1, 0.55), (60, -1.5), (150, -4.2), (240, -6.7), (320, -8.6), (400, -10.3), (450, -11.05), (470, -11.15)])
GUR.location = (0, gy(1), 0)
for f in list(range(1, 471, 2)) + [470]:
    GUR.location = (0, gy(f), 0); GUR.keyframe_insert("location", frame=f)
set_interp(GUR, 'LINEAR')
# doors A: burst open at frame 1 (already swinging), rebound after the doctor passes; doors B: pushed open by the gurney
def door_keys(pv, sgn, keys):
    pv.rotation_mode = 'XYZ'
    for f, deg in keys:
        pv.rotation_euler = (0, 0, math.radians(deg * sgn)); pv.keyframe_insert("rotation_euler", frame=f)
for nm, sgn in (("DoorA_L", 1), ("DoorA_R", -1)):     # the left leaf (x<0) opens toward -y by rotating +z about its hinge
    door_keys(O[nm], sgn, [(1, 48), (8, 92), (14, 98), (95, 96), (110, 40), (122, -14), (134, 8), (146, -3), (160, 0)])
for nm, sgn in (("DoorB_L", 1), ("DoorB_R", -1)):
    door_keys(O[nm], sgn, [(1, 0), (296, 0), (308, 70), (318, 95), (432, 95), (446, 45), (458, -12), (470, 7), (482, -3), (494, 0)])
# the red surgery lamp snaps on at 'amputate'
LAMPM = bpy.data.materials["or_lamp"]; P_ = LAMPM.node_tree.nodes["Principled BSDF"]
for f, e in ((1, 0.0), (452, 0.0), (455, 1.0), (END, 1.0)):
    P_.inputs["Emission Strength"].default_value = e; P_.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
L_ = O["L_ORlamp"].data
for f, e in ((1, 0.0), (452, 0.0), (455, 60.0), (END, 60.0)):
    L_.energy = e; L_.keyframe_insert("energy", frame=f)

# Rick lying (head +y, face up): root follows the gurney
RK_LIE_DY, RK_LIE_DZ = -0.02, GTOP + 0.115
def rick_lie_M(f, breath=0.0):
    return body_M(HR, (0, gy(f) + RK_LIE_DY, RK_LIE_DZ + breath), yaw=0.0, flex=-90.0)
fs(1)
key_rigid(CR, 1, rick_lie_M(1), feet=True); fs(1)
_low = min(p_[1].z for o_ in [c for c in RK.children if c.type == 'MESH' and (c.name.endswith(".body") or "casualsuit05" in c.name)]
           for p_ in eval_points(o_) if abs(p_[1].x) < 0.25)
RK_LIE_DZ += (GTOP + 0.012) - _low
log("rick lie dz", round(RK_LIE_DZ, 3), "low was", round(_low, 3), "gtop", round(GTOP, 3))
def lie_feet(f, Mb, sgn):
    for s_ in "LR":
        a = CR.BN["foot." + s_].head_local
        CR.key_world("IK_foot." + s_, f, Mb @ Matrix.Translation(a) @ Matrix.Rotation(math.radians(55 * sgn), 4, 'X') @ Matrix.Translation(-a) @ CR.rest("IK_foot." + s_))
best_sgn = None
for sg in (1, -1):
    key_rigid(CR, 1, rick_lie_M(1), feet=True); lie_feet(1, rick_lie_M(1), sg); fs(1)
    toe = max(Wt(RK, "toe1-1.L").z if "toe1-1.L" in RK.pose.bones else Wt(RK, "foot.L").z, Wt(RK, "foot.L").z)
    if best_sgn is None or toe < best_sgn[1]: best_sgn = (sg, toe)
log("lying feet pitch sign", best_sgn)
for f in list(range(1, 471, 2)) + [470]:
    Mb = rick_lie_M(f)
    key_rigid(CR, f, Mb, feet=True); lie_feet(f, Mb, best_sgn[0])
    br = math.sin(2 * math.pi * f / 70.0)
    key_spine(CR, f, flex=-2 + 2.5 * br, twist=3 * math.sin(f / 23.0))
# head: rolls in pain, lifts toward his legs at the start
for f, yaw, pitch in ((1, 15, 14), (40, -25, 8), (90, 20, 12), (140, -15, 6), (200, 25, 10), (260, -10, 12), (330, 15, 6), (400, 0, 8), (470, 0, 8)):
    key_head(CR, f, yaw, pitch)
for f, sm, jw, brw, sq in ((1, -0.6, 0.25, -1.0, 0.6), (60, -0.8, 0.1, -1.0, 0.8), (130, -0.5, 0.35, -0.8, 0.5), (220, -0.8, 0.05, -1.0, 0.9),
                           (300, -0.6, 0.3, -1.0, 0.6), (400, -0.7, 0.15, -1.0, 0.7)):
    key_face(RK, f, smile=sm, jaw=jw, brow=brw, squint=sq)
blinks(RK, [70, 190, 300, 420])
# the blanket: sampled over his legs at frame 1 (pose static below the waist), parented to the gurney
fs(1)
def make_blanket(name, body_objs, x0, x1, y0, y1, ztop_min, hang, M_parent, step=0.025, lift=0.03, drop_to=None, edge_axis='x', front="y0", z_from=4.0, sides=True):
    """a draped blanket: grid in world over [x0,x1]x[y0,y1]; each vertex sits `lift` above the highest body/clothes
    surface under it (ray cast down), then the sides hang `hang` m; smoothed; solidified; parented"""
    from mathutils.bvhtree import BVHTree
    trees = [world_bvh(o) for o in body_objs]
    nx = int((x1 - x0) / step) + 1; ny = int((y1 - y0) / step) + 1
    bm = bmesh.new(); grid = {}
    for i in range(nx):
        for j in range(ny):
            x = x0 + (x1 - x0) * i / (nx - 1); y = y0 + (y1 - y0) * j / (ny - 1)
            best = None
            for t in trees:
                h = t.ray_cast(Vector((x, y, z_from)), Vector((0, 0, -1)), 8.0)
                if h[0] is not None and (best is None or h[0].z > best): best = h[0].z
            z = (best + lift) if best is not None and best > ztop_min - 0.5 else None
            grid[i, j] = z
    # fill misses (off the body) with the min, then smooth
    zs = [z for z in grid.values() if z is not None]; zmin = ztop_min

    for k in grid:
        if grid[k] is None: grid[k] = zmin
    for _ in range(16):
        ng = {}
        for (i, j), z in grid.items():
            nb = [grid.get((i + di, j + dj)) for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            nb = [v for v in nb if v is not None]
            ng[i, j] = max(z, 0.5 * z + 0.5 * sum(nb) / len(nb))
        grid = ng
    vs = {}
    for (i, j), z in grid.items():
        vs[i, j] = bm.verts.new((x0 + (x1 - x0) * i / (nx - 1), y0 + (y1 - y0) * j / (ny - 1), z))
    for i in range(nx - 1):
        for j in range(ny - 1):
            bm.faces.new((vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]))
    # hanging skirts on the two long sides (and the foot end)
    def skirt(edge, outward):
        prev = edge
        for k in range(1, 5):
            row = [bm.verts.new(v.co + outward * (0.012 * k) + Vector((0, 0, -hang * k / 4))) for v in edge]
            for a_, b_, c_, d_ in zip(prev, prev[1:], row[1:], row):
                bm.faces.new((a_, b_, c_, d_))
            prev = row
    if sides:
        skirt([vs[0, j] for j in range(ny)], Vector((-1, 0, 0)))
        skirt([vs[nx - 1, j] for j in range(ny)][::-1], Vector((1, 0, 0)))
    if front == "y0": skirt([vs[i, 0] for i in range(nx)][::-1], Vector((0, -1, 0)))
    else: skirt([vs[i, ny - 1] for i in range(nx)], Vector((0, 1, 0)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.data.collections["PROPS"].objects.link(o)
    for p in me.polygons: p.use_smooth = True
    so = o.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.008; so.offset = 0.0
    sd = o.modifiers.new("sd", 'SUBSURF'); sd.levels = 1; sd.render_levels = 2
    tx = bpy.data.textures.new(name + "_folds", 'CLOUDS'); tx.noise_scale = 0.12
    dp = o.modifiers.new("folds", 'DISPLACE'); dp.texture = tx; dp.strength = 0.012; dp.texture_coords = 'GLOBAL'
    o.modifiers.move(2, 0)
    if M_parent is not None:
        me.transform(M_parent.matrix_world.inverted()); o.parent = M_parent; o.matrix_parent_inverse = Matrix.Identity(4)
    return o
legs = [c for c in RK.children if c.type == 'MESH' and (c.name.endswith(".body") or "casualsuit05" in c.name)]
# his boots are hidden while he lies under the blanket (never seen; they tented it into peaks); back on from the ride
for c in RK.children:
    if c.type == 'MESH' and "shoes03" in c.name:
        vis(c, 1, False); vis(c, JUMP_RIDE, True); c.hide_viewport = True; c.hide_render = True
bpy.context.view_layer.update()
RK_MESH0 = [c for c in RK.children if c.type == 'MESH' and (c.name.endswith(".body") or "casualsuit05" in c.name)]
BLK = make_blanket("Blanket", legs, -0.36, 0.36, gy(1) - 1.07, gy(1) - 0.04, GTOP + 0.06, 0.16, GUR)
BLK_M = mat("blanket_frost", (0.08, 0.3, 0.8), rough=0.85, sheen=0.3)
nt = BLK_M.node_tree; p = nt.nodes["Principled BSDF"]
v_ = nt.nodes.new("ShaderNodeValue"); v_.name = "FrostAmt"
tc = nt.nodes.new("ShaderNodeTexCoord"); vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 60
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 6
sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0]); nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
# frost creeps from the foot end (local -y) toward the waist as FrostAmt goes 0..1
mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -1.1; mr.inputs["From Max"].default_value = 0.1
nt.links.new(sep.outputs["Y"], mr.inputs["Value"])
ad = nt.nodes.new("ShaderNodeMath"); ad.operation = 'ADD'; nt.links.new(mr.outputs[0], ad.inputs[0])
mu = nt.nodes.new("ShaderNodeMath"); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 0.35
nt.links.new(nz.outputs["Fac"], mu.inputs[0]); nt.links.new(mu.outputs[0], ad.inputs[1])
th = nt.nodes.new("ShaderNodeMath"); th.operation = 'SUBTRACT'; nt.links.new(v_.outputs[0], th.inputs[0]); nt.links.new(ad.outputs[0], th.inputs[1])
th.inputs[0].default_value = 0
cl = nt.nodes.new("ShaderNodeMath"); cl.operation = 'MULTIPLY'; cl.use_clamp = True; cl.inputs[1].default_value = 6.0
nt.links.new(th.outputs[0], cl.inputs[0])
ice = nt.nodes.new("ShaderNodeMix"); ice.data_type = 'RGBA'; ice.inputs["A"].default_value = (0.75, 0.9, 1.0, 1); ice.inputs["B"].default_value = (1, 1, 1, 1)
nt.links.new(vo.outputs["Distance"], ice.inputs["Factor"])
mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs["A"].default_value = (0.08, 0.3, 0.8, 1)
nt.links.new(cl.outputs[0], mx.inputs["Factor"]); nt.links.new(ice.outputs["Result"], mx.inputs["B"])
nt.links.new(mx.outputs["Result"], p.inputs["Base Color"])
em = nt.nodes.new("ShaderNodeMath"); em.operation = 'MULTIPLY'; em.inputs[1].default_value = 0.25
nt.links.new(cl.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], p.inputs["Emission Strength"]); p.inputs["Emission Color"].default_value = (0.8, 0.92, 1, 1)
for f, val in ((1, 0.2), (200, 0.45), (470, 0.6)):
    v_.outputs[0].default_value = val; v_.outputs[0].keyframe_insert("default_value", frame=f)
BLK.data.materials.append(BLK_M)
# Rick's hands rest on the blanket by his hips (palms down), fingers curling into it in pain
fs(1)
from mathutils.bvhtree import BVHTree
def blanket_z(x, y):
    t = world_bvh(BLK); h = t.ray_cast(Vector((x, y, 3.0)), Vector((0, 0, -1)), 6.0)
    return h[0].z if h[0] is not None else GTOP + 0.2
RKT = [world_bvh(o_) for o_ in RK_MESH0]
def body_top(x, y):
    zs_ = [t.ray_cast(Vector((x, y, 3.0)), Vector((0, 0, -1)), 6.0)[0] for t in RKT]
    zs_ = [h.z for h in zs_ if h is not None]; return max(zs_) if zs_ else GTOP + 0.25
HAND_LOCAL = {}
for s_, sx in (("L", 1), ("R", -1)):
    hx, hy = 0.07 * sx, gy(1) + 0.16 + 0.06 * (sx > 0)
    HAND_LOCAL[s_] = (hx, hy - gy(1), body_top(hx, hy))
for f in list(range(1, 471, 4)) + [470]:
    for s_, sx in (("L", 1), ("R", -1)):
        lx, ly, lz = HAND_LOCAL[s_]; P = Vector((lx, gy(f) + ly, lz))
        surface_hand(CR, s_, f, P, Vector((-sx, 0.3, 0)), pose="relaxed" if (f // 60) % 2 else "wrap_grip",
                     pole=P + Vector((0.45 * sx, -0.1, 0.1)), skin=0.012)
# Dr. Hale pushes the head bar (wrap grips, palms down), jogging behind
fs(1)
BAR = O["Gurney_pushbar"]
doc_path = lambda f: Vector((0, gy(f) + 1.55, 0))
HD.walk(doc_path, lambda f: 0.0, 1, 470, stride=0.95, lift=0.09, bob=0.025, crouch=0.04, lean=10.0, step=2)
for f in list(range(1, 471, 2)) + [470]:
    for s, sx in (("L", 1), ("R", -1)):
        C = Vector((0.17 * sx, gy(f) + 1.06, 1.02))
        pose_grip_h = None
        pose_grip(DR, s, f, C, (-sx, 0, 0), (0, -0.6, -1.0), 0.016, L=0.1, pole=C + Vector((0.45 * sx, 0.3, 0.1)))
_hy = pchip([(1, 0), (120, -15), (240, 10), (360, 0), (470, 0)]); _hp = pchip([(1, 10), (120, 18), (240, 12), (360, 8), (470, 8)])
for f in list(range(1, 471, 2)) + [470]:
    key_head(CD, f, _hy(f), _hp(f))
for f in (1, 470):
    key_face(DR, f, smile=-0.2, jaw=0.15, brow=-0.6, squint=0.2)
blinks(DR, [110, 260, 400])

# ================================================================== helpers
def hold_all(rig, f):
    """key every pose bone at f with its current value, then make f -> f+1 a hidden relocation (CONSTANT)"""
    fs(f)
    for pb in rig.pose.bones:
        pb.keyframe_insert("location", frame=f, group=pb.name); pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)
    cut(rig, f)

def snap_z(f, setter, meshes, xy, seat_z, z, r=0.12, depth=0.35):
    """seat a body: the lowest body/clothes point near the seat point (and below the root) rests on seat_z"""
    for _ in range(5):
        setter(f, z); fs(f)
        pts = [p_[1].z for o_ in meshes for p_ in eval_points(o_) if (p_[1].to_2d() - Vector(xy)).length < r and z - depth < p_[1].z < z + 0.05]
        if not pts: log("SNAP no points", f); break
        low = min(pts); z += (seat_z + 0.006) - low
    setter(f, z); return z

def light(name, kind, loc, energy, color=(1, 1, 1), size=1.0, rot=(0, 0, 0), coll="PROPS", spot=None):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind == 'AREA': ld.size = size
    if kind in ('POINT', 'SPOT'): ld.shadow_soft_size = size
    if spot: ld.spot_size = math.radians(spot)
    o = bpy.data.objects.new(name, ld); o.location = loc; o.rotation_euler = rot; bpy.data.collections[coll].objects.link(o); return o

def key_val(sock, keys):
    for f, v in keys:
        sock.default_value = v; sock.keyframe_insert("default_value", frame=f)

RK_MESH = [c for c in RK.children if c.type == 'MESH' and (c.name.endswith(".body") or "casualsuit05" in c.name)]
AG_MESH = [c for c in AG.children if c.type == 'MESH' and c.name.endswith(".body")]      # body only: the skirt hangs below the seat line

# ================================================================== B2: the ride (476..830): night, snow, the bike rides +y toward town
RIDE0, RIDE1 = JUMP_RIDE, JUMP_GAR
ry = lambda f: -7.0 + 0.2 * (f - 494)   # the bike passes right outside the ER window as the camera exits it
lean = lambda f: 4.5 * math.sin(2 * math.pi * (f - 545) / 150.0)
MOTO.rotation_mode = 'XYZ'
PARK = T(40.2, 1.9, 0.0)
for f in [1] + list(range(RIDE0, RIDE1 + 1, 2)):
    ff = max(f, RIDE0)
    MOTO.location = (RX + 1.6, ry(ff), 0); MOTO.rotation_euler = (0, math.radians(lean(ff)), 0)
    MOTO.keyframe_insert("location", frame=f); MOTO.keyframe_insert("rotation_euler", frame=f)
MOTO.location = PARK; MOTO.rotation_euler = (0, 0, math.radians(-90)); MOTO.keyframe_insert("location", frame=RIDE1 + 1); MOTO.keyframe_insert("rotation_euler", frame=RIDE1 + 1)
set_interp(MOTO, 'LINEAR'); cut(MOTO, RIDE1)
for o_ in [MOTO] + list(MOTO.children_recursive):   # no riderless bike on the road before the ride starts
    vis(o_, 1, False); vis(o_, RIDE0, True)
for w_ in (O["Moto_wheelF"], O["Moto_wheelR"]):
    w_.rotation_mode = 'XYZ'
    for f in (RIDE0, RIDE1):
        w_.rotation_euler = (-(ry(f) - ry(RIDE0)) / 0.33, 0, 0); w_.keyframe_insert("rotation_euler", frame=f)
    set_interp(w_, 'LINEAR')
SNOWF = O["SnowField"]
for f, z in ((RIDE0 - 60, 0.0), (RIDE1, -6.5)):
    SNOWF.location = (0, 0, z); SNOWF.keyframe_insert("location", frame=f)
set_interp(SNOWF, 'LINEAR')
vis(SNOWF, 1, True); vis(SNOWF, 850, False)
for v_ in [m.node_tree.nodes["FrostAmt"] for m in bpy.data.materials if m.name.startswith("frost_") and m.node_tree and "FrostAmt" in m.node_tree.nodes]:
    key_val(v_.outputs[0], ((1, 0.0), (560, 0.0), (790, 0.55), (828, 0.55), (832, 0.0)))
hold_all(RK, RIDE0 - 1)
RK_SEAT = Vector((0, -0.30, 0.79 + 0.10))
def rider_M(f, z):
    fs(f); return MOTO.matrix_world @ body_M(HR, (RK_SEAT.x, RK_SEAT.y, z), yaw=180.0)
def peg_M(s, f):
    sx = -1 if s == "L" else 1
    a = CR.BN["foot." + s].head_local
    return MOTO.matrix_world @ Matrix.Translation(Vector((0.19 * sx, -0.14, 0.42))) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation(-a) @ CR.rest("IK_foot." + s)
def rider_set(f, z):
    key_rigid(CR, f, rider_M(f, z), feet=False)
    for s in "LR":
        CR.key_world("IK_foot." + s, f, peg_M(s, f))
        key_pole(CR, s, f, MOTO.matrix_world @ Vector((0.4 * (-1 if s == "L" else 1), 0.6, 0.75)), kind="knee")
SNAPF = 545
fs(SNAPF); sp = MOTO.matrix_world @ Vector((0, -0.30, 0.79))
RK_SEAT.z = snap_z(SNAPF, rider_set, RK_MESH, sp.to_2d(), sp.z, RK_SEAT.z)
log("rider seat z", round(RK_SEAT.z, 3))
GRIPS = {"L": O["Moto_gripL"], "R": O["Moto_gripR"]}
# v002 (finger scan): the model's brake/clutch levers run 3.7 cm off the grip surface, right in the path of the curling
# fingers, so any real wrap put the index finger 3-15 mm into a lever. Remove the lever faces (chrome, fully inside a
# 2.2-10 cm shell round each grip axis, within 10 cm along it); unreadable at film distance, and the fingers can wrap.
_bm = bmesh.new(); _bm.from_mesh(MOTO.data); _kill = set()
for s_ in "LR":
    G_ = GRIPS[s_].matrix_world.inverted() @ MOTO.matrix_world
    for fa in _bm.faces:
        if all(abs((G_ @ v.co).z) <= 0.10 and 0.022 <= (G_ @ v.co).to_2d().length <= 0.10 for v in fa.verts): _kill.add(fa)
bmesh.ops.delete(_bm, geom=list(_kill), context='FACES'); _bm.to_mesh(MOTO.data); _bm.free(); MOTO.data.update()
log("moto levers removed: faces", len(_kill))
rnd = random.Random(2)
for f in range(RIDE0, RIDE1 + 1, 2):
    rider_set(f, RK_SEAT.z)
    shiver = 1.2 * math.sin(f * 1.9) + rnd.uniform(-0.6, 0.6)
    key_spine(CR, f, flex=20 + shiver * 0.5, twist=shiver, side=0.7 * shiver)
    for s in "LR":
        fs(f); C = GRIPS[s].matrix_world.translation.copy()
        sx = -1 if s == "L" else 1
        axis = MOTO.matrix_world.to_3x3() @ Vector((-sx, 0, 0))
        C = C - axis.normalized() * 0.015      # v002: 15 mm outboard (the index finger met the bar clamp at the inner end)
        nW = MOTO.matrix_world.to_3x3() @ Vector((0.0, 1.0, -0.45))
        pose_grip(RK, s, f, C, axis, nW, 0.017, L=0.06, avoid=[MOTO], pole=MOTO.matrix_world @ Vector((0.55 * sx, -0.2, 0.9)))
for f in range(RIDE0, RIDE1 + 1, 6):
    key_head(CR, f, 4 * math.sin(f / 31.0), -14 + 2 * math.sin(f * 1.3), roll=1.5 * math.sin(f * 2.1))
    key_face(RK, f, smile=-0.5, jaw=0.12 if (f // 6) % 2 else 0.0, brow=-0.7, squint=0.85)
blinks(RK, [560, 640, 735, 800])
# night -> day as the camera flies into town (780..840): moon down, sun up, sky gradient night -> day
W_ = bpy.context.scene.world.node_tree
cr_ = [n for n in W_.nodes if n.type == 'VALTORGB'][0]; bg_ = W_.nodes["Background"]
NIGHT_LO, NIGHT_HI, DAY_LO, DAY_HI = (0.10, 0.12, 0.32, 1), (0.02, 0.03, 0.12, 1), (0.85, 0.94, 1.0, 1), (0.12, 0.5, 0.95, 1)
for f, lo, hi, amb in ((1, NIGHT_LO, NIGHT_HI, 0.18), (785, NIGHT_LO, NIGHT_HI, 0.18), (835, DAY_LO, DAY_HI, 0.55), (END, DAY_LO, DAY_HI, 0.55)):
    cr_.color_ramp.elements[0].color = lo; cr_.color_ramp.elements[1].color = hi
    W_.keyframe_insert('nodes["%s"].color_ramp.elements[0].color' % cr_.name, frame=f)
    W_.keyframe_insert('nodes["%s"].color_ramp.elements[1].color' % cr_.name, frame=f)
    bg_.inputs["Strength"].default_value = amb; bg_.inputs["Strength"].keyframe_insert("default_value", frame=f)
for nm, keys in (("L_moon", ((1, 1.6), (785, 1.6), (835, 0.0), (END, 0.0))), ("L_street_sun", ((1, 0.0), (785, 0.0), (835, 4.0), (END, 4.0)))):
    ld = O[nm].data
    for f, e in keys: ld.energy = e; ld.keyframe_insert("energy", frame=f)
for o in O:
    if o.name.startswith("L_lamp") and o.type == 'LIGHT':
        for f, e in ((1, 900), (785, 900), (835, 0), (END, 0)): o.data.energy = e; o.data.keyframe_insert("energy", frame=f)
LHM = bpy.data.materials["lamp_head"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
key_val(LHM, ((1, 15.0), (785, 15.0), (835, 0.5), (END, 0.5)))
RF = light("L_ride_face", 'AREA', (0.7, 1.3, 1.75), 90, (0.75, 0.85, 1.0), size=0.8)
RF.parent = MOTO; tr_ = RF.constraints.new('TRACK_TO'); tr_.target = RK; tr_.subtarget = "head"; tr_.track_axis = 'TRACK_NEGATIVE_Z'; tr_.up_axis = 'UP_Y'
RR = light("L_ride_rim", 'AREA', (-0.8, -1.6, 2.1), 120, (0.6, 0.75, 1.0), size=1.0)
RR.parent = MOTO; tr_ = RR.constraints.new('TRACK_TO'); tr_.target = RK; tr_.subtarget = "head"; tr_.track_axis = 'TRACK_NEGATIVE_Z'; tr_.up_axis = 'UP_Y'

# ================================================================== B3/B4: the scan room (Dr. Hale from JUMP_DOC)
hold_all(DR, JUMP_DOC - 1)
# v002: was T(20.55, 2.38), 5 cm BEHIND the front face of Scan_counter2 (y 72.325): his right hip/leg stood inside the
# counter (visible f780-860) and the hanging right hand touched its face (finger scan). Now 22 cm in front of it.
P1 = T(20.55, 2.10); DYAW1 = -45.0
LB_C = T(19.6, 2.80, 1.62)
idle_stand(HD, CD, JUMP_DOC, 1215, P1, DYAW1, flex=2.0, step=10, seed=1.0)
for f in range(JUMP_DOC, 1216, 10):
    for s in "LR":
        if s == "R" and 932 <= f <= 1192: continue          # the pointing arm stays up (no pumping)
        hang_hand(CD, s, f, swing=0.0, bend=0.35, out=0.03)
for f in (JUMP_DOC, 870, 930, 990, 1100, 1200):
    look_at(CD, f, LB_C + Vector((0, 0, -0.1)), limit=(75, 45))
for f, sm, jw, br, sq in ((JUMP_DOC, 0.0, 0.0, 0.2, 0.0), (850, -0.3, 0.0, -0.9, 0.35), (920, -0.4, 0.08, -1.0, 0.45), (1000, -0.2, 0.05, -0.6, 0.2),
                          (1100, -0.3, 0.0, -0.8, 0.3), (1215, -0.3, 0.0, -0.8, 0.3)):
    key_face(DR, f, smile=sm, jaw=jw, brow=br, squint=sq)
blinks(DR, [880, 960, 1060, 1150])
def point_at(ctrl, s, f, target, reach=0.46):
    rig = ctrl.o; fs(f); sh = Wh(rig, "upperarm01." + s)
    d = (Vector(target) - sh).normalized(); Wp = sh + d * reach
    apply_pose(rig, s, "point", f)
    HUM[rig.name].key_hand(s, f, Wp, d, Vector((0, 0, -1)), pole=sh + Vector((0, 0, -0.35)) + d * 0.1)
for f in range(940, 1181, 12):
    point_at(CD, "R", f, LB_C + Vector((0.2 * math.sin(f / 25.0), 0, -0.07)), reach=0.40)
# v002 (finger scan): the drop from the point straight to the hang swept the hand through the counter top; retract first
point_at(CD, "R", 1190, LB_C + Vector((0, 0, -0.07)), reach=0.22)
hang_hand(CD, "R", 1200, swing=-0.12, bend=0.35, out=0.03)     # v002: swung back (he faces the lightbox over the counter)
LEVEL = O["Scan_levelline"]
for f, z in ((1, 2.02), (1000, 2.02), (1045, 1.53), (1055, 1.565), (1063, 1.55), (END, 1.55)):
    LEVEL.location.z = z; LEVEL.keyframe_insert("location", frame=f)
lm = LEVEL.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
key_val(lm, ((1, 0.0), (998, 0.0), (1004, 18.0), (1063, 18.0), (1068, 45.0), (1078, 18.0), (1090, 45.0), (1100, 18.0)))
P2 = T(21.95, 2.45); DYAW2 = 90.0
wpath = path_fn([(1215, (P1.x, P1.y)), (1250, (P1.x + 0.5, P1.y + 0.04)), (1290, (P2.x, P2.y))])
def wyaw(f):
    u = smoothstep((f - 1215) / 50.0); return DYAW1 + (DYAW2 - DYAW1) * u
HD.walk(wpath, wyaw, 1215, 1290, stride=0.55, lift=0.07, bob=0.012, crouch=0.02, lean=3.0, step=2)
walk_arms(CD, wpath, 1215, 1290, stride=0.55, amp=0.08)
idle_stand(HD, CD, 1292, 1444, P2, DYAW2, flex=2.0, step=10, seed=2.0)
for f in range(1292, 1445, 12):
    for s in "LR": hang_hand(CD, s, f, bend=0.35, out=0.03)
TH = T(26.0, 1.0, 2.05)
for f in list(range(1215, 1291, 2)) + [1292]:
    look_at(CD, f, TH, limit=(75, 40), blend=smoothstep((f - 1215) / 40.0))
for f, dy in ((1294, 0), (1302, 12), (1312, -12), (1322, 10), (1332, -8), (1342, 0), (1444, 0)):
    look_at(CD, f, TH, limit=(75, 40), base=(dy, 0))
for f, sm, br in ((1300, -0.3, -0.5), (1340, -0.5, -0.9), (1444, -0.4, -0.8)):
    key_face(DR, f, smile=sm, jaw=0.0, brow=br, squint=0.3)
blinks(DR, [1250, 1330, 1410])
NEED = O["Thermo_needle_rot"]; NEED.rotation_mode = 'XYZ'
for f, a_ in ((1, 300), (1300, 300), (1345, 212), (1356, 226), (1366, 217), (1378, 223), (1395, 220), (END, 220)):
    NEED.rotation_euler = (0, 0, math.radians(a_ - 180)); NEED.keyframe_insert("rotation_euler", frame=f)
light("L_scan_rim", 'AREA', T(21.5, 2.7, 2.6), 160, (0.7, 0.85, 1.0), size=1.0, rot=(math.radians(-50), 0, math.radians(200)))

# ================================================================== B5: the garage (Rick on the stool from JUMP_GAR; seen from 1450)
hold_all(RK, JUMP_GAR - 1 + 1)
GY = -90.0
STOOL_O = O["Stool_seat"]; ST_TOP = STOOL_O.location.z + 0.02
SEAT_XY = Vector((STOOL_O.location.x, STOOL_O.location.y))
CCX = O["Cooler"].location
FEET = {"L": Vector((CCX.x + 0.08, CCX.y - 0.09, 0.0)), "R": Vector((CCX.x + 0.08, CCX.y + 0.09, 0.0))}
# v002 (clip scan): his shins and trouser cuffs crossed the cooler's near wall below the rim (cuffs up to 29 mm into
# it; legs + cuffs span -0.14..+0.29 m in x, wider than the 0.39 m inside). Widen the cooler in x (0.46 -> 0.54 m)
# and slide it (and its ice) 7.6 cm toward the stool; the feet stay where they were.
CCX = CCX.copy()
for o_ in [O["Cooler"]] + [o for o in O if o.name.startswith("Cooler_ice")]:
    o_.location.x += 0.076
O["Cooler"].scale.x = 0.54 / 0.46
for nm_ in ("Cooler_ice02", "Cooler_ice12"):          # these two cut through his shins
    O[nm_].hide_render = True; O[nm_].hide_viewport = True
ice_floor = 0.05
def garage_feet(f, tremble=0.0):
    pts = {s: FEET[s] + Vector((0, 0, CR.BN["foot." + s].head_local.z * 0.55 + ice_floor + tremble * (1 if s == "L" else -1))) for s in "LR"}
    plant_feet(CR, f, pts, GY, pole_fwd=0.9)
def stool_set(f, z, dz=0.0):
    seat_root(HR, CR, f, (SEAT_XY.x + 0.02, SEAT_XY.y, z + dz), GY); garage_feet(f)
G0 = JUMP_GAR + 1
gz = snap_z(G0, stool_set, RK_MESH, SEAT_XY, ST_TOP, ST_TOP + 0.1)
log("stool root z", round(gz, 3))
rnd = random.Random(7)
for f in list(range(G0, JUMP_DREAM, 4)):
    sh = 0.0 if f < 1700 else min(1.0, (f - 1700) / 120.0)
    seat_root(HR, CR, f, (SEAT_XY.x + 0.02, SEAT_XY.y, gz + 0.002 * sh * math.sin(f * 2.3)), GY)
    garage_feet(f, tremble=0.004 * sh * math.sin(f * 1.7))
    flex = 12 if f < 1520 else 10 + 5 * sh
    rock = 3.0 * math.sin(f / 23.0) if f > 1560 else 0.0
    key_spine(CR, f, flex=flex + rock + sh * 2.0 * math.sin(f * 2.1), twist=sh * 3.0 * math.sin(f * 1.3) + 2 * math.sin(f / 31.0), side=sh * rnd.uniform(-2, 2))
def thigh_hand(f, s, grip=0.0):
    fs(f); k = Wh(RK, "lowerleg01." + s); h = Wh(RK, "upperleg01." + s)
    fd = (k - h); fd.z = 0; fd.normalize()
    side_ = Vector((-fd.y, fd.x, 0)) * (1 if s == "L" else -1)
    rub = 0.05 * math.sin(f / 7.0) if f > 1560 else 0.0
    P = k - fd * (0.06 + rub) + side_ * 0.02 + Vector((0, 0, 0.065))
    apply_pose(RK, s, "relaxed", f)
    if grip > 0: apply_pose(RK, s, "wrap_grip", f, amount=grip)
    place_hand(RK, s, f, P, Vector((0, 0, -1)), fd, skin=0.012)
    side = Vector((-fd.y, fd.x, 0)) * (1 if s == "L" else -1)
    key_pole(CR, s, f, Wh(RK, "upperarm01." + s) + side * 0.4 + Vector((0, 0, -0.3)) - fd * 0.2)
for f in list(range(G0, JUMP_DREAM, 4)):
    g_ = 0.0 if f < 1700 else min(0.55, (f - 1700) / 150.0)
    for s in "LR": thigh_hand(f, s, g_)
DOOR_C = T(36.0, 0.0, 1.4); COOL_C = Vector((CCX.x - 1.6, CCX.y, 0.95))
for f, tgt, base in ((G0, COOL_C, (0, 0)), (1404, COOL_C, (0, 0)), (1428, DOOR_C, (-20, -8)), (1500, DOOR_C, (-10, 0)),
                     (1580, COOL_C, (0, 0)), (1650, COOL_C, (8, 0)), (1720, COOL_C, (-8, 0)), (1800, COOL_C, (6, 0)), (1880, COOL_C, (-6, 0)),
                     (1940, COOL_C + Vector((-0.5, 0, 1.0)), (0, 0)), (1979, COOL_C + Vector((-0.5, 0, 1.4)), (0, -10))):
    look_at(CR, f, tgt, limit=(70, 45), base=base)
for f, sm, jw, br, sq in ((G0, 0.1, 0.0, -0.3, 0.0), (1460, -0.2, 0.05, -0.6, 0.9), (1500, -0.2, 0.0, -0.6, 0.7), (1540, 0.15, 0.0, -0.4, 0.2),
                          (1650, 0.2, 0.0, -0.3, 0.1), (1720, -0.6, 0.0, -1.0, 0.7), (1800, -0.8, 0.06, -1.0, 0.9), (1880, -0.7, 0.0, -1.0, 0.8),
                          (1940, -0.3, 0.0, -0.4, 0.3), (1958, 0.6, 0.0, 0.3, 0.0), (1979, 0.9, 0.0, 0.5, 0.0)):
    key_face(RK, f, smile=sm, jaw=jw, brow=br, squint=sq)
blinks(RK, [1530, 1610, 1690, 1760, 1850, 1920])
eyes_closed(RK, 1945, 1979, ramp=6)
RD = O["Gar_rolldoor"]
for f, z in ((1, 1.25), (1396, 1.25), (1402, 1.32), (1440, 3.6), (END, 3.6)):
    RD.location.z = z; RD.keyframe_insert("location", frame=f)
LD = O["L_gar_doorlight"].data
for f, e in ((1, 0.0), (1396, 0.0), (1440, 650.0), (END, 650.0)):
    LD.energy = e; LD.keyframe_insert("energy", frame=f)
HANDS = {n: O["Clock_%s_pivot" % n] for n in ("hour", "min")}
for f, turns in ((1, 0.0), (1705, 0.0), (1905, 10.0), (END, 10.0)):
    HANDS["min"].rotation_mode = HANDS["hour"].rotation_mode = 'XYZ'
    HANDS["min"].rotation_euler = (0, math.radians(-90), math.radians(-90 - 360 * turns)); HANDS["min"].keyframe_insert("rotation_euler", frame=f)
    HANDS["hour"].rotation_euler = (0, math.radians(-90), math.radians(-90 + 120 - 30 * turns)); HANDS["hour"].keyframe_insert("rotation_euler", frame=f)
WL = O["L_gar_window"].data; WS = bpy.data.materials["gar_window_sky"].node_tree.nodes["Principled BSDF"]
DAY, DUSK, NIGHT = (0.6, 0.8, 1.0), (1.0, 0.5, 0.2), (0.08, 0.12, 0.35)
for f, c_, e in ((1, DAY, 300), (1705, DAY, 300), (1735, DUSK, 220), (1765, NIGHT, 30), (1800, NIGHT, 30), (1830, DUSK, 220), (1860, DAY, 300),
                 (1880, DUSK, 220), (1905, NIGHT, 40), (END, NIGHT, 40)):
    WL.color = c_; WL.energy = e; WL.keyframe_insert("color", frame=f); WL.keyframe_insert("energy", frame=f)
    WS.inputs["Emission Color"].default_value = (*c_, 1); WS.inputs["Emission Color"].keyframe_insert("default_value", frame=f)
light("L_gar_rim", 'AREA', T(41.6, 0.6, 2.4), 220, (0.75, 0.85, 1.0), size=1.2, rot=(0, math.radians(-60), 0), coll="GARAGE")
# dry-ice fog: ONE local volume round the cooler, densest at the floor, animated by a keyed noise offset (no particles)
bpy.ops.mesh.primitive_cube_add(size=1, location=(CCX.x, CCX.y, 0.22)); FOGV = bpy.context.active_object; FOGV.name = "Fog_volume"
FOGV.scale = (1.9, 1.9, 0.44)
for c_ in list(FOGV.users_collection): c_.objects.unlink(FOGV)
bpy.data.collections["GARAGE"].objects.link(FOGV)
M_FOG = bpy.data.materials.new("fog_volume"); M_FOG.use_nodes = True; nt = M_FOG.node_tree
for n_ in list(nt.nodes):
    if n_.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n_)
outn = [n_ for n_ in nt.nodes if n_.type == 'OUTPUT_MATERIAL'][0]
tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); nz = nt.nodes.new("ShaderNodeTexNoise")
nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 3; nz.inputs["Roughness"].default_value = 0.6
nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
# height falloff (object z -0.5..0.5) and radial falloff (pool round the cooler)
hz = nt.nodes.new("ShaderNodeMapRange"); hz.inputs["From Min"].default_value = -0.5; hz.inputs["From Max"].default_value = 0.35
hz.inputs["To Min"].default_value = 1.0; hz.inputs["To Max"].default_value = 0.0; nt.links.new(sep.outputs["Z"], hz.inputs["Value"])
vl = nt.nodes.new("ShaderNodeVectorMath"); vl.operation = 'LENGTH'
cmb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(sep.outputs["X"], cmb.inputs["X"]); nt.links.new(sep.outputs["Y"], cmb.inputs["Y"])
nt.links.new(cmb.outputs[0], vl.inputs[0])
rad = nt.nodes.new("ShaderNodeMapRange"); rad.inputs["From Min"].default_value = 0.12; rad.inputs["From Max"].default_value = 0.5
rad.inputs["To Min"].default_value = 1.0; rad.inputs["To Max"].default_value = 0.0; nt.links.new(vl.outputs["Value"], rad.inputs["Value"])
m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; nt.links.new(hz.outputs[0], m1.inputs[0]); nt.links.new(rad.outputs[0], m1.inputs[1])
nr = nt.nodes.new("ShaderNodeMapRange"); nr.inputs["From Min"].default_value = 0.35; nr.inputs["From Max"].default_value = 0.75
nt.links.new(nz.outputs["Fac"], nr.inputs["Value"])
m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; nt.links.new(m1.outputs[0], m2.inputs[0]); nt.links.new(nr.outputs[0], m2.inputs[1])
amt = nt.nodes.new("ShaderNodeValue"); amt.name = "FogAmt"
m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = 'MULTIPLY'; nt.links.new(m2.outputs[0], m3.inputs[0]); nt.links.new(amt.outputs[0], m3.inputs[1])
pv = nt.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value = (0.92, 0.96, 1.0, 1)
pv.inputs["Emission Strength"].default_value = 0.0
nt.links.new(m3.outputs[0], pv.inputs["Density"]); nt.links.new(pv.outputs[0], outn.inputs["Volume"])
FOGV.data.materials.append(M_FOG)
key_val(amt.outputs[0], ((1, 0.0), (JUMP_GAR, 0.0), (JUMP_GAR + 1, 90.0), (END, 90.0)))
for f, off in ((JUMP_GAR, 0.0), (JUMP_DREAM, 5.0)):
    mp.inputs["Location"].default_value = (off * 0.35, off * 0.2, -off * 0.3); mp.inputs["Location"].keyframe_insert("default_value", frame=f)
for fc in iter_fcurves(M_FOG.node_tree.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
FOGV.visible_shadow = False

# ================================================================== B6 the dream and B7/B8 reality: all in the office (Rick from JUMP_DREAM)
fs(1); bpy.context.view_layer.update()
WO = Vector(WCH.location)
wv = [WCH.matrix_world @ v.co for v in WCH.data.vertices]
lowv = [v for v in wv if 0.04 < v.z < 0.22 and abs(v.x - WO.x) < 0.2]
front_sign = 1 if sum(v.y for v in lowv) / max(1, len(lowv)) > WO.y else -1
WCH.rotation_mode = 'XYZ'; WCH.rotation_euler = (0, 0, 0.0 if front_sign > 0 else math.pi)
bpy.context.view_layer.update()
wv = [WCH.matrix_world @ v.co for v in WCH.data.vertices]
seat_pts = [v for v in wv if abs(v.x - WO.x) < 0.12 and abs(v.y - WO.y) < 0.12 and 0.3 < v.z < 0.65]
W_SEAT = max(v.z for v in seat_pts) if seat_pts else 0.5
foot_pts = [v for v in wv if 0.05 < v.z < 0.3 and v.y - WO.y > 0.2]
W_FOOT = (max(v.y for v in foot_pts) - 0.08 - WO.y) if foot_pts else 0.38
log("wheelchair front", front_sign, "seat", round(W_SEAT, 3), "footrest y", round(W_FOOT, 3))
hold_all(RK, JUMP_DREAM - 1)
def chair_set(f, z):
    seat_root(HR, CR, f, (WO.x, WO.y - 0.06, z), 180.0)
    pts = {s: Vector((WO.x + (0.11 if s == "R" else -0.11), WO.y + W_FOOT - 0.04, CR.BN["foot." + s].head_local.z * 0.55 + 0.13)) for s in "LR"}
    plant_feet(CR, f, pts, 180.0, pole_fwd=0.9)
wz = snap_z(JUMP_DREAM, chair_set, RK_MESH, WO.to_2d() + Vector((0, -0.06)), W_SEAT, W_SEAT + 0.1)
log("wheelchair root z", round(wz, 3))
DREAM1 = 2272
for f in list(range(JUMP_DREAM, END + 1, 6)) + [END]:
    chair_set(f, wz)
    if f < DREAM1:
        key_spine(CR, f, flex=-6 + 3 * math.sin(f / 9.0), twist=6 * math.sin(f / 23.0))
    else:
        sl = smoothstep((f - 2700) / 90.0)
        key_spine(CR, f, flex=6 + 3 * sl + 1.0 * math.sin(f / 40.0), twist=2 * math.sin(f / 31.0))
# dream: arms up, laughing (no contact); from DREAM1 the arms come down to the lap blanket
for f in range(JUMP_DREAM, DREAM1 + 1, 6):
    for s, sx in (("L", -1), ("R", 1)):
        fs(f); sh = Wh(RK, "upperarm01." + s)
        u = smoothstep((f - JUMP_DREAM - 20) / 40.0)
        wave = math.sin(f / 7.0 + (0 if s == "L" else 1.6))
        Wp = sh + Vector((0.28 * sx + 0.05 * wave * u, 0.12, 0.30 * u - 0.38 * (1 - u) + 0.05 * wave * u))
        apply_pose(RK, s, "open_alarm" if u > 0.3 else "relaxed", f)
        HR.key_hand(s, f, Wp, Vector((0.25 * sx * u, 0.3, 1.0 * u - 0.8 * (1 - u))).normalized(), Vector((0, 1, 0)) if u > 0.3 else Vector((-sx, 0, 0)),
                    pole=sh + Vector((0.5 * sx, -0.1, -0.3)))
for f, pitch in ((JUMP_DREAM, 0), (2060, -22), (2120, -15), (2180, -25), (2240, -18), (DREAM1, -10)):
    key_head(CR, f, 10 * math.sin(f / 20.0), pitch)
for f, sm, jw in ((JUMP_DREAM, 0.9, 0.03), (2060, 1.0, 0.08), (2120, 1.0, 0.05), (2180, 1.0, 0.09), (2250, 1.0, 0.06)):
    key_face(RK, f, smile=sm, jaw=jw, brow=0.8, squint=0.3)
blinks(RK, [2100, 2200])
# the lap blanket: built on the seated pose (thighs to the knees), rides the wheelchair
fs(JUMP_DREAM)
hip_y = (Wh(RK, "upperleg01.L").y + Wh(RK, "upperleg01.R").y) / 2; knee_y = (Wh(RK, "lowerleg01.L").y + Wh(RK, "lowerleg01.R").y) / 2
legs_only = [c for c in RK.children if c.type == 'MESH' and ("casualsuit05" in c.name or "shoes03" in c.name)]
LAP = make_blanket("LapBlanket", legs_only, WO.x - 0.22, WO.x + 0.22, hip_y + 0.06, knee_y + 0.07, W_SEAT, 0.2, WCH, step=0.02, lift=0.015, front="y1", z_from=W_SEAT + 0.22, sides=False)
LAP.data.materials.append(mat("lap_blanket", (0.65, 0.08, 0.12), rough=0.85, sheen=0.3))
def lap_hand(f, s):
    fs(f); k = Wh(RK, "lowerleg01." + s); h = Wh(RK, "upperleg01." + s)
    # v002: palm at 0.42 of the thigh (was 0.6: the curled fingertips went over the knee, under the blanket's slope)
    x, y = h.lerp(k, 0.42).x, h.lerp(k, 0.42).y
    t = world_bvh(LAP); hit = t.ray_cast(Vector((x, y, 2.0)), Vector((0, 0, -1)), 3.0)
    P = hit[0] if hit[0] is not None else h.lerp(k, 0.42) + Vector((0, 0, 0.09))
    fd = (k - h); fd.z = 0; fd.normalize()
    apply_pose(RK, s, "desk_rest", f)
    sx = -1 if s == "L" else 1
    key_pole(CR, s, f, Wh(RK, "upperarm01." + s) + Vector((0.35 * sx, -0.3, -0.3)))
    # v002 (finger scan): settle on the blanket - the lowest skin point of the hand ~1.8 mm above the blanket under it
    skin = 0.012
    for _ in range(7):
        place_hand(RK, s, f, P, Vector((0, 0, -1)), fd, skin=skin)
        m = lap_clear(f, s)
        if m is None or 0.0012 <= m <= 0.0028: break
        skin += 0.0018 - m
    LAPSET.append((f, s, None if m is None else round(m * 1000, 1)))
RK_BODY = O["Rick.body"]; RK_HV = {s_: sum(_hand_verts(RK_BODY, s_).values(), []) for s_ in "LR"}; LAPSET = []
def lap_clear(f, s):
    fs(f); t = world_bvh(LAP); dg = bpy.context.evaluated_depsgraph_get(); ev = RK_BODY.evaluated_get(dg); me = ev.to_mesh(); M = ev.matrix_world
    m = None
    for i in RK_HV[s]:
        p = M @ me.vertices[i].co; h = t.ray_cast(Vector((p.x, p.y, p.z + 0.25)), Vector((0, 0, -1)), 0.5)
        if h[0] is None: continue
        d = p.z - h[0].z
        if m is None or d < m: m = d
    ev.to_mesh_clear(); return m
for f in list(range(DREAM1 + 24, END + 1, 12)) + [END]:
    for s in "LR": lap_hand(f, s)
log("lap settle (frame, side, gap mm): worst", min((x for x in LAPSET if x[2] is not None), key=lambda x: x[2]), "max", max((x for x in LAPSET if x[2] is not None), key=lambda x: x[2]), "n", len(LAPSET))
# the agent: seated behind the desk the whole film
AGC = Vector((OX, OY + 1.04, 0))
CHAIR_TOP = O["Off_chair_seat"].location.z + 0.04
def agent_set(f, z, lean_=0.0):
    seat_root(HA, CA, f, (AGC.x, AGC.y, z), 0.0)
    pts = {s: Vector((AGC.x + (0.12 if s == "L" else -0.12), AGC.y - 0.42, CA.BN["foot." + s].head_local.z * 0.55)) for s in "LR"}
    plant_feet(CA, f, pts, 0.0, pole_fwd=0.9)
    key_spine(CA, f, flex=8 + lean_, twist=0.0)
az = CHAIR_TOP + 0.13      # hip joint above the seat (Rick's snapped stool offset is 0.145; the agent is smaller)
agent_set(1, az)
log("agent root z", round(az, 3))
def lean_at(f):
    return 14 * smoothstep((f - 2325) / 20.0) * (1 - smoothstep((f - 2395) / 25.0)) + \
           12 * smoothstep((f - 2500) / 18.0) * (1 - smoothstep((f - 2585) / 25.0)) + \
           14 * smoothstep((f - 2615) / 15.0) * (1 - smoothstep((f - 2695) / 25.0))
for f in [1] + list(range(JUMP_DREAM - 30, END + 1, 4)) + [END]:
    agent_set(f, az, lean_at(f))
CHEQUE.rotation_mode = 'XYZ'
CQ0 = Vector(CHEQUE.location); CQ1 = Vector((OX + 0.02, OY + 0.60, CQ0.z)); CQ2 = Vector((OX + 0.16, OY + 0.86, CQ0.z))
for f, p_ in ((1, CQ0), (2340, CQ0), (2385, CQ1), (2625, CQ1), (2685, CQ2), (END, CQ2)):
    CHEQUE.location = p_; CHEQUE.keyframe_insert("location", frame=f)
ST0 = Vector(STAMP.location); STS = Vector((CQ1.x - 0.01, CQ1.y, DTOP + 0.0055))
STAMP.rotation_mode = 'XYZ'
for f, p_ in ((1, ST0), (2508, ST0), (2520, ST0 + Vector((0, -0.03, 0.05))), (2534, STS + Vector((0.05, -0.08, 0.09))), (2537, STS + Vector((0.05, -0.08, 0.1))),
              (2545, STS), (2556, STS), (2572, STS + Vector((0.03, -0.05, 0.08))), (2596, ST0 + Vector((0, 0, 0.02))), (2604, ST0), (END, ST0)):
    STAMP.location = p_; STAMP.keyframe_insert("location", frame=f)
for fc in iter_fcurves(STAMP.animation_data.action):
    for kp in fc.keyframe_points:
        if 2537 <= kp.co.x <= 2545: kp.interpolation = 'LINEAR'
fm = FRAUD.data.materials[0]; nt = fm.node_tree; p = nt.nodes["Principled BSDF"]
src = p.inputs["Alpha"].links[0].from_socket
mu = nt.nodes.new("ShaderNodeMath"); mu.operation = 'MULTIPLY'; vv = nt.nodes.new("ShaderNodeValue"); vv.name = "StampAmt"
nt.links.new(src, mu.inputs[0]); nt.links.new(vv.outputs[0], mu.inputs[1]); nt.links.new(mu.outputs[0], p.inputs["Alpha"])
key_val(vv.outputs[0], ((1, 0.0), (2544, 0.0), (2545, 1.0), (END, 1.0)))
for fc in iter_fcurves(fm.node_tree.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
FRAUD.location = (STS.x - CQ1.x, STS.y - CQ1.y, 0.0007)
for k in range(3):
    pn = O["Pen%d" % k]; z0 = pn.location.z
    for f, dz in ((1, 0), (2545, 0), (2549, 0.012 + 0.004 * k), (2554, 0), (2557, 0.003), (2560, 0)):
        pn.location.z = z0 + dz; pn.keyframe_insert("location", frame=f)
MUGO = O["Mug"]; MUGO.rotation_mode = 'XYZ'
for f, r_ in ((1, 0), (2545, 0), (2549, 3), (2554, -2), (2559, 1), (2564, 0)):
    MUGO.rotation_euler = (math.radians(r_), 0, 0); MUGO.keyframe_insert("rotation_euler", frame=f)
# v002 (finger scan): the desk itself had been offset twice in 01_build (OFFM via C_OFF and again by name) and stood
# 72 m away, so the 4 mm blotter read as the desk top and the agent's curled "relaxed" fingers hung 1-6 cm below it.
# Put the desk back under its props, rest the hands in a flatter pose, and SETTLE every desk-hand key: measure the
# hand's lowest skin point against what lies under it (desk / blotter / cheque / ink pad) and raise the hand to a
# ~1.8 mm contact gap (margin so the in-between frames stay inside the 0-3 mm band).
DESK.location = (OX, OY + 0.55, 0.0)
AG_BODY = O["Agent.body"]; AG_HV = {s_: sum(_hand_verts(AG_BODY, s_).values(), []) for s_ in "LR"}
def _rect_top(o, p):
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    if min(v.x for v in bb) <= p.x <= max(v.x for v in bb) and min(v.y for v in bb) <= p.y <= max(v.y for v in bb): return max(v.z for v in bb)
    return None
DESK_TOPS = [O["Desk_inkpad"], O["Desk_blotter"], CHEQUE]
def desk_clear(f, s):
    """lowest (skin z - surface top under it) over the hand's vertices that are above the desk footprint"""
    fs(f); dg = bpy.context.evaluated_depsgraph_get(); ev = AG_BODY.evaluated_get(dg); me = ev.to_mesh(); M = ev.matrix_world
    m = None
    for i in AG_HV[s]:
        p = M @ me.vertices[i].co
        if not (OX - 0.75 <= p.x <= OX + 0.75 and OY + 0.229 <= p.y <= OY + 0.871): continue
        z = DTOP
        for o in DESK_TOPS:
            t = _rect_top(o, p)
            if t is not None: z = max(z, t)
        d = p.z - z
        if m is None or d < m: m = d
    ev.to_mesh_clear(); return m
SETTLE = []
def desk_hand(f, s, P, fd=(0, -1, 0), pose="desk_rest"):
    pole = Vector(P) + Vector((0.45 * (1 if s == "L" else -1), 0.45, -0.1)); skin = 0.012
    surface_hand(CA, s, f, Vector(P), Vector(fd), pose=pose, pole=pole, skin=skin)
    for _ in range(3):
        m = desk_clear(f, s)
        if m is None or 0.0012 <= m <= 0.0028: break
        skin += 0.0018 - m
        surface_hand(CA, s, f, Vector(P), Vector(fd), pose=pose, pole=pole, skin=skin)
    m = desk_clear(f, s); SETTLE.append((f, s, None if m is None else round(m * 1000, 1)))
def cheque_palm(f):
    fs(f); return CHEQUE.matrix_world.translation + Vector((0.01, 0.0, 0.0))
STAMP_HELD = []
REST_L = Vector((OX + 0.22, OY + 0.86, DTOP)); REST_R = Vector((OX - 0.22, OY + 0.86, DTOP))
for f in [1] + list(range(JUMP_DREAM - 30, END + 1, 2)) + [END]:
    if 2334 <= f <= 2392 or 2618 <= f <= 2690:
        desk_hand(f, "L", cheque_palm(f))
    elif 2318 <= f < 2334 or 2602 <= f < 2618:
        u = smoothstep((f - (2318 if f < 2400 else 2602)) / 16.0); P = REST_L.lerp(cheque_palm(f), u) + Vector((0, 0, 0.04 * math.sin(math.pi * u)))
        desk_hand(f, "L", P)
    elif 2392 < f <= 2410 or 2690 < f <= 2708:
        u = smoothstep((f - (2392 if f < 2500 else 2690)) / 18.0); P = cheque_palm(f).lerp(REST_L, u) + Vector((0, 0, 0.04 * math.sin(math.pi * u)))
        desk_hand(f, "L", P)
    elif f % 8 == 0 or f in (1, END):
        desk_hand(f, "L", REST_L + Vector((0.01 * math.sin(f / 50.0), 0, 0)))
    if f in (2496, 2614):
        desk_hand(f, "R", REST_R)
    if f == END: log("desk settle (frame, side, gap mm): worst", min((x for x in SETTLE if x[2] is not None), key=lambda x: x[2]), "max", max((x for x in SETTLE if x[2] is not None), key=lambda x: x[2]), "n", len(SETTLE))
    elif 2497 <= f <= 2613:
        pass                                        # the stamp grip is keyed below
    elif f % 8 == 0 or f in (1, END):
        desk_hand(f, "R", REST_R + Vector((0.01 * math.sin(f / 47.0), 0, 0)))
# ---- the stamp: one natural hammer-fist orientation (neutral wrist); the hand only translates (pick up, raise, slam,
# lift, put back); the stamp is attached to the fist by the relation measured at the slam frame, so it stays upright,
# stays in the hand, and lands exactly on the cheque
SLAM = 2545
STAMP_PATH = {}
for f in range(2496, 2616):
    fs(f); STAMP_PATH[f] = Vector(STAMP.matrix_world.translation)
STS_W = STAMP_PATH[SLAM]
d_ = Vector((0.45, -0.89, 0.0)).normalized(); n_ = Vector((0.89, 0.45, 0.0)).normalized()
C_ = STS_W + Vector((0, 0, 0.095))
# v002 (finger scan): the closed "wrap_grip" fist put the fingers through the stamp's knob (r 24 mm, z 0.074-0.115).
# A grip fitted to the knob instead (barwrap.py): vertical axis through the knob centre, index side up (hammer fist).
STP_POSE = bar_pose_name(AG, "R", 0.024)[0]
pose_grip(AG, "R", SLAM, C_, (0, 0, 1), d_, 0.024, L=0.021, avoid=[STAMP], pole=C_ + Vector((-0.5, 0.35, -0.25)))
fs(SLAM); M_SLAM = CA.PB["IK_hand.R"].matrix.copy()
for f in range(2508, 2605, 2):
    CA.key_world("IK_hand.R", f, Matrix.Translation(STAMP_PATH[f] - STS_W) @ M_SLAM)
    key_pole(CA, "R", f, STAMP_PATH[f] + Vector((0, 0, 0.085)) + Vector((-0.5, 0.35, -0.25)))
fs(SLAM); _SQ = {pb.name: pb.rotation_quaternion.copy() for pb in AG.pose.bones if pb.name.startswith("finger") and pb.name.endswith(".R")}
for f in (2508, 2604): _key(AG, "R", _SQ, f, 1.0)           # the fingers refitted on the knob at the slam
# v002 (finger scan): the fingers closed from the desk pose straight into the grip while the hand arrived, sweeping
# through the knob (pick-up and put-down). Now the hand arrives / leaves OPEN, 5 cm off the knob on its palm side.
_op_, _oa_ = _RT[("Agent", "R")][0], _RT[("Agent", "R")][1]
_OPN = dict(_op_); _OPN.update({b: _oa_[b] for b in _oa_ if b.startswith("finger1-")})
fs(SLAM); _out = W(AG, "wrist.R").translation - C_; _out.z = 0; _out.normalize()
for f, fp in ((2502, 2508), (2610, 2604)):
    off = STAMP_PATH[fp] - STS_W + _out * 0.05 + Vector((0, 0, 0.02))
    CA.key_world("IK_hand.R", f, Matrix.Translation(off) @ M_SLAM)
    key_pole(CA, "R", f, STAMP_PATH[fp] + Vector((0, 0, 0.085)) + Vector((-0.5, 0.35, -0.25)))
for f in (2502, 2504, 2608, 2610): _key(AG, "R", _OPN, f, 1.0)
apply_pose(AG, "R", "desk_rest", 2496); apply_pose(AG, "R", "desk_rest", 2614)
fs(SLAM); R_ST = W(AG, "wrist.R").inverted() @ Matrix.Translation(STS_W)
log("stamp grip: wrist to handle at the slam (m)", round((W(AG, 'wrist.R').translation - C_).length, 3), "target was", round((d_ * 0.07 + n_ * 0.03).length, 3))
GAPS = []
STAMP.rotation_mode = 'QUATERNION'
for f in range(2508, 2605):
    fs(f); M = W(AG, "wrist.R") @ R_ST
    loc_, q_, _ = M.decompose()
    STAMP.location = loc_; STAMP.rotation_quaternion = q_
    STAMP.keyframe_insert("location", frame=f); STAMP.keyframe_insert("rotation_quaternion", frame=f)
    GAPS.append((f, round((loc_ - STAMP_PATH[f]).length * 1000, 1)))
STAMP.rotation_quaternion = (1, 0, 0, 0); STAMP.location = ST0
for f in (1, 2507, 2605, END):
    STAMP.keyframe_insert("rotation_quaternion", frame=f); STAMP.keyframe_insert("location", frame=f)
log("stamp deviation from plan (mm), worst", max(GAPS, key=lambda g: g[1]), "slam", [g for g in GAPS if g[0] == SLAM])
for nm_ in ("Doc", "Rick", "Agent"):
    rf_ = [x for x in REFIT if x[0] == nm_]
    if rf_: log("grip refit", nm_, "n", len(rf_), "min skin gap mm", round(min(x[3] for x in rf_) * 1000, 1), "max", round(max(x[3] for x in rf_) * 1000, 1))
RK_FACE = WO + Vector((0, 0, 1.2))
for f, tgt in ((1, RK_FACE), (2320, RK_FACE), (2340, CQ1), (2400, RK_FACE), (2500, STAMP.location), (2530, CQ1), (2560, RK_FACE), (2610, CQ1), (2700, RK_FACE), (END, RK_FACE)):
    look_at(CA, f, Vector(tgt), limit=(60, 40))
for f, sm, br in ((1, 0.6, 0.4), (2250, 0.7, 0.4), (2300, 0.1, 0.0), (2400, 0.1, 0.0), (2500, -0.2, -0.7), (2560, -0.3, -0.8), (2700, 0.0, -0.3), (END, 0.0, -0.3)):
    key_face(AG, f, smile=sm, jaw=0.0, brow=br, squint=0.1)
blinks(AG, [2080, 2190, 2350, 2450, 2580, 2660, 2760])
EYE_AG = AGC + Vector((0, 0, 1.25))
for f, tgt, base in ((DREAM1, EYE_AG, (0, 0)), (2340, CQ1, (0, 0)), (2420, CQ1, (0, 0)), (2470, EYE_AG, (0, 0)), (2530, STS + Vector((0, 0, 0.2)), (0, 0)),
                     (2560, CQ1, (0, 0)), (2650, CQ2, (0, 0)), (2700, EYE_AG, (0, 0)), (2760, Vector((OX, OY + 0.3, 1.0)), (8, 0)), (2790, Vector((OX, OY + 0.3, 1.0)), (-8, 0)), (2820, Vector((OX, OY + 0.3, 1.0)), (6, 0)), (END, Vector((OX, OY + 0.3, 1.0)), (0, 0))):
    look_at(CR, f, Vector(tgt), limit=(60, 45), base=base)
for f, sm, jw, br, sq in ((DREAM1 + 10, 0.8, 0.1, 0.5, 0.1), (2350, 0.9, 0.1, 0.7, 0.0), (2420, 0.6, 0.0, 0.3, 0.0), (2460, -0.4, 0.1, -0.5, 0.0),
                          (2494, -0.6, 0.0, -0.8, 0.1), (2545, -0.4, 0.25, 0.9, 0.0), (2570, -0.7, 0.05, -0.6, 0.2), (2700, -0.8, 0.0, -0.9, 0.3),
                          (2780, -0.7, 0.05, -0.4, 0.5), (END, -0.75, 0.0, -0.4, 0.55)):
    key_face(RK, f, smile=sm, jaw=jw, brow=br, squint=sq)
blinks(RK, [2330, 2430, 2546, 2620, 2690])
blinks(RK, [2790, 2840])
# dream light -> office light; the gold drapes sink as reality returns
GOLD = (1.0, 0.68, 0.3); NEUT = (1.0, 0.96, 0.9)
for nm in ("L_off_key", "L_off_fill", "L_off_top"):
    ld = O[nm].data; e0 = ld.energy
    for f, c_, e in ((1, GOLD, e0 * 1.6), (DREAM1, GOLD, e0 * 1.6), (DREAM1 + 30, NEUT, e0), (END, NEUT, e0)):
        ld.color = c_; ld.energy = e; ld.keyframe_insert("color", frame=f); ld.keyframe_insert("energy", frame=f)
OLM = bpy.data.materials["off_lamp"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"]
key_val(OLM, ((1, (1.0, 0.7, 0.3, 1)), (DREAM1, (1.0, 0.7, 0.3, 1)), (DREAM1 + 30, (1.0, 0.97, 0.9, 1)), (END, (1.0, 0.97, 0.9, 1))))
N_GOLD = bpy.context.scene["N_GOLD"]
for k in range(N_GOLD):
    o = O["OffGold%02d" % k]
    for f, z in ((1, 1.6), (DREAM1 + 2 * k, 1.6), (DREAM1 + 45 + 2 * k, -1.75), (END, -1.75)):
        o.location.z = z; o.keyframe_insert("location", frame=f)
light("L_off_rim", 'AREA', (OX + 0.9, OY - 2.0, 2.4), 260, (0.75, 0.85, 1.0), size=1.2, rot=(math.radians(-55), 0, math.radians(20)), coll="OFFICE")
light("L_off_rim2", 'AREA', (OX - 0.8, OY + 2.3, 2.4), 200, (1.0, 0.85, 0.7), size=1.2, rot=(math.radians(55), 0, math.radians(200)), coll="OFFICE")
# the money rain in the office: linked banknotes tumble down round Rick (never through him, the chair, the desk or the agent),
# land on the floor, then a gust sucks them up and out through the open west window when the dream ends
NOTE_ME = bpy.data.meshes["note"]
rnd = random.Random(33)
def blocked(x, y):
    if (Vector((x, y)) - WO.to_2d()).length < 0.75: return True
    if not (y < OY - 0.6 or (abs(x - OX) > 1.6 and x > OX - 1.6 and y < OY + 1.5)): return True     # keep clear of the camera's path
    if (Vector((x, y)) - AGC.to_2d()).length < 0.65: return True
    if OX - 0.85 < x < OX + 0.85 and OY + 0.1 < y < OY + 1.0: return True
    return False
WIN = Vector((OX - 3.3, OY, 1.7))
for k in range(200):
    while True:
        a_ = rnd.uniform(0, 6.28); r_ = rnd.uniform(0.8, 2.6)
        x1, y1 = WO.x + r_ * math.cos(a_), WO.y + 0.4 + r_ * math.sin(a_)
        if not blocked(x1, y1) and abs(x1 - OX) < 2.9 and abs(y1 - OY) < 2.6: break
    o = bpy.data.objects.new("Note%03d" % k, NOTE_ME); bpy.data.collections["OFFICE"].objects.link(o)
    f0 = JUMP_DREAM + 15 + int(rnd.uniform(0, 190)); dur = int(rnd.uniform(110, 170))
    z0 = 3.6; o.rotation_mode = 'XYZ'
    spin = (rnd.uniform(-6, 6), rnd.uniform(-6, 6), rnd.uniform(-3, 3))
    o.location = (x1, y1, z0); o.keyframe_insert("location", frame=1)     # waits above the ceiling, rains down through it
    vis(o, 1, True)
    last = None
    for i in range(6):
        u = i / 5.0; f = f0 + int(dur * u)
        if f > DREAM1: break
        sway = 0.25 * math.sin(u * 7 + k) * (1 - u)
        o.location = (x1 + sway, y1 + 0.2 * math.cos(u * 5 + k) * (1 - u), z0 + (0.004 - z0) * u)
        o.rotation_euler = (spin[0] * u * (1 - u) * 4, spin[1] * u * (1 - u) * 4, spin[2] * u)
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f); last = f
    # the gust: up over the heads (z 2.6) and out through the window
    g0 = max((last or DREAM1) + 1, DREAM1 + int(rnd.uniform(0, 18)))
    o.keyframe_insert("location", frame=g0); o.keyframe_insert("rotation_euler", frame=g0)
    o.location = (o.location.x * 0.5 + WIN.x * 0.5 + 0.6, o.location.y * 0.5 + WIN.y * 0.5, 2.6); o.rotation_euler = (rnd.uniform(-3, 3), rnd.uniform(-3, 3), 0)
    o.keyframe_insert("location", frame=g0 + 22); o.keyframe_insert("rotation_euler", frame=g0 + 22)
    o.location = (WIN.x - 1.2, WIN.y + rnd.uniform(-0.5, 0.5), WIN.z + rnd.uniform(-0.4, 0.5))
    o.keyframe_insert("location", frame=g0 + 40)
    vis(o, g0 + 42, False)
log("notes ok")

# character meshes: no deformation/object motion blur (it ghosted the rigs); camera and prop blur stay on
for r in (RK, DR, AG):
    for c in r.children:
        if c.type == 'MESH': c.cycles.use_motion_blur = False
# ================================================================== camera, checks, save
exec(open(HERE + "/02c_camera.py").read())
sc.frame_start, sc.frame_end = 1, END
_nb = 0
for r in (RK, DR, AG):
    cf = {f_ for n_, f_ in CUTS if n_ == r.name}
    for fc in iter_fcurves(r.animation_data.action):
        if "hide" in fc.data_path: continue
        for kp in fc.keyframe_points:
            want = 'CONSTANT' if int(round(kp.co.x)) in cf else 'BEZIER'
            if kp.interpolation != want: kp.interpolation = want; _nb += 1
        fc.update()
log("v002 interpolation: keys set back to BEZIER", _nb, "relocation keys kept CONSTANT", sorted(CUTS))
for r in (RK, DR, AG):
    quat_continuity(r)
fs(200); bb = [BLK.matrix_world @ Vector(c) for c in BLK.bound_box]
log("blanket f200 y", round(min(v.y for v in bb), 2), round(max(v.y for v in bb), 2), "z", round(min(v.z for v in bb), 2), round(max(v.z for v in bb), 2),
    "rick knee", tuple(round(x, 2) for x in Wh(RK, "lowerleg01.L")))
json.dump(dict(fps=60, end=END, beats=[dict(beat=k, frame=v) for k, v in B.items()]), open(os.path.join(os.path.dirname(HERE), "beats.json"), "w"), indent=1)
open(os.path.join(os.path.dirname(HERE), "review", "animate_log.txt"), "w").write("\n".join(LOG))
if VO:
    se = sc.sequence_editor or sc.sequence_editor_create()
    strips = se.strips if hasattr(se, "strips") else se.sequences
    for st in list(strips): strips.remove(st)
    strips.new_sound("VO", VO, channel=1, frame_start=1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("ANIMATE_DONE", OUT)
