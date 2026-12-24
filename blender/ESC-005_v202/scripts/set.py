"""ESC-005 stage 1: the set.  blender -b --factory-startup --python set.py -- ASSETS_DIR CROWD.blend OUT.blend
Bright daylight terminal hall (teal terrazzo, white plaster, cyan glass wall), the checkpoint (walk-through arch, x-ray belt with
trays, flap barrier, green button pedestal), counter tower, stanchion maze, the queue (instanced baked cast), the open hangar doors,
apron + straight road to the horizon with the queue on it, the 100-gate row, the globe stage (far away, own gradient sky).
Layout: the arch is at the origin, passengers walk through it toward -Y; the queue comes from +Y."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from hlib import *

A = sys.argv[sys.argv.index('--') + 1:]
AS, CROWD, OUT = os.path.abspath(A[0]), os.path.abspath(A[1]), os.path.abspath(A[2])
PH = os.path.join(AS, 'ph'); GLB = os.path.join(AS, 'glb')
rnd = random.Random(5005)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene
C_SET = coll('SET'); C_CP = coll('CHECKPOINT'); C_Q = coll('QUEUE'); C_OUT = coll('OUTSIDE'); C_GL = coll('GLOBE'); C_GATES = coll('GATES')
C_LIB = coll('LIB'); C_DEV = coll('DEVICES')
FONT = bpy.data.fonts.load(os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf'))
GLOBE_C = Vector((0.0, -60000.0, 800.0)); GLOBE_R = 6.0
TAIL_Y = 2200.0; CONC_X = 5000.0
sc['TAIL_Y'] = TAIL_Y; sc['CONC_X'] = CONC_X
sc['GLOBE_C'] = list(GLOBE_C); sc['GLOBE_R'] = GLOBE_R

def box(name, size, loc, mat, c, bev=0.01, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat); link_to(o, c)
    if bev: bevel_all(o, bev, 3)
    return o

def cyl(name, r, h, loc, mat, c, verts=32, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.data.materials.append(mat); link_to(o, c)
    bpy.ops.object.shade_smooth(); return o

def text(name, body, size, loc, rot, mat, c, extrude=0.01, align='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.font = FONT; cu.size = size
    cu.align_x = align; cu.align_y = 'CENTER'; cu.extrude = extrude; cu.materials.append(mat)
    o = bpy.data.objects.new(name, cu); c.objects.link(o); o.location = loc; o.rotation_euler = rot
    return o

# ------------------------------------------------------------------ materials
M_FLOOR = pbr('Terrazzo', f'{PH}/marble_01', scale=0.35, tint='#E6CFA8', tint_fac=0.7, rough_mul=0.45, bump=0.25, coord='Object')
M_FLOOR.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = 0.35
M_PLASTER = pbr('Plaster', f'{PH}/white_plaster_02', scale=0.25, tint='#1C93A6', tint_fac=0.92, bump=0.15, coord='Object', bright=1.25)
M_WHITE = mat_basic('PanelWhite', '#EEF3F6', 0.35)
M_STEEL = mat_basic('Steel', '#C9D1D8', 0.22, metal=1.0)
M_DARK = mat_basic('DarkGrey', '#2C3440', 0.45)
M_TEAL = mat_basic('Teal', '#11A3A6', 0.35, coat=0.3)
M_CYANG = mat_basic('CyanGlass', '#7FD8F0', 0.05)
M_CYANG.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 0.92
M_BELT = mat_basic('BeltRubber', '#22262C', 0.6)
M_TRAY = mat_basic('Tray', '#7A8794', 0.45)
M_ORANGE = mat_basic('StanchionBelt', '#F07A1A', 0.5)
M_GREENBTN = mat_basic('GreenButton', '#22C55E', 0.25, emit=1.5, emit_col='#2EE66E', coat=0.6)
M_YELLOWLINE = mat_basic('FloorMarker', '#FFD21F', 0.4)
M_ROAD = mat_basic('Road', '#5B636B', 0.7)
M_APRON = mat_basic('Apron', '#C9CFD4', 0.6)
M_GRASS = mat_basic('Grass', '#5DBB4A', 0.8)
M_LED_W = emit_mat('LEDWhite', '#FFFFFF', 6.0)
M_LED_C = emit_mat('LEDCyan', '#5FE3FF', 8.0)
M_SIGN_TXT = emit_mat('SignText', '#FFFFFF', 3.0)
M_PANEL_BG = mat_basic('SignPanel', '#0E5E7A', 0.4)

# ------------------------------------------------------------------ hall
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 7, 0)); fl = bpy.context.object; fl.name = 'HallFloor'
fl.scale = (30, 34, 1); bpy.ops.object.transform_apply(scale=True); fl.data.materials.append(M_FLOOR); link_to(fl, C_SET)
HALL = dict(x0=-15, x1=15, y0=-10, y1=24, h=12)
# back wall (y=24) with the hangar door opening x -12..0, 8 m high
for nm, sx, cx in (('BackWallR', 15 - 1, 8.0), ):
    pass
box('BackWall_R', (15.0, 0.4, 12), (7.5, 24.2, 6), M_PLASTER, C_SET, 0)
box('BackWall_L', (3.0, 0.4, 12), (-13.5, 24.2, 6), M_PLASTER, C_SET, 0)
box('BackWall_Top', (12.0, 0.4, 4), (-6.0, 24.2, 10), M_PLASTER, C_SET, 0)
# door leaves slid open (big steel panels beside the opening)
for i, x in enumerate((-12.6, 0.6)):
    box(f'DoorLeaf{i}', (0.9, 0.3, 7.9), (x - (0.45 if i == 0 else -0.45), 23.8, 3.95), M_STEEL, C_SET, 0.02)
# door frame trim (teal)
box('DoorTrimTop', (12.4, 0.5, 0.3), (-6.0, 23.9, 8.1), M_TEAL, C_SET, 0.03)
for x in (-12.1, 0.1):
    box('DoorTrimSide', (0.3, 0.5, 8.1), (x, 23.9, 4.05), M_TEAL, C_SET, 0.03)
# right wall (x=15) plaster with teal band
box('RightWall', (0.4, 34.4, 12), (15.2, 7.0, 6), M_PLASTER, C_SET, 0)
box('RightBand', (0.1, 34.4, 0.6), (14.95, 7.0, 2.6), M_TEAL, C_SET, 0)
# left wall (x=-15): glass curtain wall with steel mullions (window onto the apron)
box('LeftSill', (0.5, 34.4, 0.6), (-15.2, 7.0, 0.3), M_WHITE, C_SET, 0.02)
for k in range(13):
    y = -10 + k * 34 / 12
    box(f'Mullion{k}', (0.18, 0.18, 11.4), (-15.1, y, 6.3), M_STEEL, C_SET, 0.01)
for z in (4.2, 8.2, 12.0):
    box(f'Transom{z}', (0.16, 34.4, 0.14), (-15.1, 7.0, z), M_STEEL, C_SET, 0.01)
bpy.ops.mesh.primitive_plane_add(size=1, location=(-15.1, 7.0, 6.3), rotation=(math.radians(90), 0, math.radians(90)))
gl = bpy.context.object; gl.name = 'GlassWall'; gl.scale = (34.4, 11.4, 1); bpy.ops.object.transform_apply(scale=True)
M_WIN = mat_basic('WindowGlass', '#DFF6FF', 0.02); M_WIN.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 1.0
gl.data.materials.append(M_WIN); link_to(gl, C_SET); gl.visible_shadow = False
# front wall (y=-10)
box('FrontWall', (30.4, 0.4, 12), (0, -10.2, 6), M_PLASTER, C_SET, 0)
# ceiling with light panels (high, 12 m)
box('Ceiling', (30.4, 34.4, 0.3), (0, 7.0, 12.15), M_WHITE, C_SET, 0)
for i in range(5):
    for j in range(6):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(-11 + i * 5.5, -7 + j * 5.6, 11.98))
        p = bpy.context.object; p.name = 'CeilLight'; p.scale = (3.6, 1.2, 1); p.rotation_euler = (math.radians(180), 0, 0)
        p.data.materials.append(M_LED_W); link_to(p, C_SET); p.visible_shadow = False
# airside props: plants, bins, chairs along the right wall
def import_ph_blend(folder, name, loc, rz=0, scale=1.0):
    fs = [f for f in os.listdir(folder) if f.endswith('.blend')]
    with bpy.data.libraries.load(os.path.join(folder, fs[0]), link=False) as (src, dst):
        dst.objects = list(src.objects)
    root = bpy.data.objects.new(name, None); C_SET.objects.link(root)
    for o in dst.objects:
        if o is None: continue
        C_SET.objects.link(o)
        if o.parent is None: o.parent = root
    root.location = loc; root.rotation_euler = (0, 0, rz); root.scale = (scale,) * 3
    return root
for k, (x, y) in enumerate([(13.5, -6), (13.5, 2), (13.5, 10), (13.5, 18), (-13.6, -7.5), (-13.6, 21)]):
    import_ph_blend(f'{PH}/potted_plant_02' if k % 2 else f'{PH}/potted_plant_01', f'Plant{k}', (x, y, 0), rnd.uniform(0, 6), 1.6)
for k, y in enumerate((-3.5, 5.5)):
    import_ph_blend(f'{PH}/metal_trash_can', f'Bin{k}', (14.2, y, 0), math.radians(90))
for k, y in enumerate((-8.0, -6.8, 13.0, 14.2)):
    import_ph_blend(f'{PH}/modern_arm_chair_01', f'Chair{k}', (13.7, y, 0), math.radians(-90))
# hanging signage band over the checkpoint (pictogram style, no words except SECURITY)
sg = box('SecuritySign', (5.0, 0.18, 0.9), (0, -1.5, 6.2), M_PANEL_BG, C_SET, 0.04)
text('SecurityText', 'SECURITY', 0.5, (0, -1.40, 6.2), (math.radians(90), 0, math.radians(180)), M_SIGN_TXT, C_SET, 0.0)
for x in (-2.2, 2.2):
    cyl('SignRod', 0.02, 5.6, (x, -1.5, 9.4), M_STEEL, C_SET, 8)

# ------------------------------------------------------------------ checkpoint
def arch(name, x, y, c, lights=True):
    """walk-through metal detector: two side panels, header, LED strip and a beacon on top. Passage along Y."""
    g = bpy.data.objects.new(name, None); c.objects.link(g); g.location = (x, y, 0)
    parts = []
    for sx in (-1, 1):
        parts.append(box(name + '_Side', (0.16, 0.62, 2.18), (sx * 0.5, 0, 1.09), M_WHITE, c, 0.035))
        parts.append(box(name + '_Foot', (0.26, 0.7, 0.06), (sx * 0.5, 0, 0.03), M_DARK, c, 0.02))
        parts.append(box(name + '_Strip', (0.02, 0.5, 1.7), (sx * 0.42, 0, 1.1), M_TEAL, c, 0.005))
    parts.append(box(name + '_Head', (1.16, 0.66, 0.26), (0, 0, 2.3), M_WHITE, c, 0.04))
    parts.append(box(name + '_Trim', (1.18, 0.05, 0.08), (0, -0.34, 2.3), M_TEAL, c, 0.01))
    led = box(name + '_LED', (0.7, 0.03, 0.06), (0, -0.345, 2.3), M_LED_C if lights else M_LED_C, c, 0.005)
    led2 = box(name + '_LEDb', (0.7, 0.03, 0.06), (0, 0.345, 2.3), M_LED_C, c, 0.005)
    bea = cyl(name + '_Beacon', 0.07, 0.12, (0.42, 0, 2.5), M_LED_C, c, 24)
    parts += [led, led2, bea]
    for p in parts:
        p.location = Vector(p.location) - Vector((x, y, 0)) if False else p.location
        mw = p.matrix_world.copy(); p.parent = g; p.matrix_parent_inverse = Matrix.Identity(4)
        p.location = mw.translation
    g.location = (x, y, 0)
    return g, led, led2, bea
ARCH, ARCH_LED, ARCH_LED2, ARCH_BEA = arch('Arch', 0, 0, C_CP)
# beacon/LED colour driven by a custom prop on the arch: 0 = cyan idle, 1 = green pass
M_ARCH_LIGHT = bpy.data.materials.new('ArchLight'); M_ARCH_LIGHT.use_nodes = True
N = M_ARCH_LIGHT.node_tree.nodes; Lk = M_ARCH_LIGHT.node_tree.links
for n in list(N):
    if n.type == 'BSDF_PRINCIPLED': N.remove(n)
em = N.new('ShaderNodeEmission'); mxc = N.new('ShaderNodeMix'); mxc.data_type = 'RGBA'; mxc.name = 'Pass'
mxc.inputs[6].default_value = (*srgb('#5FE3FF'), 1); mxc.inputs[7].default_value = (*srgb('#3DFF6E'), 1)
Lk.new(mxc.outputs[2], em.inputs['Color']); em.inputs['Strength'].default_value = 8.0; em.name = 'E'
Lk.new(em.outputs[0], N['Material Output'].inputs[0])
for o in (ARCH_LED, ARCH_LED2, ARCH_BEA): o.data.materials[0] = M_ARCH_LIGHT
# x-ray machine + belt at x = +1.45 (bags travel -Y)
xr_root, xr_meshes = import_glb(f'{GLB}/conveyor.glb', C_CP, 'BeltA', target_size=2.0, axis='y')
xr_root.location = (1.45, 1.6, 0); xr_root.scale = (1.0 * xr_root.scale.x, xr_root.scale.y, xr_root.scale.z)
for m in xr_meshes:
    for s in m.material_slots:
        if s.material and 'Belt' in s.material.name: s.material = M_BELT
        elif s.material: s.material = M_TEAL
xr2, xr2m = import_glb(f'{GLB}/conveyor.glb', C_CP, 'BeltB', target_size=2.0, axis='y')
xr2.location = (1.45, -2.4, 0)
for m in xr2m:
    for s in m.material_slots:
        s.material = M_BELT if (s.material and 'Belt' in s.material.name) else M_TEAL
# x-ray tunnel housing over the middle (opaque, rubber curtain strips at both mouths)
box('XRayBody', (1.15, 1.6, 1.25), (1.45, -0.4, 1.32), M_WHITE, C_CP, 0.06)
box('XRayBase', (1.15, 1.6, 0.66), (1.45, -0.4, 0.33), M_DARK, C_CP, 0.03)
box('XRayBand', (1.17, 1.62, 0.1), (1.45, -0.4, 1.7), M_TEAL, C_CP, 0.02)
for yy in (0.41, -1.21):
    for k in range(7):
        box('Curtain', (0.1, 0.012, 0.42), (1.45 - 0.33 + k * 0.11, yy, 0.98), M_DARK, C_CP, 0.003)
box('XRayScreenArm', (0.06, 0.06, 0.6), (2.15, -0.4, 1.25), M_STEEL, C_CP, 0.01)
box('XRayScreen', (0.04, 0.5, 0.34), (2.18, -0.4, 1.62), M_DARK, C_CP, 0.01)
# trays resting on the belts
TRAYS = []
for k, y in enumerate((2.15, 1.45, -2.1, -2.9)):
    t = box(f'Tray{k}', (0.55, 0.42, 0.09), (1.45, y, 0.84), M_TRAY, C_CP, 0.025); TRAYS.append(t)
# suitcases in trays / beside the belt (resting, never moving by themselves)
sc_t, _ = import_glb(f'{GLB}/suitcase_teal.glb', C_CP, 'CaseTeal', target_size=0.62, axis='z'); sc_t.location = (2.45, 2.6, 0)
sc_w, _ = import_glb(f'{GLB}/suitcase_white.glb', C_CP, 'CaseWhite', target_size=0.7, axis='z'); sc_w.location = (2.4, -3.4, 0)
# flap barrier (two teal flaps on posts, queue side of the arch at y=+0.95); flaps hinge on the posts
FLAPS = []
for sx in (-1, 1):
    box('FlapPost', (0.14, 0.32, 1.0), (sx * 0.52, 0.95, 0.5), M_WHITE, C_CP, 0.03)
    box('FlapPostLED', (0.02, 0.2, 0.04), (sx * 0.445, 0.95, 0.95), M_LED_C, C_CP, 0.005)
    hinge = bpy.data.objects.new('FlapHinge' + ('L' if sx < 0 else 'R'), None); C_CP.objects.link(hinge)
    hinge.location = (sx * 0.45, 0.95, 0.62)
    fp = box('Flap', (0.36, 0.035, 0.42), (0, 0, 0), M_TEAL, C_CP, 0.015)
    fp.parent = hinge; fp.location = (-sx * 0.18, 0, 0)
    FLAPS.append(hinge)
# green button pedestal (MAIN presses it): left of the flaps, facing +Y (queue side)
box('BtnPedestal', (0.26, 0.26, 0.95), (-1.5, 1.9, 0.475), M_WHITE, C_CP, 0.03)
box('BtnPedTop', (0.3, 0.3, 0.06), (-1.5, 1.9, 0.98), M_DARK, C_CP, 0.015)
BTN = cyl('GreenButton', 0.085, 0.05, (-1.5, 1.9, 1.035), M_GREENBTN, C_CP, 40)
cyl('BtnRing', 0.105, 0.02, (-1.5, 1.9, 1.015), M_STEEL, C_CP, 40)
sc['BTN'] = list(BTN.location)

TW = []
# ------------------------------------------------------------------ counter tower (left of the checkpoint)
TW.append(box('TowerBase', (1.5, 0.9, 0.5), (-3.2, -0.2, 0.25), M_DARK, C_CP, 0.05))
TW.append(box('TowerPole', (0.5, 0.4, 3.2), (-3.2, -0.2, 2.0), M_WHITE, C_CP, 0.04))
TW.append(box('TowerPanel', (2.9, 0.3, 1.3), (-3.2, -0.2, 4.1), M_PANEL_BG, C_CP, 0.06))
TW.append(box('TowerPanelTrim', (3.0, 0.32, 0.08), (-3.2, -0.2, 4.78), M_TEAL, C_CP, 0.02))
TW.append(box('TowerPanelTrim2', (3.0, 0.32, 0.08), (-3.2, -0.2, 3.42), M_TEAL, C_CP, 0.02))
# logo plaque on the base (dark logo on white)
logo_img = bpy.data.images.load(os.path.join(HERE, '..', '..', 'assets', 'brand', 'DaKrasFilms_logo_dark.png'))
M_LOGO = bpy.data.materials.new('LogoPlaque'); M_LOGO.use_nodes = True; Nn = M_LOGO.node_tree.nodes; Ll = M_LOGO.node_tree.links
ti = Nn.new('ShaderNodeTexImage'); ti.image = logo_img; pl = Nn['Principled BSDF']
mxl = Nn.new('ShaderNodeMix'); mxl.data_type = 'RGBA'; mxl.inputs[6].default_value = (*srgb('#F4F7FA'), 1)
Ll.new(ti.outputs['Color'], mxl.inputs[7]); Ll.new(ti.outputs['Alpha'], mxl.inputs['Factor']); Ll.new(mxl.outputs[2], pl.inputs['Base Color'])
pl.inputs['Roughness'].default_value = 0.4
bpy.ops.mesh.primitive_plane_add(size=1, location=(-3.2, 0.274, 0.27), rotation=(math.radians(90), 0, math.radians(180)))
lp = bpy.context.object; lp.name = 'LogoPlaque'; lp.scale = (1.2, 1.2 * logo_img.size[1] / logo_img.size[0], 1)
lp.data.materials.append(M_LOGO); link_to(lp, C_CP); TW.append(lp)
TW.append(box('LogoPlaqueBack', (1.3, 0.02, 0.58), (-3.2, 0.26, 0.27), M_WHITE, C_CP, 0.005))

# rotate the tower so its panel faces +-X, and move it west of the checkpoint (MAIN's side)
TOWER_OLD = Vector((-3.2, -0.2, 0)); TOWER = Vector((-5.0, -1.6, 0)); sc['TOWER'] = list(TOWER)
bpy.context.view_layer.update()
Mrot = Matrix.Translation(TOWER) @ Matrix.Rotation(math.radians(-90), 4, 'Z') @ Matrix.Translation(-TOWER_OLD)
for o in TW:
    o.matrix_world = Mrot @ o.matrix_world
# NB the panel text faces +Y (the queue side, where most of the camera work is)

# ------------------------------------------------------------------ stanchion maze + queue path
def stanchion(x, y, c):
    cyl('StanBase', 0.17, 0.03, (x, y, 0.015), M_STEEL, c, 24)
    cyl('StanPost', 0.032, 0.98, (x, y, 0.5), M_STEEL, c, 16)
    cyl('StanCap', 0.045, 0.06, (x, y, 1.0), M_STEEL, c, 16)
def belt(p0, p1, c):
    d = Vector(p1) - Vector(p0); L = d.length; mid = (Vector(p0) + Vector(p1)) / 2
    b = box('StanBelt', (L, 0.008, 0.055), (mid.x, mid.y, 0.93), M_ORANGE, c, 0)
    b.rotation_euler = (0, 0, math.atan2(d.y, d.x))
# queue path polyline (people stand on it, facing the next point): final lane from the flaps up +Y, then the switchbacks,
# then straight to the door along x=-6 and out
ROWS = [3.6, 4.8, 6.0, 7.2, 8.4, 9.6, 10.8, 12.0]
path = [Vector((0, 1.35, 0)), Vector((0, ROWS[0], 0))]
for i, y in enumerate(ROWS):
    xe = 9.0 if i % 2 == 0 else -9.0
    if i > 0: path.append(Vector((-xe, y, 0)))
    path.append(Vector((xe, y, 0)))
path += [Vector((-6.0, 14.0, 0)), Vector((-6.0, 30.0, 0)), Vector((-6.0, 400.0, 0)), Vector((-6.0, TAIL_Y, 0))]
# fix first rows: lane from (0, ROWS[0]) east to xb, etc. (path built above: final lane north, then serpentine)
sc['QPATH'] = [list(p) for p in path]
# stanchions along both sides of every serpentine row (between rows at mid-y)
for i in range(len(ROWS) + 1):
    yb = (ROWS[0] - 0.6) if i == 0 else ((ROWS[i - 1] + ROWS[i]) / 2 if i < len(ROWS) else ROWS[-1] + 0.6)
    xs = [x for x in range(-9, 11, 2)]
    lo = -9.6 if i % 2 == 1 else -8.4
    hi = 8.4 if i % 2 == 1 else 9.6
    if i == 0: lo, hi = 2.4, 9.6
    if i == len(ROWS): lo, hi = -7.4, 9.6
    pts = [lo + k * (hi - lo) / 8 for k in range(9)]
    for k, x in enumerate(pts):
        stanchion(x, yb, C_Q)
        if k: belt((pts[k - 1], yb), (x, yb), C_Q)
# final lane stanchions (x = +-0.6, y 1.4..2.0)
for sx in (-0.6, 0.6):
    stanchion(sx, 1.5, C_Q); stanchion(sx, ROWS[0] - 0.6, C_Q); belt((sx, 1.5), (sx, ROWS[0] - 0.6), C_Q)
# floor markers every 0.5 m along the first row (yellow "stand here" bars)
for k in range(1, 18):
    x = -0.5 * k
    box('Marker', (0.06, 0.55, 0.004), (x, ROWS[1], 0.002), M_YELLOWLINE, C_Q, 0)

# simpler explicit resampler (distance-accurate)
def samples(path, step, d0, d1):
    cum = [0.0]
    for a, b in zip(path[:-1], path[1:]): cum.append(cum[-1] + (b - a).length)
    out = []; d = d0; i = 0
    while d <= min(d1, cum[-1]):
        while cum[i + 1] < d: i += 1
        a, b = path[i], path[i + 1]; t = (d - cum[i]) / max(1e-9, cum[i + 1] - cum[i])
        p = a.lerp(b, t); dv = (a - b).normalized()      # facing toward the arch = back along the path
        out.append((p, math.atan2(dv.y, dv.x), d)); d += step
    return out, cum

# ------------------------------------------------------------------ crowd library + instancer
with bpy.data.libraries.load(CROWD, link=False) as (src, dst):
    dst.collections = ['CROWD_LIB']
CL = bpy.data.collections['CROWD_LIB']; C_LIB.children.link(CL)
NEAR = sorted([o for o in CL.objects if o.name.startswith('Crowd_')], key=lambda o: o.name)
FAR = sorted([o for o in CL.objects if o.name.startswith('Far_')], key=lambda o: o.name)
CN = bpy.data.collections.new('CROWD_NEAR'); C_LIB.children.link(CN)
CF = bpy.data.collections.new('CROWD_FAR'); C_LIB.children.link(CF)
for o in NEAR: CN.objects.link(o)
for o in FAR: CF.objects.link(o)
for o in NEAR + FAR: CL.objects.unlink(o)
C_LIB.hide_render = False
bpy.context.view_layer.layer_collection.children['LIB'].exclude = True

def instancer(name, pts, src_coll, n_var, c, seed):
    """pts: [(pos, yaw)] -> a point cloud with a GN Instance-on-Points of src_coll children (pick by var)."""
    r = random.Random(seed)
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p, _ in pts], [], [])
    a_yaw = me.attributes.new('yaw', 'FLOAT', 'POINT'); a_var = me.attributes.new('var', 'INT', 'POINT')
    for i, (p, yaw) in enumerate(pts):
        a_yaw.data[i].value = yaw + r.uniform(-0.12, 0.12) - math.pi * 0.0
        a_var.data[i].value = r.randrange(n_var)
    o = bpy.data.objects.new(name, me); c.objects.link(o)
    ng = bpy.data.node_groups.new(name + '_GN', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    Nd = ng.nodes; Lg = ng.links
    gi = Nd.new('NodeGroupInput'); go = Nd.new('NodeGroupOutput')
    ci = Nd.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = src_coll
    ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
    io = Nd.new('GeometryNodeInstanceOnPoints'); io.inputs['Pick Instance'].default_value = True
    ay = Nd.new('GeometryNodeInputNamedAttribute'); ay.data_type = 'FLOAT'; ay.inputs['Name'].default_value = 'yaw'
    av = Nd.new('GeometryNodeInputNamedAttribute'); av.data_type = 'INT'; av.inputs['Name'].default_value = 'var'
    cx = Nd.new('ShaderNodeCombineXYZ')
    # baked figures face +X (rig rest) -> yaw is the facing angle directly
    Lg.new(ay.outputs['Attribute'], cx.inputs['Z'])
    Lg.new(gi.outputs[0], io.inputs['Points']); Lg.new(ci.outputs[0], io.inputs['Instance'])
    Lg.new(av.outputs['Attribute'], io.inputs['Instance Index']); Lg.new(cx.outputs[0], io.inputs['Rotation'])
    Lg.new(io.outputs[0], go.inputs[0])
    md = o.modifiers.new('GN', 'NODES'); md.node_group = ng
    return o

# queue: slot 0 at path distance 0 (the head, behind the flaps). Spacing 0.5 m ("extremely close").
# slots 0-4 are left free for the rigged walkers (film.py); static crowd from slot 5.
HEAD_FREE = 5
near_pts, cum = samples(path, 0.5, HEAD_FREE * 0.5, 99999)
hall_len = None
cum_tot = 0.0
qn = [(p, yaw) for p, yaw, d in near_pts if p.y < 23.0]
qf = [(p, yaw) for p, yaw, d in near_pts if 23.0 <= p.y < 1500.0]
# sparser beyond (only seen from very high): 1 m spacing out to 6 km
far2, _ = samples(path, 1.0, 0, 99999)
qf2 = [(p, yaw) for p, yaw, d in far2 if 1500.0 <= p.y < TAIL_Y - 30]
qt = [(p, yaw) for p, yaw, d in near_pts if p.y >= TAIL_Y - 30 and p.y < TAIL_Y - 1.4]
Q_NEAR = instancer('QueueNear', qn, CN, len(NEAR), C_Q, 1)
Q_FAR = instancer('QueueFar', qf + qf2, CF, len(FAR), C_OUT, 2)
Q_TAIL = instancer('QueueTail', qt, CN, len(NEAR), C_OUT, 4)
sc['QUEUE_COUNTS'] = [len(qn), len(qf) + len(qf2)]
print('QUEUE near', len(qn), 'far', len(qf) + len(qf2))

# ------------------------------------------------------------------ outside: apron, road to the horizon, grass, airliner
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 3000, -0.02)); g = bpy.context.object; g.name = 'Grass'
g.scale = (9000, 9000, 1); bpy.ops.object.transform_apply(scale=True); g.data.materials.append(M_GRASS); link_to(g, C_OUT)
# grass colour variation (big noise) so the land never reads flat
Ng = M_GRASS.node_tree.nodes; Lgm = M_GRASS.node_tree.links
nz = Ng.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.004; nz.inputs['Detail'].default_value = 6
tcg = Ng.new('ShaderNodeTexCoord'); Lgm.new(tcg.outputs['Object'], nz.inputs['Vector'])
cr = Ng.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*srgb('#3E9E3A'), 1); cr.color_ramp.elements[1].color = (*srgb('#9BD45A'), 1)
Lgm.new(nz.outputs['Fac'], cr.inputs['Fac']); Lgm.new(cr.outputs['Color'], Ng['Principled BSDF'].inputs['Base Color'])
box('Apron', (90, 60, 0.04), (-10, 55, -0.0), M_APRON, C_OUT, 0)
box('Road', (7, 6000, 0.03), (-6, 3080, 0.0), M_ROAD, C_OUT, 0)
box('Verge', (2.0, 6000, 0.035), (-6, 3080, 0.0), mat_basic('Verge', '#D8D2C2', 0.7), C_OUT, 0)
for k in range(300):
    box('RoadDash', (0.18, 3.0, 0.005), (-3.0, 90 + k * 20, 0.02), M_LED_W if False else mat_basic('Paint', '#FFFFFF', 0.5), C_OUT, 0)
# rows of trees along the road (simple stylised cones on trunks, instanced), far fields
# trees: CC-BY oak (Sketchfab, massive-graphisme), instanced along the road; crop-field patches so the land never reads empty
GLB2 = os.path.join(AS, 'glb2')
tr_root, tr_m = import_glb(f'{GLB2}/oak.glb', C_OUT, 'OakImp', target_size=9.0, axis='z', ground=True)
TREE = bake_root(tr_root, C_OUT, 'TreeProto'); TREE.location = (0, 0, 0)
bpy.context.view_layer.update()
mn_z = min((TREE.matrix_world @ Vector(c)).z for c in TREE.bound_box); TREE.location.z = -mn_z
for sl in TREE.material_slots:
    pz = sl.material.node_tree.nodes.get('Principled BSDF') if sl.material else None
    if pz and 'bark' not in sl.material.name:
        hs = sl.material.node_tree.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 1.35; hs.inputs['Value'].default_value = 1.15
        lk = pz.inputs['Base Color'].links
        if lk: sl.material.node_tree.links.new(lk[0].from_socket, hs.inputs['Color']); sl.material.node_tree.links.new(hs.outputs['Color'], pz.inputs['Base Color'])
CT = bpy.data.collections.new('TREE_LIB'); C_LIB.children.link(CT); link_to(TREE, CT)
tpts = []
for k in range(1400):
    y = 60 + k * 1.6 + rnd.uniform(-0.7, 0.7)
    side = 1 if k % 2 else -1
    if rnd.random() < 0.8: tpts.append((Vector((-6 + side * rnd.uniform(7.5, 26), y, 0)), rnd.uniform(0, 6)))
for k in range(900):
    tpts.append((Vector((rnd.uniform(-900, 900), rnd.uniform(80, 2600), 0)), rnd.uniform(0, 6)))
PAL = ['#78C043', '#A6D35A', '#D8C35A', '#5FA845', '#8FCB4F', '#C9D86A']
for k in range(140):
    w_ = rnd.uniform(40, 160); h_ = rnd.uniform(60, 220); x_ = rnd.choice([-1, 1]) * rnd.uniform(20 + w_ / 2, 700); y_ = rnd.uniform(80, 2600)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x_, y_, 0.01 + 0.004 * k)); fp_ = bpy.context.object; fp_.name = f'Field{k}'
    fp_.scale = (w_, h_, 1); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    fp_.data.materials.append(mat_basic(f'Field{k % len(PAL)}', PAL[k % len(PAL)], 0.8)); link_to(fp_, C_OUT)
TR = instancer('Trees', tpts, CT, 1, C_OUT, 3)
# airliner (climbing past the window in the hook; parked at the apron later) — two copies
for nm in ('JetClimb', 'JetPark'):
    jr, jm = import_glb(f'{GLB}/airliner.glb', C_OUT, nm, target_size=36.0, axis='max', ground=True)
    for m in jm:
        for s in m.material_slots:
            if s.material:
                p = s.material.node_tree.nodes.get('Principled BSDF')
                if p:
                    p.inputs['Roughness'].default_value = 0.3
                    if p.inputs['Base Color'].default_value[0] > 0.5:
                        p.inputs['Base Color'].default_value = (1, 1, 1, 1); p.inputs['Coat Weight'].default_value = 0.0; p.inputs['Roughness'].default_value = 0.5
                        p.inputs['Emission Color'].default_value = (1, 1, 1, 1); p.inputs['Emission Strength'].default_value = 0.8
                    else:
                        p.inputs['Base Color'].default_value = (*srgb('#1A4FA0'), 1)
bpy.data.objects['JetClimb'].location = (-70, 10, 30)
bpy.data.objects['JetPark'].location = (-48, 70, 0); bpy.data.objects['JetPark'].rotation_euler = (0, 0, math.radians(30))

# ------------------------------------------------------------------ 100-gate row (rises from the floor in B19; along -X from the arch)
GATE_SRC = bpy.data.collections.new('GATE_LIB'); C_LIB.children.link(GATE_SRC)
ga, gled, gled2, gbea = arch('GateProto', 0, 0, GATE_SRC)
for o in (gled, gled2, gbea): o.data.materials[0] = M_LED_C
sc['GATE_DX'] = 2.4

# ------------------------------------------------------------------ globe stage (far away, its own sky via world switch)
gr, gm = import_glb(f'{GLB}/earth.glb', C_GL, 'Earth', target_size=2 * GLOBE_R, axis='x', ground=False)
gr.location = GLOBE_C
for m in gm:
    for s in m.material_slots:
        if s.material:
            p = s.material.node_tree.nodes.get('Principled BSDF')
            if p:
                p.inputs['Roughness'].default_value = 0.5; p.inputs['Coat Weight'].default_value = 0.3; p.inputs['Metallic'].default_value = 0.0
                p.inputs['Emission Strength'].default_value = 0.25
sc['EARTH'] = gr.name
# a thin atmosphere rim
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=GLOBE_R * 1.025, location=GLOBE_C)
atm = bpy.context.object; atm.name = 'Atmosphere'; link_to(atm, C_GL); bpy.ops.object.shade_smooth()
M_ATM = bpy.data.materials.new('Atmos'); M_ATM.use_nodes = True; Na = M_ATM.node_tree.nodes; La = M_ATM.node_tree.links
for n in list(Na):
    if n.type == 'BSDF_PRINCIPLED': Na.remove(n)
fr = Na.new('ShaderNodeLayerWeight'); fr.inputs['Blend'].default_value = 0.25
tr = Na.new('ShaderNodeBsdfTransparent'); emA = Na.new('ShaderNodeEmission'); emA.inputs['Color'].default_value = (*srgb('#8FE3FF'), 1); emA.inputs['Strength'].default_value = 2.5
ms = Na.new('ShaderNodeMixShader'); La.new(fr.outputs['Facing'], ms.inputs[0]); La.new(tr.outputs[0], ms.inputs[1]); La.new(emA.outputs[0], ms.inputs[2])
La.new(ms.outputs[0], Na['Material Output'].inputs[0]); atm.data.materials.append(M_ATM); atm.visible_shadow = False
M_ATM.blend_method = 'BLEND' if hasattr(M_ATM, 'blend_method') else None


# ------------------------------------------------------------------ concourse (100 gates): x = CONC_X, gates along -Y every 2.4 m
C_CONC = coll('CONCOURSE')
CX = CONC_X; GL = 100 * 2.4 + 30
bpy.ops.mesh.primitive_plane_add(size=1, location=(CX - 3, -GL / 2 + 10, 0)); cf = bpy.context.object; cf.name = 'ConcFloor'
cf.scale = (34, GL, 1); bpy.ops.object.transform_apply(scale=True); cf.data.materials.append(M_FLOOR); link_to(cf, C_CONC)
box('ConcCeil', (34, GL, 0.3), (CX - 3, -GL / 2 + 10, 9.15), M_WHITE, C_CONC, 0)
box('ConcWallE', (0.4, GL, 9.3), (CX + 14.2, -GL / 2 + 10, 4.6), M_PLASTER, C_CONC, 0)
box('ConcBandE', (0.1, GL, 1.2), (CX + 13.95, -GL / 2 + 10, 2.6), M_TEAL, C_CONC, 0)
box('ConcBandW', (0.1, GL, 1.2), (CX - 19.95, -GL / 2 + 10, 2.6), M_TEAL, C_CONC, 0)
box('ConcRunner', (2.2, GL, 0.006), (CX - 3.0, -GL / 2 + 10, 0.003), M_TEAL, C_CONC, 0)
box('ConcWallW', (0.4, GL, 9.3), (CX - 20.2, -GL / 2 + 10, 4.6), M_PLASTER, C_CONC, 0)
box('ConcWallN', (34.8, 0.4, 9.3), (CX - 3, 10.2, 4.6), M_PLASTER, C_CONC, 0)
for j in range(int(GL / 6)):
    for i in range(3):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(CX - 13 + i * 10, 8 - j * 6, 8.98))
        pp = bpy.context.object; pp.name = 'ConcLight'; pp.scale = (4.0, 1.2, 1); pp.rotation_euler = (math.radians(180), 0, 0)
        pp.data.materials.append(M_LED_W); link_to(pp, C_CONC); pp.visible_shadow = False
# gate positions: gate k at (CX - k * 2.4 ... ) along -X? -> along the concourse length (-Y), each passage along -X? keep passage along -Y:
# gates stand in a row ACROSS the hall would be only ~10; so the row runs DOWN the concourse: gate k at (CX, -k*2.4) passage along X.
GATES = []
for k in range(100):
    gp = (CX, 4.0 - k * 2.4)
    GATES.append(gp)
sc['GATES'] = [list(g) for g in GATES]
# queues in front of each gate (+X side, people face -X), 6 people per gate near, far LOD beyond gate 14
gq_near = []; gq_far = []
for k, (gx, gy) in enumerate(GATES):
    for j in range(4 if k < 2 else 1, 8):
        pt = (Vector((gx + 0.7 + j * 0.5, gy, 0)), math.pi)
        (gq_near if k < 14 else gq_far).append(pt)
instancer('GateQueueNear', gq_near, CN, len(NEAR), C_CONC, 7)
instancer('GateQueueFar', gq_far, CF, len(FAR), C_CONC, 8)
# button pedestal 2 (MAIN presses it in B19) beside gate 0 (+X/+Y side)
box('Btn2Pedestal', (0.26, 0.26, 0.95), (CX + 1.0, 4.0 + 1.15, 0.475), M_WHITE, C_CONC, 0.03)
box('Btn2PedTop', (0.3, 0.3, 0.06), (CX + 1.0, 5.15, 0.98), M_DARK, C_CONC, 0.015)
BTN2 = cyl('GreenButton2', 0.085, 0.05, (CX + 1.0, 5.15, 1.035), M_GREENBTN, C_CONC, 40)
cyl('Btn2Ring', 0.105, 0.02, (CX + 1.0, 5.15, 1.015), M_STEEL, C_CONC, 40)
sc['BTN2'] = list(BTN2.location)
# hanging 24 H ring sign over gate 2 (24 segments, lit in sequence by film.py)
ringc = Vector((CX + 3.5, -0.6, 5.6))
box('RingSignBack', (0.12, 2.6, 2.6), ringc, M_PANEL_BG, C_CONC, 0.08)
for x in (-0.9, 0.9):
    cyl('RingRod', 0.02, 3.4, ringc + Vector((0, x, 3.0)), M_STEEL, C_CONC, 8)
for i in range(24):
    a = 2 * math.pi * i / 24
    seg = box(f'RingSeg{i:02d}', (0.05, 0.16, 0.34), ringc + Vector((0.08, 1.0 * math.sin(a), 1.0 * math.cos(a))), M_DARK, C_CONC, 0.01)
    seg.rotation_euler = (-a, 0, 0)
    seg['ring'] = i
# tail of the line: wait-time board on a stand (film.py flips its text)
box('TailBoard', (0.08, 1.4, 0.8), (-7.4, TAIL_Y - 1.0, 2.1), M_PANEL_BG, C_OUT, 0.04)
cyl('TailBoardPost', 0.04, 1.8, (-7.4, TAIL_Y - 1.0, 0.9), M_STEEL, C_OUT, 12)
cyl('TailBoardBase', 0.2, 0.04, (-7.4, TAIL_Y - 1.0, 0.02), M_STEEL, C_OUT, 24)

sc.frame_start, sc.frame_end = 1, 4270
sc.render.fps = 60
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SET OK', OUT)
