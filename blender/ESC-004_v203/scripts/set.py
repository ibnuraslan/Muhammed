"""ESC-004 v201, stage 1: sets. Moon (pit, berm, iron ring, terrain, horizon, rocks, rover, sky Earth), Earth yard
(concrete, belts, filter mountain, dial, pad, fleet field, trucks), space diorama (Earth + Moon spheres), world, sun.
blender -b --factory-startup --python set.py -- ASSETS_DIR OUT.blend
Units: metres. Moon set at the origin; the Earth yard at EY; the space diorama at SP. World/sun switch by keyed values."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hlib import *
from hlib import _tex

A = sys.argv[sys.argv.index('--') + 1:]
AS, OUT = A[0], A[1]
PH = os.path.join(AS, 'ph'); GLB = os.path.join(AS, 'glb'); TEX = os.path.join(AS, 'tex')
rnd = random.Random(4)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene
C_MOON = coll('MOON'); C_EARTH = coll('EARTH'); C_SPACE = coll('SPACE'); C_LIB = coll('LIB')

PIT = 500.0          # pit half-size (1 km square)
DEPTH = 1.524        # 5 ft
BERM_IN, BERM_OUT, BERM_H = 515.0, 540.0, 14.0
WALL_IN, WALL_T, WALL_H = 560.0, 6.0, 360.0
EY = Vector((9000.0, 0.0, 0.0))     # Earth yard origin
SP = Vector((0.0, -9000.0, 0.0))    # space diorama origin
sc['PIT'] = PIT; sc['DEPTH'] = DEPTH; sc['WALL_IN'] = WALL_IN; sc['WALL_H'] = WALL_H
sc['EY'] = EY; sc['SP'] = SP

def mesh_obj(name, bm, coll_, mat=None, smooth=False):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if mat: me.materials.append(mat)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); coll_.objects.link(o); return o

def img_node(N, path, non_color=False):
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True)
    if non_color: t.image.colorspace_settings.name = 'Non-Color'
    return t

# ======================= materials =======================
def regolith(name, folder, tint='#B9B4AC', scale_a=0.25, scale_b=0.031, bump=0.6, value=1.0, warm=0.0):
    """two-scale Poly Haven moon scan mixed by large noise (kills tiling), object coords (world-scale), soft normal"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord')
    def layer(s):
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (s, s, s); L.new(tc.outputs['Object'], mp.inputs['Vector'])
        d = img_node(N, _tex(folder, 'diff')); n = img_node(N, _tex(folder, 'nor_gl'), True)
        L.new(mp.outputs[0], d.inputs['Vector']); L.new(mp.outputs[0], n.inputs['Vector']); return d, n
    da, na = layer(scale_a); db, nb = layer(scale_b)
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.004; nz.inputs['Detail'].default_value = 3
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(nz.outputs['Fac'], mx.inputs['Factor'])
    L.new(da.outputs['Color'], mx.inputs[6]); L.new(db.outputs['Color'], mx.inputs[7])
    tn = N.new('ShaderNodeMix'); tn.data_type = 'RGBA'; tn.blend_type = 'MULTIPLY'; tn.inputs['Factor'].default_value = 1.0
    L.new(mx.outputs[2], tn.inputs[6]); tn.inputs[7].default_value = (*srgb(tint), 1)
    hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Value'].default_value = value; hs.inputs['Saturation'].default_value = 1.0 + warm
    L.new(tn.outputs[2], hs.inputs['Color']); L.new(hs.outputs['Color'], P.inputs['Base Color'])
    nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = bump
    nmx = N.new('ShaderNodeMix'); nmx.data_type = 'RGBA'; L.new(nz.outputs['Fac'], nmx.inputs['Factor'])
    L.new(na.outputs['Color'], nmx.inputs[6]); L.new(nb.outputs['Color'], nmx.inputs[7]); L.new(nmx.outputs[2], nm.inputs['Color'])
    L.new(nm.outputs['Normal'], P.inputs['Normal'])
    P.inputs['Roughness'].default_value = 0.92; P.inputs['Specular IOR Level'].default_value = 0.3
    return m

M_REG = regolith('Regolith', os.path.join(PH, 'moon_01'), '#C4BEB4')
M_DUG = regolith('RegolithDug', os.path.join(PH, 'moon_dusted_02'), '#8F877C', scale_a=0.4, scale_b=0.06, value=0.95)
M_BERM = regolith('Berm', os.path.join(PH, 'moon_dusted_02'), '#7C6E60', scale_a=0.5, scale_b=0.09, bump=1.0, value=0.85, warm=0.25)
M_FAR = regolith('RegolithFar', os.path.join(PH, 'moon_meteor_01'), '#BDB6AC', scale_a=0.01, scale_b=0.0021, bump=0.4)

def steel_mat():
    """clean painted construction steel (primer red-orange), plate seams + bolts from a procedural pattern, low bump"""
    m = bpy.data.materials.new('IronWall'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord')
    P.inputs['Base Color'].default_value = (*srgb('#B4532C'), 1); P.inputs['Metallic'].default_value = 0.35
    P.inputs['Roughness'].default_value = 0.42; P.inputs['Coat Weight'].default_value = 0.2
    d = img_node(N, _tex(os.path.join(PH, 'metal_plate'), 'nor_gl'), True)
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.08, 0.08, 0.08); L.new(tc.outputs['Object'], mp.inputs['Vector'])
    L.new(mp.outputs[0], d.inputs['Vector']); d.projection = 'BOX'; d.projection_blend = 0.3
    nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.35; L.new(d.outputs['Color'], nm.inputs['Color'])
    # plate seams every 24 m x 36 m: brick texture (mortar = seam, darker)
    br = N.new('ShaderNodeTexBrick'); br.offset = 0.0; br.inputs['Scale'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = 0.25; br.inputs['Brick Width'].default_value = 24.0; br.inputs['Row Height'].default_value = 36.0
    br.inputs['Color1'].default_value = (*srgb('#B4532C'), 1); br.inputs['Color2'].default_value = (*srgb('#A84B27'), 1)
    br.inputs['Mortar'].default_value = (*srgb('#3B1F16'), 1)
    sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sx.inputs[0])
    cx = N.new('ShaderNodeCombineXYZ'); ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'
    L.new(sx.outputs['X'], ad.inputs[0]); L.new(sx.outputs['Y'], ad.inputs[1]); L.new(ad.outputs[0], cx.inputs['X']); L.new(sx.outputs['Z'], cx.inputs['Y'])
    L.new(cx.outputs[0], br.inputs['Vector']); L.new(br.outputs['Color'], P.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.5; bp.inputs['Distance'].default_value = 0.08
    L.new(br.outputs['Fac'], bp.inputs['Height']); L.new(nm.outputs['Normal'], bp.inputs['Normal']); L.new(bp.outputs['Normal'], P.inputs['Normal'])
    return m
M_STEEL = steel_mat()
M_CONC = pbr('Concrete', os.path.join(PH, 'concrete_floor_02'), scale=0.25, coord='Object', bump=0.3, bright=1.05)
for l in list(M_CONC.node_tree.links):
    if l.to_socket.name == 'Roughness': M_CONC.node_tree.links.remove(l)
M_CONC.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.82
M_GRASS = mat_basic('GrassField', '#5E9A3A', rough=0.85)
M_BELT = mat_basic('Belt', '#2A2D33', rough=0.6)
M_BELTFRAME = mat_basic('BeltFrame', '#F2B417', rough=0.35, metal=0.3)
M_ROLLER = mat_basic('Roller', '#9AA3AD', rough=0.3, metal=0.8)

def filter_heap_mat(name='FilterHeap', scale=1.0):
    """distance read of a heap of filters: tan cork + white paper speckle (voronoi cells ~ filter size x scale)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale * 2.4)
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 1.0; L.new(mp.outputs[0], vo.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); L.new(vo.outputs['Color'], cr.inputs['Fac'])
    e = cr.color_ramp.elements; e[0].position = 0.0; e[0].color = (*srgb('#C9782F'), 1); e[1].position = 0.55; e[1].color = (*srgb('#E39A4C'), 1)
    el = e.new(0.63); el.color = (*srgb('#F2EEE6'), 1); e.new(0.98).color = (*srgb('#FFFFFF'), 1)
    cr.color_ramp.interpolation = 'CONSTANT'
    L.new(cr.outputs['Color'], P.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; L.new(vo.outputs['Distance'], bp.inputs['Height'])
    L.new(bp.outputs['Normal'], P.inputs['Normal']); P.inputs['Roughness'].default_value = 0.85; P.inputs['Specular IOR Level'].default_value = 0.2
    return m
M_HEAP = filter_heap_mat('FilterHeap', 0.9)       # far mountains: cells ~1 m (reads as a mass of filters at distance)
M_HEAP_NEAR = filter_heap_mat('FilterHeapNear', 18.0)

# ======================= MOON =======================
# ground: 8 km plate with a square hole for the pit; gentle large undulation away from the work area
bm = bmesh.new()
R = 4000.0; n = 160
verts = {}
xs = sorted(set([-R + 2 * R * i / n for i in range(n + 1)] + [-PIT, PIT] + [-PIT + 20 * k for k in range(51)]))
xs = [x for x in xs if -R <= x <= R]
for i, x in enumerate(xs):
    for j, y in enumerate(xs):
        d = max(abs(x), abs(y))
        h = 0.0
        if d > 700:
            w = min(1.0, (d - 700) / 900)
            h = w * (14 * math.sin(x * 0.0031 + 1.3) * math.cos(y * 0.0027) + 6 * math.sin(x * 0.011 + y * 0.007))
        verts[i, j] = bm.verts.new((x, y, h))
for i in range(len(xs) - 1):
    for j in range(len(xs) - 1):
        cx = (xs[i] + xs[i + 1]) / 2; cy = (xs[j] + xs[j + 1]) / 2
        if abs(cx) < PIT and abs(cy) < PIT: continue
        bm.faces.new((verts[i, j], verts[i + 1, j], verts[i + 1, j + 1], verts[i, j + 1]))
G = mesh_obj('MoonGround', bm, C_MOON, M_REG)
for p in G.data.polygons: p.use_smooth = True
# pit floor (sinks while digging; film keys its z) and the 4 pit walls (scaled in z with the depth)
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=50, y_segments=50, size=PIT)
PF = mesh_obj('PitFloor', bm, C_MOON, M_DUG)
for k, (loc, rot) in enumerate((((0, -PIT, 0), (0, 0, 0)), ((0, PIT, 0), (0, 0, math.pi)), ((-PIT, 0, 0), (0, 0, -math.pi / 2)), ((PIT, 0, 0), (0, 0, math.pi / 2)))):
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in ((-PIT, 0, 0), (PIT, 0, 0), (PIT, 0, -1), (-PIT, 0, -1))]
    bm.faces.new(vs)
    # slightly uneven dug edge (a few cm in and out)
    o = mesh_obj('PitWall%d' % k, bm, C_MOON, M_DUG)
    o.location = loc; o.rotation_euler = rot; o.scale = (1, 1, 0.001)
# berm: square soil ring, trapezoid profile, rough top. The south side near MAIN is split into 3 segments (two slump).
def berm_side(name, x0, x1, inner, outer, h, seg=60):
    bm = bmesh.new(); rows = []
    prof = [(inner, 0.0), (inner + 6.0, h * 0.92), ((inner + outer) / 2, h), (outer - 6.0, h * 0.9), (outer, 0.0)]
    for k in range(seg + 1):
        x = x0 + (x1 - x0) * k / seg; row = []
        for (y, z) in prof:
            j = 0.0 if z == 0 else (rnd.random() - 0.5) * 1.2
            row.append(bm.verts.new((x, -y, z + j)))
        rows.append(row)
    for k in range(seg):
        for j in range(len(prof) - 1):
            bm.faces.new((rows[k][j], rows[k + 1][j], rows[k + 1][j + 1], rows[k][j + 1]))
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])          # end caps (a slumped neighbour must never expose an open end)
    o = mesh_obj(name, bm, C_MOON, M_BERM, smooth=True)
    s = o.modifiers.new('Sub', 'SUBSURF'); s.levels = 1; s.render_levels = 1
    return o
BERMS = []
for k in range(4):
    if k == 0:   # south: 3 segments
        for i, (a, b) in enumerate(((-BERM_OUT, -60.0), (-60.0, 60.0), (60.0, BERM_OUT))):
            o = berm_side('Berm_S%d' % i, a, b, BERM_IN, BERM_OUT, BERM_H, seg=max(8, int((b - a) / 8)))
            BERMS.append(o)
    else:
        o = berm_side('Berm_%d' % k, -BERM_OUT, BERM_OUT, BERM_IN, BERM_OUT, BERM_H, seg=120)
        o.rotation_euler = (0, 0, k * math.pi / 2); BERMS.append(o)
for o in BERMS:
    o.scale = (1, 1, 0.001)   # film grows them
# iron wall: 10 courses of 36 m around the ring; each course = one mesh ring (4 sides), film drops them in sequence
COURSES = []
for c in range(10):
    bm = bmesh.new()
    z0, z1 = c * 36.0, (c + 1) * 36.0
    a, b = WALL_IN, WALL_IN + WALL_T
    for k in range(4):
        q = Matrix.Rotation(k * math.pi / 2, 4, 'Z')
        bmesh.ops.create_cube(bm, size=1.0, matrix=q @ Matrix.Translation((0, -(a + b) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal((2 * b, b - a, z1 - z0 - 0.05, 1)))
    o = mesh_obj('IronCourse%02d' % c, bm, C_MOON, M_STEEL); COURSES.append(o)
    o.visible_shadow = False   # the 360 m wall would shade the whole work area for any usable sun; not visible from inside
    bv = o.modifiers.new('Bevel', 'BEVEL'); bv.width = 0.25; bv.segments = 1
# a walkway lip on top (MAIN stands on the wall top in B10/B12)
bm = bmesh.new()
for k in range(4):
    q = Matrix.Rotation(k * math.pi / 2, 4, 'Z')
    bmesh.ops.create_cube(bm, size=1.0, matrix=q @ Matrix.Translation((0, -(WALL_IN + WALL_T / 2), WALL_H + 0.6)) @ Matrix.Diagonal((2 * (WALL_IN + WALL_T) + 2, WALL_T + 1.2, 1.2, 1)))
RAIL = mesh_obj('WallTopLip', bm, C_MOON, mat_basic('WallLip', '#6F7A86', rough=0.45, metal=0.5)); RAIL.visible_shadow = False

# horizon mountains: a displaced ring at 3.2-4 km (lit grey peaks above the horizon in every direction)
bm = bmesh.new(); segs = 360; rings = 6
rv = []
for i in range(rings + 1):
    rr = 3000 + 1100 * i / rings; row = []
    for k in range(segs):
        a = 2 * math.pi * k / segs
        h = (0 if i in (0, rings) else 1) * (120 + 160 * (0.5 + 0.5 * math.sin(a * 5 + 1.1)) * (0.6 + 0.4 * math.sin(a * 13 + i)) + 90 * math.sin(a * 31 + i * 2.1) ** 2)
        h *= math.sin(math.pi * i / rings) ** 0.7
        row.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), h)))
    rv.append(row)
for i in range(rings):
    for k in range(segs):
        bm.faces.new((rv[i][k], rv[i][(k + 1) % segs], rv[i + 1][(k + 1) % segs], rv[i + 1][k]))
HZ = mesh_obj('HorizonRing', bm, C_MOON, M_FAR, smooth=True)
d = HZ.modifiers.new('Sub', 'SUBSURF'); d.levels = 2; d.render_levels = 2
tx = bpy.data.textures.new('HzNoise', 'CLOUDS'); tx.noise_scale = 120; dm = HZ.modifiers.new('Disp', 'DISPLACE'); dm.texture = tx; dm.strength = 60; dm.texture_coords = 'GLOBAL'

# rocks: displaced icospheres scattered in the work area (outside the pit), varied sizes; plus a few boulders
M_ROCK = regolith('Rock', os.path.join(PH, 'rocky_terrain_02'), '#A8A39C', scale_a=0.6, scale_b=0.15, bump=0.7, value=0.9)
rock_lib = []
for k in range(6):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    for v in bm.verts:
        v.co *= 0.75 + 0.5 * rnd.random(); v.co.z *= 0.55
    o = mesh_obj('RockLib%d' % k, bm, C_LIB, M_ROCK, smooth=True); rock_lib.append(o)
def scatter_rocks(cx, cy, r, n, smin, smax, avoid_pit=True, prefix='Rk'):
    made = 0; tries = 0
    while made < n and tries < n * 20:
        tries += 1
        x = cx + (rnd.random() * 2 - 1) * r; y = cy + (rnd.random() * 2 - 1) * r
        if avoid_pit and abs(x) < PIT + 3 and abs(y) < PIT + 3: continue
        if BERM_IN - 2 < max(abs(x), abs(y)) < BERM_OUT + 2: continue
        if WALL_IN - 3 < max(abs(x), abs(y)) < WALL_IN + WALL_T + 3: continue
        s = smin * (smax / smin) ** rnd.random()
        o = bpy.data.objects.new(f'{prefix}{made}', rock_lib[made % 6].data); C_MOON.objects.link(o)
        o.location = (x, y, -0.25 * s); o.scale = (s, s * (0.7 + 0.6 * rnd.random()), s); o.rotation_euler = (0, 0, rnd.random() * 6.28)
        made += 1
scatter_rocks(0, -520, 22, 90, 0.08, 0.6)          # MAIN's work area (apron in front of him)
scatter_rocks(0, -600, 250, 120, 0.3, 3.0)        # beyond the wall line
scatter_rocks(900, -700, 400, 60, 0.6, 6.0)
scatter_rocks(-900, 400, 600, 60, 0.6, 7.0)

# rover (Sketchfab CC-BY) parked on the apron, west of MAIN
def glb(name, size, coll_, loc, yaw=0.0, axis='max'):
    root, ms = import_glb(os.path.join(GLB, name + '.glb'), coll_, name.capitalize() + '_ROOT', target_size=size, axis=axis)
    root.location = Vector(root.location) + Vector(loc); root.rotation_euler = (0, 0, math.radians(yaw)); return root, ms
ROVER, _ = glb('rover', 4.2, C_MOON, (-24.0, -512.0, 0.0), yaw=20)

# sky Earth: textured sphere 100 km away, north, 28 deg up; emission day map + clouds (always a bright day side)
def earth_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for nn in list(N):
        if nn.type == 'BSDF_PRINCIPLED': N.remove(nn)
    tc = N.new('ShaderNodeTexCoord')
    day = img_node(N, os.path.join(TEX, '2k_earth_daymap.jpg')); cl = img_node(N, os.path.join(TEX, '2k_earth_clouds.jpg'))
    L.new(tc.outputs['UV'], day.inputs['Vector']); L.new(tc.outputs['UV'], cl.inputs['Vector'])
    hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 1.35; hs.inputs['Value'].default_value = 1.15
    L.new(day.outputs['Color'], hs.inputs['Color'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(cl.outputs['Color'], mx.inputs['Factor'])
    L.new(hs.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = (1, 1, 1, 1)
    # rim atmosphere: fresnel towards cyan
    fr = N.new('ShaderNodeLayerWeight'); fr.inputs['Blend'].default_value = 0.35
    mx2 = N.new('ShaderNodeMix'); mx2.data_type = 'RGBA'; L.new(fr.outputs['Facing'], mx2.inputs['Factor'])
    L.new(mx.outputs[2], mx2.inputs[6]); mx2.inputs[7].default_value = (*srgb('#7FD6FF'), 1)
    e = N.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = 1.6; L.new(mx2.outputs[2], e.inputs['Color'])
    L.new(e.outputs[0], N['Material Output'].inputs[0]); return m
M_EARTH = earth_mat('EarthGlobe')
def uv_sphere(name, r, coll_, mat, loc, seg=96):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc)
    o = bpy.context.active_object; o.name = name; link_to(o, coll_); o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
el = math.radians(28); az = math.radians(18); dist = 100000.0   # north, 18 deg toward east (in the hook framing from frame 1)
SKYEARTH = uv_sphere('SkyEarth', 9500.0, C_MOON, M_EARTH, (dist * math.cos(el) * math.sin(az), dist * math.cos(el) * math.cos(az), dist * math.sin(el)))
SKYEARTH.rotation_euler = (math.radians(20), 0, math.radians(200))
SKYEARTH.visible_shadow = False; SKYEARTH.visible_diffuse = False; SKYEARTH.visible_glossy = False

# ======================= EARTH YARD (at EY) =======================
def at(v): return EY + Vector(v)
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=4, y_segments=4, size=420)
YG = mesh_obj('YardConcrete', bm, C_EARTH, M_CONC); YG.location = at((0, 300, 0))
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=8, y_segments=8, size=6000)
FG = mesh_obj('EarthField', bm, C_EARTH, M_GRASS); FG.location = at((0, 0, -0.05))
# far tree line / hills so the horizon is never empty: a low displaced green ring
bm = bmesh.new(); rv = []
for i in range(4):
    rr = 1800 + 500 * i; row = []
    for k in range(240):
        a = 2 * math.pi * k / 240
        h = (0 if i in (0, 3) else 1) * (40 + 35 * math.sin(a * 7 + i) + 20 * math.sin(a * 19))
        row.append(bm.verts.new((EY.x + rr * math.cos(a), EY.y + 300 + rr * math.sin(a), h)))
    rv.append(row)
for i in range(3):
    for k in range(240):
        bm.faces.new((rv[i][k], rv[i][(k + 1) % 240], rv[i + 1][(k + 1) % 240], rv[i + 1][k]))
mesh_obj('EarthHills', bm, C_EARTH, mat_basic('Hills', '#4F8A3A', rough=0.9), smooth=True)

def cone_heap(name, r, h, coll_, mat, loc, seg=96, rings=24, lump=0.06, seed=1):
    rr = random.Random(seed); bm = bmesh.new(); rows = []
    top = bm.verts.new((0, 0, h))
    for i in range(1, rings + 1):
        t = i / rings; row = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            rad = r * t * (1 + lump * (math.sin(a * 5 + seed) * 0.6 + rr.random() - 0.5))
            z = h * (1 - t) ** 1.15 + (h * lump * 0.5 * (rr.random() - 0.5) if i < rings else 0)
            row.append(bm.verts.new((rad * math.cos(a), rad * math.sin(a), max(0.0, z))))
        rows.append(row)
    for k in range(seg): bm.faces.new((top, rows[0][k], rows[0][(k + 1) % seg]))
    for i in range(rings - 1):
        for k in range(seg):
            bm.faces.new((rows[i][k], rows[i + 1][k], rows[i + 1][(k + 1) % seg], rows[i][(k + 1) % seg]))
    o = mesh_obj(name, bm, coll_, mat, smooth=True); o.location = loc; return o
MTN_E = cone_heap('EarthMountain', 120.0, 95.0, C_EARTH, M_HEAP, at((0, 150, 0)), seed=3)
NEWHEAP = cone_heap('EarthNewHeap', 30.0, 16.0, C_EARTH, M_HEAP, at((0, 150, 0)), seed=7)   # B11/B16 (film scales it)
WORKHEAP = cone_heap('WorkHeap', 2.6, 1.15, C_EARTH, M_HEAP_NEAR, at((0.0, 3.2, 0)), seg=64, rings=16, lump=0.12, seed=5)

# belts: 4 conveyor lines converging on the mountain foot (frames yellow, dark belt, rollers)
BELTS = []
def conveyor(name, p0, p1, w=1.6, h=1.1):
    p0 = Vector(p0); p1 = Vector(p1); d = p1 - p0; L_ = d.length; yaw = math.atan2(d.y, d.x)
    root = bpy.data.objects.new(name, None); C_EARTH.objects.link(root); root.location = p0; root.rotation_euler = (0, 0, yaw)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((L_ / 2, 0, h)) @ Matrix.Diagonal((L_, w, 0.08, 1)))
    b = mesh_obj(name + '_Belt', bm, C_EARTH, M_BELT); b.parent = root
    bm = bmesh.new()
    for s in (-1, 1):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((L_ / 2, s * (w / 2 + 0.06), h + 0.05)) @ Matrix.Diagonal((L_, 0.1, 0.32, 1)))
    for k in range(int(L_ / 3) + 1):
        for s in (-1, 1):
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((k * 3.0, s * (w / 2 + 0.06), h / 2)) @ Matrix.Diagonal((0.12, 0.12, h, 1)))
    fr = mesh_obj(name + '_Frame', bm, C_EARTH, M_BELTFRAME); fr.parent = root
    root['length'] = L_; root['height'] = h; root['width'] = w
    BELTS.append(root); return root
MF = at((0, 150, 0))
for k, a in enumerate((200, 250, 305, 340)):
    aa = math.radians(a); far = MF + Vector((math.cos(aa), math.sin(aa), 0)) * 420; near = MF + Vector((math.cos(aa), math.sin(aa), 0)) * 112
    conveyor('Belt%d' % k, far, near)
# the work belt: ends beside MAIN's work heap
conveyor('BeltWork', at((-60.0, 2.0, 0)), at((-3.2, 2.6, 0)))

# weighing dial (B06): a big round dial on a steel post at the mountain foot
DIAL_ROOT = bpy.data.objects.new('Dial_ROOT', None); C_EARTH.objects.link(DIAL_ROOT); DIAL_ROOT.location = at((78, 40, 0))
DIAL_ROOT.rotation_euler = (0, 0, math.radians(-35))
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, 7)) @ Matrix.Diagonal((1.2, 1.2, 14, 1)))
mesh_obj('DialPost', bm, C_EARTH, mat_basic('DialPost', '#2D6FB7', rough=0.35, metal=0.4)).parent = DIAL_ROOT
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=7.0, depth=1.2, location=(0, 0, 0), rotation=(math.pi / 2, 0, 0))
dc = bpy.context.active_object; dc.name = 'DialCase'; link_to(dc, C_EARTH); dc.parent = DIAL_ROOT; dc.location = (0, 0, 20)
dc.data.materials.append(mat_basic('DialCase', '#2D6FB7', rough=0.3, metal=0.4))
bpy.ops.mesh.primitive_circle_add(vertices=96, radius=6.4, fill_type='NGON', location=(0, -0.62, 20), rotation=(math.pi / 2, 0, 0))
df = bpy.context.active_object; df.name = 'DialFace'; link_to(df, C_EARTH); df.parent = DIAL_ROOT
df.data.materials.append(mat_basic('DialFace', '#F7F5EF', rough=0.4))
M_INK = mat_basic('DialInk', '#1B1E24', rough=0.5)
bm = bmesh.new()
for k in range(41):   # ticks over 270 deg
    a = math.radians(225 - 270 * k / 40); L_ = 1.1 if k % 5 == 0 else 0.55
    c = Vector((math.cos(a), 0, math.sin(a))); t = Vector((-math.sin(a), 0, math.cos(a)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c * (5.8 - L_ / 2) + Vector((0, -0.7, 20))) @ Matrix(((c.x * L_, t.x * 0.14, 0, 0), (0, 0, 0.05, 0), (c.z * L_, t.z * 0.14, 0, 0), (0, 0, 0, 1))))
mesh_obj('DialTicks', bm, C_EARTH, M_INK).parent = DIAL_ROOT
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, 2.6)) @ Matrix.Diagonal((0.28, 0.06, 5.4, 1)))
NEEDLE = mesh_obj('DialNeedle', bm, C_EARTH, mat_basic('Needle', '#E8262B', rough=0.35)); NEEDLE.parent = DIAL_ROOT
NEEDLE.location = (0, -0.8, 20)
# launch pad + chute (B07)
PAD = at((-150, 70, 0))
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=14, depth=1.0, location=PAD + Vector((0, 0, 0.5)))
pd = bpy.context.active_object; pd.name = 'LaunchPad'; link_to(pd, C_EARTH); pd.data.materials.append(mat_basic('Pad', '#C9CDD2', rough=0.5))
bm = bmesh.new()
for k in range(4):
    a = k * math.pi / 2 + math.pi / 4
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(PAD + Vector((math.cos(a) * 12, math.sin(a) * 12, 7))) @ Matrix.Diagonal((0.8, 0.8, 14, 1)))
mesh_obj('PadTowers', bm, C_EARTH, M_BELTFRAME)
# fleet field pads (B09): 40 x 25 grid, 30 m spacing, north of the yard
FLEET0 = at((-585, 700, 0)); sc['FLEET0'] = FLEET0
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=2, y_segments=2, size=1.0)
FIELD = mesh_obj('FleetField', bm, C_EARTH, M_CONC); FIELD.location = FLEET0 + Vector((585, 360, 0.02)); FIELD.scale = (640, 420, 1)
TRUCK, _ = glb('truck', 9.0, C_EARTH, at((-40, 14, 0)), yaw=90)

# ======================= SPACE DIORAMA (at SP) =======================
SPACE_EARTH = uv_sphere('SpaceEarth', 60.0, C_SPACE, M_EARTH, SP + Vector((0, 0, 0)))
SPACE_EARTH.rotation_euler = (math.radians(15), 0, math.radians(120))
m_moonball = bpy.data.materials.new('MoonBall'); m_moonball.use_nodes = True
Nm = m_moonball.node_tree.nodes; Lm = m_moonball.node_tree.links
tmo = img_node(Nm, _tex(os.path.join(PH, 'moon_meteor_01'), 'diff'))
tcm = Nm.new('ShaderNodeTexCoord'); mpm = Nm.new('ShaderNodeMapping'); mpm.inputs['Scale'].default_value = (0.03, 0.03, 0.03)
Lm.new(tcm.outputs['Object'], mpm.inputs['Vector']); Lm.new(mpm.outputs[0], tmo.inputs['Vector']); tmo.projection = 'BOX'; tmo.projection_blend = 0.4
vo_m = Nm.new('ShaderNodeTexVoronoi'); vo_m.inputs['Scale'].default_value = 0.6; Lm.new(tcm.outputs['Object'], vo_m.inputs['Vector'])
nz_m = Nm.new('ShaderNodeTexNoise'); nz_m.inputs['Scale'].default_value = 0.05; nz_m.inputs['Detail'].default_value = 6; Lm.new(tcm.outputs['Object'], nz_m.inputs['Vector'])
cr_m = Nm.new('ShaderNodeValToRGB'); Lm.new(nz_m.outputs['Fac'], cr_m.inputs['Fac'])
cr_m.color_ramp.elements[0].position = 0.35; cr_m.color_ramp.elements[0].color = (*srgb('#B8B2AA'), 1); cr_m.color_ramp.elements[1].position = 0.65; cr_m.color_ramp.elements[1].color = (*srgb('#FFFFFF'), 1)
mx_m = Nm.new('ShaderNodeMix'); mx_m.data_type = 'RGBA'; mx_m.blend_type = 'MULTIPLY'; mx_m.inputs['Factor'].default_value = 1.0
Lm.new(cr_m.outputs['Color'], mx_m.inputs[6]); Lm.new(tmo.outputs['Color'], mx_m.inputs[7]); hs_m = Nm.new('ShaderNodeHueSaturation'); hs_m.inputs['Value'].default_value = 1.8; Lm.new(mx_m.outputs[2], hs_m.inputs['Color'])
Lm.new(hs_m.outputs['Color'], Nm['Principled BSDF'].inputs['Base Color']); Nm['Principled BSDF'].inputs['Roughness'].default_value = 0.85
bp_m = Nm.new('ShaderNodeBump'); bp_m.inputs['Strength'].default_value = 0.35; bp_m.inputs['Distance'].default_value = 0.4
Lm.new(vo_m.outputs['Distance'], bp_m.inputs['Height']); Lm.new(bp_m.outputs['Normal'], Nm['Principled BSDF'].inputs['Normal'])
SPACE_MOON = uv_sphere('SpaceMoon', 38.0, C_SPACE, m_moonball, SP + Vector((70, 30, 240)))
SPACE_MOON.visible_shadow = False; SPACE_EARTH.visible_shadow = False

# ======================= world + sun =======================
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes; L = w.node_tree.links
for nn in list(N):
    if nn.type != 'OUTPUT_WORLD': N.remove(nn)
out = [nn for nn in N if nn.type == 'OUTPUT_WORLD'][0]
lp = N.new('ShaderNodeLightPath')
# camera-seen sky: Moon = deep navy gradient + stars; Earth = cyan-to-white gradient (STYLE_ANIMATED)
tcw = N.new('ShaderNodeTexCoord'); sxw = N.new('ShaderNodeSeparateXYZ'); L.new(tcw.outputs['Generated'], sxw.inputs[0])
gm = N.new('ShaderNodeValToRGB'); L.new(sxw.outputs['Z'], gm.inputs['Fac'])
gm.color_ramp.elements[0].position = 0.0; gm.color_ramp.elements[0].color = (*srgb('#3A6DB8'), 1)
gm.color_ramp.elements[1].position = 0.6; gm.color_ramp.elements[1].color = (*srgb('#0B1C45'), 1)
st = img_node(N, os.path.join(TEX, '2k_stars_milky_way.jpg')); st.projection = 'FLAT'
env = N.new('ShaderNodeTexEnvironment'); env.image = st.image; N.remove(st)
sm = N.new('ShaderNodeMix'); sm.data_type = 'RGBA'; sm.blend_type = 'SCREEN'; sm.inputs['Factor'].default_value = 0.9
L.new(gm.outputs['Color'], sm.inputs[6]); L.new(env.outputs['Color'], sm.inputs[7])
ge = N.new('ShaderNodeValToRGB'); L.new(sxw.outputs['Z'], ge.inputs['Fac'])
ge.color_ramp.elements[0].position = 0.0; ge.color_ramp.elements[0].color = (*srgb('#E8F7FF'), 1)
ge.color_ramp.elements[1].position = 0.32; ge.color_ramp.elements[1].color = (*srgb('#3FB6F2'), 1)
ws = N.new('ShaderNodeMix'); ws.name = 'WORLD_SWITCH'; ws.data_type = 'RGBA'; ws.inputs['Factor'].default_value = 0.0
L.new(sm.outputs[2], ws.inputs[6]); L.new(ge.outputs['Color'], ws.inputs[7])
cam_bg = N.new('ShaderNodeBackground'); cam_bg.inputs['Strength'].default_value = 1.0; L.new(ws.outputs[2], cam_bg.inputs['Color'])
# lighting: Moon = lifted cool teal-grey ambient (shadows ~15-20 %), Earth = sky blue ambient
wl = N.new('ShaderNodeMix'); wl.name = 'WORLD_SWITCH_L'; wl.data_type = 'RGBA'; wl.inputs['Factor'].default_value = 0.0
wl.inputs[6].default_value = (*srgb('#6E8CA6'), 1); wl.inputs[7].default_value = (*srgb('#9CC8EA'), 1)
li_bg = N.new('ShaderNodeBackground'); li_bg.name = 'AMBIENT'; li_bg.inputs['Strength'].default_value = 1.0; L.new(wl.outputs[2], li_bg.inputs['Color'])
mixs = N.new('ShaderNodeMixShader'); L.new(lp.outputs['Is Camera Ray'], mixs.inputs[0])
L.new(li_bg.outputs[0], mixs.inputs[1]); L.new(cam_bg.outputs[0], mixs.inputs[2]); L.new(mixs.outputs[0], out.inputs['Surface'])
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 4.2; sun.data.angle = math.radians(1.5); sun.data.color = (1.0, 0.96, 0.9)
SUNDIR = Vector((0.72, -0.5, 1.05)).normalized()   # towards the sun: south-south-east, ~38 deg up (lights faces looking south)
sun.rotation_euler = (-SUNDIR).to_track_quat('-Z', 'Y').to_euler()

sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.6
sc.render.fps = 60; sc.render.resolution_x = 1080; sc.render.resolution_y = 1920
vl = bpy.context.view_layer
C_LIB.hide_render = True; C_LIB.hide_viewport = True
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SET_OK', len(bpy.data.objects))
