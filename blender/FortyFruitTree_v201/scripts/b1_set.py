"""FortyFruitTree v201, stage 1: orchard set (world, ground, scatter, orchard trees, hero tree, procedural branches, fruit
library, props). blender -b --python b1_set.py -- ASSETS_DIR OUT.blend"""
import bpy, sys, os, math, random, bmesh
from mathutils import Vector, Matrix, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

A = sys.argv[sys.argv.index('--') + 1:]
AS, OUT = A[0], A[1]
FEND = 2345
rnd = random.Random(27)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 60; sc.frame_start = 1; sc.frame_end = FEND
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.engine = 'CYCLES'; sc.cycles.samples = 128; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass
sc.unit_settings.system = 'METRIC'

C_SET = coll('SET'); C_LIB = coll('LIB'); C_ORCH = coll('ORCHARD'); C_HERO = coll('HERO_TREE')

def tex_mat(name, diff, rough=None, bump=None, scale=1.0, bump_str=0.4, rough_val=0.8, proj='BOX', tint=None, sss=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale)
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    def img(path, cs='sRGB'):
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True)
        t.image.colorspace_settings.name = cs; t.projection = proj; t.projection_blend = 0.35
        L.new(mp.outputs['Vector'], t.inputs['Vector']); return t
    d = img(diff)
    if tint:
        mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 1.0
        L.new(d.outputs['Color'], mix.inputs[6]); mix.inputs[7].default_value = (*tint, 1); L.new(mix.outputs[2], p.inputs['Base Color'])
    else:
        L.new(d.outputs['Color'], p.inputs['Base Color'])
    if rough:
        r = img(rough, 'Non-Color'); L.new(r.outputs['Color'], p.inputs['Roughness'])
    else:
        p.inputs['Roughness'].default_value = rough_val
    if bump:
        b = img(bump, 'Non-Color'); bn = N.new('ShaderNodeBump'); bn.inputs['Strength'].default_value = bump_str
        bn.inputs['Distance'].default_value = 0.02
        L.new(b.outputs['Color'], bn.inputs['Height']); L.new(bn.outputs['Normal'], p.inputs['Normal'])
    if sss:
        p.inputs['Subsurface Weight'].default_value = sss
    return m

T = AS + '/'
M_BARK = tex_mat('Bark', T + 'tree_bark_03/textures/tree_bark_03_diff_2k.jpg', None, T + 'tree_bark_03/textures/tree_bark_03_disp_2k.png',
                 scale=6.0, bump_str=0.9, rough_val=0.85, tint=(0.55, 0.47, 0.42))
M_BARK_FINE = tex_mat('BarkFine', T + 'bark_brown_02/textures/bark_brown_02_diff_2k.jpg', T + 'bark_brown_02/textures/bark_brown_02_rough_2k.jpg',
                      T + 'bark_brown_02/textures/bark_brown_02_disp_2k.png', scale=32.0, bump_str=1.2, tint=(0.50, 0.42, 0.36))
M_GROUND = tex_mat('Ground', T + 'forest_ground_04/textures/forest_ground_04_diff_2k.jpg', None, T + 'forest_ground_04/textures/forest_ground_04_disp_2k.png',
                   scale=0.45, bump_str=0.5, rough_val=0.9, proj='FLAT', tint=(0.42, 0.40, 0.30))

# ---------------- world: pure-sky HDRI (lighting) + graded aqua sky for camera rays, noon -> late afternoon mix
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True; nt = w.node_tree; N = nt.nodes; L = nt.links
for n in list(N): N.remove(n)
out = N.new('ShaderNodeOutputWorld')
tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); L.new(tc.outputs['Generated'], mp.inputs['Vector'])
mp.inputs['Rotation'].default_value = (0, 0, math.radians(200))
e1 = N.new('ShaderNodeTexEnvironment'); e1.image = bpy.data.images.load(T + 'hdri/qwantani_noon_puresky_2k.hdr'); L.new(mp.outputs['Vector'], e1.inputs['Vector'])
e2 = N.new('ShaderNodeTexEnvironment'); e2.image = bpy.data.images.load(T + 'hdri/qwantani_late_afternoon_puresky_2k.hdr'); L.new(mp.outputs['Vector'], e2.inputs['Vector'])
hmix = N.new('ShaderNodeMix'); hmix.name = 'GoldenMix'; hmix.data_type = 'RGBA'; hmix.inputs['Factor'].default_value = 0.0
L.new(e1.outputs['Color'], hmix.inputs[6]); L.new(e2.outputs['Color'], hmix.inputs[7])
bg_light = N.new('ShaderNodeBackground'); bg_light.name = 'BGLight'; bg_light.inputs['Strength'].default_value = 0.55
L.new(hmix.outputs[2], bg_light.inputs['Color'])
# camera sky: client aqua (#2CD3D9 high -> #B8D8E0 horizon) modulated by the HDRI's own luminance variation (not a flat gradient)
sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs['Vector'])
ramp = N.new('ShaderNodeValToRGB'); L.new(sep.outputs['Z'], ramp.inputs['Fac'])
ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (*srgb('#B8D8E0'), 1)
ramp.color_ramp.elements[1].position = 0.45; ramp.color_ramp.elements[1].color = (*srgb('#2CD3D9'), 1)
gold = N.new('ShaderNodeMix'); gold.name = 'SkyGold'; gold.data_type = 'RGBA'; gold.blend_type = 'MIX'; gold.inputs['Factor'].default_value = 0.0
L.new(ramp.outputs['Color'], gold.inputs[6]); gold.inputs[7].default_value = (*srgb('#E9B676'), 1)
bw = N.new('ShaderNodeRGBToBW'); L.new(hmix.outputs[2], bw.inputs['Color'])
mod = N.new('ShaderNodeMapRange'); L.new(bw.outputs['Val'], mod.inputs['Value']); mod.inputs['From Min'].default_value = 0.0
mod.inputs['From Max'].default_value = 1.2; mod.inputs['To Min'].default_value = 0.75; mod.inputs['To Max'].default_value = 1.25
mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
L.new(gold.outputs[2], mul.inputs[6]); L.new(mod.outputs['Result'], mul.inputs[7])
bg_cam = N.new('ShaderNodeBackground'); bg_cam.name = 'BGCam'; bg_cam.inputs['Strength'].default_value = 0.85
L.new(mul.outputs[2], bg_cam.inputs['Color'])
lp = N.new('ShaderNodeLightPath'); ms = N.new('ShaderNodeMixShader')
L.new(lp.outputs['Is Camera Ray'], ms.inputs['Fac']); L.new(bg_light.outputs[0], ms.inputs[1]); L.new(bg_cam.outputs[0], ms.inputs[2])
L.new(ms.outputs[0], out.inputs['Surface'])

sun_d = bpy.data.lights.new('Sun', 'SUN'); sun_d.energy = 4.0; sun_d.angle = math.radians(1.2); sun_d.color = (1.0, 0.93, 0.84)
sun = bpy.data.objects.new('Sun', sun_d); C_SET.objects.link(sun)
sun.rotation_euler = Euler((math.radians(48), 0, math.radians(-35)), 'XYZ')   # from front-right-high, warm key

# ---------------- ground
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0)); g = bpy.context.object; g.name = 'Ground'; link(g, C_SET)
g.data.materials.append(M_GROUND)

# ---------------- library assets (appended, kept out of render; used through instances)
def append_objs(blend, names=None):
    with bpy.data.libraries.load(blend, link=False) as (df, dt):
        dt.objects = [n for n in df.objects if (names is None or n in names)]
    out = [o for o in dt.objects if o]
    for o in out: C_LIB.objects.link(o)
    return out

def lib_coll(name, objs):
    c = bpy.data.collections.new(name); C_LIB.children.link(c)
    for o in objs:
        for u in list(o.users_collection): u.objects.unlink(o)
        c.objects.link(o); o.location = (0, 0, 0) if len(objs) == 1 else o.location
    return c

tree_objs = append_objs(T + 'island_tree_02/island_tree_02_1k.blend',
                        ['island_tree_02_geometry_nodes', 'island_tree_leaves_a_LOD0', 'island_tree_leaves_b_LOD0', 'island_tree_leaves_c_LOD0',
                         'island_tree_branches_a_LOD0', 'island_tree_branches_b_LOD0', 'island_tree_branches_c_LOD0', 'island_tree_branches_d_LOD0'])
TREE = bpy.data.objects['island_tree_02_geometry_nodes']
c_tree = bpy.data.collections.new('TreeAsset'); C_LIB.children.link(c_tree)
for u in list(TREE.users_collection): u.objects.unlink(TREE)
c_tree.objects.link(TREE)
LEAF_CARD = bpy.data.objects['island_tree_leaves_c_LOD0']
# GN leaves use collections inside the asset; make sure every referenced collection exists
for o in tree_objs: o.hide_render = False

def inst(coll_, name, loc, rot_z=0.0, s=1.0, target=None):
    e = bpy.data.objects.new(name, None); e.instance_type = 'COLLECTION'; e.instance_collection = coll_
    e.location = loc; e.rotation_euler = (0, 0, rot_z); e.scale = (s, s, s); (target or C_SET).objects.link(e); return e

# hero tree (the plum tree that becomes the 40-fruit tree) at the origin
hero = inst(c_tree, 'HeroTree', (0, 0, 0), math.pi, 1.0, C_HERO)   # canopy leans away (+Y): the work side (-Y) is open
# orchard rows: three depth layers, no bare ground
pos = []
for row_y, n0 in ((3.6, -4), (-4.8, -4), (8.0, -4), (-9.5, -4), (13.5, -6), (-15.0, -6), (19.5, -7), (-21.0, -7)):
    for i in range(9 if abs(row_y) < 10 else 13 if abs(row_y) < 17 else 15):
        x = (n0 + i) * 4.3 + rnd.uniform(-0.6, 0.6) + (2.1 if row_y in (-4.8, 8.0) else 0)
        pos.append((x, row_y + rnd.uniform(-0.5, 0.5)))
for x in (-4.4, 4.6, -8.8, 9.0, -13, 13.3):
    pos.append((x + rnd.uniform(-0.4, 0.4), rnd.uniform(-0.6, 0.6)))
PEACH_TREE = None
for k, (x, y) in enumerate(pos):
    if abs(x) < 2.2 and abs(y) < 2.2: continue
    t = inst(c_tree, 'Orch_%02d' % k, (x, y, 0), rnd.uniform(0, 6.28), rnd.uniform(0.85, 1.12), C_ORCH)
    if abs(x - 4.6) < 1 and abs(y) < 1: t.name = 'PeachTree'; PEACH_TREE = t

# ---------------- ground scatter (geometry nodes): grass + flowers + ferns, dense near the hero tree
grass = append_objs(T + 'grass_medium_01/grass_medium_01_1k.blend') + append_objs(T + 'grass_medium_02/grass_medium_02_1k.blend')
flowers = append_objs(T + 'celandine_01/celandine_01_1k.blend') + append_objs(T + 'dandelion_01/dandelion_01_1k.blend')
ferns = append_objs(T + 'fern_02/fern_02_1k.blend') + append_objs(T + 'shrub_04/shrub_04_1k.blend')
debris = append_objs(T + 'bark_debris_01/bark_debris_01_1k.blend')
def mk_coll(name, objs):
    c = bpy.data.collections.new(name); C_LIB.children.link(c)
    import re
    def bad(o): return ('geometry_nodes' in o.name or 'geonodes' in o.name or o.name.endswith('_geo')
                        or (re.search(r'LOD[1-9]', o.name) is not None))
    for o in objs:
        if bad(o):
            for u in list(o.users_collection): u.objects.unlink(o)
            C_LIB.objects.link(o); continue
    objs = [o for o in objs if not bad(o)]
    for o in objs:
        if o.type != 'MESH' or o.parent is not None and o.parent.type == 'MESH': continue
        for u in list(o.users_collection): u.objects.unlink(o)
        c.objects.link(o); o.location = (0, 0, 0)
    for o in objs:   # children stay with their parent collection
        if o.type == 'MESH' and o.parent is not None and o.parent.type == 'MESH':
            for u in list(o.users_collection): u.objects.unlink(o)
            c.objects.link(o)
    return c
cg = mk_coll('GrassLib', grass); cf = mk_coll('FlowerLib', flowers); cfe = mk_coll('FernLib', ferns); cd = mk_coll('DebrisLib', debris)

def rset(node, name, val):
    for sk in node.inputs:
        if sk.name == name:
            try: sk.default_value = val; return
            except Exception: continue
    raise KeyError(name)
def rout(node, dtype):
    for sk in node.outputs:
        if sk.name == 'Value' and sk.type == dtype: return sk
    raise KeyError(dtype)

def scatter(name, size, center, density, colls_w, seed, scale=(0.8, 1.3), z=0.0, mask_hole=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(center[0], center[1], z)); p = bpy.context.object; p.name = name
    p.scale = (size[0], size[1], 1); bpy.ops.object.transform_apply(scale=True); link(p, C_SET)
    md = p.modifiers.new('GN', 'NODES'); ng = bpy.data.node_groups.new(name + '_GN', 'GeometryNodeTree'); md.node_group = ng
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; L = ng.links; gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    joins = N.new('GeometryNodeJoinGeometry')
    for k, (cc, dens) in enumerate(colls_w):
        dp = N.new('GeometryNodeDistributePointsOnFaces'); dp.distribute_method = 'POISSON'
        dp.inputs['Distance Min'].default_value = 0.05; dp.inputs['Density Max'].default_value = density * dens
        dp.inputs['Seed'].default_value = seed + k
        L.new(gi.outputs[0], dp.inputs['Mesh'])
        ci = N.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = cc
        ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
        io = N.new('GeometryNodeInstanceOnPoints'); io.inputs['Pick Instance'].default_value = True
        L.new(dp.outputs['Points'], io.inputs['Points']); L.new(ci.outputs[0], io.inputs['Instance'])
        rv = N.new('FunctionNodeRandomValue'); rv.data_type = 'FLOAT_VECTOR'
        rset(rv, 'Min', (0, 0, 0)); rset(rv, 'Max', (0, 0, 6.283)); rv.inputs['Seed'].default_value = seed + 10 + k
        L.new(rout(rv, 'VECTOR'), io.inputs['Rotation'])
        rs = N.new('FunctionNodeRandomValue'); rs.data_type = 'FLOAT'; rset(rs, 'Min', scale[0]); rset(rs, 'Max', scale[1])
        rs.inputs['Seed'].default_value = seed + 20 + k
        L.new(rout(rs, 'VALUE'), io.inputs['Scale'])
        ri = N.new('FunctionNodeRandomValue'); ri.data_type = 'INT'; rset(ri, 'Min', 0); rset(ri, 'Max', 200)
        ri.inputs['Seed'].default_value = seed + 30 + k
        L.new(rout(ri, 'INT'), io.inputs['Instance Index'])
        L.new(io.outputs[0], joins.inputs[0])
    L.new(joins.outputs[0], go.inputs[0])
    return p

scatter('ScatterCore', (14, 12), (0.5, -1.2), 55.0, [(cg, 1.0), (cf, 0.10), (cfe, 0.035), (cd, 0.02)], 3)
scatter('ScatterMid', (60, 50), (0, 0), 10.0, [(cg, 1.0), (cf, 0.08), (cfe, 0.03)], 7, (0.9, 1.5))

# ---------------- props from Poly Haven (orchard work dressing)
def place(blend, loc, rz, s=1.0, name=None):
    objs = append_objs(blend)
    root = bpy.data.objects.new(name or os.path.basename(blend)[:-9], None); C_SET.objects.link(root)
    for o in objs:
        for u in list(o.users_collection): u.objects.unlink(o)
        C_SET.objects.link(o)
        if o.parent is None: o.parent = root
    root.location = loc; root.rotation_euler = (0, 0, rz); root.scale = (s, s, s)
    return root
place(T + 'wooden_ladder/wooden_ladder_1k.blend', (-2.3, 2.7, 0), math.radians(110), 1.6, 'Ladder')
place(T + 'wooden_crate_01/wooden_crate_01_1k.blend', (-1.4, -1.9, 0), math.radians(15), 0.9, 'Crate1')
place(T + 'wooden_crate_01/wooden_crate_01_1k.blend', (2.4, 1.6, 0), math.radians(-30), 0.9, 'Crate2')
place(T + 'wicker_basket_01/wicker_basket_01_1k.blend', (-1.35, -1.85, 0.355), math.radians(20), 1.0, 'Basket')
place(T + 'watering_can_metal_01/watering_can_metal_01_1k.blend', (1.9, -2.2, 0), math.radians(60), 1.0, 'Can')
place(T + 'trowel_01/trowel_01_1k.blend', (-0.9, -2.2, 0.01), math.radians(80), 1.0, 'Trowel')

# ---------------- procedural fruit library (stone fruit only: peach, nectarine, plum, cherry, apricot, almond, greengage)
def fruit_mesh(kind):
    bm = bmesh.new()
    if kind == 'cherry':
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=0.011)
    elif kind == 'almond':
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=0.018)
        for v in bm.verts: v.co.z *= 1.5; v.co.x *= 0.78
    else:
        r = {'peach': 0.035, 'nectarine': 0.032, 'plum': 0.026, 'apricot': 0.025, 'greengage': 0.022}[kind]
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=r)
        for v in bm.verts:
            if kind == 'plum': v.co.z *= 1.12
            # suture crease along +x for peach / nectarine / apricot / plum
            ang = math.atan2(v.co.y, v.co.x); d = abs(ang)
            v.co *= 1.0 - 0.06 * math.exp(-(d / 0.18) ** 2) * (1 - abs(v.co.z) / (r * 1.2))
            v.co.z *= 0.96 if v.co.z < 0 else 1.0
    me = bpy.data.meshes.new('fruit_' + kind); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me

def fruit_mat(name, base, blush, amount, rough, sheen=0.0, coat=0.0, spots=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; p = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 6
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    sepz = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sepz.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.03; mr.inputs['From Max'].default_value = 0.035
    L.new(sepz.outputs['Y'], mr.inputs['Value'])
    add = N.new('ShaderNodeMath'); add.operation = 'MULTIPLY_ADD'; L.new(nz.outputs['Fac'], add.inputs[0]); add.inputs[1].default_value = 0.8
    L.new(mr.outputs['Result'], add.inputs[2])
    cr = N.new('ShaderNodeValToRGB'); L.new(add.outputs[0], cr.inputs['Fac'])
    cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[0].color = (*srgb(base), 1)
    cr.color_ramp.elements[1].position = 0.35 + 0.6 * (1 - amount); cr.color_ramp.elements[1].color = (*srgb(blush), 1)
    if spots:
        vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 140; L.new(tc.outputs['Object'], vo.inputs['Vector'])
        st = N.new('ShaderNodeMath'); st.operation = 'LESS_THAN'; L.new(vo.outputs['Distance'], st.inputs[0]); st.inputs[1].default_value = 0.08
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(st.outputs[0], mx.inputs['Factor'])
        L.new(cr.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = (*srgb('#E8D27A'), 1)
        mx.inputs['Factor'].default_value = 0; L.new(mx.outputs[2], p.inputs['Base Color'])
    else:
        L.new(cr.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough
    p.inputs['Subsurface Weight'].default_value = 0.25; p.inputs['Subsurface Radius'].default_value = (0.6, 0.25, 0.15)
    p.inputs['Subsurface Scale'].default_value = 0.004
    if sheen: p.inputs['Sheen Weight'].default_value = sheen; p.inputs['Sheen Roughness'].default_value = 0.4
    if coat: p.inputs['Coat Weight'].default_value = coat; p.inputs['Coat Roughness'].default_value = 0.6
    bmp = N.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.08; L.new(nz.outputs['Fac'], bmp.inputs['Height'])
    L.new(bmp.outputs['Normal'], p.inputs['Normal'])
    return m

# 40 varieties (name, kind, base, blush, blush amount, roughness, sheen, coat, spots)
VARIETIES = []
peach_cols = [('#F2B33D', '#D7442A', .55), ('#F4C04A', '#C93224', .7), ('#EBA83A', '#B8362A', .45), ('#F6D7A0', '#E8828A', .5),
              ('#F0B848', '#E0612E', .6), ('#F3C76A', '#C8452F', .35), ('#E9A73F', '#A72C25', .75), ('#F7E3B8', '#EE9A8C', .4)]
for i, (b, bl, a) in enumerate(peach_cols): VARIETIES.append(('peach%d' % i, 'peach', b, bl, a, 0.55, 0.6, 0.0, 0))
for i, (b, bl, a) in enumerate([('#E8B03C', '#C21F2A', .8), ('#F0C24A', '#D2352B', .65), ('#E5A94A', '#9E1E24', .85), ('#F2D18A', '#DA5F52', .5),
                                ('#EDBB52', '#B4242A', .7)]):
    VARIETIES.append(('nect%d' % i, 'nectarine', b, bl, a, 0.25, 0.0, 0.3, 0))
for i, (b, bl, a) in enumerate([('#4A1F45', '#2A0F2E', .6), ('#6B2142', '#3B0D25', .5), ('#C8B23A', '#B07A2A', .3), ('#B5243A', '#6E1428', .5),
                                ('#3B2A5C', '#1C1433', .6), ('#D9A43A', '#C0522C', .4), ('#7A1E3C', '#4A0E22', .6), ('#8FA43A', '#6F7C2A', .3)]):
    VARIETIES.append(('plum%d' % i, 'plum', b, bl, a, 0.5, 0.0, 0.5, 0))
for i, (b, bl, a) in enumerate([('#8E0F1E', '#4A0610', .5), ('#B3141F', '#6A0A14', .5), ('#F2D26A', '#E25540', .6), ('#5A0A16', '#2A0308', .4),
                                ('#C9202C', '#7A0E18', .5), ('#E8C25A', '#D8483A', .45)]):
    VARIETIES.append(('cherry%d' % i, 'cherry', b, bl, a, 0.15, 0.0, 0.6, 0))
for i, (b, bl, a) in enumerate([('#F2A23A', '#E0662A', .5), ('#F5B54A', '#D9572B', .4), ('#E8962E', '#C8502A', .55), ('#F7C160', '#E07B3A', .35),
                                ('#EFA33F', '#CF4C2C', .6)]):
    VARIETIES.append(('apri%d' % i, 'apricot', b, bl, a, 0.5, 0.5, 0.0, 1))
for i, (b, bl, a) in enumerate([('#7FA24A', '#A8B86A', .3), ('#8DAE5A', '#C3B27A', .4), ('#6E9440', '#9CB060', .3)]):
    VARIETIES.append(('almond%d' % i, 'almond', b, bl, a, 0.65, 0.9, 0.0, 0))
for i, (b, bl, a) in enumerate([('#9DBB4A', '#C9C25A', .3), ('#A8C455', '#D4B54A', .4), ('#8CB040', '#B8BC50', .3), ('#B4C860', '#E0B850', .35),
                                ('#94B248', '#C4A646', .3)]):
    VARIETIES.append(('gage%d' % i, 'greengage', b, bl, a, 0.45, 0.0, 0.4, 0))
assert len(VARIETIES) == 40, len(VARIETIES)
C_FRUIT = bpy.data.collections.new('FruitLib'); C_LIB.children.link(C_FRUIT)
meshes = {k: fruit_mesh(k) for k in ('peach', 'nectarine', 'plum', 'cherry', 'apricot', 'almond', 'greengage')}
STEM = bpy.data.materials.new('Stem'); STEM.use_nodes = True
STEM.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*srgb('#5A4A2A'), 1)
for nm, kind, b, bl, a, ro, sh, co_, sp in VARIETIES:
    me = meshes[kind].copy(); me.name = 'F_' + nm; me.materials.append(fruit_mat('M_' + nm, b, bl, a, ro, sh, co_, sp))
    o = bpy.data.objects.new('F_' + nm, me); C_FRUIT.objects.link(o)
    o['kind'] = kind
print('SET_FRUIT', len(C_FRUIT.objects))

# ---------------- procedural tapered bark branch (curve, bevel growth-ready)
def branch(name, pts, r0, r1, mat=None, coll_=None, res=12):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_mode = 'ROUND'; cu.bevel_depth = 1.0
    cu.bevel_resolution = 6; cu.resolution_u = res; cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        bp = sp.bezier_points[i]; bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
        bp.radius = r0 + (r1 - r0) * (i / (len(pts) - 1)) ** 0.8
    o = bpy.data.objects.new(name, cu); (coll_ or C_HERO).objects.link(o)
    o.data.materials.append(mat or M_BARK_FINE)
    return o

# the plum branch the Grafter works on (grows out of the hero trunk toward the Grafter's side)
PB = branch('PlumBranch', [(0.06, -0.08, 1.0), (0.2, -0.4, 1.17), (0.32, -0.7, 1.28), (0.40, -0.92, 1.34), (0.5, -1.15, 1.39),
                          (0.62, -1.42, 1.48), (0.75, -1.7, 1.6)], 0.05, 0.010)
# three more branches for the repeated cuts (S08) and the cherry / almond / peach / plum grafts
for nm, pts, r0 in (('BranchB', [(-0.08, -0.05, 1.2), (-0.4, -0.35, 1.4), (-0.7, -0.6, 1.55), (-1.0, -0.8, 1.66)], 0.04),
                    ('BranchC', [(0.1, -0.02, 1.35), (0.5, -0.25, 1.55), (0.85, -0.4, 1.7), (1.15, -0.5, 1.82)], 0.035),
                    ('BranchD', [(-0.05, -0.1, 1.5), (-0.25, -0.5, 1.72), (-0.4, -0.85, 1.9), (-0.5, -1.1, 2.02)], 0.035)):
    branch(nm, pts, r0, 0.009)

bpy.context.view_layer.layer_collection.children['LIB'].exclude = True
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SET_SAVED', OUT)
