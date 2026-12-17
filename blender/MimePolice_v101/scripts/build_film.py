"""C31 MimePolice v101: assemble the whole film on the plaza set.
blender -b set.blend --python build_film.py -- CHAR_DIR ASSET_DIR TEX_DIR out.blend
Timing = blender/MimePolice_v101/TIMING.md (2.5 words/s + 0.5 s per sentence break, 60 fps, f 1-3240)."""
import bpy, sys, math, random, os
import numpy as np
from mathutils import Vector, Matrix, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clib
from clib import hexc
A = sys.argv[sys.argv.index("--") + 1:]
CD, AD, TD, OUT = A
SK = AD + "/sk"
random.seed(7)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 3240
sc.render.fps = 60
# look tweaks on the set: lighter asphalt, stronger sun glints
for n in bpy.data.materials["road"].node_tree.nodes:
    if n.type == 'MIX': n.inputs["B"].default_value = (*hexc("#D0D0D0"), 1)
bpy.data.objects["Sun"].data.energy = 7.0
sc.view_settings.exposure = 0.4
# package size: lighter jacaranda trunk mesh (instanced everywhere)
_tmpc = bpy.data.collections.new("tmp_dec"); sc.collection.children.link(_tmpc)
for _o in list(bpy.data.objects):
    if _o.type == 'MESH' and _o.data and len(_o.data.vertices) > 120000 and "_body" not in _o.name:
        _tmpc.objects.link(_o); bpy.context.view_layer.update()
        _was = [(m, m.show_viewport) for m in _o.modifiers]
        for m, _v in _was: m.show_viewport = False
        _m = _o.modifiers.new("dec", 'DECIMATE'); _m.ratio = 0.35
        _dg = bpy.context.evaluated_depsgraph_get(); _dg.update()
        _o.data = bpy.data.meshes.new_from_object(_o.evaluated_get(_dg)); _o.modifiers.remove(_o.modifiers["dec"])
        for m, _v in _was: m.show_viewport = _v
        _tmpc.objects.unlink(_o)
        print("DECIMATED", _o.name, len(_o.data.vertices))
bpy.data.collections.remove(_tmpc)
# package size: one tree species (jacaranda) everywhere
_jac = bpy.data.collections.get("jacaranda_tree")
for o in bpy.data.objects:
    if o.instance_type == 'COLLECTION' and o.instance_collection and o.instance_collection.name.startswith("tree_small_02"):
        o.instance_collection = _jac; o.scale = (0.55, 0.55, 0.55)

def coll(name):
    c = bpy.data.collections.new(name); sc.collection.children.link(c); return c
C_CH = coll("CHARACTERS"); C_FX = coll("FX_PROPS"); C_CAM = coll("CAMERAS"); C_CARS2 = coll("STORY_CARS")

# ----------------------------------------------------------------- shots (film frames, 60 fps)
SHOTS = [("S01", 1, 253), ("S02", 253, 511), ("S03", 511, 700), ("S03b", 700, 823), ("S04", 823, 1057), ("S05", 1057, 1351),
         ("S06", 1351, 1813), ("S07", 1813, 2077), ("S08", 2077, 2371), ("S09", 2371, 2520), ("S09b", 2520, 2761),
         ("S10", 2761, 3103), ("S11", 3103, 3241)]
SH = {n: (a, b) for n, a, b in SHOTS}
HOLD = {}

def vis(objs, ranges):
    """visible only inside the given [(f0,f1)] ranges (hide_render + hide_viewport keyed, constant). Recursive."""
    allo = []
    def walk_(o):
        allo.append(o)
        for ch_ in o.children: walk_(ch_)
    for o in objs: walk_(o)
    for o in allo:
        o.hide_render = True; o.hide_viewport = True
        o.keyframe_insert("hide_render", frame=1); o.keyframe_insert("hide_viewport", frame=1)
        for f0, f1 in ranges:
            o.hide_render = False; o.hide_viewport = False
            o.keyframe_insert("hide_render", frame=f0); o.keyframe_insert("hide_viewport", frame=f0)
            o.hide_render = True; o.hide_viewport = True
            o.keyframe_insert("hide_render", frame=f1); o.keyframe_insert("hide_viewport", frame=f1)
        const(o)

def const(o):
    ad = o.animation_data
    if ad and ad.action:
        for fc in clib.fcurves_of(ad.action):
            if fc.data_path.startswith("hide"):
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

def shots_vis(objs, names):
    vis(objs, [SH[n] for n in names])

def flat(name, h, rough=0.4, metal=0.0, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*hexc(h), 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*hexc(h), 1); b.inputs["Emission Strength"].default_value = emit
    return m

def imgmat(name, path, rough=0.5, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; b = N["Principled BSDF"]
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True)
    m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    if emit:
        m.node_tree.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m

def link(o, c):
    for cc in o.users_collection: cc.objects.unlink(o)
    c.objects.link(o)

# ----------------------------------------------------------------- characters
def ch(file, name, **ward):
    c = clib.load(f"{CD}/{file}", name, C_CH)
    if ward: clib.wardrobe(c, **ward)
    clib.neutral(c, 1)
    return c
harold = ch("harold.blend", "Harold")                          # briber / speeder driver (light-blue shirt)
cop = ch("cole.blend", "CopCole", shirt=('tint', '#22386E'), shirt_tol=0.2)   # hero traffic cop (navy uniform shirt)
cop2 = ch("frank.blend", "CopFrank", shirt=('tint', '#22386E'), shirt_tol=0.25)
cop3 = ch("bennysuit.blend", "CopBenny")                      # navy suit reads as a uniform with the cap
leo = ch("leo.blend", "Mayor")
adam = ch("adam.blend", "MimeAdam", shirt=('stripes', '#121212', '#F5F5F0'), shirt_tol=0.2, face_white=True, gloves=True, skin_tol=0.3)
mia = ch("mia.blend", "MimeMia", shirt=('stripes', '#121212', '#F5F5F0'), shirt_tol=0.25, face_white=True, gloves=True, skin_tol=0.3)
benny = ch("benny.blend", "Benny")                              # jaywalker (maroon tee)
frank = ch("frank.blend", "Frank")                              # resident
frank2 = ch("frank.blend", "Frank2", shirt=('tint', '#F07A2A'), shirt_tol=0.25)
benny2 = ch("benny.blend", "Benny2", shirt=('tint', '#1FA89A'), shirt_tol=0.22)
harold2 = ch("harold.blend", "Harold2", shirt=('tint', '#F4C430'), shirt_tol=0.2)
ALL = [harold, cop, cop2, cop3, leo, adam, mia, benny, frank, frank2, benny2, harold2]

# ----------------------------------------------------------------- props: cap, beret, phone, note, cards
def cap_mesh(name):
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.098, radius2=0.128, depth=0.075, location=(0, 0, 0.037))
    crown = bpy.context.active_object
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.128, depth=0.012, location=(0, 0, 0.078))
    top = bpy.context.active_object; top.scale = (1, 1.05, 1)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.101, depth=0.03, location=(0, 0, 0.016))
    band = bpy.context.active_object
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.1, depth=0.006, location=(0, -0.06, 0.004))
    visor = bpy.context.active_object; visor.scale = (0.95, 0.75, 1); visor.rotation_euler = (math.radians(-14), 0, 0)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.017, location=(0, -0.112, 0.05))
    badge = bpy.context.active_object; badge.scale = (1, 0.35, 1.2)
    navy = flat("cap_navy", "#1D2C5E", 0.55); black = flat("cap_black", "#0B0B0B", 0.15); gold = flat("cap_gold", "#E8B53A", 0.25, 0.9)
    crown.data.materials.append(navy); top.data.materials.append(navy); band.data.materials.append(black)
    visor.data.materials.append(black); badge.data.materials.append(gold)
    for o in (top, band, visor, badge): o.select_set(True)
    crown.select_set(True); bpy.context.view_layer.objects.active = crown
    bpy.ops.object.join(); crown.name = name
    bpy.ops.object.shade_smooth()
    link(crown, C_FX); return crown
def beret(name):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.135)
    b = bpy.context.active_object; b.scale = (1, 1, 0.32); b.name = name
    bpy.ops.object.transform_apply(scale=True); bpy.ops.object.shade_smooth()
    b.data.materials.append(flat("beret_black", "#141414", 0.75)); link(b, C_FX); return b
def phone(name):
    bpy.ops.mesh.primitive_cube_add(size=1); p = bpy.context.active_object; p.scale = (0.072, 0.009, 0.148); p.name = name
    bpy.ops.object.transform_apply(scale=True)
    bv = p.modifiers.new("bev", 'BEVEL'); bv.width = 0.008; bv.segments = 4
    p.data.materials.append(flat("phone_case", "#E04A3A", 0.3)); link(p, C_FX)
    bpy.ops.mesh.primitive_plane_add(size=1); s = bpy.context.active_object; s.scale = (0.064, 0.135, 1)
    s.rotation_euler = (math.radians(90), 0, 0); s.location = (0, 0.0047, 0); bpy.ops.object.transform_apply(scale=True, rotation=True)
    s.data.materials.append(flat("phone_screen", "#7FD3FF", 0.1, emit=2.0)); s.parent = p; link(s, C_FX)
    return p
caps = {c.name: cap_mesh("Cap_" + c.name) for c in (cop, cop2, cop3)}
berets = {c.name: beret("Beret_" + c.name) for c in (adam, mia)}
ph = phone("Phone")
bpy.ops.import_scene.gltf(filepath=SK + "/money.glb")
imported = list(bpy.context.selected_objects)
note_src = next(o for o in imported if "banknote" in o.name)
note = note_src.copy(); note.data = note_src.data.copy(); note.parent = None; link(note, C_FX)
for o in imported: bpy.data.objects.remove(o)
note.matrix_world = Matrix.Identity(4)
dims = note.dimensions; s_ = 0.155 / max(dims); note.scale = (s_, s_, s_)
bpy.context.view_layer.objects.active = note; note.select_set(True); bpy.ops.object.transform_apply(scale=True)
# centre the note's geometry
co = np.zeros(len(note.data.vertices) * 3); note.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3); co -= (co.min(0) + co.max(0)) / 2
note.data.vertices.foreach_set("co", co.ravel()); note.name = "Banknote"
cardmat = imgmat("card_thumbs", TD + "/card_thumbsdown.png", 0.45)
woodm = flat("stick_wood", "#B07A44", 0.6)
def paddle(name):
    bpy.ops.mesh.primitive_plane_add(size=1); c = bpy.context.active_object; c.scale = (0.36, 0.27, 1); c.name = name
    c.rotation_euler = (math.radians(90), 0, 0); c.location = (0, 0, 0.30); bpy.ops.object.transform_apply(scale=True, rotation=True, location=True)
    sol = c.modifiers.new("thick", 'SOLIDIFY'); sol.thickness = 0.006
    c.data.materials.append(cardmat)
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.013, depth=0.36, location=(0, 0.01, 0.06))
    st = bpy.context.active_object; st.data.materials.append(woodm); st.parent = c; link(st, C_FX)
    link(c, C_FX); return c, st

# ----------------------------------------------------------------- cars
def import_car(path, pick=None, length=4.5, name="car"):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == 'MESH']
    bpy.context.view_layer.update()
    def ctr(o):
        p = [o.matrix_world @ Vector(c) for c in o.bound_box]; return sum(p, Vector()) / 8
    if pick:
        xs = [ctr(o).x for o in meshes]; midx = (min(xs) + max(xs)) / 2
        meshes_k = [o for o in meshes if (ctr(o).x < midx) == (pick == "left")]
    else: meshes_k = meshes
    keep = set(o.name for o in meshes_k)
    # bake world transforms into the meshes, join-free: parent everything to one empty at the car's ground centre
    pts = np.array([list(o.matrix_world @ Vector(c)) for o in meshes_k for c in o.bound_box]); lo, hi = pts.min(0), pts.max(0)
    sc_ = length / (hi[1] - lo[1])
    root = bpy.data.objects.new(name, None); C_CARS2.objects.link(root)
    for o in meshes_k:
        mw = o.matrix_world.copy(); o.parent = None
        o.matrix_world = Matrix.Scale(sc_, 4) @ Matrix.Translation(Vector((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))) @ mw
        link(o, C_CARS2); o.parent = root
    for o in new:
        if o.name not in keep: bpy.data.objects.remove(o)
    return root, meshes_k
redcar, redparts = import_car(SK + "/volvo.glb", pick="left", length=4.6, name="RedCar")
for o in redparts:
    if "Cube.006_glass" in o.name: bpy.data.objects.remove(o)        # driver/passenger front windows rolled down
redparts = [o for o in redcar.children]
bluecar, _ = import_car(SK + "/volvo.glb", pick="right", length=4.6, name="BlueCar")
taxi, _ = import_car(SK + "/taxi.glb", length=4.6, name="Taxi")
vaz, _ = import_car(SK + "/vaz.glb", length=4.2, name="TealCar")
# glossy car paint
for o in list(redcar.children) + list(bluecar.children):
    for m in o.data.materials:
        if m and ("main_body" in m.name or "body2" in m.name):
            b = m.node_tree.nodes.get("Principled BSDF")
            if b:
                b.inputs["Coat Weight"].default_value = 0.8; b.inputs["Roughness"].default_value = 0.25
                if "main_body" in m.name: b.inputs["Base Color"].default_value = (*hexc("#D81E1E"), 1)
def car_at(root, f, x, y, heading_deg, key=True):
    root.location = (x, y, 0); root.rotation_euler = (0, 0, math.radians(heading_deg))
    if key: root.keyframe_insert("location", frame=f); root.keyframe_insert("rotation_euler", frame=f)
# heading: car modelled nose -Y; heading +90 => nose +X

# ----------------------------------------------------------------- cameras
cams = {}
def camera(name, lens=35, fstop=None):
    c = bpy.data.objects.new(name, bpy.data.cameras.new(name)); C_CAM.objects.link(c)
    c.data.lens = lens; c.data.sensor_width = 36; c.data.clip_start = 0.05; c.data.clip_end = 400
    if fstop: c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fstop
    cams[name] = c; return c
def ck(c, f, loc, tgt, lens=None):
    c.location = loc; c.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_euler", frame=f)
    if lens: c.data.lens = lens; c.data.keyframe_insert("lens", frame=f)
def bind(name, f):
    m = sc.timeline_markers.new(name, frame=f); m.camera = cams[name]

# ----------------------------------------------------------------- bake helpers
def bones_world(c, bone):
    return c.rig.matrix_world @ c.rig.pose.bones[bone].matrix
CUTS = [a for n, a, b in SHOTS]
def hold_rule(obj, extra=()):
    ad = obj.animation_data
    if not ad or not ad.action: return
    fr = sorted(set(CUTS) | set(extra))
    for fc in clib.fcurves_of(ad.action):
        if fc.data_path.startswith("hide"): continue
        kps = sorted(fc.keyframe_points, key=lambda k: k.co.x)
        for F in fr:
            prev = [k for k in kps if k.co.x < F]
            if prev: prev[-1].interpolation = 'CONSTANT'
def bake(obj, segs, step=1):
    """segs: list of (f0, f1, char|None, bone|None, offset|None). Continuous across switches (offset from the
    object's world matrix at the switch frame) unless an explicit offset is given."""
    for c in ALL: hold_rule(c.rig, HOLD.get(c.name, ()))
    for c in ALL: c.body.modifiers["Armature"].show_viewport = False
    cur = None
    for f0, f1, c, bone, off in segs:
        sc.frame_set(f0)
        if c is None:
            M = cur if cur is not None else obj.matrix_world.copy()
            if off is not None: M = off
            obj.matrix_world = M; obj.keyframe_insert("location", frame=f0); obj.keyframe_insert("rotation_euler", frame=f0); obj.keyframe_insert("scale", frame=f0)
            cur = M; continue
        B = bones_world(c, bone)
        if off is None:
            off = B.inverted() @ (cur if cur is not None else obj.matrix_world)
        for f in range(f0, f1 + 1, step):
            sc.frame_set(f); M = bones_world(c, bone) @ off
            obj.matrix_world = M
            obj.keyframe_insert("location", frame=f); obj.keyframe_insert("rotation_euler", frame=f); obj.keyframe_insert("scale", frame=f)
            cur = M
    for c in ALL: c.body.modifiers["Armature"].show_viewport = True
    sc.frame_set(1)

def head_top_matrix(c, dz=0.0, fwd=0.0, tilt=0.0):
    """armature-space matrix for a hat sitting on the head at rest."""
    H = c.H
    me = c.body.data; co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    top = co[co[:, 2] > H - 0.06]
    p = Vector(((top[:, 0].min() + top[:, 0].max()) / 2, (top[:, 1].min() + top[:, 1].max()) / 2, H - 0.075 + dz))
    p.y += fwd
    return Matrix.Translation(p) @ Euler((math.radians(tilt), 0, 0)).to_matrix().to_4x4()

def grip_offset(c, side, bone_frac=0.55, out=0.0, palm=0.0):
    """matrix in the hand bone's pose space at the hand's centre (inside the closed hand)."""
    s = ".L" if side == "L" else ".R"
    b = c.rig.data.bones["hand" + s]
    L = (b.tail_local - b.head_local).length
    return Matrix.Translation(Vector((out, L * bone_frac, palm)))

# =================================================================== S01 + S02: the bribe (f1-511)
# red car stopped in the south lane heading +X; driver window on the north side (y = -1.55)
CX = 30.0
car_at(redcar, 1, CX, 2.6, -90)
car_at(redcar, 300, CX, 2.6, -90)
car_at(redcar, 330, CX - 0.6, 2.6, -90)
car_at(redcar, 420, CX - 18, 2.6, -90)
car_at(redcar, 510, CX - 40, 2.6, -90)
# Harold seated behind the wheel: body faces +X, his left side (window) toward +Y
harold.rig.parent = redcar
clib.place(harold, (0.38, -0.15, 0.0), 0, 1)
clib.hips(harold, (0, 0.18, -0.42), 1)            # sit: hips back and down, feet stay forward under the dash
for side, s in (("L", ".L"), ("R", ".R")):
    clib.foot(harold, side, harold.lm["ankle" + s] + Vector((0, -0.45, 0.1)), 1)
    clib.set_loc(harold, "pole_leg" + s, harold.lm["knee" + s] + Vector((0, -0.8, 0.4)), 1)
clib.hand(harold, "R", (-0.05, -0.38, -0.32), 1, pole=(-0.2, 0.3, -0.2))       # right hand on the wheel
for f in (1, 250): clib.hand(harold, "R", (-0.05, -0.38, -0.32), f)
# left hand out of the window holding the note, slides out f1-120, holds, withdraws after f160
clib.hand(harold, "L", (0.40, -0.22, 0.04), 1, pole=(0.3, 0.3, -0.3))
clib.hand(harold, "L", (0.64, -0.20, 0.06), 100)
clib.hand(harold, "L", (0.66, -0.20, 0.06), 150)
clib.hand(harold, "L", (0.67, -0.20, 0.07), 165)
clib.hand(harold, "L", (0.22, -0.30, 0.02), 215)
clib.rot(harold, "head", (0, 0, -25), 1); clib.rot(harold, "head", (5, 0, -35), 120); clib.rot(harold, "head", (0, 0, -10), 240)
clib.rot(harold, "head", (0, 0, 15), 330)
# cop standing at the window facing -Y (toward the car), his right hand comes up under the note
clib.place(cop, (CX - 0.15, 0.72, 0.0), 180, 1)
clib.hand(cop, "R", (0.02, -0.30, -0.42), 1, pole=(-0.2, 0.3, -0.3))
clib.hand_rest(cop, "R", 1)
def wrist_for_grip(c, side, gw, frame):
    sc.frame_set(frame)
    a = c.rig.matrix_world.inverted() @ gw
    s_ = ".L" if side == "L" else ".R"
    return a + Vector((0, 0.07, 0.02))
sc.frame_set(150)
gripW = harold.rig.matrix_world @ harold.rig.pose.bones["hand.L"].matrix @ grip_offset(harold, "L", 0.62).translation
tW = wrist_for_grip(cop, "R", gripW, 150)
clib.set_loc(cop, "IK_hand.R", tW + Vector((0, 0.10, -0.06)), 110)
clib.set_loc(cop, "IK_hand.R", tW, 150)
clib.set_loc(cop, "IK_hand.R", tW + Vector((0, 0.03, 0)), 165)
clib.hand(cop, "R", (0.16, -0.22, -0.30), 215)     # tucks it toward the chest pocket
clib.hand(cop, "R", (0.15, -0.18, -0.28), 250)
clib.hand_rest(cop, "R", 290)
clib.rot(cop, "head", (12, 0, 0), 1); clib.rot(cop, "head", (14, 0, 25), 175); clib.rot(cop, "head", (14, 0, -25), 205)
clib.rot(cop, "head", (5, 0, 0), 240)
# S02: cop waves the car on with his left arm, then steps back to the kerb
clib.hand_rest(cop, "L", 270)
clib.hand(cop, "L", (0.35, -0.25, -0.15), 310, pole=(0.3, 0.3, -0.2)); clib.hand(cop, "L", (0.42, 0.05, -0.12), 335)
clib.hand(cop, "L", (0.35, -0.25, -0.15), 360); clib.hand(cop, "L", (0.42, 0.05, -0.12), 385); clib.hand_rest(cop, "L", 420)
clib.rot(cop, "head", (0, 0, -30), 330); clib.rot(cop, "head", (0, 0, -55), 420); clib.rot(cop, "head", (0, 0, 0), 500)
# the note: in Harold's left hand f1-150, in the cop's right hand f150-240, then gone (in the pocket)
nb = harold.rig.data.bones["hand.L"]
bake(note, [(1, 150, harold, "hand.L", grip_offset(harold, "L", 0.62) @ Euler((0, math.radians(90), math.radians(15))).to_matrix().to_4x4()),
            (150, 245, cop, "hand.R", None)], step=1)
vis([note], [(1, 246)])
shots_vis([harold.rig, harold.body], ["S01", "S02", "S09b"])

# cameras S01/S02
c1 = camera("S01", 32)
ck(c1, 1, (CX - 2.9, -0.95, 1.3), (CX + 0.1, 1.6, 1.05)); ck(c1, 250, (CX - 2.4, -0.6, 1.28), (CX + 0.05, 1.6, 1.05))
bind("S01", 1)
c2 = camera("S02", 24)
ck(c2, 253, (CX - 2.4, -0.6, 1.28), (CX + 0.05, 1.6, 1.05)); ck(c2, 330, (CX - 3.6, -2.6, 3.4), (CX - 2.0, 2.4, 0.9))
ck(c2, 420, (CX - 2.0, -4.6, 6.2), (CX - 10, 2.2, 0.5)); ck(c2, 510, (CX - 1.0, -5.0, 7.4), (CX - 24, 2.2, 0.5))
bind("S02", 253)

# =================================================================== S03: corruption everywhere (511-700) + mayor (700-823)
# three more bribes along the street, seen from a high wide; a gold glint pops at each hand-over
glintm = flat("glint_gold", "#FFD24A", 0.2, emit=25.0)
pairs = [(cop2, bluecar, -8.0, 560), (cop3, vaz, -22.0, 600), (cop, taxi, 12.0, 640)]
for c, car, x, fg in pairs:
    car_at(car, 511, x, -2.6, 90)
    clib.place(c, (x + 0.05, -0.75, 0.0), 0, 511)
    clib.hand_rest(c, "R", 511); clib.hand(c, "R", (0.12, -0.48, -0.38), fg - 15, pole=(-0.2, 0.3, -0.3)); clib.hand(c, "R", (0.16, -0.22, -0.30), fg + 30)
    clib.hand_rest(c, "R", fg + 70)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.12); g = bpy.context.active_object; g.name = "Glint"
    g.data.materials.append(glintm); link(g, C_FX)
    g.location = (x + 0.0, -1.35, 1.05)
    g.scale = (0.01, 0.01, 0.01); g.keyframe_insert("scale", frame=fg - 4)
    g.scale = (4.0, 1.0, 4.0); g.keyframe_insert("scale", frame=fg)
    g.scale = (0.01, 0.01, 0.01); g.keyframe_insert("scale", frame=fg + 8)
    vis([g], [(fg - 5, fg + 10)])
# cop (Cole) is re-used at x=12 in S03 (he walked down the street); place back for S04
c3 = camera("S03", 28)
ck(c3, 511, (-20, 0.3, 8.5), (2, -2, 0.5)); ck(c3, 700, (-16, 0.0, 8.0), (6, -2, 0.5))
bind("S03", 511)
# mayor on the balcony seen from behind (over the shoulder), shakes his head, turns away
clib.place(leo, (0.3, 8.6, 3.05), 0, 1)
clib.hand(leo, "L", (0.05, -0.30, -0.58), 1, pole=(0.2, 0.3, 0)); clib.hand(leo, "R", (-0.05, -0.30, -0.58), 1, pole=(-0.2, 0.3, 0))
for f, z in ((700, 0), (735, 14), (752, -14), (769, 14), (786, -10), (800, 0)):
    clib.rot(leo, "head", (20, 0, z), f)
clib.rot(leo, "chest", (0, 0, 0), 790); clib.rot(leo, "chest", (0, 0, 20), 822)
c3b = camera("S03b", 24)
ck(c3b, 700, (0.55, 9.3, 5.0), (-0.1, -3.0, 0.9)); ck(c3b, 822, (0.5, 9.3, 4.95), (-0.3, -3.0, 0.9))
bind("S03b", 700)
shots_vis([leo.rig, leo.body], ["S03b", "S09"])

# =================================================================== S04: officers fired, caps tossed (823-1057)
line = [(cop, -2.2), (cop2, 0.0), (cop3, 2.2)]
for c, x in line:
    clib.place(c, (x, -0.6, 0.0), 0, 823)
    clib.neutral(c, 823)
    clib.hand(c, "R", (-0.02, -0.02, 0.30), 870, pole=(-0.3, 0.2, 0))      # hand to the cap
    clib.hand(c, "R", (-0.05, -0.08, 0.34), 880)
    clib.hand(c, "R", (-0.10, -0.25, 0.10), 895)                             # wind-up down/forward
    clib.hand(c, "R", (-0.12, -0.35, 0.42), 905)                             # toss up
    clib.hand_rest(c, "R", 940)
    clib.rot(c, "head", (0, 0, 0), 880); clib.rot(c, "head", (-12, 0, 0), 915); clib.rot(c, "head", (0, 0, 0), 960)
    clib.rot(c, "head", (0, 0, 0), 975)
    # turn and walk off screen-left (-X): turn in place by rotating the rig, then walk
    clib.place(c, (x, -0.6, 0.0), 0, 985); clib.place(c, (x, -0.6, 0.0), -90, 1000)
    clib.walk(c, 1000, 1057 + 60, 0.0, -2.4)
# caps: on heads (S01-S04), in the hand f880-905, then flying up and away
for (c, x) in line:
    cp = caps[c.name]
    hm = head_top_matrix(c, dz=0.035)
    off = c.rig.pose.bones["head"].bone.matrix_local.inverted() @ hm
    bake(cp, [(1, 880, c, "head", off), (880, 905, c, "hand.R", None)], step=2)
    sc.frame_set(905); M = cp.matrix_world.copy(); p0 = M.translation.copy()
    for k, f in enumerate(range(905, 1000, 5)):
        t = (f - 905) / 60
        cp.location = p0 + Vector((random.uniform(-0.3, 0.3) * t, random.uniform(-1, -0.5) * t, 6.0 * t - 4.9 * t * t))
        cp.rotation_euler = (t * 7, t * 5, t * 9)
        cp.keyframe_insert("location", frame=f); cp.keyframe_insert("rotation_euler", frame=f)
    vis([cp], [(1, 960)])
# the rain of caps: 260 caps fall from above and pile around the zebra crossing (stay through S05)
capsrc = caps[cop.name]
rain = []
for i in range(260):
    o = bpy.data.objects.new("RainCap", capsrc.data); C_FX.objects.link(o)
    f0 = random.randint(918, 1010); dur = random.randint(28, 48)
    x = random.gauss(0, 4.5); y = random.uniform(-4.5, 3.5)
    o.location = (x + random.uniform(-2, 2), y + random.uniform(-1, 1), 12 + random.uniform(0, 5))
    o.rotation_euler = (random.uniform(0, 6), random.uniform(0, 6), random.uniform(0, 6))
    o.keyframe_insert("location", frame=f0); o.keyframe_insert("rotation_euler", frame=f0)
    o.location = (x, y, 0.005 + random.uniform(0, 0.02)); o.rotation_euler = (random.choice([0, 0, math.pi]) + random.uniform(-0.15, 0.15), random.uniform(-0.15, 0.15), random.uniform(0, 6))
    o.keyframe_insert("location", frame=f0 + dur); o.keyframe_insert("rotation_euler", frame=f0 + dur)
    for fc in clib.fcurves_of(o.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    rain.append(o)
vis(rain, [(915, SH["S05"][1])])
for c in (cop, cop2, cop3):
    shots_vis([c.rig, c.body], ["S01", "S02", "S03", "S04"] if c is cop else ["S03", "S04"])
c4 = camera("S04", 24)
ck(c4, 823, (0.0, -8.6, 1.0), (0, 2, 1.6)); ck(c4, 905, (0.0, -8.4, 1.0), (0, 2, 3.2))
ck(c4, 960, (0.0, -8.2, 1.1), (0, 2, 6.5)); ck(c4, 1056, (0.0, -8.0, 1.2), (0, 2, 2.0))
bind("S04", 823)

# =================================================================== S05: banner + the mimes leap in (1057-1351)
bpy.ops.mesh.primitive_plane_add(size=1); ban = bpy.context.active_object; ban.name = "Banner"
ban.scale = (9.2, 2.0, 1); ban.rotation_euler = (math.radians(90), 0, 0); bpy.ops.object.transform_apply(scale=True, rotation=True)
for v in ban.data.vertices: v.co.z -= 1.0           # origin on the top edge so it unrolls downward
ban.data.materials.append(imgmat("banner", TD + "/banner_dakras.png", 0.45)); link(ban, C_FX)
ban.location = (0, 9.36, 8.95)
ban.scale = (1, 1, 0.02); ban.keyframe_insert("scale", frame=1080)
ban.scale = (1, 1, 1.0); ban.keyframe_insert("scale", frame=1135)
vis([ban], [(1080, 3241)])
def jump(c, f0, land, x0, x1, side):
    """leap in: crouch, tuck jump along X, land with a small squash (rig faces the camera, -Y)."""
    clib.place(c, (x0, 0.0, 0.0), 0, 1057)
    clib.neutral(c, f0 - 20)
    clib.hips(c, (0, 0, 0), f0 - 10); clib.hips(c, (0, 0, -0.16), f0)
    dx = x1 - x0
    mid = (f0 + land) // 2
    clib.place(c, (x0, 0.0, 0.0), 0, f0)
    c.rig.location = (x0 + dx * 0.5, 0, 0); c.rig.keyframe_insert("location", frame=mid)
    c.rig.location = (x1, 0, 0); c.rig.keyframe_insert("location", frame=land)
    clib.hips(c, (0, 0, 0.75), mid); clib.hips(c, (0, 0, -0.14), land + 4); clib.hips(c, (0, 0, 0), land + 16)
    for s, sd in (("L", ".L"), ("R", ".R")):
        a = c.lm["ankle" + sd]
        clib.foot(c, s, a, f0); clib.foot(c, s, a + Vector((0, 0.05, 0.62)), mid); clib.foot(c, s, a, land)
        clib.set_loc(c, "pole_leg" + sd, c.lm["knee" + sd] + Vector((0, -0.6, 0.3)), mid)
    sg = 1 if side == "L" else -1
    clib.hand(c, "L", (0.10, -0.25, 0.30), mid, pole=(0.3, 0.3, 0)); clib.hand(c, "R", (-0.10, -0.25, 0.30), mid, pole=(-0.3, 0.3, 0))
    # ta-da: one arm up and out, the other out to the side
    clib.hand(c, "L" if side == "L" else "R", (sg * 0.45, -0.15, 0.32), land + 14)
    clib.hand(c, "R" if side == "L" else "L", (-sg * 0.55, -0.12, -0.12), land + 14)
    clib.rot(c, "head", (0, 0, 0), land); clib.rot(c, "head", (-6, 0, -sg * 10), land + 14)
jump(adam, 1165, 1215, -7.0, -1.4, "L")
jump(mia, 1173, 1223, 7.0, 1.4, "R")
for c, br in ((adam, berets[adam.name]), (mia, berets[mia.name])):
    hm = head_top_matrix(c, dz=0.055, fwd=0.01, tilt=-10)
    off = c.rig.pose.bones["head"].bone.matrix_local.inverted() @ hm
    sc.frame_set(1); M = c.rig.matrix_world @ c.rig.pose.bones["head"].matrix @ off
    br.matrix_world = M
    con = br.constraints.new('CHILD_OF'); con.target = c.rig; con.subtarget = "head"
    con.inverse_matrix = (c.rig.matrix_world @ c.rig.pose.bones["head"].matrix).inverted()
c5 = camera("S05", 24)
ck(c5, 1057, (0.0, -8.0, 1.2), (0, 2, 2.0)); ck(c5, 1140, (0.0, -5.2, 1.3), (0, 1, 1.5)); ck(c5, 1351, (0.0, -4.3, 1.35), (0, 1, 1.35))
bind("S05", 1057)

# =================================================================== S06: instead of tickets (1351-1813)
# at the zebra: Adam writes an invisible ticket, tears it up and shrugs; the taxi creeps over the line,
# Mia stops it with an invisible wall, it rolls back; Adam waves traffic through
clib.place(adam, (-1.4, 0.0, 0.0), 0, 1351); clib.place(mia, (1.4, 0.0, 0.0), 0, 1351)
for c in (adam, mia): clib.neutral(c, 1351)
clib.place(adam, (-1.0, -1.2, 0.0), 30, 1352)
clib.place(mia, (3.3, 1.6, 0.0), -90, 1352)   # Mia faces +X, toward the oncoming taxi
for c in (adam, mia): clib.neutral(c, 1352)
# writing: left hand = pad, right hand scribbles
clib.hand(adam, "L", (-0.10, -0.32, -0.30), 1370, pole=(0.3, 0.3, -0.2)); clib.hand(adam, "R", (0.10, -0.34, -0.22), 1370, pole=(-0.3, 0.3, -0.2))
for k, f in enumerate(range(1385, 1450, 8)):
    clib.hand(adam, "R", (0.06 + 0.05 * (k % 2), -0.36, -0.24 + 0.01 * k), f)
clib.rot(adam, "head", (22, 0, 0), 1380); clib.rot(adam, "head", (22, 0, 0), 1450)
# tear: hands together then apart with a twist, toss, shrug
clib.hand(adam, "L", (-0.02, -0.36, -0.18), 1465); clib.hand(adam, "R", (0.02, -0.36, -0.18), 1465)
clib.hand(adam, "L", (-0.02, -0.36, -0.16), 1478); clib.hand(adam, "R", (0.02, -0.36, -0.20), 1478)
clib.hand(adam, "L", (-0.26, -0.30, -0.08), 1492); clib.hand(adam, "R", (0.26, -0.30, -0.22), 1492)
clib.hand(adam, "L", (-0.40, -0.25, -0.05), 1515); clib.hand(adam, "R", (0.40, -0.25, -0.05), 1515)
clib.rot(adam, "head", (-5, 0, 8), 1515)
for b in ("clavicle.L", "clavicle.R"): clib.rot(adam, b, (0, 0, 0), 1500)
clib.rot(adam, "clavicle.L", (0, 0, 0), 1500); clib.rot(adam, "chest", (0, 0, 0), 1500); clib.rot(adam, "chest", (-6, 0, 0), 1520)
clib.rot(adam, "chest", (0, 0, 0), 1560)
clib.hand_rest(adam, "L", 1560); clib.hand_rest(adam, "R", 1560)
# taxi creeps over the stop line (heading -X along the north lane), stops at Mia's wall, rolls back
car_at(taxi, 1351, 26.0, 2.6, -90); car_at(taxi, 1500, 9.0, 2.6, -90); car_at(taxi, 1560, 5.3, 2.6, -90)
car_at(taxi, 1610, 5.25, 2.6, -90); car_at(taxi, 1700, 8.2, 2.6, -90); car_at(taxi, 1813, 8.2, 2.6, -90)
clib.hand(mia, "L", (0.12, -0.45, -0.05), 1560, pole=(0.3, 0.3, -0.2)); clib.hand(mia, "R", (-0.12, -0.45, -0.05), 1560, pole=(-0.3, 0.3, -0.2))
clib.hand(mia, "L", (0.12, -0.50, 0.0), 1575); clib.hand(mia, "R", (-0.12, -0.50, 0.0), 1575)
for f, d in ((1600, -0.5), (1620, -0.58), (1640, -0.52), (1660, -0.62), (1690, -0.6)):
    clib.hand(mia, "L", (0.14, d, 0.0), f); clib.hand(mia, "R", (-0.14, d, 0.0), f)
clib.place(mia, (3.3, 1.6, 0.0), -90, 1600); clib.place(mia, (3.8, 1.6, 0.0), -90, 1700)
clib.walk(mia, 1600, 1700, 0.0, -0.4, stride=0.25, big=1.2)
clib.rot(mia, "chest", (0, 0, 0), 1600); clib.rot(mia, "chest", (10, 0, 0), 1620); clib.rot(mia, "chest", (10, 0, 0), 1690); clib.rot(mia, "chest", (0, 0, 0), 1720)
clib.hand_rest(mia, "L", 1735); clib.hand_rest(mia, "R", 1735)
# Adam directs traffic: left arm points out, right arm sweeps across (no crossing of the body)
clib.place(adam, (-1.0, -1.2, 0.0), 30, 1690)
clib.hand(adam, "L", (0.55, -0.15, -0.02), 1715, pole=(0.3, 0.3, 0))
for k, f in enumerate(range(1715, 1813, 24)):
    clib.hand(adam, "R", (-0.40, -0.25, 0.0), f, pole=(-0.3, 0.3, 0)); clib.hand(adam, "R", (-0.12, -0.45, 0.02), f + 12)
clib.rot(adam, "head", (0, 0, 35), 1715); clib.rot(adam, "head", (0, 0, -20), 1780)
c6 = camera("S06", 26)
ck(c6, 1351, (-0.4, -3.9, 1.45), (-1.0, -1.2, 1.2)); ck(c6, 1540, (-0.3, -3.6, 1.45), (-1.0, -1.2, 1.2))
ck(c6, 1560, (4.9, -1.8, 1.35), (3.9, 2.0, 1.1)); ck(c6, 1690, (5.1, -1.6, 1.35), (4.2, 2.0, 1.1))
ck(c6, 1700, (-0.4, -4.0, 1.45), (-1.0, -1.2, 1.25)); ck(c6, 1813, (-0.5, -3.7, 1.45), (-1.0, -1.2, 1.25))
bind("S06", 1351)
vis(rain, [(915, SH["S05"][1])])

# =================================================================== S07/S08: the mirror (1813-2371)
# Benny jaywalks across the road at x=20 (north kerb -> south), eyes on his phone; Adam copies him 1 m behind
JX = 20.0
clib.place(benny, (JX, 6.4, 0.15), 0, 1813); clib.neutral(benny, 1813)
clib.place(adam, (JX + 0.75, 7.6, 0.15), 0, 1813); clib.neutral(adam, 1813)
clib.hand(benny, "R", (0.10, -0.30, -0.12), 1813, pole=(-0.3, 0.3, -0.2)); clib.rot(benny, "head", (28, 0, 0), 1813)
clib.walk(benny, 1820, 1940, 0.0, -4.4, stride=0.55)
clib.walk(adam, 1835, 1955, 0.0, -4.2, stride=0.6, big=2.2, lift=0.14)
for f in range(1820, 1950, 20): clib.hand(benny, "R", (0.10, -0.30, -0.12), f)
for f in range(1835, 1960, 20): clib.hand(adam, "R", (0.10, -0.30, -0.08), f, pole=(-0.3, 0.3, -0.2))
clib.rot(adam, "head", (28, 0, 0), 1835)
# Benny stops: Adam freezes on one leg; then both walk on to mid-road
clib.place(benny, (JX, 6.4, 0.15), 0, 1852); clib.place(benny, (JX, 6.4, 0.0), 0, 1864)
clib.walk(benny, 1995, 2070, -4.4, -6.8, stride=0.55)
clib.place(adam, (JX + 0.75, 7.6, 0.15), 0, 1900); clib.place(adam, (JX + 0.75, 7.6, 0.0), 0, 1914)
clib.foot(adam, "L", adam.lm["ankle.L"] + Vector((0, -4.2, 0.32)), 1960); clib.foot(adam, "L", adam.lm["ankle.L"] + Vector((0, -4.2, 0.32)), 2005)
clib.walk(adam, 2008, 2080, -4.2, -6.4, stride=0.6, big=2.2, lift=0.14)
for f in range(1995, 2080, 20): clib.hand(benny, "R", (0.10, -0.30, -0.12), f)
bake(ph, [(1813, 2099, benny, "hand.R", grip_offset(benny, "R", 0.55) @ Euler((math.radians(-60), 0, 0)).to_matrix().to_4x4())], step=2)
vis([ph], [(1813, 2100)])
c7 = camera("S07", 26)
ck(c7, 1813, (JX - 0.3, 3.0, 1.5), (JX + 0.3, 7.0, 1.2)); ck(c7, 1940, (JX - 0.3, -1.3, 1.5), (JX + 0.3, 2.8, 1.15)); ck(c7, 1995, (JX - 0.3, -1.4, 1.5), (JX + 0.3, 2.7, 1.15)); ck(c7, 2077, (JX - 0.3, -3.7, 1.5), (JX + 0.3, 0.4, 1.15))
bind("S07", 1813)
# S08: bystanders on the south sidewalk point and laugh; Benny's shoulders drop, he turns back to the kerb
crowd = [(frank, JX - 2.2, -6.9, 20), (harold2, JX - 0.9, -7.4, 5), (frank2, JX + 1.2, -7.2, -10), (benny2, JX + 2.6, -6.8, -25)]
for c, x, y, rz in crowd:
    clib.place(c, (x, y, 0.15), 180 + rz, 2077); clib.neutral(c, 2077)
    side = "R" if rz >= 0 else "L"; sg = -1 if side == "R" else 1
    clib.hand(c, side, (sg * 0.12, -0.55, -0.05), 2120, pole=(sg * 0.3, 0.3, -0.2))
    clib.hand(c, side, (sg * 0.12, -0.55, -0.05), 2250); clib.hand_rest(c, side, 2290)
    for k, f in enumerate(range(2110, 2300, 9)):
        clib.rot(c, "chest", (-4 if k % 2 else 3, 0, 0), f + random.randint(0, 3))
        clib.rot(c, "head", (-12 if k % 2 else -4, 0, 0), f)
# Benny (mid-road) re-based at f2100 (pose unchanged), hangs his head, turns round and walks back north
HOLD.setdefault("Benny", set()).add(2100)
clib.place(benny, (JX, 6.4, 0.0), 0, 2099); clib.place(benny, (JX, -0.4, 0.0), 0, 2100)
clib.hips(benny, (0, 0, 0), 2100); clib.feet_rest(benny, 2100)
clib.rot(benny, "head", (28, 0, 0), 2150); clib.rot(benny, "head", (40, 0, 0), 2185)
clib.rot(benny, "chest", (0, 0, 0), 2150); clib.rot(benny, "chest", (12, 0, 0), 2185)
clib.hand_rest(benny, "R", 2160); clib.hand_rest(benny, "L", 2160)
clib.place(benny, (JX, -0.4, 0.0), 0, 2200); clib.place(benny, (JX, -0.4, 0.0), 180, 2226)
clib.walk(benny, 2228, 2340, 0.0, -3.6, stride=0.5, arm=0.06)
clib.hand_rest(adam, "R", 2100); clib.rot(adam, "head", (0, 0, 0), 2100)
clib.rot(adam, "head", (0, 0, 0), 2280); clib.rot(adam, "head", (18, 0, 0), 2300); clib.rot(adam, "head", (0, 0, 0), 2320)
clib.rot(adam, "chest", (0, 0, 0), 2300); clib.rot(adam, "chest", (25, 0, 0), 2325); clib.rot(adam, "chest", (0, 0, 0), 2360)
c8 = camera("S08", 35)
ck(c8, 2077, (JX + 5.5, 1.5, 1.4), (JX, -0.5, 1.2)); ck(c8, 2090, (JX + 2.6, -2.6, 1.5), (JX - 0.3, -7.0, 1.35))
ck(c8, 2190, (JX + 2.4, -2.8, 1.5), (JX + 0.3, -7.0, 1.35)); ck(c8, 2200, (JX + 5.8, -2.0, 1.45), (JX, 0.3, 1.2))
ck(c8, 2370, (JX + 5.2, -2.4, 1.45), (JX, 0.8, 1.2))
bind("S08", 2077)
shots_vis([benny.rig, benny.body], ["S07", "S08", "S09b"])
shots_vis([harold2.rig, harold2.body], ["S08"])

# =================================================================== S09: the cards (2371-2761)
clib.place(leo, (0.3, 8.6, 3.05), 0, 2371); clib.neutral(leo, 2371)
clib.hand(leo, "R", (-0.08, -0.30, -0.25), 2371, pole=(-0.3, 0.3, -0.2)); clib.hand(leo, "L", (0.08, -0.30, -0.25), 2371, pole=(0.3, 0.3, -0.2))
clib.hand(leo, "R", (-0.10, -0.15, -0.35), 2410); clib.hand(leo, "L", (0.10, -0.15, -0.35), 2410)
clib.hand(leo, "R", (-0.12, -0.50, 0.12), 2428); clib.hand(leo, "L", (0.12, -0.50, 0.12), 2428)
clib.hand(leo, "R", (-0.12, -0.45, -0.10), 2470); clib.hand(leo, "L", (0.12, -0.45, -0.10), 2470)
clib.rot(leo, "head", (-5, 0, 0), 2371); clib.rot(leo, "head", (15, 0, 0), 2440)
clib.rot(leo, "chest", (0, 0, 0), 2410); clib.rot(leo, "chest", (-8, 0, 0), 2428); clib.rot(leo, "chest", (5, 0, 0), 2470)
cards = []
for i in range(70):
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.active_object; o.scale = (0.2, 0.15, 1); o.name = "FlyCard"
    o.data.materials.append(cardmat); link(o, C_FX)
    o.location = (0.2 + random.uniform(-0.1, 0.1), 8.2, 3.9); o.rotation_euler = (0, 0, 0); o.scale = (0.2, 0.15, 1)
    o.keyframe_insert("location", frame=2428); o.keyframe_insert("rotation_euler", frame=2428)
    tx, ty = random.uniform(-9, 9), random.uniform(-6, 7.5)
    o.location = (tx * 0.4, 6.5 + random.uniform(-1, 1), 5.2 + random.uniform(0, 1.5)); o.rotation_euler = (random.uniform(-3, 3), random.uniform(-3, 3), random.uniform(0, 6))
    o.keyframe_insert("location", frame=2450); o.keyframe_insert("rotation_euler", frame=2450)
    o.location = (tx, ty, 0.02 if abs(ty) < 5 else 0.17); o.rotation_euler = (0, 0, random.uniform(0, 6))
    fl = random.randint(2490, 2540); o.keyframe_insert("location", frame=fl); o.keyframe_insert("rotation_euler", frame=fl)
    cards.append(o)
vis(cards, [(2428, 2520)])
c9 = camera("S09", 24)
ck(c9, 2371, (1.6, 4.6, 2.0), (0.3, 8.6, 4.4)); ck(c9, 2519, (2.0, 4.0, 2.0), (0.0, 7.0, 3.6))
bind("S09", 2371)
# S09b: the red car speeds through, residents raise thumbs-down paddles, it brakes and creeps
RX = -14.0
res = [(frank, RX - 1.0, 5.55, 0), (benny, RX + 0.7, 5.75, 0), (frank2, RX + 2.4, 5.5, 0), (benny2, RX + 4.1, 5.7, 0)]
pads = []
for c, x, y, rz in res:
    clib.place(c, (x, y, 0.15), rz, 2520); clib.neutral(c, 2520)
    clib.hand(c, "R", (-0.05, -0.25, -0.30), 2540, pole=(-0.3, 0.3, -0.2))
    clib.hand(c, "R", (-0.10, -0.42, 0.10), 2575)
    clib.hand(c, "R", (-0.10, -0.40, 0.14), 2690)
    clib.rot(c, "head", (0, 0, 0), 2560)
    clib.rot(c, "head", (0, 0, -40), 2590); clib.rot(c, "head", (0, 0, 10), 2650); clib.rot(c, "head", (0, 0, 35), 2730)
    pad, stick = paddle("Paddle_" + c.name)
    for c_ in ALL: hold_rule(c_.rig, HOLD.get(c_.name, ()))
    for c_ in ALL: c_.body.modifiers["Armature"].show_viewport = False
    for f in range(2520, 2762, 2):
        sc.frame_set(f)
        gp = bones_world(c, "hand.R") @ grip_offset(c, "R", 0.45).translation
        pad.location = gp + Vector((0, -0.02, -0.02)); pad.rotation_euler = (math.radians(-8), 0, math.radians(4 * math.sin(f * 0.21)))
        pad.keyframe_insert("location", frame=f); pad.keyframe_insert("rotation_euler", frame=f)
    for c_ in ALL: c_.body.modifiers["Armature"].show_viewport = True
    vis([pad, stick], [SH["S09b"]])
    pads.append(pad)
shots_vis([frank.rig, frank.body, frank2.rig, frank2.body, benny2.rig, benny2.body], ["S08", "S09b"])
shots_vis([cop2.rig, cop2.body], ["S03", "S04"])
car_at(redcar, 2520, RX + 42, 2.6, -90); car_at(redcar, 2600, RX + 7, 2.6, -90)
car_at(redcar, 2640, RX + 1.0, 2.6, -90); car_at(redcar, 2761, RX - 3.0, 2.6, -90)
redcar.rotation_euler = (math.radians(2.5), 0, math.radians(-90)); redcar.keyframe_insert("rotation_euler", frame=2628)
redcar.rotation_euler = (0, 0, math.radians(-90)); redcar.keyframe_insert("rotation_euler", frame=2650)
clib.place(harold, (0.38, -0.15, 0.0), 0, 2520)
clib.hand(harold, "L", (0.22, -0.30, 0.02), 2520); clib.rot(harold, "head", (0, 0, 0), 2600); clib.rot(harold, "head", (10, 0, 30), 2660)
c9b = camera("S09b", 24)
ck(c9b, 2520, (RX + 5.2, -1.6, 1.05), (RX + 1.0, 5.6, 1.55)); ck(c9b, 2640, (RX + 5.0, -1.4, 1.05), (RX + 1.2, 5.6, 1.55))
ck(c9b, 2761, (RX + 4.8, -1.2, 1.05), (RX + 1.2, 5.6, 1.55))
bind("S09b", 2520)

# =================================================================== S10: the chart over calm traffic (2761-3103)
for c, x in ((adam, -1.2), (mia, 1.2)):
    clib.place(c, (x, 0.0, 0.0), 0, 2761); clib.neutral(c, 2761)
    clib.hand(c, "L" if x < 0 else "R", ((0.55 if x < 0 else -0.55), -0.15, 0.0), 2790, pole=((0.3 if x < 0 else -0.3), 0.3, 0))
    clib.hand(c, "R" if x < 0 else "L", ((-0.12 if x < 0 else 0.12), -0.45, 0.02), 2800, pole=((-0.3 if x < 0 else 0.3), 0.3, 0))
    for k, f in enumerate(range(2820, 3100, 30)):
        clib.hand(c, "R" if x < 0 else "L", ((-0.40 if x < 0 else 0.40), -0.25, 0.0), f); clib.hand(c, "R" if x < 0 else "L", ((-0.12 if x < 0 else 0.12), -0.45, 0.02), f + 15)
car_at(bluecar, 2761, -40, -2.6, 90); car_at(bluecar, 2950, -4.5, -2.6, 90); car_at(bluecar, 3103, -4.5, -2.6, 90)
car_at(vaz, 2761, 40, 2.6, -90); car_at(vaz, 2990, 4.5, 2.6, -90); car_at(vaz, 3103, 4.5, 2.6, -90)
car_at(taxi, 2761, 60, 2.6, -90); car_at(taxi, 3103, 10.5, 2.6, -90)
c10 = camera("S10", 24)
ck(c10, 2761, (0, -8.6, 1.6), (0, 2, 2.0)); ck(c10, 3102, (0, -8.8, 8.0), (0, 3, 0.5))
bind("S10", 2761)
# chart panel parented to the camera (upper half of the frame)
panel_m = flat("chart_panel", "#FFFFFF", 0.3, emit=0.9)
orange_m = flat("bar_before", "#FF7A1A", 0.25); teal_m = flat("bar_after", "#14B8C4", 0.25)
dark_m = flat("chart_text", "#1A2238", 0.4)
def textobj(t, size, loc, mat, parent, align='CENTER'):
    cu = bpy.data.curves.new("txt", 'FONT'); cu.body = t; cu.size = size; cu.align_x = align
    cu.font = bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", check_existing=True)
    cu.extrude = 0.002
    o = bpy.data.objects.new("txt", cu); C_FX.objects.link(o); o.data.materials.append(mat); o.parent = parent; o.location = loc
    return o
chart = bpy.data.objects.new("Chart", None); C_FX.objects.link(chart); chart.parent = c10
chart.location = (0, 0.24, -0.8)
bpy.ops.mesh.primitive_plane_add(size=1); pn = bpy.context.active_object; pn.scale = (0.44, 0.30, 1); pn.data.materials.append(panel_m); link(pn, C_FX)
bv = pn.modifiers.new("b", 'BEVEL'); pn.parent = chart; pn.location = (0, 0, -0.002)
t1 = textobj("TRAFFIC DEATHS", 0.042, (0, 0.095, 0), dark_m, chart)
t2 = textobj("BEFORE", 0.022, (-0.1, -0.125, 0), dark_m, chart); t3 = textobj("AFTER", 0.022, (0.1, -0.125, 0), dark_m, chart)
t4 = textobj("reportedly", 0.016, (0.17, 0.06, 0), dark_m, chart)
def bar(name, x, mat):
    bpy.ops.mesh.primitive_cube_add(size=1); b = bpy.context.active_object; b.name = name; b.scale = (0.11, 0.17, 0.01)
    bpy.ops.object.transform_apply(scale=True)
    for v in b.data.vertices: v.co.y += 0.085
    b.data.materials.append(mat); link(b, C_FX); b.parent = chart; b.location = (x, -0.1, 0.004)
    bm = b.modifiers.new("b", 'BEVEL'); bm.width = 0.004; bm.segments = 3
    return b
b1 = bar("BarBefore", -0.1, orange_m); b2 = bar("BarAfter", 0.1, teal_m)
for b in (b1, b2):
    b.scale = (1, 0.01, 1); b.keyframe_insert("scale", frame=2800); b.scale = (1, 1, 1); b.keyframe_insert("scale", frame=2850)
b2.keyframe_insert("scale", frame=2950); b2.scale = (1, 0.45, 1); b2.keyframe_insert("scale", frame=3040)
chart.scale = (0.01, 0.01, 0.01); chart.keyframe_insert("scale", frame=2775); chart.scale = (1.0, 1.0, 1.0); chart.keyframe_insert("scale", frame=2800)
chobjs = [pn, t1, t2, t3, t4, b1, b2]
vis(chobjs, [(2775, 3103)])

# =================================================================== S11: the bow (3103-3240)
for c, x in ((adam, -0.75), (mia, 0.75)):
    clib.place(c, (x, 0.0, 0.0), 0, 3103); clib.neutral(c, 3103)
    clib.rot(c, "spine", (0, 0, 0), 3120); clib.rot(c, "chest", (0, 0, 0), 3120)
    clib.rot(c, "spine", (22, 0, 0), 3150); clib.rot(c, "chest", (18, 0, 0), 3150); clib.rot(c, "head", (10, 0, 0), 3150)
    clib.rot(c, "spine", (22, 0, 0), 3175); clib.rot(c, "spine", (0, 0, 0), 3205); clib.rot(c, "chest", (0, 0, 0), 3205); clib.rot(c, "head", (0, 0, 0), 3205)
    sg = 1 if x < 0 else -1
    clib.hand(c, "L" if x < 0 else "R", (sg * 0.35, -0.2, -0.35), 3140, pole=(sg * 0.3, 0.3, 0)); clib.hand_rest(c, "L" if x < 0 else "R", 3210)
# Mia tips an invisible hat at the end
clib.hand(mia, "L", (0.10, -0.12, 0.20), 3215, pole=(0.3, 0.3, 0)); clib.hand(mia, "L", (0.14, -0.25, 0.26), 3232)
c11 = camera("S11", 35)
ck(c11, 3103, (0, -5.6, 1.45), (0, 0, 1.25)); ck(c11, 3240, (0, -4.3, 1.4), (0, 0, 1.2))
bind("S11", 3103)
shots_vis([adam.rig, adam.body, berets[adam.name]], ["S05", "S06", "S07", "S08", "S10", "S11"])
shots_vis([mia.rig, mia.body, berets[mia.name]], ["S05", "S06", "S10", "S11"])
shots_vis([redcar], ["S01", "S02", "S09b"]); shots_vis([bluecar, vaz], ["S03", "S10"]); shots_vis([taxi], ["S03", "S06", "S10"])
for c in (cop, cop2, cop3):
    shots_vis([caps[c.name]], ["S01", "S02", "S03", "S04"])
vis([caps[cop2.name]], [SH["S03"], SH["S04"]]); vis([caps[cop3.name]], [SH["S03"], SH["S04"]])
for c in ALL:
    hold_rule(c.rig, HOLD.get(c.name, ()))
for car in (redcar, bluecar, vaz, taxi):
    for fc in clib.fcurves_of(car.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'BEZIER'
for cm in cams.values():
    for fc in clib.fcurves_of(cm.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
sc.camera = cams["S01"]
sc.frame_set(1)
# ---- package size: repack textures as JPEG (alpha maps stay PNG), purge unused data
import tempfile
TMPD = tempfile.mkdtemp(prefix="c31tex_")
bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
for im in list(bpy.data.images):
    if im.source != 'FILE' or im.users == 0: continue
    n = im.name.lower()
    if any(k in n for k in ("alpha", "opacity", "card_thumbs", "banner", "cityhall")): continue
    if ("leaf" in n or "leaves" in n) and "diff" in n: continue   # leaf colour maps carry the cut-out alpha
    try:
        W_, H_ = im.size
        if W_ == 0: continue
        target = 2048 if "basecolor" in n else 1024
        if W_ > target: im.scale(target, max(1, target * H_ // W_))
        p = os.path.join(TMPD, "%03d.jpg" % len(os.listdir(TMPD)))
        im.file_format = 'JPEG'
        sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 88
        im.save(filepath=p, quality=88)
        new = bpy.data.images.load(p); new.colorspace_settings.name = im.colorspace_settings.name
        new.alpha_mode = 'NONE'; new.pack(); new.name = im.name + "_j"
        im.user_remap(new); bpy.data.images.remove(im)
    except Exception as e:
        print("IMG SKIP", im.name, e)
bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("BUILD SAVED", OUT)
