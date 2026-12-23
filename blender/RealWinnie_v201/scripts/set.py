"""RealWinnie v201 (C28) stage 1: the seven sets side by side + per-set world/sun.
blender -b --factory-startup --python set.py -- ASSETS_DIR OUT.blend
ASSETS_DIR holds ph/ (Poly Haven CC0), sf/ (Sketchfab CC-BY GLBs), v101lib.blend (bear, crows, child, teddy, loco, ship, desk, pen, rifle),
sketch.png, Caveat.ttf."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from hlib import *

A = sys.argv[sys.argv.index('--') + 1:]
AS, OUT = os.path.abspath(A[0]), os.path.abspath(A[1])
PH, SF = os.path.join(AS, 'ph'), os.path.join(AS, 'sf')
rnd = random.Random(28)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; vl = bpy.context.view_layer
sc.render.fps = 60; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
V = Vector
# set origins (x offsets); one camera travels between them inside motivated wipes
X = {1: 0.0, 2: 300.0, 3: 600.0, 4: 900.0, 5: 1200.0, 6: 1500.0, 7: 1800.0}
sc['X'] = [X[k] for k in range(1, 8)]
C_LIB = coll('LIB'); C = {k: coll(f'S{k}') for k in X}

def mat_tint(m, hexc, fac):
    """multiply the base colour input of every Principled in m by hexc (fac 0..1)."""
    for n in list(m.node_tree.nodes):
        if n.type == 'BSDF_PRINCIPLED':
            bc = n.inputs['Base Color']; L = m.node_tree.links; N = m.node_tree.nodes
            mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = fac
            mx.inputs[7].default_value = (*srgb(hexc), 1)
            if bc.links:
                src = bc.links[0].from_socket; L.new(src, mx.inputs[6])
            else:
                mx.inputs[6].default_value = bc.default_value
            L.new(mx.outputs[2], bc)

def soften(m, rough_min=0.35, bump=0.35):
    for n in m.node_tree.nodes:
        if n.type == 'NORMAL_MAP': n.inputs['Strength'].default_value = min(n.inputs['Strength'].default_value, bump)
        if n.type == 'BSDF_PRINCIPLED':
            r = n.inputs['Roughness']
            if not r.links: r.default_value = max(r.default_value, rough_min)

def glb(name, size=None, axis='max', coll_=None, join=True, rz=0.0):
    root, ms = import_glb(os.path.join(SF, name + '.glb'), coll_ or C_LIB, 'GLB_' + name, size, axis)
    if join:
        ob = bake_root(root, coll_ or C_LIB, name)
        ob.rotation_euler = (0, 0, math.radians(rz))
        bpy.context.view_layer.update()
        # ground it
        zmin = min((ob.matrix_world @ V(c)).z for c in ob.bound_box); ob.location.z -= zmin
        for m in ob.data.materials:
            if m and m.use_nodes: soften(m)
        return ob
    return root

def ph_model(name, res='1k', lod='LOD0'):
    """append every mesh object of a Poly Haven model .blend into LIB, joined."""
    p = os.path.join(PH, name, f'{name}_{res}.blend')
    with bpy.data.libraries.load(p, link=False) as (src, dst):
        dst.objects = list(src.objects)
    obs = [o for o in dst.objects if o is not None and o.type == 'MESH']
    import re
    whole = [o for o in obs if re.match(rf'^{name}_[a-z]_{lod}$', o.name)]
    if not whole: whole = [o for o in obs if re.match(rf'^{name}_(large|mid|tall)_[a-z]_LOD0$', o.name)]
    if whole: obs = whole
    for o in obs:
        C_LIB.objects.link(o)
    return obs

def inst(src, loc, rz=0.0, s=1.0, c=None, name=None):
    o = src.copy(); o.name = name or (src.name + '_i')
    (c or C[1]).objects.link(o); o.location = V(loc) + V((0, 0, src.location.z * s if src.name in C_LIB.objects else 0.0))
    o.rotation_euler = (0, 0, math.radians(rz))
    o.scale = (src.scale.x * s, src.scale.y * s, src.scale.z * s)
    return o

def join_copies(objs, name, c):
    cs = []
    for o in objs:
        o2 = o.copy(); o2.data = o.data.copy(); c.objects.link(o2); o2.parent = None; cs.append(o2)
    bpy.ops.object.select_all(action='DESELECT')
    for o in cs: o.select_set(True)
    bpy.context.view_layer.objects.active = cs[0]
    if len(cs) > 1: bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active; ob.name = name
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
    return ob
def plane(name, sx, sy, m, loc, rot=(0, 0, 0), c=None, uv=1.0, sub=0):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=max(1, sub), y_segments=max(1, sub), size=0.5)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for v in me.vertices: v.co.x *= sx; v.co.y *= sy
    o = bpy.data.objects.new(name, me); (c or C[1]).objects.link(o)
    o.location = V(loc); o.rotation_euler = [math.radians(a) for a in rot]
    me.uv_layers.new();
    for l in me.loops:
        co = me.vertices[l.vertex_index].co; me.uv_layers[0].data[l.index].uv = (co.x * uv, co.y * uv)
    if m: me.materials.append(m)
    return o

def box(name, sx, sy, sz, m, loc, c=None, bev=0.01, rz=0.0, uvs=1.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for v in me.vertices: v.co.x *= sx; v.co.y *= sy; v.co.z *= sz
    o = bpy.data.objects.new(name, me); (c or C[1]).objects.link(o); o.location = V(loc); o.rotation_euler = (0, 0, math.radians(rz))
    if m: me.materials.append(m)
    if bev: bevel_all(o, bev, 2)
    # box-projected texture coords come from the material (Object coords)
    return o

def text(name, body, size, m, loc, rot=(90, 0, 0), font=None, c=None, ext=0.0, align='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'; cu.extrude = ext
    if font: cu.font = bpy.data.fonts.load(font, check_existing=True)
    o = bpy.data.objects.new(name, cu); (c or C[1]).objects.link(o); o.location = V(loc)
    o.rotation_euler = [math.radians(a) for a in rot]; cu.materials.append(m); return o

def lathe(name, prof, m, loc, c=None, seg=24):
    """profile [(r, z), ...] revolved -> a turned object (bollard, inkwell...)."""
    bm = bmesh.new(); rings = []
    for r, z in prof:
        ring = [bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)]
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bm.faces.new(rings[-1][::-1] if True else rings[-1])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); (c or C[1]).objects.link(o); o.location = V(loc); me.materials.append(m)
    return o

FONT_B = '/home/user/Muhammed/blender/assets/fonts/Montserrat-ExtraBold.ttf'
FONT_H = os.path.join(AS, 'Caveat.ttf')
FONT_S = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'

# ------------------------------------------------------------------ materials
M_SNOW = pbr('Snow', os.path.join(PH, 'snow_02'), 0.25, tint='#EEF6FF', tint_fac=0.25, bump=0.35, bright=1.1)
M_SNOWF = pbr('SnowField', os.path.join(PH, 'snow_field_aerial'), 0.06, tint='#F1F7FF', tint_fac=0.2, bump=0.3, bright=1.1)
M_DECK = pbr('Deck', os.path.join(PH, 'wood_floor_deck'), 0.35, bump=0.35)
M_PLANK = pbr('Planks', os.path.join(PH, 'weathered_planks'), 0.4, bump=0.35, tint='#B08050', tint_fac=0.3)
M_GRAVEL = pbr('Gravel', os.path.join(PH, 'gravel_road'), 0.18, bump=0.35)
M_MUD = pbr('Road', os.path.join(PH, 'brown_mud_02'), 0.15, bump=0.3, tint='#C49A6C', tint_fac=0.35)
M_GRASS = pbr('Grass', os.path.join(PH, 'grass_ground'), 0.12, bump=0.3, tint='#7FBF3F', tint_fac=0.25)
M_PARK = pbr('ParkDirt', os.path.join(PH, 'park_dirt'), 0.2, bump=0.3)
M_BRICK = pbr('Brick', os.path.join(PH, 'red_brick_03'), 1.0, bump=0.35, coord='Object')
M_COBBLE = pbr('Cobble', os.path.join(PH, 'cobblestone_floor_01'), 0.3, bump=0.35)
M_FLOOR = pbr('Floor', os.path.join(PH, 'old_wooden_floor_02'), 0.5, bump=0.3)
M_WALL6 = pbr('WallTeal', os.path.join(PH, 'painted_plaster_wall'), 0.6, tint='#2FA7A0', tint_fac=0.85, bump=0.25)
M_WALL7 = pbr('WallCream', os.path.join(PH, 'painted_plaster_wall'), 0.6, tint='#E9C98F', tint_fac=0.7, bump=0.25)
M_TABLE = pbr('TableWood', os.path.join(PH, 'wood_table_001'), 0.8, bump=0.3)
M_RAIL = mat_basic('RailSteel', '#5A5E66', 0.35, 0.9)
M_SLEEPER = pbr('Sleeper', os.path.join(PH, 'weathered_planks'), 0.6, tint='#6B4A2E', tint_fac=0.5, bump=0.3)
M_WHITE = mat_basic('PaintWhite', '#F3EFE4', 0.4)
M_SIGN = mat_basic('SignGreen', '#1E5E3A', 0.45)
M_SIGNTXT = mat_basic('SignText', '#F6EBC8', 0.4)
M_IRON = mat_basic('Iron', '#1E2224', 0.38, 0.85)
M_GOLD = mat_basic('Gilt', '#D8A93A', 0.3, 1.0)
M_HULL = mat_basic('Hull', '#2A3542', 0.45, 0.2)
M_RED = mat_basic('Waterline', '#B5322C', 0.45)
M_CANVAS = mat_basic('Canvas', '#D8CBA6', 0.7)
M_FLAG = mat_basic('Flag', '#C8312A', 0.6)
M_ROPE = mat_basic('Rope', '#B89766', 0.75)
M_PAPER = mat_basic('Paper', '#F7EEDC', 0.6)
M_INK = mat_basic('Ink', '#14234A', 0.25)
M_CRAYON = mat_basic('Crayon', '#3A2A20', 0.8)

def water_mat():
    m = bpy.data.materials.new('Water'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    P.inputs['Base Color'].default_value = (*srgb('#1F7FA8'), 1); P.inputs['Roughness'].default_value = 0.12
    P.inputs['Specular IOR Level'].default_value = 0.35
    tc = N.new('ShaderNodeTexCoord'); w = N.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = 1.4; w.inputs['Detail'].default_value = 6
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 3, 1); L.new(tc.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], w.inputs[0])
    b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.25; b.inputs['Distance'].default_value = 0.1
    L.new(w.outputs['Fac'], b.inputs['Height']); L.new(b.outputs[0], P.inputs['Normal'])
    return m
M_WATER = water_mat()

def bark_snow(m):
    """add a snow cap (white where normal points up) to a tree/log material."""
    N = m.node_tree.nodes; L = m.node_tree.links
    P = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    bc = P.inputs['Base Color']; src = bc.links[0].from_socket if bc.links else None
    geo = N.new('ShaderNodeNewGeometry'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sep.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.45; mr.inputs['From Max'].default_value = 0.75
    L.new(sep.outputs['Z'], mr.inputs['Value'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(mr.outputs['Result'], mx.inputs['Factor'])
    if src: L.new(src, mx.inputs[6])
    else: mx.inputs[6].default_value = bc.default_value
    mx.inputs[7].default_value = (*srgb('#F4F8FF'), 1); L.new(mx.outputs[2], bc)

# ------------------------------------------------------------------ library assets
V1 = os.path.join(AS, 'v101lib.blend')
with bpy.data.libraries.load(V1, link=False) as (src, dst):
    dst.objects = [n for n in src.objects if n in ('pine2', 'fallen', 'loco', 'ship', 'desk', 'pen', 'rifle', 'fence', 'bench', 'teddy')]
for o in dst.objects:
    C_LIB.objects.link(o); o.animation_data_clear(); o.parent = None
    o.location = (0, 0, 0)
    for m in o.data.materials:
        if m and m.use_nodes: soften(m)
PINE = bpy.data.objects['pine2']; FALLEN = bpy.data.objects['fallen']; LOCO = bpy.data.objects['loco']; SHIP = bpy.data.objects['ship']
DESK = bpy.data.objects['desk']; FENCE = bpy.data.objects['fence']; BENCH = bpy.data.objects['bench']

def dims(o):
    bpy.context.view_layer.update(); return o.dimensions.copy()

FIR = ph_model('fir_tree_01', lod='LOD2'); PINEPH = ph_model('pine_tree_01', lod='LOD2'); SAP = ph_model('fir_sapling_medium', lod='LOD1')
TRUNK = ph_model('dead_tree_trunk'); STUMP = ph_model('tree_stump_01'); SHRUB = ph_model('shrub_02')
ROCKS = ph_model('rock_moss_set_01'); CRATEPH = ph_model('wooden_crate_02'); MILCRATE = ph_model('old_military_crate')
BARRELS = ph_model('wooden_barrels_01'); PBENCH = ph_model('painted_wooden_bench'); SLAMP = ph_model('street_lamp_01')
BOOKS = ph_model('book_encyclopedia_set_01'); GRASSM = ph_model('grass_medium_01')
for lst in (FIR, PINEPH, SAP, TRUNK, STUMP, ROCKS):
    for o in lst:
        for m in o.data.materials:
            if m and m.use_nodes: soften(m)
print('PH', [o.name for o in FIR + PINEPH + SAP + TRUNK + ROCKS + GRASSM])

# snowy versions of the PH conifers for S1
def snowy_copy(o):
    o2 = o.copy(); C_LIB.objects.link(o2); o2.name = o.name + '_snow'
    for i, slot in enumerate(o2.material_slots):
        m = slot.material
        if m:
            m2 = m.copy(); bark_snow(m2); slot.link = 'OBJECT'; slot.material = m2
    return o2
FIR_S = [snowy_copy(o) for o in FIR]; PINE_S = [snowy_copy(o) for o in PINEPH]; SAP_S = [snowy_copy(o) for o in SAP]
TRUNK_S = [snowy_copy(o) for o in TRUNK]

def scatter(srcs, c, cx, cy, n, rmin, rmax, smin=0.8, smax=1.25, avoid=None, seed=0, zfix=0.0, arc=None):
    r = random.Random(seed); out = []
    for i in range(n):
        for _ in range(30):
            a = r.uniform(0, 2 * math.pi) if arc is None else r.uniform(*arc)
            d = r.uniform(rmin, rmax); x = cx + d * math.cos(a); y = cy + d * math.sin(a)
            if avoid and any((V((x, y)) - V(p)).length < rr for p, rr in avoid): continue
            break
        out.append(inst(r.choice(srcs), (x, y, zfix), r.uniform(0, 360), r.uniform(smin, smax), c))
    return out

# ================================================================== S1 snowy pine forest (golden hour)
x1 = X[1]
g = plane('SnowGround', 220, 220, M_SNOWF, (x1, 0, 0), c=C[1], uv=1.0, sub=120)
dm = g.modifiers.new('drifts', 'DISPLACE'); tx = bpy.data.textures.new('drift', 'CLOUDS'); tx.noise_scale = 6.0; dm.texture = tx
dm.strength = 0.5; dm.mid_level = 0.6; dm.texture_coords = 'GLOBAL'
gn = plane('SnowNear', 30, 30, M_SNOW, (x1, 4, 0.012), c=C[1], uv=1.0, sub=60)
dm2 = gn.modifiers.new('drifts', 'DISPLACE'); dm2.texture = tx; dm2.strength = 0.15; dm2.mid_level = 0.6; dm2.texture_coords = 'GLOBAL'
# the hunter stands at (x1, 0); the log + mother at (x1+1.2, 9); camera mostly looks +Y
LOGP = V((x1 + 1.0, 9.0, 0))
log = inst(FALLEN, LOGP, 0, 1.0, C[1], 'MotherLog'); d = dims(log)
s = 3.2 / max(d.x, d.y); log.scale = (s, s, s); log.rotation_euler = (0, 0, math.radians(8))
sc['LOGP'] = list(LOGP)
avoid = [((x1, 0), 4.0), ((LOGP.x, LOGP.y), 5.0), ((x1 + 0.5, 4.5), 3.0), ((LOGP.x + 1.0, LOGP.y - 2.5), 3.0), ((x1 + 2.5, 10.5), 3.0)]
pine_d = dims(PINE); PS = 9.0 / pine_d.z
for k, (rmin, rmax, n, seed) in enumerate(((8, 18, 26, 1), (18, 40, 40, 2), (40, 80, 50, 3))):
    for o in scatter([PINE], C[1], x1, 6, n, rmin, rmax, 0.7, 1.35, avoid, seed):
        o.scale = (PS * o.scale.x, PS * o.scale.y, PS * o.scale.z)
for o in scatter(FIR_S + PINE_S, C[1], x1, 6, 30, 6, 30, 0.8, 1.3, avoid, 11): pass
for o in scatter(SAP_S, C[1], x1, 5, 26, 3.0, 14, 0.7, 1.4, avoid, 12): pass
for o in scatter(TRUNK_S, C[1], x1, 6, 6, 6, 20, 0.8, 1.2, avoid, 13): pass
for o in scatter(ROCKS, C[1], x1, 6, 10, 4, 16, 0.6, 1.2, avoid, 14): o.location.z = -0.05
sc['set1_hunter'] = [x1, 0.0]

# ================================================================== S2 rail platform, summer
x2 = X[2]; C2 = C[2]
plane('Meadow2', 300, 300, M_GRASS, (x2, 0, -0.95), c=C2, uv=1.0)
PZ = 0.0                                               # platform top at z=0 (track bed below)
box('PlatformDeckBase', 40, 6.0, 0.9, M_BRICK, (x2, 0, -0.45), C2, 0.02)
plane('PlatformDeck', 40, 6.0, M_DECK, (x2, 0, 0.002), c=C2, uv=0.6)
box('PlatformEdge', 40, 0.35, 0.08, M_WHITE, (x2, -3.0, 0.04), C2, 0.01)
# track bed at y=-5.2: ballast, sleepers, rails
plane('Ballast', 120, 4.2, M_GRAVEL, (x2, -5.2, -0.93), c=C2, uv=1.0)
for i in range(-60, 61):
    box(f'Sleeper{i}', 0.25, 2.6, 0.14, M_SLEEPER, (x2 + i * 0.7, -5.2, -0.86), C2, 0.01)
for yy in (-5.92, -4.48):
    box(f'Rail{yy}', 120, 0.07, 0.14, M_RAIL, (x2, yy, -0.72), C2, 0.005)
loco = inst(LOCO, (x2 - 15, -5.2, -0.79), 0, 1.0, C2, 'Loco'); d = dims(loco)
s = 17.0 / max(d.x, d.y); loco.scale = (s, s, s); bpy.context.view_layer.update()
loco.rotation_euler = (0, 0, math.radians(270 if loco.dimensions.y > loco.dimensions.x else 180)); bpy.context.view_layer.update()
zmin = min((loco.matrix_world @ V(c)).z for c in loco.bound_box); loco.location.z += (-0.72 + 0.07) - zmin
sc['LOCO'] = list(loco.location)
# station building behind the platform
st = glb('station', 22.0, coll_=C_LIB); st_i = inst(st, (x2 + 4, 9.0, 0.0), 0, 1.0, C2, 'Station')
# platform dressing: crates, suitcases, barrels, lamp posts, benches, sign
CR = glb('crate', 0.75, coll_=C_LIB); CR2 = glb('crate2', 0.6, coll_=C_LIB)
SU = glb('suitcase', 0.62, coll_=C_LIB); SU2 = glb('suitcase2', 0.55, coll_=C_LIB)
BRL = join_copies(BARRELS, 'barrels', C_LIB) if len(BARRELS) else None; LP = glb('lamppost', 3.6, axis='z', coll_=C_LIB); CHAIR = glb('chair', 0.95, axis='z', coll_=C_LIB)
CAP = glb('cap', 0.27, coll_=C_LIB); BED = glb('bed', 2.05, coll_=C_LIB); INK = glb('inkwell', 0.07, coll_=C_LIB)
BOOK2 = glb('books', 0.32, coll_=C_LIB); WIN = glb('window', 1.6, coll_=C_LIB); DLAMP = glb('desklamp', 0.48, axis='z', coll_=C_LIB)
TENT = glb('tent', 4.2, coll_=C_LIB); FLAGP = glb('flagpole', 7.0, axis='z', coll_=C_LIB); ROPE = glb('rope', 0.55, coll_=C_LIB)
IRONF = glb('fence', 2.4, coll_=C_LIB); TED = glb('teddy', 0.62, coll_=C_LIB)
SALE_CRATE = join_copies(CRATEPH, 'SaleCrate', C2); _d = dims(SALE_CRATE); _s = 0.62 / max(_d.x, _d.y); SALE_CRATE.scale = (_s,) * 3; bpy.context.view_layer.update(); SALE_CRATE.location = (x2 + 0.9, -1.2, 0); SALE_CRATE.rotation_euler = (0, 0, math.radians(192)); bpy.context.view_layer.update(); SALE_CRATE.location.z -= min((SALE_CRATE.matrix_world @ V(c)).z for c in SALE_CRATE.bound_box)        # the cub sits on it in B4/B5
bpy.context.view_layer.update(); sc['SALE_CRATE'] = list(SALE_CRATE.location) + [SALE_CRATE.dimensions.z]
for i, (dx, dy, o, rz) in enumerate(((3.2, 1.6, CR, 30), (3.9, 1.9, CR2, 5), (3.5, 2.5, CR, -20), (-3.5, 1.8, SU, 80), (-3.0, 2.2, SU2, 10),
                                      (-4.2, 1.4, BRL, 0), (6.5, 1.0, CR, 45), (-7.5, 2.0, CR2, 0), (8.6, 2.2, SU, 20), (-1.8, 2.4, SU2, -35))):
    inst(o, (x2 + dx, dy, PZ), rz, 1.0, C2, f'PlatProp{i}')
for i, dx in enumerate((-12, -4, 5, 13)):
    inst(LP, (x2 + dx, -2.4, PZ), 0, 1.0, C2, f'PlatLamp{i}')
for i, dx in enumerate((-8, 9.5)):
    b = inst(BENCH, (x2 + dx, 2.6, PZ), 0, 1.0, C2, f'PlatBench{i}'); d = dims(b); s = 1.6 / max(d.x, d.y); b.scale = (s, s, s)
# station sign (no brands; place name only)
box('SignBoard', 2.6, 0.08, 0.55, M_SIGN, (x2 - 1.5, 3.6, 2.55), C2, 0.01)
for dx in (-1.1, 1.1):
    box(f'SignPost{dx}', 0.08, 0.08, 2.4, M_SIGN, (x2 - 1.5 + dx, 3.6, 1.2), C2, 0.005)
text('SignText', 'WHITE RIVER', 0.34, M_SIGNTXT, (x2 - 1.5, 3.55, 2.55), rot=(90, 0, 0), font=FONT_S, c=C2, ext=0.005)
for o in scatter(FIR + PINEPH, C2, x2, 30, 40, 22, 70, 0.9, 1.4, [((x2, 0), 20)], 21, zfix=-0.95, arc=(0.2, math.pi - 0.2)): pass
for o in scatter(SHRUB, C2, x2, 8, 14, 7, 16, 0.8, 1.3, [((x2, 0), 6.5)], 22, zfix=-0.95, arc=(0.3, math.pi - 0.3)): pass
for o in scatter(FIR + PINEPH, C2, x2, -30, 30, 12, 60, 0.9, 1.4, [((x2, -5), 8)], 23, zfix=-0.95, arc=(math.pi + 0.3, 2 * math.pi - 0.3)): pass

# ================================================================== S3 camp road (marching)
x3 = X[3]; C3 = C[3]
plane('CampGrass', 300, 300, M_GRASS, (x3, 0, -0.01), c=C3, uv=1.0)
road = plane('CampRoad', 6.0, 160, M_MUD, (x3, 0, 0.0), c=C3, uv=1.0)
for side in (-1, 1):
    for i in range(10):
        t = inst(TENT, (x3 + side * 7.5, -36 + i * 8.0, 0), 90 * side + rnd.uniform(-4, 4), 1.6, C3, f'Tent{side}_{i}')
for i in range(-20, 21):
    box(f'CampPost{i}', 0.1, 0.1, 1.0, M_SLEEPER, (x3 + 3.6, i * 4.0, 0.5), C3, 0.01)
fp = inst(FLAGP, (x3 + 4.8, 10, 0), 0, 1.0, C3, 'FlagPole')
fl = plane('Flag', 1.6, 1.0, M_FLAG, (x3 + 4.8 + 0.82, 10, 6.3), rot=(90, 0, 0), c=C3, sub=16)
wv = fl.modifiers.new('wave', 'WAVE'); wv.height = 0.07; wv.width = 0.5; wv.speed = 0.12; wv.use_normal = False; wv.use_y = False
for o in scatter(FIR + PINEPH, C3, x3, 0, 50, 26, 90, 0.9, 1.4, [((x3, 0), 22)], 31): pass

# ================================================================== S4 dock + troopship
x4 = X[4]; C4 = C[4]
DZ = 0.0
plane('DockDeck', 60, 14, M_PLANK, (x4, 0, DZ), c=C4, uv=0.7)
box('DockSide', 60, 0.4, 2.0, M_PLANK, (x4, -7.0, DZ - 1.0), C4, 0.02)
for i in range(-14, 15):
    box(f'Pile{i}', 0.35, 0.35, 3.2, M_SLEEPER, (x4 + i * 2.1, -7.3, DZ - 1.6), C4, 0.03)
plane('Sea', 800, 600, M_WATER, (x4, -300, DZ - 1.6), c=C4)
ship = inst(SHIP, (x4, -20, DZ - 1.6), 0, 1.0, C4, 'Troopship'); d = dims(ship)
s = 110.0 / max(d.x, d.y); ship.scale = (s, s, s); bpy.context.view_layer.update()
if ship.dimensions.y > ship.dimensions.x: ship.rotation_euler = (0, 0, math.radians(90)); bpy.context.view_layer.update()
zmin = min((ship.matrix_world @ V(c)).z for c in ship.bound_box); ship.location.z += (DZ - 1.6 - 3.5) - zmin
ymax = max((ship.matrix_world @ V(c)).y for c in ship.bound_box); ship.location.y += (-9.5) - ymax
sc['SHIP_TOP'] = max((ship.matrix_world @ V(c)).z for c in ship.bound_box)
# gangway from the dock edge up to the hull opening
gw = plane('Gangway', 1.4, 8.0, M_PLANK, (x4 - 4, -8.0, DZ + 1.5), rot=(-24, 0, 0), c=C4, uv=1.0)
gs = gw.modifiers.new('sol', 'SOLIDIFY'); gs.thickness = 0.08
for sx_ in (-0.7, 0.7):
    rl = plane(f'GangRail{sx_}', 0.05, 8.0, M_ROPE, (x4 - 4 + sx_, -8.0, DZ + 2.45), rot=(-24, 0, 0), c=C4)
    rs = rl.modifiers.new('sol', 'SOLIDIFY'); rs.thickness = 0.05
sc['GANG'] = [x4 - 4, -4.6, DZ]
# bollards (turned cast iron) along the edge
M_BOL = mat_basic('Bollard', '#22262B', 0.4, 0.8)
BOLP = [(0.16, 0), (0.17, 0.05), (0.13, 0.10), (0.12, 0.42), (0.18, 0.50), (0.19, 0.56), (0.12, 0.62), (0.001, 0.64)]
for i, dx in enumerate((-12, -6, 2, 8, 14)):
    lathe(f'Bollard{i}', BOLP, M_BOL, (x4 + dx, -6.4, DZ), C4)
sc['BOLLARD'] = [x4 + 2, -6.4, DZ]
# cargo: crates (one carries the logo), barrels, rope coils, suitcases
LOGO_CRATE = join_copies(CRATEPH, 'LogoCrate', C4)
d = dims(LOGO_CRATE); s = 1.25 / max(d.x, d.y); LOGO_CRATE.scale = (s, s, s); bpy.context.view_layer.update()
LOGO_CRATE.location = (x4 + 5.2, -3.0, 0); LOGO_CRATE.rotation_euler = (0, 0, math.radians(-8)); bpy.context.view_layer.update()
zmin = min((LOGO_CRATE.matrix_world @ V(c)).z for c in LOGO_CRATE.bound_box); LOGO_CRATE.location.z -= zmin - DZ
bpy.context.view_layer.update()
sc['LOGO_CRATE'] = list(LOGO_CRATE.location) + list(LOGO_CRATE.dimensions)
for i, (dx, dy, o, rz) in enumerate(((7.0, -2.2, CR, 10), (7.4, -1.0, CR, 40), (6.8, -1.6, CR2, 0), (3.0, 1.0, BRL, 0), (9.5, 0.5, BRL, 30),
                                      (-7.5, 0.5, CR, 15), (-8.3, 1.2, CR2, 0), (12, -2, SU, 30))):
    inst(o, (x4 + dx, dy, DZ), rz, 1.0, C4, f'DockProp{i}')
for i, dx in enumerate((-16, -2, 12)):
    inst(LP, (x4 + dx, 3.5, DZ), 0, 1.0, C4, f'DockLamp{i}')
# warehouse wall behind the dock
box('Warehouse', 60, 8, 10, M_BRICK, (x4, 12, 5), C4, 0.05)

# ================================================================== S5 zoo (gate, rail, enclosure)
x5 = X[5]; C5 = C[5]
plane('ZooLawn', 300, 300, M_GRASS, (x5, 0, -0.01), c=C5, uv=1.0)
plane('ZooPath', 5, 60, M_GRAVEL, (x5, -10, 0.0), c=C5, uv=1.0)
# gate: two brick pillars + iron gate leaves + arch sign, at y=-12 (camera outside at y<-12)
GY = -12.0
for side in (-1, 1):
    box(f'GatePillar{side}', 0.7, 0.7, 3.0, M_BRICK, (x5 + side * 1.75, GY, 1.5), C5, 0.02)
    box(f'GateCap{side}', 0.85, 0.85, 0.14, mat_basic('Stone', '#D9D2C2', 0.5), (x5 + side * 1.75, GY, 3.07), C5, 0.02)
    # walls running off to the sides
    box(f'ZooWall{side}', 30, 0.5, 2.2, M_BRICK, (x5 + side * 17.1, GY, 1.1), C5, 0.02)
d = dims(IRONF)
GATE_L = inst(IRONF, (x5 - 1.4, GY, 0.05), 0, 1.0, C5, 'GateLeafL'); GATE_R = inst(IRONF, (x5 + 1.4, GY, 0.05), 180, 1.0, C5, 'GateLeafR')
for gl in (GATE_L, GATE_R):
    s = 1.4 / max(d.x, d.y); gl.scale = (s, s, s * 1.0)
sc['GATE'] = [x5, GY]
box('ArchBoard', 4.6, 0.1, 0.62, M_SIGN, (x5, GY - 0.05, 3.55), C5, 0.01)
text('ArchText', 'ZOOLOGICAL GARDENS', 0.3, M_GOLD, (x5, GY - 0.11, 3.6), rot=(90, 0, 0), font=FONT_S, c=C5, ext=0.006)
text('ArchText2', "REGENT'S PARK", 0.15, M_GOLD, (x5, GY - 0.11, 3.36), rot=(90, 0, 0), font=FONT_S, c=C5, ext=0.004)
# enclosure: low wooden rail around a grassy pen with rocks, at y 0..14
fd = dims(FENCE); fs = 2.5 / max(fd.x, fd.y)
for i in range(-4, 5):
    f_ = inst(FENCE, (x5 + i * 2.45, 0.0, 0), 0, 1.0, C5, f'PenRail{i}'); f_.scale = (fs, fs, fs)
sc['RAIL'] = [x5, 0.0, fd.z * fs]
plane('PenGround', 26, 16, M_PARK, (x5, 8.5, 0.002), c=C5, uv=1.0)
for o in scatter(ROCKS, C5, x5 + 2, 11, 8, 2, 6, 1.2, 2.2, None, 51): pass
for o in scatter(SHRUB, C5, x5, 14, 12, 4, 12, 0.9, 1.4, None, 52): pass
for o in scatter(FIR + PINEPH, C5, x5, 22, 30, 10, 60, 1.0, 1.5, [((x5, 0), 14)], 53): pass
for i, dx in enumerate((-9, 9)):
    b = inst(PBENCH[0] if PBENCH else BENCH, (x5 + dx, -3.0, 0), 0, 1.0, C5, f'ZooBench{i}')
for i, dx in enumerate((-6, 6)):
    inst(LP, (x5 + dx, -4.5, 0), 0, 1.0, C5, f'ZooLamp{i}')
# grass tufts near the rail
for o in scatter(GRASSM, C5, x5, -1.5, 60, 0.5, 9, 0.8, 1.4, None, 54): pass

# ================================================================== S6 bedroom (sunny)
x6 = X[6]; C6 = C[6]
RW, RD, RH = 4.4, 4.2, 2.8           # room: x in [-2.2,2.2], y in [-2.1,2.1]
plane('Floor6', RW, RD, M_FLOOR, (x6, 0, 0), c=C6, uv=1.0)
plane('Ceil6', RW, RD, M_WHITE, (x6, 0, RH), rot=(180, 0, 0), c=C6)
WINW, WINZ0, WINZ1 = 1.3, 0.95, 2.25
def wall_with_window(name, m, cx, y, c, w=RW):
    plane(name + 'L', (w - WINW) / 2, RH, m, (cx - (w + WINW) / 4, y, RH / 2), rot=(90, 0, 0), c=c, uv=0.8)
    plane(name + 'R', (w - WINW) / 2, RH, m, (cx + (w + WINW) / 4, y, RH / 2), rot=(90, 0, 0), c=c, uv=0.8)
    plane(name + 'B', WINW, WINZ0, m, (cx, y, WINZ0 / 2), rot=(90, 0, 0), c=c, uv=0.8)
    plane(name + 'T', WINW, RH - WINZ1, m, (cx, y, (RH + WINZ1) / 2), rot=(90, 0, 0), c=c, uv=0.8)
def win_frame(name, cx, y, c):
    for nm, sx, sz, ox, oz in (('L', 0.07, WINZ1 - WINZ0 + 0.14, -WINW / 2, (WINZ0 + WINZ1) / 2), ('R', 0.07, WINZ1 - WINZ0 + 0.14, WINW / 2, (WINZ0 + WINZ1) / 2),
                               ('T', WINW + 0.14, 0.07, 0, WINZ1), ('B', WINW + 0.24, 0.09, 0, WINZ0), ('M', 0.035, WINZ1 - WINZ0, 0, (WINZ0 + WINZ1) / 2),
                               ('H', WINW, 0.035, 0, (WINZ0 + WINZ1) / 2)):
        box(name + nm, sx, 0.12, sz, M_WHITE, (cx + ox, y - 0.03, oz), c, 0.01)
    M_CUR = mat_basic(name + 'Curtain', '#E9D7B0', 0.8)
    for sd in (-1, 1):
        cu_ = plane(name + 'Cur' + str(sd), 0.42, WINZ1 - WINZ0 + 0.45, M_CUR, (cx + sd * (WINW / 2 + 0.16), y - 0.09, (WINZ0 + WINZ1) / 2 + 0.1), rot=(90, 0, 0), c=c, sub=20)
        wv_ = cu_.modifiers.new('folds', 'WAVE'); wv_.height = 0.025; wv_.width = 0.09; wv_.narrowness = 1.0; wv_.use_y = False; wv_.speed = 0.0
wall_with_window('Wall6N', M_WALL6, x6, RD / 2, C6)
plane('Wall6W', RD, RH, M_WALL6, (x6 - RW / 2, 0, RH / 2), rot=(90, 0, 90), c=C6, uv=0.8)
plane('Wall6E', RD, RH, M_WALL6, (x6 + RW / 2, 0, RH / 2), rot=(90, 0, -90), c=C6, uv=0.8)
win_frame('Win6', x6, RD / 2, C6)
bed = inst(BED, (x6 - 0.6, 1.0, 0), 0, 1.0, C6, 'Bed6')
sc['BED'] = list(bed.location) + list(bed.dimensions)
b6 = inst(BOOK2, (x6 + 1.5, 1.7, 0.0), 30, 1.0, C6, 'Books6')
inst(CHAIR, (x6 + 1.6, 0.9, 0), 200, 1.0, C6, 'Chair6')
# crayon drawing of a black bear pinned on the east wall (made in film.py as an image), placeholder plane
draw = plane('BearDrawing', 0.84, 0.60, M_PAPER, (x6 + RW / 2 - 0.01, 0.35, 1.3), rot=(90, 0, -90), c=C6)
# outside the window: lawn + trees
plane('Garden6', 120, 80, M_GRASS, (x6, 40, -0.4), c=C6, uv=1.0)
for o in scatter(FIR + PINEPH + SHRUB, C6, x6, 30, 24, 8, 40, 0.8, 1.3, None, 61, zfix=-0.4, arc=(0.3, math.pi - 0.3)): pass

# ================================================================== S7 the writer's desk (sunlit)
x7 = X[7]; C7 = C[7]
plane('Floor7', RW, RD, M_FLOOR, (x7, 0, 0), c=C7, uv=1.0)
plane('Ceil7', RW, RD, M_WHITE, (x7, 0, RH), rot=(180, 0, 0), c=C7)
wall_with_window('Wall7N', M_WALL7, x7, RD / 2, C7)
plane('Wall7W', RD, RH, M_WALL7, (x7 - RW / 2, 0, RH / 2), rot=(90, 0, 90), c=C7, uv=0.8)
plane('Wall7E', RD, RH, M_WALL7, (x7 + RW / 2, 0, RH / 2), rot=(90, 0, -90), c=C7, uv=0.8)
win_frame('Win7', x7, RD / 2, C7)
desk = inst(DESK, (x7, 1.25, 0), 0, 1.0, C7, 'Desk7'); d = dims(desk); s = 1.4 / max(d.x, d.y); desk.scale = (s, s, s)
bpy.context.view_layer.update(); DESK_TOP = max((desk.matrix_world @ V(c)).z for c in desk.bound_box)
if desk.dimensions.y > desk.dimensions.x: desk.rotation_euler = (0, 0, math.radians(90)); bpy.context.view_layer.update()
sc['DESK_TOP'] = DESK_TOP
inst(CHAIR, (x7, 0.35, 0), 0, 1.0, C7, 'Chair7')
inst(DLAMP, (x7 - 0.52, 1.5, DESK_TOP), 20, 1.0, C7, 'DeskLamp7')
inst(INK, (x7 + 0.33, 1.38, DESK_TOP), 0, 1.0, C7, 'Inkwell7')
inst(BOOK2, (x7 + 0.52, 1.55, DESK_TOP), -20, 1.0, C7, 'Books7')
plane('Garden7', 120, 80, M_GRASS, (x7, 40, -0.4), c=C7, uv=1.0)
for o in scatter(FIR + PINEPH + SHRUB, C7, x7, 30, 24, 8, 40, 0.8, 1.3, None, 71, zfix=-0.4, arc=(0.3, math.pi - 0.3)): pass

# ================================================================== world: one HDRI per set, switched by the keyed scene prop "setid"
HDR = {1: 'snowy_forest_path_01', 2: 'meadow_2', 3: 'meadow_2', 4: 'docklands_02', 5: 'greenwich_park', 6: 'greenwich_park', 7: 'greenwich_park'}
STR = {1: 1.0, 2: 1.0, 3: 1.0, 4: 1.0, 5: 1.0, 6: 1.6, 7: 1.6}
sc['setid'] = 1
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes; L = w.node_tree.links
bg = N['Background']; tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); L.new(tc.outputs['Generated'], mp.inputs[0])
def drv(sock, expr):
    fc = sock.driver_add('default_value'); dv = fc.driver; dv.type = 'SCRIPTED'
    v = dv.variables.new(); v.name = 's'; v.targets[0].id_type = 'SCENE'; v.targets[0].id = sc; v.targets[0].data_path = '["setid"]'
    dv.expression = expr
envs = {}
for k, h in HDR.items():
    if h not in envs:
        t = N.new('ShaderNodeTexEnvironment'); t.image = bpy.data.images.load(os.path.join(PH, 'hdri', h + '_2k.hdr'), check_existing=True)
        L.new(mp.outputs[0], t.inputs[0]); envs[h] = t
cur = envs[HDR[1]].outputs[0]
for h, t in envs.items():
    if h == HDR[1]: continue
    ks = [k for k, hh in HDR.items() if hh == h]
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(cur, mx.inputs[6]); L.new(t.outputs[0], mx.inputs[7])
    drv(mx.inputs['Factor'], ' + '.join(f'(s > {k - 0.5})*(s < {k + 0.5})' for k in ks))
    cur = mx.outputs[2]
L.new(cur, bg.inputs['Color'])
drv(bg.inputs['Strength'], '1.0 + 0.6*(s > 5.5) + 0.7*(s > 3.5)*(s < 4.5)')
# HDRI z-rotation per set (keeps the sun direction plausible)
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.angle = math.radians(2.0)
sc['SUNS'] = {}

sc.frame_set(1)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SET_SAVED', OUT)
