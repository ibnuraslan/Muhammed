"""ESC-002 v201 stage 1: every set and prop, no character, no camera.
blender -b --factory-startup --python sets.py -- ASSETS_DIR OUT_set.blend
Three places far apart in one scene (one camera travels between them through bright whips / cloud passes):
  MILL     around (0,0,0)       teal-painted steel mill bay, ladle + pour, trough, wire die, capstan, wire up the skylight
  SPACE    Earth at E (20000,0,0), radius 80 (CC-BY 4.0 Solar System Scope day map + clouds), stars, band/line/chain props
  STADIUM  pitch centre T (0,-5000,0), 105 x 68 m, stands + instanced fans, town pitches, the cart, spool, bench cutter
"""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from hlib import *

A = sys.argv[sys.argv.index('--') + 1:]
AS, OUT = os.path.abspath(A[0]), os.path.abspath(A[1])
PH = os.path.join(AS, 'ph')
V = Vector
rnd = random.Random(2002)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
OB = bpy.data.objects
C_MILL = coll('MILL'); C_SPACE = coll('SPACE'); C_STAD = coll('STADIUM'); C_PROPS = coll('PROPS'); C_LIB = coll('LIB')
E = V((20000.0, 0.0, 0.0)); ER = 80.0
T = V((0.0, -5000.0, 0.0))
sc['E'] = E; sc['ER'] = ER; sc['T'] = T

def mesh_obj(name, bm, mat=None, c=None, smooth=False):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if mat: me.materials.append(mat)
    o = OB.new(name, me); (c or sc.collection).objects.link(o)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return o

def box(name, size, loc, mat, c, bev=0.0, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    o = mesh_obj(name, bm, mat, c); o.location = loc; o.rotation_euler = rot
    if bev: bevel_all(o, bev, 2)
    return o

def cyl(name, r, h, loc, mat, c, seg=32, rot=(0, 0, 0), smooth=True, cap=True):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=cap, segments=seg, radius1=r, radius2=r, depth=h)
    o = mesh_obj(name, bm, mat, c, smooth); o.location = loc; o.rotation_euler = rot
    return o

def lathe(name, prof, mat, c, seg=48, smooth=True):
    """profile [(r, z)] revolved around Z"""
    bm = bmesh.new(); rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in prof])
    for i in range(seg):
        r0, r1 = rings[i], rings[(i + 1) % seg]
        for j in range(len(prof) - 1):
            bm.faces.new((r0[j], r1[j], r1[j + 1], r0[j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_obj(name, bm, mat, c, smooth)

def curve_obj(name, pts, bevel, mat, c, cyclic=False, res=12, kind='POLY'):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = bevel; cu.bevel_resolution = 4
    cu.resolution_u = res; cu.use_fill_caps = True
    sp = cu.splines.new(kind)
    if kind == 'BEZIER':
        sp.bezier_points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            bp = sp.bezier_points[i]; bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    else:
        sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    sp.use_cyclic_u = cyclic
    o = OB.new(name, cu); c.objects.link(o)
    if mat: cu.materials.append(mat)
    return o

def append_ph(folder, c, name):
    """append all objects of a Poly Haven model blend under one empty"""
    fs = [f for f in os.listdir(f'{PH}/{folder}') if f.endswith('.blend')]
    with bpy.data.libraries.load(f'{PH}/{folder}/{fs[0]}', link=False) as (src, dst):
        dst.objects = list(src.objects)
    root = OB.new(name, None); c.objects.link(root)
    for o in dst.objects:
        if o is None: continue
        c.objects.link(o)
        if o.parent is None: o.parent = root
    return root

# ------------------------------------------------------------------ materials
M_TEAL = pbr('TealPaint', f'{PH}/metal_plate', scale=1.2, tint='#2BA6A0', tint_fac=0.85, bright=1.6, coord='Object')
M_TEAL2 = mat_basic('TealBeam', '#1E9C97', 0.42, 0.35)
M_FLOOR = pbr('MillFloor', f'{PH}/concrete_floor_worn_001', scale=0.12, coord='Object', bright=1.45)
M_WALL = pbr('MillWall', f'{PH}/brushed_concrete', scale=0.15, tint='#BFE3DC', tint_fac=0.75, coord='Object', bright=1.7)
M_STEEL = pbr('LadleSteel', f'{PH}/rusty_metal_02', scale=0.5, tint='#5A5F66', tint_fac=0.55, coord='Object', bright=0.9)
M_RED = mat_basic('SafetyRed', '#D7332B', 0.38, 0.2)
M_YEL = mat_basic('SafetyYellow', '#F2C230', 0.4, 0.1)
M_CHROME = mat_basic('Chrome', '#D6DADF', 0.18, 1.0)
M_DARK = mat_basic('DarkSteel', '#3A3F46', 0.45, 0.8)
M_REFR = mat_basic('Refractory', '#C9B9A3', 0.85)
M_WIRE = mat_basic('WireSteel', '#D9DDE2', 0.25, 1.0)

def molten(name, strength=18.0, scale=6.0, flow=None):
    """2000 K-ish molten steel: emission blackbody with noise crust, an animatable W offset (bubbling)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    P = N['Principled BSDF']; P.inputs['Base Color'].default_value = (*srgb('#3A1A0A'), 1); P.inputs['Roughness'].default_value = 0.35
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'; nz.name = 'Bubble'
    nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 6; nz.inputs['Roughness'].default_value = 0.6
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.38; cr.color_ramp.elements[0].color = (*srgb('#FF5A0A'), 1)
    cr.color_ramp.elements[1].position = 0.75; cr.color_ramp.elements[1].color = (*srgb('#FFE7A0'), 1)
    L.new(nz.outputs['Fac'], cr.inputs['Fac'])
    L.new(cr.outputs['Color'], P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value = strength
    return m
M_MOLTEN = molten('Molten', 6.0, 5.0)
M_POUR = molten('Pour', 22.0, 14.0)
M_ROD = molten('HotRod', 10.0, 30.0)

# ================================================================== MILL
FL = box('MillFloor', (44, 26, 0.2), (5, 1, -0.1), M_FLOOR, C_MILL)
# back wall + side wall (open front toward -Y, open right toward +X far end)
box('BackWall', (44, 0.3, 12), (5, 9.0, 6), M_WALL, C_MILL)
box('LeftWall', (0.3, 26, 12), (-17, 1, 6), M_WALL, C_MILL)
# teal columns + beams (portal frames every 4 m)
for i in range(11):
    x = -15 + i * 4
    for y in (8.4, -9.5):
        box(f'Col{i}_{int(y)}', (0.36, 0.36, 11), (x, y, 5.5), M_TEAL, C_MILL, 0.02)
    box(f'Truss{i}', (0.3, 18.2, 0.5), (x, -0.55, 10.9), M_TEAL, C_MILL, 0.02)
for y in (8.4, -9.5):
    box(f'RailBeam{int(y)}', (44, 0.35, 0.6), (5, y, 7.6), M_TEAL2, C_MILL, 0.02)
# crane runway girder + overhead crane bridge (yellow) for scale
box('CraneBridge', (0.8, 18.0, 0.9), (-4.0, -0.5, 7.3), M_YEL, C_MILL, 0.03)
# roof with a skylight opening over the capstan (x 7..11, y -1..3)
def roof_part(n, x0, x1, y0, y1):
    box(n, (x1 - x0, y1 - y0, 0.25), ((x0 + x1) / 2, (y0 + y1) / 2, 11.3), M_WALL, C_MILL)
roof_part('RoofA', -17, 7, -9.5, 9); roof_part('RoofB', 11, 27, -9.5, 9); roof_part('RoofC', 7, 11, -9.5, -1); roof_part('RoofD', 7, 11, 3, 9)
for k, x in enumerate((-12, -4, 15, 22)):      # glazed skylight strips (bright panels)
    sk = box(f'Skylight{k}', (2.2, 6.0, 0.05), (x, 1.0, 11.18), emit_mat(f'SkyPanel{k}', '#EAF6FF', 4.0), C_MILL)
    sk.visible_shadow = False
# the LADLE: lathe bowl on trunnions in a gantry; pivot empty tilts it toward -Y
LADLE_P = V((1.55, 2.95, 3.4))
lp = OB.new('LadlePivot', None); C_MILL.objects.link(lp); lp.location = LADLE_P
prof = [(0.0, -1.0), (0.95, -1.0), (1.15, -0.85), (1.3, 0.2), (1.38, 1.05), (1.45, 1.12), (1.45, 1.22), (1.30, 1.22), (1.22, 1.10), (1.12, 0.2), (0.98, -0.78), (0.0, -0.82)]
lad = lathe('Ladle', prof, M_STEEL, C_MILL); lad.parent = lp
for z in (0.55, -0.2):    # red bands
    b = lathe(f'LadleBand{z}', [(1.36 + 0.06 * z, z - 0.07), (1.41 + 0.06 * z, z - 0.07), (1.41 + 0.06 * z, z + 0.07), (1.36 + 0.06 * z, z + 0.07)], M_RED, C_MILL)
    b.parent = lp
melt_top = cyl('LadleMelt', 1.18, 0.02, (0, 0, 1.0), M_MOLTEN, C_MILL); melt_top.parent = lp
for sx in (-1, 1):
    t = cyl(f'Trunnion{sx}', 0.16, 0.5, (sx * 1.55, 0, 0.35), M_DARK, C_MILL, rot=(0, math.radians(90), 0)); t.parent = lp
    box(f'GantryPost{sx}', (0.45, 0.45, 4.2), (LADLE_P.x + sx * 1.95, LADLE_P.y, 2.1), M_YEL, C_MILL, 0.03)
box('GantryBeam', (4.6, 0.5, 0.5), (LADLE_P.x, LADLE_P.y, 4.45), M_YEL, C_MILL, 0.03)
# trough (refractory channel) running +X from under the pour to the die
TR_Y = 1.0; TR_Z = 0.62
tr_out = box('TroughBody', (6.4, 0.9, 0.62), (3.3, TR_Y, 0.31), M_REFR, C_MILL, 0.04)
box('TroughRimN', (6.4, 0.12, 0.12), (3.3, TR_Y + 0.45, 0.66), M_TEAL2, C_MILL, 0.01)
box('TroughRimS', (6.4, 0.12, 0.12), (3.3, TR_Y - 0.45, 0.66), M_TEAL2, C_MILL, 0.01)
M_POOL = molten('PoolMolten', 2.6, 3.0)    # the pool close-up: dark crust veins over orange -> yellow (reads hot, not pink)
_cr = [n for n in M_POOL.node_tree.nodes if n.type == 'VALTORGB'][0].color_ramp
_cr.elements[0].position = 0.42; _cr.elements[0].color = (*srgb('#6E1804'), 1)
_e = _cr.elements.new(0.55); _e.color = (*srgb('#FF5E0E'), 1)
_cr.elements[-1].position = 0.85; _cr.elements[-1].color = (*srgb('#FFB040'), 1)
pool = box('Pool', (6.2, 0.66, 0.02), (3.3, TR_Y, TR_Z), M_POOL, C_MILL)
# pour stream: a bezier tube from the lip (keyed in film.py via the pivot) to the pool
POUR_TOP = LADLE_P + Matrix.Rotation(math.radians(40), 3, 'X') @ V((0, -1.47, 1.20)); POUR_BOT = V((1.5, TR_Y, TR_Z))
pour = curve_obj('PourStream', [POUR_TOP, POUR_TOP + V((0, -0.12, -0.25)), (POUR_TOP + POUR_BOT) / 2 + V((0, 0.0, 0)), POUR_BOT], 0.09, M_POUR, C_MILL, kind='BEZIER')
pour.data.bevel_resolution = 6
tp = pour.data.taper_object
# lever pedestal (the pour control) - placed in front of MAIN's right hand in film.py; built here at the origin
LEV = OB.new('LeverRoot', None); C_MILL.objects.link(LEV)
ped = box('LeverPedestal', (0.26, 0.26, 0.70), (0, 0, 0.35), M_YEL, C_MILL, 0.02); ped.parent = LEV
box('LeverBox', (0.34, 0.30, 0.14), (0, 0, 0.75), M_DARK, C_MILL, 0.02).parent = LEV
lpiv = OB.new('LeverPivot', None); C_MILL.objects.link(lpiv); lpiv.parent = LEV; lpiv.location = (0, 0, 0.82)
cyl('LeverArm', 0.02, 0.36, (0, 0, 0.18), M_CHROME, C_MILL).parent = lpiv
knob = bpy.data.meshes.new('LeverKnob'); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=0.05); bm.to_mesh(knob); bm.free()
for p in knob.polygons: p.use_smooth = True
kn = OB.new('LeverKnob', knob); C_MILL.objects.link(kn); knob.materials.append(M_RED); kn.parent = lpiv; kn.location = (0, 0, 0.38)
# wire line: die block, rollers, safety rail, capstan, roof pulley, wire up through the skylight
DIE = V((7.2, TR_Y, 0.85))
box('DieStand', (0.9, 0.7, 0.7), (DIE.x, DIE.y, 0.35), M_TEAL, C_MILL, 0.03)
box('DieBlock', (0.7, 0.6, 0.45), (DIE.x, DIE.y, 0.92), M_DARK, C_MILL, 0.04)
for k, z in enumerate((1.18, 0.66)):
    r_ = cyl(f'DieRoller{k}', 0.11, 0.62, (DIE.x - 0.42, DIE.y, z if k == 0 else 0.86 - 0.24 + 0.24), M_CHROME, C_MILL, rot=(math.radians(90), 0, 0))
die_ring = cyl('DieRing', 0.16, 0.08, (DIE.x + 0.37, DIE.y, 0.92), M_RED, C_MILL, rot=(0, math.radians(90), 0))
rod = cyl('HotRod', 0.06, 0.8, (DIE.x - 0.85, DIE.y, 0.92), M_ROD, C_MILL, rot=(0, math.radians(90), 0))
CAP = V((11.0, TR_Y, 0.0))
cap = cyl('Capstan', 0.55, 0.9, (CAP.x, CAP.y, 0.9), M_CHROME, C_MILL, seg=48)
cyl('CapstanBase', 0.7, 0.45, (CAP.x, CAP.y, 0.225), M_TEAL, C_MILL, seg=48)
cyl('CapstanTop', 0.62, 0.06, (CAP.x, CAP.y, 1.38), M_RED, C_MILL, seg=48)
PUL = V((9.0, TR_Y, 10.4))
cyl('RoofPulley', 0.35, 0.12, PUL, M_YEL, C_MILL, rot=(math.radians(90), 0, 0))
# the drawn wire: die exit -> capstan (cooling colour along its length) -> up to the pulley -> straight up into the sky
M_WIREHOT = bpy.data.materials.new('WireCooling'); M_WIREHOT.use_nodes = True
Nw = M_WIREHOT.node_tree.nodes; Lw = M_WIREHOT.node_tree.links; Pw = Nw['Principled BSDF']
Pw.inputs['Base Color'].default_value = (*srgb('#D9DDE2'), 1); Pw.inputs['Metallic'].default_value = 1.0; Pw.inputs['Roughness'].default_value = 0.25
twc = Nw.new('ShaderNodeTexCoord'); sx_ = Nw.new('ShaderNodeSeparateXYZ'); Lw.new(twc.outputs['Object'], sx_.inputs[0])
mr_ = Nw.new('ShaderNodeMapRange'); Lw.new(sx_.outputs['X'], mr_.inputs['Value']); mr_.inputs['From Min'].default_value = DIE.x + 0.4; mr_.inputs['From Max'].default_value = DIE.x + 2.6
mr_.inputs['To Min'].default_value = 1.0; mr_.inputs['To Max'].default_value = 0.0
cw = Nw.new('ShaderNodeValToRGB'); cw.color_ramp.elements[0].color = (0, 0, 0, 1); cw.color_ramp.elements[1].color = (*srgb('#FF7A1A'), 1)
Lw.new(mr_.outputs['Result'], cw.inputs['Fac']); Lw.new(cw.outputs['Color'], Pw.inputs['Emission Color'])
mstr = Nw.new('ShaderNodeMath'); mstr.operation = 'MULTIPLY'; mstr.inputs[1].default_value = 12.0; Lw.new(mr_.outputs['Result'], mstr.inputs[0]); Lw.new(mstr.outputs[0], Pw.inputs['Emission Strength'])
WR = 0.005   # 1 cm wire
wire = curve_obj('Wire', [(DIE.x + 0.4, DIE.y, 0.92), (CAP.x - 0.56, DIE.y, 0.92)], WR, M_WIREHOT, C_MILL)
wire_up = curve_obj('WireUp', [(CAP.x - 0.56, DIE.y, 0.92 + 0.3), (PUL.x + 0.35, PUL.y, PUL.z), (PUL.x + 0.35, PUL.y, PUL.z + 0.01), (PUL.x + 0.35, PUL.y, 900.0)], WR, M_WIRE, C_MILL)
# wound wire on the capstan (fine helical bands)
M_COIL = bpy.data.materials.new('WoundWire'); M_COIL.use_nodes = True
Nc = M_COIL.node_tree.nodes; Lc = M_COIL.node_tree.links; Pc = Nc['Principled BSDF']
Pc.inputs['Base Color'].default_value = (*srgb('#C9CED4'), 1); Pc.inputs['Metallic'].default_value = 1.0; Pc.inputs['Roughness'].default_value = 0.28
tcc = Nc.new('ShaderNodeTexCoord'); wvc = Nc.new('ShaderNodeTexWave'); wvc.wave_type = 'BANDS'; wvc.bands_direction = 'Z'; wvc.wave_profile = 'SIN'
wvc.inputs['Scale'].default_value = 60.0; Lc.new(tcc.outputs['Object'], wvc.inputs['Vector'])
bmp = Nc.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.6; Lc.new(wvc.outputs['Fac'], bmp.inputs['Height']); Lc.new(bmp.outputs['Normal'], Pc.inputs['Normal'])
cyl('CapstanCoil', 0.58, 0.7, (CAP.x, CAP.y, 0.95), M_COIL, C_MILL, seg=48)
# safety rail along the line (MAIN rests his palm on it in S2)
RAIL_Y = 0.35; RAIL_Z = 1.02
for x in (5.0, 6.5, 8.0, 9.5):
    cyl(f'RailPost{x}', 0.03, RAIL_Z, (x, RAIL_Y, RAIL_Z / 2), M_YEL, C_MILL, seg=16)
cyl('RailTop', 0.032, 4.6, (7.25, RAIL_Y, RAIL_Z), M_YEL, C_MILL, seg=16, rot=(0, math.radians(90), 0))
cyl('RailMid', 0.022, 4.6, (7.25, RAIL_Y, RAIL_Z * 0.55), M_YEL, C_MILL, seg=16, rot=(0, math.radians(90), 0))
sc['RAIL'] = (RAIL_Y, RAIL_Z); sc['DIE'] = DIE; sc['CAP'] = CAP; sc['PUL'] = PUL; sc['TR'] = (TR_Y, TR_Z); sc['LADLE_P'] = LADLE_P
# dressing (CC0): shelves, tool chest, crates, barrels, pipe lamps, tool cart
dress = [('steel_frame_shelves_01', (-9.0, 7.6, 0), 0), ('steel_frame_shelves_01', (-6.6, 7.6, 0), 0), ('metal_tool_chest', (-3.8, 7.9, 0), 180),
         ('wooden_crate_01', (13.5, 6.8, 0), 20), ('wooden_crate_01', (14.4, 7.6, 0), -10), ('barrel_03', (-11.5, 5.5, 0), 0),
         ('barrel_03', (-12.3, 6.4, 0), 40), ('tool_cart', (4.2, -3.6, 0), 200), ('barrel_03', (16.0, 2.0, 0), 0)]
for k, (fo, loc, rz) in enumerate(dress):
    r_ = append_ph(fo, C_MILL, f'Dress{k}_{fo}'); r_.location = loc; r_.rotation_euler = (0, 0, math.radians(rz))
for k, x in enumerate((-10, -2, 6, 14)):
    r_ = append_ph('industrial_pipe_lamp', C_MILL, f'PipeLamp{k}'); r_.location = (x, 8.7, 6.0); r_.rotation_euler = (0, 0, math.radians(180))
# hazard floor stripes along the trough + a yellow walkway line
M_STRIPE = mat_basic('FloorStripe', '#F2C230', 0.6)
box('WalkLineA', (20, 0.12, 0.004), (4, -0.9, 0.002), M_STRIPE, C_MILL)
box('WalkLineB', (20, 0.12, 0.004), (4, -2.9, 0.002), M_STRIPE, C_MILL)
# warm bounce light from the pool + the pour (cheap area lights; no volumetrics)
for k, (loc, e) in enumerate(((V((1.5, TR_Y - 0.2, 1.2)), 260), (V((4.5, TR_Y - 0.2, 1.0)), 160), (V((1.5, 1.4, 3.0)), 220))):
    l = OB.new(f'MoltenGlow{k}', bpy.data.lights.new(f'MoltenGlow{k}', 'POINT')); C_MILL.objects.link(l); l.location = loc
    l.data.energy = e; l.data.color = srgb('#FF8A3A'); l.data.shadow_soft_size = 0.4
# sparks (<= 40, emissive, animated in film.py)
M_SPARK = emit_mat('Spark', '#FFD27A', 30.0)
for k in range(36):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.012); o = mesh_obj(f'Spark{k}', bm, M_SPARK, C_MILL)
    o.location = POUR_BOT + V((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.3, 0.1), 0.05)); o.visible_shadow = False

# ================================================================== SPACE
M_EARTH = bpy.data.materials.new('Earth'); M_EARTH.use_nodes = True
Ne = M_EARTH.node_tree.nodes; Le = M_EARTH.node_tree.links; Pe = Ne['Principled BSDF']
te = Ne.new('ShaderNodeTexImage'); te.image = bpy.data.images.load(os.path.join(AS, 'earth', 'earth_day_4k.jpg'))
Le.new(te.outputs['Color'], Pe.inputs['Base Color']); Pe.inputs['Roughness'].default_value = 0.55
hs_e = Ne.new('ShaderNodeHueSaturation'); hs_e.inputs['Saturation'].default_value = 1.25; hs_e.inputs['Value'].default_value = 1.15
Le.new(te.outputs['Color'], hs_e.inputs['Color']); Le.new(hs_e.outputs['Color'], Pe.inputs['Base Color'])
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=128, v_segments=64, radius=ER)
uvl = bm.loops.layers.uv.new('UVMap')
for f in bm.faces:
    for l in f.loops:
        co = l.vert.co.normalized(); u = 0.5 + math.atan2(co.y, co.x) / (2 * math.pi); v = 0.5 + math.asin(max(-1, min(1, co.z))) / math.pi
        l[uvl].uv = (u, v)
# fix the seam: faces straddling u=0/1
for f in bm.faces:
    us = [l[uvl].uv.x for l in f.loops]
    if max(us) - min(us) > 0.5:
        for l in f.loops:
            if l[uvl].uv.x < 0.5: l[uvl].uv.x += 1.0
earth = mesh_obj('Earth', bm, M_EARTH, C_SPACE, smooth=True); earth.location = E
EPIV = OB.new('EarthSpin', None); C_SPACE.objects.link(EPIV); EPIV.location = E; earth.parent = EPIV; earth.location = (0, 0, 0)
# clouds shell (alpha from the cloud map)
M_CLOUD = bpy.data.materials.new('EarthClouds'); M_CLOUD.use_nodes = True
Nk = M_CLOUD.node_tree.nodes; Lk = M_CLOUD.node_tree.links; Pk = Nk['Principled BSDF']
tk = Nk.new('ShaderNodeTexImage'); tk.image = bpy.data.images.load(os.path.join(AS, 'earth', '2k_earth_clouds.jpg'))
Pk.inputs['Base Color'].default_value = (1, 1, 1, 1); Pk.inputs['Roughness'].default_value = 0.9
Lk.new(tk.outputs['Color'], Pk.inputs['Alpha'])
cl = earth.copy(); cl.data = earth.data.copy(); cl.data.materials.clear(); cl.data.materials.append(M_CLOUD); cl.name = 'EarthCloudShell'
C_SPACE.objects.link(cl); cl.parent = EPIV; cl.scale = (1.012,) * 3; cl.visible_shadow = False
# atmosphere: fresnel rim (emission, additive look)
M_ATM = bpy.data.materials.new('Atmosphere'); M_ATM.use_nodes = True; M_ATM.blend_method = 'BLEND' if hasattr(M_ATM, 'blend_method') else None
Na = M_ATM.node_tree.nodes; La = M_ATM.node_tree.links
for n in list(Na):
    if n.type == 'BSDF_PRINCIPLED': Na.remove(n)
lw = Na.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
pw = Na.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.2; La.new(lw.outputs['Facing'], pw.inputs[0])
em = Na.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb('#6FB6FF'), 1); em.inputs['Strength'].default_value = 3.0
tr = Na.new('ShaderNodeBsdfTransparent'); mx = Na.new('ShaderNodeMixShader')
La.new(pw.outputs[0], mx.inputs['Fac']); La.new(tr.outputs[0], mx.inputs[1]); La.new(em.outputs[0], mx.inputs[2]); La.new(mx.outputs[0], Na['Material Output'].inputs[0])
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=ER * 1.035)
atm = mesh_obj('Atmosphere', bm, M_ATM, C_SPACE, smooth=True); atm.location = E; atm.visible_shadow = False
# the 3 bn km band: wound torus on the equator (minor radius keyed in film.py)
bm = bmesh.new()
o_ = bpy.data.objects
bpy.ops.mesh.primitive_torus_add(major_radius=ER * 1.03, minor_radius=1.0, major_segments=256, minor_segments=24, location=E)
band = bpy.context.active_object; band.name = 'Band'; band.data.materials.append(M_COIL); link_to(band, C_SPACE)
for p in band.data.polygons: p.use_smooth = True
# the straight line (12 pieces, tangent to the equator, shoots off into space) + the 2x chain rings
M_LINE = mat_basic('LineSteel', '#DCE2EA', 0.22, 1.0, emit=0.6, emit_col='#FFB46A')
LINE_DIR = V((0, -1, 0))
for k in range(12):
    p_ = cyl(f'LinePiece{k}', 2.0, 24.0, E + V((0, 0, 0)), M_LINE, C_SPACE, seg=24, rot=(math.radians(90), 0, 0))
M_CHAIN = mat_basic('ChainGlow', '#E8F4FF', 0.2, 1.0, emit=3.0, emit_col='#7FF7FF')
for k in range(2):
    cu = bpy.data.curves.new(f'ChainRing{k}', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.45; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); n = 256; sp.points.add(n)
    tilt = math.radians(2.0 * (1 if k else -1))
    for i in range(n + 1):
        a = 2 * math.pi * i / n; r_ = ER * (1.045 + 0.012 * k)
        p_ = V((r_ * math.cos(a), r_ * math.sin(a), 0)); p_ = Matrix.Rotation(tilt, 3, 'X') @ p_
        sp.points[i].co = (*p_, 1)
    o = OB.new(f'ChainRing{k}', cu); C_SPACE.objects.link(o); cu.materials.append(M_CHAIN); o.location = E; o.visible_shadow = False
# falling sparks over the continents (points instanced as small glowing streaks; positions keyed by a GN 'fall' value)
M_FALL = emit_mat('FallSpark', '#FFC870', 25.0)

# ================================================================== STADIUM (pitch centre T, long axis X)
PL, PW = 105.0, 68.0
M_PITCH = bpy.data.materials.new('Pitch'); M_PITCH.use_nodes = True
Np = M_PITCH.node_tree.nodes; Lp = M_PITCH.node_tree.links; Pp = Np['Principled BSDF']
tcp = Np.new('ShaderNodeTexCoord'); sxp = Np.new('ShaderNodeSeparateXYZ'); Lp.new(tcp.outputs['Object'], sxp.inputs[0])
# mowing stripes every 5.25 m along X
stp = Np.new('ShaderNodeMath'); stp.operation = 'MULTIPLY'; stp.inputs[1].default_value = 1 / 10.5; Lp.new(sxp.outputs['X'], stp.inputs[0])
frc = Np.new('ShaderNodeMath'); frc.operation = 'FRACT'; Lp.new(stp.outputs[0], frc.inputs[0])
gt = Np.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.5; Lp.new(frc.outputs[0], gt.inputs[0])
gcol = Np.new('ShaderNodeMix'); gcol.data_type = 'RGBA'; Lp.new(gt.outputs[0], gcol.inputs['Factor'])
gcol.inputs[6].default_value = (*srgb('#3E9A35'), 1); gcol.inputs[7].default_value = (*srgb('#53B444'), 1)
gnz = Np.new('ShaderNodeTexNoise'); gnz.inputs['Scale'].default_value = 3.0; gnz.inputs['Detail'].default_value = 8; Lp.new(tcp.outputs['Object'], gnz.inputs['Vector'])
gmul = Np.new('ShaderNodeMix'); gmul.data_type = 'RGBA'; gmul.blend_type = 'MULTIPLY'; gmul.inputs['Factor'].default_value = 0.35
Lp.new(gcol.outputs[2], gmul.inputs[6]); Lp.new(gnz.outputs['Color'], gmul.inputs[7])
# white lines (touchlines, halfway, centre circle, boxes) from distance fields in object space
def lines_mask():
    X = sxp.outputs['X']; Y = sxp.outputs['Y']
    def nm(op, a, b=None, v=None):
        n = Np.new('ShaderNodeMath'); n.operation = op
        Lp.new(a, n.inputs[0]) if not isinstance(a, (int, float)) else n.inputs[0].__setattr__('default_value', a)
        if b is not None:
            Lp.new(b, n.inputs[1]) if not isinstance(b, (int, float)) else n.inputs[1].__setattr__('default_value', b)
        return n.outputs[0]
    w = 0.12
    ax = nm('ABSOLUTE', X); ay = nm('ABSOLUTE', Y)
    # touch/goal lines: |x|-52.5 or |y|-34 near 0, inside the rectangle
    d1 = nm('ABSOLUTE', nm('SUBTRACT', ax, PL / 2)); d2 = nm('ABSOLUTE', nm('SUBTRACT', ay, PW / 2))
    inside_x = nm('LESS_THAN', ax, PL / 2 + w); inside_y = nm('LESS_THAN', ay, PW / 2 + w)
    l1 = nm('MULTIPLY', nm('LESS_THAN', d1, w / 2), inside_y); l2 = nm('MULTIPLY', nm('LESS_THAN', d2, w / 2), inside_x)
    l3 = nm('MULTIPLY', nm('LESS_THAN', ax, w / 2), inside_y)                       # halfway line
    rr = nm('SQRT', nm('ADD', nm('MULTIPLY', X, X), nm('MULTIPLY', Y, Y)))
    l4 = nm('LESS_THAN', nm('ABSOLUTE', nm('SUBTRACT', rr, 9.15)), w / 2)            # centre circle
    # penalty boxes 16.5 x 40.3
    bx = nm('ABSOLUTE', nm('SUBTRACT', ax, PL / 2 - 16.5)); by_ = nm('ABSOLUTE', nm('SUBTRACT', ay, 20.15))
    inb_x = nm('GREATER_THAN', ax, PL / 2 - 16.5 - w); inb_y = nm('LESS_THAN', ay, 20.15 + w)
    l5 = nm('MULTIPLY', nm('LESS_THAN', bx, w / 2), inb_y); l6 = nm('MULTIPLY', nm('MULTIPLY', nm('LESS_THAN', by_, w / 2), inb_x), inside_x)
    s = nm('ADD', nm('ADD', l1, l2), nm('ADD', l3, l4)); s = nm('ADD', s, nm('ADD', l5, l6))
    return nm('MINIMUM', s, 1.0)
lm = lines_mask()
fin = Np.new('ShaderNodeMix'); fin.data_type = 'RGBA'; Lp.new(lm, fin.inputs['Factor']); Lp.new(gmul.outputs[2], fin.inputs[6]); fin.inputs[7].default_value = (*srgb('#F4F4EE'), 1)
Lp.new(fin.outputs[2], Pp.inputs['Base Color']); Pp.inputs['Roughness'].default_value = 0.8
pitch = box('Pitch', (PL + 14, PW + 14, 0.1), T + V((0, 0, -0.05)), M_PITCH, C_STAD)
# running track around the pitch (terracotta) + ground plane + town
M_TRACK = mat_basic('Track', '#B9553C', 0.75)
M_GROUND = pbr('Ground', f'{PH}/concrete_floor_worn_001', scale=0.02, tint='#6FA24E', tint_fac=0.95, coord='Object', bright=1.2)
ground = box('Ground', (4200, 4200, 0.1), T + V((0, 0, -0.12)), M_GROUND, C_STAD)
# break up the flat green: large-scale field patches (meadow / dry grass / tilled) + darker hedgerow noise
Ng = M_GROUND.node_tree.nodes; Lg = M_GROUND.node_tree.links; Pg = Ng['Principled BSDF']
src_g = Pg.inputs['Base Color'].links[0].from_socket
tg = Ng.new('ShaderNodeTexCoord'); vg = Ng.new('ShaderNodeTexVoronoi'); vg.inputs['Scale'].default_value = 0.012; Lg.new(tg.outputs['Object'], vg.inputs['Vector'])
cg = Ng.new('ShaderNodeValToRGB'); cg.color_ramp.interpolation = 'CONSTANT'
for pos, col in ((0.0, '#5E9440'), (0.3, '#8DAA4E'), (0.55, '#4C7F36'), (0.75, '#B49A5C'), (0.9, '#6E9C45')):
    e_ = cg.color_ramp.elements.new(pos) if pos > 0 else cg.color_ramp.elements[0]; e_.position = pos; e_.color = (*srgb(col), 1)
Lg.new(vg.outputs['Color'], cg.inputs['Fac']) if False else Lg.new(vg.outputs['Distance'], cg.inputs['Fac'])
mg = Ng.new('ShaderNodeMix'); mg.data_type = 'RGBA'; mg.blend_type = 'MULTIPLY'; mg.inputs['Factor'].default_value = 1.0
hs_g = Ng.new('ShaderNodeHueSaturation'); hs_g.inputs['Saturation'].default_value = 0.0; hs_g.inputs['Value'].default_value = 1.6; Lg.new(src_g, hs_g.inputs['Color'])
Lg.new(hs_g.outputs['Color'], mg.inputs[6]); Lg.new(cg.outputs['Color'], mg.inputs[7]); Lg.new(mg.outputs[2], Pg.inputs['Base Color'])
# stands: stepped tiers on 4 sides, coloured seat rows, roof canopy
M_SEAT = bpy.data.materials.new('Seats'); M_SEAT.use_nodes = True
Ns = M_SEAT.node_tree.nodes; Ls = M_SEAT.node_tree.links; Ps = Ns['Principled BSDF']
tcs = Ns.new('ShaderNodeTexCoord'); vs = Ns.new('ShaderNodeTexVoronoi'); vs.inputs['Scale'].default_value = 1.6; Ls.new(tcs.outputs['Object'], vs.inputs['Vector'])
crs = Ns.new('ShaderNodeValToRGB'); crs.color_ramp.interpolation = 'CONSTANT'
crs.color_ramp.elements[0].color = (*srgb('#1F6FC4'), 1); crs.color_ramp.elements[1].position = 0.7; crs.color_ramp.elements[1].color = (*srgb('#E9E9EC'), 1)
Ls.new(vs.outputs['Distance'], crs.inputs['Fac']); Ls.new(crs.outputs['Color'], Ps.inputs['Base Color']); Ps.inputs['Roughness'].default_value = 0.5
M_CONC = pbr('StandConcrete', f'{PH}/brushed_concrete', scale=0.2, coord='Object', bright=1.2)
M_ROOF = mat_basic('StandRoof', '#EDEFF2', 0.35, 0.6)
ROWS = 22; STEP_D = 0.85; STEP_H = 0.42; OFF = 9.0
FAN_PTS = []
def stand_side(name, cx, cy, length, yaw_deg):
    bm = bmesh.new()
    for i in range(ROWS):
        d = OFF + i * STEP_D; h = 0.6 + i * STEP_H
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, -(d + STEP_D / 2), h / 2)) @ Matrix.Diagonal((length + 2 * d, STEP_D, h, 1)))
    o = mesh_obj(name, bm, M_SEAT, C_STAD); o.data.materials.append(M_CONC)
    o.location = (T.x + cx, T.y + cy, 0); o.rotation_euler = (0, 0, math.radians(yaw_deg))
    # back wall + roof canopy
    dmax = OFF + ROWS * STEP_D; hmax = 0.6 + ROWS * STEP_H
    w_ = box(name + 'Back', (length + 2 * dmax, 0.6, hmax + 6), (0, -dmax - 0.3, (hmax + 6) / 2), M_CONC, C_STAD); w_.parent = o
    r_ = box(name + 'Roof', (length + 2 * dmax, dmax * 0.7, 0.35), (0, -dmax * 0.68, hmax + 6), M_ROOF, C_STAD); r_.parent = o
    r_.rotation_euler = (math.radians(-6), 0, 0)
    Mw = o.matrix_world.copy() if False else (Matrix.Translation((T.x + cx, T.y + cy, 0)) @ Matrix.Rotation(math.radians(yaw_deg), 4, 'Z'))
    for i in range(1, ROWS):
        d = OFF + i * STEP_D + STEP_D * 0.45; h = 0.6 + i * STEP_H
        n = int((length + 2 * d) / 1.15)
        for j in range(n):
            if rnd.random() < 0.12: continue
            x = -(length + 2 * d) / 2 + (j + 0.5) * (length + 2 * d) / n + rnd.uniform(-0.15, 0.15)
            if abs(x) > length / 2 + d - 0.8: continue
            p_ = Mw @ V((x, -d, h)); FAN_PTS.append((p_, math.radians(yaw_deg + 90), rnd.random()))
    return o
stand_side('StandS', 0, -PW / 2, PL + 6, 0)
stand_side('StandN', 0, PW / 2, PL + 6, 180)
stand_side('StandW', -PL / 2, 0, PW + 6, -90)
stand_side('StandE', PL / 2, 0, PW + 6, 90)
sc['FAN_N'] = len(FAN_PTS)
# floodlight masts
M_LAMP = emit_mat('Floodlamp', '#FFFDF2', 8.0)
for sx in (-1, 1):
    for sy in (-1, 1):
        p0 = T + V((sx * (PL / 2 + OFF + ROWS * STEP_D + 4), sy * (PW / 2 + OFF + ROWS * STEP_D + 4), 0))
        cyl(f'Mast{sx}{sy}', 0.5, 44, p0 + V((0, 0, 22)), M_CONC, C_STAD, seg=16, smooth=True)
        box(f'MastHead{sx}{sy}', (6, 0.6, 3.5), p0 + V((0, 0, 45)), M_LAMP, C_STAD, rot=(math.radians(-25 * sy), 0, math.radians(45 * sx * sy)))
# goals
M_POST = mat_basic('GoalPost', '#FAFAFA', 0.3)
for sx in (-1, 1):
    gx = T.x + sx * PL / 2
    for gy in (-3.66, 3.66): cyl(f'GoalPost{sx}{gy}', 0.06, 2.44, (gx, T.y + gy, 1.22), M_POST, C_STAD, seg=16)
    cyl(f'GoalBar{sx}', 0.06, 7.32, (gx, T.y, 2.44), M_POST, C_STAD, seg=16, rot=(math.radians(90), 0, 0))
# corner flags (the SW one is MAIN's anchor)
M_FLAG = mat_basic('CornerFlag', '#FFC21F', 0.5, emit=0.4, emit_col='#FFC21F')
for sx in (-1, 1):
    for sy in (-1, 1):
        fp = T + V((sx * PL / 2, sy * PW / 2, 0))
        cyl(f'FlagPole{sx}{sy}', 0.018, 1.6, fp + V((0, 0, 0.8)), M_YEL, C_STAD, seg=12)
        bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=4, y_segments=4, size=0.5)
        bmesh.ops.scale(bm, vec=(0.34, 0.24, 1), verts=bm.verts)
        fl = mesh_obj(f'Flag{sx}{sy}', bm, M_FLAG, C_STAD); fl.location = fp + V((0.17 * -sx, 0, 1.47)); fl.rotation_euler = (math.radians(90), 0, 0)
CORNER = T + V((-PL / 2, -PW / 2, 0)); sc['CORNER'] = CORNER
# the lap path: a rounded rectangle 1.2 m outside the touchline (the cart lays the wire on it); starts at the SW corner flag going +X
def lap_points(n=400, off=1.2):
    hx, hy = PL / 2 + off, PW / 2 + off; rr = 2.0; per = []
    segs = [((-hx + rr, -hy), (hx - rr, -hy)), ((hx, -hy + rr), (hx, hy - rr)), ((hx - rr, hy), (-hx + rr, hy)), ((-hx, hy - rr), (-hx, -hy + rr))]
    corners = [(hx - rr, -hy + rr, -90), (hx - rr, hy - rr, 0), (-hx + rr, hy - rr, 90), (-hx + rr, -hy + rr, 180)]
    for k in range(4):
        (a, b) = segs[k]
        for i in range(30): t = i / 30; per.append(V((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0)))
        cx, cy, a0 = corners[k]
        for i in range(8): a_ = math.radians(a0 + 90 * i / 8); per.append(V((cx + rr * math.cos(a_), cy + rr * math.sin(a_), 0)))
    return [T + p + V((0, 0, 0.03)) for p in per]
LAP = lap_points()
M_TRAIL = mat_basic('WireTrail', '#E6ECF2', 0.25, 1.0, emit=1.2, emit_col='#B6FF3A')
trail = curve_obj('WireTrail', [tuple(p) for p in LAP] + [tuple(LAP[0])], 0.18, M_TRAIL, C_STAD)
trail.data.bevel_factor_end = 0.0
sc['LAP'] = [[p.x, p.y, p.z] for p in LAP]
# town pitches around the stadium (each with a glowing perimeter keyed in film.py) + houses
M_TOWNPITCH = bpy.data.materials.new('TownPitch'); M_TOWNPITCH.use_nodes = True
Nt = M_TOWNPITCH.node_tree.nodes; Lt = M_TOWNPITCH.node_tree.links; Pt = Nt['Principled BSDF']
tct = Nt.new('ShaderNodeTexCoord'); wvt = Nt.new('ShaderNodeTexWave'); wvt.wave_type = 'BANDS'; wvt.bands_direction = 'X'; wvt.inputs['Scale'].default_value = 5.0
Lt.new(tct.outputs['Generated'], wvt.inputs['Vector'])
ct = Nt.new('ShaderNodeMix'); ct.data_type = 'RGBA'; Lt.new(wvt.outputs['Fac'], ct.inputs['Factor']); ct.inputs[6].default_value = (*srgb('#3D8F33'), 1); ct.inputs[7].default_value = (*srgb('#4FAA40'), 1)
Lt.new(ct.outputs[2], Pt.inputs['Base Color']); Pt.inputs['Roughness'].default_value = 0.85
M_OUTLINE = mat_basic('FieldOutline', '#E6ECF2', 0.3, 1.0, emit=0.0, emit_col='#B6FF3A')
M_HOUSE_W = [mat_basic(f'HouseWall{k}', c, 0.7) for k, c in enumerate(('#E9DCC6', '#D9C2A3', '#F1EEE6', '#C9B79C'))]
M_HOUSE_R = [mat_basic(f'HouseRoof{k}', c, 0.6) for k, c in enumerate(('#A8432F', '#7A3B2C', '#5E6A73'))]
TOWN = []
ang0 = 0
for k in range(26):
    a = ang0 + k * 2 * math.pi / 26 + rnd.uniform(-0.08, 0.08); d = rnd.uniform(220, 650)
    c_ = T + V((d * math.cos(a), d * math.sin(a), 0.0)); yaw = rnd.uniform(0, 3.14)
    if k == 16: continue   # rendered black (overlap); dropped
    p_ = box(f'TownPitch{k}', (90, 58, 0.05), c_ + V((0, 0, 0.0)), M_TOWNPITCH, C_STAD, rot=(0, 0, yaw))
    pts = [V((-45, -29, 0.08)), V((45, -29, 0.08)), V((45, 29, 0.08)), V((-45, 29, 0.08))]
    Rz = Matrix.Rotation(yaw, 3, 'Z')
    ol = curve_obj(f'TownOutline{k}', [tuple(c_ + Rz @ p) for p in pts], 1.2, M_OUTLINE, C_STAD, cyclic=True)
    TOWN.append((c_, yaw))
sc['TOWN'] = [[c.x, c.y, c.z, y] for c, y in TOWN]
# houses scattered between the fields (simple gable houses; only ever seen from far above)
HOUSE_PTS = []
for k in range(420):
    a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(160, 900)
    p_ = T + V((d * math.cos(a), d * math.sin(a), 0))
    if any((p_ - c).length < 75 for c, _ in TOWN): continue
    HOUSE_PTS.append((p_, rnd.uniform(0, 3.14), rnd.randrange(4), rnd.randrange(3)))
for k, (p_, yaw, wi, ri) in enumerate(HOUSE_PTS):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, 2.5)) @ Matrix.Diagonal((10, 8, 5, 1)))
    o = mesh_obj(f'House{k}', bm, M_HOUSE_W[wi], C_STAD); o.location = p_; o.rotation_euler = (0, 0, yaw)
    bm = bmesh.new(); vs_ = [bm.verts.new(v) for v in ((-5.4, -4.4, 5), (5.4, -4.4, 5), (5.4, 4.4, 5), (-5.4, 4.4, 5), (-5.4, 0, 8), (5.4, 0, 8))]
    for f_ in ((0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)): bm.faces.new([vs_[i] for i in f_])
    r_ = mesh_obj(f'HouseRoof{k}', bm, M_HOUSE_R[ri], C_STAD); r_.parent = o
# trees: simple instanced crowns would read as blobs: skip; the town reads by roofs + pitches

# ================================================================== PROPS: cart, spool, bench cutter (positions set in film.py)
cart_root, cart_ms = import_glb(os.path.join(AS, 'glb', 'golfcart.glb'), C_PROPS, 'CartImport', target_size=2.45, axis='x')
cart = bake_root(cart_root, C_PROPS, 'Cart')
for m_ in cart.data.materials:     # the model's texture carried a readable 'AREA 9' print: replaced by the cleaned copy
    for n in m_.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image and n.image.size[0] == 1024:
            n.image = bpy.data.images.load(os.path.join(AS, 'glb', 'cart_tex_clean.png'))
CARTP = OB.new('CartRoot', None); C_PROPS.objects.link(CARTP); cart.parent = CARTP
cart.location = (0, 0, cart.dimensions.z / 2)
# spool: two cream flanges with a teal rim, a wound coil, the logo decal on the outer (camera-side) flange
SPOOL = OB.new('SpoolRoot', None); C_PROPS.objects.link(SPOOL)
M_FLANGE = mat_basic('SpoolFlange', '#EFE6D2', 0.45)
M_RIM = mat_basic('SpoolRim', '#1E9C97', 0.4, 0.2)
SR = 0.32; SW = 0.26
for k, sy in enumerate((-1, 1)):
    f_ = cyl(f'Flange{k}', SR, 0.03, (0, sy * SW / 2, 0), M_FLANGE, C_PROPS, seg=64, rot=(math.radians(90), 0, 0)); f_.parent = SPOOL
    r_ = lathe(f'FlangeRim{k}', [(SR - 0.004, -0.018), (SR + 0.012, -0.018), (SR + 0.012, 0.018), (SR - 0.004, 0.018)], M_RIM, C_PROPS, seg=64)
    r_.parent = SPOOL; r_.location = (0, sy * SW / 2, 0); r_.rotation_euler = (math.radians(90), 0, 0)
coil = cyl('SpoolCoil', 0.25, SW - 0.02, (0, 0, 0), M_COIL, C_PROPS, seg=64, rot=(math.radians(90), 0, 0)); coil.parent = SPOOL
# rotate the coil bands to run around the spool axis: object-space Z of the cylinder is the axis -> bands along Z = turns. ok.
cyl('SpoolHub', 0.05, SW - 0.01, (0, 0, 0), M_DARK, C_PROPS, seg=24, rot=(math.radians(90), 0, 0)).parent = SPOOL
# logo decal (on the -Y flange face, readable from -Y; not mirrored: checked in test renders)
logo_img = bpy.data.images.load(os.path.abspath(os.path.join(HERE, '..', '..', 'assets', 'brand', 'DaKrasFilms_logo_dark.png')))
M_LOGO = bpy.data.materials.new('LogoDecal'); M_LOGO.use_nodes = True
Nl = M_LOGO.node_tree.nodes; Ll = M_LOGO.node_tree.links; Pl = Nl['Principled BSDF']
tl = Nl.new('ShaderNodeTexImage'); tl.image = logo_img; tl.extension = 'CLIP'
Ll.new(tl.outputs['Color'], Pl.inputs['Base Color']); Ll.new(tl.outputs['Alpha'], Pl.inputs['Alpha']); Pl.inputs['Roughness'].default_value = 0.4
asp = logo_img.size[0] / max(1, logo_img.size[1])
bm = bmesh.new(); w_ = 0.40; h_ = w_ / asp
vs_ = [bm.verts.new(v) for v in ((-w_ / 2, 0, -h_ / 2), (w_ / 2, 0, -h_ / 2), (w_ / 2, 0, h_ / 2), (-w_ / 2, 0, h_ / 2))]
fc_ = bm.faces.new(vs_); uvl = bm.loops.layers.uv.new('UVMap')
for l, uv in zip(fc_.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uvl].uv = uv
logo = mesh_obj('LogoDecal', bm, M_LOGO, C_PROPS); logo.parent = SPOOL; logo.location = (0, -SW / 2 - 0.017, 0.0)
sc['LOGO_ASPECT'] = asp
# spare-wire tip leaving the spool (glowing cut end in the last frame)
# rack frame on the cart's rear deck: two pins the spool drops onto
RACK = OB.new('RackRoot', None); C_PROPS.objects.link(RACK)
for sx in (-1, 1):     # cradle blocks under the spool (nothing stands in front of the logo flange)
    box(f'RackCradle{sx}', (0.07, 0.34, 0.11), (sx * 0.2, 0, 0.055 + 0.04), M_DARK, C_PROPS, 0.006).parent = RACK
box('RackBase', (0.5, 0.5, 0.04), (0, 0, 0.02), M_DARK, C_PROPS, 0.006).parent = RACK
# bench cutter: base plate, fixed jaw, lever arm with a red knob on a pivot, ruler tray in front
CUT = OB.new('CutterRoot', None); C_PROPS.objects.link(CUT)
box('CutterBase', (0.34, 0.16, 0.03), (0, 0, 0.015), M_TEAL, C_PROPS, 0.004).parent = CUT
box('CutterJaw', (0.06, 0.08, 0.09), (0.0, 0, 0.075), M_DARK, C_PROPS, 0.004).parent = CUT
cpiv = OB.new('CutterPivot', None); C_PROPS.objects.link(cpiv); cpiv.parent = CUT; cpiv.location = (-0.03, 0, 0.12)
arm = box('CutterArm', (0.36, 0.03, 0.03), (0.18, 0, 0), M_CHROME, C_PROPS, 0.004); arm.parent = cpiv
blade = box('CutterBlade', (0.05, 0.012, 0.05), (0.035, 0, -0.035), M_CHROME, C_PROPS, 0.002); blade.parent = cpiv
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=0.028)
ck_ = mesh_obj('CutterKnob', bm, M_RED, C_PROPS, smooth=True); ck_.parent = cpiv; ck_.location = (0.37, 0, 0.0)
# ruler tray with mm ticks (texture) and the 1 cm piece
M_RULER = bpy.data.materials.new('RulerTray'); M_RULER.use_nodes = True
Nr = M_RULER.node_tree.nodes; Lr = M_RULER.node_tree.links; Pr = Nr['Principled BSDF']
tcr = Nr.new('ShaderNodeTexCoord'); sxr = Nr.new('ShaderNodeSeparateXYZ'); Lr.new(tcr.outputs['Object'], sxr.inputs[0])
def rmath(op, a, b):
    n = Nr.new('ShaderNodeMath'); n.operation = op
    if isinstance(a, float): n.inputs[0].default_value = a
    else: Lr.new(a, n.inputs[0])
    if isinstance(b, float): n.inputs[1].default_value = b
    else: Lr.new(b, n.inputs[1])
    return n.outputs[0]
mm = rmath('LESS_THAN', rmath('FRACT', rmath('MULTIPLY', sxr.outputs['X'], 1000.0), 0.0), 0.12)
cmk = rmath('LESS_THAN', rmath('FRACT', rmath('MULTIPLY', sxr.outputs['X'], 100.0), 0.0), 0.06)
ylo = rmath('GREATER_THAN', sxr.outputs['Y'], 0.012); ylo2 = rmath('GREATER_THAN', sxr.outputs['Y'], 0.0)
tick = rmath('MAXIMUM', rmath('MULTIPLY', mm, ylo), rmath('MULTIPLY', cmk, ylo2))
crr = Nr.new('ShaderNodeMix'); crr.data_type = 'RGBA'; Lr.new(tick, crr.inputs['Factor']); crr.inputs[6].default_value = (*srgb('#F3D34A'), 1); crr.inputs[7].default_value = (*srgb('#1A1A1A'), 1)
Lr.new(crr.outputs[2], Pr.inputs['Base Color']); Pr.inputs['Roughness'].default_value = 0.45
tray = box('RulerTray', (0.16, 0.05, 0.006), (0.0, -0.08, 0.004), M_RULER, C_PROPS); tray.parent = CUT
piece = cyl('OneCmPiece', WR, 0.01, (0.0, -0.08, 0.012), M_WIRE, C_PROPS, seg=24, rot=(0, math.radians(90), 0)); piece.parent = CUT
feed = cyl('CutterFeedWire', WR, 0.30, (-0.16, 0, 0.095), M_WIRE, C_PROPS, seg=16, rot=(0, math.radians(90), 0)); feed.parent = CUT
# wire end from the spool to the corner flag ring (ring = steel carabiner-style loop on the flag pole)
M_RING = mat_basic('Ring', '#C8CDD3', 0.22, 1.0)
bpy.ops.mesh.primitive_torus_add(major_radius=0.035, minor_radius=0.006, major_segments=32, minor_segments=12, location=CORNER + V((0, 0, 1.22)))
ring_o = bpy.context.active_object; ring_o.name = 'FlagRing'; ring_o.data.materials.append(M_RING); link_to(ring_o, C_PROPS)

# ================================================================== fans (instanced MAIN-proxy silhouettes) are added in film.py (they need the rig)
sc['FAN_PTS'] = [[p.x, p.y, p.z, y, ph] for p, y, ph in FAN_PTS]
print('SET_DONE fans', len(FAN_PTS), 'houses', len(HOUSE_PTS))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SAVED', OUT)
