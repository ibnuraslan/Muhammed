"""Build the C31 plaza street set (no characters): blender -b --python set_build.py -- ASSET_DIR out.blend
Main street along X (road y -5..5), sidewalks to |y| 9, painted colonial facades both sides,
city hall (cream, balcony) on the north side at x -6..6. Sky = approved gradient #5CCFF5 -> #0E8FCF, no clouds."""
import bpy, sys, math, random, mathutils, os, numpy as np
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]
AD, OUT = A[0], A[1]
PH = AD + "/ph"; SK = AD + "/sk"
random.seed(31)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def col(name):
    c = bpy.data.collections.new(name); sc.collection.children.link(c); return c
C_SET = col("SET"); C_PROPS = col("PROPS"); C_CARS = col("CARS")

def hexc(h, a=1.0):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*c, a)

def img(path, noncolor=False):
    i = bpy.data.images.load(path, check_existing=True)
    if noncolor: i.colorspace_settings.name = 'Non-Color'
    return i

def tex_mat(name, tid, scale=1.0, tint=None, rough_mul=1.0, spec=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; Lk = nt.links
    bs = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    Lk.new(tc.outputs["UV"], mp.inputs["Vector"])
    d = PH + f"/{tid}/textures/"
    fs = os.listdir(d)
    def f(key): return next((d + x for x in fs if key in x), None)
    di = N.new("ShaderNodeTexImage"); di.image = img(f("_diff_")); Lk.new(mp.outputs[0], di.inputs[0])
    if tint:
        mix = N.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs["Factor"].default_value = 1.0
        Lk.new(di.outputs[0], mix.inputs["A"]); mix.inputs["B"].default_value = hexc(tint)
        Lk.new(mix.outputs["Result"], bs.inputs["Base Color"])
    else:
        Lk.new(di.outputs[0], bs.inputs["Base Color"])
    r = f("_rough_")
    if r:
        ri = N.new("ShaderNodeTexImage"); ri.image = img(r, True); Lk.new(mp.outputs[0], ri.inputs[0])
        mm = N.new("ShaderNodeMath"); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = rough_mul
        Lk.new(ri.outputs[0], mm.inputs[0]); Lk.new(mm.outputs[0], bs.inputs["Roughness"])
    nn = f("_nor_gl_")
    if nn:
        ni = N.new("ShaderNodeTexImage"); ni.image = img(nn, True); Lk.new(mp.outputs[0], ni.inputs[0])
        nm = N.new("ShaderNodeNormalMap"); Lk.new(ni.outputs[0], nm.inputs["Color"]); Lk.new(nm.outputs[0], bs.inputs["Normal"])
    bs.inputs["Specular IOR Level"].default_value = spec
    return m

def flat_mat(name, h, rough=0.4, metal=0.0, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hexc(h); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = hexc(h); b.inputs["Emission Strength"].default_value = emit
    return m

def plane(name, x0, x1, y0, y1, z, mat, coll=C_SET, uvscale=1.0):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for li, (u, v) in enumerate([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]):
        uv.data[li].uv = (u / uvscale, v / uvscale)
    o = bpy.data.objects.new(name, me); coll.objects.link(o); me.materials.append(mat); return o

def box(name, x0, x1, y0, y1, z0, z1, mat, coll=C_SET, uvscale=1.0):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.active_object; o.name = name
    o.scale = (x1 - x0, y1 - y0, z1 - z0); o.location = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.cube_project(cube_size=uvscale); bpy.ops.object.mode_set(mode='OBJECT')
    for c in o.users_collection: c.objects.unlink(o)
    coll.objects.link(o); o.data.materials.append(mat); return o

# ---------- ground ----------
road = tex_mat("road", "clean_asphalt", 1.0, tint="#9a9a9a")
walk = tex_mat("sidewalk", "patterned_paving", 1.0, tint="#f2dcc0")
curb = flat_mat("curb", "#d9d4cc", 0.5)
paint = flat_mat("roadpaint", "#f7f7f2", 0.45)
yellowpaint = flat_mat("yellowpaint", "#ffc21a", 0.45)
plane("road", -160, 160, -5, 5, 0, road, uvscale=4)
for s in (1, -1):
    y0, y1 = sorted((5 * s, 9.5 * s))
    box("sidewalk%d" % s, -120, 120, y0, y1, 0, 0.15, walk, uvscale=2.5)
    box("curb%d" % s, -120, 120, (5 if s > 0 else -5.2), (5.2 if s > 0 else -5), 0, 0.16, curb)
# zebra crossing at x=0 (across the road), dashed centre line
for i in range(9):
    y = -4.4 + i * 1.1
    plane("zebra%d" % i, -2.2, 2.2, y, y + 0.55, 0.004, paint)
for x in range(-118, 118, 6):
    if abs(x) < 4: continue
    plane("dash%d" % x, x, x + 3, -0.08, 0.08, 0.004, yellowpaint)
for s in (1, -1):
    plane("stopline%d" % s, 2.6 * s - (0.25 if s > 0 else 0), 2.6 * s + (0 if s > 0 else 0.25), (-5 if s > 0 else 0), (0 if s > 0 else 5), 0.004, paint)

# ---------- facades ----------
with bpy.data.libraries.load(PH + "/modular_urban_apartments_facade/modular_urban_apartments_facade_1k.blend") as (fr, to):
    to.objects = list(fr.objects)
lib = {o.name: o for o in to.objects if o}
walls = {n: o for n, o in lib.items() if n.startswith("wall_")}
inserts = [o for n, o in lib.items() if not n.startswith("wall_") and o.type == 'MESH']
def bb(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])
groups = {}
for n, w in walls.items():
    lo, hi = bb(w)
    def inside(o):
        a, b_ = bb(o); cx_, cy_, cz_ = (a.x + b_.x) / 2, (a.y + b_.y) / 2, (a.z + b_.z) / 2
        return lo.x + 0.05 < cx_ < hi.x - 0.05 and lo.z + 0.05 < cz_ < hi.z - 0.05 and abs(cy_ - (lo.y + hi.y) / 2) < 0.6
    g = [w] + [o for o in inserts if inside(o)]
    groups[n] = (g, lo)
PAL = ["#F07A3A", "#F6C445", "#22B5A6", "#EE6C93", "#3D86D6", "#8BC34A", "#F2994A", "#2EC4B6"]
def plaster(hexcol):
    return tex_mat("plaster_" + hexcol, "white_stucco", 0.5, tint=hexcol, rough_mul=0.9)
trim = flat_mat("trim_white", "#F8F4EC", 0.35)
def place_module(gname, x, z, y, facing, mat, coll):
    g, lo = groups[gname]
    g = g[:1]
    # backing panel seen through the wall openings: glossy blue glass (windows) or a painted wooden door
    unit = DOOR_U if "door" in gname else WIN_U
    pb_ = bpy.data.objects.new("unit", unit); coll.objects.link(pb_)
    pb_.location = (x + 1.5, y + (-0.0 if facing < 0 else 0.0), z + (0.0 if "door" in gname else 0.95))
    pb_.rotation_euler = (0, 0, 0 if facing < 0 else math.pi)
    for o in g:
        c = o.copy(); c.data = o.data
        coll.objects.link(c)
        off = o.matrix_world.translation - Vector((lo.x, 0, lo.z))
        rot = 0 if facing < 0 else math.pi
        c.rotation_euler = (0, 0, rot)
        R = mathutils.Matrix.Rotation(rot, 4, 'Z')
        c.location = Vector((x, y, z)) + (R @ off) + (Vector((3, 0, 0)) if facing > 0 else Vector())
        if o.name.startswith("wall_"):
            key = (o.name, mat.name)
            if key not in WALLCACHE:
                d_ = o.data.copy(); d_.materials.clear(); d_.materials.append(mat); WALLCACHE[key] = d_
            c.data = WALLCACHE[key]
WALLCACHE = {}
def _panel(name, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-1.5, 0, -1.5), (1.5, 0, -1.5), (1.5, 0, 1.5), (-1.5, 0, 1.5)], [], [(0, 1, 2, 3)]); me.materials.append(mat); return me
glassm = flat_mat("window_glass", "#1D5F8C", 0.05, metal=0.0)
glassm.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 1.0
doorm = tex_mat("door_wood", "white_stucco", 0.5, tint="#7A3E1C") if False else flat_mat("door_wood", "#6B3A1E", 0.5)
frame_white = flat_mat("frame_white", "#FBF8F2", 0.3)
shutter_m = flat_mat("shutter_green", "#1E7A62", 0.45)
def unit_mesh(name, parts):
    import bmesh
    bm = bmesh.new()
    for (x0, x1, y0, y1, z0, z1, mi) in parts:
        r = bmesh.ops.create_cube(bm, size=1.0)
        for v in r["verts"]:
            v.co.x = x0 + (v.co.x + 0.5) * (x1 - x0); v.co.y = y0 + (v.co.y + 0.5) * (y1 - y0); v.co.z = z0 + (v.co.z + 0.5) * (z1 - z0)
        for f in {f for v in r["verts"] for f in v.link_faces}: f.material_index = mi
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in (frame_white, glassm, shutter_m, doorm): me.materials.append(m)
    return me
W, Hh = 1.0, 1.5
WIN_U = unit_mesh("window_unit", [
    (-W/2, W/2, -0.03, 0.0, 0, Hh, 1),                                  # glass
    (-W/2-0.09, W/2+0.09, -0.08, 0.0, -0.09, 0.0, 0), (-W/2-0.09, W/2+0.09, -0.08, 0.0, Hh, Hh+0.09, 0),
    (-W/2-0.09, -W/2, -0.08, 0.0, 0, Hh, 0), (W/2, W/2+0.09, -0.08, 0.0, 0, Hh, 0),
    (-0.03, 0.03, -0.06, 0.0, 0, Hh, 0), (-W/2, W/2, -0.06, 0.0, Hh*0.62, Hh*0.62+0.05, 0),   # mullions
    (-W/2-0.18, W/2+0.18, -0.16, 0.0, -0.17, -0.09, 0),                   # sill
    (-W/2-0.15, W/2+0.15, -0.12, 0.0, Hh+0.09, Hh+0.22, 0),               # lintel
    (-W/2-0.56, -W/2-0.1, -0.07, -0.02, 0, Hh, 2), (W/2+0.1, W/2+0.56, -0.07, -0.02, 0, Hh, 2)])   # shutters
DOOR_U = unit_mesh("door_unit", [
    (-0.6, 0.6, -0.04, 0.0, 0, 2.3, 3),
    (-0.72, 0.72, -0.1, 0.0, 2.3, 2.45, 0), (-0.72, -0.6, -0.1, 0.0, 0, 2.3, 0), (0.6, 0.72, -0.1, 0.0, 0, 2.3, 0),
    (-0.5, 0.5, -0.05, 0.0, 1.5, 2.15, 1), (-0.02, 0.02, -0.06, 0.0, 0, 2.3, 0)])
DOORS = ["wall_door_centered_large_01", "wall_door_centered_small_01", "wall_door_centered_small_02"]
WINS = ["wall_window_centered_large_01", "wall_window_centered_small_01", "wall_window_centered_double_01", "wall_window_centered_large_02", "wall_window_centered_small_02"]
def building(x0, nbays, floors, y, facing, hexcol, coll, doorbay=None):
    mat = plaster(hexcol)
    for b in range(nbays):
        for f in range(floors):
            name = (DOORS[(b + int(x0)) % len(DOORS)] if f == 0 and (doorbay is None or b == doorbay or b % 2 == 0) else WINS[(b * 3 + f + int(x0)) % len(WINS)])
            place_module(name, x0 + b * 3, f * 3, y, facing, mat, coll)
    # cornice + parapet band and a back box so it reads solid
    w = nbays * 3
    yy = (y, y + 0.35) if facing < 0 else (y - 0.35, y)
    box("cornice", x0 - 0.1, x0 + w + 0.1, yy[0] - (0.25 if facing < 0 else 0), yy[1] + (0.25 if facing > 0 else 0), floors * 3, floors * 3 + 0.35, trim, coll)
    box("parapet", x0, x0 + w, yy[0], yy[1], floors * 3 + 0.35, floors * 3 + 1.0, mat, coll)
    by = (y + 0.02, y + 8) if facing < 0 else (y - 8, y - 0.02)
    box("bulk", x0, x0 + w, by[0], by[1], 0, floors * 3 + 0.35, mat, coll)
C_N = col("BUILDINGS_N"); C_S = col("BUILDINGS_S")
x = -48; i = 0
while x < 48:
    nb = random.choice([2, 3, 3, 4])
    if x < 6 and x + nb * 3 > -6:  # city hall slot
        x = 6; continue
    building(x, nb, random.choice([2, 3, 3]), 9.5, -1, PAL[i % len(PAL)], C_N); x += nb * 3; i += 1
    if -6 - x < 3 and x < -6: x = -6
x = -48; i = 3
while x < 48:
    nb = random.choice([2, 3, 4])
    building(x, nb, random.choice([2, 3]), -9.5, 1, PAL[(i * 5) % len(PAL)], C_S); x += nb * 3; i += 1
# city hall: cream, 4 bays x 3 floors (x -6..6), balcony across the middle two bays at the 2nd floor
C_H = col("CITYHALL")
building(-6, 4, 3, 9.5, -1, "#FFF1D6", C_H, doorbay=1)
stone = flat_mat("balcony_stone", "#EDE6D8", 0.5)
box("balcony_slab", -3.2, 3.2, 8.0, 9.5, 2.85, 3.05, stone, C_H)
for k in range(33):
    xx = -3.1 + k * 0.19
    bpy.ops.mesh.primitive_cylinder_add(radius=0.035, depth=0.85, location=(xx, 8.08, 3.47), vertices=10)
    o = bpy.context.active_object; [c.objects.unlink(o) for c in o.users_collection]; C_H.objects.link(o); o.data.materials.append(stone)
box("balcony_rail", -3.2, 3.2, 7.98, 8.18, 3.88, 3.98, stone, C_H)
for s in (-1, 1):
    box("balcony_side", 3.1 * s - 0.1, 3.1 * s + 0.1, 8.0, 9.5, 3.05, 3.98, stone, C_H)
# sign plate above the door
signm = flat_mat("sign_gold", "#D9A441", 0.3, metal=0.6)
box("hall_sign", -2.4, 2.4, 9.3, 9.45, 6.4, 6.95, signm, C_H)

# ---------- props from Poly Haven ----------
def append_ph(aid):
    with bpy.data.libraries.load(PH + f"/{aid}/{aid}_1k.blend") as (fr, to):
        to.objects = list(fr.objects)
    obs = [o for o in to.objects if o]
    root = bpy.data.objects.new(aid, None); C_PROPS.objects.link(root)
    for o in obs:
        C_PROPS.objects.link(o)
        if o.parent is None: o.parent = root
    root.hide_render = False
    return root
def inst(root, loc, rotz=0.0, s=1.0):
    e = bpy.data.objects.new(root.name + "_i", None); C_PROPS.objects.link(e)
    e.instance_type = 'COLLECTION'
    return e
def make_coll(aid, only=None):
    """collection of a Poly Haven asset; for trees keep only the geometry-nodes object (leaf instances, light)."""
    c = bpy.data.collections.new(aid)
    with bpy.data.libraries.load(PH + f"/{aid}/{aid}_1k.blend") as (fr, to):
        to.objects = [n for n in fr.objects if (only is None or only in n)]
    for o in to.objects:
        if o: c.objects.link(o)
    return c
def place(c, loc, rotz=0.0, s=1.0, coll=C_PROPS):
    e = bpy.data.objects.new(c.name + "_i", None); coll.objects.link(e)
    e.instance_type = 'COLLECTION'; e.instance_collection = c
    e.location = loc; e.rotation_euler = (0, 0, rotz); e.scale = (s, s, s); return e
lamp = make_coll("street_lamp_02"); tree = make_coll("jacaranda_tree", "geometry_nodes"); tree2 = make_coll("tree_small_02", "geometry_nodes")
bench = make_coll("modular_street_seating"); bin_ = make_coll("metal_trash_can"); hyd = make_coll("fire_hydrant"); pot = make_coll("potted_plant_02")
for xx in range(-46, 47, 14):
    for s in (1, -1):
        place(lamp, (xx + 3, 5.5 * s, 0.15), 0 if s < 0 else math.pi)
for xx in range(-42, 43, 14):
    for s in (1, -1):
        if abs(xx) < 5 and s > 0: continue
        place(tree if (xx // 14) % 2 == 0 else tree2, (xx, 7.6 * s, 0.15), random.random() * 6, 0.55 if (xx // 14) % 2 == 0 else 0.9)
for xx in (-9, 9, -25, 25):
    place(pot, (xx, 9.0, 0.15), 0, 1.6)
place(bin_, (-4.5, 6.2, 0.15)); place(hyd, (7.5, -5.7, 0.15)); place(bin_, (11.5, -6.0, 0.15))
place(bench, (-17, 8.6, 0.15), math.pi); place(bench, (17, -8.6, 0.15))

# ---------- traffic light (Sketchfab CC-BY, Japanese Traffic Light by AFX/CGMotion) ----------
bpy.ops.import_scene.gltf(filepath=SK + "/trafficlight.glb")
tl = [o for o in bpy.context.selected_objects]
tlr = bpy.data.objects.new("trafficlight", None); C_PROPS.objects.link(tlr)
for o in tl:
    for c in o.users_collection: c.objects.unlink(o)
    C_PROPS.objects.link(o)
    if o.parent is None: o.parent = tlr
tlr.location = (3.4, -5.6, 0.15); tlr.rotation_euler = (0, 0, math.pi / 2); tlr.scale = (0.85, 0.85, 0.85)

# ---------- world: approved sky gradient (no clouds) ----------
w = bpy.data.worlds.new("SkyGradient"); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; Lk = w.node_tree.links
bg = N["Background"]; tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ")
Lk.new(tc.outputs["Generated"], sep.inputs[0])
ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = hexc("#5CCFF5")
ramp.color_ramp.elements[1].position = 0.55; ramp.color_ramp.elements[1].color = hexc("#0E8FCF")
mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 1.0
Lk.new(sep.outputs["Z"], mr.inputs["Value"]); Lk.new(mr.outputs[0], ramp.inputs[0]); Lk.new(ramp.outputs[0], bg.inputs[0])
bg.inputs[1].default_value = 1.0
# light paths: camera sees the gradient, lighting gets a bright neutral-cool fill
lp = N.new("ShaderNodeLightPath"); bg2 = N.new("ShaderNodeBackground"); bg2.inputs[0].default_value = hexc("#BFE6F7"); bg2.inputs[1].default_value = 0.9
mx = N.new("ShaderNodeMixShader"); Lk.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); Lk.new(bg2.outputs[0], mx.inputs[1]); Lk.new(bg.outputs[0], mx.inputs[2])
Lk.new(mx.outputs[0], N["World Output"].inputs[0])
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 5.0; sun.data.color = (1.0, 0.93, 0.82); sun.data.angle = math.radians(1.5)
sun.rotation_euler = (math.radians(48), 0, math.radians(-35))

# ---------- render settings (final) ----------
r = sc.render; r.engine = 'CYCLES'; r.resolution_x = 1080; r.resolution_y = 1920; r.fps = 60
sc.cycles.samples = 128; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
sc.view_settings.exposure = 0.25
r.use_motion_blur = True; r.motion_blur_shutter = 0.5
sc.cycles.max_bounces = 6
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SET SAVED", OUT)
