"""C29 SmootBridge v101: scene, look, bridge set, map world, tower world. -> set.blend
blender -b --python build_set.py -- OUT.blend
Bridge axis = +Y, sidewalk top z=0 (x 0..3.2), curb edge x=0, road x<0 at z=-0.15.
Map world centred at X0=20000 (ground z=0), 4000 m wide, built from assets/ui/map_world.jpg."""
import bpy, sys, os, math, json, random
import numpy as np
from mathutils import Vector, Matrix, Euler
OUT = sys.argv[sys.argv.index("--") + 1]
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "..", "assets")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
random.seed(29)
SMOOT = 1.70
X0 = 20000.0; MAPW = 4000.0

# ---------------- render settings (final) ----------------
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps, r.fps_base = 60, 1.0
sc.frame_start, sc.frame_end = 1, 3690
r.engine = 'CYCLES'
sc.cycles.samples = 128; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 4; sc.cycles.transparent_max_bounces = 16
r.use_motion_blur = True; r.motion_blur_shutter = 0.5
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: sc.view_settings.look = 'Punchy'
sc.view_settings.exposure = 0.35
r.image_settings.file_format = 'PNG'
r.filepath = "//render/SmootBridge_v101_"

def coll(name, parent=None):
    c = bpy.data.collections.new(name); (parent or sc.collection).children.link(c); return c
C_SET = coll("SET_bridge"); C_MAP = coll("SET_map"); C_TOWER = coll("SET_tower"); C_PROTO = coll("PROTO")
def link(o, c):
    for x in list(o.users_collection): x.objects.unlink(o)
    c.objects.link(o); return o

# ---------------- world: approved sky gradient, no clouds ----------------
def hexc(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (a,)
w = bpy.data.worlds.new("SkyGradient"); sc.world = w; w.use_nodes = True
nt = w.node_tree; N = nt.nodes; L = nt.links; N.clear()
o_ = N.new("ShaderNodeOutputWorld"); bg = N.new("ShaderNodeBackground"); tc = N.new("ShaderNodeTexCoord")
sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])
mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -0.05; mr.inputs[2].default_value = 0.75
L.new(sep.outputs[2], mr.inputs[0])
ramp = N.new("ShaderNodeValToRGB"); L.new(mr.outputs[0], ramp.inputs[0])
ramp.color_ramp.elements[0].color = hexc("5CCFF5"); ramp.color_ramp.elements[1].color = hexc("0E8FCF")
ramp.color_ramp.interpolation = 'EASE'
L.new(ramp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.5
L.new(bg.outputs[0], o_.inputs[0])

# sun: warm key
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 4.2; sun.data.color = (1.0, 0.88, 0.74); sun.data.angle = math.radians(1.5)
sun.rotation_euler = Euler((math.radians(52), 0, math.radians(-150)), 'XYZ')

# ---------------- compositor grade: saturation + gentle S-curve + soft bloom ----------------
try:
    ng = bpy.data.node_groups.new("Grade", 'CompositorNodeTree'); sc.compositing_node_group = ng
    n = ng.nodes; l = ng.links
    rl = n.new("CompositorNodeRLayers")
    out = n.new("NodeGroupOutput"); ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    hs = n.new("CompositorNodeHueSat")
    hs.inputs["Saturation"].default_value = 1.32
    cu = n.new("CompositorNodeCurveRGB"); c = cu.mapping.curves[3]
    c.points[0].location = (0, 0); c.points[1].location = (1, 1)
    c.points.new(0.25, 0.22); c.points.new(0.75, 0.79); cu.mapping.update()
    gl = n.new("CompositorNodeGlare")
    try:
        gl.inputs["Type"].default_value = 'Bloom'
    except Exception:
        try: gl.glare_type = 'BLOOM'
        except Exception: pass
    for k, v in (("Threshold", 1.0), ("Strength", 0.25), ("Size", 0.5)):
        try: gl.inputs[k].default_value = v
        except Exception: pass
    l.new(rl.outputs["Image"], hs.inputs["Image"]); l.new(hs.outputs["Image"], cu.inputs["Image"])
    l.new(cu.outputs["Image"], gl.inputs["Image"]); l.new(gl.outputs["Image"], out.inputs[0])
    print("COMPOSITOR ok")
except Exception as e:
    print("COMPOSITOR failed", e)

# ---------------- materials ----------------
def mat(name, col, rough=0.5, spec=0.5, metal=0.0, emit=None, es=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = col if len(col) == 4 else tuple(col) + (1,)
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    if emit:
        b.inputs["Emission Color"].default_value = emit + (1,) if len(emit) == 3 else emit
        b.inputs["Emission Strength"].default_value = es
    return m
def texmat(name, folder, stem, scale=1.0, tint=None, rough_mul=1.0, light=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; n = nt.nodes; l = nt.links
    b = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    l.new(tc.outputs["Object"], mp.inputs[0])
    d = os.path.join(A, folder, "textures")
    def img(suffix, noncolor=False):
        fs = [f for f in os.listdir(d) if suffix in f]
        if not fs: return None
        t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(d, fs[0]))
        if noncolor: t.image.colorspace_settings.name = 'Non-Color'
        t.projection = 'BOX'; t.projection_blend = 0.2
        l.new(mp.outputs[0], t.inputs[0]); return t
    df = img("_diff_")
    if tint:
        mx = n.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
        l.new(df.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = tint + (1,)
        if light:
            m2 = n.new("ShaderNodeMix"); m2.data_type = 'RGBA'; m2.inputs[0].default_value = light
            l.new(mx.outputs[2], m2.inputs[6]); m2.inputs[7].default_value = (0.78, 0.76, 0.72, 1); l.new(m2.outputs[2], b.inputs["Base Color"])
        else:
            l.new(mx.outputs[2], b.inputs["Base Color"])
    else:
        l.new(df.outputs[0], b.inputs["Base Color"])
    rg = img("_rough_", True)
    if rg:
        mt = n.new("ShaderNodeMath"); mt.operation = 'MULTIPLY'; mt.inputs[1].default_value = rough_mul
        l.new(rg.outputs[0], mt.inputs[0]); l.new(mt.outputs[0], b.inputs["Roughness"])
    nr = []   # no tangent-space normal maps: these boxes have no UVs (garbage tangents = dark triangles)
    if nr:
        t = img("_nor_gl_", True); nm = n.new("ShaderNodeNormalMap"); l.new(t.outputs[0], nm.inputs[1]); l.new(nm.outputs[0], b.inputs["Normal"])
    return m
M_CONC = texmat("concrete", "concrete_floor_02", "concrete", 1.2, tint=(1.0, 0.97, 0.92), light=0.55)
M_ASPH = texmat("asphalt", "asphalt_02", "asphalt", 0.25, tint=(0.95, 1.0, 1.1), rough_mul=0.8, light=0.25)
M_GRANITE = mat("granite_curb", (0.62, 0.62, 0.64), 0.35, 0.6)
M_RAIL = mat("rail_teal_paint", (0.0, 0.34, 0.45), 0.28, 0.7, metal=0.3)
M_LANE = mat("lane_white", (0.85, 0.85, 0.82), 0.4)
M_LANEY = mat("lane_yellow", (0.95, 0.65, 0.05), 0.4)
M_CHALK = mat("chalk_white", (0.95, 0.95, 0.95), 0.9, 0.2)
M_GRASS = mat("bank_grass", (0.12, 0.45, 0.08), 0.8)
M_STONE = mat("bank_stone", (0.55, 0.5, 0.45), 0.6)

# water
M_WATER = bpy.data.materials.new("river_water"); M_WATER.use_nodes = True
nt = M_WATER.node_tree; b = nt.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.0, 0.33, 0.48, 1); b.inputs["Roughness"].default_value = 0.06
b.inputs["Specular IOR Level"].default_value = 0.8
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.6; nz.inputs["Detail"].default_value = 6
bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = 0.12
nt.links.new(nz.outputs[0], bm.inputs["Height"]); nt.links.new(bm.outputs[0], b.inputs["Normal"])

# paint (curb marks) with a keyable wear value: 0 fresh, 1 worn
def paintmat(name, col):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; n = nt.nodes; l = nt.links
    b = n["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.3; b.inputs["Specular IOR Level"].default_value = 0.6
    v = n.new("ShaderNodeValue"); v.name = "WEAR"; v.outputs[0].default_value = 0.0
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 18; nz.inputs["Detail"].default_value = 8
    mr = n.new("ShaderNodeMapRange"); l.new(v.outputs[0], mr.inputs["To Min"])  # wear raises the patchiness
    mx = n.new("ShaderNodeMix"); mx.data_type = 'RGBA'
    ma = n.new("ShaderNodeMath"); ma.operation = 'MULTIPLY'; l.new(v.outputs[0], ma.inputs[0]); l.new(nz.outputs[0], ma.inputs[1])
    ma2 = n.new("ShaderNodeMath"); ma2.operation = 'MULTIPLY'; ma2.inputs[1].default_value = 1.6; l.new(ma.outputs[0], ma2.inputs[0])
    l.new(ma2.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = col; mx.inputs[7].default_value = (0.42, 0.41, 0.38, 1)
    l.new(mx.outputs[2], b.inputs["Base Color"])
    return m
M_PAINT = paintmat("smoot_paint", (1.0, 0.62, 0.0, 1))

def box(name, x0, x1, y0, y1, z0, z1, m, c=C_SET, bevel=0.0):
    me = bpy.data.meshes.new(name)
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me.from_pydata(v, [], f); me.materials.append(m)
    o = bpy.data.objects.new(name, me); c.objects.link(o)
    if bevel:
        bv = o.modifiers.new("bev", 'BEVEL'); bv.width = bevel; bv.segments = 2
    return o
def cyl(name, rad, h, m, c=C_SET, verts=16):
    me = bpy.data.meshes.new(name); import bmesh
    bmx = bmesh.new(); bmesh.ops.create_cone(bmx, cap_ends=True, segments=verts, radius1=rad, radius2=rad, depth=h)
    bmesh.ops.translate(bmx, verts=bmx.verts, vec=(0, 0, h / 2)); bmx.to_mesh(me); bmx.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m); o = bpy.data.objects.new(name, me); c.objects.link(o); return o

Y0, Y1 = -40.0, 660.0
# deck
box("sidewalk", 0, 3.2, Y0, Y1, -0.35, 0.0, M_CONC)
box("curb", -0.22, 0.0, Y0, Y1, -0.35, 0.01, M_GRANITE)
box("road", -14.0, -0.22, Y0, Y1, -0.5, -0.15, M_ASPH)
box("curb_far", -14.22, -14.0, Y0, Y1, -0.5, 0.01, M_GRANITE)
box("sidewalk_far", -17.2, -14.22, Y0, Y1, -0.5, 0.0, M_CONC)
for nm, x0, x1 in (("fascia_near", 3.2, 3.45), ("fascia_far", -17.45, -17.2)):
    box(nm, x0, x1, Y0, Y1, -1.6, 0.05, M_RAIL)
box("deck_under", -17.2, 3.2, Y0, Y1, -1.5, -0.5, M_RAIL)
# lane markings (dashes via array)
for nm, x, m, dash in (("lane_a", -3.6, M_LANE, True), ("lane_c1", -7.05, M_LANEY, False), ("lane_c2", -7.25, M_LANEY, False), ("lane_b", -10.6, M_LANE, True)):
    if dash:
        o = box(nm, x - 0.07, x + 0.07, Y0, Y0 + 3.0, -0.149, -0.146, m)
        a = o.modifiers.new("arr", 'ARRAY'); a.count = int((Y1 - Y0) / 9.0); a.use_relative_offset = False
        a.use_constant_offset = True; a.constant_offset_displace = (0, 9.0, 0)
    else:
        box(nm, x - 0.06, x + 0.06, Y0, Y1, -0.149, -0.146, m)
# railings: posts + rails (painted steel)
for side, x in (("near", 3.3), ("far", -17.3)):
    p = cyl("rail_post_" + side, 0.035, 1.12, M_RAIL); p.location = (x, Y0, 0)
    a = p.modifiers.new("arr", 'ARRAY'); a.count = int((Y1 - Y0) / 1.2); a.use_relative_offset = False
    a.use_constant_offset = True; a.constant_offset_displace = (0, 0, 1.2)  # local z: post is rotated below? keep simple
    p.modifiers.remove(a)
    a = p.modifiers.new("arr", 'ARRAY'); a.count = int((Y1 - Y0) / 1.2); a.relative_offset_displace = (0, 0, 0)
    a.use_relative_offset = False; a.use_constant_offset = True; a.constant_offset_displace = (0, 1.2, 0)
    for zz, rr in ((1.12, 0.05), (0.62, 0.025), (0.15, 0.025)):
        t = cyl("rail_tube_%s_%d" % (side, int(zz * 100)), rr, Y1 - Y0, M_RAIL)
        t.rotation_euler = (-math.pi / 2, 0, 0); t.location = (x, Y0, zz)
# river and banks
bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object; o.name = "river"; o.scale = (6000, 6000, 1); o.location = (0, 300, -9.0)
o.data.materials.append(M_WATER); link(o, C_SET)
for nm, y0, y1 in (("bank_start", -2500, -75), ("bank_end", 690, 3000)):
    b_ = box(nm, -3000, 3000, y0, y1, -12, -1.5, M_GRASS)
    box(nm + "_wall", -3000, 3000, (y1 - 3 if y0 < 0 else y0), (y1 if y0 < 0 else y0 + 3), -12, -1.2, M_STONE)
    box(nm + "_road", -17.2, 3.2, y0, y1, -1.55, -1.45, M_ASPH)

# ---------------- import helpers ----------------
def import_glb(path, name, c, target=None, axis=2):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    newn = [o.name for o in new]
    meshes = [o for o in new if o.type == 'MESH']
    for o in meshes:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for xn in newn:
        if xn != o.name and xn in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[xn])
    # origin to bottom centre
    vs = np.array([v.co[:] for v in o.data.vertices]); mn, mx = vs.min(0), vs.max(0)
    off = Vector(((mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, mn[2]))
    o.data.transform(Matrix.Translation(-off))
    if target:
        s = target / (mx[axis] - mn[axis]); o.data.transform(Matrix.Scale(s, 4))
    o.name = name; link(o, c)
    return o
def import_ph_blend(path, name, c):
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = [o for o in dst.objects if o is not None]
    for o in objs:
        if o.type == 'MESH': c.objects.link(o)
    ms = [o for o in objs if o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in ms: o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]
    if len(ms) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name
    o.parent = None
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o

# lamp posts (Poly Haven street_lamp_01) along the near and far railings
lamp = import_ph_blend(os.path.join(A, "street_lamp_01", "street_lamp_01_1k.blend"), "PROTO_lamp", C_PROTO)
vs = np.array([v.co[:] for v in lamp.data.vertices]); print("LAMP dims", vs.max(0) - vs.min(0))
lh = (vs.max(0) - vs.min(0))[2]; s = 7.5 / lh; lamp.data.transform(Matrix.Scale(s, 4))
for i, y in enumerate(np.arange(-20, 650, 32.0)):
    for side, x, rz in (("n", 3.05, math.pi), ("f", -17.05, 0)):
        o = bpy.data.objects.new("lamp_%s_%02d" % (side, i), lamp.data); C_SET.objects.link(o)
        o.location = (x, y, 0); o.rotation_euler = (0, 0, rz)
# trees on both banks (Poly Haven jacaranda)
# cars: separate the pack, recolour warm, prototypes facing +Y
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(A, "models", "carpack.glb"))
new = [o for o in bpy.data.objects if o not in before]
ms = [o for o in new if o.type == 'MESH']
for o in ms:
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
def ctr(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]; return sum(pts, Vector()) / 8
cl = []
for o in ms:
    c = ctr(o)
    if c.length < 1.0:
        bpy.data.objects.remove(o); continue   # the pack's turntable disc (19 m, at the origin): not a car
    for g in cl:
        if (g['c'] - c).xy.length < 2.2: g['o'].append(o); break
    else: cl.append(dict(c=c, o=[o]))
CARCOL = [(0.85, 0.05, 0.03), (1.0, 0.35, 0.0), (1.0, 0.78, 0.05), (0.92, 0.92, 0.9), (0.75, 0.0, 0.1), (0.95, 0.5, 0.1), (0.1, 0.1, 0.12), (0.9, 0.2, 0.3), (1.0, 0.6, 0.2), (0.85, 0.85, 0.85)]
cars = []
for i, g in enumerate(cl):
    bpy.ops.object.select_all(action='DESELECT')
    for o in g['o']: o.select_set(True)
    bpy.context.view_layer.objects.active = g['o'][0]; bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    vs = np.array([v.co[:] for v in o.data.vertices]); c2 = vs[:, :2].mean(0)
    # long axis by PCA
    X = vs[:, :2] - c2; ev, evec = np.linalg.eigh(X.T @ X); ax = evec[:, 1]
    ang = math.atan2(ax[1], ax[0])
    o.data.transform(Matrix.Translation(Vector((-c2[0], -c2[1], 0))))
    o.data.transform(Matrix.Rotation(math.pi / 2 - ang, 4, 'Z'))
    vs = np.array([v.co[:] for v in o.data.vertices])
    o.data.transform(Matrix.Translation(Vector((0, 0, -vs[:, 2].min()))))
    o.name = "PROTO_car_%d" % i; link(o, C_PROTO)
    for ms_ in o.data.materials:
        if ms_ and "Body" in ms_.name and ms_.use_nodes:
            m2 = ms_.copy(); m2.name = "carpaint_%d" % i
            bb = m2.node_tree.nodes.get("Principled BSDF")
            if bb:
                for lk in list(bb.inputs["Base Color"].links): m2.node_tree.links.remove(lk)
                bb.inputs["Base Color"].default_value = CARCOL[i % len(CARCOL)] + (1,)
                bb.inputs["Roughness"].default_value = 0.18; bb.inputs["Metallic"].default_value = 0.4
                try: bb.inputs["Coat Weight"].default_value = 0.8
                except Exception: pass
            o.data.materials[o.data.materials.find(ms_.name)] = m2
    cars.append(o.name)
for x in [o for o in bpy.data.objects if o.type == 'EMPTY']:
    bpy.data.objects.remove(x)
print("CARS", cars, flush=True)

# ---------------- curb paint marks (every 10 smoots) + chalk ticks ----------------
FONT = bpy.data.fonts.load("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf")
FONT_B = bpy.data.fonts.load("/usr/share/fonts/opentype/inter/Inter-Black.otf")
def text(name, body, size, m, c, font=FONT, align='CENTER', extrude=0.0):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.font = font
    cu.align_x = align; cu.align_y = 'CENTER'; cu.extrude = extrude
    o = bpy.data.objects.new(name, cu); c.objects.link(o); o.data.materials.append(m); return o
C_MARK = coll("SET_marks", C_SET)
for k in range(1, 37):
    y = k * 10 * SMOOT
    t = text("mark_%03d" % (k * 10), str(k * 10), 0.42, M_PAINT, C_MARK)
    t.location = (0.75, y + 0.32, 0.004); t.rotation_euler = (0, 0, 0)
    box("tick_%03d" % (k * 10), 0.12, 1.4, y - 0.04, y + 0.04, 0.0, 0.004, M_PAINT, C_MARK)
END = 364.4 * SMOOT
t = text("mark_end", "364.4 SMOOTS", 0.34, M_PAINT, C_MARK); t.location = (1.55, END + 0.35, 0.004)
t = text("mark_ear", "± 1 EAR", 0.26, M_PAINT, C_MARK); t.location = (1.55, END + 0.85, 0.004)
box("tick_end", 0.12, 3.0, END - 0.05, END + 0.05, 0.0, 0.004, M_PAINT, C_MARK)
C_CHALK = coll("SET_chalk", C_SET)
me = bpy.data.meshes.new("chalk_tick")
me.from_pydata([(0.45, -0.025, 0.003), (1.95, -0.025, 0.003), (1.95, 0.025, 0.003), (0.45, 0.025, 0.003)], [], [(0, 1, 2, 3)])
me.materials.append(M_CHALK)
for k in range(0, 366):
    o = bpy.data.objects.new("chalk_%03d" % k, me); C_CHALK.objects.link(o); o.location = (0, k * SMOOT, 0)

# ---------------- props (prototypes, posed by the anim script) ----------------
P = {}
P["tape"] = import_glb(os.path.join(A, "models", "tape.glb"), "prop_tape", C_PROTO, 0.075, 0)
P["chalk"] = import_glb(os.path.join(A, "models", "chalk.glb"), "prop_chalk", C_PROTO, 0.08, 2)
P["chalk"].data.materials.clear(); P["chalk"].data.materials.append(mat("chalk_stick", (0.97, 0.97, 0.95), 0.85, 0.2))
P["brush"] = import_glb(os.path.join(A, "models", "brush.glb"), "prop_brush", C_PROTO, 0.26, 0)
P["bucket"] = import_glb(os.path.join(A, "models", "bucket.glb"), "prop_bucket", C_PROTO, 0.22, 2)
P["phone"] = import_glb(os.path.join(A, "models", "phone.glb"), "prop_phone", C_PROTO, 0.150, 2)
for k, o in P.items():
    vs = np.array([v.co[:] for v in o.data.vertices]); print("PROP", k, (vs.max(0) - vs.min(0)).round(3))
# logo label on the paint can (DA KRAS FILMS, a real surface in the scene)
LOGO = bpy.data.images.load(os.path.join(HERE, "..", "..", "assets", "brand", "DaKrasFilms_logo_dark.png"))
ml = bpy.data.materials.new("can_label_logo"); ml.use_nodes = True; nt = ml.node_tree
ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = LOGO; ti.extension = 'CLIP'
bl = nt.nodes["Principled BSDF"]; mxl = nt.nodes.new("ShaderNodeMix"); mxl.data_type = 'RGBA'
nt.links.new(ti.outputs["Alpha"], mxl.inputs[0]); mxl.inputs[6].default_value = (0.97, 0.95, 0.9, 1)
nt.links.new(ti.outputs["Color"], mxl.inputs[7]); nt.links.new(mxl.outputs[2], bl.inputs["Base Color"])
bl.inputs["Roughness"].default_value = 0.35
vs = np.array([v.co[:] for v in P["bucket"].data.vertices]); rad = (vs.max(0) - vs.min(0))[0] / 2 * 1.015; hgt = (vs.max(0) - vs.min(0))[2]
import bmesh
bm_ = bmesh.new(); seg = 24; arc = math.radians(105)
uvl = bm_.loops.layers.uv.new()
rows = []
for j in range(2):
    z = hgt * (0.30 + 0.40 * j); row = []
    for i in range(seg + 1):
        a = -arc / 2 + arc * i / seg
        row.append(bm_.verts.new((rad * math.sin(a), -rad * math.cos(a), z)))
    rows.append(row)
for i in range(seg):
    f = bm_.faces.new((rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]))
    for lp in f.loops:
        v = lp.vert; ii = rows[0].index(v) if v in rows[0] else rows[1].index(v); jj = 0 if v in rows[0] else 1
        lp[uvl].uv = (ii / seg, jj)
lab = bpy.data.meshes.new("can_label"); bm_.to_mesh(lab); bm_.free(); lab.materials.append(ml)
for p in lab.polygons: p.use_smooth = True
o = bpy.data.objects.new("prop_bucket_label", lab); C_PROTO.objects.link(o); o.parent = P["bucket"]

# ---------------- map world ----------------
MAPIMG = bpy.data.images.load(os.path.join(A, "ui", "map_world.jpg"))
bpy.ops.mesh.primitive_plane_add(size=1); mp = bpy.context.object; mp.name = "map_ground"; link(mp, C_MAP)
mp.scale = (MAPW, MAPW, 1); mp.location = (X0, 0, 0)
mm = bpy.data.materials.new("map_ground"); mm.use_nodes = True; nt = mm.node_tree
ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = MAPIMG; ti.interpolation = 'Cubic'
bb = nt.nodes["Principled BSDF"]; nt.links.new(ti.outputs[0], bb.inputs["Base Color"])
bb.inputs["Roughness"].default_value = 0.55
bb.inputs["Emission Strength"].default_value = 0.25; nt.links.new(ti.outputs[0], bb.inputs["Emission Color"])
mp.data.materials.append(mm)
crop = json.load(open(os.path.join(A, "ui", "screen_crop.json")))
def px2w(px, py): return Vector((X0 + (px / 4096 - 0.5) * MAPW, (0.5 - py / 4096) * MAPW, 0))
# route (bridge -> far city pin), drawn by bevel_factor_end in the anim script
route_px = [(905, 1000), (1010, 1200), (1250, 1420), (1500, 1560), (1800, 1820), (2100, 2050), (2450, 2300), (2750, 2600), (3000, 2850), (3200, 3000)]
cu = bpy.data.curves.new("route", 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); sp.points.add(len(route_px) - 1)
for i, p in enumerate(route_px):
    w_ = px2w(*p); sp.points[i].co = (w_.x, w_.y, 1.5, 1)
cu.bevel_depth = 7.0; cu.bevel_resolution = 3; cu.use_fill_caps = True
ro = bpy.data.objects.new("route", cu); C_MAP.objects.link(ro)
ro.data.materials.append(mat("route_orange", (1.0, 0.35, 0.0), 0.3, emit=(1.0, 0.35, 0.0), es=2.0))
M_PIN = mat("pin_teal", (0.0, 0.55, 0.65), 0.2, 0.8)
def pin(name, p, scale):
    me = bpy.data.meshes.new(name); bmx = bmesh.new()
    bmesh.ops.create_uvsphere(bmx, u_segments=24, v_segments=14, radius=1.0)
    bmesh.ops.translate(bmx, verts=bmx.verts, vec=(0, 0, 2.2))
    cone = bmesh.ops.create_cone(bmx, cap_ends=True, segments=24, radius1=0.02, radius2=0.78, depth=1.9)
    bmesh.ops.translate(bmx, verts=cone["verts"], vec=(0, 0, 1.0))
    bmx.to_mesh(me); bmx.free()
    for pp in me.polygons: pp.use_smooth = True
    me.materials.append(M_PIN); o = bpy.data.objects.new(name, me); C_MAP.objects.link(o)
    o.location = p; o.scale = (scale,) * 3; return o
pin("pin_start", px2w(905, 1000), 18)
PINP = px2w(3200, 3000)
pin("pin_end", PINP + Vector((-90, 60, 0)), 24)
# tower world on the map: plinth + generic Art-Deco skyscraper (443 m)
pl = cyl("tower_plinth", 26, 2.0, mat("plinth", (0.92, 0.9, 0.86), 0.35), C_TOWER, verts=48); pl.location = PINP
sky = import_glb(os.path.join(A, "models", "deco.glb"), "skyscraper", C_TOWER, 443.0, 2)
sky.location = PINP + Vector((150, 140, 0)); sky.rotation_euler = (0, 0, math.radians(20))
# skyscraper skin: warm stone piers with a grid of glossy blue windows (procedural brick pattern)
msk = bpy.data.materials.new("skyscraper_skin"); msk.use_nodes = True; nt = msk.node_tree; n = nt.nodes; l = nt.links
bsk = n["Principled BSDF"]; tc = n.new("ShaderNodeTexCoord"); br = n.new("ShaderNodeTexBrick")
br.offset = 0.0; br.inputs["Scale"].default_value = 0.25; br.inputs["Mortar Size"].default_value = 0.35
br.inputs["Brick Width"].default_value = 1.0; br.inputs["Row Height"].default_value = 1.6
br.inputs["Color1"].default_value = (0.02, 0.12, 0.25, 1); br.inputs["Color2"].default_value = (0.04, 0.2, 0.35, 1)
br.inputs["Mortar"].default_value = (0.85, 0.72, 0.55, 1)
l.new(tc.outputs["Object"], br.inputs["Vector"]); l.new(br.outputs["Color"], bsk.inputs["Base Color"])
rr = n.new("ShaderNodeMapRange"); l.new(br.outputs["Fac"], rr.inputs[0]); rr.inputs[3].default_value = 0.08; rr.inputs[4].default_value = 0.5
l.new(rr.outputs[0], bsk.inputs["Roughness"]); bsk.inputs["Specular IOR Level"].default_value = 0.8
sky.data.materials.clear(); sky.data.materials.append(msk)
# trees last (geometry-nodes copies are heavy to evaluate during the build)
with bpy.data.libraries.load(os.path.join(A, "jacaranda_tree", "jacaranda_tree_1k.blend"), link=False) as (src, dst):
    dst.objects = ["jacaranda_tree_geometry_nodes"]
tree = dst.objects[0]; tree.name = "PROTO_tree"; tree.location = (0, 0, 0)
C_TREE = bpy.data.collections.new("PROTO_TREE"); C_TREE.use_fake_user = True; C_TREE.objects.link(tree)
print("TREE dims", tuple(tree.dimensions), flush=True)
for i in range(30):
    side = i % 2
    y = (-90 - random.uniform(0, 60)) if side == 0 else (705 + random.uniform(0, 80))
    x = random.uniform(-260, 240)
    if -25 < x < 10: x += 40
    o = bpy.data.objects.new("tree_%02d" % i, None); C_SET.objects.link(o)
    o.instance_type = 'COLLECTION'; o.instance_collection = C_TREE
    o.location = (x, y, -1.5); o.rotation_euler = (0, 0, random.uniform(0, 6.28)); o.scale = [random.uniform(0.5, 0.7)] * 3
json.dump(dict(PINP=list(PINP), X0=X0, MAPW=MAPW, END=END, cars=cars), open(os.path.join(os.path.dirname(OUT), "set_info.json"), "w"))
C_PROTO.hide_render = True; C_PROTO.hide_viewport = False
for o in bpy.data.objects:
    if not o.users_collection or all(c.name not in ("SET_bridge", "SET_map", "SET_tower", "PROTO", "SET_marks", "SET_chalk", "Scene Collection") for c in o.users_collection):
        o.hide_render = True
sc.render.compositor_device = 'CPU'
sun.data.energy = 5.0
for o in C_PROTO.objects: o.location.x += 0  # prototypes stay at origin, hidden
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SET_SAVED", OUT, flush=True)
