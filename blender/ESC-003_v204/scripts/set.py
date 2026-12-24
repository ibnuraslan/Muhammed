"""ESC-003 v201 stage 1: the sets.  blender -b --factory-startup --python set.py -- ASSETS_DIR OUT.blend
World frame = Manhattan grid frame (metres): cross streets run along X (east = +X), avenues along Y (uptown = +Y).
Hero street "W 34th St" = the X axis (carriageway y -7..7). MAIN's brownstone stoop at x=0 on the south side (front y=-12).
The Empire State Building stands on the north side, centre E = (150, 56). The island outline (approximate Manhattan,
grid-aligned) is placed relative to E. The 500 m wall follows the outline 140 m out in the rivers."""
import bpy, bmesh, sys, os, math, random, json
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from hlib import *

A = sys.argv[sys.argv.index('--') + 1:]
AS, OUT = os.path.abspath(A[0]), os.path.abspath(A[1])
GLB, PH = os.path.join(AS, 'glb'), os.path.join(AS, 'ph')
rnd = random.Random(3003)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.fps = 60
sc.unit_settings.system = 'METRIC'
V = Vector
E = V((150.0, 56.0, 0.0))
C_SET = coll('SET'); C_CITY = coll('CITY'); C_STREET = coll('STREET'); C_WALL = coll('WALL'); C_ESB = coll('ESB'); C_SEA = coll('SEA')
C_LIB = coll('LIB')

def mesh_obj(name, bm, mat=None, c=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if mat: me.materials.append(mat)
    o = bpy.data.objects.new(name, me); (c or C_SET).objects.link(o); return o

def wbox(name, size, loc, mat, c=None, bev=0.0, rot_z=0.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    o = mesh_obj(name, bm, mat, c); o.location = loc; o.rotation_euler = (0, 0, rot_z)
    if bev: bevel_all(o, bev, 2)
    return o

# ================================================================== world: HDRI sky + sun
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links; bg = N['Background']
tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); L.new(tc.outputs['Generated'], mp.inputs['Vector'])
mp.inputs['Rotation'].default_value = (0, 0, math.radians(120))
te = N.new('ShaderNodeTexEnvironment'); te.image = bpy.data.images.load(f'{PH}/hdri/kloofendal_48d_partly_cloudy_puresky_1k.hdr')
L.new(mp.outputs[0], te.inputs[0])
# camera rays see a saturated cyan sky (STYLE: bright sky-blue, never grey); lighting rays get the HDRI
hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 1.6; hs.inputs['Value'].default_value = 1.0
L.new(te.outputs[0], hs.inputs['Color'])
tint = N.new('ShaderNodeMix'); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'; tint.inputs['Factor'].default_value = 0.35
L.new(hs.outputs[0], tint.inputs[6]); tint.inputs[7].default_value = (*srgb('#5FB8FF'), 1)
L.new(tint.outputs[2], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.7
# FIXED SKY RULE (director, Dec 24): what the camera (and reflections) see is a clean aqua sky, NO clouds:
# aqua #2CD3D9 at the edges, a soft #B8D8E0 glow. Camera rays: radial screen-space glow; glossy rays: horizon glow by direction.
lp = N.new('ShaderNodeLightPath')
see = N.new('ShaderNodeMath'); see.operation = 'MAXIMUM'; L.new(lp.outputs['Is Camera Ray'], see.inputs[0]); L.new(lp.outputs['Is Glossy Ray'], see.inputs[1])
win = N.new('ShaderNodeTexCoord')
sepw = N.new('ShaderNodeSeparateXYZ'); L.new(win.outputs['Window'], sepw.inputs[0])
dx = N.new('ShaderNodeMath'); dx.operation = 'SUBTRACT'; L.new(sepw.outputs['X'], dx.inputs[0]); dx.inputs[1].default_value = 0.5
dy = N.new('ShaderNodeMath'); dy.operation = 'SUBTRACT'; L.new(sepw.outputs['Y'], dy.inputs[0]); dy.inputs[1].default_value = 0.42
dx2 = N.new('ShaderNodeMath'); dx2.operation = 'MULTIPLY'; L.new(dx.outputs[0], dx2.inputs[0]); dx2.inputs[1].default_value = 1.6     # vertical frame: widen x
vl_ = N.new('ShaderNodeCombineXYZ'); L.new(dx2.outputs[0], vl_.inputs['X']); L.new(dy.outputs[0], vl_.inputs['Y'])
ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(vl_.outputs[0], ln.inputs[0])
gl = N.new('ShaderNodeMapRange'); gl.interpolation_type = 'SMOOTHSTEP'; L.new(ln.outputs['Value'], gl.inputs['Value'])
gl.inputs['From Min'].default_value = 0.05; gl.inputs['From Max'].default_value = 0.75
gen = N.new('ShaderNodeTexCoord'); sepd = N.new('ShaderNodeSeparateXYZ'); L.new(gen.outputs['Generated'], sepd.inputs[0])
hz = N.new('ShaderNodeMapRange'); hz.interpolation_type = 'SMOOTHSTEP'; L.new(sepd.outputs['Z'], hz.inputs['Value'])
hz.inputs['From Min'].default_value = 0.0; hz.inputs['From Max'].default_value = 0.6
cam_or_gl = N.new('ShaderNodeMix'); cam_or_gl.data_type = 'FLOAT'; L.new(lp.outputs['Is Camera Ray'], cam_or_gl.inputs['Factor'])
L.new(hz.outputs['Result'], cam_or_gl.inputs[2]); L.new(gl.outputs['Result'], cam_or_gl.inputs[3])
skyc = N.new('ShaderNodeMix'); skyc.data_type = 'RGBA'; L.new(cam_or_gl.outputs[0], skyc.inputs['Factor'])
skyc.inputs[6].default_value = (*srgb('#B8D8E0'), 1); skyc.inputs[7].default_value = (*srgb('#2CD3D9'), 1)
skyb = N.new('ShaderNodeBackground'); L.new(skyc.outputs[2], skyb.inputs['Color']); skyb.inputs['Strength'].default_value = 1.0
mixs = N.new('ShaderNodeMixShader'); L.new(see.outputs[0], mixs.inputs['Fac']); L.new(bg.outputs[0], mixs.inputs[1]); L.new(skyb.outputs[0], mixs.inputs[2])
L.new(mixs.outputs[0], N['World Output'].inputs['Surface'])
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 5.0; sun.data.angle = math.radians(1.5); sun.data.color = srgb('#FFF3E0')
# late-morning sun from the south-east (lights the street-facing north side + the ESB's south face)
sun.rotation_euler = Euler((math.radians(28), 0, math.radians(215)), 'XYZ')

# ================================================================== materials
def facade_mat(name, cols, win='#22405E', win_rough=0.08, floor_h=3.6, bay=3.2, roof='#8A8C90', frame='#E6DED0', lit=0.0):
    """Box-building facade: per-face colour attribute 'bcol' (random per building) or fixed cols, a world-space window grid,
    roofs grey. One shader for the whole procedural city."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    geo = N.new('ShaderNodeNewGeometry')
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sep.inputs[0])
    nrm = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], nrm.inputs[0])
    def math_(op, a, b=None, clamp=False):
        n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        (L.new(a, n.inputs[0]) if not isinstance(a, (int, float)) else n.inputs[0].__setattr__('default_value', a))
        if b is not None:
            (L.new(b, n.inputs[1]) if not isinstance(b, (int, float)) else n.inputs[1].__setattr__('default_value', b))
        return n.outputs[0]
    ax = math_('ABSOLUTE', nrm.outputs['X']); ay = math_('ABSOLUTE', nrm.outputs['Y']); az = math_('ABSOLUTE', nrm.outputs['Z'])
    u = math_('ADD', math_('MULTIPLY', sep.outputs['X'], ay), math_('MULTIPLY', sep.outputs['Y'], ax))
    fu = math_('FRACT', math_('DIVIDE', u, bay)); fv = math_('FRACT', math_('DIVIDE', sep.outputs['Z'], floor_h))
    wu = math_('MULTIPLY', math_('GREATER_THAN', fu, 0.18), math_('LESS_THAN', fu, 0.82))
    wv = math_('MULTIPLY', math_('GREATER_THAN', fv, 0.28), math_('LESS_THAN', fv, 0.86))
    zmask = math_('GREATER_THAN', sep.outputs['Z'], 2.2)
    win_m = math_('MULTIPLY', math_('MULTIPLY', wu, wv), math_('MULTIPLY', zmask, math_('LESS_THAN', az, 0.5)))
    # facade colour
    if cols is None:
        at = N.new('ShaderNodeAttribute'); at.attribute_name = 'bcol'; at.attribute_type = 'GEOMETRY'; fac_col = at.outputs['Color']
    else:
        rgb = N.new('ShaderNodeRGB'); rgb.outputs[0].default_value = (*srgb(cols), 1); fac_col = rgb.outputs[0]
    # subtle floor-band (spandrel) shading for detail
    band = math_('MULTIPLY', math_('LESS_THAN', fv, 0.12), 0.25)
    dk = N.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'
    L.new(band, dk.inputs['Factor']); L.new(fac_col, dk.inputs[6]); dk.inputs[7].default_value = (*srgb('#B8B0A4'), 1)
    wc = N.new('ShaderNodeRGB'); wc.outputs[0].default_value = (*srgb(win), 1)
    # window frames (cream trim ring) + a lighter upper pane for depth
    iu = math_('MULTIPLY', math_('GREATER_THAN', fu, 0.23), math_('LESS_THAN', fu, 0.77))
    iv = math_('MULTIPLY', math_('GREATER_THAN', fv, 0.33), math_('LESS_THAN', fv, 0.81))
    inner = math_('MULTIPLY', math_('MULTIPLY', iu, iv), win_m)
    frm = math_('SUBTRACT', win_m, inner, True)
    fcol = N.new('ShaderNodeRGB'); fcol.outputs[0].default_value = (*srgb(frame), 1)
    mfr = N.new('ShaderNodeMix'); mfr.data_type = 'RGBA'; L.new(frm, mfr.inputs['Factor']); L.new(dk.outputs[2], mfr.inputs[6]); L.new(fcol.outputs[0], mfr.inputs[7])
    pane = math_('MULTIPLY', math_('GREATER_THAN', fv, 0.6), 0.35)
    wc2 = N.new('ShaderNodeMix'); wc2.data_type = 'RGBA'; L.new(pane, wc2.inputs['Factor']); L.new(wc.outputs[0], wc2.inputs[6]); wc2.inputs[7].default_value = (*srgb('#8FC4EA'), 1)
    mw = N.new('ShaderNodeMix'); mw.data_type = 'RGBA'; L.new(inner, mw.inputs['Factor']); L.new(mfr.outputs[2], mw.inputs[6]); L.new(wc2.outputs[2], mw.inputs[7])
    win_m = inner
    rf = N.new('ShaderNodeRGB'); rf.outputs[0].default_value = (*srgb(roof), 1)
    mr = N.new('ShaderNodeMix'); mr.data_type = 'RGBA'; L.new(math_('GREATER_THAN', az, 0.5), mr.inputs['Factor'])
    L.new(mw.outputs[2], mr.inputs[6]); L.new(rf.outputs[0], mr.inputs[7])
    L.new(mr.outputs[2], P.inputs['Base Color'])
    rr = N.new('ShaderNodeMapRange'); L.new(win_m, rr.inputs['Value']); rr.inputs['To Min'].default_value = 0.6; rr.inputs['To Max'].default_value = win_rough
    L.new(rr.outputs['Result'], P.inputs['Roughness'])
    mt = N.new('ShaderNodeMapRange'); L.new(win_m, mt.inputs['Value']); mt.inputs['To Min'].default_value = 0.0; mt.inputs['To Max'].default_value = 0.5
    L.new(mt.outputs['Result'], P.inputs['Metallic'])
    return m

M_CITY = facade_mat('CityFacade', None)
M_BROWN = facade_mat('Brownstone', '#8A4E36', win='#1D3550', floor_h=3.4, bay=2.0)
M_ASPH = pbr('Asphalt', f'{PH}/asphalt_02', scale=0.25, coord='Object', bump=0.35, tint='#5A5E66', tint_fac=0.35, bright=0.85)
M_CONC = pbr('Sidewalk', f'{PH}/concrete_floor_02', scale=0.35, coord='Object', bump=0.3, bright=1.1)
M_WALLC = pbr('WallConcrete', f'{PH}/concrete_wall_008', scale=0.02, coord='Object', bump=0.3, bright=1.15)
M_CURB = mat_basic('Curb', '#B8B4AC', 0.6)
M_RIVER = mat_basic('River', '#0F8FA8', 0.06, coat=0.0)
M_RIVER.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.35
M_LAND = mat_basic('FarLand', '#7FA06A', 0.85)
M_PARK = mat_basic('Park', '#4FA43A', 0.85)
M_GROUND = mat_basic('IslandGround', '#6E7178', 0.8)
M_STEEL = mat_basic('Steel', '#3B4A55', 0.35, 0.8)
M_BLACK = mat_basic('BlackMetal', '#1E2226', 0.4, 0.6)

# ================================================================== the island outline (km from the ESB, grid frame)
OUTLINE_KM = [(-0.30, -6.30), (0.40, -6.12), (1.00, -5.25), (1.60, -4.45), (2.00, -3.45), (1.85, -2.25), (1.45, -1.05), (1.30, 0.0),
              (1.20, 1.50), (1.05, 3.00), (0.95, 5.00), (1.00, 6.50), (0.65, 8.00), (0.60, 9.50), (0.30, 11.50), (0.10, 13.00),
              (-0.30, 14.50), (-0.90, 14.00), (-1.10, 12.00), (-1.20, 10.00), (-1.32, 8.00), (-1.42, 6.00), (-1.52, 4.00),
              (-1.62, 2.00), (-1.70, 0.00), (-1.62, -1.50), (-1.42, -3.00), (-1.12, -4.50), (-0.82, -5.60), (-0.52, -6.20)]
OUT_M = [V((E.x + x * 1000, E.y + y * 1000, 0)) for x, y in OUTLINE_KM]
def poly_offset(pts, d):
    """offset a closed CCW polygon outward by d (miter, clamped)"""
    n = len(pts); res = []
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
        e1 = (p1 - p0).normalized(); e2 = (p2 - p1).normalized()
        n1 = V((e1.y, -e1.x, 0)); n2 = V((e2.y, -e2.x, 0))
        b = (n1 + n2).normalized(); c = max(0.5, b.dot(n1))
        res.append(p1 + b * (d / c))
    return res
def signed_area(pts):
    return 0.5 * sum(pts[i - 1].x * pts[i].y - pts[i].x * pts[i - 1].y for i in range(len(pts)))
if signed_area(OUT_M) < 0: OUT_M = OUT_M[::-1]
def inside(p, pts):
    c = False; j = len(pts) - 1
    for i in range(len(pts)):
        if ((pts[i].y > p.y) != (pts[j].y > p.y)) and (p.x < (pts[j].x - pts[i].x) * (p.y - pts[i].y) / (pts[j].y - pts[i].y + 1e-9) + pts[i].x):
            c = not c
        j = i
    return c
def fill_poly(name, pts, z, mat, c, z_bot=None):
    bm = bmesh.new(); vs = [bm.verts.new((p.x, p.y, z)) for p in pts]; f = bm.faces.new(vs)
    if z_bot is not None:
        r = bmesh.ops.extrude_face_region(bm, geom=[f]); nv = [e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]
        bmesh.ops.translate(bm, vec=(0, 0, z_bot - z), verts=nv)
    bmesh.ops.triangulate(bm, faces=bm.faces[:]) if False else None
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return mesh_obj(name, bm, mat, c)

# rivers + far land
wbox('Rivers', (80000, 80000, 1.0), (E.x, E.y + 4000, -1.0), M_RIVER, C_CITY)
WEST_SHORE = E.x - 2950; EAST_SHORE = E.x + 2350
wbox('LandWest', (30000, 60000, 2.0), (WEST_SHORE - 15000, E.y + 4000, -0.2), M_LAND, C_CITY)
wbox('LandEast', (30000, 60000, 2.0), (EAST_SHORE + 15000, E.y + 4000, -0.2), M_LAND, C_CITY)
ISLAND = fill_poly('IslandGround', poly_offset(OUT_M, 160), 0.0, M_GROUND, C_CITY, z_bot=-3.0)

# ================================================================== procedural city (one mesh of boxes, Manhattan grid)
HERO = (-75.0, 245.0, -120.0, 118.0)     # x0, x1, y0, y1 kept for the hand-built hero block + ESB
def in_hero(x, y, m=0.0): return HERO[0] - m < x < HERO[1] + m and HERO[2] - m < y < HERO[3] + m
PARK = (E.x - 850, E.x + 0, E.y + 1950, E.y + 6050)
PALETTE = ['#B8A48A', '#C9B79C', '#A35B45', '#8E4B3A', '#D8CFC0', '#9AA6B2', '#7F8C99', '#C78E6A', '#E2D6BE', '#6F7F8F', '#B07A5C']
def height_at(x, y):
    ky = (y - E.y) / 1000.0
    mid = math.exp(-((ky - 0.6) / 1.3) ** 2); down = math.exp(-((ky + 5.4) / 0.8) ** 2)
    base = 16 + 26 * rnd.random() ** 2
    tall = (mid * 1.0 + down * 1.1) * (30 + 220 * rnd.random() ** 2.6)
    return base + tall
CV, CF, CC = [], [], []
def add_box(a, b, col):
    i0 = len(CV)
    for z in (a[2], b[2]):
        CV.extend([(a[0], a[1], z), (b[0], a[1], z), (b[0], b[1], z), (a[0], b[1], z)])
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        CF.append(tuple(i0 + k for k in f)); CC.append(col)
AVE_W, ST_W, BLK_X, BLK_Y = 30.0, 18.0, 250.0, 62.0
n_b = 0
x0 = E.x - 2200; y0 = E.y - 6600
ix = 0
while x0 + ix * (BLK_X + AVE_W) < E.x + 2300:
    bx0 = x0 + ix * (BLK_X + AVE_W); iy = 0
    while y0 + iy * (BLK_Y + ST_W) < E.y + 14800:
        by0 = y0 + iy * (BLK_Y + ST_W)
        lx = bx0
        while lx < bx0 + BLK_X - 6:
            lw = min(bx0 + BLK_X - lx, rnd.choice((18, 24, 30, 40, 55)))
            for half in (0, 1):
                ly0 = by0 + half * BLK_Y / 2; ly1 = ly0 + BLK_Y / 2
                cx, cy = lx + lw / 2, (ly0 + ly1) / 2
                if not inside(V((cx, cy, 0)), OUT_M) or in_hero(cx, cy, 10) or (PARK[0] < cx < PARK[1] and PARK[2] < cy < PARK[3]):
                    continue
                h = height_at(cx, cy); col = srgb(rnd.choice(PALETTE)) + (1.0,)
                boxes = [((lx + 0.6, ly0 + 0.6, 0), (lx + lw - 0.6, ly1 - 0.6, h))]
                if h > 70:      # setbacks
                    s = min(lw, BLK_Y / 2) * 0.18
                    boxes.append(((lx + 0.6 + s, ly0 + 0.6 + s, h), (lx + lw - 0.6 - s, ly1 - 0.6 - s, h + h * 0.18)))
                    if h > 160: boxes.append(((lx + 0.6 + 2.2 * s, ly0 + 0.6 + 2.2 * s, h * 1.18), (lx + lw - 0.6 - 2.2 * s, ly1 - 0.6 - 2.2 * s, h * 1.32)))
                for (a, b) in boxes:
                    add_box(a, b, col)
                n_b += 1
            lx += lw
        iy += 1
    ix += 1
me = bpy.data.meshes.new('CityBlocks'); me.from_pydata(CV, [], CF); me.update()
ca = me.color_attributes.new('bcol', 'FLOAT_COLOR', 'FACE')
for i, c_ in enumerate(CC): ca.data[i].color = c_
me.materials.append(M_CITY)
CITY = bpy.data.objects.new('CityBlocks', me); C_CITY.objects.link(CITY)
print('city buildings', n_b, 'faces', len(CITY.data.polygons))
park = wbox('CentralPark', (PARK[1] - PARK[0], PARK[3] - PARK[2], 0.6), ((PARK[0] + PARK[1]) / 2, (PARK[2] + PARK[3]) / 2, 0.3), M_PARK, C_CITY)

# ================================================================== the Empire State Building (Sketchfab CC-BY, NanoRay), tip at 443 m
root, ms = import_glb(f'{GLB}/esb.glb', C_ESB, 'ESB', target_size=443.0, axis='z')
root.location.x += E.x; root.location.y += E.y
bpy.context.view_layer.update()
for o in list(ms):
    if any(sl.material and sl.material.name.startswith('color_16768282') for sl in o.material_slots):
        ms.remove(o); bpy.data.objects.remove(o, do_unlink=True)      # a gold plate floating by the mast
M_ESBF = facade_mat('ESB_Facade', '#E4DCCB', win='#2B4D70', floor_h=3.9, bay=2.6, roof='#CFC8BA')
for o in ms:
    for sl in o.material_slots:
        m = sl.material
        if m and m.use_nodes and 'Principled BSDF' in m.node_tree.nodes:
            p = m.node_tree.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = max(0.35, p.inputs['Roughness'].default_value)
            c0 = p.inputs['Base Color'].default_value
            if len(o.data.polygons) > 20000 and min(c0[:3]) > 0.45: sl.material = M_ESBF
# the deck he stands on: the top of the lantern (~10 m square, find it from the mesh)
pts = [o.matrix_world @ v.co for o in ms for v in o.data.vertices]
def width_at(z0, z1):
    q = [p for p in pts if z0 <= p.z < z1]
    return (max(p.x for p in q) - min(p.x for p in q)) if q else 0
deck_z = None
for z in [370 + 0.5 * i for i in range(40)]:
    if width_at(z, z + 0.5) > 8.5 and width_at(z + 0.5, z + 3.0) < 7.5:
        deck_z = z + 0.5; break
deck_z = deck_z or 381.0
print('ESB deck z', deck_z)
sc['DECK_Z'] = deck_z; sc['E'] = list(E)
M_DECK = pbr('DeckConcrete', f'{PH}/concrete_floor_02', scale=0.6, coord='Object', bump=0.3, bright=1.05)
deck = wbox('ESB_Deck', (11.0, 11.0, 0.4), (E.x, E.y, deck_z - 0.2 + 0.05), M_DECK, C_ESB, bev=0.04)
# (no parapet: the sea laps the roof edge at the end)

# ================================================================== the hero street (W 34th St), x -420..420
SW_H = 0.15
wbox('Road', (900, 14.0, 0.2), (90, 0, -0.08), M_ASPH, C_STREET)
for s in (-1, 1):
    wbox(f'Sidewalk{s}', (900, 5.0, 0.3), (90, s * 9.5, SW_H - 0.15), M_CONC, C_STREET)
    wbox(f'Curb{s}', (900, 0.22, 0.32), (90, s * 7.1, SW_H - 0.15 + 0.01), M_CURB, C_STREET, bev=0.02)
# cross avenue (6th Ave) at x -60..-30
wbox('Avenue', (30.0, 900, 0.2), (-45, 0, -0.07), M_ASPH, C_STREET)
# lane paint: double yellow centre line + white dashes
M_YEL = mat_basic('PaintYellow', '#F2C200', 0.5); M_WHT = mat_basic('PaintWhite', '#F2F2EE', 0.5)
for s in (-0.12, 0.12): wbox(f'Centre{s}', (900, 0.1, 0.01), (90, s, 0.025), M_YEL, C_STREET)
for i in range(-140, 160):
    x = i * 3.0
    if -64 < x < -26: continue
    if i % 2 == 0:
        for yy in (-3.5, 3.5): wbox(f'Dash{i}_{yy}', (1.8, 0.12, 0.01), (x, yy, 0.025), M_WHT, C_STREET)
# crosswalk zebra at the avenue
for k in range(12):
    for xx in (-27.5, -62.5): wbox(f'Zebra{k}_{xx}', (3.0, 0.6, 0.01), (xx, -6.2 + k * 1.15, 0.026), M_WHT, C_STREET)

# ---- the brownstone row (south side, fronts at y=-12, facing +Y). MAIN's home is the one at x=0.
BR_W, BR_D, BR_H = 6.0, 14.0, 14.5
M_BRTRIM = mat_basic('BrownTrim', '#6E3A28', 0.55); M_DOOR = mat_basic('DoorGreen', '#1F5A48', 0.35, coat=0.4)
M_WINF = mat_basic('WinFrame', '#EDE6D8', 0.45); M_GLASS = mat_basic('WinGlass', '#2A4A68', 0.06, 0.3)
M_RAIL = mat_basic('Rail', '#1C1F22', 0.4, 0.7)
FRONT = -12.0
def brownstone(cx, k):
    tone = ['#A8623F', '#9A5A40', '#B06A46', '#A05E42', '#965236'][k % 5]
    m = facade_mat(f'Brown{k}', tone, win='#1D3550', floor_h=3.4, bay=2.0)
    wbox(f'Brown{k}', (BR_W - 0.08, BR_D, BR_H), (cx, FRONT - BR_D / 2, BR_H / 2), m, C_STREET)
    wbox(f'BrownCornice{k}', (BR_W, 0.6, 0.5), (cx, FRONT + 0.2, BR_H - 0.2), M_BRTRIM, C_STREET, bev=0.05)
    # stoop: 7 steps up to the parlour door at 1.75 m, along +Y from the door
    for i in range(7):
        h = 0.25 * (i + 1); d = 0.32
        wbox(f'Stoop{k}_{i}', (2.0, 2.4 - i * d, h), (cx + 1.2, FRONT + (2.4 - i * d) / 2, h / 2 + SW_H - 0.15 + 0.15), M_BRTRIM, C_STREET, bev=0.015)
    wbox(f'StoopTop{k}', (2.0, 0.6, 1.75), (cx + 1.2, FRONT + 0.3, 1.75 / 2 + SW_H), M_BRTRIM, C_STREET, bev=0.015)
    for sd in (-1, 1):                      # rails, low and solid (no hands use them)
        r = wbox(f'StoopRail{k}_{sd}', (0.06, 2.6, 0.06), (cx + 1.2 + sd * 1.02, FRONT + 1.3, 1.55), M_RAIL, C_STREET)
        r.rotation_euler = (math.atan2(-1.6, 2.4), 0, 0)
        wbox(f'StoopPost{k}_{sd}', (0.07, 0.07, 1.0), (cx + 1.2 + sd * 1.02, FRONT + 2.5, 0.65), M_RAIL, C_STREET)
    wbox(f'Door{k}', (1.1, 0.12, 2.3), (cx + 1.2, FRONT - 0.02, 1.75 + 1.15 + SW_H), M_DOOR, C_STREET, bev=0.02)
    # garden-level window (street level, under the parlour) = where the phone is
    wbox(f'GardenWinF{k}', (1.5, 0.14, 1.25), (cx - 1.4, FRONT + 0.01, 1.05), M_WINF, C_STREET, bev=0.02)
    wbox(f'GardenWinG{k}', (1.3, 0.16, 1.05), (cx - 1.4, FRONT + 0.02, 1.05), M_GLASS, C_STREET)
    wbox(f'GardenSill{k}', (1.6, 0.3, 0.08), (cx - 1.4, FRONT + 0.12, 0.42), M_WINF, C_STREET, bev=0.01)
for k, cx in enumerate((-12, -6, 0, 6, 12)): brownstone(cx, k)

def place(path, name, size, axis, loc, rot_z, c=C_STREET, ground=True):
    r_, ms_ = import_glb(path, c, name, target_size=size, axis=axis, ground=ground)
    r_.rotation_euler = (0, 0, rot_z); r_.location = (loc[0], loc[1], r_.location.z + loc[2])
    return r_, ms_
def front_place(path, name, h, x0, x1, side, rot_extra=0.0):
    """put a building between x0..x1 on the given side (-1 south, +1 north), its front on the street line"""
    r_, ms_ = place(path, name, h, 'z', (0, 0, 0), 0.0)
    r_.rotation_euler = (0, 0, rot_extra); bpy.context.view_layer.update()
    pts_ = [o.matrix_world @ V(c) for o in ms_ for c in o.bound_box]
    mnx, mxx = min(p.x for p in pts_), max(p.x for p in pts_); mny, mxy = min(p.y for p in pts_), max(p.y for p in pts_)
    w_ = mxx - mnx; s = min(1.0, (x1 - x0) / w_)
    r_.scale = r_.scale * s; bpy.context.view_layer.update()
    pts_ = [o.matrix_world @ V(c) for o in ms_ for c in o.bound_box]
    mnx, mxx = min(p.x for p in pts_), max(p.x for p in pts_); mny, mxy = min(p.y for p in pts_), max(p.y for p in pts_)
    dx = (x0 + x1) / 2 - (mnx + mxx) / 2
    dy = (FRONT - mxy) if side < 0 else (-FRONT - mny)
    r_.location.x += dx; r_.location.y += dy
    return r_
# south side
front_place(f'{GLB}/nyb_brick.glb', 'BrickS1', 17.5, -29.5, -15.2, -1, math.radians(0))
front_place(f'{GLB}/nyb_brick.glb', 'BrickS2', 17.5, 15.2, 29.5, -1, math.radians(0))
front_place(f'{GLB}/nyb_whitehall.glb', 'WhitehallS', 92.0, 31, 92, -1, math.radians(0))
front_place(f'{GLB}/nyb_annex.glb', 'AnnexS', 132.0, 94, 136, -1, math.radians(90))
front_place(f'{GLB}/nyb_whitehall.glb', 'WhitehallS2', 92.0, 138, 200, -1, math.radians(0))
front_place(f'{GLB}/nyb_brick.glb', 'BrickS3', 17.5, 202, 216, -1, math.radians(0))
front_place(f'{GLB}/nyb_annex.glb', 'AnnexSW', 132.0, -75, -63, -1, math.radians(90))
# north side (fronts at y=+12)
front_place(f'{GLB}/nyb_annex.glb', 'AnnexN', 132.0, -28, 12, 1, math.radians(270))
front_place(f'{GLB}/nyb_brick.glb', 'BrickN1', 17.5, 14, 28, 1, math.radians(180))
front_place(f'{GLB}/nyb_whitehall.glb', 'WhitehallN', 92.0, 30, 76, 1, math.radians(180))
front_place(f'{GLB}/nyb_whitehall.glb', 'WhitehallNW', 92.0, -75, -62, 1, math.radians(180))
# filler boxes on the hero block backs (so no gaps show between hero and city): simple facade boxes
for (x0_, x1_, y0_, y1_, h_) in ((-75, 245, -120, -40, 40), (-75, -62, 14, 118, 60), (222, 245, 14, 118, 70)):
    o = wbox(f'Filler_{x0_}_{y0_}', (x1_ - x0_, y1_ - y0_, h_), ((x0_ + x1_) / 2, (y0_ + y1_) / 2, h_ / 2), facade_mat(f'FillerM{x0_}{y0_}', '#B9A88F'), C_STREET)
# street props
def prop(path, name, size, axis, loc, rot_z, recolor=None):
    r_, ms_ = place(path, name, size, axis, loc, rot_z)
    if recolor:
        for o in ms_:
            for sl in o.material_slots:
                m = sl.material
                if m and m.use_nodes and 'Principled BSDF' in m.node_tree.nodes:
                    p = m.node_tree.nodes['Principled BSDF']; bc = p.inputs['Base Color']
                    if not bc.links:
                        c0 = bc.default_value
                        if c0[0] > 0.3 and c0[1] > 0.2 and c0[2] < 0.25:      # the yellow body paint
                            m2 = m.copy(); m2.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*srgb(recolor), 1); sl.material = m2
    return r_, ms_
CARS = []
for k, (x, col) in enumerate(((-17, None), (-9.8, '#2E6FD8'), (11.0, '#E8EEF2'), (18, None))):
    r_, ms_ = prop(f'{GLB}/taxi.glb', f'Car{k}', 4.9, 'y', (x, -5.6, SW_H - 0.15), math.radians(90), recolor=col)
    CARS.append(r_.name)
sc['CARS'] = CARS
bus, _ = prop(f'{GLB}/bus.glb', 'Bus', 12.2, 'x', (40, 5.0, 0.0), math.radians(180))
for k, (x, y, rz) in enumerate(((-29.0, 8.6, math.radians(90)), (-61.0, -8.6, math.radians(270)))):
    prop(f'{GLB}/tlight2.glb', f'TrafficLight{k}', 5.4, 'z', (x, y, SW_H), rz)
prop(f'{GLB}/hydrant.glb', 'Hydrant', 0.8, 'z', (-4.2, -8.0, SW_H), math.radians(10))
prop(f'{GLB}/manhole.glb', 'Manhole', 0.95, 'x', (9.0, -2.0, 0.022), 0.0)    # on top of the asphalt (road top z 0.02)
prop(f'{GLB}/barrier.glb', 'BarrierA', 2.0, 'y', (-24, -7.9, SW_H), math.radians(90)) if False else None
# storm drain: a slotted grate in the gutter by the curb at x=3.5 (procedural, cast iron)
M_IRON = mat_basic('CastIron', '#2B2E31', 0.45, 0.7)
GR = V((3.5, -6.55, 0.02))
wbox('DrainFrame', (1.1, 0.75, 0.04), GR, M_IRON, C_STREET, bev=0.01)
for i in range(9):
    wbox(f'DrainBar{i}', (0.06, 0.62, 0.05), GR + V((-0.44 + i * 0.11, 0, 0.012)), M_BLACK, C_STREET)
wbox('DrainHole', (0.98, 0.64, 0.02), GR + V((0, 0, -0.005)), mat_basic('DrainDark', '#0C0D0E', 0.9), C_STREET)
wbox('DrainCurbMouth', (1.1, 0.05, 0.12), V((3.5, -7.22, 0.1)), mat_basic('DrainDark2', '#101214', 0.9), C_STREET)
sc['DRAIN'] = list(GR)
# subway entrance (north sidewalk at x=22): railings, steps going down, two green globe lamps
SUB = V((22.0, 9.6, SW_H))
M_GREEN = mat_basic('SubwayGreen', '#1E6B3C', 0.35, 0.5)
M_GLOBE = emit_mat('GlobeLamp', '#7BFF9A', 3.0)
for sd in (-1, 1):
    wbox(f'SubRail{sd}', (0.06, 4.2, 0.06), SUB + V((sd * 1.0, 0, 1.0)), M_GREEN, C_STREET)
    for j in range(5): wbox(f'SubRailP{sd}_{j}', (0.05, 0.05, 1.0), SUB + V((sd * 1.0, -2.0 + j, 0.5)), M_GREEN, C_STREET)
    post = wbox(f'SubPost{sd}', (0.12, 0.12, 2.3), SUB + V((sd * 1.0, -2.1, 1.15)), M_GREEN, C_STREET)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=0.2)
    g = mesh_obj(f'SubGlobe{sd}', bm, M_GLOBE, C_STREET); g.location = SUB + V((sd * 1.0, -2.1, 2.45))
    for f in g.data.polygons: f.use_smooth = True
wbox('SubBackWall', (2.1, 0.12, 1.0), SUB + V((0, 2.1, 0.5)), M_GREEN, C_STREET)
for i in range(10):
    wbox(f'SubStep{i}', (1.9, 0.4, 0.2), SUB + V((0, -1.8 + i * 0.4, -0.2 - i * 0.18)), M_CURB, C_STREET)
wbox('SubPit', (1.95, 4.1, 0.05), SUB + V((0, 0, -2.0)), mat_basic('SubDark', '#202428', 0.9), C_STREET)
sc['SUBWAY'] = list(SUB)
# awnings over shopfronts on the north side (colour accents, readable)
for k, (x, col) in enumerate(((-20, '#D8322C'), (-8, '#1F7FD0'), (2, '#2FA35A'), (20, '#E0A020'), (52, '#C0306A'))):
    a = wbox(f'Awning{k}', (5.0, 1.6, 0.12), (x, 11.2, 3.4), mat_basic(f'AwningM{k}', col, 0.6), C_STREET)
    a.rotation_euler = (math.radians(-14), 0, 0)
# the surveyor pole (planted in a curb sleeve at x=1.2): red/white 10 cm bands, 0-2 m
M_POLE = bpy.data.materials.new('SurveyPole'); M_POLE.use_nodes = True
Np = M_POLE.node_tree.nodes; Lp = M_POLE.node_tree.links; Pp = Np['Principled BSDF']
tcp = Np.new('ShaderNodeTexCoord'); sxp = Np.new('ShaderNodeSeparateXYZ'); Lp.new(tcp.outputs['Object'], sxp.inputs[0])
mp_ = Np.new('ShaderNodeMath'); mp_.operation = 'MULTIPLY'; mp_.inputs[1].default_value = 5.0; Lp.new(sxp.outputs['Z'], mp_.inputs[0])
fr_ = Np.new('ShaderNodeMath'); fr_.operation = 'FRACT'; Lp.new(mp_.outputs[0], fr_.inputs[0])
gt_ = Np.new('ShaderNodeMath'); gt_.operation = 'GREATER_THAN'; gt_.inputs[1].default_value = 0.5; Lp.new(fr_.outputs[0], gt_.inputs[0])
mxp = Np.new('ShaderNodeMix'); mxp.data_type = 'RGBA'; Lp.new(gt_.outputs[0], mxp.inputs['Factor'])
mxp.inputs[6].default_value = (*srgb('#F4F4F0'), 1); mxp.inputs[7].default_value = (*srgb('#E0201C'), 1)
Lp.new(mxp.outputs[2], Pp.inputs['Base Color']); Pp.inputs['Roughness'].default_value = 0.4
POLE = V((1.2, -7.45, SW_H))
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=0.04, radius2=0.04, depth=2.0)
bmesh.ops.translate(bm, vec=(0, 0, 1.0), verts=bm.verts)
pole = mesh_obj('SurveyPole', bm, M_POLE, C_STREET); pole.location = POLE
for f in pole.data.polygons: f.use_smooth = True
wbox('PoleSleeve', (0.14, 0.14, 0.12), POLE + V((0, 0, 0.06)), M_STEEL, C_STREET)
sc['POLE'] = list(POLE)
# painted depth gauge on the brick corner (x=15.3, front face), 0-8 m, ticks every 0.5 m (white board, red ticks)
GAUGE = V((15.6, FRONT + 0.06, 0.0))
wbox('GaugeBoard', (0.55, 0.04, 8.2), GAUGE + V((0, 0, 4.1)), mat_basic('GaugeWhite', '#F4F2EC', 0.5), C_STREET)
for i in range(17):
    z = i * 0.5; big = (i % 2 == 0)
    wbox(f'GaugeTick{i}', (0.42 if big else 0.22, 0.03, 0.05), GAUGE + V((-0.06 if big else -0.16, 0.025, z + 0.03)), mat_basic('GaugeRed', '#D0201C', 0.45), C_STREET)
logo_font = bpy.data.fonts.load(os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf'))
def text_obj(name, body, size, loc, rot, mat, c, align='CENTER', extrude=0.0):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.font = logo_font; cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'
    cu.extrude = extrude; o = bpy.data.objects.new(name, cu); c.objects.link(o); o.location = loc; o.rotation_euler = rot
    cu.materials.append(mat); return o
for i in range(1, 9):
    text_obj(f'GaugeNum{i}', f'{i} m', 0.16, GAUGE + V((0.12, 0.05, i * 1.0 + 0.02)), (math.radians(90), 0, 0), mat_basic('GaugeNumM', '#1A1A1A', 0.5), C_STREET)
sc['GAUGE'] = list(GAUGE)

# ================================================================== the 500 m wall (follows the outline 140 m out)
WALL_IN = poly_offset(OUT_M, 140); WALL_OUT = poly_offset(OUT_M, 152)
bm = bmesh.new()
n = len(WALL_IN)
vi = [bm.verts.new((p.x, p.y, 0)) for p in WALL_IN] + [bm.verts.new((p.x, p.y, 500)) for p in WALL_IN]
vo = [bm.verts.new((p.x, p.y, 0)) for p in WALL_OUT] + [bm.verts.new((p.x, p.y, 500)) for p in WALL_OUT]
for i in range(n):
    j = (i + 1) % n
    bm.faces.new((vi[i], vi[j], vi[n + j], vi[n + i]))              # inner face
    bm.faces.new((vo[j], vo[i], vo[n + i], vo[n + j]))              # outer face
    bm.faces.new((vi[n + i], vi[n + j], vo[n + j], vo[n + i]))      # top
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
WALL = mesh_obj('Wall', bm, None, C_WALL)
# wall material: concrete + an inner-face height scale (cyan lines every 50 m, thin white every 10 m)
M_WALL = bpy.data.materials.new('WallScale'); M_WALL.use_nodes = True
Nw = M_WALL.node_tree.nodes; Lw = M_WALL.node_tree.links; Pw = Nw['Principled BSDF']
src = M_WALLC.node_tree.nodes[M_WALLC['diff_node']]
cp = Nw.new('ShaderNodeTexImage'); cp.image = src.image; cp.projection = 'BOX'; cp.projection_blend = 0.3
tcw = Nw.new('ShaderNodeTexCoord'); mpw = Nw.new('ShaderNodeMapping'); mpw.inputs['Scale'].default_value = (0.03, 0.03, 0.03)
Lw.new(tcw.outputs['Object'], mpw.inputs['Vector']); Lw.new(mpw.outputs[0], cp.inputs['Vector'])
hsw = Nw.new('ShaderNodeHueSaturation'); hsw.inputs['Value'].default_value = 1.25; Lw.new(cp.outputs['Color'], hsw.inputs['Color'])
sz = Nw.new('ShaderNodeSeparateXYZ'); Lw.new(tcw.outputs['Object'], sz.inputs[0])
def band(period, width):
    a = Nw.new('ShaderNodeMath'); a.operation = 'PINGPONG'; a.inputs[1].default_value = period / 2; Lw.new(sz.outputs['Z'], a.inputs[0])
    b = Nw.new('ShaderNodeMath'); b.operation = 'LESS_THAN'; b.inputs[1].default_value = width; Lw.new(a.outputs[0], b.inputs[0]); return b.outputs[0]
b50 = band(50.0, 0.9); b10 = band(10.0, 0.25)
# only on the inner face (normal pointing toward the island centre ~ not testable cheaply) -> use the face attribute 'inner'
at_in = Nw.new('ShaderNodeAttribute'); at_in.attribute_name = 'inner'; at_in.attribute_type = 'GEOMETRY'
m50 = Nw.new('ShaderNodeMath'); m50.operation = 'MULTIPLY'; Lw.new(b50, m50.inputs[0]); Lw.new(at_in.outputs['Fac'], m50.inputs[1])
m10 = Nw.new('ShaderNodeMath'); m10.operation = 'MULTIPLY'; Lw.new(b10, m10.inputs[0]); Lw.new(at_in.outputs['Fac'], m10.inputs[1])
mxw = Nw.new('ShaderNodeMix'); mxw.data_type = 'RGBA'; Lw.new(m10.outputs[0], mxw.inputs['Factor']); Lw.new(hsw.outputs[0], mxw.inputs[6])
mxw.inputs[7].default_value = (1, 1, 1, 1)
mxw2 = Nw.new('ShaderNodeMix'); mxw2.data_type = 'RGBA'; Lw.new(m50.outputs[0], mxw2.inputs['Factor']); Lw.new(mxw.outputs[2], mxw2.inputs[6])
mxw2.inputs[7].default_value = (*srgb('#38E8F0'), 1)
Lw.new(mxw2.outputs[2], Pw.inputs['Base Color']); Pw.inputs['Roughness'].default_value = 0.6
Lw.new(mxw2.outputs[2], Pw.inputs['Emission Color']); Lw.new(m50.outputs[0], Pw.inputs['Emission Strength'])
WALL.data.materials.append(M_WALL)
inner = WALL.data.attributes.new('inner', 'FLOAT', 'FACE')
for i, f in enumerate(WALL.data.polygons): inner.data[i].value = 1.0 if i % 3 == 0 else 0.0
# numerals every 50 m on the inner face at 6 places around the wall (cyan, large)
M_CYAN_T = emit_mat('WallNumCyan', '#38E8F0', 4.0)
for seg in (4, 7, 10, 20, 23, 26):
    a_, b_ = WALL_IN[seg], WALL_IN[(seg + 1) % n]; mid = (a_ + b_) / 2; t_ = (b_ - a_).normalized(); nrm_ = V((-t_.y, t_.x, 0))
    if (E - mid).dot(nrm_) < 0: nrm_ = -nrm_
    yaw = math.atan2(nrm_.y, nrm_.x) - math.pi / 2
    for hgt in range(50, 501, 50):
        text_obj(f'WallNum{seg}_{hgt}', f'{hgt} m', 14.0, mid + nrm_ * 0.6 + V((0, 0, hgt - 8)), (math.radians(90), 0, yaw), M_CYAN_T, C_WALL)
# the hero walkway on the wall top (east wall, nearest the ESB, at y=E.y): parapets, logo sign plate, START button
def wall_point_at_y(yq, side):
    best = None
    for i in range(n):
        a_, b_ = WALL_IN[i], WALL_IN[(i + 1) % n]; a2, b2 = WALL_OUT[i], WALL_OUT[(i + 1) % n]
        if (a_.y - yq) * (b_.y - yq) <= 0 and abs(b_.y - a_.y) > 1e-6:
            t_ = (yq - a_.y) / (b_.y - a_.y); pin = a_.lerp(b_, t_); pout = a2.lerp(b2, t_)
            if (side > 0 and pin.x > E.x) or (side < 0 and pin.x < E.x): best = (pin, pout)
    return best
pin, pout = wall_point_at_y(E.y, 1)
WT = (pin + pout) / 2; WT.z = 500.0
sc['WALLTOP'] = list(WT); sc['WALL_IN_X'] = pin.x
M_PAR = pbr('WalkParapet', f'{PH}/concrete_wall_008', scale=0.5, coord='Object', bump=0.3, bright=1.2)
for sd, px in ((-1, pin.x + 0.4), (1, pout.x - 0.4)):
    wbox(f'WalkParapet{sd}', (0.4, 60.0, 1.05), (px, WT.y, 500 + 0.52), M_PAR, C_WALL, bev=0.03)
wbox('WalkDeck', (pout.x - pin.x, 60.0, 0.1), (WT.x, WT.y, 500.04), M_DECK, C_WALL)
for i in range(7):     # walkway lamp posts (detail)
    wbox(f'WalkLamp{i}', (0.1, 0.1, 2.6), (pout.x - 0.8, WT.y - 27 + i * 9, 501.3), M_STEEL, C_WALL)
# logo sign plate on the parapet's inner face, facing west (toward the city / the camera approach)
img_logo = bpy.data.images.load(os.path.join(HERE, '..', '..', 'assets', 'brand', 'DaKrasFilms_logo_dark.png'))
M_LOGO = bpy.data.materials.new('LogoPlate'); M_LOGO.use_nodes = True
Nl = M_LOGO.node_tree.nodes; Ll = M_LOGO.node_tree.links; Pl = Nl['Principled BSDF']
ti = Nl.new('ShaderNodeTexImage'); ti.image = img_logo; ti.extension = 'CLIP'
mxl = Nl.new('ShaderNodeMix'); mxl.data_type = 'RGBA'; Ll.new(ti.outputs['Alpha'], mxl.inputs['Factor'])
mxl.inputs[6].default_value = (*srgb('#FFD54A'), 1); Ll.new(ti.outputs['Color'], mxl.inputs[7])
Ll.new(mxl.outputs[2], Pl.inputs['Base Color']); Pl.inputs['Roughness'].default_value = 0.4
asp = img_logo.size[0] / max(1, img_logo.size[1])
LOGO_W = 3.4
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
uv = bm.loops.layers.uv.new()
for f in bm.faces:
    for lp in f.loops: lp[uv].uv = (lp.vert.co.x + 0.5, lp.vert.co.y + 0.5)
bmesh.ops.scale(bm, vec=(LOGO_W * 1.12, LOGO_W * 1.12 / asp + 0.25, 1), verts=bm.verts)
logo = mesh_obj('LogoPlate', bm, M_LOGO, C_WALL)
LG = V((pin.x + 5.0, WT.y + 3.2, 0)); logo.location = (LG.x - 0.06, LG.y, 500.0 + 1.6); logo.rotation_euler = (math.radians(90), 0, math.radians(-90))
wbox('LogoBacker', (0.08, LOGO_W * 1.2, LOGO_W * 1.2 / asp + 0.35), (LG.x, LG.y, 501.6), M_STEEL, C_WALL)
for sd in (-1, 1): wbox(f'LogoLeg{sd}', (0.08, 0.08, 1.4), (LG.x, LG.y + sd * 1.5, 500.7), M_STEEL, C_WALL)
# START button pedestal (waist high), next to where he stands
SB = V((pin.x + 1.0, WT.y + 1.35, 500.0))
wbox('StartPedestal', (0.5, 0.5, 0.95), SB + V((0, 0, 0.475)), mat_basic('PedestalYellow', '#F2C200', 0.45), C_WALL, bev=0.03)
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.17, radius2=0.15, depth=0.08)
btn = mesh_obj('StartButton', bm, mat_basic('StartGreen', '#1ED760', 0.3, emit=0.0), C_WALL); btn.location = SB + V((0, 0, 0.99))
for f in btn.data.polygons: f.use_smooth = True
text_obj('StartLabel', 'START', 0.09, SB + V((-0.252, 0, 0.75)), (math.radians(90), 0, math.radians(-90)), mat_basic('StartLabelM', '#1A1A1A', 0.5), C_WALL)
sc['START'] = list(SB)

# ================================================================== the yellow sea: one closed solid inside the wall, top = level
SEA_PTS = poly_offset(OUT_M, 139.5)
bm = bmesh.new(); vs = [bm.verts.new((p.x, p.y, 0.0)) for p in SEA_PTS]; f = bm.faces.new(vs)
r = bmesh.ops.extrude_face_region(bm, geom=[f]); nv = [e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]
bmesh.ops.translate(bm, vec=(0, 0, -1.0), verts=nv)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
SEA = mesh_obj('Sea', bm, None, C_SEA)      # top at z 0, bottom at z -1 (object loc z = level, scale z = level + 2.2)
M_SEA = bpy.data.materials.new('YellowSea'); M_SEA.use_nodes = True
Ns = M_SEA.node_tree.nodes; Ls = M_SEA.node_tree.links; Ps = Ns['Principled BSDF']
Ps.inputs['Base Color'].default_value = (*srgb('#EBAA22'), 1); Ps.inputs['Roughness'].default_value = 0.08
Ps.inputs['IOR'].default_value = 1.33; Ps.inputs['Transmission Weight'].default_value = 0.25
Ps.inputs['Subsurface Weight'].default_value = 0.0
Ps.inputs['Coat Weight'].default_value = 0.0; Ps.inputs['Specular IOR Level'].default_value = 0.12
# gentle animated swell (bump only; W driven by the scene frame through a keyed value on the material)
tcs = Ns.new('ShaderNodeTexCoord'); nz = Ns.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'
nz.inputs['Scale'].default_value = 0.12; nz.inputs['Detail'].default_value = 2.0; Ls.new(tcs.outputs['Object'], nz.inputs['Vector'])
nz.name = 'Swell'
nz2 = Ns.new('ShaderNodeTexNoise'); nz2.noise_dimensions = '4D'; nz2.inputs['Scale'].default_value = 2.2; nz2.inputs['Detail'].default_value = 2.0
Ls.new(tcs.outputs['Object'], nz2.inputs['Vector']); nz2.name = 'Ripple'
ad = Ns.new('ShaderNodeMath'); ad.operation = 'ADD'; Ls.new(nz.outputs['Fac'], ad.inputs[0])
m2 = Ns.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = 0.2; Ls.new(nz2.outputs['Fac'], m2.inputs[0]); Ls.new(m2.outputs[0], ad.inputs[1])
bp = Ns.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.06; bp.inputs['Distance'].default_value = 0.05
Ls.new(ad.outputs[0], bp.inputs['Height']); Ls.new(bp.outputs['Normal'], Ps.inputs['Normal'])
for nn, sp in ((nz, 0.25), (nz2, 0.6)):
    for f_, wv in ((1, 0.0), (6000, sp * 100)):
        nn.inputs['W'].default_value = wv; nn.inputs['W'].keyframe_insert('default_value', frame=f_)
va = Ns.new('ShaderNodeVolumeAbsorption'); va.inputs['Color'].default_value = (*srgb('#F7D77E'), 1); va.inputs['Density'].default_value = 0.12
Ls.new(va.outputs[0], Ns['Material Output'].inputs['Volume'])
set_interp(M_SEA.node_tree, 'LINEAR')
SEA.data.materials.append(M_SEA)
SEA.visible_shadow = True

# ================================================================== the rowboat (Zodiac, Sketchfab CC-BY) recoloured white with a teal stripe
br, bms = import_glb(f'{GLB}/zodiac.glb', C_LIB, 'Boat', target_size=4.2, axis='y', ground=False)
for o in bms:
    for sl in o.material_slots:
        m = sl.material
        if not (m and m.use_nodes and 'Principled BSDF' in m.node_tree.nodes): continue
        p = m.node_tree.nodes['Principled BSDF']; bc = p.inputs['Base Color']
        c0 = bc.default_value if not bc.links else (0.5, 0.5, 0.5, 1)
        if c0[0] > 0.25 and c0[1] < 0.2:    # red tubes -> white
            p.inputs['Base Color'].default_value = (*srgb('#F4F4F2'), 1)
            for l in list(bc.links): m.node_tree.links.remove(l)
        p.inputs['Roughness'].default_value = max(0.35, p.inputs['Roughness'].default_value)
sc['BOAT'] = br.name
for o in C_LIB.all_objects: o.hide_render = False

bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=False)
print('SET_SAVED', OUT)
