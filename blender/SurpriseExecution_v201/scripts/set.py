"""SurpriseExecution v201 (C24) stage 1: the sets.  blender -b --factory-startup --python set.py -- ASSETS_DIR OUT.blend
COURTROOM around the origin (judge bench at +Y), CELL at x=28.4..31.6 (barred front at y=0, calendar board on the back wall),
CORRIDOR in front of the cell (y -2.6..0). Real-world metres, Z up. Poly Haven CC0 textures/models, Sketchfab CC-BY props."""
import bpy, bmesh, sys, os, math, random, glob
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from hlib import *

A = sys.argv[sys.argv.index('--') + 1:]
AS, OUT = os.path.abspath(A[0]), os.path.abspath(A[1])
PH = os.path.join(AS, 'ph'); GLB = os.path.join(AS, 'glb')
FONT = os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
rnd = random.Random(24)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; vl = bpy.context.view_layer
C_CRT = coll('COURT'); C_CELL = coll('CELL'); C_COR = coll('CORRIDOR'); C_CAL = coll('CALENDAR'); C_LT = coll('LIGHTS')
OB = bpy.data.objects
font = bpy.data.fonts.load(FONT)

def box(name, size, loc, mat, c, bev=0.006, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if mat: me.materials.append(mat)
    o = OB.new(name, me); c.objects.link(o); o.location = loc; o.rotation_euler = rot
    if bev: bevel_all(o, bev, 2)
    return o

def cyl(name, r, h, loc, mat, c, rot=(0, 0, 0), verts=16, bev=0.0):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=h)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    if mat: me.materials.append(mat)
    o = OB.new(name, me); c.objects.link(o); o.location = loc; o.rotation_euler = rot
    if bev: bevel_all(o, bev, 2)
    return o

def plane(name, w, h, loc, rot, mat, c):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bmesh.ops.scale(bm, vec=(w, h, 1), verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    uv = me.uv_layers.new()
    for li, l in enumerate(me.loops):
        v = me.vertices[l.vertex_index].co; uv.data[li].uv = (v.x / 1.0, v.y / 1.0)
    if mat: me.materials.append(mat)
    o = OB.new(name, me); c.objects.link(o); o.location = loc; o.rotation_euler = rot
    return o

def text(name, s, size, loc, rot, mat, c, extrude=0.002, align='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = s; cu.font = font; cu.size = size; cu.extrude = extrude
    cu.align_x = align; cu.align_y = 'CENTER'
    o = OB.new(name, cu); c.objects.link(o); o.location = loc; o.rotation_euler = rot
    if mat: cu.materials.append(mat)
    return o

def ph_model(pid, c, loc=(0, 0, 0), rz=0.0, scale=1.0, name=None):
    fs = glob.glob(os.path.join(PH, pid, '*.blend'))
    with bpy.data.libraries.load(fs[0], link=False) as (src, dst):
        dst.objects = list(src.objects)
    root = OB.new(name or pid, None); c.objects.link(root)
    for o in dst.objects:
        if o is None: continue
        c.objects.link(o)
        if o.parent is None: o.parent = root
    root.location = loc; root.rotation_euler = (0, 0, math.radians(rz)); root.scale = (scale,) * 3
    return root

def glb_model(fn, c, target, axis='max', loc=(0, 0, 0), rz=0.0, name=None):
    root, ms = import_glb(os.path.join(GLB, fn), c, name or fn, target_size=target, axis=axis)
    root.location = Vector(root.location) + Vector(loc)
    root.rotation_euler = (0, 0, math.radians(rz))
    return root, ms

# ---------------------------------------------------------------- materials
M = {}
M['plank'] = pbr('OakPanel', f'{PH}/wood_planks', scale=1.2, tint='#B97A45', tint_fac=0.25)
M['floorC'] = pbr('CourtFloor', f'{PH}/dark_wooden_planks', scale=0.6, rough_mul=0.8)
M['plasterC'] = pbr('CourtPlaster', f'{PH}/painted_plaster_wall', scale=0.7, tint='#8FC7C9', tint_fac=0.85, coord='Object')
M['cellWallLo'] = pbr('CellWallLow', f'{PH}/painted_plaster_wall', scale=0.8, tint='#3E8E92', tint_fac=0.92, coord='Object')
M['cellWallHi'] = pbr('CellWallHigh', f'{PH}/painted_plaster_wall', scale=0.8, tint='#B9DCD8', tint_fac=0.85, coord='Object')
M['cellFloor'] = pbr('CellFloor', f'{PH}/concrete_floor_worn_001', scale=0.45, coord='Object')
M['brick'] = pbr('CorridorBrick', f'{PH}/brick_wall_10', scale=0.5, tint='#E9E1CF', tint_fac=0.7, coord='Object')
M['corFloor'] = pbr('CorridorFloor', f'{PH}/laminate_floor_02', scale=0.5, tint='#C9C2B4', tint_fac=0.4, coord='Object')
M['ceiling'] = mat_basic('Ceiling', '#E8EEEC', 0.8)
M['steel'] = mat_basic('Steel', '#8D969B', 0.32, 0.95)
M['bars'] = mat_basic('BarsPaint', '#2F4E57', 0.38, 0.6)
M['brass'] = mat_basic('Brass', '#C99A3E', 0.25, 1.0)
M['leather'] = mat_basic('Leather', '#5B1E18', 0.45)
M['fabricNavy'] = mat_basic('FlagNavy', '#1F3A73', 0.7)
M['fabricRed'] = mat_basic('FlagRed', '#9A2228', 0.7)
M['paper'] = mat_basic('Paper', '#F2EEE2', 0.7)
M['blanket'] = pbr('Blanket', f'{PH}/painted_plaster_wall', scale=3.0, tint='#6E7A86', tint_fac=1.0, rough_mul=1.3, bump=0.6, bright=0.8)
M['mattress'] = mat_basic('Mattress', '#D8D2C2', 0.85)
M['pillow'] = mat_basic('Pillow', '#F1EEE6', 0.8)
M['slate'] = mat_basic('BoardSlate', '#1E2A30', 0.55)
M['chalk'] = mat_basic('Chalk', '#E9EEE8', 0.9)
M['cream'] = mat_basic('Cream', '#E6DFC8', 0.6)
M['glassWin'] = emit_mat('WindowGlow', '#DDF2FF', 7.0)
M['sky'] = emit_mat('CellSky', '#8FD0EE', 2.2)
M['towel'] = mat_basic('Towel', '#C9683A', 0.9)
M['soap'] = mat_basic('Soap', '#E8D9A8', 0.4)
M['noticeCork'] = mat_basic('Cork', '#A9784A', 0.9)
M['red'] = mat_basic('RedPaint', '#B8231F', 0.4)
M['black'] = mat_basic('BlackGloss', '#15171A', 0.3)
M['white'] = mat_basic('WhitePaint', '#EDEDEA', 0.4)
M['cardInk'] = mat_basic('CardInk', '#0E2233', 0.5)

# ================================================================ COURTROOM (x -5..5, y -3..9, z 0..4.2)
CR = C_CRT
box('C_Floor', (10, 12, 0.1), (0, 3, -0.05), M['floorC'], CR, 0)
box('C_Ceiling', (10, 12, 0.1), (0, 3, 4.25), M['ceiling'], CR, 0)
for nm, sz, lo in (('C_WallBack', (10, 0.2, 4.2), (0, 9.1, 2.1)), ('C_WallFront', (10, 0.2, 4.2), (0, -3.1, 2.1)),
                   ('C_WallL', (0.2, 12, 4.2), (-5.1, 3, 2.1)), ('C_WallR', (0.2, 12, 4.2), (5.1, 3, 2.1))):
    box(nm, sz, lo, M['plasterC'], CR, 0)
# oak wainscot 0..1.3 m on every wall, with a moulding rail
for nm, sz, lo in (('C_PanBack', (10, 0.05, 1.3), (0, 8.98, 0.65)), ('C_PanFront', (10, 0.05, 1.3), (0, -2.98, 0.65)),
                   ('C_PanL', (0.05, 12, 1.3), (-4.98, 3, 0.65)), ('C_PanR', (0.05, 12, 1.3), (4.98, 3, 0.65))):
    box(nm, sz, lo, M['plank'], CR, 0.004)
    rail = box(nm + 'Rail', (sz[0] + 0.02 if sz[0] > 1 else 0.09, sz[1] + 0.02 if sz[1] > 1 else 0.09, 0.07), (lo[0], lo[1], 1.33), M['plank'], CR, 0.01)
# tall oak panelling behind the judge (back wall, x -3..3) up to 3.2 m with vertical pilasters
box('C_JudgeWall', (6.2, 0.08, 3.2), (0, 8.94, 1.6), M['plank'], CR, 0.006)
for x in (-3.0, -1.5, 1.5, 3.0):
    box('C_Pilaster', (0.2, 0.12, 3.25), (x, 8.86, 1.62), M['plank'], CR, 0.012)
box('C_Cornice', (6.6, 0.22, 0.16), (0, 8.86, 3.25), M['plank'], CR, 0.02)
# windows on the left wall: bright daylight panes with oak frames
for y in (0.5, 3.5, 6.5):
    plane('C_WinGlow', 1.2, 2.0, (-4.99, y, 2.4), (math.radians(90), 0, math.radians(90)), M['glassWin'], CR)
    for dz in (-1.02, 1.02):
        box('C_WinFrameH', (0.12, 1.36, 0.1), (-4.95, y, 2.4 + dz), M['plank'], CR, 0.01)
    for dy in (-0.62, 0.0, 0.62):
        box('C_WinFrameV', (0.12, 0.08 if dy == 0 else 0.1, 2.1), (-4.95, y + dy, 2.4), M['plank'], CR, 0.01)
    box('C_WinMull', (0.1, 1.24, 0.05), (-4.95, y, 2.75), M['plank'], CR, 0.005)
# judge's platform + bench
box('C_Platform', (5.6, 2.6, 0.45), (0, 7.7, 0.225), M['plank'], CR, 0.01)
box('C_PlatStep', (2.0, 0.35, 0.22), (2.2, 6.25, 0.11), M['plank'], CR, 0.008)
BENCH_TOP = 1.40
box('C_BenchFront', (4.4, 0.12, BENCH_TOP - 0.06), (0, 6.42, (BENCH_TOP - 0.06) / 2), M['plank'], CR, 0.008)
for x in (-2.15, -1.05, 0.0, 1.05, 2.15):
    box('C_BenchPanel', (0.16 if abs(x) > 2 else 0.1, 0.06, BENCH_TOP - 0.2), (x, 6.35, (BENCH_TOP - 0.06) / 2), M['plank'], CR, 0.01)
box('C_BenchMould', (4.5, 0.18, 0.08), (0, 6.42, 0.06), M['plank'], CR, 0.01)
box('C_BenchTop', (4.6, 0.82, 0.06), (0, 6.78, BENCH_TOP - 0.03), M['plank'], CR, 0.012)
box('C_BenchSideL', (0.1, 0.8, BENCH_TOP - 0.45), (-2.25, 6.8, 0.45 + (BENCH_TOP - 0.45) / 2), M['plank'], CR, 0.006)
box('C_BenchSideR', (0.1, 0.8, BENCH_TOP - 0.45), (2.25, 6.8, 0.45 + (BENCH_TOP - 0.45) / 2), M['plank'], CR, 0.006)
cyl('C_BrassRail', 0.012, 4.4, (0, 6.38, BENCH_TOP + 0.06), M['brass'], CR, rot=(0, math.radians(90), 0))
for x in (-2.1, -1.0, 0.0, 1.0, 2.1):
    cyl('C_RailPost', 0.008, 0.07, (x, 6.38, BENCH_TOP + 0.03), M['brass'], CR)
text('C_Nameplate', 'THE HON. JUDGE', 0.055, (0, 6.355, 1.18), (math.radians(90), 0, 0), M['brass'], CR, 0.004)
box('C_NameBack', (0.68, 0.015, 0.1), (0, 6.362, 1.18), M['black'], CR, 0.003)
# judge's high-backed leather chair
box('C_ChairSeat', (0.62, 0.58, 0.1), (0, 7.55, 0.45 + 0.48), M['leather'], CR, 0.03)
box('C_ChairBack', (0.66, 0.12, 1.15), (0, 7.88, 0.45 + 1.05), M['leather'], CR, 0.04)
for x in (-0.3, 0.3):
    box('C_ChairArm', (0.08, 0.5, 0.06), (x, 7.6, 0.45 + 0.72), M['leather'], CR, 0.02)
cyl('C_ChairPost', 0.035, 0.42, (0, 7.6, 0.45 + 0.22), M['steel'], CR)
# court seal plaque (generic scales emblem) behind the judge
sealbg = cyl('C_Seal', 0.42, 0.04, (0, 8.86, 2.55), M['brass'], CR, rot=(math.radians(90), 0, 0), verts=48, bev=0.01)
cyl('C_SealInner', 0.35, 0.05, (0, 8.85, 2.55), M['fabricNavy'], CR, rot=(math.radians(90), 0, 0), verts=48)
cyl('C_ScalePost', 0.012, 0.36, (0, 8.82, 2.52), M['brass'], CR)
cyl('C_ScaleBeam', 0.009, 0.42, (0, 8.82, 2.69), M['brass'], CR, rot=(0, math.radians(90), 0))
for x in (-0.19, 0.19):
    cyl('C_ScalePan', 0.07, 0.012, (x, 8.82, 2.5), M['brass'], CR, verts=24)
    for dx in (-0.05, 0.05):
        cyl('C_ScaleCord', 0.002, 0.2, (x + dx * 0.6, 8.82, 2.6), M['brass'], CR, rot=(0, math.radians(-14 if dx < 0 else 14), 0), verts=6)
text('C_SealText', 'SUPERIOR COURT', 0.05, (0, 8.82, 2.25), (math.radians(90), 0, 0), M['brass'], CR, 0.003)
# flags on poles either side of the bench (plain colour banners, gentle folds)
def flag(x, mat):
    cyl('C_FlagPole', 0.018, 2.7, (x, 8.6, 0.45 + 1.35), M['brass'], CR)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.04, location=(x, 8.6, 0.45 + 2.74)); s = bpy.context.object; link_to(s, CR); s.data.materials.append(M['brass'])
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=24, y_segments=20, size=0.5)
    for v in bm.verts:
        u = v.co.x + 0.5; w = v.co.y + 0.5
        v.co = Vector((0.03 * math.sin(u * 12 + w * 2) * (0.3 + u), u * 0.75, w * 1.1))
    me = bpy.data.meshes.new('Flag'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat); o = OB.new('C_Flag', me); CR.objects.link(o); o.location = (x, 8.58, 0.45 + 1.55)
    o.rotation_euler = (0, 0, math.radians(-120 if x < 0 else -60)); o.modifiers.new('S', 'SOLIDIFY').thickness = 0.004
flag(-2.7, M['fabricNavy']); flag(2.7, M['fabricRed'])
# bench props: gavel + sound block, books, jug + glass, microphone, files, lamp, glasses
GAVEL, gms = glb_model('gavel.glb', CR, 0.30, loc=(0, 0, 0), name='GavelImport')
SOUNDBLOCK = cyl('C_SoundBlock', 0.07, 0.035, (0.42, 6.72, BENCH_TOP + 0.0175), M['plank'], CR, verts=32, bev=0.006)
SOUNDBLOCK.name = 'SoundBlock'
bk = ph_model('book_encyclopedia_set_01', CR, (-1.55, 6.82, BENCH_TOP), 180, 0.9, 'C_Books')
ph_model('jug_01', CR, (-0.95, 6.9, BENCH_TOP), 20, 1.0, 'C_Jug')
ph_model('binder_notebook', CR, (-0.45, 6.75, BENCH_TOP), 175, 1.0, 'C_Binder')
ph_model('office_notepads', CR, (0.95, 6.8, BENCH_TOP), 190, 1.0, 'C_Notepads')
ph_model('stationery_supplies', CR, (1.5, 6.88, BENCH_TOP), 160, 1.0, 'C_Stationery')
ph_model('round_spectacles', CR, (0.75, 6.62, BENCH_TOP + 0.005), 200, 1.0, 'C_Specs')
cyl('C_MicBase', 0.05, 0.02, (0.55, 6.95, BENCH_TOP + 0.01), M['black'], CR, verts=24)
cyl('C_MicStem', 0.006, 0.3, (0.55, 6.87, BENCH_TOP + 0.16), M['black'], CR, rot=(math.radians(-28), 0, 0), verts=8)
cyl('C_MicHead', 0.016, 0.06, (0.55, 6.8, BENCH_TOP + 0.3), M['black'], CR, rot=(math.radians(-60), 0, 0), verts=16)
for k in range(5):
    box('C_File', (0.24, 0.32, 0.012), (1.2 + rnd.uniform(-0.02, 0.02), 6.65, BENCH_TOP + 0.006 + k * 0.013), [M['paper'], M['cream']][k % 2], CR, 0.002, rot=(0, 0, rnd.uniform(-0.1, 0.1)))
# defendant's table + chair, the bar rail, benches, wall clock, plant, picture
dt_ = ph_model('WoodenTable_02', CR, (0, 2.35, 0), 0, 1.0, 'C_DefTable'); dt_.scale = (1.15, 1.0, 1.80)   # coffee-table asset raised to desk height (0.75 m)
DEF_CHAIR = ph_model('WoodenChair_01', CR, (0, 1.55, 0), 180, 1.0, 'C_DefChair')
ph_model('decorative_book_set_01', CR, (-0.78, 2.62, 0.752), 0, 0.8, 'C_DefBooks')
for k in range(3):
    box('C_DefPaper', (0.21, 0.297, 0.004), (-0.42 - k * 0.03, 2.40, 0.754 + k * 0.004), M['paper'], CR, 0.001, rot=(0, 0, rnd.uniform(-0.2, 0.2)))
box('C_BarRail', (6.0, 0.08, 0.08), (0, 0.55, 0.95), M['plank'], CR, 0.015)
box('C_BarBase', (6.0, 0.12, 0.1), (0, 0.55, 0.05), M['plank'], CR, 0.01)
for x in [-2.9 + 0.29 * k for k in range(21)]:
    if abs(x) < 0.5: continue
    cyl('C_Baluster', 0.022, 0.84, (x, 0.55, 0.52), M['plank'], CR, verts=12)
for y in (-0.6, -1.8):
    ph_model('painted_wooden_bench', CR, (-1.6, y, 0), 0, 1.0, 'C_PubBench')
    ph_model('painted_wooden_bench', CR, (1.6, y, 0), 0, 1.0, 'C_PubBench')
ph_model('wall_clock', CR, (4.95, 4.5, 2.9), 90, 1.0, 'C_Clock')
ph_model('potted_plant_02', CR, (-4.4, 8.4, 0.45), 0, 1.0, 'C_Plant')
ph_model('fancy_picture_frame_01', CR, (4.95, 1.5, 2.3), 90, 1.4, 'C_Picture')
ph_model('metal_trash_can', CR, (2.7, 2.6, 0), 0, 0.9, 'C_Trash')

# ================================================================ CELL (x 28.4..31.6, y 0..4, z 0..3)
CX0, CX1, CY0, CY1, CH = 28.4, 31.6, 0.0, 4.0, 3.0
CEL = C_CELL
box('Cell_Floor', (CX1 - CX0 + 0.4, CY1 - CY0 + 0.2, 0.1), ((CX0 + CX1) / 2, (CY0 + CY1) / 2 + 0.1, -0.05), M['cellFloor'], CEL, 0)
box('Cell_Ceiling', (CX1 - CX0 + 0.4, CY1 - CY0 + 0.4, 0.1), ((CX0 + CX1) / 2, (CY0 + CY1) / 2, CH + 0.05), M['ceiling'], CEL, 0)
def wall2(nm, sz, lo):   # two-tone prison paint: dark teal below 1.2 m, pale above, with a stripe
    lo_h = 1.2
    if sz[2] > lo_h:
        box(nm + 'Lo', (sz[0], sz[1], lo_h), (lo[0], lo[1], lo_h / 2), M['cellWallLo'], CEL, 0)
        box(nm + 'Hi', (sz[0], sz[1], sz[2] - lo_h), (lo[0], lo[1], lo_h + (sz[2] - lo_h) / 2), M['cellWallHi'], CEL, 0)
wall2('Cell_WallBack', (CX1 - CX0 + 0.4, 0.2, CH), ((CX0 + CX1) / 2, CY1 + 0.1, 0))
# left wall with the high window opening (y 1.55..2.45, z 2.05..2.65)
wall2('Cell_WallL_a', (0.2, 1.55, CH), (CX0 - 0.1, 0.775, 0))
wall2('Cell_WallL_b', (0.2, CY1 - 2.45, CH), (CX0 - 0.1, 2.45 + (CY1 - 2.45) / 2, 0))
box('Cell_WallL_lo', (0.2, 0.9, 2.05), (CX0 - 0.1, 2.0, 2.05 / 2), M['cellWallHi'], CEL, 0)
box('Cell_WallL_loDark', (0.21, 0.9, 1.2), (CX0 - 0.1, 2.0, 0.6), M['cellWallLo'], CEL, 0)
box('Cell_WallL_hi', (0.2, 0.9, CH - 2.65), (CX0 - 0.1, 2.0, 2.65 + (CH - 2.65) / 2), M['cellWallHi'], CEL, 0)
plane('Cell_WinSky', 1.4, 1.0, (CX0 - 0.35, 2.0, 2.35), (math.radians(90), 0, math.radians(90)), M['sky'], CEL)
for y in (1.7, 1.85, 2.0, 2.15, 2.3):
    cyl('Cell_WinBar', 0.012, 0.62, (CX0 - 0.05, y, 2.35), M['bars'], CEL, verts=10)
wall2('Cell_WallR', (0.2, CY1 - CY0, CH), (CX1 + 0.1, (CY0 + CY1) / 2, 0))
for z in (1.19, 1.21):
    box('Cell_Stripe', (0.012, CY1 - CY0, 0.04), (CX1 - 0.005, 2.0, 1.2), M['bars'], CEL, 0)
box('Cell_StripeB', (CX1 - CX0, 0.012, 0.04), ((CX0 + CX1) / 2, CY1 - 0.005, 1.2), M['bars'], CEL, 0)
box('Cell_StripeL', (0.012, CY1 - CY0, 0.04), (CX0 + 0.005, 2.0, 1.2), M['bars'], CEL, 0)
# barred front at y=0: fixed bars x 28.4..30.55, door x 30.6..31.4 (hinge at 31.4, swings out to -Y), post to 31.6
BARS = []
def bar_panel(name, x0, x1, parent=None, off=Vector((0, 0, 0))):
    n = int((x1 - x0) / 0.13)
    objs = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        objs.append(cyl(name + 'V', 0.016, CH - 0.02, Vector((x, 0, CH / 2)) - off, M['bars'], CEL, verts=12))
    for z in (0.12, 1.05, 2.0, CH - 0.06):
        objs.append(box(name + 'H', (x1 - x0 + 0.03, 0.05, 0.035), Vector(((x0 + x1) / 2, 0, z)) - off, M['bars'], CEL, 0.006))
    for o in objs:
        if parent: o.parent = parent
    return objs
BARS += bar_panel('Cell_Bar', CX0 + 0.02, 30.52)
DOOR_PIV = OB.new('CellDoorPivot', None); CEL.objects.link(DOOR_PIV); DOOR_PIV.location = (31.4, 0, 0)
DOOR = bar_panel('Cell_Door', 30.6, 31.38, DOOR_PIV, Vector((31.4, 0, 0)))
box('Cell_DoorLockPlate', (0.16, 0.07, 0.24), (30.66 - 31.4, 0, 1.05), M['steel'], CEL, 0.01).parent = DOOR_PIV
box('Cell_DoorPost', (0.1, 0.1, CH), (30.56, 0, CH / 2), M['bars'], CEL, 0.008)
box('Cell_DoorPostR', (0.2, 0.12, CH), (31.5, 0, CH / 2), M['bars'], CEL, 0.008)
box('Cell_Lintel', (CX1 - CX0, 0.14, 0.12), ((CX0 + CX1) / 2, 0, CH - 0.03), M['bars'], CEL, 0.01)
# cot along the back wall (Sketchfab metal bed frame) + mattress, pillow, blanket
COT_C = Vector((29.85, 3.52, 0))
cot, cms = glb_model('bed.glb', CEL, 1.98, axis='max', name='CotImport')
# orient the long side along X
bpy.context.view_layer.update()
pts = [o.matrix_world @ Vector(c) for o in cms for c in o.bound_box]
dx = max(p.x for p in pts) - min(p.x for p in pts); dy = max(p.y for p in pts) - min(p.y for p in pts)
if dy > dx: cot.rotation_euler = (0, 0, math.radians(90))
bpy.context.view_layer.update()
pts = [o.matrix_world @ Vector(c) for o in cms for c in o.bound_box]
c0 = Vector(((max(p.x for p in pts) + min(p.x for p in pts)) / 2, (max(p.y for p in pts) + min(p.y for p in pts)) / 2, min(p.z for p in pts)))
cot.location = Vector(cot.location) + COT_C - c0
bpy.context.view_layer.update()
pts = [o.matrix_world @ Vector(c) for o in cms for c in o.bound_box]
print('COT BB', min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts), max(p.y for p in pts), max(p.z for p in pts))
COT_W = max(p.y for p in pts) - min(p.y for p in pts)
MAT_TOP = 0.50
mat_ = box('Cot_Mattress', (1.9, min(0.82, COT_W - 0.06), 0.13), (COT_C.x, COT_C.y, MAT_TOP - 0.065), M['mattress'], CEL, 0.04)
mat_.modifiers.new('Sub', 'SUBSURF').levels = 1
PILLOW = box('Cot_Pillow', (0.36, 0.56, 0.12), (COT_C.x - 0.72, COT_C.y, MAT_TOP + 0.05), M['pillow'], CEL, 0.04)
PILLOW.modifiers.new('Sub', 'SUBSURF').levels = 2
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=40, y_segments=24, size=0.5)
for v in bm.verts:
    u, w = v.co.x, v.co.y
    v.co = Vector((u * 1.05, w * 1.02, 0.012 * math.sin(u * 23) * math.cos(w * 11) - 0.12 * max(0, abs(w) - 0.42) * 2.4))
me = bpy.data.meshes.new('Blanket'); bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
uvl = me.uv_layers.new()
for li, l in enumerate(me.loops):
    vv = me.vertices[l.vertex_index].co; uvl.data[li].uv = (vv.x, vv.y)
me.materials.append(M['blanket']); BLANKET = OB.new('Cot_Blanket', me); CEL.objects.link(BLANKET)
BLANKET.location = (COT_C.x + 0.32, COT_C.y, MAT_TOP + 0.012); BLANKET.modifiers.new('S', 'SOLIDIFY').thickness = 0.012
# steel toilet + sink combo in the front-right corner
TS = Vector((31.3, 3.6, 0))
box('Cell_ToiletBack', (0.32, 0.5, 1.0), TS + Vector((0.12, 0, 0.5)), M['steel'], CEL, 0.03)
cyl('Cell_ToiletBowl', 0.2, 0.38, TS + Vector((-0.12, 0, 0.19)), M['steel'], CEL, verts=32, bev=0.01)
cyl('Cell_ToiletRim', 0.21, 0.04, TS + Vector((-0.12, 0, 0.4)), M['steel'], CEL, verts=32, bev=0.01)
cyl('Cell_SinkBowl', 0.16, 0.1, TS + Vector((0.05, 0, 0.95)), M['steel'], CEL, verts=32, bev=0.01)
cyl('Cell_Tap', 0.012, 0.08, TS + Vector((0.2, 0, 1.06)), M['steel'], CEL, rot=(0, math.radians(70), 0), verts=10)
# shelf on the right wall with the tray, cup, spoon, book, soap, toothbrush cup; towel on a hook
SH = Vector((28.55, 0.95, 1.45))     # on the left wall, by the door side
box('Cell_Shelf', (0.26, 0.9, 0.035), SH, M['steel'], CEL, 0.006)
for dy in (-0.38, 0.38):
    box('Cell_ShelfBracket', (0.22, 0.02, 0.14), SH + Vector((-0.02, dy, -0.08)), M['steel'], CEL, 0.004)
tray, _ = glb_model('tray.glb', CEL, 0.36, name='TrayImport') if os.path.exists(os.path.join(GLB, 'tray.glb')) else (None, None)
if tray: tray.location = Vector(tray.location) + SH + Vector((0.02, 0.15, 0.02))
ph_model('metal_jug', CEL, SH + Vector((-0.02, -0.25, 0.018)), 0, 0.7, 'Cell_Cup')
ph_model('wooden_spoon', CEL, SH + Vector((-0.03, 0.18, 0.04)), 90, 0.8, 'Cell_Spoon')
ph_model('decorative_book_set_01', CEL, SH + Vector((0.0, -0.05, 0.018)), 90, 0.6, 'Cell_Books')
box('Cell_Soap', (0.07, 0.05, 0.025), SH + Vector((0.0, 0.38, 0.03)), M['soap'], CEL, 0.008)
box('Cell_Towel', (0.03, 0.34, 0.5), (31.57, 2.75, 1.1), M['towel'], CEL, 0.012)
cyl('Cell_TowelHook', 0.01, 0.06, (31.57, 2.75, 1.36), M['steel'], CEL, rot=(0, math.radians(90), 0))
ph_model('metal_stool_01', CEL, (28.85, 1.6, 0), 30, 1.0, 'Cell_Stool')
ph_model('wooden_bucket_01', CEL, (28.75, 0.4, 0), 0, 0.85, 'Cell_Bucket')
ph_model('industrial_wall_lamp', CEL, (CX1 - 0.02, 0.6, 2.4), 90, 1.0, 'Cell_WallLamp')
for z, r in ((2.82, 0.035), (2.72, 0.022)):      # pipe run along the back wall under the ceiling, with brackets
    cyl('Cell_Pipe', r, CX1 - CX0, ((CX0 + CX1) / 2, CY1 - 0.09, z), M['steel'], CEL, rot=(0, math.radians(90), 0), verts=16)
for x in (28.8, 29.8, 30.8):
    box('Cell_PipeBracket', (0.03, 0.12, 0.16), (x, CY1 - 0.06, 2.77), M['steel'], CEL, 0.004)
box('Cell_Vent', (0.4, 0.02, 0.25), (31.0, CY1 - 0.01, 2.7), M['steel'], CEL, 0.005)
for k in range(6):
    box('Cell_VentSlat', (0.36, 0.03, 0.012), (31.0, CY1 - 0.025, 2.6 + k * 0.04), M['steel'], CEL, 0.002)
box('Cell_Drain', (0.16, 0.16, 0.004), (30.4, 1.4, 0.002), M['steel'], CEL, 0.002)
# chalk tally marks on the left wall (right of the window, at seated eye height)
for g in range(4):
    for k in range(5):
        if k < 4:
            box('Cell_Tally', (0.004, 0.008, 0.16), (CX0 + 0.003, 2.85 + g * 0.16 + k * 0.025, 1.55), M['chalk'], CEL, 0)
        else:
            box('Cell_Tally', (0.004, 0.008, 0.18), (CX0 + 0.003, 2.85 + g * 0.16 + 0.04, 1.55), M['chalk'], CEL, 0, rot=(math.radians(55), 0, 0))
for k in range(3):   # papers pinned beside the door
    box('Cell_Paper', (0.003, 0.21, 0.29), (CX1 - 0.006, 0.35 + k * 0.05, 1.7 - k * 0.05), M['paper'], CEL, 0, rot=(math.radians(rnd.uniform(-6, 6)), 0, 0))

# ---------------------------------------------------------------- CALENDAR BOARD on the back wall above the cot
CAL_C = Vector((29.85, CY1 - 0.04, 1.95))
box('Cal_Board', (1.84, 0.04, 0.92), CAL_C, M['slate'], C_CAL, 0.012)
for dz in (-0.48, 0.48):
    box('Cal_FrameH', (1.92, 0.06, 0.05), CAL_C + Vector((0, -0.01, dz)), M['plank'], C_CAL, 0.01)
for dx in (-0.94, 0.94):
    box('Cal_FrameV', (0.05, 0.06, 1.0), CAL_C + Vector((dx, -0.01, 0)), M['plank'], C_CAL, 0.01)
box('Cal_Header', (1.2, 0.02, 0.11), CAL_C + Vector((0, -0.035, 0.36)), M['brass'], C_CAL, 0.005)
text('Cal_HeaderText', 'DA KRAS FILMS · WEEK PLANNER', 0.052, CAL_C + Vector((0, -0.048, 0.36)), (math.radians(90), 0, 0), M['black'], C_CAL, 0.002)
DAYS = ['MON', 'TUE', 'WED', 'THU', 'FRI']
CARD_W, CARD_H = 0.3, 0.52
for i, d in enumerate(DAYS):
    x = CAL_C.x + (i - 2) * 0.345
    cpos = Vector((x, CAL_C.y - 0.04, CAL_C.z - 0.07))
    me = bpy.data.meshes.new('Card_' + d); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(CARD_W, 0.012, CARD_H), verts=bm.verts); bm.to_mesh(me); bm.free()
    uv = me.uv_layers.new()
    for li, l in enumerate(me.loops):
        v = me.vertices[l.vertex_index].co; uv.data[li].uv = (v.x / CARD_W + 0.5, v.z / CARD_H + 0.5)
    o = OB.new('Card_' + d, me); C_CAL.objects.link(o); o.location = cpos; bevel_all(o, 0.006, 2)
    t = text('CardText_' + d, d, 0.085, cpos + Vector((0, -0.008, 0.1)), (math.radians(90), 0, 0), M['cardInk'], C_CAL, 0.003)
    t.parent = o; t.location = (0, -0.008, 0.1)
    pin = cyl('CardPin_' + d, 0.012, 0.02, cpos + Vector((0, -0.01, CARD_H / 2 - 0.03)), M['red'], C_CAL, rot=(math.radians(90), 0, 0), verts=12)
    pin.parent = o; pin.location = (0, -0.012, CARD_H / 2 - 0.035)

# ================================================================ CORRIDOR (x 22..38, y -2.6..0)
CO = C_COR
box('Cor_Floor', (26, 2.6, 0.1), (30, -1.3, -0.05), M['corFloor'], CO, 0)
box('Cor_Ceiling', (26, 2.8, 0.1), (30, -1.3, CH + 0.05), M['ceiling'], CO, 0)
box('Cor_WallFar', (26, 0.2, CH), (30, -2.7, CH / 2), M['brick'], CO, 0)
box('Cor_WallFarLo', (26, 0.05, 1.1), (30, -2.58, 0.55), M['cellWallLo'], CO, 0)
box('Cor_EndW', (0.2, 2.8, CH), (17.0, -1.3, CH / 2), M['brick'], CO, 0)
box('Cor_EndE', (0.2, 2.8, CH), (43.0, -1.3, CH / 2), M['brick'], CO, 0)
for xs, xe in ((17.1, 21.0), (21.4, 24.6), (25.0, CX0 - 0.2), (CX1 + 0.2, 35.0), (35.4, 39.0), (39.4, 42.9)):     # neighbouring cells' bars + their walls
    bar_panel('Cor_NBar', xs, xe)
for x in (21.2, 24.8, CX0 - 0.1, CX1 + 0.1, 35.2, 39.2):
    box('Cor_Divider', (0.2, 0.3, CH), (x, 0.0, CH / 2), M['cellWallHi'], CO, 0.01)
for x in (19.5, 24.5, 30.0, 35.5, 40.5):
    ph_model('mounted_fluorescent_lights', CO, (x, -1.3, CH - 0.02), 90, 1.0, 'Cor_Fluor')
ext, _ = glb_model('extinguisher.glb', CO, 0.6, name='ExtImport') if os.path.exists(os.path.join(GLB, 'extinguisher.glb')) else (None, None)
if ext: ext.location = Vector(ext.location) + Vector((27.2, -2.45, 0.35))
box('Cor_Notice', (0.9, 0.03, 0.6), (33.2, -2.58, 1.55), M['noticeCork'], CO, 0.01)
for k in range(5):
    box('Cor_NoticePaper', (0.18 + 0.03 * (k % 2), 0.005, 0.24), (32.9 + k * 0.15, -2.56, 1.55 + 0.06 * ((k % 3) - 1)), [M['paper'], M['cream']][k % 2], CO, 0, rot=(0, math.radians(rnd.uniform(-5, 5)), 0))
ph_model('painted_wooden_bench', CO, (25.5, -2.25, 0), 0, 1.0, 'Cor_Bench')
ph_model('security_camera_01', CO, (36.5, -2.5, 2.7), 135, 1.0, 'Cor_SecCam')
ph_model('plastic_bottle_gallon', CO, (34.6, -2.4, 0), 0, 1.0, 'Cor_Bottle')
for x, nm in ((19.1, 'C-09'), (23.0, 'C-10'), (26.6, 'C-11'), (30.0, 'C-12'), (33.4, 'C-13'), (37.2, 'C-14')):
    box('Cor_NumPlate', (0.3, 0.02, 0.13), (x, -0.12, 2.6), M['cream'], CO, 0.004)
    text('Cor_Num', nm, 0.08, (x, -0.135, 2.6), (math.radians(90), 0, 0), M['black'], CO, 0.002)

# ================================================================ LIB collection (hidden library) for the film stage
coll('LIB')
sc['CAL_C'] = list(CAL_C); sc['COT_C'] = list(COT_C); sc['MAT_TOP'] = MAT_TOP; sc['BENCH_TOP'] = BENCH_TOP
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SET_SAVED', OUT)
