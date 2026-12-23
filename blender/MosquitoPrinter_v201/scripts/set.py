"""MosquitoPrinter v201 stage 1: sets.  blender -b --factory-startup --python set.py -- ASSETS_DIR OUT.blend
LAB (real scale, metres, at the origin) + the procedural micro-printer, and five macro stages far apart (1 mm real = 0.1 m):
SKIN (hook bite), SCOPE (specimen under the microscope), CY (cyan tube stage), BORE (inside the tube), LEAF (live mosquito)."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from hlib import *
from mlib import *
A = sys.argv[sys.argv.index('--') + 1:]
AS, OUT = os.path.abspath(A[0]), os.path.abspath(A[1])
PH, GL = f'{AS}/ph', f'{AS}/glb'
BRAND = os.path.join(HERE, '..', '..', 'assets', 'brand')
rnd = random.Random(26)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'
sc.render.resolution_x, sc.render.resolution_y, sc.render.fps = 1080, 1920, 60
OB = bpy.data.objects
STAGE = {'LAB': Vector((0, 0, 0)), 'SKIN': Vector((0, -200, 0)), 'SCOPE': Vector((200, 0, 0)), 'CY': Vector((400, 0, 0)),
         'BORE': Vector((600, 0, 0)), 'LEAF': Vector((800, 0, 0))}
for k, v in STAGE.items(): sc['ST_' + k] = list(v)

# ================================================================== world (soft interior HDRI, low; key lights do the work)
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
Nw = w.node_tree.nodes; Lw = w.node_tree.links
env = Nw.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(f'{PH}/hdri/hospital_room_2k.hdr')
Lw.new(env.outputs[0], Nw['Background'].inputs['Color']); Nw['Background'].inputs['Strength'].default_value = 0.35

# ================================================================== LAB
C_LAB = coll('LAB')
M_FLOOR = pbr('Terrazzo', f'{PH}/terrazzo_tiles', scale=1.2, rough_mul=0.7)
M_WALL = pbr('TealPlaster', f'{PH}/blue_plaster_wall', scale=1.5, tint='#3FB3B0', tint_fac=0.55, bright=1.05)
M_TILEW = pbr('WallTiles', f'{PH}/square_tiled_wall', scale=2.0, tint='#9FE0DC', tint_fac=0.35)
M_CEIL = mat_basic('Ceiling', '#E9EEF0', 0.8)
WALL_Y, WALL_X = 1.30, 3.6
box('Floor', (9.0, 8.0, 0.1), (0, -1.5, -0.05), M_FLOOR, C_LAB, bev=0)
box('Ceiling', (9.0, 8.0, 0.1), (0, -1.5, 3.05), M_CEIL, C_LAB, bev=0)
# back wall with a window at x -3.0..-2.1 (left of the benches), tiles band behind the benches
WIN = (-3.15, -2.05, 1.05, 2.35)          # x0 x1 z0 z1
box('WallB_main', (WALL_X - WIN[1] + WALL_X, 0.12, 3.0), ((WIN[1] + WALL_X) / 2 - 0.0, WALL_Y + 0.06, 1.5), M_WALL, C_LAB, bev=0)
OB['WallB_main'].scale.x = 1; OB['WallB_main'].dimensions = (WALL_X - WIN[1], 0.12, 3.0); OB['WallB_main'].location.x = (WIN[1] + WALL_X) / 2
box('WallB_left', (WIN[0] + WALL_X, 0.12, 3.0), ((-WALL_X + WIN[0]) / 2, WALL_Y + 0.06, 1.5), M_WALL, C_LAB, bev=0)
box('WallB_below', (WIN[1] - WIN[0], 0.12, WIN[2]), ((WIN[0] + WIN[1]) / 2, WALL_Y + 0.06, WIN[2] / 2), M_WALL, C_LAB, bev=0)
box('WallB_above', (WIN[1] - WIN[0], 0.12, 3.0 - WIN[3]), ((WIN[0] + WIN[1]) / 2, WALL_Y + 0.06, (3.0 + WIN[3]) / 2), M_WALL, C_LAB, bev=0)
box('TileBand', (2 * WALL_X - (WIN[1] + WALL_X) + 5.6, 0.01, 0.62), (0.9, WALL_Y - 0.005, 1.25), M_TILEW, C_LAB, bev=0)
OB['TileBand'].dimensions = (WALL_X - WIN[1] - 0.05, 0.01, 0.62); OB['TileBand'].location.x = (WIN[1] + WALL_X) / 2
box('WallL', (0.12, 8.0, 3.0), (-WALL_X - 0.06, -1.5, 1.5), M_WALL, C_LAB, bev=0)
box('WallR', (0.12, 8.0, 3.0), (WALL_X + 0.06, -1.5, 1.5), M_WALL, C_LAB, bev=0)
box('WallF', (9.0, 0.12, 3.0), (0, -5.0, 1.5), M_WALL, C_LAB, bev=0)
M_FRAME = mat_basic('WinFrame', '#F2F2F0', 0.35)
for nm, sz, lc in (('WinFrameL', (0.06, 0.14, WIN[3] - WIN[2]), (WIN[0] + 0.03, WALL_Y + 0.02, (WIN[2] + WIN[3]) / 2)),
                   ('WinFrameR', (0.06, 0.14, WIN[3] - WIN[2]), (WIN[1] - 0.03, WALL_Y + 0.02, (WIN[2] + WIN[3]) / 2)),
                   ('WinFrameT', (WIN[1] - WIN[0], 0.14, 0.06), ((WIN[0] + WIN[1]) / 2, WALL_Y + 0.02, WIN[3] - 0.03)),
                   ('WinFrameB', (WIN[1] - WIN[0] + 0.1, 0.24, 0.05), ((WIN[0] + WIN[1]) / 2, WALL_Y - 0.02, WIN[2] + 0.025)),
                   ('WinFrameM', (0.04, 0.1, WIN[3] - WIN[2]), ((WIN[0] + WIN[1]) / 2, WALL_Y + 0.02, (WIN[2] + WIN[3]) / 2))):
    box(nm, sz, lc, M_FRAME, C_LAB, bev=0.006)
# sky outside the window: #2CD3D9 high -> #B8D8E0 low (no clouds), plus a few far tree silhouettes out of focus
M_SKY = bpy.data.materials.new('WindowSky'); M_SKY.use_nodes = True
Ns = M_SKY.node_tree.nodes; Ls = M_SKY.node_tree.links
for n in list(Ns):
    if n.type == 'BSDF_PRINCIPLED': Ns.remove(n)
tcs = Ns.new('ShaderNodeTexCoord'); sxs = Ns.new('ShaderNodeSeparateXYZ'); Ls.new(tcs.outputs['Generated'], sxs.inputs[0])
crs = Ns.new('ShaderNodeValToRGB'); crs.color_ramp.elements[0].color = (*srgb('#B8D8E0'), 1); crs.color_ramp.elements[1].color = (*srgb('#2CD3D9'), 1)
crs.color_ramp.elements[0].position = 0.25; crs.color_ramp.elements[1].position = 0.85
Ls.new(sxs.outputs['Z'], crs.inputs['Fac']); es = Ns.new('ShaderNodeEmission'); es.inputs['Strength'].default_value = 2.2
Ls.new(crs.outputs['Color'], es.inputs['Color']); Ls.new(es.outputs[0], Ns['Material Output'].inputs[0])
sky = box('WindowSky', (3.0, 0.02, 2.6), ((WIN[0] + WIN[1]) / 2, WALL_Y + 1.6, 1.7), M_SKY, C_LAB, bev=0)
sky.visible_shadow = False
# ceiling light panels (emissive) + the matching area lights
M_PANEL = emit_mat('CeilPanel', '#FFFDF8', 9.0)
for i, (x, y) in enumerate(((-1.4, -0.4), (1.4, -0.4), (-1.4, -2.6), (1.4, -2.6))):
    box('CeilPanel%d' % i, (1.2, 0.6, 0.02), (x, y, 2.99), M_PANEL, C_LAB, bev=0)
    area('CeilLight%d' % i, (x, y, 2.9), (x, y, 0), 260, 1.2, C_LAB, '#FFF6EA', 'RECTANGLE', 0.6)
area('WindowLight', ((WIN[0] + WIN[1]) / 2, WALL_Y - 0.1, 1.7), (-1.0, -1.0, 1.0), 120, 1.1, C_LAB, '#CFF4FF', 'RECTANGLE', 1.3)

# benches: two copies of the lab bench (shelf above, cabinets below), backs against the wall
BENCH = {}
for nm, x in (('BenchA', -1.38), ('BenchB', 1.38)):
    r, ms = glb(f'{GL}/labbench.glb', C_LAB, nm, size=2.62, axis='x')
    mn, mx = bbox(ms); r.location.y += (WALL_Y - 0.02) - mx.y; r.location.x += x; bpy.context.view_layer.update()
    BENCH[nm] = (r, ms)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
hit, loc, nrm, idx, ob, mw = sc.ray_cast(dg, Vector((-1.6, 0.6, 2.6)), Vector((0, 0, -1)))
# the shelf is above; cast again from just under the shelf
hits = []
z = 2.6
for _ in range(6):
    h = sc.ray_cast(dg, Vector((-1.95, 0.55, z)), Vector((0, 0, -1)))
    if not h[0]: break
    hits.append((h[1].z, h[4].name)); z = h[1].z - 0.005
print('BENCH_HITS', hits)
TOP = max([zh for zh, n in hits if zh < 1.2] or [0.92])
mnA, mxA = bbox(BENCH['BenchA'][1])
FRONT = mnA.y
sc['BENCH_TOP'] = TOP; sc['BENCH_FRONT'] = FRONT
print('BENCH TOP', TOP, 'FRONT', FRONT)
# bench restyle: teal-mint worktop stays, cabinets warm white

def on_top(root, x, y, rz=0.0):
    root.location = (x, y, TOP + (root.location.z if False else 0)); root.rotation_euler.z = math.radians(rz)
    bpy.context.view_layer.update()

# microscope (white) on bench A, eyepieces toward the front (-Y)
MIC, ms = glb(f'{GL}/microscope.glb', C_LAB, 'Microscope', size=0.42, axis='z')
mn, mx = bbox(ms); print('MIC dims', mx - mn)
place(MIC, Vector((-1.62, FRONT + 0.22, TOP)), 180)
MICM = ms
# monitor behind/right of the microscope
MON, ms = glb(f'{AS}/glb2/monitor.glb', C_LAB, 'Monitor', size=0.56, axis='x')
place(MON, Vector((-0.95, FRONT + 0.50, TOP)), 0)
MONM = ms
# screen insert (live macro image is swapped in film.py; here an emissive plane in front of the monitor screen)
mn, mx = bbox(MONM); print('MON bbox', mn, mx)
M_SCREEN = bpy.data.materials.new('MonitorScreen'); M_SCREEN.use_nodes = True
Nsc = M_SCREEN.node_tree.nodes; Lsc = M_SCREEN.node_tree.links
for n in list(Nsc):
    if n.type == 'BSDF_PRINCIPLED': Nsc.remove(n)
imgs = []
for nm in ('screen_tube.png', 'screen_lattice.png'):
    p_ = os.path.join(HERE, '..', 'textures', nm)
    t_ = Nsc.new('ShaderNodeTexImage'); imgs.append(t_)
    if os.path.exists(p_): t_.image = bpy.data.images.load(p_)
mxs = Nsc.new('ShaderNodeMix'); mxs.data_type = 'RGBA'; mxs.name = 'ScreenSwitch'
Lsc.new(imgs[0].outputs['Color'], mxs.inputs[6]); Lsc.new(imgs[1].outputs['Color'], mxs.inputs[7])
esc = Nsc.new('ShaderNodeEmission'); esc.inputs['Strength'].default_value = 1.6; Lsc.new(mxs.outputs[2], esc.inputs['Color'])
Lsc.new(esc.outputs[0], Nsc['Material Output'].inputs[0])
scr = box('MonitorScreen', (mx.x - mn.x - 0.035, 0.002, (mx.z - mn.z) * 0.62), ((mn.x + mx.x) / 2, mn.y - 0.0015, mn.z + (mx.z - mn.z) * 0.62), M_SCREEN, C_LAB, bev=0)
me_s = scr.data; uv_s = me_s.uv_layers.active or me_s.uv_layers.new()
for poly in me_s.polygons:
    for li in poly.loop_indices:
        v = me_s.vertices[me_s.loops[li].vertex_index].co
        uv_s.data[li].uv = (0.5 - v.x, v.z + 0.5)
sc['SCREEN_C'] = list(scr.location); sc['SCREEN_W'] = scr.dimensions.x; sc['SCREEN_H'] = scr.dimensions.z
# props on bench A
def prop_glb(f, name, size, loc, rz=0, axis='max', c=C_LAB):
    r, ms = glb(f, c, name, size=size, axis=axis); place(r, Vector(loc), rz); return r, ms
prop_glb(f'{GL}/petri.glb', 'Petri', 0.20, (-1.25, FRONT + 0.22, TOP), 20)
prop_glb(f'{GL}/tuberack.glb', 'TubeRack', 0.20, (-2.25, FRONT + 0.40, TOP), 5, 'x')
prop_glb(f'{GL}/glassware.glb', 'Glassware', 0.55, (-0.45, FRONT + 0.52, TOP), -8, 'x')
prop_glb(f'{AS}/glb2/pipette.glb', 'Pipette', 0.24, (-2.05, FRONT + 0.20, TOP + 0.012), 70)
OB['Pipette'].rotation_euler = (math.radians(90), 0, math.radians(70))
r, ms = ph_append(f'{PH}/binder_notebook/binder_notebook_2k.blend', C_LAB, 'Binder'); place(r, Vector((-0.55, FRONT + 0.20, TOP)), -15)
r, ms = ph_append(f'{PH}/magnifying_glass_01/magnifying_glass_01_2k.blend', C_LAB, 'Magnifier'); place(r, Vector((-2.4, FRONT + 0.16, TOP)), 40)
r, ms = ph_append(f'{PH}/desk_lamp_arm_01/desk_lamp_arm_01_2k.blend', C_LAB, 'DeskLamp'); place(r, Vector((-2.45, FRONT + 0.55, TOP)), -30)
r, ms = ph_append(f'{PH}/alarm_clock_01/alarm_clock_01_2k.blend', C_LAB, 'Clock'); place(r, Vector((-0.20, FRONT + 0.60, TOP)), -20)
r, ms = ph_append(f'{PH}/medical_box/medical_box_2k.blend', C_LAB, 'MedBox'); place(r, Vector((2.55, FRONT + 0.50, TOP)), 10)
r, ms = ph_append(f'{PH}/plastic_bottle_gallon/plastic_bottle_gallon_2k.blend', C_LAB, 'Gallon'); place(r, Vector((2.30, FRONT + 0.62, TOP)), 0)
r, ms = ph_append(f'{PH}/spray_paint_bottles/spray_paint_bottles_2k.blend', C_LAB, 'Sprays'); place(r, Vector((0.25, FRONT + 0.62, TOP)), 0)
r, ms = ph_append(f'{PH}/potted_plant_02/potted_plant_02_2k.blend', C_LAB, 'PlantLab'); place(r, Vector((-3.15, 0.85, 0.0)), 0, 1.6)
r, ms = ph_append(f'{PH}/wall_clock/wall_clock_2k.blend', C_LAB, 'WallClock'); place(r, Vector((1.4, WALL_Y - 0.02, 2.45)), 0)
OB['WallClock'].rotation_euler = (math.radians(90), 0, 0)
r, ms = ph_append(f'{PH}/drawer_cabinet/drawer_cabinet_2k.blend', C_LAB, 'Drawers'); place(r, Vector((3.2, -0.6, 0.0)), -90)
r, ms = ph_append(f'{PH}/cardboard_box_01/cardboard_box_01_2k.blend', C_LAB, 'BoxFloor'); place(r, Vector((2.9, 0.75, 0.0)), 15)
r, ms = ph_append(f'{PH}/metal_stool_02/metal_stool_02_2k.blend', C_LAB, 'StoolB'); place(r, Vector((-0.35, FRONT - 0.75, 0.0)), 30)
r, ms = prop_glb(f'{AS}/glb2/stool.glb', 'StoolA', 0.68, (-2.55, FRONT - 0.50, 0.0), 0, 'z')
prop_glb(f'{AS}/glb2/goggles.glb', 'Goggles', 0.17, (-0.75, FRONT + 0.14, TOP), 160)
prop_glb(f'{AS}/glb2/dropper.glb', 'ResinBottle', 0.11, (0.30, FRONT + 0.20, TOP), 0, 'z')
prop_glb(f'{GL}/syringe.glb', 'SyringeProp', 0.16, (0.10, FRONT + 0.12, TOP + 0.012), 25, 'x')
# the "normal" desktop printer on bench B (right)
NPR, ms = glb(f'{GL}/printer.glb', C_LAB, 'NormalPrinter', size=0.46, axis='z'); place(NPR, Vector((2.05, FRONT + 0.42, TOP)), 0)
# notebook laptop-ish: a binder copy open on bench B
r, ms = ph_append(f'{PH}/binder_notebook/binder_notebook_2k.blend', C_LAB, 'Binder2'); place(r, Vector((0.10, FRONT + 0.45, TOP)), 25)
# cables along the wall
r, ms = ph_append(f'{PH}/modular_electric_cables/modular_electric_cables_2k.blend', C_LAB, 'Cables'); place(r, Vector((-1.0, WALL_Y - 0.05, 0.05)), 0, 0.8)

# ================================================================== the micro-printer (hero, bench B left side, x = +0.85)
C_MP = coll('MICROPRINTER')
MP0 = Vector((0.92, FRONT + 0.30, TOP))
sc['MP0'] = list(MP0)
M_ALU = glossy('Alu', '#C9CED4', 0.28, 0.9)
M_ALU_D = glossy('AluDark', '#2A2E33', 0.35, 0.8)
M_STEEL = glossy('Steel', '#D8DCE0', 0.16, 1.0)
M_BLK = glossy('BlackPlastic', '#16181B', 0.45)
M_BLUE = glossy('LuerBlue', '#1F6FE0', 0.3, coat=0.4, trans=0.25)
M_GLASS = glossy('Glass', '#FFFFFF', 0.03, trans=1.0, ior=1.5)
M_INK = glossy('Ink', '#F0308A', 0.15, coat=0.6, sss=0.3)
M_INK.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (*srgb('#FF2A8A'), 1); M_INK.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.5
M_BELT = glossy('Belt', '#1B1B1B', 0.6)
M_LOGO = logo_mat('LogoPlate', os.path.join(BRAND, 'DaKrasFilms_logo_dark.png'))
MPP = {}
def mp(name, o):
    o.parent = None; link_to(o, C_MP); MPP[name] = o; return o
W_, D_, H_ = 0.34, 0.26, 0.36
mp('MP_Base', box('MP_Base', (W_ + 0.04, D_ + 0.04, 0.05), MP0 + Vector((0, 0, 0.0225)), M_BLK, C_MP, bev=0.006))
logo_pl = box('MP_LogoPlate', (0.26, 0.004, 0.111), MP0 + Vector((0, -(D_ + 0.04) / 2 - 0.002, 0.0225 + 0.0)), M_LOGO, C_MP, bev=0.001)
# plate UVs: map the logo across the front face
me = logo_pl.data; uvl = me.uv_layers.active or me.uv_layers.new()
for poly in me.polygons:
    for li in poly.loop_indices:
        v = me.vertices[me.loops[li].vertex_index].co
        uvl.data[li].uv = (v.x / 0.26 + 0.5, v.z / 0.111 + 0.5)
logo_pl.dimensions = (0.26, 0.004, 0.111 * 0.40); logo_pl.location.z = MP0.z + 0.0225
mp('MP_LogoPlate', logo_pl)
for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
    mp('MP_Post%d' % i, box('MP_Post%d' % i, (0.02, 0.02, H_), MP0 + Vector((sx * W_ / 2, sy * D_ / 2, 0.045 + H_ / 2)), M_ALU, C_MP, bev=0.0025))
mp('MP_TopF', box('MP_TopF', (W_ + 0.02, 0.02, 0.02), MP0 + Vector((0, -D_ / 2, 0.045 + H_)), M_ALU, C_MP, bev=0.0025))
mp('MP_TopB', box('MP_TopB', (W_ + 0.02, 0.02, 0.02), MP0 + Vector((0, D_ / 2, 0.045 + H_)), M_ALU, C_MP, bev=0.0025))
mp('MP_TopL', box('MP_TopL', (0.02, D_, 0.02), MP0 + Vector((-W_ / 2, 0, 0.045 + H_)), M_ALU, C_MP, bev=0.0025))
mp('MP_TopR', box('MP_TopR', (0.02, D_, 0.02), MP0 + Vector((W_ / 2, 0, 0.045 + H_)), M_ALU, C_MP, bev=0.0025))
# X gantry: two steel rods across, at z = 0.26, y = -0.02 / +0.02 ; carriage block; Z stage
GZ = 0.045 + 0.24
for k, dy in enumerate((-0.022, 0.022)):
    r_ = cyl('MP_RodX%d' % k, 0.004, W_, MP0 + Vector((0, dy, GZ)), M_STEEL, C_MP, 24); r_.rotation_euler = (0, math.radians(90), 0); mp('MP_RodX%d' % k, r_)
mp('MP_GantryL', box('MP_GantryL', (0.03, 0.07, 0.04), MP0 + Vector((-W_ / 2 + 0.01, 0, GZ)), M_ALU_D, C_MP, bev=0.003))
mp('MP_GantryR', box('MP_GantryR', (0.03, 0.07, 0.04), MP0 + Vector((W_ / 2 - 0.01, 0, GZ)), M_ALU_D, C_MP, bev=0.003))
# steppers (NEMA-17 look): black body, silver caps
def stepper(name, loc, axis='Z'):
    b = box(name, (0.042, 0.042, 0.04), loc, M_BLK, C_MP, bev=0.003); mp(name, b)
    c1 = box(name + '_capA', (0.043, 0.043, 0.006), loc + Vector((0, 0, 0.017)), M_ALU, C_MP, bev=0.0015); c1.parent = b; c1.matrix_parent_inverse = b.matrix_world.inverted()
    c2 = box(name + '_capB', (0.043, 0.043, 0.006), loc + Vector((0, 0, -0.017)), M_ALU, C_MP, bev=0.0015); c2.parent = b; c2.matrix_parent_inverse = b.matrix_world.inverted()
    sh = cyl(name + '_shaft', 0.0025, 0.02, loc + Vector((0, 0, 0.03)), M_STEEL, C_MP, 16); sh.parent = b; sh.matrix_parent_inverse = b.matrix_world.inverted()
    return b
stepper('MP_StepX', MP0 + Vector((-W_ / 2 + 0.01, 0.0, GZ + 0.045)))
stepper('MP_StepY', MP0 + Vector((W_ / 2 - 0.03, D_ / 2 - 0.03, 0.045 + 0.025)))
# belt along the X rods
mp('MP_Belt', box('MP_Belt', (W_ - 0.04, 0.003, 0.006), MP0 + Vector((0, 0.035, GZ + 0.012)), M_BELT, C_MP, bev=0))
# print head carriage (moves in X in film.py): block on the rods, syringe holder on its front
CAR = box('MP_Carriage', (0.06, 0.06, 0.055), MP0 + Vector((0, 0, GZ)), M_ALU_D, C_MP, bev=0.004); mp('MP_Carriage', CAR)
def child(o, parent):
    o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted(); return o
HOLD = child(box('MP_SyrHolder', (0.034, 0.02, 0.07), MP0 + Vector((0, -0.04, GZ - 0.01)), M_ALU, C_MP, bev=0.003), CAR)
# syringe: glass barrel (vertical) with magenta ink, plunger, lead screw + small stepper on top
SY_X, SY_Y = MP0.x, MP0.y - 0.062
SY_TOP, SY_BOT = MP0.z + GZ + 0.05, MP0.z + GZ - 0.055
barrel = child(cyl('MP_Barrel', 0.0105, SY_TOP - SY_BOT, Vector((SY_X, SY_Y, (SY_TOP + SY_BOT) / 2)), M_GLASS, C_MP, 32), CAR)
ink = child(cyl('MP_InkCol', 0.0095, SY_TOP - SY_BOT - 0.012, Vector((SY_X, SY_Y, (SY_TOP + SY_BOT) / 2 - 0.004)), M_INK, C_MP, 32), CAR)
plg = child(cyl('MP_Plunger', 0.0098, 0.008, Vector((SY_X, SY_Y, SY_TOP - 0.01)), mat_basic('PlungerRubber', '#202020', 0.5), C_MP, 32), CAR)
rod = child(cyl('MP_PlungerRod', 0.003, 0.05, Vector((SY_X, SY_Y, SY_TOP + 0.015)), M_STEEL, C_MP, 16), CAR)
child(box('MP_ScrewMount', (0.03, 0.03, 0.008), Vector((SY_X, SY_Y, SY_TOP + 0.044)), M_ALU, C_MP, bev=0.002), CAR)
child(box('MP_StepZ', (0.03, 0.03, 0.03), Vector((SY_X, SY_Y + 0.0, SY_TOP + 0.064)), M_BLK, C_MP, bev=0.003), CAR)
# luer hub (blue cone) + steel cannula + the resin-coated mosquito tube tip (real scale: tiny)
hub = child(cyl('MP_LuerHub', 0.0075, 0.016, Vector((SY_X, SY_Y, SY_BOT - 0.008)), M_BLUE, C_MP, 32, r2=0.0035), CAR)
can = child(cyl('MP_Cannula', 0.0009, 0.016, Vector((SY_X, SY_Y, SY_BOT - 0.024)), M_STEEL, C_MP, 16), CAR)
mtip = child(cyl('MP_MosqTip', 0.0004, 0.004, Vector((SY_X, SY_Y, SY_BOT - 0.034)), glossy('ChitinLab', '#8A4A1A', 0.25, coat=0.8), C_MP, 12, r2=0.00012), CAR)
sc['MP_TIP'] = [SY_X, SY_Y, SY_BOT - 0.036]
# print bed: aluminium stage + glass slide, under the tip
BEDZ = SY_BOT - 0.036 - 0.0006
mp('MP_BedPlate', box('MP_BedPlate', (0.16, 0.12, 0.006), Vector((MP0.x, SY_Y + 0.02, BEDZ - 0.004)), M_ALU, C_MP, bev=0.0015))
mp('MP_BedPost', box('MP_BedPost', (0.04, 0.04, BEDZ - 0.007 - (MP0.z + 0.045)), Vector((MP0.x, SY_Y + 0.02, (BEDZ - 0.007 + MP0.z + 0.045) / 2)), M_ALU_D, C_MP, bev=0.002))
mp('MP_Slide', box('MP_Slide', (0.075, 0.025, 0.001), Vector((MP0.x, SY_Y, BEDZ - 0.0005)), M_GLASS, C_MP, bev=0))
sc['MP_BEDZ'] = BEDZ
# tiny magenta print on the slide (real scale)
for k in range(6):
    mp('MP_PrintLine%d' % k, box('MP_PrintLine%d' % k, (0.02, 0.0002, 0.0002), Vector((MP0.x - 0.012, SY_Y - 0.004 + k * 0.0015, BEDZ + 0.0001)), M_INK, C_MP, bev=0))
mp('MP_PrintBlock', box('MP_PrintBlock', (0.003, 0.003, 0.002), Vector((MP0.x + 0.008, SY_Y, BEDZ + 0.001)), glossy('InkLattice', '#E0207A', 0.3, sss=0.2), C_MP, bev=0.0003))
# a small inspection light on the printer
r, ms = ph_append(f'{PH}/desk_lamp_arm_01/desk_lamp_arm_01_2k.blend', C_LAB, 'DeskLampB'); place(r, Vector((2.95, FRONT + 0.60, TOP)), 200)

# ================================================================== the mosquito (Aedes restyle), reused on three stages
M_MQ_BODY = bpy.data.materials.new('MQ_Body'); M_MQ_BODY.use_nodes = True
Nm = M_MQ_BODY.node_tree.nodes; Lm = M_MQ_BODY.node_tree.links; Pm = Nm['Principled BSDF']
tcm = Nm.new('ShaderNodeTexCoord'); sxm = Nm.new('ShaderNodeSeparateXYZ'); Lm.new(tcm.outputs['Object'], sxm.inputs[0])
# white bands: legs (rings along Z, below the body) and abdomen (rings along Y behind the thorax), plus scale speckle
wz = Nm.new('ShaderNodeTexWave'); wz.wave_type = 'BANDS'; wz.bands_direction = 'Z'; wz.wave_profile = 'SAW'; wz.inputs['Scale'].default_value = 0.9
Lm.new(tcm.outputs['Object'], wz.inputs['Vector'])
wzr = Nm.new('ShaderNodeMapRange'); wzr.inputs['From Min'].default_value = 0.80; wzr.inputs['From Max'].default_value = 0.86; Lm.new(wz.outputs['Fac'], wzr.inputs['Value'])
legm = Nm.new('ShaderNodeMapRange'); legm.inputs['From Min'].default_value = -0.1; legm.inputs['From Max'].default_value = -0.4; Lm.new(sxm.outputs['Z'], legm.inputs['Value'])
legb = Nm.new('ShaderNodeMath'); legb.operation = 'MULTIPLY'; Lm.new(wzr.outputs['Result'], legb.inputs[0]); Lm.new(legm.outputs['Result'], legb.inputs[1])
wy = Nm.new('ShaderNodeTexWave'); wy.wave_type = 'BANDS'; wy.bands_direction = 'Y'; wy.wave_profile = 'SAW'; wy.inputs['Scale'].default_value = 1.15
Lm.new(tcm.outputs['Object'], wy.inputs['Vector'])
wyr = Nm.new('ShaderNodeMapRange'); wyr.inputs['From Min'].default_value = 0.78; wyr.inputs['From Max'].default_value = 0.86; Lm.new(wy.outputs['Fac'], wyr.inputs['Value'])
abm = Nm.new('ShaderNodeMapRange'); abm.inputs['From Min'].default_value = 0.2; abm.inputs['From Max'].default_value = -0.3; Lm.new(sxm.outputs['Y'], abm.inputs['Value'])
abz = Nm.new('ShaderNodeMapRange'); abz.inputs['From Min'].default_value = -0.3; abz.inputs['From Max'].default_value = 0.0; Lm.new(sxm.outputs['Z'], abz.inputs['Value'])
abb = Nm.new('ShaderNodeMath'); abb.operation = 'MULTIPLY'; Lm.new(wyr.outputs['Result'], abb.inputs[0]); Lm.new(abm.outputs['Result'], abb.inputs[1])
abb2 = Nm.new('ShaderNodeMath'); abb2.operation = 'MULTIPLY'; Lm.new(abb.outputs[0], abb2.inputs[0]); Lm.new(abz.outputs['Result'], abb2.inputs[1])
# lyre-ish speckle on the thorax
nzm = Nm.new('ShaderNodeTexVoronoi'); nzm.inputs['Scale'].default_value = 9.0; Lm.new(tcm.outputs['Object'], nzm.inputs['Vector'])
spk = Nm.new('ShaderNodeMapRange'); spk.inputs['From Min'].default_value = 0.08; spk.inputs['From Max'].default_value = 0.03; Lm.new(nzm.outputs['Distance'], spk.inputs['Value'])
thm = Nm.new('ShaderNodeMapRange'); thm.inputs['From Min'].default_value = 0.0; thm.inputs['From Max'].default_value = 0.6; Lm.new(sxm.outputs['Z'], thm.inputs['Value'])
spb = Nm.new('ShaderNodeMath'); spb.operation = 'MULTIPLY'; Lm.new(spk.outputs['Result'], spb.inputs[0]); Lm.new(thm.outputs['Result'], spb.inputs[1])
mx1 = Nm.new('ShaderNodeMath'); mx1.operation = 'MAXIMUM'; Lm.new(legb.outputs[0], mx1.inputs[0]); Lm.new(abb2.outputs[0], mx1.inputs[1])
mx2 = Nm.new('ShaderNodeMath'); mx2.operation = 'MAXIMUM'; mx2.use_clamp = True; Lm.new(mx1.outputs[0], mx2.inputs[0]); Lm.new(spb.outputs[0], mx2.inputs[1])
colm = Nm.new('ShaderNodeMix'); colm.data_type = 'RGBA'; Lm.new(mx2.outputs[0], colm.inputs['Factor'])
colm.inputs[6].default_value = (*srgb('#1E1814'), 1); colm.inputs[7].default_value = (*srgb('#ECEBE6'), 1)
Lm.new(colm.outputs[2], Pm.inputs['Base Color'])
Pm.inputs['Roughness'].default_value = 0.38; Pm.inputs['Coat Weight'].default_value = 0.45; Pm.inputs['Coat Roughness'].default_value = 0.2
Pm.inputs['Sheen Weight'].default_value = 0.4
bpn = Nm.new('ShaderNodeTexNoise'); bpn.inputs['Scale'].default_value = 60; Lm.new(tcm.outputs['Object'], bpn.inputs['Vector'])
bpm = Nm.new('ShaderNodeBump'); bpm.inputs['Strength'].default_value = 0.25; Lm.new(bpn.outputs['Fac'], bpm.inputs['Height']); Lm.new(bpm.outputs['Normal'], Pm.inputs['Normal'])
M_MQ_WING = glossy('MQ_Wing', '#D8E4EA', 0.12, alpha=0.32, thin_film=520)
M_MQ_PROB = glossy('MQ_Proboscis', '#2A1C12', 0.3, coat=0.6)
M_MQ_EYE = glossy('MQ_Eye', '#0E0D0C', 0.2, coat=0.8)
M_MQ_HAIR = glossy('MQ_Hair', '#3A2E26', 0.5)
M_MQ_BELLY = glossy('MQ_Belly', '#5A4636', 0.45, sss=0.2)
MQ_MAP = {'Material.001': M_MQ_BODY, 'Metal_rough': M_MQ_WING, 'Material.002': M_MQ_EYE, 'Material.003': M_MQ_PROB,
          'Organic_Heart': M_MQ_BELLY, 'pelo': M_MQ_HAIR}
MQ_SIG = {'Material.001': (0.578, 0.554), 'Metal_rough': (0.232, 0.232), 'Material.002': (0.640, 0.640), 'Material.003': (0.118, 0.118),
          'Organic_Heart': (0.481, 0.011), 'pelo': (0.800, 0.800)}
def mq_sig(m):
    if m is None or not m.node_tree or 'Principled BSDF' not in m.node_tree.nodes: return None
    c = m.node_tree.nodes['Principled BSDF'].inputs[0].default_value
    for k_, (r_, g_) in MQ_SIG.items():
        if abs(c[0] - r_) < 0.004 and abs(c[1] - g_) < 0.004: return k_
    return None
def mosquito(name, coll_, scale, loc, rot_deg=(0, 0, 0)):
    """Aedes model (head +Y, proboscis down, feeding pose). Returns (root, armature, proboscis, meshes)."""
    before = set(OB)
    bpy.ops.import_scene.gltf(filepath=f'{AS}/glb3/aedes.glb')
    new = clean_strays([o for o in OB if o not in before])
    for o in list(new):
        if o.type == 'EMPTY' and o.name.split('.')[0] in ('Camera', 'Sun', 'Point'):
            bpy.data.objects.remove(o, do_unlink=True)
    new = [o for o in OB if o not in before]
    root = OB.new(name, None); coll_.objects.link(root)
    arm = None; prob = None; ms = []
    for o in new:
        link_to(o, coll_)
        if o.parent is None: o.parent = root
        if o.type == 'ARMATURE': arm = o; o.animation_data_clear()
        if o.type == 'MESH':
            ms.append(o)
            for i, m in enumerate(o.data.materials):
                nm_ = mq_sig(m)
                if nm_: o.data.materials[i] = MQ_MAP[nm_]
            if o.data.materials and o.data.materials[0] == M_MQ_PROB: prob = o
    root.scale = (scale,) * 3; root.location = loc; root.rotation_euler = [math.radians(a) for a in rot_deg]
    bpy.context.view_layer.update()
    return root, arm, prob, ms

# imported materials keep their names only for the first import; map by node colour signature for the later copies
def fix_mq_mats(ms):
    pass

# ================================================================== SKIN stage (hook): MAIN's forearm skin, a feeding Aedes
C_SKIN = coll('ST_SKIN'); S0 = STAGE['SKIN']
M_SKINM = bpy.data.materials.new('SkinMacro'); M_SKINM.use_nodes = True
Nk = M_SKINM.node_tree.nodes; Lk_ = M_SKINM.node_tree.links; Pk = Nk['Principled BSDF']
tck = Nk.new('ShaderNodeTexCoord')
vk = Nk.new('ShaderNodeTexVoronoi'); vk.inputs['Scale'].default_value = 7.0; Lk_.new(tck.outputs['Object'], vk.inputs['Vector'])
vk2 = Nk.new('ShaderNodeTexVoronoi'); vk2.feature = 'DISTANCE_TO_EDGE'; vk2.inputs['Scale'].default_value = 1.6; Lk_.new(tck.outputs['Object'], vk2.inputs['Vector'])
nk = Nk.new('ShaderNodeTexNoise'); nk.inputs['Scale'].default_value = 3.0; nk.inputs['Detail'].default_value = 8; Lk_.new(tck.outputs['Object'], nk.inputs['Vector'])
pore = Nk.new('ShaderNodeMapRange'); pore.inputs['From Min'].default_value = 0.0; pore.inputs['From Max'].default_value = 0.12; Lk_.new(vk.outputs['Distance'], pore.inputs['Value'])
crease = Nk.new('ShaderNodeMapRange'); crease.inputs['From Min'].default_value = 0.0; crease.inputs['From Max'].default_value = 0.05; Lk_.new(vk2.outputs['Distance'], crease.inputs['Value'])
hk = Nk.new('ShaderNodeMath'); hk.operation = 'MULTIPLY'; Lk_.new(pore.outputs['Result'], hk.inputs[0]); Lk_.new(crease.outputs['Result'], hk.inputs[1])
hk2 = Nk.new('ShaderNodeMath'); hk2.operation = 'ADD'; Lk_.new(hk.outputs[0], hk2.inputs[0]); Lk_.new(nk.outputs['Fac'], hk2.inputs[1])
bk = Nk.new('ShaderNodeBump'); bk.inputs['Strength'].default_value = 0.45; bk.inputs['Distance'].default_value = 0.01
Lk_.new(hk2.outputs[0], bk.inputs['Height']); Lk_.new(bk.outputs['Normal'], Pk.inputs['Normal'])
ck = Nk.new('ShaderNodeMix'); ck.data_type = 'RGBA'; Lk_.new(nk.outputs['Fac'], ck.inputs['Factor'])
ck.inputs[6].default_value = (*srgb('#C98E6C'), 1); ck.inputs[7].default_value = (*srgb('#DDA383'), 1)
ck2 = Nk.new('ShaderNodeMix'); ck2.data_type = 'RGBA'; ck2.blend_type = 'MULTIPLY'; Lk_.new(crease.outputs['Result'], ck2.inputs['Factor'])
ck2.inputs['Factor'].default_value = 1.0
cm_ = Nk.new('ShaderNodeMapRange'); cm_.inputs['To Min'].default_value = 0.82; cm_.inputs['To Max'].default_value = 1.0; Lk_.new(crease.outputs['Result'], cm_.inputs['Value'])
Lk_.new(ck.outputs[2], ck2.inputs[6]); Lk_.new(cm_.outputs['Result'], ck2.inputs[7]); Lk_.new(ck2.outputs[2], Pk.inputs['Base Color'])
Pk.inputs['Subsurface Weight'].default_value = 0.35; Pk.inputs['Subsurface Radius'].default_value = (1.0, 0.4, 0.25); Pk.inputs['Subsurface Scale'].default_value = 0.05
Pk.inputs['Roughness'].default_value = 0.42; Pk.inputs['Specular IOR Level'].default_value = 0.55; Pk.inputs['Coat Weight'].default_value = 0.15
# gently curved forearm patch (cylinder section, axis X)
bm = bmesh.new()
nx, ny, R = 80, 60, 3.2
vs = {}
for i in range(nx + 1):
    for j in range(ny + 1):
        x = -4 + 8 * i / nx; a = -0.9 + 1.8 * j / ny
        vs[i, j] = bm.verts.new((x, R * math.sin(a), R * math.cos(a) - R))
for i in range(nx):
    for j in range(ny):
        bm.faces.new((vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]))
SKINP = mesh_obj('SkinPatch', bm, [M_SKINM], C_SKIN); SKINP.location = S0
sub = SKINP.modifiers.new('Sub', 'SUBSURF'); sub.levels = 1; sub.render_levels = 2
# fine arm hairs (particle hair)
ps = SKINP.modifiers.new('Hair', 'PARTICLE_SYSTEM'); pset = ps.particle_system.settings
pset.type = 'HAIR'; pset.count = 260; pset.hair_length = 0.9; pset.use_advanced_hair = True
pset.root_radius = 0.012; pset.tip_radius = 0.002; pset.radius_scale = 1.0
pset.material_slot = 'SkinMacro'
M_ARMHAIR = glossy('ArmHair', '#2A1E17', 0.4); SKINP.data.materials.append(M_ARMHAIR); pset.material = 2
pset.normal_factor = 0.25; pset.tangent_factor = 0.9; pset.tangent_phase = 0.0
pset.factor_random = 0.25; pset.brownian_factor = 0.05
pset.child_type = 'NONE'
MQ_SKIN, MQA_SKIN, MQP_SKIN, mqs = mosquito('MQ_Skin', C_SKIN, 0.075, S0 + Vector((0, 0.0, 0.0)), (0, 0, 0))
fix_mq_mats(mqs)
# proboscis tip into the skin: the proboscis bottom is at model z -2.38 -> lift the bug so the tip is 0.02 under the surface
MQ_SKIN.location = S0 + Vector((0.0, -0.15, 2.38 * 0.075 - 0.02))
MQ_SKIN.rotation_euler = (math.radians(8), 0, math.radians(-30))
area('SkinKey', S0 + Vector((-1.6, -2.2, 2.6)), S0, 220, 1.8, C_SKIN, '#FFF1E0')
area('SkinRim', S0 + Vector((1.8, 2.0, 1.2)), S0, 160, 1.5, C_SKIN, '#BFF4FF')
area('SkinFill', S0 + Vector((2.0, -1.5, 1.6)), S0, 45, 2.0, C_SKIN, '#FFE4D2')
backdrop('SkinBack', S0 + Vector((0, 0, 0.3)), 14, C_SKIN, edge='#2CD3D9', glow='#B8D8E0', power=2.0, strength=0.9)

# ================================================================== SCOPE stage: backlit slide, specimen mosquito, tweezers
C_SCOPE = coll('ST_SCOPE'); S1 = STAGE['SCOPE']
M_STAGEPLATE = glossy('ScopeStage', '#24272B', 0.35, 0.6)
# microscope stage plate with the bright condenser hole (warm-white backlight)
bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=64, radius=6.0)
plate = mesh_obj('ScopePlate', bm, [M_STAGEPLATE], C_SCOPE); plate.location = S1 + Vector((0, 0, -0.06))
M_COND = emit_mat('Condenser', '#EAFBFF', 5.0)
cond = cyl('ScopeCondenser', 1.1, 0.02, S1 + Vector((0, 0, -0.05)), M_COND, C_SCOPE, 64)
SLIDE = box('ScopeSlide', (7.5, 2.5, 0.10), S1 + Vector((0, 0, 0.0)), M_GLASS, C_SCOPE, bev=0.01)
MQ_SPEC, MQA_SPEC, MQP_SPEC, mqs = mosquito('MQ_Spec', C_SCOPE, 0.075, S1 + Vector((0, 0, 0.05)), (0, 90, 0))
fix_mq_mats(mqs)
# specimen lies on its side; proboscis becomes a free object (armature applied) so the tweezers can lift it
bpy.context.view_layer.update()
if MQP_SPEC:
    dg = bpy.context.evaluated_depsgraph_get()
    pe = MQP_SPEC.evaluated_get(dg); me_ = bpy.data.meshes.new_from_object(pe)
    pfree = OB.new('Spec_Proboscis', me_); C_SCOPE.objects.link(pfree); pfree.matrix_world = MQP_SPEC.matrix_world.copy()
    me_.materials.clear(); me_.materials.append(M_MQ_PROB)
    MQP_SPEC.hide_render = True; MQP_SPEC.hide_viewport = True
    bpy.context.view_layer.update()
    # origin at the proboscis base
    pts = [pfree.matrix_world @ v.co for v in pfree.data.vertices]
    mn_, mx_ = Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])
    print('SPEC proboscis bbox', mn_, mx_)
# rest the bug on the slide
mn_, mx_ = bbox([o for o in mqs if not o.hide_render] + ([pfree] if MQP_SPEC else []))
MQ_SPEC.location.z += (S1.z + 0.05) - mn_.z; bpy.context.view_layer.update()
if MQP_SPEC:
    pfree.location.z += (S1.z + 0.05) - mn_.z; bpy.context.view_layer.update()
TWZ = OB.new('Tweezers', None); C_SCOPE.objects.link(TWZ); TWZ.location = S1 + Vector((0, 0, 3.0))
for k, sg in enumerate((-1, 1)):
    bm = bmesh.new()
    prof = [(0.0, 0.012, 0.010), (0.25, 0.030, 0.016), (1.2, 0.07, 0.022), (4.0, 0.09, 0.024)]   # (z, half-width, half-thick)
    rings = []
    for z, hw, ht in prof:
        x = sg * (0.008 + z * 0.028)        # blades open toward the hinge end
        rings.append([bm.verts.new((x + ht * sx, hw * sy, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for i in range(len(rings) - 1):
        for j in range(4):
            bm.faces.new((rings[i][j], rings[i][(j + 1) % 4], rings[i + 1][(j + 1) % 4], rings[i + 1][j]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bl_ = mesh_obj('TweezerBlade%d' % k, bm, [M_STEEL], C_SCOPE, smooth=False); bl_.parent = TWZ
    bevel_all(bl_, 0.004, 2)
area('ScopeKey', S1 + Vector((-3, -4, 6)), S1, 900, 3.0, C_SCOPE, '#FFFFFF')
area('ScopeRim', S1 + Vector((4, 3, 3)), S1, 500, 2.5, C_SCOPE, '#BFF4FF')
backdrop('ScopeBack', S1, 30, C_SCOPE, edge='#0FB2C2', glow='#9EE3EC', power=2.0, strength=0.8)

# ================================================================== CY stage: the cyan studio for the tube
C_CY = coll('ST_CY'); S2 = STAGE['CY']
M_CHITIN = bpy.data.materials.new('Chitin'); M_CHITIN.use_nodes = True
Nc = M_CHITIN.node_tree.nodes; Lc = M_CHITIN.node_tree.links; Pc = Nc['Principled BSDF']
tcc = Nc.new('ShaderNodeTexCoord')
ncw = Nc.new('ShaderNodeTexWave'); ncw.bands_direction = 'Z'; ncw.inputs['Scale'].default_value = 40.0; ncw.inputs['Distortion'].default_value = 3.0
Lc.new(tcc.outputs['Object'], ncw.inputs['Vector'])
ccr = Nc.new('ShaderNodeValToRGB'); ccr.color_ramp.elements[0].color = (*srgb('#6E3410'), 1); ccr.color_ramp.elements[1].color = (*srgb('#C47A2C'), 1)
Lc.new(ncw.outputs['Fac'], ccr.inputs['Fac']); Lc.new(ccr.outputs['Color'], Pc.inputs['Base Color'])
Pc.inputs['Roughness'].default_value = 0.32; Pc.inputs['Subsurface Weight'].default_value = 0.4; Pc.inputs['Subsurface Scale'].default_value = 0.004
Pc.inputs['Subsurface Radius'].default_value = (1.0, 0.5, 0.2); Pc.inputs['Coat Weight'].default_value = 0.25
bcw = Nc.new('ShaderNodeBump'); bcw.inputs['Strength'].default_value = 0.2; Lc.new(ncw.outputs['Fac'], bcw.inputs['Height']); Lc.new(bcw.outputs['Normal'], Pc.inputs['Normal'])
# resin coat: a second material on a shell (wave front keyed in film.py through the 'Coat' value node)
M_RESIN = bpy.data.materials.new('Resin'); M_RESIN.use_nodes = True
Nr = M_RESIN.node_tree.nodes; Lr = M_RESIN.node_tree.links; Pr = Nr['Principled BSDF']
Pr.inputs['Base Color'].default_value = (*srgb('#FFC46B'), 1); Pr.inputs['Roughness'].default_value = 0.04
Pr.inputs['Transmission Weight'].default_value = 0.85; Pr.inputs['IOR'].default_value = 1.5; Pr.inputs['Coat Weight'].default_value = 1.0
trr = Nr.new('ShaderNodeTexCoord'); srr = Nr.new('ShaderNodeSeparateXYZ'); Lr.new(trr.outputs['Object'], srr.inputs[0])
cv_ = Nr.new('ShaderNodeValue'); cv_.name = 'Coat'; cv_.outputs[0].default_value = 1.0
# object z runs 0 (base) .. -L (tip); coat front at z = -Coat*L  -> visible where z > front
LT = 0.40
cmul = Nr.new('ShaderNodeMath'); cmul.operation = 'MULTIPLY'; cmul.inputs[1].default_value = -LT * 1.05; Lr.new(cv_.outputs[0], cmul.inputs[0])
gt = Nr.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; Lr.new(srr.outputs['Z'], gt.inputs[0]); Lr.new(cmul.outputs[0], gt.inputs[1])
tsp = Nr.new('ShaderNodeBsdfTransparent'); msr = Nr.new('ShaderNodeMixShader')
Lr.new(gt.outputs[0], msr.inputs[0]); Lr.new(tsp.outputs[0], msr.inputs[1]); Lr.new(Pr.outputs[0], msr.inputs[2])
Lr.new(msr.outputs[0], Nr['Material Output'].inputs[0])
M_LUMEN = glossy('Lumen', '#3A1A08', 0.6)
M_CUT = glossy('CutFace', '#E3A050', 0.4, sss=0.3)
def taper(n, L, r0, r1, z0=0.0, bend=None):
    pts = []; rr = []
    for i in range(n + 1):
        t = i / n; z = z0 - L * t
        x = 0.0 if bend is None else bend(t)
        pts.append(Vector((x, 0, z))); rr.append(r0 + (r1 - r0) * t ** 1.6)
    return pts, rr
# the hero tube (local z 0 = base, -LT = tip), hollow; resin shell over it
pts, rr = taper(60, LT, 0.010, 0.0026)
TUBE = tube_mesh('Tube', pts, rr, C_CY, [M_CHITIN, M_LUMEN, M_CUT], 32, inner=[r * 0.55 for r in rr])
TUBE.location = S2 + Vector((0, 0, 0.55))
pts2, rr2 = taper(60, LT, 0.0112, 0.0031)
COAT = tube_mesh('TubeCoat', pts2, rr2, C_CY, [M_RESIN], 32); COAT.parent = TUBE
# bend + wobble deform on the bare tube (keyed in film.py)
bdm = TUBE.modifiers.new('Bend', 'SIMPLE_DEFORM'); bdm.deform_method = 'BEND'; bdm.deform_axis = 'Y'; bdm.angle = 0.0
bdo = OB.new('TubeBendOrigin', None); C_CY.objects.link(bdo); bdo.parent = TUBE; bdo.location = (0, 0, 0); bdo.rotation_euler = (math.radians(90), 0, 0)
bdm.origin = bdo
# crack line (red emissive hairline, flashed on "fragile")
CRACK = box('TubeCrack', (0.024, 0.0007, 0.0007), Vector((0, 0, 0)), emit_mat('CrackRed', '#FF3A3A', 25), C_CY, bev=0)
CRACK.parent = TUBE; CRACK.location = (0, 0, -LT * 0.55); CRACK.rotation_euler = (0, 0, math.radians(35))
# short cut section (cross-section beat): same tube profile, 0.06 long, cut faces in warm amber
pts3, rr3 = taper(8, 0.06, 0.010, 0.0095)
SECT = tube_mesh('TubeSection', pts3, rr3, C_CY, [M_CHITIN, M_LUMEN, M_CUT], 48, inner=[r * 0.55 for r in rr3])
SECT.location = S2 + Vector((3.0, 0, 0.3))
# human hair (cuticle scales), lying on the slide next to the tip
M_HAIRMAC = bpy.data.materials.new('HairMacro'); M_HAIRMAC.use_nodes = True
Nh = M_HAIRMAC.node_tree.nodes; Lh = M_HAIRMAC.node_tree.links; Ph = Nh['Principled BSDF']
tch = Nh.new('ShaderNodeTexCoord'); wvh = Nh.new('ShaderNodeTexWave'); wvh.bands_direction = 'X'; wvh.wave_profile = 'SAW'
wvh.inputs['Scale'].default_value = 60.0; wvh.inputs['Distortion'].default_value = 1.5; Lh.new(tch.outputs['Object'], wvh.inputs['Vector'])
bh = Nh.new('ShaderNodeBump'); bh.inputs['Strength'].default_value = 0.6; Lh.new(wvh.outputs['Fac'], bh.inputs['Height']); Lh.new(bh.outputs['Normal'], Ph.inputs['Normal'])
Ph.inputs['Base Color'].default_value = (*srgb('#4A2C1A'), 1); Ph.inputs['Roughness'].default_value = 0.35; Ph.inputs['Coat Weight'].default_value = 0.3
HAIRM = cyl('HumanHair', 0.0085, 1.2, S2 + Vector((-3.0, 0.03, 0.0085)), M_HAIRMAC, C_CY, 40); HAIRM.rotation_euler = (0, math.radians(90), 0)
SLIDE2 = box('CySlide', (3.0, 1.6, 0.08), S2 + Vector((0, 0, -0.04)), glossy('SlideGlass', '#9FE6EE', 0.04, trans=0.75, ior=1.5, coat=0.5), C_CY, bev=0.004)
# test holder (5a): a small steel clamp at the tube base
HOLDER = box('TubeHolder', (0.06, 0.05, 0.03), S2 + Vector((0, 0, 0.56)), M_STEEL, C_CY, bev=0.004)
# resin dispensing tip + bead (6a) and the steel probe (6b)
RDISP = cyl('ResinTip', 0.006, 0.12, S2 + Vector((0.04, 0, 0.62)), M_STEEL, C_CY, 24, r2=0.0015)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=0.008)
RBEAD = mesh_obj('ResinBead', bm, [M_RESIN], C_CY)
PROBE = cyl('Probe', 0.0025, 0.3, S2 + Vector((0.05, 0, 0.4)), M_STEEL, C_CY, 24, r2=0.0006)
# blue dispensing tip (7): luer hub + cannula, axis along z (cannula bottom at local 0)
LUER = OB.new('LuerTip', None); C_CY.objects.link(LUER); LUER.location = S2 + Vector((0, 0, 0.9))
can_ = cyl('CyCannula', 0.0135, 0.18, Vector((0, 0, 0.09)), M_STEEL, C_CY, 40); can_.parent = LUER
# hollow cannula (the coated tube seats inside its bore): boolean-free, a tube mesh
link_to(can_, C_CY)
bpy.data.objects.remove(can_, do_unlink=True)
cp = [Vector((0, 0, z)) for z in (0.0, 0.18)]
CAN = tube_mesh('CyCannula', cp, [0.0135, 0.0135], C_CY, [M_STEEL, M_STEEL, M_STEEL], 40, inner=[0.0118, 0.0118]); CAN.parent = LUER
hub_ = cyl('CyHub', 0.07, 0.22, Vector((0, 0, 0.29)), M_BLUE, C_CY, 48, r2=0.035); hub_.parent = LUER
hubring = cyl('CyHubRing', 0.075, 0.03, Vector((0, 0, 0.40)), M_BLUE, C_CY, 48); hubring.parent = LUER
# syringe barrel + ink above the hub (9a) at CY scale
SYR = OB.new('CySyringe', None); C_CY.objects.link(SYR); SYR.parent = LUER; SYR.location = (0, 0, 0.42)
b_ = cyl('CyBarrel', 0.11, 0.9, Vector((0, 0, 0.45)), M_GLASS, C_CY, 48); b_.parent = SYR
ik_ = cyl('CyInk', 0.098, 0.86, Vector((0, 0, 0.43)), M_INK, C_CY, 48); ik_.parent = SYR
pl_ = cyl('CyPlunger', 0.1, 0.05, Vector((0, 0, 0.88)), mat_basic('Rubber', '#1A1A1A', 0.5), C_CY, 48); pl_.parent = SYR
pr_ = cyl('CyPlungerRod', 0.03, 0.6, Vector((0, 0, 1.2)), M_STEEL, C_CY, 24); pr_.parent = SYR
ls_ = cyl('CyLeadScrew', 0.02, 1.4, Vector((0.25, 0, 1.0)), M_STEEL, C_CY, 24); ls_.parent = SYR
# threads on the lead screw: a twisted wave bump
pl2 = box('CyPusher', (0.34, 0.08, 0.05), Vector((0.12, 0, 1.52)), M_ALU_D, C_CY, bev=0.008); pl2.parent = SYR
mt_ = box('CyMotor', (0.3, 0.3, 0.28), Vector((0.25, 0, 1.85)), M_BLK, C_CY, bev=0.02); mt_.parent = SYR
# half cross-section (9b): cannula + tube cut along the XZ plane, ink column inside (front keyed in film.py)
def half(o, keep_pos_y=False):
    bm = bmesh.new(); bm.from_mesh(o.data)
    r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 1, 0), clear_inner=not keep_pos_y, clear_outer=keep_pos_y)
    edges = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
    try:
        f = bmesh.ops.edgenet_fill(bm, edges=edges)
        for fc in f['faces']: fc.material_index = len(o.data.materials) - 1
    except Exception as e: print('fill', e)
    bm.to_mesh(o.data); bm.free()
M_CUTCY = glossy('CutCyan', '#F0B060', 0.35, sss=0.2)
SEC_CAN = tube_mesh('SecCannula', [Vector((0, 0, z)) for z in (0.0, 0.18)], [0.0135, 0.0135], C_CY, [M_STEEL, M_STEEL, M_CUTCY], 48, inner=[0.0118, 0.0118])
SEC_TUBE = tube_mesh('SecTube', pts, rr, C_CY, [M_CHITIN, M_LUMEN, M_CUTCY], 48, inner=[r * 0.55 for r in rr])
SEC_COAT = tube_mesh('SecCoat', pts2, rr2, C_CY, [glossy('ResinSolid', '#FFC46B', 0.06, coat=1.0, trans=0.5)], 48)
for o in (SEC_CAN, SEC_TUBE, SEC_COAT):
    o.data.materials.append(M_CUTCY); half(o)
SECG = OB.new('SectionGroup', None); C_CY.objects.link(SECG); SECG.location = S2 + Vector((6.0, 0, 0.6))
SEC_CAN.parent = SECG; SEC_CAN.location = (0, 0, -0.05)
SEC_TUBE.parent = SECG; SEC_COAT.parent = SECG
# ink column inside the lumen: a cylinder that scales down from the top (front keyed)
INKF = cyl('InkFront', 0.0052, 1.0, Vector((0, 0, -0.5)), M_INK, C_CY, 24); INKF.parent = SECG
INKF.data.transform(Matrix.Translation((0, 0, -0.5)))   # origin at the top, grows down
INKF.location = (0, 0, 0.12); INKF.scale = (1, 1, 0.0)
INKF.modifiers.new('Shrink', 'SIMPLE_DEFORM').deform_method = 'TAPER'
# ink line (10a): a growing bevelled curve on the slide; sand grain; lattice (woodpile) ; brass nozzle
cu = bpy.data.curves.new('InkLine', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0011; cu.bevel_resolution = 4
spl = cu.splines.new('POLY'); spl.points.add(1); spl.points[0].co = (-1.2, 0, 0, 1); spl.points[1].co = (1.2, 0, 0, 1)
INKL = OB.new('InkLine', cu); C_CY.objects.link(INKL); cu.materials.append(M_INK); INKL.location = S2 + Vector((0, 0, 0.0012))
cu.bevel_factor_mapping_end = 'SPLINE'; cu.bevel_factor_end = 1.0
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=0.05)
for v in bm.verts:
    v.co *= 1.0 + 0.22 * math.sin(v.co.x * 61 + 1.3) * math.cos(v.co.y * 47) + 0.12 * math.sin(v.co.z * 83) + 0.08 * math.copysign(1, math.sin(v.co.x * 140 + v.co.y * 90))
    v.co.z *= 0.72
M_QZ = bpy.data.materials.new('Quartz'); M_QZ.use_nodes = True
Nq = M_QZ.node_tree.nodes; Lq = M_QZ.node_tree.links; Pq = Nq['Principled BSDF']
tq = Nq.new('ShaderNodeTexCoord'); nq = Nq.new('ShaderNodeTexNoise'); nq.inputs['Scale'].default_value = 90; nq.inputs['Detail'].default_value = 10
Lq.new(tq.outputs['Object'], nq.inputs['Vector'])
vq = Nq.new('ShaderNodeTexVoronoi'); vq.inputs['Scale'].default_value = 140; Lq.new(tq.outputs['Object'], vq.inputs['Vector'])
cq = Nq.new('ShaderNodeValToRGB'); cq.color_ramp.elements[0].color = (*srgb('#C8902E'), 1); cq.color_ramp.elements[1].color = (*srgb('#F4C76A'), 1)
Lq.new(nq.outputs['Fac'], cq.inputs['Fac']); Lq.new(cq.outputs['Color'], Pq.inputs['Base Color'])
hq = Nq.new('ShaderNodeMath'); hq.operation = 'ADD'; Lq.new(nq.outputs['Fac'], hq.inputs[0]); Lq.new(vq.outputs['Distance'], hq.inputs[1])
bq = Nq.new('ShaderNodeBump'); bq.inputs['Strength'].default_value = 0.8; Lq.new(hq.outputs[0], bq.inputs['Height']); Lq.new(bq.outputs['Normal'], Pq.inputs['Normal'])
Pq.inputs['Roughness'].default_value = 0.42; Pq.inputs['Subsurface Weight'].default_value = 0.35; Pq.inputs['Subsurface Scale'].default_value = 0.01
Pq.inputs['Transmission Weight'].default_value = 0.35; Pq.inputs['Roughness'].default_value = 0.25; Pq.inputs['Coat Weight'].default_value = 0.3
SAND = mesh_obj('SandGrain', bm, [M_QZ], C_CY)
SAND.location = S2 + Vector((0.25, 0.10, 0.034))
dsp = SAND.modifiers.new('Disp', 'DISPLACE'); tx = bpy.data.textures.new('SandVor', 'VORONOI'); tx.noise_scale = 0.012; dsp.texture = tx; dsp.strength = 0.0035
sss_ = SAND.modifiers.new('Sub', 'SUBSURF'); sss_.levels = 1; sss_.render_levels = 2
LAT = OB.new('Lattice', None); C_CY.objects.link(LAT); LAT.location = S2 + Vector((-0.5, 0.0, 0.0))
M_LAT = glossy('LatticeInk', '#E8247E', 0.25, coat=0.5)
LAT_LAYERS = []
RAD, PITCH, NR, LEN = 0.0011, 0.0042, 8, 0.034
for l in range(14):
    cu_ = bpy.data.curves.new('LatLayer%02d' % l, 'CURVE'); cu_.dimensions = '3D'; cu_.bevel_depth = RAD; cu_.bevel_resolution = 3; cu_.use_fill_caps = True
    z = l * RAD * 1.8 + RAD
    for k in range(NR):
        off = (k - (NR - 1) / 2) * PITCH
        sp_ = cu_.splines.new('POLY'); sp_.points.add(1)
        if l % 2 == 0: sp_.points[0].co = (off, -LEN / 2, z, 1); sp_.points[1].co = (off, LEN / 2, z, 1)
        else: sp_.points[0].co = (-LEN / 2, off, z, 1); sp_.points[1].co = (LEN / 2, off, z, 1)
    cu_.materials.append(M_LAT)
    o = OB.new('LatLayer%02d' % l, cu_); C_CY.objects.link(o); o.parent = LAT; LAT_LAYERS.append(o)
M_BRASS = glossy('Brass', '#D9A441', 0.22, 1.0)
NOZ = OB.new('BrassNozzle', None); C_CY.objects.link(NOZ); NOZ.location = S2 + Vector((-0.4, 0.15, 0.4))
hx = cyl('NozHex', 0.32, 0.30, Vector((0, 0, 0.42)), M_BRASS, C_CY, 6, bev=0.01); hx.parent = NOZ
cn = cyl('NozCone', 0.22, 0.26, Vector((0, 0, 0.14)), M_BRASS, C_CY, 48, r2=0.045); cn.parent = NOZ
th_ = cyl('NozThread', 0.17, 0.3, Vector((0, 0, 0.72)), M_BRASS, C_CY, 48); th_.parent = NOZ
orf = cyl('NozOrifice', 0.02, 0.012, Vector((0, 0, 0.006)), glossy('OrificeDark', '#140B05', 0.6), C_CY, 24); orf.parent = NOZ
# brass bead extruded under the nozzle (11c)
cu2 = bpy.data.curves.new('BrassBead', 'CURVE'); cu2.dimensions = '3D'; cu2.bevel_depth = 0.02; cu2.bevel_resolution = 4
s2_ = cu2.splines.new('POLY'); s2_.points.add(1); s2_.points[0].co = (0, 0, 0, 1); s2_.points[1].co = (-1.0, 0, 0, 1)
BEAD = OB.new('BrassBead', cu2); C_CY.objects.link(BEAD); cu2.materials.append(glossy('GreyPLA', '#9AA3AA', 0.4)); BEAD.location = S2 + Vector((-0.4, 0.15, 0.02))
cu2.bevel_factor_mapping_end = 'SPLINE'; cu2.bevel_factor_end = 0.0
for nm, lc, en, sz, col in (('CyKey', (-0.9, -1.4, 1.4), 120, 0.9, '#FFF4E8'), ('CyRim', (1.1, 1.2, 1.0), 90, 0.8, '#B8F6FF'), ('CyFill', (1.2, -1.0, 0.6), 30, 1.0, '#FFFFFF')):
    area(nm, S2 + Vector(lc), S2 + Vector((0, 0, 0.3)), en, sz, C_CY, col)
backdrop('CyBack', S2 + Vector((0, 0, 0.3)), 25, C_CY, edge='#0FC0CE', glow='#8ED8E2', power=5.0, strength=0.75)

# ================================================================== BORE stage: the camera flies inside the empty lumen
C_BORE = coll('ST_BORE'); S3 = STAGE['BORE']
M_BOREW = bpy.data.materials.new('BoreWall'); M_BOREW.use_nodes = True
Nb = M_BOREW.node_tree.nodes; Lb = M_BOREW.node_tree.links; Pb = Nb['Principled BSDF']
tcb = Nb.new('ShaderNodeTexCoord'); wvb = Nb.new('ShaderNodeTexWave'); wvb.bands_direction = 'Z'; wvb.inputs['Scale'].default_value = 6.0
wvb.inputs['Distortion'].default_value = 2.0; Lb.new(tcb.outputs['Object'], wvb.inputs['Vector'])
nb2 = Nb.new('ShaderNodeTexNoise'); nb2.inputs['Scale'].default_value = 3.0; Lb.new(tcb.outputs['Object'], nb2.inputs['Vector'])
crb = Nb.new('ShaderNodeValToRGB'); crb.color_ramp.elements[0].color = (*srgb('#7A3A12'), 1); crb.color_ramp.elements[1].color = (*srgb('#E09A48'), 1)
Lb.new(wvb.outputs['Fac'], crb.inputs['Fac']); Lb.new(crb.outputs['Color'], Pb.inputs['Base Color'])
bb_ = Nb.new('ShaderNodeBump'); bb_.inputs['Strength'].default_value = 0.6; Lb.new(wvb.outputs['Fac'], bb_.inputs['Height']); Lb.new(bb_.outputs['Normal'], Pb.inputs['Normal'])
Pb.inputs['Roughness'].default_value = 0.35; Pb.inputs['Subsurface Weight'].default_value = 0.5; Pb.inputs['Subsurface Scale'].default_value = 0.05
Pb.inputs['Subsurface Radius'].default_value = (1.0, 0.45, 0.2); Pb.inputs['Coat Weight'].default_value = 0.3
BORE = tube_mesh('Bore', [Vector((0, 0, -z)) for z in [i * 0.5 for i in range(33)]], [1.2] * 33, C_BORE, [M_BOREW, M_BOREW, M_CUT], 64, inner=[0.6] * 33)
BORE.location = S3
# bright exit disc at the far end + soft glow light at both ends
M_EXIT = emit_mat('BoreExit', '#C8F8FF', 4.0)
ex = cyl('BoreExitDisc', 0.62, 0.01, S3 + Vector((0, 0, -16.3)), M_EXIT, C_BORE, 64)
for k, z in enumerate((-3, -7, -11, -15)):
    l = bpy.data.lights.new('BoreLight%d' % k, 'POINT'); l.energy = 14 + 8 * k; l.color = srgb('#FFE2C0'); l.shadow_soft_size = 0.2
    lo = OB.new('BoreLight%d' % k, l); C_BORE.objects.link(lo); lo.location = S3 + Vector((0, 0, z))
backdrop('BoreBack', S3 + Vector((0, 0, -8)), 30, C_BORE, power=2.0, strength=0.8)

# ================================================================== LEAF stage: live mosquito on a sunlit leaf, cyan sky
C_LEAF = coll('ST_LEAF'); S4 = STAGE['LEAF']
r, ms = ph_append(f'{PH}/potted_plant_02/potted_plant_02_2k.blend', C_LEAF, 'LeafPlant')
mn, mx = bbox(ms); print('PLANT bbox', mn, mx)
r.scale = (32, 32, 32); bpy.context.view_layer.update(); mn, mx = bbox(ms)
r.location = S4 - Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mx.z - 0.3)); bpy.context.view_layer.update()
sc['LEAF_PLANT_TOP'] = list(S4 + Vector((0, 0, 0.3)))
MQ_LEAF, MQA_LEAF, MQP_LEAF, mqs = mosquito('MQ_Leaf', C_LEAF, 0.075, S4 + Vector((0, 0, 0.5)), (0, 0, 40))
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
best = None
for gx in range(-12, 13):
    for gy in range(-12, 13):
        o_ = S4 + Vector((gx * 0.12, gy * 0.12, 6.0))
        for o in mqs: o.hide_set(True)
        h = sc.ray_cast(dg, o_, Vector((0, 0, -1)))
        if h[0] and h[4].name.startswith(tuple(m.name for m in ms)) and h[2].z > 0.85:
            d = (h[1] - (S4 + Vector((0, 0, 0)))).length
            if best is None or abs(h[1].z - S4.z) + 0.3 * d < best[0]: best = (abs(h[1].z - S4.z) + 0.3 * d, h[1].copy(), h[2].copy())
for o in mqs: o.hide_set(False)
print('LEAF hit', best)
if best:
    # legs stand ~2.62 model units below the body origin; feet on the leaf
    MQ_LEAF.location = best[1] + Vector((0, 0, 2.55 * 0.075))
    sc['LEAF_SPOT'] = list(best[1])
fix_mq_mats(mqs)
sun = bpy.data.lights.new('LeafSun', 'SUN'); sun.energy = 3.2; sun.angle = math.radians(2); sun.color = srgb('#FFF0D8')
so = OB.new('LeafSun', sun); C_LEAF.objects.link(so); so.location = S4 + Vector((0, 0, 5)); so.rotation_euler = (math.radians(40), 0, math.radians(30))
area('LeafFill', S4 + Vector((2, -2, 2)), S4, 120, 2.0, C_LEAF, '#D8F8FF')
backdrop('LeafSky', S4, 40, C_LEAF, edge='#12C6D2', glow='#56D2DE', power=1.6, strength=0.9)

# sun only lights the leaf stage area (distance makes it harmless elsewhere? no: suns are global) -> light linking
try:
    so.light_linking.receiver_collection = C_LEAF
except Exception as e:
    print('light linking unavailable', e)

for c_ in (C_SKIN, C_SCOPE, C_CY, C_BORE, C_LEAF):
    c_['stage'] = True
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SET_SAVED', OUT, len(OB))
