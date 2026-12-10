import bpy, sys, math, os, random, bmesh
from mathutils import Vector, Matrix, Euler, Quaternion
R_ = math.radians
P = "/home/user/Muhammed/blender/pipeline/"
exec(open(P + "anim_lib.py").read()); exec(open(P + "hand_poses.py").read())
sys.path.insert(0, os.path.abspath("scripts")); from beats import W, END
out = sys.argv[sys.argv.index("--") + 1]
ARGS = sys.argv[sys.argv.index("--") + 2:]
sc = bpy.context.scene; OB = bpy.data.objects
RAFT = OB["Raft"]; DECK = sc["DECK"]
OB['Sea'].modifiers['Ocean'].resolution = 10
def ground_z(x, y): return DECK
random.seed(11)
# ============================================================ helpers
def key_obj(o, f, loc=None, rot=None, scale=None, interp=None):
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_euler = [R_(a) for a in rot]; o.keyframe_insert("rotation_euler", frame=f)
    if scale is not None: o.scale = scale if hasattr(scale, "__len__") else (scale,)*3; o.keyframe_insert("scale", frame=f)
def all_fcurves(idblock):
    ad = idblock.animation_data
    if not ad or not ad.action: return []
    a = ad.action
    if hasattr(a, "fcurves") and len(getattr(a, "fcurves", [])): return list(a.fcurves)
    out = []
    for l in getattr(a, "layers", []):
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out
def const_interp(o, path):
    for fc in all_fcurves(o):
        if fc.data_path == path:
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
VIS = []
def vis(o, ranges):
    """ranges: list of (on, off) frames; visible in [on, off)"""
    objs = [o] + [c for c in o.children_recursive]
    for ob in objs:
        if ob.type not in ('MESH', 'CURVE', 'LIGHT', 'VOLUME'): continue
        ob.hide_render = True; ob.hide_viewport = True
        ob.keyframe_insert("hide_render", frame=1); ob.keyframe_insert("hide_viewport", frame=1)
        for a, b in ranges:
            ob.hide_render = False; ob.hide_viewport = False
            ob.keyframe_insert("hide_render", frame=a); ob.keyframe_insert("hide_viewport", frame=a)
            ob.hide_render = True; ob.hide_viewport = True
            ob.keyframe_insert("hide_render", frame=b); ob.keyframe_insert("hide_viewport", frame=b)
        for p in ("hide_render", "hide_viewport"): const_interp(ob, p)
def mat(name, col, rough=0.5, metal=0.0, sss=0.0, emit=None, es=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (0.5, 0.2, 0.1)
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = es
    return m
def link(o): sc.collection.objects.link(o); return o
def poly_tube(name, pts, radius, material, res=6):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = 2; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts): p.co = (*c, 1)
    o = link(bpy.data.objects.new(name, cu)); cu.materials.append(material)
    bpy.context.view_layer.objects.active = o
    for s in bpy.context.selected_objects: s.select_set(False)
    o.select_set(True); bpy.ops.object.convert(target='MESH'); bpy.ops.object.shade_smooth()
    return o

# ============================================================ characters
rig = OB["Sailor"]; Rg = Rig(rig); H = Human(Rg)
resc = OB["Rescuer"]; Rr = Rig(resc); Hr = Human(Rr)
def set_pole(Rx, name, p, f):
    pb = Rx.PB[name]; pb.location = Rx.rest(name).to_3x3().inverted() @ (p - Rx.BN[name].head_local); pb.keyframe_insert("location", frame=f, group=name)
SX = 0.0; SY = -0.25     # sailor kneeling spot (raft space); faces -Y
def kneel(f, h=0.44, lean=8, twist=0, side=0, head=(8, 0), x=SX, y=SY, yaw=0):
    """seiza (h~0.44) .. tall kneel (h~0.62). knees on the deck ~0.35 in front of the hips"""
    H.key_root(f, Vector((x, y, DECK + h)), yaw=yaw, flex=lean * 0.5, side=side)
    H.key_spine(f, flex=lean, twist=twist, side=side * 0.5, head=head)
    for s, sx in (("L", 1), ("R", -1)):
        H.key_foot(s, f, Vector((x + 0.12 * sx, y + 0.14)), yaw, lift=0.03 - H.ankle[s].z, pitch=-75)
        set_pole(Rg, "Pole_knee." + s, Vector((x + 0.13 * sx, y - 1.0, DECK + 0.1)), f)
def hand(s, f, W_, d, n, pole=None, Hx=None):
    Hx = Hx or H; sx = 1 if s == "L" else -1
    if pole is None: pole = Vector((W_.x + 0.7 * sx, W_.y + 0.5, W_.z - 0.35))
    Hx.key_hand(s, f, Vector(W_), Vector(d), Vector(n), pole=Vector(pole))
def face(f, jaw=0.0, brow=0.0, lid=0.0, low=0.0, Rx=None):
    Rx = Rx or Rg
    Rx.key_rot("jaw", f, [("X", jaw)])
    for s in "LR":
        Rx.key_rot("oculi02." + s, f, [("X", brow)])
        Rx.key_rot("orbicularis03." + s, f, [("X", lid)])
        Rx.key_rot("orbicularis04." + s, f, [("X", low)])
def blink(f, lid=0.0, Rx=None):
    Rx = Rx or Rg
    for s in "LR":
        Rx.key_rot("orbicularis03." + s, f, [("X", lid)]); Rx.key_rot("orbicularis03." + s, f + 4, [("X", -24)]); Rx.key_rot("orbicularis03." + s, f + 9, [("X", lid)])
def pinch_point(side):
    pb = rig.pose.bones
    return rig.matrix_world @ ((pb["finger1-3." + side].tail + pb["finger2-3." + side].tail) / 2)
def hand_mat(side):
    return rig.matrix_world @ rig.pose.bones["wrist." + side].matrix

# ============================================================ props built here
steel = mat("Steel", (0.62, 0.6, 0.58), rough=0.3, metal=1.0)
rust = mat("RustSteel", (0.45, 0.3, 0.2), rough=0.45, metal=0.8)
# spring coil (along +X, length 0.07)
pts = [(0.07 * t / 400, 0.011 * math.cos(t * 2 * math.pi * 9 / 400), 0.011 * math.sin(t * 2 * math.pi * 9 / 400)) for t in range(401)]
coil = poly_tube("Spring", pts, 0.0009, steel)
# wire: straight -> hook (shape key), along +X, 0.12 long, same point count
N_ = 120
def hook_pts(u):
    P_ = []
    for i in range(N_):
        s = i / (N_ - 1) * 0.12
        if s < 0.07 or u == 0: P_.append((s, 0, 0)); continue
        a = (s - 0.07) / 0.05 * math.pi * 1.15 * u          # bend into a J
        r = 0.05 / (math.pi * 1.15 * max(u, 1e-3))
        P_.append((0.07 + r * math.sin(a), 0, -(r - r * math.cos(a))))
    return P_
wire = poly_tube("Hook", hook_pts(0), 0.0009, steel)
hk = poly_tube("HookTmp", hook_pts(1), 0.0009, steel)
wire.shape_key_add(name="Basis"); sk = wire.shape_key_add(name="hook")
for v, v2 in zip(sk.data, hk.data.vertices): v.co = v2.co
bpy.data.objects.remove(hk, do_unlink=True)
# eyelet loop at the shank end so it reads as a hook
# fishing line: 2-point curve hooked to empties
lineA = link(bpy.data.objects.new("LineA", None)); lineB = link(bpy.data.objects.new("LineB", None))
cu = bpy.data.curves.new("Line", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0012
sp = cu.splines.new('POLY'); sp.points.add(1); sp.points[0].co = (0, 0, 0, 1); sp.points[1].co = (1, 0, 0, 1)
line = link(bpy.data.objects.new("Line", cu)); cu.materials.append(mat("LineMat", (0.85, 0.8, 0.65), rough=0.6))
for i, e in enumerate((lineA, lineB)):
    hm = line.modifiers.new("hook%d" % i, 'HOOK'); hm.object = e; hm.vertex_indices_set([i])
# tin-lid blade
bm = bmesh.new(); vs = [bm.verts.new(c) for c in ((0, -0.012, 0), (0.11, 0, 0), (0, 0.014, 0), (-0.03, 0.0, 0))]
bm.faces.new(vs); me = bpy.data.meshes.new("Blade"); bm.to_mesh(me); bm.free()
blade = link(bpy.data.objects.new("Blade", me)); sol = blade.modifiers.new("s", 'SOLIDIFY'); sol.thickness = 0.0012; me.materials.append(steel)
# meat strips
flesh = mat("TunaFlesh", (0.62, 0.08, 0.07), rough=0.35, sss=0.3)
def strip_obj(name):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = name; o.scale = (0.2, 0.045, 0.012)
    bpy.ops.object.transform_apply(scale=True)
    sd = o.modifiers.new("sub", 'SUBSURF'); sd.levels = 2; sd.render_levels = 2
    o.data.materials.append(flesh); bpy.ops.object.shade_smooth(); return o
STR = [strip_obj("Strip%d" % i) for i in range(8)]
sharkmeat = strip_obj("SharkMeat"); sharkmeat.data.materials[0] = mat("SharkFlesh", (0.85, 0.62, 0.55), rough=0.4, sss=0.3)
# spray droplets for the tin blows
water_mat = mat("Droplet", (0.7, 0.85, 1.0), rough=0.05); water_mat.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 1.0
DROPS = []
for i in range(3):
    bm = bmesh.new()
    for j in range(60):
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=random.uniform(0.004, 0.012), matrix=Matrix.Translation((0, 0, 0)))
    me = bpy.data.meshes.new("Spray%d" % i); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new("Spray%d" % i, me)); me.materials.append(water_mat); DROPS.append(o)

# ============================================================ object handles
torch = OB["Torch"]; can = OB["WaterCan"]; smallf = OB["SmallFish"]; tuna = OB["Tuna"]; shark = OB["Shark"]
gull = OB["Gull"]; gullf = OB["GullFly"]; ship = OB["Ship"]; boat = OB["Boat"]; torp = OB["Torpedo"]
can_handle = OB["pCylinder6_lambert1_0"]; torch_body = OB["light_0"]
for o in (torch, can, smallf, tuna, shark, gull, gullf, coil, wire, blade, sharkmeat, *STR, *DROPS, lineA, lineB, line):
    o.parent = RAFT
for o in (torch, can, smallf, tuna, shark, gull, gullf): o.rotation_mode = 'XYZ'
def nla(arm, clips):
    """clips: (action_name, start_frame, repeat, speed) sequential"""
    ad = arm.animation_data_create(); ad.action = None
    for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
    for i, (an, f0, rep, spd) in enumerate(clips):
        tr = ad.nla_tracks.new(); a = bpy.data.actions[an]
        st = tr.strips.new("%s_%d" % (an, i), int(f0), a)
        if hasattr(st, "action_slot") and len(a.slots): st.action_slot = a.slots[0]
        st.scale = 1.0 / spd; st.repeat = rep
        st.extrapolation = 'NOTHING' if i else 'HOLD_FORWARD'
        st.blend_type = 'REPLACE'
        if i: st.blend_in = 4
    return ad
def strip_root(an):
    a = bpy.data.actions[an]
    for l in a.layers:
        for st_ in l.strips:
            for cb in st_.channelbags:
                for fc in list(cb.fcurves):
                    if 'pose.bones' in fc.data_path and 'root' in fc.data_path.lower(): cb.fcurves.remove(fc)
for an in ("Swimming", "Biting", "Circling", "Armature|Action", "ArmatureAction.006"): strip_root(an)
SHARM = [c for c in shark.children_recursive if c.type == 'ARMATURE'][0]
TUARM = [c for c in tuna.children_recursive if c.type == 'ARMATURE'][0]
GFARM = [c for c in gullf.children_recursive if c.type == 'ARMATURE'][0]
for a in (SHARM, TUARM, GFARM):
    if a.animation_data: a.animation_data.action = None
ATT = []     # (obj, mode, f0, f1, data) baked at the end
def attach(o, side, f0, f1):
    ATT.append((o, "hand", f0, f1, side))


POST = []
def ikh_move(side, f, delta_world):
    pb = rig.pose.bones["IK_hand." + side]; R3 = rig.matrix_world.inverted().to_3x3()
    pb.location = pb.location + rig.data.bones["IK_hand." + side].matrix_local.to_3x3().inverted() @ (R3 @ delta_world)
    pb.keyframe_insert("location", frame=f, group=pb.name)
def drive_pinch(side, frames, target_fn, it=3):
    for f in frames:
        for _ in range(it):
            sc.frame_set(f); e = target_fn(f) - pinch_point(side)
            if e.length < 0.002: break
            ikh_move(side, f, e)
def bake_follow(o, frames, mat_fn):
    """key o's world matrix = mat_fn(f) for each frame (o parented to RAFT)"""
    for f in frames:
        sc.frame_set(f); M = mat_fn(f)
        o.matrix_world = M; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        if o.scale.length > 0: o.keyframe_insert("scale", frame=f)
def bake_attach(o, side, f0, f1, step=1):
    sc.frame_set(f0); off = hand_mat(side).inverted() @ o.matrix_world
    bake_follow(o, list(range(f0, f1 + 1, step)) + ([f1] if (f1 - f0) % step else []), lambda f: hand_mat(side) @ off)
def hold_ik(side, f_from, frames, wob=0.0):
    pb = rig.pose.bones["IK_hand." + side]; sc.frame_set(f_from); l0, q0 = pb.location.copy(), pb.rotation_quaternion.copy()
    for f in frames:
        pb.location = l0 + Vector((0, wob * math.sin(f * 0.21), wob * math.cos(f * 0.17))); pb.rotation_quaternion = q0
        pb.keyframe_insert("location", frame=f, group=pb.name); pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)
def ease(a, b, u): u = max(0, min(1, u)); u = u * u * (3 - 2 * u); return a + (b - a) * u

# ============================================================ B1 + B2: spring -> hook  (frames 1 .. 468)
TC = Vector((-0.06, SY - 0.48, DECK + 0.64))            # torch centre in front of the chest; lens to -X (his right), tail to +X
key_obj(torch, 1, loc=TC + Vector((0, 0, -0.037)), rot=(0, 0, 0))
kneel(1, lean=14, head=(24, 4)); kneel(120, lean=16, head=(26, 0)); kneel(218, lean=14, head=(22, -3))
face(1, jaw=4, brow=14, lid=4); face(70, jaw=8, brow=18, lid=6); face(150, jaw=2, brow=10, lid=2); blink(185, 2)
for s_ in "LR": apply_pose(rig, s_, "relaxed", 1)
sc.frame_set(1)
print("GRIP torch", grip_object(rig, "R", 1, torch_body, TC + Vector((-0.03, 0.0, -0.036)), Vector((0, -0.25, 1.0))))
hold_ik("R", 1, (50, 100, 150, 194), wob=0.003)
for f in (1, 196): apply_pose(rig, "L", "pinch", f)
def torch_axis():  return (torch.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
def torch_tail():  return torch.matrix_world @ Vector((0.12, 0, 0.037))
PULL = [(1, 0.004), (40, 0.03), (80, 0.06), (110, 0.085), (150, 0.14), (196, 0.15)]
def pull_dx(f):
    for (fa, a), (fb, b) in zip(PULL, PULL[1:]):
        if fa <= f <= fb: return ease(a, b, (f - fa) / (fb - fa))
    return PULL[-1][1]
for f, dx in PULL:
    hand("L", f, Vector((TC.x + 0.12 + dx + 0.07, TC.y + 0.03, TC.z - 0.02)), (-0.9, 0.0, 0.3), (-0.2, 0.3, -0.9))
# torch released by the right hand at 198 -> lands on the deck by 220
apply_pose(rig, "R", "open_alarm", 200)
hold_ik("R", 194, (200,))
LP = TC + Vector((0.04, 0.0, 0.05))
hand("R", 228, LP + Vector((-0.12, 0.03, -0.02)), (0.9, 0.0, 0.3), (0.2, 0.3, -0.9)); apply_pose(rig, "R", "pinch", 228)
hand("L", 228, LP + Vector((0.12, 0.03, -0.02)), (-0.9, 0.0, 0.3), (-0.2, 0.3, -0.9))
hand("R", 262, LP + Vector((-0.14, 0.03, -0.02)), (0.9, 0.0, 0.3), (0.2, 0.3, -0.9))
hand("L", 262, LP + Vector((0.15, 0.03, -0.02)), (-0.9, 0.0, 0.3), (-0.2, 0.3, -0.9))
hold_ik("L", 262, (300, 340))
kneel(262, lean=16, head=(28, 0)); face(240, jaw=0, brow=22, lid=-4, low=10); face(300, jaw=3, brow=24, lid=-6, low=12)
wsk = wire.data.shape_keys.key_blocks["hook"]
wsk.value = 0; wsk.keyframe_insert("value", frame=270); wsk.value = 1; wsk.keyframe_insert("value", frame=336)
BEND_F = list(range(270, 341, 10))
for f in BEND_F: hand("R", f, LP + Vector((-0.14, 0.03, -0.02)), (0.9, 0.0, 0.3), (0.2, 0.3, -0.9))
hand("R", 362, Vector((-0.12, SY - 0.26, DECK + 0.53)), (0, -0.7, -0.7), (0, 0.2, -1)); apply_pose(rig, "R", "pinch", 340); apply_pose(rig, "R", "relaxed", 362)
hand("L", 362, LP + Vector((0.06, -0.04, 0.1)), (-0.6, -0.6, 0.5), (-0.2, 0.6, -0.7))
hand("L", 400, LP + Vector((0.04, -0.08, 0.12)), (-0.6, -0.6, 0.5), (-0.2, 0.6, -0.7))
face(360, jaw=6, brow=4, lid=6, low=0); blink(380, 6)
kneel(400, h=0.5, lean=10, head=(10, 5)); kneel(440, h=0.55, lean=24, head=(4, 0)); kneel(470, h=0.55, lean=20, head=(14, 0))
hand("L", 422, Vector((0.32, SY + 0.02, DECK + 0.92)), (0.2, -0.3, 0.9), (0.9, 0, 0.1))
hand("L", 440, Vector((0.18, SY - 0.62, DECK + 0.62)), (0, -1, 0.1), (0.1, 0, -1))
apply_pose(rig, "L", "pinch", 436); apply_pose(rig, "L", "wrap_grip", 446)
hand("L", 470, Vector((0.16, SY - 0.5, DECK + 0.55)), (0, -1, -0.2), (0.3, 0, -1))
face(430, jaw=10, brow=8, lid=10)
HOOK_REL = 440
def post_b12():
    bake_attach(torch, "R", 1, 198, step=2)
    sc.frame_set(198); M200 = torch.matrix_world.copy()
    key_obj(torch, 220, loc=Vector((-0.55, SY - 0.15, DECK)), rot=(0, 0, 62)); key_obj(torch, 228, loc=Vector((-0.6, SY - 0.12, DECK)), rot=(0, 0, 70))
    drive_pinch("L", [f for f, _ in PULL], lambda f: torch_tail() + torch_axis() * pull_dx(f))
    def coil_m(f):
        Lp = pinch_point("L")
        if f <= 226:
            ax = torch_axis() if f <= 198 else ((M200.to_3x3() @ Vector((1, 0, 0))).normalized())
            rot = ax.to_track_quat('X', 'Z').to_matrix().to_4x4()
            return Matrix.Translation(Lp) @ rot @ Matrix.Translation((-0.07, 0, 0))
        Rp = pinch_point("R"); d = Lp - Rp
        rot = d.normalized().to_track_quat('X', 'Z').to_matrix().to_4x4()
        return Matrix.Translation(Rp) @ rot @ Matrix.Diagonal((d.length / 0.07, 1, 1, 1))
    drive_pinch("R", [228, 262], lambda f: pinch_point("L") + (pinch_point("R") - pinch_point("L")).normalized() * (0.07 if f == 228 else 0.12))
    bake_follow(coil, range(1, 263), coil_m)
    def wire_m(f):
        Lp = pinch_point("L"); Rp = pinch_point("R"); d = Rp - Lp
        return Matrix.Translation(Lp) @ d.normalized().to_track_quat('X', 'Z').to_matrix().to_4x4()
    bake_follow(wire, range(262, 271), wire_m)
    bake_attach(wire, "L", 270, HOOK_REL)
    def tip_world(f):
        u = max(0, min(1, (f - 270) / 66)); u = u * u * (3 - 2 * u)
        return wire.matrix_world @ Vector(hook_pts(u)[-1])
    drive_pinch("R", BEND_F, tip_world)
POST.append(post_b12)

# ============================================================ fish wiggle (Simple Deform bend keyed)
def wiggle(root, frames, amp=25, period=14, axis='Z'):
    meshes = [c for c in root.children_recursive if c.type == 'MESH']
    for m_ in meshes:
        md = m_.modifiers.new("wiggle", 'SIMPLE_DEFORM'); md.deform_method = 'BEND'; md.deform_axis = axis; md.angle = 0
        for f in frames:
            md.angle = R_(amp * math.sin(2 * math.pi * f / period)); m_.keyframe_insert('modifiers["wiggle"].angle', frame=f)
def settle_z(o, f, z=DECK):
    sc.frame_set(f); mn = 9
    for c in o.children_recursive:
        if c.type == 'MESH':
            for v in c.bound_box: mn = min(mn, (c.matrix_world @ Vector(v)).z)
    o.location.z += (z - RAFT.matrix_world.translation.z) - mn + RAFT.matrix_world.translation.z if False else (z + RAFT.matrix_world.translation.z - mn)
    o.keyframe_insert("location", frame=f)
def yaw_to(d, fwd=(-1, 0)):
    a = math.degrees(math.atan2(d[1], d[0])) - math.degrees(math.atan2(fwd[1], fwd[0])); return a

# ============================================================ B3 + B4: underwater small fish -> bait -> tuna (468 .. 868)
HOOK_IN = Vector((-0.2, -2.3, -0.02)); BAITP = Vector((-0.15, -2.15, -1.3))
smallf.scale = (1, 1, 1)
SF = [(470, (-1.6, -2.7, -1.55), 90), (500, (-0.95, -2.45, -1.4), 80), (526, (-0.42, -2.26, -1.3), 92), (533, (-0.36, -2.25, -1.28), 92)]
for f, p, yw in SF: key_obj(smallf, f, loc=Vector(p), rot=(0, 0, yw))
wiggle(smallf, range(470, 900, 4), amp=18, period=12, axis='X')
vis(smallf, [(470, 870)])
# tuna
tuna.scale = (1, 1, 1)
TU = [(700, (2.6, -5.0, -3.4)), (760, (1.4, -3.6, -2.4)), (800, (0.5, -2.6, -1.6)), (812, (0.25, -2.35, -1.42)), (826, (-0.02, -2.16, -1.3)),
      (840, (0.0, -1.9, -0.9)), (852, (0.0, -1.6, -0.15)), (860, (0.0, -1.3, 0.55))]
prev = None
for f, p in TU:
    p = Vector(p); d = (p - prev) if prev is not None else Vector((-1, 1, 0)); prev = p
    pitch = -math.degrees(math.atan2(d.z, d.to_2d().length)) * 0.8
    key_obj(tuna, f, loc=p, rot=(pitch, 0, yaw_to(d, (0, -1))))
key_obj(tuna, 868, loc=Vector((0.0, -0.98, DECK)), rot=(0, 90, 90))
key_obj(tuna, 1180, loc=Vector((0.0, -0.98, DECK)), rot=(0, 90, 90))
nla(TUARM, [("Armature|Action", 700, 6, 1.0), ("Armature|Action", 868, 2, 3.0)])
vis(tuna, [(700, 1175)])
def post_b34():
    settle_z(tuna, 868); settle_z(tuna, 1180)
    # hook: released at 440 from the L pinch, arcs into the water at 468, sinks
    sc.frame_set(HOOK_REL); M0 = wire.matrix_world.copy(); p0 = M0.translation.copy()
    rot0 = M0.to_quaternion()
    for f in range(HOOK_REL + 1, 469, 2):
        u = (f - HOOK_REL) / (468 - HOOK_REL); p = p0.lerp(HOOK_IN, u) + Vector((0, 0, 0.45 * math.sin(math.pi * u)))
        wire.matrix_world = Matrix.Translation(p) @ rot0.slerp(Quaternion((0, 1, 0), R_(-90)) , u).to_matrix().to_4x4()
        wire.keyframe_insert("location", frame=f); wire.keyframe_insert("rotation_euler", frame=f)
    hang = Quaternion((0, 1, 0), R_(-90)).to_matrix().to_4x4()   # shank up, bend down
    def hk(f, p, sw=0.0):
        wire.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(R_(sw), 4, 'Y') @ hang
        wire.keyframe_insert("location", frame=f); wire.keyframe_insert("rotation_euler", frame=f)
    for f in range(470, 531, 6): hk(f, HOOK_IN.lerp(BAITP + Vector((-0.05, -0.05, 0.05)), (f - 470) / 60), 6 * math.sin(f * 0.2))
    hk(534, BAITP + Vector((-0.05, -0.05, 0.05)))
    sc.frame_set(534); tipw = wire.matrix_world @ Vector(hook_pts(1)[-1]); rootw = tipw - Vector((0.1, 0, 0.05))
    smallf.matrix_world = Matrix.Translation(rootw) @ Matrix.Rotation(R_(92), 4, 'Z')
    for ff in (533, 534): smallf.keyframe_insert("location", frame=ff); smallf.keyframe_insert("rotation_euler", frame=ff)
    # bite at 534: fish rides the hook from here
    sc.frame_set(534); offF = wire.matrix_world.inverted() @ smallf.matrix_world
    YANK = [(540, BAITP + Vector((0, 0, 0.1))), (552, BAITP + Vector((0.05, 0.25, 0.7))), (566, Vector((0.0, -1.7, 0.4)))]
    for f, p in YANK: hk(f, p, 10)
    for f, p in [(596, Vector((-0.1, -2.05, 0.3))), (604, Vector((-0.12, -2.08, -0.05)))] + [(f, Vector((-0.15, -2.1, -0.05)).lerp(BAITP, (f - 604) / 80) + Vector((0.03 * math.sin(f * .1), 0, 0))) for f in range(612, 690, 8)]:
        hk(f, p, 5 * math.sin(f * 0.13))
    for f in range(690, 827, 8): hk(f, BAITP + Vector((0.03 * math.sin(f * .1), 0, 0.02 * math.sin(f * .07))), 5 * math.sin(f * 0.13))
    bake_follow(smallf, range(534, 827, 2), lambda f: wire.matrix_world @ offF)
    # tuna takes the bait at 826: hook rides the tuna mouth (fish hidden inside the mouth -> small fish hidden at 828)
    sc.frame_set(826); offT = tuna.matrix_world.inverted() @ wire.matrix_world
    bake_follow(wire, range(827, 871, 1), lambda f: tuna.matrix_world @ offT)
POST.append(post_b34)
vis(smallf, [(470, 828)])
vis(wire, [(262, 872)]); vis(coil, [(1, 262)])
vis(line, [(392, 872), (1494, 1862), (2694, 2964)])
# sailor above: holds the line 470..800, jerk at 540, rebait (hands near chest) 566..600, hauls the tuna 800..868
kneel(540, h=0.55, lean=10, head=(20, 0)); kneel(570, h=0.5, lean=18, head=(30, 0)); kneel(620, h=0.55, lean=16, head=(18, 0))
hand("L", 540, Vector((0.18, SY - 0.45, DECK + 0.72)), (0, -1, 0.3), (0.3, 0, -1))
hand("L", 560, Vector((0.16, SY - 0.25, DECK + 0.95)), (0, -0.8, 0.6), (0.3, 0, -1))
hand("L", 600, Vector((0.12, SY - 0.4, DECK + 0.7)), (0, -1, 0.2), (0.3, 0, -1))
hand("L", 790, Vector((0.14, SY - 0.4, DECK + 0.76)), (0, -1, 0.1), (0.3, 0, -1))
for f, (lz, rz, ly, ry) in ((806, (0.92, 0.76, -0.22, -0.38)), (822, (0.76, 0.95, -0.38, -0.2)), (836, (0.95, 0.76, -0.2, -0.38)),
                           (850, (0.76, 0.98, -0.38, -0.18)), (862, (0.98, 0.82, -0.16, -0.3))):
    hand("L", f, Vector((0.12, SY + ly, DECK + lz)), (-0.2, -1, 0.3), (-0.3, 0.2, -1))
    hand("R", f, Vector((-0.12, SY + ry, DECK + rz)), (0.2, -1, 0.3), (0.3, 0.2, -1))
    apply_pose(rig, "L", "wrap_grip", f); apply_pose(rig, "R", "wrap_grip", f)
hand("R", 790, Vector((-0.12, SY - 0.24, DECK + 0.53)), (0, -0.7, -0.7), (0, 0.2, -1)); apply_pose(rig, "R", "relaxed", 790)
kneel(806, h=0.6, lean=-4, head=(20, 0)); kneel(836, h=0.62, lean=-10, head=(14, 0)); kneel(862, h=0.6, lean=-6, head=(24, 0))
face(800, jaw=6, brow=20, lid=-2, low=12); face(860, jaw=12, brow=10, lid=14, low=0)
def post_line():
    def la(f):
        side = "L"
        return Matrix.Translation(pinch_point(side))
    bake_follow(lineA, list(range(392, 873, 2)) + list(range(1494, 1863, 2)) + list(range(2694, 2965, 4)), la)
    bake_follow(lineB, range(392, 873, 2), lambda f: Matrix.Translation(wire.matrix_world.translation))
POST.append(post_line)

# ============================================================ B5: cut strips, dry in the sun (869 .. 1193)
key_obj(blade, 1, loc=Vector((-0.22, -0.84, DECK + 0.245)), rot=(0, 0, 160)); vis(blade, [(866, 2380)])
kneel(880, h=0.48, lean=50, head=(40, 0)); kneel(960, h=0.48, lean=58, head=(44, -6)); kneel(1066, h=0.46, lean=58, head=(42, -10)); kneel(1080, h=0.46, lean=24, head=(20, -10))
TOP = DECK + 0.24
place_hand(rig, "L", 884, (0.2, -0.78, TOP), (0, 0, -1), (-0.3, -1, 0)); apply_pose(rig, "L", "flat_palm", 884)
hold_ik("L", 884, (920, 958))
sc.frame_set(876)
apply_pose(rig, "R", "relaxed", 868)
place_hand(rig, "R", 876, (-0.22, -0.84, DECK + 0.27), (0, 0, -1), (0, -1, 0))
for i, f in enumerate(range(888, 960, 12)):
    place_hand(rig, "R", f, (-0.05 + (0.08 if i % 2 else -0.04), -0.78, TOP + 0.05), (0.3, 0, -1), (1, -0.4, 0))
place_hand(rig, "R", 966, (-0.24, -0.84, DECK + 0.29), (0, 0, -1), (0, -1, 0))
apply_pose(rig, "R", "pinch", 878)
face(884, jaw=2, brow=18, lid=-4, low=10); face(960, jaw=0, brow=14, lid=0, low=6); blink(930, 0)
# strips: on the tuna after the cut, then placed on the deck (left of camera = his right, -X)
for k in range(3):
    s_ = STR[k]; t0 = 968 + 34 * k
    key_obj(s_, 1, loc=Vector((-0.06 + 0.06 * k, -0.8, TOP + 0.01)), rot=(0, 0, 0))
    place_hand(rig, "R", t0, (-0.06 + 0.06 * k, -0.8, TOP + 0.04), (0, 0, -1), (0, -1, 0)); apply_pose(rig, "R", "pinch", t0)
    place_hand(rig, "R", t0 + 22, (-0.36 - 0.09 * k, -0.66, DECK + 0.05), (0, 0, -1), (0, -1, 0))
    apply_pose(rig, "R", "relaxed", t0 + 28)
    vis(s_, [(930 + 10 * k, 2380)])
place_hand(rig, "R", 1080, (-0.15, SY - 0.3, DECK + 0.48), (0, 0, -1), (0, -1, 0))
apply_pose(rig, "L", "relaxed", 1000); hand("L", 1000, Vector((0.12, SY - 0.26, DECK + 0.53)), (0, -0.7, -0.7), (0, 0.2, -1))
face(1090, jaw=0, brow=-6, lid=-12, low=16); face(1160, jaw=2, brow=-4, lid=-8, low=12)
kneel(1160, h=0.46, lean=6, head=(-14, -20))
def post_b5():
    bake_attach(blade, "R", 878, 964)
    sc.frame_set(964); key_obj(blade, 972, loc=Vector((-0.24, -0.84, DECK + 0.245)), rot=(0, 0, 150))
    for k in range(3):
        t0 = 968 + 34 * k
        bake_attach(STR[k], "R", t0, t0 + 22)
        sc.frame_set(t0 + 22); M = STR[k].matrix_world.copy(); p = M.translation
        key_obj(STR[k], t0 + 26, loc=RAFT.matrix_world.inverted() @ Vector((p.x, p.y, DECK + 0.012 + RAFT.matrix_world.translation.z)), rot=(0, 0, 90 + 8 * k))
POST.append(post_b5)

# ============================================================ B6: the gull (1194 .. 1493)
GF = [(1194, (-3, -5.5, 3.6)), (1230, (0.5, -4.6, 3.0)), (1260, (2.2, -3.4, 2.4)), (1290, (1.8, -2.4, 1.7)), (1312, (0.3, -1.5, 1.0)), (1326, (-0.22, -0.88, DECK + 0.05))]
prev = None
for i, (f, p) in enumerate(GF):
    p = Vector(p); nxt = Vector(GF[min(i + 1, len(GF) - 1)][1]); d = (nxt - p) if i < len(GF) - 1 else (p - prev)
    prev = p; key_obj(gullf, f, loc=p, rot=(0, -8 if i < len(GF) - 2 else -25, yaw_to(d)))
nla(GFARM, [("ArmatureAction.006", 1180, 3, 1.4)])
vis(gullf, [(1194, 1327)])
gull.scale = (0.62, 0.62, 0.62)
key_obj(gull, 1327, loc=Vector((-0.22, -0.88, DECK)), rot=(0, 0, 200))
for f, a in ((1336, 0), (1346, 38), (1354, 4), (1362, 40), (1370, 2), (1380, 36), (1390, 0), (1398, -10)):
    key_obj(gull, f, rot=(a, 0, 200 + 0.3 * a))
vis(gull, [(1327, 1494)])
kneel(1300, h=0.46, lean=8, head=(10, 8)); kneel(1380, h=0.46, lean=10, head=(16, 10)); face(1320, jaw=0, brow=12, lid=4, low=6)
kneel(1404, h=0.46, lean=60, head=(50, 6)); face(1400, jaw=10, brow=26, lid=8, low=4)
GC = Vector((-0.22, -0.88, DECK + 0.13))
place_hand(rig, "R", 1380, (-0.2, SY - 0.3, DECK + 0.5), (0, 0, -1), (0, -1, 0))
place_hand(rig, "L", 1380, (0.15, SY - 0.3, DECK + 0.5), (0, 0, -1), (0, -1, 0))
place_hand(rig, "R", 1405, GC + Vector((-0.07, 0.0, 0.0)), (1, 0, 0), (0, -0.5, -1)); apply_pose(rig, "R", "cup_hold", 1405)
place_hand(rig, "L", 1405, GC + Vector((0.07, 0.0, 0.0)), (-1, 0, 0), (0, -0.5, -1)); apply_pose(rig, "L", "cup_hold", 1405)
apply_pose(rig, "R", "open_alarm", 1396); apply_pose(rig, "L", "open_alarm", 1396)
GH = Vector((-0.05, SY - 0.42, DECK + 0.7))
place_hand(rig, "R", 1440, GH + Vector((-0.07, 0, 0)), (1, 0, 0), (0, -0.5, -1)); place_hand(rig, "L", 1440, GH + Vector((0.07, 0, 0)), (-1, 0, 0), (0, -0.5, -1))
place_hand(rig, "R", 1490, GH + Vector((-0.07, 0.02, 0.03)), (1, 0, 0), (0, -0.5, -1)); place_hand(rig, "L", 1490, GH + Vector((0.07, 0.02, 0.03)), (-1, 0, 0), (0, -0.5, -1))
kneel(1440, h=0.46, lean=10, head=(18, 0)); kneel(1490, h=0.46, lean=8, head=(14, 0)); face(1450, jaw=4, brow=24, lid=2, low=10); blink(1470, 2)
def post_b6():
    bake_attach(gull, "R", 1406, 1493)
    for f in range(1410, 1494, 6):   # struggle: small rotations on top of the bake
        sc.frame_set(f); gull.rotation_euler.rotate_axis('Z', R_(8 * math.sin(f * 0.7))); gull.keyframe_insert("rotation_euler", frame=f)
POST.append(post_b6)

# ============================================================ B7 + B8: the shark (1494 .. 1993)
BAIT2 = Vector((0.15, -2.25, -1.35))
bait = STR[7]; vis(bait, [(1494, 1720)])
SHC = Vector((0.7, -1.08, DECK))       # resting centre on the deck (head to -X, toward the camera-left of him)
def head_of(c, yw): return c + Matrix.Rotation(R_(yw), 3, 'Z') @ Vector((-0.95, 0, 0))
SHK = [(1494, (3.4, -7.5, -6.0), None, 0), (1560, (2.2, -5.0, -4.2), None, 0), (1620, (1.3, -3.2, -2.4), None, 0), (1669, (0.95, -2.35, -1.5), None, 0),
       (1700, (1.0, -2.3, -1.25), -90, 12), (1740, (0.95, -2.15, -0.85), -90, 25), (1780, (0.9, -1.95, -0.35), -90, 35), (1805, (0.85, -1.7, 0.3), -80, 40),
       (1830, (0.8, -1.35, DECK + 0.15), -45, 15), (1850, (0.72, -1.12, DECK), -10, 0), (1868, (0.7, -1.08, DECK), 0, 0)]
prev = None
for f, p, yw, pit in SHK:
    p = Vector(p)
    if yw is None:
        d = (p - prev) if prev is not None else Vector((-1, 1, 0.4)); yw = yaw_to(d)
    key_obj(shark, f, loc=p, rot=(0, -pit, yw)); prev = p
for f, yw, dy in ((1890, 4, 0), (1915, 8, 0), (1932, -12, 0.03), (1944, -19, 0.05), (1960, -12, 0.03), (1990, -8, 0.02), (2144, -8, 0.02), (2380, -8, 0.02)):
    key_obj(shark, f, loc=SHC + Vector((0, dy, 0)), rot=(0, 0, yw))
SHEAD = head_of(SHC + Vector((0, 0.02, 0)), -8) + Vector((0, 0, 0.32))
wm_ = bpy.data.materials['Water']; Nw = wm_.node_tree.nodes; Lw = wm_.node_tree.links
emw = next(n for n in Nw if n.type == 'EMISSION'); emw.inputs[0].default_value = (0.10, 0.42, 0.72, 1); emw.inputs[1].default_value = 1.0
nzw = Nw.new('ShaderNodeTexVoronoi'); nzw.inputs['Scale'].default_value = 3.0; rmp = Nw.new('ShaderNodeMapRange'); rmp.inputs[3].default_value = 0.55; rmp.inputs[4].default_value = 1.6
Lw.new(nzw.outputs['Distance'], rmp.inputs[0]); Lw.new(rmp.outputs[0], emw.inputs[1])
vm_ = bpy.data.materials['UnderVolume']; pv_ = next(n for n in vm_.node_tree.nodes if n.type == 'PRINCIPLED_VOLUME')
pv_.inputs['Color'].default_value = (0.04, 0.32, 0.62, 1); pv_.inputs['Density'].default_value = 0.03; pv_.inputs['Absorption Color'].default_value = (0.01, 0.18, 0.45, 1)
print("SHEAD", SHEAD, "attack head", head_of(SHC + Vector((0, 0.05, 0)), -19))
nla(SHARM, [("Swimming", 1494, 3, 1.0), ("Biting", 1655, 1, 1.0), ("Swimming", 1715, 4, 2.4), ("Biting", 1925, 1, 1.4),
            ("Swimming", 1968, 4, 2.4), ("Swimming", 2150, 1, 1.2)])
vis(shark, [(1494, 2380)])
kneel(1494, h=0.55, lean=14, head=(20, 0)); hand("L", 1494, Vector((0.14, SY - 0.4, DECK + 0.76)), (0, -1, 0.1), (0.3, 0, -1)); apply_pose(rig, "L", "wrap_grip", 1494)
hand("R", 1494, Vector((-0.12, SY - 0.24, DECK + 0.53)), (0, -0.7, -0.7), (0, 0.2, -1)); apply_pose(rig, "R", "relaxed", 1494)
hold_ik("L", 1494, (1600, 1690))
face(1600, jaw=0, brow=16, lid=0, low=8); blink(1640, 0)
for f, (lz, rz, ly, ry) in ((1710, (0.92, 0.76, -0.22, -0.38)), (1730, (0.76, 0.95, -0.38, -0.2)), (1752, (0.95, 0.76, -0.2, -0.38)),
                           (1774, (0.76, 0.98, -0.38, -0.18)), (1796, (0.98, 0.78, -0.16, -0.36)), (1818, (0.78, 0.98, -0.36, -0.16)), (1845, (0.98, 0.82, -0.16, -0.3))):
    hand("L", f, Vector((0.12, SY + ly, DECK + lz)), (-0.2, -1, 0.3), (-0.3, 0.2, -1))
    hand("R", f, Vector((-0.12, SY + ry, DECK + rz)), (0.2, -1, 0.3), (0.3, 0.2, -1))
    apply_pose(rig, "L", "wrap_grip", f); apply_pose(rig, "R", "wrap_grip", f)
kneel(1710, h=0.6, lean=-6, head=(20, 0)); kneel(1774, h=0.62, lean=-14, head=(16, 0)); kneel(1845, h=0.6, lean=-8, head=(24, 0))
face(1720, jaw=10, brow=24, lid=-4, low=14); face(1800, jaw=14, brow=26, lid=-2, low=14)
# recoil
kneel(1890, h=0.55, lean=4, head=(20, 10)); kneel(1938, h=0.52, lean=-16, head=(10, 12)); kneel(1990, h=0.5, lean=-6, head=(18, 8))
for f in (1870, 1925):
    hand("L", f, Vector((0.15, SY - 0.28, DECK + 0.55)), (0, -0.7, -0.7), (0, 0.2, -1)); hand("R", f, Vector((-0.15, SY - 0.28, DECK + 0.55)), (0, -0.7, -0.7), (0, 0.2, -1))
    apply_pose(rig, "L", "relaxed", f); apply_pose(rig, "R", "relaxed", f)
for f in (1942, 1985):
    hand("L", f, Vector((0.15, SY - 0.3, DECK + 0.95)), (0.0, -0.3, 1), (0, -1, 0.2), pole=Vector((0.6, SY - 0.1, DECK + 0.55))); hand("R", f, Vector((-0.15, SY - 0.3, DECK + 0.95)), (0.0, -0.3, 1), (0, -1, 0.2), pole=Vector((-0.6, SY - 0.1, DECK + 0.55)))
    apply_pose(rig, "L", "shield", f); apply_pose(rig, "R", "shield", f)
face(1925, jaw=4, brow=10, lid=8); face(1940, jaw=16, brow=-14, lid=24, low=-4); face(1985, jaw=10, brow=-6, lid=16)
def post_b7():
    # bait rides the hook (wire reused, under water), the hook rides the shark mouth after the bite
    def hang(f, p):
        wire.matrix_world = Matrix.Translation(p) @ Quaternion((0, 1, 0), R_(-90)).to_matrix().to_4x4()
        wire.keyframe_insert("location", frame=f); wire.keyframe_insert("rotation_euler", frame=f)
    for f in range(1494, 1670, 8): hang(f, BAIT2 + Vector((0.03 * math.sin(f * .1), 0, 0.03 * math.sin(f * .07))))
    sc.frame_set(1494); bait.matrix_world = wire.matrix_world @ Matrix.Translation((0.02, 0, -0.02)) @ Matrix.Rotation(R_(90), 4, 'Y')
    offB = wire.matrix_world.inverted() @ bait.matrix_world
    bake_follow(bait, range(1494, 1670, 4), lambda f: wire.matrix_world @ offB)
    sc.frame_set(1669); offS = shark.matrix_world.inverted() @ wire.matrix_world
    bake_follow(wire, range(1670, 1862, 2), lambda f: shark.matrix_world @ offS)
    bake_follow(lineB, range(1494, 1863, 2), lambda f: Matrix.Translation(wire.matrix_world.translation))
POST.append(post_b7)
vis(wire, [(262, 872), (1494, 1862)])

# ============================================================ B9: water tin (1994 .. 2343)
CANP = Vector((0.36, -0.44, DECK))
key_obj(can, 1, loc=CANP, rot=(0, 0, -20))
hand("L", 2010, Vector((0.3, SY - 0.22, DECK + 0.62)), (0.3, 0, -0.9), (0, 0.3, -1)); apply_pose(rig, "L", "open_alarm", 2010)
kneel(2040, h=0.5, lean=24, side=-10, twist=-10, head=(26, 20))
face(2040, jaw=6, brow=26, lid=4, low=12)
HANDLE = None
def post_grip_can():
    global HANDLE
    sc.frame_set(2044); bb = [can_handle.matrix_world @ Vector(v) for v in can_handle.bound_box]
    c = sum(bb, Vector()) / 8; top = max(v.z for v in bb); HANDLE = Vector((c.x, c.y, top - 0.01))
    print("GRIP can", grip_object(rig, "L", 2044, can_handle, HANDLE, Vector((0, 0, -1))))
POST.append(post_grip_can)
HX, HY = SHEAD.x + 0.05, SHEAD.y + 0.1
HIT = Vector((SHEAD.x + 0.13, SHEAD.y + 0.12, SHEAD.z - 0.02))
CANPATH = [(2090, (0.28, -0.55, DECK + 0.30)), (2125, (0.06, -0.74, DECK + 0.50)), (2144, tuple(HIT)), (2170, (0.0, -0.76, DECK + 0.48)),
           (2194, tuple(HIT)), (2207, (0.0, -0.78, DECK + 0.46)), (2219, tuple(HIT)), (2236, (0.1, -0.62, DECK + 0.35)),
           (2256, (0.36, -0.44, DECK + 0.04)), (2262, (0.36, -0.44, DECK))]
key_obj(can, 2044, loc=CANP, rot=(0, 0, -20))
for f, p in CANPATH:
    tilt = 8 if Vector(p) == HIT else 0
    key_obj(can, f, loc=Vector(p), rot=(tilt, 0, -20))
for fc in all_fcurves(can):
    for k in fc.keyframe_points:
        if int(k.co[0]) in (2144, 2194, 2219): k.interpolation = 'LINEAR'
def post_drive_can():
    pb = rig.pose.bones["IK_hand.L"]; sc.frame_set(2044); l0, q0 = pb.location.copy(), pb.rotation_quaternion.copy()
    w0 = rig.matrix_world @ rig.pose.bones["wrist.L"].head
    off = w0 - can.matrix_world.translation
    for f in list(range(2046, 2263, 3)) + [2144, 2194, 2219, 2262]:
        pb.location = l0; pb.rotation_quaternion = q0
        pb.keyframe_insert("location", frame=f, group=pb.name); pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)
        for _ in range(3):
            sc.frame_set(f); e = (can.matrix_world.translation + off) - (rig.matrix_world @ rig.pose.bones["wrist.L"].head)
            if e.length < 0.004: break
            ikh_move("L", f, e)
POST.append(post_drive_can)
kneel(2090, h=0.55, lean=24, side=-6, twist=-6, head=(26, 16)); kneel(2125, h=0.58, lean=26, twist=0, head=(30, 8))
for f in (2144, 2194, 2219): kneel(f, h=0.55, lean=40, twist=0, head=(40, 8)); face(f, jaw=12, brow=30, lid=-2, low=14)
for f in (2170, 2207): kneel(f, h=0.58, lean=26, twist=0, head=(30, 8))
kneel(2256, h=0.5, lean=30, side=-8, twist=-12, head=(26, 20)); kneel(2300, h=0.46, lean=6, head=(6, 0))
hand("L", 2290, Vector((0.12, SY - 0.26, DECK + 0.53)), (0, -0.7, -0.7), (0, 0.2, -1)); apply_pose(rig, "L", "relaxed", 2290)
# spray bursts
def burst(f0, c, n=22, sp=2.2, src_objs=None):
    for j in range(n):
        o = bpy.data.objects.new("Drop", None)
    return
DROP_OBJS = []
def spray(f0, c, n=26, speed=2.0, life=36):
    for j in range(n):
        me = bpy.data.meshes.new("drop"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=random.uniform(0.006, 0.016))
        bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new("Drop%d_%d" % (f0, j), me)); me.materials.append(water_mat); o.parent = RAFT
        for p_ in me.polygons: p_.use_smooth = True
        v = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(0.6, 1.6))).normalized() * speed * random.uniform(0.5, 1.2)
        for k in range(0, life + 1, 3):
            t = k / 60; p = c + v * t + Vector((0, 0, -4.9 * t * t))
            if p.z < DECK - 0.02 and k > 0: p.z = DECK - 0.05
            key_obj(o, f0 + k, loc=p, scale=max(0.2, 1 - k / life))
        vis(o, [(f0, f0 + life)]); DROP_OBJS.append(o)
for f in (2144, 2194, 2219): spray(f, HIT + Vector((0, 0, 0.03)))
# 'ate that too': shark meat in the right hand, chewing
place_hand(rig, "R", 2266, (-0.16, SY - 0.24, DECK + 0.46), (0, 0, -1), (0, -1, 0)); apply_pose(rig, "R", "pinch", 2266)
key_obj(sharkmeat, 1, loc=Vector((-0.5, 0.5, DECK)))
hand("R", 2296, Vector((-0.07, SY - 0.24, DECK + 0.9)), (0.3, -0.3, 0.9), (0.6, -0.6, -0.1), pole=Vector((-0.6, 0.0, 0.8)))
hand("R", 2343, Vector((-0.07, SY - 0.24, DECK + 0.88)), (0.3, -0.3, 0.9), (0.6, -0.6, -0.1), pole=Vector((-0.6, 0.0, 0.8)))
for f in range(2300, 2344, 10): face(f, jaw=8 if (f // 10) % 2 else 1, brow=4, lid=-6, low=8)
vis(sharkmeat, [(2266, 2380)])
def post_b9():
    sc.frame_set(2266)
    sharkmeat.matrix_world = Matrix.Translation(pinch_point("R")) @ Matrix.Rotation(R_(90), 4, 'X') @ Matrix.Translation((0, 0.0, 0)) @ Matrix.Translation((0.0, 0.0, 0.0))
    sharkmeat.keyframe_insert("location", frame=2266); sharkmeat.keyframe_insert("rotation_euler", frame=2266)
    bake_attach(sharkmeat, "R", 2266, 2380, step=2)
POST.append(post_b9)
hand("R", 2030, Vector((-0.12, SY - 0.24, DECK + 0.53)), (0, -0.7, -0.7), (0, 0.2, -1)); apply_pose(rig, "R", "relaxed", 2030)
hold_ik("R", 2030, (2250,))

# ============================================================ lights
SUN = bpy.data.lights.new("Sun", 'SUN'); SUN.energy = 4.2; SUN.color = (1.0, 0.88, 0.72); SUN.angle = R_(1.5)
sun = link(bpy.data.objects.new("Sun", SUN)); sun.rotation_euler = (R_(48), 0, R_(205))
MOON = bpy.data.lights.new("Moon", 'SUN'); MOON.energy = 0.0; MOON.color = (0.55, 0.65, 1.0)
moon = link(bpy.data.objects.new("Moon", MOON)); moon.rotation_euler = (R_(40), 0, R_(120))
RIM = bpy.data.lights.new("Rim", 'AREA'); RIM.energy = 220; RIM.color = (0.55, 0.78, 1.0); RIM.size = 1.2
rim = link(bpy.data.objects.new("Rim", RIM))
FILL = bpy.data.lights.new("Fill", 'AREA'); FILL.energy = 40; FILL.color = (1.0, 0.55, 0.35); FILL.size = 2.0
fill = link(bpy.data.objects.new("Fill", FILL))
FIRE = bpy.data.lights.new("FireLight", 'POINT'); FIRE.energy = 0; FIRE.color = (1.0, 0.45, 0.12); FIRE.shadow_soft_size = 6
firel = link(bpy.data.objects.new("FireLight", FIRE))
CATCH = bpy.data.lights.new("Catch", 'POINT'); CATCH.energy = 0.6; CATCH.shadow_soft_size = 0.02
catch = link(bpy.data.objects.new("Catch", CATCH)); catch.visible_diffuse = True
def kv(data, path, f, v, obj=None):
    setattr(data, path, v); data.keyframe_insert(path, frame=f)
wnode = sc.world.node_tree.nodes["NIGHT"]
def night(f, v): wnode.inputs[0].default_value = v; wnode.inputs[0].keyframe_insert("default_value", frame=f)
night(1, 0); night(2368, 0); night(2398, 1); night(2694, 1); night(2724, 0)
kv(SUN, "energy", 1, 4.2); kv(SUN, "energy", 2368, 4.2); kv(SUN, "energy", 2398, 0.0); kv(SUN, "energy", 2694, 0.0); kv(SUN, "energy", 2724, 4.2)
kv(MOON, "energy", 2368, 0.0); kv(MOON, "energy", 2398, 1.1); kv(MOON, "energy", 2694, 1.1); kv(MOON, "energy", 2724, 0.0)
kv(FILL, "energy", 2368, 40); kv(FILL, "energy", 2398, 0); kv(FILL, "energy", 2694, 0); kv(FILL, "energy", 2724, 40)
# time-lapse: sun sweeps, clouds race
sun.keyframe_insert("rotation_euler", frame=2724)
sun.rotation_euler = (R_(20), 0, R_(330)); sun.keyframe_insert("rotation_euler", frame=2960)
sun.rotation_euler = (R_(42), 0, R_(215)); sun.keyframe_insert("rotation_euler", frame=2990)
mpw = [n for n in sc.world.node_tree.nodes if n.type == 'MAPPING'][0]
mpw.inputs["Rotation"].keyframe_insert("default_value", frame=2724)
mpw.inputs["Rotation"].default_value = (0, 0, R_(320)); mpw.inputs["Rotation"].keyframe_insert("default_value", frame=2960)
# tally reveal (shader value)
tv = bpy.data.materials["Tally"].node_tree.nodes["TALLY"].outputs[0]
for f, v in ((1, 0), (2700, 0), (2960, 124), (2990, 128), (3060, 133.5)):
    tv.default_value = v; tv.keyframe_insert("default_value", frame=f)

# ============================================================ B10: flashback (2344 .. 2693)
ship.location = (24, -92, -2.5); ship.rotation_euler = (0, 0, R_(8))
key_obj(ship, 2400, loc=Vector((24, -92, -2.5)), rot=(0, 0, 8)); key_obj(ship, 2444, rot=(0, 0, 8))
key_obj(ship, 2690, loc=Vector((24, -92, -7.0)), rot=(-14, 0, 10))
vis(ship, [(2390, 2694)])
torp.rotation_mode = 'XYZ'
TP0 = Vector((58, -60, -0.45)); TP1 = Vector((26, -86, -1.2))
dT = TP1 - TP0; key_obj(torp, 2400, loc=TP0, rot=(0, 0, yaw_to(dT))); key_obj(torp, 2444, loc=TP1, rot=(0, 0, yaw_to(dT)))
vis(torp, [(2400, 2445)])
# wake: foam strip on the surface following the torpedo
foam = mat("Foam", (0.9, 0.95, 1.0), rough=0.6, emit=(0.6, 0.8, 1.0), es=0.4)
bpy.ops.mesh.primitive_plane_add(size=1); wake = bpy.context.object; wake.name = "Wake"
wake.data.materials.append(foam); wake.rotation_euler = (0, 0, math.atan2(dT.y, dT.x))
for f in range(2400, 2446, 4):
    u = (f - 2400) / 44; head = TP0.lerp(TP1, u); L_ = max(0.5, (head - TP0).length)
    wake.location = (TP0 + head) / 2; wake.location.z = 0.12; wake.scale = (L_, 0.6, 1)
    wake.keyframe_insert("location", frame=f); wake.keyframe_insert("scale", frame=f)
vis(wake, [(2400, 2470)])
# explosion: fire balls (emission, noise-displaced), water column, smoke
firem = bpy.data.materials.new("Fire"); firem.use_nodes = True; nt = firem.node_tree; Nn = nt.nodes; Ln = nt.links
Nn.remove(Nn["Principled BSDF"]); em = Nn.new("ShaderNodeEmission"); nz = Nn.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3
cr = Nn.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.9, 0.12, 0.01, 1); cr.color_ramp.elements[1].color = (1.0, 0.55, 0.08, 1)
Ln.new(nz.outputs[0], cr.inputs[0]); Ln.new(cr.outputs[0], em.inputs[0]); em.inputs[1].default_value = 1.1; Ln.new(em.outputs[0], Nn["Material Output"].inputs[0])
smokem = mat("Smoke", (0.05, 0.045, 0.05), rough=1.0)
FX = []
def blob(name, m, c, r):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=r, location=c); o = bpy.context.object; o.name = name
    tx = bpy.data.textures.new(name, 'CLOUDS'); tx.noise_scale = r * 0.6
    d = o.modifiers.new("d", 'DISPLACE'); d.texture = tx; d.strength = r * 0.5; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
EXP = TP1 + Vector((-1.5, -1, 1.5))
for i in range(7):
    c = EXP + Vector((random.uniform(-4, 4), random.uniform(-2, 2), random.uniform(0, 5)))
    o = blob("Fireball%d" % i, firem, c, random.uniform(2.5, 4.5))
    key_obj(o, 2444, scale=0.05); key_obj(o, 2452 + i, scale=1.0); key_obj(o, 2520, loc=c + Vector((0, 0, 6)), scale=1.3); key_obj(o, 2600, scale=0.6)
    vis(o, [(2444, 2694)])
for i in range(8):
    c = EXP + Vector((random.uniform(-6, 6), random.uniform(-3, 3), random.uniform(6, 12)))
    o = blob("SmokeA%d" % i, smokem, c, random.uniform(3, 6))
    key_obj(o, 2450, loc=c - Vector((0, 0, 5)), scale=0.1); key_obj(o, 2500, loc=c, scale=1.0); key_obj(o, 2690, loc=c + Vector((4, 0, 14)), scale=1.6)
    vis(o, [(2450, 2694)])
# deck fires along the ship
for i in range(6):
    c = Vector((24, -92, 0)) + Matrix.Rotation(R_(8), 3, 'Z') @ Vector((random.uniform(-35, 35), random.uniform(-3, 3), random.uniform(6, 10)))
    o = blob("DeckFire%d" % i, firem, c, random.uniform(1.5, 3)); o.parent = None
    key_obj(o, 2470, scale=0.1); key_obj(o, 2500 + 5 * i, scale=1.0); key_obj(o, 2690, loc=c + Vector((0, 0, -4)), scale=0.8)
    vis(o, [(2470, 2694)])
col = blob("WaterColumn", mat("Spray", (0.85, 0.92, 1.0), rough=0.4), EXP + Vector((2, -2, 0)), 3)
col.scale = (1, 1, 0.1); key_obj(col, 2444, scale=(0.4, 0.4, 0.1)); key_obj(col, 2460, scale=(1.0, 1.0, 3.5)); key_obj(col, 2500, loc=EXP + Vector((2, -2, -6)), scale=(1.5, 1.5, 2.0))
vis(col, [(2444, 2500)])
firel.location = EXP + Vector((0, 8, 4))
kv(FIRE, "energy", 2443, 0); kv(FIRE, "energy", 2446, 1.5e5); kv(FIRE, "energy", 2470, 6e4); kv(FIRE, "energy", 2690, 4e4); kv(FIRE, "energy", 2700, 0)
# the sailor at night: seiza, hands on thighs, watching the ship burn
kneel(2380, h=0.44, lean=4, head=(4, 0)); kneel(2560, h=0.44, lean=2, head=(-2, -4)); kneel(2690, h=0.44, lean=6, head=(6, 0))
for s_, sx in (("L", 1), ("R", -1)):
    hand(s_, 2380, Vector((0.12 * sx, SY - 0.26, DECK + 0.53)), (0, -0.7, -0.7), (0, 0.2, -1)); apply_pose(rig, s_, "relaxed", 2380)
    hold_ik(s_, 2380, (2690,))
face(2380, jaw=0, brow=-8, lid=8, low=0); face(2450, jaw=8, brow=-14, lid=18, low=-4); face(2560, jaw=2, brow=-10, lid=4, low=4); blink(2600, 4); face(2690, jaw=0, brow=-6, lid=0)

# ============================================================ B11: time-lapse (2694 .. 2963)
kneel(2700, h=0.55, lean=14, head=(20, 0)); hand("L", 2700, Vector((0.14, SY - 0.5, DECK + 0.62)), (0, -1, 0.1), (0.3, 0, -1))
hand("R", 2700, Vector((-0.14, SY - 0.5, DECK + 0.6)), (0, -1, 0.1), (-0.3, 0, -1))
for f in (2700,): apply_pose(rig, "L", "wrap_grip", f); apply_pose(rig, "R", "wrap_grip", f)
for i, f in enumerate(range(2720, 2950, 22)):
    a = i % 2
    hand("L", f, Vector((0.12, SY + (-0.2 if a else -0.38), DECK + (0.95 if a else 0.76))), (-0.2, -1, 0.3), (-0.3, 0.2, -1))
    hand("R", f, Vector((-0.12, SY + (-0.38 if a else -0.2), DECK + (0.76 if a else 0.95))), (0.2, -1, 0.3), (0.3, 0.2, -1))
    kneel(f, h=0.58, lean=(-8 if a else 6), head=(20, 0))
face(2720, jaw=2, brow=16, lid=-4, low=10); blink(2800, -4); face(2900, jaw=4, brow=20, lid=-6, low=12)
for k in range(3, 7):
    s_ = STR[k]; key_obj(s_, 1, loc=Vector((-0.5 - 0.12 * (k - 3), -0.62 + 0.0, DECK + 0.012)), rot=(0, 0, 80 + 9 * k))
    vis(s_, [(2730 + 50 * (k - 3), 2964)])
vis(lineB, [(0, 0)])

# ============================================================ B12: the last mark, the rescue (2964 .. 3324)
kneel(2990, h=0.46, lean=62, head=(48, 8)); kneel(3070, h=0.46, lean=60, head=(46, 6))
# tally: last marks at group 26 -> compute from layout used in 02_scene (x0 -0.55 step 0.1, rows of 9, y0 -0.98 step 0.075)
def mark_pos(k):
    g, j = divmod(k, 5); gx = -0.45 + (g % 9) * 0.1; gy = -0.95 + (g // 9) * 0.075
    return Vector((gx + (j * 0.016 if j < 4 else 0.024), gy, DECK))
for i, f in enumerate((2990, 3005, 3020, 3040, 3060)):
    mp = mark_pos(128 + i)
    place_hand(rig, "L", f, mp + Vector((0, 0.05, 0.05)), (0, -0.3, -1), (0, -1, -0.4))
    place_hand(rig, "L", f + 10, mp + Vector((0, -0.01, 0.045)), (0, -0.3, -1), (0, -1, -0.4))
    apply_pose(rig, "L", "point", f)
hand("R", 2990, Vector((-0.12, SY - 0.24, DECK + 0.53)), (0, -0.7, -0.7), (0, 0.2, -1)); apply_pose(rig, "R", "relaxed", 2990)
face(3000, jaw=0, brow=18, lid=-6, low=12); face(3070, jaw=4, brow=6, lid=0, low=4); blink(3080, 0)
# boat arrives
boat.rotation_euler = (0, 0, R_(90))
key_obj(boat, 2964, loc=Vector((0.4, -48, -0.6)), rot=(0, 0, 90)); key_obj(boat, 3120, loc=Vector((0.3, -8.5, -0.6)), rot=(0, 0, 90))
key_obj(boat, 3180, loc=Vector((0.25, -5.92, -0.6)), rot=(0, 0, 90)); key_obj(boat, 3324, loc=Vector((0.25, -5.88, -0.6)), rot=(0, 0, 91))
vis(boat, [(2964, 3400)])
# rescuer on the bow, the clasp
sc.frame_set(3200)
hull = [c for c in boat.children_recursive if c.type == 'MESH' and not c.name.startswith("Rescuer")]
bbw = [c.matrix_world @ Vector(v) for c in hull for v in c.bound_box]
Binv = boat.matrix_world.inverted()
bbl = [Binv @ v for v in bbw]; bow_x = max(v.x for v in bbl)
dg = bpy.context.evaluated_depsgraph_get()
def deck_z_local(xl):
    best = None
    for c in hull:
        ce = c.evaluated_get(dg); Mi = ce.matrix_world.inverted()
        o_w = boat.matrix_world @ Vector((xl, 0, 6)); ok, loc, n, i = ce.ray_cast(Mi @ o_w, Mi.to_3x3() @ Vector((0, 0, -1)))
        if ok:
            z = (Binv @ (ce.matrix_world @ loc)).z; best = z if best is None else max(best, z)
    return best
DZ = deck_z_local(bow_x - 1.1); print("BOW", bow_x, DZ, [deck_z_local(bow_x - d) for d in (0.3, 0.6, 1.5, 2.5)])
BOWW = boat.matrix_world @ Vector((bow_x, 0, deck_z_local(bow_x - 0.25) or DZ))
MEET = RAFT.matrix_world.inverted() @ (BOWW + Vector((0.08, 0.16, 0.0)))
print("MEET", MEET, "BOWW", BOWW)
# rescuer (boat space; MPFB faces -Y -> yaw 90 faces +X = bow)
def rkneel(f, h, lean, head=(10, 0)):
    x = bow_x - 0.5
    Hr.key_root(f, Vector((x, 0, DZ + h)), yaw=90, flex=lean * 0.5); Hr.key_spine(f, flex=lean, head=head)
    for s_, sy in (("L", 1), ("R", -1)):
        p = Vector((x - 0.14, 0.12 * sy))
        Hr.key_foot(s_, f, p, 90, lift=(DZ + 0.03) - DECK - Hr.ankle[s_].z, pitch=-75)
        set_pole(Rr, "Pole_knee." + s_, Vector((x + 1.0, 0.13 * sy, DZ + 0.1)), f)
for f in (3100, 3170): rkneel(f, 0.6, 20, head=(30, 0))
rkneel(3200, 0.52, 62, head=(46, 0)); rkneel(3324, 0.52, 60, head=(44, 0))
MEET_B = boat.matrix_world.inverted() @ (RAFT.matrix_world @ MEET)
hand("R", 3100, Vector((bow_x - 0.35, -0.22, DZ + 0.55)), (0, 0, -1), (1, 0, 0), Hx=Hr, pole=Vector((bow_x - 0.6, -0.9, DZ + 0.4)))
hand("L", 3100, Vector((bow_x - 0.35, 0.22, DZ + 0.55)), (0, 0, -1), (1, 0, 0), Hx=Hr, pole=Vector((bow_x - 0.6, 0.9, DZ + 0.4)))
hand("L", 3324, Vector((bow_x - 0.2, 0.22, DZ + 0.3)), (0.3, 0, -1), (1, 0, 0), Hx=Hr, pole=Vector((bow_x - 0.6, 0.9, DZ + 0.4)))
for s_ in "LR": apply_pose(resc, s_, "relaxed", 3100)
hand("R", 3170, MEET_B + Vector((-0.06, 0.0, 0.14)), (1, 0, -1), (0, 0.3, -1), Hx=Hr, pole=Vector((bow_x - 0.6, -0.9, DZ + 0.9)))
apply_pose(resc, "R", "open_alarm", 3170)
face(3100, jaw=4, brow=-6, lid=6, Rx=Rr); face(3200, jaw=8, brow=-10, lid=10, Rx=Rr); blink(3260, 4, Rx=Rr)
# sailor: looks up at the boat, shuffles forward, reaches up, clasps
SY2 = SY - 0.45
kneel(3100, h=0.5, lean=6, head=(-16, 0)); kneel(3130, h=0.55, lean=8, head=(-20, 0), y=SY - 0.12); kneel(3160, h=0.6, lean=10, head=(-24, 0), y=SY2)
kneel(3200, h=0.62, lean=14, head=(-28, 0), y=SY2); kneel(3324, h=0.64, lean=10, head=(-26, 0), y=SY2)
for f in (3130, 3160, 3324): hand("R", f, Vector((-0.13, (SY - 0.12 if f == 3130 else SY2) - 0.22, DECK + 0.62)), (0, -0.7, -0.7), (0, 0.2, -1))
hand("L", 3110, Vector((0.12, SY - 0.26, DECK + 0.55)), (0, -0.7, -0.7), (0, 0.2, -1)); apply_pose(rig, "L", "relaxed", 3110)
hand("L", 3170, MEET + Vector((0.05, 0.15, -0.25)), (0, -0.5, 1), (0, -1, 0.3), pole=Vector((0.8, -0.4, 0.8))); apply_pose(rig, "L", "open_alarm", 3170)
place_hand(rig, "L", 3200, MEET + Vector((0, 0, -0.03)), (0, -0.3, 1), (0, -1, 0.15)); apply_pose(rig, "L", "cup_hold", 3200)
place_hand(rig, "L", 3324, MEET + Vector((0, 0, 0.03)), (0, -0.3, 1), (0, -1, 0.15)); apply_pose(rig, "L", "cup_hold", 3324)
face(3110, jaw=6, brow=-12, lid=14, low=0); face(3200, jaw=10, brow=-14, lid=12, low=-4); face(3290, jaw=4, brow=-8, lid=4, low=8); blink(3240, 4)
def post_clasp():
    sc.frame_set(3200)
    # rescuer palm facing down onto the sailor's palm
    Mm = RAFT.matrix_world @ (MEET + Vector((0, 0, 0.0)))
    Mb = boat.matrix_world.inverted()
    for f, dz in ((3200, 0.0), (3324, 0.06)):
        p = Mb @ (Mm + Vector((0, 0, dz + 0.012)))
        place_hand(resc, "R", f, resc.matrix_world @ p if False else (boat.matrix_world @ p), (0, 0.3, -1), (0, 1, -0.15))
        apply_pose(resc, "R", "cup_hold", f)
POST.append(post_clasp)
# logo on the boat bow (starboard = world +X), found by a ray from the side
sc.frame_set(3250)
def logo_on_boat():
    li = bpy.data.images.get("DaKrasFilms_logo_white.png")
    from mathutils.bvhtree import BVHTree
    xl = bow_x - 2.2; best = None
    for c in hull:
        ce = c.evaluated_get(dg); Mi = ce.matrix_world.inverted()
        o_w = boat.matrix_world @ Vector((xl, -6, DZ - 0.45)); d_w = boat.matrix_world.to_3x3() @ Vector((0, 1, 0))
        ok, loc, n, i = ce.ray_cast(Mi @ o_w, Mi.to_3x3() @ d_w)
        if ok:
            w = ce.matrix_world @ loc; dist = (w - o_w).length
            if best is None or dist < best[0]: best = (dist, w, (ce.matrix_world.to_3x3().inverted().transposed() @ n).normalized())
    print("LOGO hit", best)
    return best
hit = logo_on_boat()
lb = OB["Logo_Crate"].copy(); lb.data = OB["Logo_Crate"].data.copy(); lb.name = "Logo_Boat"; link(lb)
lb.parent = boat; lb.matrix_parent_inverse = Matrix.Identity(4)
hl = boat.matrix_world.inverted() @ hit[1] if hit else Vector((bow_x - 2.2, -1.0, DZ - 0.45))
lb.location = (hl.x, hl.y - 0.03, hl.z); lb.rotation_euler = (R_(90), 0, 0); lb.scale = (2.4, 2.4, 2.4)
lbm = lb.data.materials[0].copy(); lb.data.materials[0] = lbm
next(n for n in lbm.node_tree.nodes if n.type == 'TEX_IMAGE').image = bpy.data.images.load("/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_dark.png", check_existing=True)
print("LOGO local", hl)
vis(lb, [(2964, 3400)])

# ============================================================ raft bob
for f in range(1, END + 2, 15):
    key_obj(RAFT, f, loc=Vector((0, 0, 0.018 * math.sin(f * 0.031) + 0.008 * math.sin(f * 0.077))), rot=(0.7 * math.sin(f * 0.023), 0.9 * math.sin(f * 0.029 + 1), 0))

# ============================================================ run the POST bakes (order matters)
for o in (OB["Sea"],):
    for m_ in o.modifiers: m_.show_viewport = False
for fn in POST:
    print("POST", fn.__name__); fn()
for o in (OB["Sea"],):
    for m_ in o.modifiers: m_.show_viewport = True

# ============================================================ camera
CAM = [  # frame, position, target, lens, fstop
 (1,    ('rel', (0.17, -0.30, -0.09)), 'PL', 45, 6.0),
 (90,   ('rel', (0.13, -0.32, -0.08)), 'PL', 45, 6.0),
 (160,  ('rel', (0.08, -0.40, -0.05)), 'PLR', 42, 5.0),
 (210,  ('rel', (0.12, -0.58, -0.04)), 'FACE', 45, 4.0),
 (250,  ('rel', (-0.05, -0.32, -0.07)), 'PLR', 50, 6.0),
 (310,  ('rel', (0.11, -0.31, -0.07)), 'PLR', 50, 6.0),
 (362,  ('rel', (0.06, -0.48, 0.12)), 'PL', 40, 4.0),
 (410,  (0.62, -1.25, 1.20), (0.10, -0.60, 1.00), 28, 5.6),
 (440,  (0.35, -1.62, 0.95), 'HOOK', 28, 5.6),
 (458,  (-0.05, -1.85, 0.28), 'HOOK', 30, 5.6),
 (466,  (-0.10, -1.92, 0.10), 'HOOK', 30, 5.6),
 (468,  (-0.11, -1.93, -0.10), 'HOOK', 30, 5.6),
 (474,  (-0.12, -1.95, -0.25), 'HOOK', 30, 5.6),
 (505,  ('rel', (0.40, 0.60, 0.10)), 'HOOK', 32, 4.0),
 (534,  ('rel', (0.30, 0.45, 0.02)), 'HOOK', 38, 4.0),
 (556,  (-0.45, -1.85, -0.85), (0.60, -0.90, -0.05), 26, 4.0),
 (580,  (-0.45, -1.90, -0.75), (0.00, -1.00, -0.15), 26, 4.0),
 (605,  ('rel', (-0.35, 0.45, -0.35)), 'HOOK', 32, 4.0),
 (680,  ('rel', (0.30, 0.55, -0.10)), 'HOOK', 32, 4.0),
 (760,  (-0.62, -1.62, -1.50), (0.80, -3.20, -2.00), 26, 4.0),
 (812,  (-0.55, -1.75, -1.36), (0.00, -2.25, -1.36), 35, 4.0),
 (830,  (-0.50, -1.72, -1.00), (0.00, -2.00, -1.00), 30, 4.0),
 (845,  (-0.45, -1.62, -0.25), (0.00, -1.60, 0.00), 28, 4.0),
 (849,  (-0.46, -1.64, -0.10), (0.00, -1.55, 0.20), 28, 4.0),
 (851,  (-0.47, -1.66, 0.10), (0.00, -1.50, 0.40), 28, 4.0),
 (854,  (-0.50, -1.70, 0.35), (0.00, -1.40, 0.60), 26, 4.0),
 (868,  (-0.95, -2.05, 1.20), (0.00, -0.70, 0.60), 24, 5.6),
 (905,  ('rel', (-0.32, -0.45, 0.22)), 'PLR', 38, 4.0),
 (960,  ('rel', (0.25, -0.45, 0.22)), 'PLR', 38, 4.0),
 (1005, ('rel', (-0.3, -0.45, 0.25)), 'PR', 35, 4.0),
 (1060, (-0.58, -1.92, 0.92), (-0.60, -0.30, 0.60), 28, 5.6),
 (1125, (-0.32, -2.30, 1.00), (-0.55, 0.20, 0.70), 28, 5.6),
 (1175, (-1.20, -1.60, 0.55), (-0.65, -0.75, 0.42), 30, 4.0),
 (1215, ('rel', (1.6, 2.6, -1.2)), 'GULLF', 40, 8.0),
 (1260, ('rel', (-1.5, 2.2, -1.0)), 'GULLF', 40, 8.0),
 (1295, (-1.00, -1.80, 0.85), 'GULLF', 30, 5.6),
 (1330, (-1.00, -1.80, 0.62), (-0.30, -1.00, 0.50), 35, 4.0),
 (1380, (-0.92, -1.70, 0.82), (-0.20, -0.80, 0.85), 35, 4.0),
 (1406, ('rel', (-0.45, -0.55, 0.15)), 'PLR', 35, 4.0),
 (1450, ('rel', (-0.3, -0.7, -0.12)), 'FACE', 35, 4.0),
 (1488, (0.60, -1.90, 0.70), (0.60, -0.90, 0.10), 30, 5.6),
 (1498, (0.30, -1.85, 0.12), (0.60, -0.90, -0.05), 28, 5.6),
 (1500, (0.26, -1.88, -0.10), 'BAIT', 28, 5.6),
 (1508, (0.28, -1.95, -0.30), 'BAIT', 28, 5.6),
 (1560, (-0.30, -1.70, -0.90), (2.20, -5.00, -4.00), 26, 4.0),
 (1620, (-0.25, -1.75, -1.00), (1.30, -3.20, -2.30), 28, 4.0),
 (1669, (-0.20, -1.80, -1.10), (0.60, -2.30, -1.40), 32, 4.0),
 (1705, (-0.45, -2.05, -1.35), (0.70, -1.60, -0.30), 24, 4.0),
 (1760, (0.20, -2.45, -0.90), (0.90, -1.80, -0.30), 26, 4.0),
 (1792, (0.30, -2.60, -0.20), (0.90, -1.60, 0.20), 26, 4.0),
 (1796, (0.30, -2.64, -0.10), (0.88, -1.55, 0.30), 26, 4.0),
 (1798, (0.30, -2.66, 0.10), (0.86, -1.50, 0.40), 26, 4.0),
 (1802, (0.30, -2.70, 0.30), (0.80, -1.40, 0.50), 26, 4.0),
 (1830, (0.20, -2.90, 0.95), (0.50, -0.90, 0.60), 24, 5.6),
 (1868, (1.40, -2.20, 0.80), (0.40, -0.80, 0.70), 26, 4.0),
 (1905, (-0.90, -1.90, 0.70), (-0.10, -0.85, 0.60), 28, 4.0),
 (1944, (-0.75, -1.50, 0.62), (-0.05, -0.60, 0.85), 28, 4.0),
 (1990, (-0.90, -1.60, 0.95), (0.00, -0.50, 1.00), 30, 4.0),
 (2018, (0.20, -1.95, 1.65), (0.30, -0.40, 0.90), 28, 4.0),
 (2044, (1.30, -0.95, 1.00), (0.40, -0.40, 0.70), 30, 4.0),
 (2100, (0.90, -1.90, 1.30), (0.10, -0.60, 1.00), 28, 4.0),
 (2144, (-0.90, -1.90, 0.90), (-0.20, -0.85, 0.65), 28, 4.0),
 (2194, (0.00, -2.10, 0.95), (-0.15, -0.80, 0.70), 28, 4.0),
 (2222, (0.70, -1.95, 1.05), (-0.10, -0.75, 0.75), 28, 4.0),
 (2262, (-0.20, -1.40, 1.20), (0.10, -0.45, 1.20), 30, 4.0),
 (2310, ('rel', (-0.04, -0.62, 0.0)), 'FACE', 45, 4.0),
 (2370, ('rel', (0.03, -0.56, 0.02)), 'FACE', 50, 4.0),
 (2400, (0.10, -1.05, 1.50), (0.00, -0.33, 1.40), 40, 5.6),
 (2408, (0.20, -1.20, 1.60), (3.00, -1.40, 1.40), 30, 8.0),
 (2416, (0.60, -2.50, 1.80), (24.0, -88.0, 4.00), 24, 8.0),
 (2428, (8.00, -26.0, 1.90), (26.0, -86.0, 1.00), 24, 8.0),
 (2444, (20.0, -58.0, 2.60), (24.0, -88.0, 5.00), 24, 8.0),
 (2500, (10.0, -25.0, 3.00), (22.0, -85.0, 6.00), 24, 8.0),
 (2560, (-1.60, 1.40, 1.25), (20.0, -80.0, 6.00), 24, 8.0),
 (2592, (-1.40, -1.20, 1.35), (0.00, -0.30, 1.35), 30, 5.6),
 (2620, ('rel', (1.1, -0.3, 0.15)), 'FACE', 35, 4.0),
 (2690, ('rel', (0.8, -0.62, 0.05)), 'FACE', 40, 4.0),
]
for i, a in enumerate(range(0, 271, 30)):   # B11 orbit
    f = 2694 + i * 30; ang = R_(-70 + a * 0.5); r = 2.4 - i * 0.05
    CAM.append((f, (r * math.sin(ang), -0.4 - r * math.cos(ang), 1.5 - 0.03 * i), (0, -0.35, 0.95), 26, 5.6))
CAM += [
 (2972, (0.70, -1.70, 1.00), (0.20, -0.85, 0.40), 30, 6.0),
 (2995, ('rel', (0.1, -0.32, 0.2)), 'PL', 40, 6.0),
 (3060, ('rel', (0.14, -0.3, 0.16)), 'PL', 42, 6.0),
 (3072, (0.60, -1.15, 0.70), (0.30, -2.50, 0.80), 30, 8.0),
 (3085, (0.90, -1.00, 0.95), (0.30, -4.00, 1.20), 28, 8.0),
 (3110, (0.90, -0.40, 0.70), (0.30, -9.00, 1.80), 24, 8.0),
 (3170, (1.40, 0.30, 1.00), (0.20, -1.40, 1.30), 24, 5.6),
 (3215, (1.45, -0.55, 1.05), (0.20, -1.30, 1.15), 26, 4.0),
 (3324, (5.00, -2.60, 5.20), (0.20, -2.60, 0.90), 24, 8.0)]
CAM.sort(key=lambda k: k[0])
def face_pt():
    pb = rig.pose.bones; return rig.matrix_world @ ((pb["eye.L"].head + pb["eye.R"].head) / 2)
def resolve(entry):
    f, pos, tgt, lens, fs = entry
    if isinstance(tgt, str) or (isinstance(pos, tuple) and pos and pos[0] == 'rel'):
        sc.frame_set(f)
        if tgt == 'PL': t = pinch_point("L")
        elif tgt == 'PR': t = pinch_point("R")
        elif tgt == 'PLR': t = (pinch_point("L") + pinch_point("R")) / 2
        elif tgt == 'FACE': t = face_pt()
        elif tgt == 'HOOK': t = wire.matrix_world.translation.copy()
        elif tgt == 'BAIT': t = bait.matrix_world.translation.copy()
        elif tgt == 'GULLF': t = gullf.matrix_world.translation.copy()
        else: t = Vector(tgt)
        p = t + Vector(pos[1]) if pos[0] == 'rel' else Vector(pos)
        return (f, tuple(p), tuple(t), lens, fs)
    return entry
CAM = [resolve(e) for e in CAM]
def pchip1(xs, ys):
    n = len(xs); h = [xs[i + 1] - xs[i] for i in range(n - 1)]; d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n; m[0] = d[0]; m[-1] = d[-1]
    for i in range(1, n - 1):
        if d[i - 1] * d[i] <= 0: m[i] = 0
        else:
            w1 = 2 * h[i] + h[i - 1]; w2 = h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    def f(x):
        if x <= xs[0]: return ys[0]
        if x >= xs[-1]: return ys[-1]
        i = max(j for j in range(n - 1) if xs[j] <= x); t = (x - xs[i]) / h[i]
        h00 = 2*t**3 - 3*t**2 + 1; h10 = t**3 - 2*t**2 + t; h01 = -2*t**3 + 3*t**2; h11 = t**3 - t**2
        return h00 * ys[i] + h10 * h[i] * m[i] + h01 * ys[i + 1] + h11 * h[i] * m[i + 1]
    return f
xs = [k[0] for k in CAM]
FP = [pchip1(xs, [k[1][j] for k in CAM]) for j in range(3)]; FT = [pchip1(xs, [k[2][j] for k in CAM]) for j in range(3)]
FL = pchip1(xs, [k[3] for k in CAM]); FS = pchip1(xs, [k[4] for k in CAM])
camd = bpy.data.cameras.new("Cam"); cam = link(bpy.data.objects.new("Cam", camd)); sc.camera = cam
aim = link(bpy.data.objects.new("CamAim", None))
tt = cam.constraints.new('TRACK_TO'); tt.target = aim; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
camd.dof.use_dof = True; camd.dof.focus_object = aim; camd.sensor_width = 36; camd.clip_start = 0.02; camd.clip_end = 3000
for f in range(1, END + 1):
    cam.location = [g(f) for g in FP]; aim.location = [g(f) for g in FT]
    cam.keyframe_insert("location", frame=f); aim.keyframe_insert("location", frame=f)
    if f % 2 == 1 or f == END:
        camd.lens = FL(f); camd.keyframe_insert("lens", frame=f); camd.dof.aperture_fstop = FS(f); camd.dof.keyframe_insert("aperture_fstop", frame=f)
    if f % 6 == 1:
        c = Vector(cam.location); t = Vector(aim.location); d = (t - c).normalized()
        rim.location = t + d * 2.2 + Vector((0, 0, 1.3)); rim.rotation_euler = (c - rim.location).to_track_quat('-Z', 'Y').to_euler()  # aims back toward camera side
        rim.rotation_euler = (t - rim.location).to_track_quat('-Z', 'Y').to_euler()
        rim.keyframe_insert("location", frame=f); rim.keyframe_insert("rotation_euler", frame=f)
        side = d.cross(Vector((0, 0, 1))).normalized()
        fill.location = c - side * 1.2 + Vector((0, 0, -0.2)); fill.rotation_euler = (t - fill.location).to_track_quat('-Z', 'Y').to_euler()
        fill.keyframe_insert("location", frame=f); fill.keyframe_insert("rotation_euler", frame=f)
        catch.location = c + Vector((0, 0, 0.12)) + side * 0.1; catch.keyframe_insert("location", frame=f)
catch.visible_diffuse = False; catch.visible_volume_scatter = False
for l_ in (rim, fill, firel): l_.visible_glossy = False
# rim off under water (it would light the volume)
for f in range(1, END + 1, 2):
    z = FP[2](f); v = 0 if z < 0 else (220 if not (2398 <= f < 2694) else 120)
    if f == 1 or (z < 0) != (FP[2](f - 2) < 0) or f in (2398, 2694):
        RIM.energy = v; RIM.keyframe_insert("energy", frame=f)

# ============================================================ render settings
r = sc.render; cy = sc.cycles
cy.samples = 64; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.04; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.transparent_max_bounces = 12
cy.caustics_reflective = False; cy.caustics_refractive = False; cy.volume_bounces = 1
r.use_persistent_data = True; r.use_simplify = True; r.simplify_subdivision_render = 2; cy.texture_limit_render = '2048'
r.use_motion_blur = True; r.motion_blur_shutter = 0.35
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.15
r.image_settings.file_format = 'PNG'; r.filepath = "//render/Raft133Days_"
sc.frame_start = 1; sc.frame_end = END
bpy.ops.wm.save_as_mainfile(filepath=out); print("SAVED", out)
