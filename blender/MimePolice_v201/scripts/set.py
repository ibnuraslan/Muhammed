"""MimePolice v201 stage 1: the set.  blender -b --factory-startup --python set.py -- ASSETS_DIR OUT.blend
A colourful Latin-American colonial intersection: main street along X (traffic +X in the y<0 lane), cross street at x 10..18,
zebra (6 separate bars, they become the chart) at x -1.5..1.5, city hall with a balcony on the north side, shops with
striped awnings, wrought-iron balconies, bunting, lamps, plants, cafe tables, a fruit stall, background roof grid with domes.
Free assets: Poly Haven (CC0) textures/models, Sketchfab CC-BY (traffic light, balcony, stall, cars: see CREDITS.md)."""
import bpy, bmesh, sys, os, math, random, glob
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from hlib import *

A = sys.argv[sys.argv.index('--') + 1:]
AS, OUT = os.path.abspath(A[0]), os.path.abspath(A[1])
PH = os.path.join(AS, 'ph'); GLB = os.path.join(AS, 'glb')
rnd = random.Random(31)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene
C_SET = coll('SET'); C_LIB = coll('LIB'); C_BG = coll('BG'); C_CARS = coll('CARS'); C_PROPS = coll('PROPS')
OB = bpy.data.objects

def box(name, size, loc, mat, c=C_SET, bev=0.02, rot=0.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if mat: me.materials.append(mat)
    o = OB.new(name, me); c.objects.link(o); o.location = loc; o.rotation_euler = (0, 0, rot)
    if bev: bevel_all(o, bev, 2)
    return o

def uv_box(o, scale=1.0):
    """cube-project UVs in world-ish metres so plaster/paving textures keep their scale."""
    me = o.data
    if not me.uv_layers: me.uv_layers.new()
    uv = me.uv_layers.active.data; S = o.scale
    for p in me.polygons:
        n = p.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            w = Vector((v.x * S.x, v.y * S.y, v.z * S.z))
            uv[li].uv = ((w.y, w.z) if ax == 0 else (w.x, w.z) if ax == 1 else (w.x, w.y))
            uv[li].uv = (uv[li].uv[0] * scale, uv[li].uv[1] * scale)

def ph_model(aid, name, join=True):
    """append every mesh object of a Poly Haven model .blend into LIB (joined), origin bottom centre."""
    fs = glob.glob(os.path.join(PH, aid, '*.blend'))
    with bpy.data.libraries.load(fs[0], link=False) as (src, dst):
        dst.objects = src.objects
    obs = [o for o in dst.objects if o is not None]
    ms = []
    for o in obs:
        C_LIB.objects.link(o)
        if o.type == 'MESH': ms.append(o)
    bpy.context.view_layer.update()
    for o in obs:
        if o.type != 'MESH': bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.object.select_all(action='DESELECT')
    for o in ms:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if join and len(ms) > 1: bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active; ob.name = name
    vs = [v.co for v in ob.data.vertices]
    c = Vector(((min(v.x for v in vs) + max(v.x for v in vs)) / 2, (min(v.y for v in vs) + max(v.y for v in vs)) / 2, min(v.z for v in vs)))
    ob.data.transform(Matrix.Translation(-c)); ob.location = (0, 0, 0)
    return ob

def glb_model(fname, name, size, axis='max', fwd=None):
    """import a Sketchfab GLB, join into one mesh in LIB, scale its max (or given axis) dimension to `size`."""
    root, ms = import_glb(os.path.join(GLB, fname), C_LIB, name + '_imp', target_size=size, axis=axis)
    ob = bake_root(root, C_LIB, name)
    vs = [v.co for v in ob.data.vertices]
    mn = Vector([min(v[i] for v in vs) for i in range(3)]); mx = Vector([max(v[i] for v in vs) for i in range(3)])
    ob.data.transform(Matrix.Translation(-Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z)))); ob.location = (0, 0, 0)
    return ob

def inst(src, name, loc, rot=0.0, s=1.0, c=C_SET):
    o = OB.new(name, src.data); c.objects.link(o); o.location = loc; o.rotation_euler = (0, 0, rot); o.scale = (s, s, s)
    return o

# ================================================================= materials
def tinted_plaster(name, hexc, folder='white_stucco', scale=0.6, fac=0.88):
    m = pbr(name, f'{PH}/{folder}', scale=scale, tint=hexc, tint_fac=fac, rough_mul=1.0, bump=0.6)
    return m
PALETTE = ['#D2643F', '#2E9C9A', '#E9B935', '#2F62B5', '#E58FA8', '#8CBF4C', '#EE8B32', '#F1E4C8', '#3BB3C6', '#C9463D']
M_FAC = [tinted_plaster(f'Facade{i}', h) for i, h in enumerate(PALETTE)]
M_TRIM = tinted_plaster('Trim', '#F7F2E6', fac=0.5, scale=1.2)
M_CITY = tinted_plaster('CityHall', '#F3E2B8', fac=0.7)
M_ASPH = pbr('Asphalt', f'{PH}/clean_asphalt', scale=0.25, coord='UV')
M_PAVE = pbr('Paving', f'{PH}/patterned_paving', scale=0.5, tint='#E8D9C0', tint_fac=0.3)
M_COBB = pbr('Cobble', f'{PH}/cobblestone_floor_04', scale=0.4)
M_KERB = mat_basic('Kerb', '#C9C4B8', 0.6)
M_ROOF = pbr('RoofTiles', f'{PH}/clay_roof_tiles_02', scale=0.5)
M_PAINT = mat_basic('RoadPaint', '#F4F4EE', 0.45)
M_YEL = mat_basic('RoadYellow', '#F2C230', 0.45)
M_IRON = mat_basic('Iron', '#1E2226', 0.45, metal=0.6)
M_WOOD = mat_basic('DoorWood', '#6B3A22', 0.5)
M_GLASS = mat_basic('ShopGlass', '#7FB8C8', 0.06, metal=0.0); M_GLASS.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = 1.0

# ================================================================= ground
road = box('Road', (160, 8.0, 0.1), (0, 0, -0.05), M_ASPH, bev=0); uv_box(road)
cross = box('CrossRoad', (8.0, 120, 0.1), (14, 0, -0.049), M_ASPH, bev=0); uv_box(cross)
for side in (1, -1):
    for x0, x1 in ((-80, 10), (18, 80)):
        w = x1 - x0; cx = (x0 + x1) / 2
        sw = box(f'Sidewalk_{side}_{x0}', (w, 3.5, 0.15), (cx, side * 5.75, 0.075), M_PAVE, bev=0.01); uv_box(sw)
        kb = box(f'Kerb_{side}_{x0}', (w, 0.22, 0.16), (cx, side * 4.11, 0.08), M_KERB, bev=0.02)
    # cross-street sidewalks
    for y0, y1 in ((4.0, 60.0),):
        sw = box(f'XSidewalkW_{side}', (3.0, y1 - y0, 0.15), (8.5, side * (y0 + y1) / 2, 0.075), M_PAVE, bev=0.01); uv_box(sw)
        sw = box(f'XSidewalkE_{side}', (3.0, y1 - y0, 0.15), (19.5, side * (y0 + y1) / 2, 0.075), M_PAVE, bev=0.01); uv_box(sw)
# zebra: 6 bars along X, spaced across the street (separate objects: they rise into the chart in S13)
ZEBRA = []
for i in range(6):
    y = -3.15 + i * 1.26
    z = box(f'Zebra{i}', (3.0, 0.62, 0.012), (0, y, 0.006), M_PAINT, bev=0.004); ZEBRA.append(z)
# stop lines + dashed centre line
box('StopLineS', (0.35, 3.8, 0.01), (-2.4, -2.0, 0.005), M_PAINT, bev=0)
box('StopLineN', (0.35, 3.8, 0.01), (2.4, 2.0, 0.005), M_PAINT, bev=0)
for k in range(-26, 27):
    x = k * 3.0
    if -2.6 < x < 2.6 or 9 < x < 19: continue
    box(f'CL{k}', (1.6, 0.14, 0.01), (x, 0, 0.005), M_YEL, bev=0)

# ================================================================= Poly Haven / Sketchfab library
L_LAMP = ph_model('street_lamp_02', 'Lib_Lamp')
L_POT1 = ph_model('potted_plant_02', 'Lib_Pot1')
L_POT2 = ph_model('potted_plant_04', 'Lib_Pot2')
L_CLAY = ph_model('planter_pot_clay', 'Lib_ClayPot')
L_BIN = ph_model('metal_trash_can', 'Lib_Bin')
L_HYD = ph_model('fire_hydrant', 'Lib_Hydrant')
L_SEAT = ph_model('modular_street_seating', 'Lib_Seat')
L_CAFE = ph_model('outdoor_table_chair_set_01', 'Lib_Cafe')
L_CRATE = ph_model('wooden_crate_01', 'Lib_Crate')
L_PCRATE = ph_model('plastic_crate_01', 'Lib_PCrate')
L_CHAIR = ph_model('plastic_monobloc_chair_01', 'Lib_Chair')
L_TL = glb_model('trafficlight.glb', 'Lib_TrafficLight', 6.2, axis='z')
L_BAL = glb_model('balcony.glb', 'Lib_Balcony', 1.9, axis='x')
L_STALL = glb_model('stall.glb', 'Lib_Stall', 2.6, axis='z')
L_PLANT = glb_model('plant1.glb', 'Lib_Flower', 0.7, axis='z')
for o in (L_BAL,):
    vs = [v.co for v in o.data.vertices]
    print('LIBDIM', o.name, [round(max(v[i] for v in vs) - min(v[i] for v in vs), 2) for i in range(3)])

def dims(o):
    vs = [v.co for v in o.data.vertices]
    return Vector([max(v[i] for v in vs) - min(v[i] for v in vs) for i in range(3)])

def _addbox(bm, size, loc, mi):
    r = bmesh.ops.create_cube(bm, size=1)
    for v in r['verts']:
        v.co = Vector((v.co.x * size[0] + loc[0], v.co.y * size[1] + loc[1], v.co.z * size[2] + loc[2]))
    for f in {f for v in r['verts'] for f in v.link_faces}: f.material_index = mi
def louvre_mat(name, hexc):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    P.inputs['Base Color'].default_value = (*srgb(hexc), 1); P.inputs['Roughness'].default_value = 0.45; P.inputs['Coat Weight'].default_value = 0.3
    tc = N.new('ShaderNodeTexCoord'); wv = N.new('ShaderNodeTexWave'); wv.bands_direction = 'Z'; wv.wave_profile = 'SAW'; wv.inputs['Scale'].default_value = 14
    L.new(tc.outputs['Object'], wv.inputs['Vector']); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.9
    L.new(wv.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], P.inputs['Normal'])
    # slats: darker gaps
    mr = N.new('ShaderNodeMapRange'); L.new(wv.outputs['Fac'], mr.inputs['Value']); mr.inputs['To Min'].default_value = 0.55; mr.inputs['To Max'].default_value = 1.0
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    mx.inputs[6].default_value = (*srgb(hexc), 1); L.new(mr.outputs['Result'], mx.inputs[7]); L.new(mx.outputs[2], P.inputs['Base Color'])
    return m
M_WFRAME = mat_basic('WinFrame', '#F5F0E4', 0.4, coat=0.2)
M_WGLASS = mat_basic('WinGlass', '#3E6E86', 0.04, coat=1.0)
M_WIN_IN = mat_basic('WinInterior', '#4A3428', 0.8)
def window_lib(name, shutter_hex):
    """colonial window, facing -Y, origin bottom centre: deep frame, 6-pane glass, sill, two open louvred shutters."""
    bm = bmesh.new(); W_, H_ = 1.05, 1.65
    _addbox(bm, (W_ + 0.18, 0.06, 0.10), (0, -0.03, -0.05 + 0.0), 0)           # sill
    _addbox(bm, (W_ + 0.24, 0.10, 0.12), (0, -0.05, H_ + 0.06), 0)            # lintel
    for sx in (-1, 1): _addbox(bm, (0.10, 0.10, H_), (sx * (W_ / 2 + 0.05), -0.05, H_ / 2), 0)
    _addbox(bm, (W_, 0.02, H_), (0, 0.06, H_ / 2), 2)                          # dark room behind
    _addbox(bm, (W_, 0.01, H_), (0, 0.0, H_ / 2), 1)                           # glass
    _addbox(bm, (0.04, 0.03, H_), (0, -0.01, H_ / 2), 0)                       # mullions
    for z in (H_ / 3, 2 * H_ / 3): _addbox(bm, (W_, 0.03, 0.035), (0, -0.01, z), 0)
    for sx in (-1, 1):                                                         # shutters opened flat against the wall
        _addbox(bm, (W_ / 2, 0.035, H_ + 0.02), (sx * (W_ / 2 + 0.10 + W_ / 4), -0.04, H_ / 2), 3)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in (M_WFRAME, M_WGLASS, M_WIN_IN, louvre_mat(name + '_Shutter', shutter_hex)): me.materials.append(m)
    o = OB.new(name, me); C_LIB.objects.link(o); bevel_all(o, 0.008, 1); return o
def shopfront_mat(name, seed):
    """interior seen through the glass: warm-lit shelves with colourful goods (procedural)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Location'].default_value = (seed * 3.1, 0, 0)
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 9.0; L.new(mp.outputs[0], vo.inputs['Vector'])
    hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 1.6; hs.inputs['Value'].default_value = 1.1
    L.new(vo.outputs['Color'], hs.inputs['Color'])
    wv = N.new('ShaderNodeTexWave'); wv.bands_direction = 'Z'; wv.wave_profile = 'SAW'; wv.inputs['Scale'].default_value = 2.2
    L.new(tc.outputs['Object'], wv.inputs['Vector'])
    st = N.new('ShaderNodeMath'); st.operation = 'GREATER_THAN'; st.inputs[1].default_value = 0.85; L.new(wv.outputs['Fac'], st.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(st.outputs[0], mx.inputs['Factor']); L.new(hs.outputs['Color'], mx.inputs[6])
    mx.inputs[7].default_value = (*srgb('#8A5A36'), 1)
    L.new(mx.outputs[2], P.inputs['Base Color']); L.new(mx.outputs[2], P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value = 0.35
    P.inputs['Roughness'].default_value = 0.6
    return m
M_SHOPFRAME = [mat_basic('ShopFrameG', '#235E46', 0.4, coat=0.4), mat_basic('ShopFrameR', '#7A2420', 0.4, coat=0.4),
               mat_basic('ShopFrameB', '#1F3E6E', 0.4, coat=0.4), mat_basic('ShopFrameW', '#5A3A24', 0.4, coat=0.4)]
def shop_lib(name, k):
    bm = bmesh.new(); W_, H_ = 2.5, 2.55
    _addbox(bm, (W_ + 0.16, 0.12, 0.14), (0, -0.06, H_ + 0.07), 0)
    for sx in (-1, 1): _addbox(bm, (0.12, 0.12, H_), (sx * (W_ / 2 + 0.02), -0.06, H_ / 2), 0)
    _addbox(bm, (W_, 0.12, 0.45), (0, -0.06, 0.225), 0)                         # stall riser
    _addbox(bm, (0.10, 0.10, H_ - 0.45), (W_ * 0.12, -0.05, 0.45 + (H_ - 0.45) / 2), 0)   # door post
    _addbox(bm, (W_, 0.01, H_ - 0.45), (0, -0.01, 0.45 + (H_ - 0.45) / 2), 1)   # glass
    _addbox(bm, (W_, 0.02, H_ - 0.45), (0, 0.45, 0.45 + (H_ - 0.45) / 2), 2)   # interior shelves
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in (M_SHOPFRAME[k % 4], M_WGLASS, shopfront_mat(name + '_In', k)): me.materials.append(m)
    gl = me.materials[1]
    o = OB.new(name, me); C_LIB.objects.link(o); bevel_all(o, 0.01, 1); return o
M_WGLASS.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.25
L_WINS = [window_lib(f'Lib_Window{i}', h) for i, h in enumerate(['#2F7D4F', '#2B5FA8', '#7B4A2A', '#1E8F94', '#C0392B'])]
L_SHOPS = [shop_lib(f'Lib_Shop{i}', i) for i in range(4)]
L_WIN, L_DOOR = L_WINS[0], L_SHOPS[0]
DW, DD = dims(L_WIN), dims(L_DOOR)
WIN_FACING_Y = True

# ================================================================= awnings (cloth-shaped, scalloped, striped)
def awning_mat(name, c1, c2):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'; wv.wave_profile = 'SAW'
    wv.inputs['Scale'].default_value = 3.2; L.new(tc.outputs['UV'], wv.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'CONSTANT'
    cr.color_ramp.elements[0].color = (*srgb(c1), 1); cr.color_ramp.elements[1].position = 0.5; cr.color_ramp.elements[1].color = (*srgb(c2), 1)
    L.new(wv.outputs['Fac'], cr.inputs['Fac']); L.new(cr.outputs['Color'], P.inputs['Base Color'])
    P.inputs['Roughness'].default_value = 0.7; P.inputs['Sheen Weight'].default_value = 0.4
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 400; bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.15
    L.new(nz.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], P.inputs['Normal'])
    return m
M_AWN = [awning_mat('AwnRed', '#D7322E', '#F6F1E6'), awning_mat('AwnTeal', '#1E9E9A', '#F6F1E6'),
         awning_mat('AwnYellow', '#F0B323', '#F6F1E6'), awning_mat('AwnBlue', '#2B5BB0', '#F6F1E6'), awning_mat('AwnGreen', '#3E9A48', '#F6F1E6')]

def awning(name, width, depth=1.1, drop=0.55, mat=None, c=C_SET):
    """a sloped canvas with a gentle sag and a scalloped valance; local: wall at y=0, sticks out to -y, top at z=0."""
    nx, ny = 24, 6
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    grid = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            x = (i / nx - 0.5) * width; t = j / ny
            y = -depth * t; z = -drop * t - 0.06 * math.sin(math.pi * t) * (1 - abs(2 * i / nx - 1) * 0.3)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    # valance (vertical skirt with scallops)
    vr = []
    for i in range(nx + 1):
        x = (i / nx - 0.5) * width; sc_ = 0.06 * abs(math.sin(math.pi * i / 2))
        vr.append(bm.verts.new((x, -depth, -drop - 0.22 + sc_)))
    rows = grid + [vr]
    for j in range(len(rows) - 1):
        for i in range(nx):
            f = bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
            for k, l in enumerate(f.loops):
                ii = i + (1 if k in (1, 2) else 0)
                l[uvl].uv = (ii / nx * width / 1.0, (j + (1 if k >= 2 else 0)) / len(rows))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat)
    o = OB.new(name, me); c.objects.link(o)
    sol = o.modifiers.new('Sol', 'SOLIDIFY'); sol.thickness = 0.012
    return o

# ================================================================= text signs
FONT = None
fp = os.path.join(os.path.dirname(HERE), '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
fp = os.path.abspath(fp)
if os.path.exists(fp): FONT = bpy.data.fonts.load(fp)
def text_obj(name, body, size, mat, c=C_SET, extrude=0.01):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.extrude = extrude; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    if FONT: cu.font = FONT
    o = OB.new(name, cu); c.objects.link(o); cu.materials.append(mat); return o
M_SIGNTXT = [mat_basic('SignTxtW', '#FFF8E8', 0.4), mat_basic('SignTxtD', '#2A1E18', 0.4), mat_basic('SignTxtR', '#C0302A', 0.4)]
M_SIGNBD = [mat_basic('SignBd1', '#1F4E8C', 0.45, coat=0.4), mat_basic('SignBd2', '#F3E7CE', 0.45, coat=0.4),
            mat_basic('SignBd3', '#B8322B', 0.45, coat=0.4), mat_basic('SignBd4', '#2E8B57', 0.45, coat=0.4)]
SHOPS = ['PANADERÍA', 'FARMACIA', 'CAFÉ', 'FERRETERÍA', 'FRUTAS', 'LAVANDERÍA', 'ZAPATERÍA', 'PAPELERÍA', 'TIENDA', 'LIBRERÍA', 'HELADOS', 'BARBERÍA']

# ================================================================= building row
BUILD = []
def building(x0, w, side, h, mat, shop=True, idx=0):
    """facade front plane at y = side*7.5 ; body extends away from the street."""
    yf = side * 7.5; d = 9.0
    body = box(f'Bld_{side}_{idx}', (w, d, h), (x0 + w / 2, yf + side * d / 2, h / 2), mat, bev=0.03); uv_box(body, 0.5)
    BUILD.append(body)
    face = -side   # facade normal direction in y
    # base plinth band + cornice + parapet roof tiles
    box(f'Plinth_{side}_{idx}', (w + 0.02, 0.10, 0.55), (x0 + w / 2, yf + face * 0.05, 0.275), M_TRIM, bev=0.015)
    box(f'Cornice_{side}_{idx}', (w + 0.10, 0.32, 0.22), (x0 + w / 2, yf + face * 0.14, h - 0.05), M_TRIM, bev=0.03)
    box(f'Band_{side}_{idx}', (w + 0.04, 0.16, 0.14), (x0 + w / 2, yf + face * 0.08, 3.6), M_TRIM, bev=0.02)
    rt = box(f'RoofEdge_{side}_{idx}', (w + 0.1, 0.9, 0.35), (x0 + w / 2, yf + side * 0.35, h + 0.17), M_ROOF, bev=0.02); uv_box(rt, 0.7)
    rt.rotation_euler = (math.radians(-18 * side), 0, 0)
    # windows on the upper floor(s), doors / shop fronts on the ground floor
    n = max(1, int(w // 2.6))
    floors = [4.9] + ([7.9] if h > 9.0 else [])
    rotw = 0 if side > 0 else math.pi
    for k in range(n):
        x = x0 + (k + 0.5) * w / n
        for fz in floors:
            win = inst(L_WINS[(idx * 3 + k) % len(L_WINS)], f'Win_{side}_{idx}_{k}_{fz}', (x, yf, fz - 0.82), rotw, 1.0)
            if fz == 4.9 and (k + idx) % 2 == 0:
                bal = inst(L_BAL, f'Balc_{side}_{idx}_{k}', (x, yf + face * 0.55, fz - 0.82 - 0.05), 0 if side > 0 else math.pi, 0.75)
                slab = box(f'BalcSlab_{side}_{idx}_{k}', (1.95, 0.9, 0.12), (x, yf + face * 0.45, fz - 0.82 - 0.10), M_TRIM, bev=0.02)
                pot = inst(L_FLOWER if False else L_CLAY, f'BalcPot_{side}_{idx}_{k}', (x - 0.55, yf + face * 0.45, fz - 0.82 - 0.04), 0, 0.55)
        # ground floor
        if shop:
            dr = inst(L_SHOPS[(idx + k) % len(L_SHOPS)], f'Door_{side}_{idx}_{k}', (x, yf, 0.15), rotw, min(1.0, (w / n - 0.3) / 2.7))
    if shop:
        aw = awning(f'Awning_{side}_{idx}', w * 0.86, mat=M_AWN[idx % len(M_AWN)])
        aw.location = (x0 + w / 2, yf + face * 0.06, 3.25); aw.rotation_euler = (0, 0, 0 if side > 0 else math.pi)
        bd = box(f'SignBoard_{side}_{idx}', (min(w * 0.6, 3.6), 0.06, 0.55), (x0 + w / 2, yf + face * 0.06, 3.95), M_SIGNBD[idx % 4], bev=0.015)
        tx = text_obj(f'SignTxt_{side}_{idx}', SHOPS[idx % len(SHOPS)], 0.30, M_SIGNTXT[0 if idx % 4 != 1 else 1])
        tx.location = (x0 + w / 2, yf + face * 0.10, 3.95); tx.rotation_euler = (math.radians(90), 0, 0 if side > 0 else math.pi)
    return body

L_FLOWER = L_PLANT
# north side (y=+7.5): west block with the city hall, east block shops ; south side shops
def row(side, x0, x1, seed, skip=None):
    r = random.Random(seed); x = x0; idx = 0
    while x < x1 - 2.0:
        w = min(r.uniform(5.2, 7.6), x1 - x)
        if skip and skip[0] <= x + w / 2 <= skip[1]:
            x = skip[1]; continue
        h = r.choice([7.2, 7.6, 8.2, 10.4])
        building(x, w, side, h, M_FAC[r.randrange(len(M_FAC))], shop=True, idx=idx + seed)
        x += w; idx += 1
row(-1, -70, 10, 3); row(-1, 18, 70, 5)
row(1, -70, -14.5, 7); row(1, -3.5, 10, 9); row(1, 18, 70, 11)

# ---------------- city hall (north, x -14.5 .. -3.5): taller, cream, columns, central balcony for the mayor
CH = box('CityHall', (11.0, 12.0, 12.0), (-9.0, 7.5 + 6.0, 6.0), M_CITY, bev=0.04); uv_box(CH, 0.5)
box('CityHallPlinth', (11.1, 0.2, 1.0), (-9.0, 7.4, 0.5), M_TRIM, bev=0.02)
box('CityHallCornice', (11.4, 0.45, 0.4), (-9.0, 7.3, 11.6), M_TRIM, bev=0.04)
box('CityHallBand', (11.2, 0.25, 0.22), (-9.0, 7.35, 3.9), M_TRIM, bev=0.03)
# pediment
bm = bmesh.new()
v = [bm.verts.new(p) for p in ((-5.4, 0, 0), (5.4, 0, 0), (0, 0, 2.2), (-5.4, -0.4, 0), (5.4, -0.4, 0), (0, -0.4, 2.2))]
bm.faces.new((v[0], v[1], v[2])); bm.faces.new((v[5], v[4], v[3])); bm.faces.new((v[0], v[3], v[4], v[1])); bm.faces.new((v[1], v[4], v[5], v[2])); bm.faces.new((v[2], v[5], v[3], v[0]))
me = bpy.data.meshes.new('Pediment'); bm.to_mesh(me); bm.free(); me.materials.append(M_TRIM)
ped = OB.new('Pediment', me); C_SET.objects.link(ped); ped.location = (-9.0, 7.4, 11.8)
for i in range(6):   # columns
    x = -13.6 + i * 1.84
    cu = bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.22, depth=3.6, location=(x, 7.15, 1.8 + 0.2))
    col_ = bpy.context.active_object; col_.name = f'Column{i}'; col_.data.materials.append(M_TRIM); link_to(col_, C_SET)
    for p in col_.data.polygons: p.use_smooth = True
for k, x in enumerate((-12.6, -10.8, -7.2, -5.4)):
    for fz in (4.9, 8.2):
        inst(L_WINS[1], f'CHWin_{k}_{fz}', (x, 7.5, fz - 0.82), 0, 1.0)
M_FLAG = awning_mat('FlagMat', '#F1C42E', '#2E5DB4')
# municipal banners between the columns + wall lanterns (no plain wall in the mayor shots)
for i in range(5):
    x = -12.68 + i * 1.84
    b_ = awning(f'CHBanner{i}', 0.9, depth=2.3, drop=0.0, mat=M_FLAG if i % 2 == 0 else M_AWN[(i + 1) % len(M_AWN)])
    b_.location = (x, 7.38, 3.65); b_.rotation_euler = (math.radians(90), 0, math.pi)
for x in (-11.2, -6.8):
    inst(L_CLAY, f'CHPot{x}', (x, 6.3, BALC_Z + 0.0) if False else (x, 7.0, 0.15), 0, 1.3)
# coat of arms disc over the french window
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.55, depth=0.08, location=(-9.0, 7.42, 8.0), rotation=(math.radians(90), 0, 0))
_ca = bpy.context.active_object; _ca.name = 'CoatOfArms'; link_to(_ca, C_SET); _ca.data.materials.append(M_FLAG)
# grand door
box('CHDoor', (1.8, 0.12, 2.9), (-9.0, 7.47, 1.6), M_WOOD, bev=0.02)
box('CHDoorFrame', (2.3, 0.1, 3.3), (-9.0, 7.49, 1.65), M_TRIM, bev=0.02)
# the mayor's balcony: slab 4.25 m, iron rail (Sketchfab balcony asset scaled wider), french window behind
BALC_Z = 4.25
box('MayorBalcSlab', (3.4, 1.4, 0.18), (-9.0, 7.5 - 0.7, BALC_Z - 0.09), M_TRIM, bev=0.03)
box('MayorParapet', (3.4, 0.16, 0.92), (-9.0, 6.18, BALC_Z + 0.46), M_TRIM, bev=0.02)
box('MayorParapetCap', (3.55, 0.26, 0.08), (-9.0, 6.18, BALC_Z + 0.96), M_TRIM, bev=0.02)
for sx in (-1, 1): box(f'MayorParapetSide{sx}', (0.16, 1.2, 0.92), (-9.0 + sx * 1.62, 6.75, BALC_Z + 0.46), M_TRIM, bev=0.02)
box('MayorFrenchWin', (1.5, 0.06, 2.4), (-9.0, 7.47, BALC_Z + 1.2), M_GLASS, bev=0.01)
for _k, _x in enumerate((-11.6, -6.4)):
    _b = awning(f'CHBannerUp{_k}', 1.0, depth=3.2, drop=0.0, mat=M_FLAG if _k == 0 else M_AWN[3]); _b.location = (_x, 7.38, BALC_Z + 3.4); _b.rotation_euler = (math.radians(90), 0, math.pi)
for _sx in (-1, 1): box(f'MayorShutter{_sx}', (0.75, 0.05, 2.4), (-9.0 + _sx * 1.2, 7.44, BALC_Z + 1.2), M_WFRAME if False else louvre_mat(f'MayorShut{_sx}', '#2F7D4F'), bev=0.01)
box('MayorFrenchFrame', (1.8, 0.05, 2.7), (-9.0, 7.49, BALC_Z + 1.3), M_TRIM, bev=0.01)
# flag pole + flag
pole = box('FlagPole', (0.05, 0.05, 2.6), (-9.0, 7.0, 12.3 + 1.3), M_IRON, bev=0)
M_FLAG = awning_mat('FlagMat', '#F1C42E', '#2E5DB4')
fl = awning('Flag', 1.2, depth=0.8, drop=0.0, mat=M_FLAG); fl.location = (-8.4, 7.0, 13.4); fl.rotation_euler = (math.radians(90), 0, math.radians(90))
text_obj('CHSign', 'PALACIO MUNICIPAL', 0.42, M_SIGNTXT[1]).location = (-9.0, 7.2, 3.5)
OB['CHSign'].rotation_euler = (math.radians(90), 0, 0)

# ================================================================= street furniture
TL = inst(L_TL, 'TrafficLight', (-3.4, -4.45, 0.15), math.radians(180), 1.0)       # arm over the +X lane, facing incoming traffic
TL2 = inst(L_TL, 'TrafficLight2', (3.4, 4.45, 0.15), 0.0, 1.0)
for i, x in enumerate(range(-60, 61, 12)):
    if 8 < x < 20: continue
    for side in (1, -1):
        inst(L_LAMP, f'Lamp_{side}_{i}', (x + (3 if side > 0 else 0), side * 4.55, 0.15), 0 if side < 0 else math.pi, 1.0)
for i, x in enumerate([-24, -17, 5.5, 7.2, 24, 31, -30, 40]):
    inst(L_POT1 if i % 2 else L_POT2, f'Pot_N{i}', (x, 7.05, 0.15), 0, 1.0)
    inst(L_POT2 if i % 2 else L_POT1, f'Pot_S{i}', (x + 1.3, -7.05, 0.15), 0, 1.0)
for i, x in enumerate([-21.5, -6.5, 4.6, 26.5]):
    inst(L_CLAY, f'Clay_N{i}', (x, 6.9, 0.15), 0, 1.0); inst(L_FLOWER, f'Flower_N{i}', (x, 6.9, 0.55), 0, 0.9)
inst(L_BIN, 'Bin1', (-5.2, -4.7, 0.15)); inst(L_BIN, 'Bin2', (6.4, 4.7, 0.15)); inst(L_HYD, 'Hydrant', (-6.0, 4.6, 0.15))
inst(L_SEAT, 'Seat1', (-18.0, -6.4, 0.15), 0); inst(L_SEAT, 'Seat2', (22.0, 6.4, 0.15), math.pi)
for i, x in enumerate([-30.0, -27.0, 23.5, 27.0]):
    inst(L_CAFE, f'Cafe{i}', (x, 6.2, 0.15), rnd.uniform(0, 3))
STALL = inst(L_STALL, 'FruitStall', (7.0, 6.1, 0.15), math.pi)
for i in range(3):
    inst(L_PCRATE, f'StallCrate{i}', (5.6 + i * 0.55, 6.6, 0.15), rnd.uniform(-0.2, 0.2))
# bollards along the kerb near the zebra
M_BOL = mat_basic('Bollard', '#2B2F33', 0.4, metal=0.3)
for side in (1, -1):
    for x in (-3.0, -2.2, 2.2, 3.0):
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.07, depth=0.85, location=(x, side * 4.45, 0.15 + 0.425))
        b_ = bpy.context.active_object; b_.name = f'Bollard_{side}_{x}'; b_.data.materials.append(M_BOL); link_to(b_, C_SET)
        bevel_all(b_, 0.01, 2)

# ---------------- bunting across the street (catenary strings of triangular flags)
M_BUNT = [mat_basic(f'Bunt{i}', h, 0.6) for i, h in enumerate(['#E8352F', '#F6C320', '#2C8FD6', '#33A852', '#F07A2A', '#E85A9B', '#FFFFFF'])]
M_STR = mat_basic('String', '#2A2A2A', 0.6)
def bunting(x, z_top=7.6, sag=1.1, n=26, yr=(-7.4, 7.4), skew=0.0):
    pts = []
    for i in range(n + 1):
        t = i / n; y = yr[0] + (yr[1] - yr[0]) * t; z = z_top - sag * 4 * t * (1 - t); pts.append(Vector((x + skew * (t - 0.5), y, z)))
    cu = bpy.data.curves.new(f'BuntStr{x}', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.006
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    so = OB.new(f'BuntStr{x}', cu); C_SET.objects.link(so); cu.materials.append(M_STR)
    for i in range(n):
        a, b = pts[i], pts[i + 1]; m = (a + b) / 2
        bm = bmesh.new(); v1 = bm.verts.new(a - m + Vector((0, 0.03, 0))); v2 = bm.verts.new(b - m - Vector((0, 0.03, 0))); v3 = bm.verts.new(Vector((0, 0, -0.42)))
        bm.faces.new((v1, v2, v3)); me = bpy.data.meshes.new('Flag'); bm.to_mesh(me); bm.free(); me.materials.append(M_BUNT[(i + int(x)) % len(M_BUNT)])
        f = OB.new(f'Bunt_{x}_{i}', me); C_SET.objects.link(f); f.location = m
        f.rotation_euler = (0, rnd.uniform(-0.15, 0.15), 0)
        sol = f.modifiers.new('S', 'SOLIDIFY'); sol.thickness = 0.004
for x in (-26, -16, -6.5, 6.0, 26, 38):
    bunting(x, z_top=7.2 + rnd.uniform(-0.3, 0.4), skew=rnd.uniform(-2, 2))
# overhead cables
for k, (x, z) in enumerate(((-20, 6.6), (2.0, 6.9), (30, 6.5))):
    pts = [Vector((x + 0.5 * math.sin(i), -7.4 + 14.8 * i / 20, z - 0.8 * 4 * (i / 20) * (1 - i / 20))) for i in range(21)]
    cu = bpy.data.curves.new(f'Cable{k}', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.008
    sp = cu.splines.new('POLY'); sp.points.add(20)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    c_ = OB.new(f'Cable{k}', cu); C_SET.objects.link(c_); cu.materials.append(M_STR)

# ================================================================= background roof grid (S4 crane) + domes
for side in (1, -1):
    for ry in (24, 40, 58):
        x = -90
        while x < 90:
            w = rnd.uniform(6, 11); h = rnd.choice([6.5, 7.5, 9.0, 11.0, 13.0])
            if 6 < x + w / 2 < 22: x += w; continue
            b = box(f'BG_{side}_{ry}_{int(x)}', (w - 0.4, 12, h), (x + w / 2, side * ry, h / 2), M_FAC[rnd.randrange(len(M_FAC))], c=C_BG, bev=0.03)
            uv_box(b, 0.4)
            r_ = box(f'BGRoof_{side}_{ry}_{int(x)}', (w - 0.2, 12.4, 0.6), (x + w / 2, side * ry, h + 0.3), M_ROOF, c=C_BG, bev=0.05); uv_box(r_, 0.6)
            x += w
# church with a tiled dome on the cross-street axis (landmark in the crane / wides)
M_DOME = pbr('DomeTiles', f'{PH}/terracotta_floor_tiles', scale=1.5, tint='#E4782F', tint_fac=0.3)
ch = box('Church', (12, 14, 14), (14, 38, 7), M_CITY, c=C_BG, bev=0.05); uv_box(ch, 0.4)
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=5.0, location=(14, 38, 14))
dome = bpy.context.active_object; dome.name = 'Dome'; dome.scale = (1, 1, 1.15); link_to(dome, C_BG); dome.data.materials.append(M_DOME)
for p in dome.data.polygons: p.use_smooth = True
for k, dx in enumerate((-4.8, 4.8)):
    t = box(f'Tower{k}', (2.6, 2.6, 22), (14 + dx, 31.5, 11), M_CITY, c=C_BG, bev=0.04); uv_box(t, 0.4)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1.9, depth=3.0, location=(14 + dx, 31.5, 23.5))
    cn = bpy.context.active_object; cn.name = f'TowerCap{k}'; cn.rotation_euler = (0, 0, math.pi / 4); link_to(cn, C_BG); cn.data.materials.append(M_DOME)

# ================================================================= cars (library; animated in the film)
def car_lib(fname, name, length, fwd_axis):
    o = glb_model(fname, name, length, axis=fwd_axis)
    return o
def bake_taxi():
    """hero taxi: forward +X, driver (+Y side after the turn), body joined, 4 wheels separate (spin), driver glass removed.
    Local origin: ground, centre of the wheelbase footprint."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, 'taxi.glb'))
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    ms = [o for o in new if o.type == 'MESH']
    for o in ms:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    for o in [o for o in new if o.type != 'MESH']: bpy.data.objects.remove(o, do_unlink=True)
    for o in list(ms):
        if 'Door_Glass_FL' in o.name: bpy.data.objects.remove(o, do_unlink=True); ms.remove(o)
    for o in ms:
        link_to(o, C_LIB); bpy.context.view_layer.objects.active = o
    bpy.ops.object.select_all(action='DESELECT')
    for o in ms: o.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    pts = [v.co for o in ms for v in o.data.vertices]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    body_pts = [v.co for o in ms if 'Body' in o.name for v in o.data.vertices]
    bx0 = min(p.x for p in body_pts); bx1 = max(p.x for p in body_pts)
    s_ = 4.6 / (bx1 - bx0)
    c = Vector(((bx0 + bx1) / 2, (mn.y + mx.y) / 2, mn.z))
    T = Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Scale(s_, 4) @ Matrix.Translation(-c)
    for o in ms: o.data.transform(T)
    wheels = {}
    for o in list(ms):
        for k in ('FL', 'FR', 'RL', 'RR'):
            if ('Wheel_' + k) in o.name:
                vs = [v.co for v in o.data.vertices]; wc = sum(vs, Vector()) / len(vs)
                o.data.transform(Matrix.Translation(-wc)); o.location = wc; o.name = 'Lib_TaxiWheel_' + k; wheels[k] = o; ms.remove(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in ms: o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]
    bpy.ops.object.join(); body = bpy.context.view_layer.objects.active; body.name = 'Lib_Taxi'
    sw = None
    print('TAXI scale', s_, 'wheels', {k: tuple(round(x, 3) for x in w.location) for k, w in wheels.items()})
    return body, wheels
LIB_TAXI, LIB_TAXI_WHEELS = bake_taxi()
LIB_BEETLE = car_lib('beetle.glb', 'Lib_Beetle', 4.0, 'y')
LIB_BMW = car_lib('bmw.glb', 'Lib_BMW', 4.3, 'x')
# glass: thin, no refraction blackness
for m in bpy.data.materials:
    nl = m.name.lower(); p = m.node_tree.nodes.get('Principled BSDF') if m.use_nodes else None
    if p and any(k in nl for k in ('glass',)):
        p.inputs['Transmission Weight'].default_value = 0.0; p.inputs['Alpha'].default_value = 0.12; p.inputs['Roughness'].default_value = 0.03
        m.blend_method = 'BLEND' if hasattr(m, 'blend_method') else None

# ================================================================= world + sun (client sky: #2CD3D9 zenith -> #B8D8E0 horizon, no clouds)
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links; bg = N['Background']; out = N['World Output']
hdr = N.new('ShaderNodeTexEnvironment'); hdr.image = bpy.data.images.load(f'{PH}/hdri/kloofendal_48d_partly_cloudy_puresky_2k.hdr')
tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
grad = N.new('ShaderNodeMapRange'); L.new(sep.outputs['Z'], grad.inputs['Value']); grad.inputs['From Min'].default_value = 0.0; grad.inputs['From Max'].default_value = 0.55
ramp = N.new('ShaderNodeValToRGB'); L.new(grad.outputs['Result'], ramp.inputs['Fac'])
ramp.color_ramp.elements[0].color = (*srgb('#B8D8E0'), 1); ramp.color_ramp.elements[1].color = (*srgb('#2CD3D9'), 1)
skybg = N.new('ShaderNodeBackground'); L.new(ramp.outputs['Color'], skybg.inputs['Color']); skybg.inputs['Strength'].default_value = 1.0; skybg.name = 'SkyBG'
lbg = N.new('ShaderNodeBackground'); L.new(hdr.outputs['Color'], lbg.inputs['Color']); lbg.inputs['Strength'].default_value = 0.45; lbg.name = 'LightBG'
lp = N.new('ShaderNodeLightPath'); mix = N.new('ShaderNodeMixShader')
L.new(lp.outputs['Is Camera Ray'], mix.inputs['Fac']); L.new(lbg.outputs[0], mix.inputs[1]); L.new(skybg.outputs[0], mix.inputs[2])
L.new(mix.outputs[0], out.inputs['Surface'])
sun = OB.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 4.0; sun.data.angle = math.radians(1.5); sun.data.color = srgb('#FFF0DA')
# sun from the south-east, ~42 deg up: lights the north facades (city hall, MAIN's corner) and faces looking south
sun.rotation_euler = Euler((math.radians(48), 0, math.radians(200)), 'XYZ')

sc.render.engine = 'CYCLES'
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
vl = bpy.context.view_layer
vl.layer_collection.children['LIB'].exclude = True
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SET_SAVED', OUT, 'objects', len(OB))
