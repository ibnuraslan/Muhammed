"""C29 SmootBridge v201, stage 1: the set (bridge, river, banks, skyline, generic Art-Deco tower, cars, props, map world).
Adapted from v101 build_set.py and raised to NL density. -> set.blend
blender -b --python set.py -- ASSETS_DIR OUT.blend
Bridge axis = +Y (MAIN's head always toward +Y). Sidewalk top z=0 (x 0..3.2), curb edge x=0, road x<0 at z=-0.15.
1 smoot = 1.70 m; far end of the measured line = 364.4 smoots = 619.5 m. Map world centred at X0=20000."""
import bpy, sys, os, math, json, random, bmesh
import numpy as np
from mathutils import Vector, Matrix, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import srgb, coll, link
a = sys.argv[sys.argv.index("--") + 1:]
AS, OUT = a[0], a[1]
HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.join(HERE, "..")
BRAND = os.path.join(HERE, "..", "..", "assets", "brand"); FONTS = os.path.join(HERE, "..", "..", "assets", "fonts")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
rnd = random.Random(29)
SMOOT = 1.70; END = 364.4 * SMOOT
X0 = 20000.0; MAPW = 4000.0
TOWER_H = 260.4 * SMOOT
TOWER_P = Vector((-95.0, 760.0, -1.5))

r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps, r.fps_base = 60, 1.0
sc.frame_start, sc.frame_end = 1, 2820
r.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 12
sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = 'START'
r.use_simplify = True; r.simplify_subdivision_render = 2

C_SET = coll("SET"); C_FAR = coll("SET_far"); C_MAP = coll("SET_map"); C_PROTO = coll("PROTO"); C_MARK = coll("SET_marks", C_SET)

# ---------------- world: lighting from a pure-sky HDRI, camera sees the client gradient #2CD3D9 high -> #B8D8E0 horizon
w = bpy.data.worlds.new("Sky"); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links; N.clear()
out = N.new("ShaderNodeOutputWorld")
env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(AS, "ph", "hdri", "kloofendal_48d_partly_cloudy_puresky_2k.hdr"))
bgL = N.new("ShaderNodeBackground"); bgL.name = "BGLight"; bgL.inputs[1].default_value = 0.9; L.new(env.outputs[0], bgL.inputs[0])
tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])
mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 0.0; mr.inputs[2].default_value = 0.55; L.new(sep.outputs[2], mr.inputs[0])
ramp = N.new("ShaderNodeValToRGB"); L.new(mr.outputs[0], ramp.inputs[0]); ramp.color_ramp.interpolation = 'EASE'
ramp.color_ramp.elements[0].color = (*srgb("B8D8E0"), 1); ramp.color_ramp.elements[1].color = (*srgb("2CD3D9"), 1)
bgC = N.new("ShaderNodeBackground"); bgC.name = "BGCam"; bgC.inputs[1].default_value = 1.0; L.new(ramp.outputs[0], bgC.inputs[0])
lp = N.new("ShaderNodeLightPath"); mx = N.new("ShaderNodeMixShader")
L.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); L.new(bgL.outputs[0], mx.inputs[1]); L.new(bgC.outputs[0], mx.inputs[2])
L.new(mx.outputs[0], out.inputs[0])
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 4.5; sun.data.color = (1.0, 0.93, 0.84); sun.data.angle = math.radians(2.0)
# late-morning sun from behind the camera's usual side (camera mostly on +X looking -X/+Y), so faces on +X are lit
sun.rotation_euler = Euler((math.radians(48), 0, math.radians(115)), 'XYZ')

# ---------------- materials
def mat(name, hexc, rough=0.5, spec=0.5, metal=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(hexc), 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Coat Weight"].default_value = coat
    return m
def texmat(name, folder, scale=1.0, tint=None, light=0.0, rough_mul=1.0, bump=0.25):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; n = nt.nodes; l = nt.links
    b = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    l.new(tc.outputs["Object"], mp.inputs[0])
    d = os.path.join(AS, "ph", folder, "textures")
    def img(suffix, noncolor=False):
        fs = [f for f in os.listdir(d) if suffix in f and not f.endswith('.exr')]
        if not fs: return None
        t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(d, fs[0]))
        if noncolor: t.image.colorspace_settings.name = 'Non-Color'
        t.projection = 'BOX'; t.projection_blend = 0.2
        l.new(mp.outputs[0], t.inputs[0]); return t
    df = img("_diff_"); col = df.outputs[0]
    if tint:
        mxn = n.new("ShaderNodeMix"); mxn.data_type = 'RGBA'; mxn.blend_type = 'MULTIPLY'; mxn.inputs[0].default_value = 1.0
        l.new(col, mxn.inputs[6]); mxn.inputs[7].default_value = (*srgb(tint), 1); col = mxn.outputs[2]
    if light:
        m2 = n.new("ShaderNodeMix"); m2.data_type = 'RGBA'; m2.inputs[0].default_value = light
        l.new(col, m2.inputs[6]); m2.inputs[7].default_value = (0.78, 0.76, 0.72, 1); col = m2.outputs[2]
    l.new(col, b.inputs["Base Color"])
    rg = img("_rough_", True)
    if rg:
        mt = n.new("ShaderNodeMath"); mt.operation = 'MULTIPLY'; mt.inputs[1].default_value = rough_mul
        l.new(rg.outputs[0], mt.inputs[0]); l.new(mt.outputs[0], b.inputs["Roughness"])
    ds = img("_disp_", True)
    if ds and bump:
        bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.01
        l.new(ds.outputs[0], bp.inputs["Height"]); l.new(bp.outputs[0], b.inputs["Normal"])
    return m
M_CONC = texmat("sidewalk_concrete", "concrete_floor_02", 0.9, tint="F4EADC", light=0.15, bump=0.3)
M_ASPH = texmat("road_asphalt", "asphalt_02", 0.35, tint="8A8E96", rough_mul=0.9, bump=0.35)
M_GRANITE = texmat("granite_curb", "concrete_floor_02", 2.2, tint="B9BCC4", light=0.2, bump=0.2)
M_RAIL = mat("rail_teal_paint", "0E6C80", 0.3, 0.7, metal=0.35, coat=0.3)
M_FASCIA = texmat("fascia_stone", "plaster_brick_pattern", 0.5, tint="D8C6A8", bump=0.2)
M_LANE = mat("lane_white", "EDEDE8", 0.45); M_LANEY = mat("lane_yellow", "F2B21B", 0.45)
M_CHALK = mat("chalk_white", "F6F6F2", 0.9, 0.2)
M_GRASS = mat("bank_grass", "3E9A2A", 0.8); M_STONE = texmat("bank_stone", "plaster_brick_pattern", 0.25, tint="BBAE9A", bump=0.25)
M_BOLLARD = mat("bollard", "2C3A44", 0.35, 0.6, metal=0.4, coat=0.4)
M_GUM = mat("gum", "5E5E5A", 0.7)
# water: deep teal with soft wave bump (specular kept low at grazing angles, LESSONS)
M_WATER = bpy.data.materials.new("river_water"); M_WATER.use_nodes = True
nt = M_WATER.node_tree; b = nt.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (*srgb("0A6E86"), 1); b.inputs["Roughness"].default_value = 0.08; b.inputs["Specular IOR Level"].default_value = 0.35
tcw = nt.nodes.new("ShaderNodeTexCoord"); mpw = nt.nodes.new("ShaderNodeMapping"); mpw.inputs["Scale"].default_value = (0.08, 0.25, 0.08)
nt.links.new(tcw.outputs["Object"], mpw.inputs[0])
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 6; nz.inputs["Detail"].default_value = 6
nt.links.new(mpw.outputs[0], nz.inputs[0])
bm_ = nt.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value = 0.15
nt.links.new(nz.outputs[0], bm_.inputs["Height"]); nt.links.new(bm_.outputs[0], b.inputs["Normal"])
# paint (curb marks) with a keyable WEAR (0 fresh, 1 worn) and a FRESH glossiness
def paintmat(name, hexc):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; n = nt.nodes; l = nt.links
    b = n["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.28; b.inputs["Specular IOR Level"].default_value = 0.6
    v = n.new("ShaderNodeValue"); v.name = "WEAR"; v.outputs[0].default_value = 0.0
    tc = n.new("ShaderNodeTexCoord"); nzn = n.new("ShaderNodeTexNoise"); nzn.inputs["Scale"].default_value = 9; nzn.inputs["Detail"].default_value = 10
    l.new(tc.outputs["Object"], nzn.inputs[0])
    # worn mask = noise < wear*1.1
    lt = n.new("ShaderNodeMath"); lt.operation = 'LESS_THAN'; l.new(nzn.outputs[0], lt.inputs[0])
    mw = n.new("ShaderNodeMath"); mw.operation = 'MULTIPLY'; mw.inputs[1].default_value = 1.1; l.new(v.outputs[0], mw.inputs[0]); l.new(mw.outputs[0], lt.inputs[1])
    fade = n.new("ShaderNodeMix"); fade.data_type = 'RGBA'; l.new(v.outputs[0], fade.inputs[0])
    fade.inputs[6].default_value = (*srgb(hexc), 1); fade.inputs[7].default_value = (*srgb("C9A65A"), 1)
    mxp = n.new("ShaderNodeMix"); mxp.data_type = 'RGBA'; l.new(lt.outputs[0], mxp.inputs[0])
    l.new(fade.outputs[2], mxp.inputs[6]); mxp.inputs[7].default_value = (*srgb("8E8A82"), 1)
    l.new(mxp.outputs[2], b.inputs["Base Color"])
    return m
M_PAINT = paintmat("smoot_paint", "FFB000")

def box(name, x0, x1, y0, y1, z0, z1, m, c=C_SET, bevel=0.0):
    me = bpy.data.meshes.new(name)
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me.from_pydata(v, [], f); me.materials.append(m)
    o = bpy.data.objects.new(name, me); c.objects.link(o)
    if bevel:
        bv = o.modifiers.new("bev", 'BEVEL'); bv.width = bevel; bv.segments = 2; bv.limit_method = 'ANGLE'
    return o
def cyl(name, rad, h, m, c=C_SET, verts=16, rad2=None):
    me = bpy.data.meshes.new(name)
    bmx = bmesh.new(); bmesh.ops.create_cone(bmx, cap_ends=True, segments=verts, radius1=rad, radius2=rad if rad2 is None else rad2, depth=h)
    bmesh.ops.translate(bmx, verts=bmx.verts, vec=(0, 0, h / 2)); bmx.to_mesh(me); bmx.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m); o = bpy.data.objects.new(name, me); c.objects.link(o); return o
def arr(o, n, d):
    a_ = o.modifiers.new("arr", 'ARRAY'); a_.count = n; a_.use_relative_offset = False
    a_.use_constant_offset = True; a_.constant_offset_displace = d; return a_

Y0, Y1 = -60.0, 700.0
box("sidewalk", 0, 3.2, Y0, Y1, -0.35, 0.0, M_CONC)
box("curb", -0.24, 0.0, Y0, Y1, -0.35, 0.012, M_GRANITE, bevel=0.012)
box("road", -14.0, -0.24, Y0, Y1, -0.5, -0.15, M_ASPH)
box("curb_far", -14.24, -14.0, Y0, Y1, -0.5, 0.012, M_GRANITE)
box("sidewalk_far", -17.2, -14.24, Y0, Y1, -0.5, 0.0, M_CONC)
box("fascia_near", 3.2, 3.5, Y0, Y1, -1.8, 0.06, M_FASCIA, bevel=0.02)
box("fascia_far", -17.5, -17.2, Y0, Y1, -1.8, 0.06, M_FASCIA)
box("deck_under", -17.2, 3.2, Y0, Y1, -1.7, -0.5, M_FASCIA)
# expansion joints across the sidewalk every 12 m (steel strips) + sidewalk slab seams
j = box("joint", 0.0, 3.2, 0, 0.06, 0.0, 0.003, mat("joint_steel", "6F7680", 0.4, metal=0.8)); j.location.y = Y0; arr(j, int((Y1 - Y0) / 12), (0, 12, 0))
s_ = box("seam", 0.0, 3.2, 0, 0.012, 0.0, 0.0015, mat("seam", "9A9286", 0.8)); s_.location.y = Y0 + 1.5; arr(s_, int((Y1 - Y0) / 1.5), (0, 1.5, 0))
# lane markings
for nm, x, m, dash in (("lane_a", -3.6, M_LANE, True), ("lane_c1", -7.0, M_LANEY, False), ("lane_c2", -7.25, M_LANEY, False), ("lane_b", -10.6, M_LANE, True)):
    if dash:
        o = box(nm, x - 0.07, x + 0.07, Y0, Y0 + 3.0, -0.149, -0.146, m); arr(o, int((Y1 - Y0) / 9.0), (0, 9.0, 0))
    else:
        box(nm, x - 0.06, x + 0.06, Y0, Y1, -0.149, -0.146, m)
# bridge piers (stone arches underneath, read from the river views)
for k in range(-1, 12):
    y = k * 60.0 + 30
    p = box("pier_%02d" % k, -16.5, 2.8, y - 2.5, y + 2.5, -9.5, -1.7, M_FASCIA, c=C_FAR)
# railings: posts + 3 rails + balusters (teal painted steel), both sides
for side, x in (("near", 3.33), ("far", -17.33)):
    p = cyl("rail_post_" + side, 0.04, 1.14, M_RAIL); p.location = (x, Y0, 0.06); arr(p, int((Y1 - Y0) / 2.4), (0, 2.4, 0))
    bal = cyl("rail_bal_" + side, 0.012, 1.0, M_RAIL, verts=8); bal.location = (x, Y0 + 0.3, 0.1); arr(bal, int((Y1 - Y0) / 0.3), (0, 0.3, 0))
    for zz, rr in ((1.18, 0.055), (0.66, 0.025), (0.12, 0.025)):
        t = cyl("rail_tube_%s_%d" % (side, int(zz * 100)), rr, Y1 - Y0, M_RAIL)
        t.rotation_euler = (-math.pi / 2, 0, 0); t.location = (x, Y0, zz)
# flat top cap of the near railing (the phone rests on it in S14/S15)
box("rail_cap_near", 3.25, 3.41, Y0, Y1, 1.18, 1.21, M_RAIL, bevel=0.008)
# bollards between road and sidewalk at the bridge ends + gum spots + drains
for k, y in enumerate((-8, -4, 626, 630)):
    o = cyl("bollard_%d" % k, 0.09, 0.95, M_BOLLARD, verts=20); o.location = (0.35, y, 0)
for k in range(180):
    y = rnd.uniform(Y0, Y1); x = rnd.uniform(0.3, 3.0)
    o = cyl("gum_%03d" % k, rnd.uniform(0.012, 0.03), 0.0015, M_GUM, verts=10); o.location = (x, y, 0.0)
M_GRATE = mat("drain_grate", "3A3E44", 0.5, metal=0.7)
for k in range(13):
    y = 15 + k * 48.0
    g = box("drain_%02d" % k, -0.85, -0.3, y, y + 0.9, -0.152, -0.148, M_GRATE)
    for s in range(7):
        box("drain_%02d_%d" % (k, s), -0.85, -0.3, y + 0.06 + s * 0.12, y + 0.1 + s * 0.12, -0.149, -0.146, mat("slot_" + str(k) + str(s), "15171A", 0.9), c=C_SET)
# river, banks, walls
bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object; o.name = "river"; o.scale = (8000, 8000, 1); o.location = (0, 300, -9.0)
o.data.materials.append(M_WATER); link(o, C_FAR)
for nm, y0, y1 in (("bank_start", -3000, -90), ("bank_end", 690, 4000)):
    box(nm, -4000, 4000, y0, y1, -12, -1.5, M_GRASS, c=C_FAR)
    box(nm + "_wall", -4000, 4000, (y1 - 3 if y0 < 0 else y0), (y1 if y0 < 0 else y0 + 3), -12, -1.2, M_STONE, c=C_FAR)
    box(nm + "_road", -17.2, 3.2, y0, y1, -1.55, -1.45, M_ASPH, c=C_FAR)
    box(nm + "_prom", -4000, 4000, (y1 - 12 if y0 < 0 else y0 + 3), (y1 - 3 if y0 < 0 else y0 + 12), -1.52, -1.48, M_CONC, c=C_FAR)

# ---------------- import helpers
def import_glb(path, name, c, target=None, axis=2, join=True):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == 'MESH']
    for o in meshes:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    for o in new:
        if o.type != 'MESH': bpy.data.objects.remove(o)
    if not join: return meshes
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    vs = np.array([v.co[:] for v in o.data.vertices]); mn, mx = vs.min(0), vs.max(0)
    o.data.transform(Matrix.Translation(-Vector(((mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, mn[2]))))
    if target:
        s = target / (mx[axis] - mn[axis]); o.data.transform(Matrix.Scale(s, 4))
    o.name = name; link(o, c)
    return o
def import_ph_blend(path, name, c):
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = [o for o in dst.objects if o is not None]
    ms = [o for o in objs if o.type == 'MESH']
    for o in ms: c.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in ms: o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]
    if len(ms) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name; o.parent = None
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o
OBJ = os.path.join(AS, "obj")

# lamp posts (unlit) along both railings, every 30 m
lamp = import_ph_blend(os.path.join(AS, "ph", "street_lamp_01", "street_lamp_01_2k.blend"), "PROTO_lamp", C_PROTO)
vs = np.array([v.co[:] for v in lamp.data.vertices]); lh = (vs.max(0) - vs.min(0))[2]; lamp.data.transform(Matrix.Scale(6.5 / lh, 4))
LAMPS = []
for i, y in enumerate(np.arange(-24, 690, 30.0)):
    for side, x, rz in (("n", 3.0, math.pi), ("f", -17.0, 0)):
        o = bpy.data.objects.new("lamp_%s_%02d" % (side, i), lamp.data); C_SET.objects.link(o)
        o.location = (x, y, 0); o.rotation_euler = (0, 0, rz); LAMPS.append(o.name)

# cars: split the pack into single cars, recolour (warm/clean), prototypes facing +Y
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(OBJ, "cars.glb"))
new = [o for o in bpy.data.objects if o not in before]
ms = [o for o in new if o.type == 'MESH']
for o in ms:
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
for o in new:
    if o.type != 'MESH': bpy.data.objects.remove(o)
def ctr(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]; return sum(pts, Vector()) / 8
cl = []
for o in ms:
    c = ctr(o)
    if c.length < 1.0 and o.dimensions.x > 10: bpy.data.objects.remove(o); continue
    for g in cl:
        if (g['c'] - c).xy.length < 2.2: g['o'].append(o); break
    else: cl.append(dict(c=c, o=[o]))
CARCOL = ["D6281C", "FF7A00", "F7C21B", "F1F1EE", "1F6FD1", "2BB673", "E8E8E8", "C2185B", "FF9E2C", "2E3440"]
cars = []
for i, g in enumerate(cl):
    bpy.ops.object.select_all(action='DESELECT')
    for o in g['o']: o.select_set(True)
    bpy.context.view_layer.objects.active = g['o'][0]; bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    vs = np.array([v.co[:] for v in o.data.vertices]); c2 = vs[:, :2].mean(0)
    X = vs[:, :2] - c2; ev, evec = np.linalg.eigh(X.T @ X); ax = evec[:, 1]
    ang = math.atan2(ax[1], ax[0])
    o.data.transform(Matrix.Translation(Vector((-c2[0], -c2[1], 0))))
    o.data.transform(Matrix.Rotation(math.pi / 2 - ang, 4, 'Z'))
    vs = np.array([v.co[:] for v in o.data.vertices])
    o.data.transform(Matrix.Translation(Vector((0, 0, -vs[:, 2].min()))))
    o.name = "PROTO_car_%d" % i; link(o, C_PROTO)
    for k_, ms_ in enumerate(o.data.materials):
        if ms_ and "body" in ms_.name.lower() and ms_.use_nodes:
            m2 = ms_.copy(); m2.name = "carpaint_%d" % i
            bb = m2.node_tree.nodes.get("Principled BSDF")
            if bb:
                for lk in list(bb.inputs["Base Color"].links): m2.node_tree.links.remove(lk)
                bb.inputs["Base Color"].default_value = (*srgb(CARCOL[i % len(CARCOL)]), 1)
                bb.inputs["Roughness"].default_value = 0.16; bb.inputs["Metallic"].default_value = 0.35; bb.inputs["Coat Weight"].default_value = 0.8
            o.data.materials[k_] = m2
    cars.append(o.name)
print("CARS", cars, [tuple(round(d, 2) for d in bpy.data.objects[c].dimensions) for c in cars], flush=True)

# ---------------- far banks: brick riverside rows, skyline towers, trees, sailboats
bp = import_glb(os.path.join(OBJ, "bldgpack.glb"), "PROTO_bldgpack", C_PROTO, join=False)
BLD = []
for i, o in enumerate(bp):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    vs = np.array([v.co[:] for v in o.data.vertices]); mn, mxv = vs.min(0), vs.max(0)
    if (mxv - mn).max() < 0.5: bpy.data.objects.remove(o); continue
    o.data.transform(Matrix.Translation(-Vector(((mn[0] + mxv[0]) / 2, (mn[1] + mxv[1]) / 2, mn[2]))))
    h = mxv[2] - mn[2]; o.data.transform(Matrix.Scale(16.0 / max(h, 0.01), 4))   # ~16 m terraces
    o.name = "PROTO_bld_%d" % i; link(o, C_PROTO); BLD.append(o)
sk = import_glb(os.path.join(OBJ, "skyscrapers.glb"), "PROTO_sky", C_PROTO)
bpy.ops.object.select_all(action='DESELECT'); sk.select_set(True); bpy.context.view_layer.objects.active = sk
bpy.ops.mesh.separate(type='LOOSE')
SKY = []
for i, o in enumerate([x for x in bpy.data.objects if x.name.startswith("PROTO_sky")]):
    vs = np.array([v.co[:] for v in o.data.vertices]); vs = (np.array(o.matrix_world) @ np.c_[vs, np.ones(len(vs))].T).T[:, :3]
    mn, mxv = vs.min(0), vs.max(0); d = mxv - mn
    if d[2] < 1.6 * max(d[0], d[1]) or d[2] < 3: bpy.data.objects.remove(o); continue
    o.data.transform(o.matrix_world); o.matrix_world = Matrix()
    o.data.transform(Matrix.Translation(-Vector(((mn[0] + mxv[0]) / 2, (mn[1] + mxv[1]) / 2, mn[2]))))
    o.data.transform(Matrix.Scale(rnd.uniform(90, 160) / d[2], 4))
    o.name = "PROTO_skyt_%d" % i; SKY.append(o)
print("SKY towers", len(SKY), flush=True)
# glassy restyle for the skyscraper pack (it has no textures): blue glass + window grid
mg = bpy.data.materials.new("glass_tower"); mg.use_nodes = True; nt = mg.node_tree; n = nt.nodes; l = nt.links
bg_ = n["Principled BSDF"]; tc_ = n.new("ShaderNodeTexCoord"); br = n.new("ShaderNodeTexBrick"); br.offset = 0.0
br.inputs["Scale"].default_value = 0.35; br.inputs["Mortar Size"].default_value = 0.08; br.inputs["Brick Width"].default_value = 1.0; br.inputs["Row Height"].default_value = 1.2
br.inputs["Color1"].default_value = (*srgb("3C7FB4"), 1); br.inputs["Color2"].default_value = (*srgb("5EA2CE"), 1); br.inputs["Mortar"].default_value = (*srgb("D9DDE2"), 1)
l.new(tc_.outputs["Object"], br.inputs["Vector"]); l.new(br.outputs["Color"], bg_.inputs["Base Color"])
bg_.inputs["Roughness"].default_value = 0.12; bg_.inputs["Metallic"].default_value = 0.3; bg_.inputs["Specular IOR Level"].default_value = 0.8
for o in SKY:
    o.data.materials.clear(); o.data.materials.append(mg)
def place(proto, loc, rz, s=1.0, c=C_FAR, nm=None):
    o = bpy.data.objects.new(nm or proto.name.replace("PROTO_", "far_"), proto.data); c.objects.link(o)
    o.location = loc; o.rotation_euler = (0, 0, rz); o.scale = (s, s, s); return o
# riverside rows along the far bank (behind the bridge end) and the start bank, facing the river
for side, y, rz in (("end", 712, 0.0), ("start", -110, math.pi)):
    x = -420.0
    while x < 420:
        if -40 < x < 20: x = 24
        p = rnd.choice(BLD); o = place(p, (x, y + rnd.uniform(0, 6), -1.5), rz + math.pi / 2, rnd.uniform(0.9, 1.3))
        x += max(o.dimensions.x, o.dimensions.y) * 0.9 + rnd.uniform(1, 4)
# skyline: glass towers deeper behind (y 780-1300) and on the far left/right banks
for k in range(46):
    x = rnd.uniform(-900, 900); y = rnd.uniform(790, 1500)
    if abs(x - TOWER_P.x) < 80 and y < 900: x += 160
    place(rnd.choice(SKY), (x, y, -1.5), rnd.uniform(0, 6.28), rnd.uniform(0.8, 1.4))
for k in range(18):
    y = rnd.uniform(-1200, -250); x = rnd.uniform(-900, 900)
    place(rnd.choice(SKY), (x, y, -1.5), rnd.uniform(0, 6.28), rnd.uniform(0.7, 1.1))
# generic Art-Deco skyscraper on the far bank, 442.7 m (= 260.4 smoots), stone piers + blue window grid
deco = import_glb(os.path.join(OBJ, "tower.glb"), "DecoTower", C_FAR, TOWER_H, 2)
deco.location = TOWER_P; deco.rotation_euler = (0, 0, math.radians(15))
msk = bpy.data.materials.new("deco_skin"); msk.use_nodes = True; nt = msk.node_tree; n = nt.nodes; l = nt.links
bsk = n["Principled BSDF"]; tc_ = n.new("ShaderNodeTexCoord"); br = n.new("ShaderNodeTexBrick")
br.offset = 0.0; br.inputs["Scale"].default_value = 0.55; br.inputs["Mortar Size"].default_value = 0.22
br.inputs["Brick Width"].default_value = 1.0; br.inputs["Row Height"].default_value = 1.5
br.inputs["Color1"].default_value = (*srgb("27507A"), 1); br.inputs["Color2"].default_value = (*srgb("3C6E9A"), 1)
br.inputs["Mortar"].default_value = (*srgb("E8D3AE"), 1)
l.new(tc_.outputs["Object"], br.inputs["Vector"]); l.new(br.outputs["Color"], bsk.inputs["Base Color"])
rr = n.new("ShaderNodeMapRange"); l.new(br.outputs["Fac"], rr.inputs[0]); rr.inputs[3].default_value = 0.1; rr.inputs[4].default_value = 0.55
l.new(rr.outputs[0], bsk.inputs["Roughness"]); bsk.inputs["Specular IOR Level"].default_value = 0.8
deco.data.materials.clear(); deco.data.materials.append(msk)
bv = deco.modifiers.new("bev", 'BEVEL'); bv.width = 0.4; bv.segments = 2; bv.limit_method = 'ANGLE'
# sailboats on the river (both sides of the bridge)
sb = [import_glb(os.path.join(OBJ, "sail2.glb"), "PROTO_sail2", C_PROTO, 9.0, 2)]
if os.path.exists(os.path.join(OBJ, "sail1.glb")):
    sb.append(import_glb(os.path.join(OBJ, "sail1.glb"), "PROTO_sail1", C_PROTO, 8.0, 2))
for k in range(14):
    x = rnd.choice([-1, 1]) * rnd.uniform(40, 420); y = rnd.uniform(-40, 640)
    if -60 < x < 30: x += 120
    place(rnd.choice(sb), (x, y, -9.0), rnd.uniform(0, 6.28), rnd.uniform(0.9, 1.2))
# trees: added from a light asset in film stage if needed (the Poly Haven jacaranda is 180 MB: too heavy for the package)

# ---------------- curb paint marks (every 10 smoots on the sidewalk next to the curb), reading from the +X side
FONT = bpy.data.fonts.load(os.path.join(FONTS, "Montserrat-ExtraBold.ttf"))
def text(name, body, size, m, c, align='CENTER', extrude=0.0):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.font = FONT
    cu.align_x = align; cu.align_y = 'CENTER'; cu.extrude = extrude
    o = bpy.data.objects.new(name, cu); c.objects.link(o); o.data.materials.append(m); return o
for k in range(1, 37):
    y = k * 10 * SMOOT
    t = text("mark_%03d" % (k * 10), str(k * 10), 0.42, M_PAINT, C_MARK)
    # text baseline along +X so it reads for a viewer standing on the sidewalk looking -X... the camera mostly sits at +X looking
    # along +Y, so the numbers run along the walking direction: rotate 90 deg (read from the sidewalk, never mirrored)
    t.location = (0.72, y + 0.35, 0.004); t.rotation_euler = (0, 0, math.radians(90))
    box("tick_%03d" % (k * 10), 0.1, 1.3, y - 0.04, y + 0.04, 0.0, 0.004, M_PAINT, C_MARK)
t = text("mark_end", "364.4 SMOOTS", 0.34, M_PAINT, C_MARK); t.location = (1.0, END + 1.6, 0.004); t.rotation_euler = (0, 0, math.radians(90))
t = text("mark_ear", "± 1 EAR", 0.26, M_PAINT, C_MARK); t.location = (1.55, END + 1.6, 0.004); t.rotation_euler = (0, 0, math.radians(90))
box("tick_end", 0.1, 3.0, END - 0.05, END + 0.05, 0.0, 0.004, M_PAINT, C_MARK)
t0 = text("mark_000", "0", 0.42, M_PAINT, C_MARK); t0.location = (0.72, 0.35, 0.004); t0.rotation_euler = (0, 0, math.radians(90))
box("tick_000", 0.1, 1.3, -0.04, 0.04, 0.0, 0.004, M_PAINT, C_MARK)

# ---------------- props (prototypes, placed by the film script)
P = {}
P["tape"] = import_glb(os.path.join(OBJ, "tape.glb"), "prop_tape", C_PROTO, 0.075, 0)
P["chalk"] = import_glb(os.path.join(OBJ, "chalk.glb"), "prop_chalk", C_PROTO, 0.085, 2)
P["chalk"].data.materials.clear(); P["chalk"].data.materials.append(mat("chalk_stick", "F7F7F3", 0.85, 0.2))
P["brush"] = import_glb(os.path.join(OBJ, "brush.glb"), "prop_brush", C_PROTO, 0.26, 0)
P["bucket"] = import_glb(os.path.join(OBJ, "bucket.glb"), "prop_bucket", C_PROTO, 0.22, 2)
P["phone"] = import_glb(os.path.join(OBJ, "phone.glb"), "prop_phone", C_PROTO, 0.150, 2)
P["bench"] = import_glb(os.path.join(OBJ, "bench.glb"), "prop_bench", C_PROTO, 0.9, 2)
for k, o in P.items():
    vs = np.array([v.co[:] for v in o.data.vertices]); print("PROP", k, (vs.max(0) - vs.min(0)).round(3), flush=True)
# DA KRAS FILMS label on the paint can (natural surface in the scene)
LOGO = bpy.data.images.load(os.path.join(BRAND, "DaKrasFilms_logo_dark.png"))
ml = bpy.data.materials.new("can_label_logo"); ml.use_nodes = True; nt = ml.node_tree
ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = LOGO; ti.extension = 'CLIP'
bl = nt.nodes["Principled BSDF"]; mxl = nt.nodes.new("ShaderNodeMix"); mxl.data_type = 'RGBA'
nt.links.new(ti.outputs["Alpha"], mxl.inputs[0]); mxl.inputs[6].default_value = (0.97, 0.95, 0.9, 1)
nt.links.new(ti.outputs["Color"], mxl.inputs[7]); nt.links.new(mxl.outputs[2], bl.inputs["Base Color"])
bl.inputs["Roughness"].default_value = 0.35
vs = np.array([v.co[:] for v in P["bucket"].data.vertices]); rad = (vs.max(0) - vs.min(0))[0] / 2 * 1.02; hgt = (vs.max(0) - vs.min(0))[2]
bm2 = bmesh.new(); seg = 24; arc_ = math.radians(110); uvl = bm2.loops.layers.uv.new(); rows = []
for jj in range(2):
    z = hgt * (0.28 + 0.42 * jj); row = []
    for i in range(seg + 1):
        aa = -arc_ / 2 + arc_ * i / seg
        row.append(bm2.verts.new((rad * math.sin(aa), -rad * math.cos(aa), z)))
    rows.append(row)
for i in range(seg):
    f = bm2.faces.new((rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]))
    for lp_ in f.loops:
        v = lp_.vert; ii = rows[0].index(v) if v in rows[0] else rows[1].index(v); jj = 0 if v in rows[0] else 1
        lp_[uvl].uv = (ii / seg, jj)
lab = bpy.data.meshes.new("can_label"); bm2.to_mesh(lab); bm2.free(); lab.materials.append(ml)
for p in lab.polygons: p.use_smooth = True
o = bpy.data.objects.new("prop_bucket_label", lab); C_PROTO.objects.link(o); o.parent = P["bucket"]

# ---------------- map world (S16): generic map texture on a ground plane far away
MAPIMG = bpy.data.images.load(os.path.join(FILM, "assets", "ui", "map_world.jpg"))
bpy.ops.mesh.primitive_plane_add(size=1); mp = bpy.context.object; mp.name = "map_ground"; link(mp, C_MAP)
mp.scale = (MAPW, MAPW, 1); mp.location = (X0, 0, 0)
mm = bpy.data.materials.new("map_ground"); mm.use_nodes = True; nt = mm.node_tree
ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = MAPIMG; ti.interpolation = 'Cubic'
bb = nt.nodes["Principled BSDF"]; nt.links.new(ti.outputs[0], bb.inputs["Base Color"]); bb.inputs["Roughness"].default_value = 0.55
mp.data.materials.append(mm)

json.dump(dict(X0=X0, MAPW=MAPW, END=END, SMOOT=SMOOT, TOWER_P=list(TOWER_P), TOWER_H=TOWER_H, cars=cars, lamps=len(LAMPS)),
          open(os.path.join(os.path.dirname(os.path.abspath(OUT)), "set_info.json"), "w"))
C_PROTO.hide_render = True
lc = bpy.context.view_layer.layer_collection.children['PROTO']; lc.exclude = True
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SET_SAVED", OUT, flush=True)
