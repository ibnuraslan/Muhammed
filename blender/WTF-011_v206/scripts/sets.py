# exec'd from film.py (f_setup): the one set, a cut-away suburban house in daylight.
# Axes: front facade on y=0 facing -Y (street/yard at y<0). House x in [-4.5, 4.5], y in [0, 7].
# Ground z=0. House floor (upper level) top at FLOORZ=0.95; ceiling 3.55. The secret apartment is dug under the house:
# floor APTZ=-1.0, ceiling = underside of the house floor (0.80). Access hatch in the front foundation at x=HATCH_X.
# The cut is on the +X side (x=4.5): side wall + earth removed so the camera at x>5 sees both levels in section (screen right = +Y).
import bpy, math, os, random
from mathutils import Vector, Matrix, Euler
from hlib import srgb, coll, link_to, mat_basic, emit_mat, pbr, key_hide, iter_fcurves
import assets as AS
V = Vector; OB = bpy.data.objects
PH = AS.PH; TEX = os.environ.get('FM_TEX', '/home/user/work/tex')
C_S = coll('SET'); C_P = coll('PROPS')
R_ = random.Random(11)
FLOORZ, CEILZ, APTZ, APT_CEIL = 1.25, 3.85, -0.85, 1.10
HX0, HX1, HY0, HY1 = -4.5, 4.5, 0.0, 7.0
HATCH_X, HATCH_W, HATCH_H = -1.2, 0.92, 1.02

def box(name, c, size, mat, coll_=None, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat); link_to(o, coll_ or C_S)
    if bevel:
        b = o.modifiers.new('Bv', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'
    return o
def plane(name, c, size, mat, coll_=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=c, rotation=[math.radians(a) for a in rot]); o = bpy.context.object
    o.name = name; o.scale = (size[0], size[1], 1); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat); link_to(o, coll_ or C_S); return o
def img_mat(name, path, rough=0.5, emit=0.0, alpha=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True); t.name = 'IMG'
    L.new(t.outputs['Color'], P.inputs['Base Color']); P.inputs['Roughness'].default_value = rough
    if alpha: L.new(t.outputs['Alpha'], P.inputs['Alpha'])
    if emit:
        L.new(t.outputs['Color'], P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value = emit
    return m
def lathe(name, prof, mat, coll_=None, seg=40):
    me = bpy.data.meshes.new(name); vs = []; fs = []; n = len(prof)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for r, z in prof: vs.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(n - 1): fs.append((i * n + k, j * n + k, j * n + k + 1, i * n + k + 1))
    me.from_pydata(vs, [], fs); me.update()
    o = OB.new(name, me); (coll_ or C_S).objects.link(o); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    return o
def area(name, loc, target, energy, size, col='#FFFFFF', coll_=None, shape='DISK', cam=False):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = size; l.color = srgb(col); l.shape = shape
    o = OB.new(name, l); (coll_ or C_S).objects.link(o); o.location = loc
    o.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = cam
    return o
def point(name, loc, energy, col='#FFD9A0', r=0.05, coll_=None):
    l = bpy.data.lights.new(name, 'POINT'); l.energy = energy; l.color = srgb(col); l.shadow_soft_size = r
    o = OB.new(name, l); (coll_ or C_S).objects.link(o); o.location = loc; return o
def place(lib_ob, name, loc, yaw=0.0, scale=1.0, coll_=None):
    o = lib_ob.copy(); o.name = name; (coll_ or C_S).objects.link(o)
    o.location = loc; o.rotation_euler = (0, 0, math.radians(yaw)); o.scale = (scale,) * 3; return o
def tint_mats(o, sat=1.15):
    for s in o.material_slots:
        m = s.material
        if not m or not m.use_nodes: continue
        P = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if P and not P.inputs['Base Color'].links:
            c = P.inputs['Base Color'].default_value; P.inputs['Base Color'].default_value = (min(1, c[0] * sat), min(1, c[1] * sat), min(1, c[2] * sat), 1)

# ---------------- materials (bright, saturated, animated-real)
T = lambda a: os.path.join(PH, a)
M = {}
def lawn_mat():
    m = bpy.data.materials.new('Lawn'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 6
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*srgb('#4FA82E'), 1); cr.color_ramp.elements[1].color = (*srgb('#8FD94E'), 1)
    L.new(nz.outputs['Fac'], cr.inputs['Fac']); L.new(cr.outputs['Color'], P.inputs['Base Color'])
    n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 400.0; L.new(tc.outputs['Object'], n2.inputs['Vector'])
    bm = N.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = 0.6; L.new(n2.outputs['Fac'], bm.inputs['Height']); L.new(bm.outputs['Normal'], P.inputs['Normal'])
    P.inputs['Roughness'].default_value = 0.85
    return m
M['grass'] = lawn_mat()
M['brick'] = pbr('Brick', T('brick_wall_001'), 1.4, tint='#E0835A', tint_fac=0.35, coord='Object', bright=1.1)
M['siding'] = pbr('Siding', T('wooden_planks'), 1.2, tint='#FFD45C', tint_fac=1.0, coord='Object', bright=2.4)
M['roof'] = pbr('Roof', T('wooden_planks'), 2.5, tint='#5A3E4E', tint_fac=0.8, coord='Object', bright=0.9)
M['floor_up'] = pbr('FloorUp', T('laminate_floor_02'), 1.2, coord='Object', bright=1.15)
M['plaster_up'] = pbr('PlasterUp', T('painted_plaster_wall'), 1.5, tint='#A9DCEB', tint_fac=0.75, coord='Object', bright=1.3)
M['plaster_apt'] = pbr('PlasterApt', T('white_plaster_02'), 1.5, tint='#BFE3D8', tint_fac=0.55, coord='Object', bright=1.1)
M['floor_apt'] = pbr('FloorApt', T('plank_flooring_04'), 1.0, coord='Object', bright=1.1)
M['earth'] = pbr('Earth', T('brown_mud_leaves_01'), 1.0, tint='#9A6A44', tint_fac=0.4, coord='Object', bright=1.05)
M['concrete'] = pbr('Concrete', T('concrete_floor_02'), 1.5, coord='Object', bright=1.2)
M['deck'] = pbr('Deck', T('wood_floor_deck'), 1.0, coord='Object', bright=1.2)
M['joist'] = pbr('Joist', T('wooden_planks'), 2.0, tint='#D9A066', tint_fac=0.5, coord='Object', bright=1.15)
M['white'] = mat_basic('TrimWhite', '#F7F4EE', 0.45)
M['door_red'] = mat_basic('DoorRed', '#D8402E', 0.4, coat=0.3)
M['hatch'] = pbr('Hatch', T('wooden_planks'), 2.0, tint='#6E8B52', tint_fac=0.7, coord='Object', bright=1.1)
M['glass'] = mat_basic('Glass', '#BFE6FF', 0.05, emit=0.6, emit_col='#DDF2FF')
M['dark'] = mat_basic('DarkGap', '#1A1410', 0.9)
M['cable'] = mat_basic('CableOrange', '#FF7A12', 0.35, coat=0.4)
M['fence'] = mat_basic('FenceWhite', '#FBF8F0', 0.5)
M['path'] = M['concrete']
M['rug'] = mat_basic('RugTeal', '#1F9E9A', 0.9)
M['rug2'] = mat_basic('RugCoral', '#F2765C', 0.9)
M['counter'] = mat_basic('CounterTop', '#F4F1EA', 0.25)
M['cab'] = mat_basic('CabMint', '#7FD3B8', 0.45)
M['sky'] = None

# ---------------- ground (with the cut-away: earth block in section on the +X side)
plane('Lawn', (0, -8.75, 0.004), (60, 14.5, 1), M['grass'])                  # front yard (y < -1.5), full width
plane('LawnL', (-17.25, 14.25, 0.004), (25.5, 31.5, 1), M['grass'])           # x < -4.5, y > -1.5
plane('LawnBack', (0.0, 18.5, 0.004), (9.0, 23.0, 1), M['grass'])            # behind the house (y > 7), x -4.5..4.5
plane('LawnFrontStrip', (0.0, -0.75, 0.004), (9.0, 1.5, 1), M['grass'])      # in front of the facade (y -1.5..0)
box('SoilFront', (0, -8.75, -1.5), (60, 14.5, 3.0), M['earth'])
# soil slab x[-30,4.5] y[-1.5,30] z[-3,0] around the den cavity x[-3.4,4.5] y[0.3,6.4] z[APTZ,0] (open to the cut)
box('SoilA', (-12.75, -0.6, -1.5), (34.5, 1.8, 3.0), M['earth'])
box('SoilB', (-12.75, 18.2, -1.5), (34.5, 23.6, 3.0), M['earth'])
box('SoilC', (-16.7, 3.35, -1.5), (26.6, 6.1, 3.0), M['earth'])
box('SoilBottom', (0.55, 3.35, (APTZ - 3.0) / 2), (7.9, 6.1, 3.0 + APTZ), M['earth'])
# ---------------- foundation (brick) between ground and house floor, front face with the hatch opening
def wall_with_hole(name, x0, x1, y, z0, z1, hx0, hx1, hz0, hz1, mat, th=0.22):
    box(name + '_a', ((x0 + hx0) / 2, y, (z0 + z1) / 2), (hx0 - x0, th, z1 - z0), mat)
    box(name + '_b', ((hx1 + x1) / 2, y, (z0 + z1) / 2), (x1 - hx1, th, z1 - z0), mat)
    if hz1 < z1: box(name + '_c', ((hx0 + hx1) / 2, y, (hz1 + z1) / 2), (hx1 - hx0, th, z1 - hz1), mat)
    if hz0 > z0: box(name + '_d', ((hx0 + hx1) / 2, y, (z0 + hz0) / 2), (hx1 - hx0, th, hz0 - z0), mat)
wall_with_hole('Foundation', HX0, HX1, 0.11, 0.0, FLOORZ - 0.15, HATCH_X - HATCH_W / 2, HATCH_X + HATCH_W / 2, 0.02, 0.02 + HATCH_H, M['brick'])
# hatch frame (white trim)
for nm, c, s in (('HFrameT', (HATCH_X, -0.005, 0.02 + HATCH_H + 0.03), (HATCH_W + 0.12, 0.05, 0.06)),
                 ('HFrameL', (HATCH_X - HATCH_W / 2 - 0.03, -0.005, 0.02 + HATCH_H / 2), (0.06, 0.05, HATCH_H + 0.06)),
                 ('HFrameR', (HATCH_X + HATCH_W / 2 + 0.03, -0.005, 0.02 + HATCH_H / 2), (0.06, 0.05, HATCH_H + 0.06))):
    box(nm, c, s, M['white'])
# the hatch door: hinge empty on its left edge (opens outward toward -Y)
HATCH = bpy.data.objects.new('HatchHinge', None); C_P.objects.link(HATCH)
HATCH.location = (HATCH_X - HATCH_W / 2 + 0.01, -0.01, 0.02)
hd = box('HatchDoor', (HATCH_W / 2 - 0.01, 0.0, HATCH_H / 2), (HATCH_W - 0.02, 0.045, HATCH_H - 0.01), M['hatch'], C_P, 0.006)
hd.parent = HATCH; hd.location = (HATCH_W / 2 - 0.01, 0.0, HATCH_H / 2)
for k in range(3):   # plank grooves / Z-brace
    br = box('HatchBrace%d' % k, (0, -0.03, 0), (HATCH_W - 0.08, 0.012, 0.06), M['hatch'], C_P); br.parent = hd
    br.location = (0, -0.03, -0.24 + 0.24 * k)
hk = lathe('HatchKnob', [(0, 0), (0.018, 0), (0.022, 0.03), (0.0, 0.04)], mat_basic('Brass', '#D9A440', 0.25, 1.0), C_P); hk.parent = hd
hk.location = (0.30, -0.025, 0.0); hk.rotation_euler = (math.radians(90), 0, 0)
HATCH_KNOB = hk
# small wooden steps inside the hatch down to the apartment floor
for k in range(3):
    ztop = -0.283 * (k + 1)
    box('Step%d' % k, (HATCH_X, 0.50 + k * 0.30, (ztop + APTZ) / 2), (0.95, 0.30, ztop - APTZ + 0.001), M['deck'])

# ---------------- house shell (upper level). Front wall with door + 2 windows; back wall; left side wall; NO right (+X) wall
def walls_upper():
    z0, z1 = FLOORZ - 0.15, CEILZ + 0.15
    zc = (z0 + z1) / 2; h = z1 - z0
    # front wall pieces around door (x -2.9..-2.0) and window (x 0.6..2.4, z 1.85..3.0)
    pieces = [(-4.5, -2.9, z0, z1), (-2.0, 0.6, z0, z1), (2.4, 4.5, z0, z1), (-2.9, -2.0, 3.05, z1), (0.6, 2.4, z0, 1.85), (0.6, 2.4, 3.0, z1)]
    for i, (a, b, c, d) in enumerate(pieces):
        box('FrontWall%d' % i, ((a + b) / 2, 0.11, (c + d) / 2), (b - a, 0.22, d - c), M['siding'])
        box('FrontWallIn%d' % i, ((a + b) / 2, 0.235, (c + d) / 2), (b - a, 0.03, d - c), M['plaster_up'])
    box('BackWall', (0, HY1 - 0.11, zc), (9.0, 0.22, h), M['siding'])
    box('BackWallIn', (0, HY1 - 0.235, zc), (9.0, 0.03, h), M['plaster_up'])
    box('LeftWall', (HX0 + 0.11, 3.5, zc), (0.22, 7.0, h), M['siding'])
    box('LeftWallIn', (HX0 + 0.235, 3.5, zc), (0.03, 7.0, h), M['plaster_up'])
walls_upper()
# right (+X) side wall: present for the exterior shots, hidden for the section (keyed in f_perf via SIDEWALL list)
SIDEWALL = [box('SideWallR', (HX1 - 0.11, 3.5, (FLOORZ - 0.15 + CEILZ + 0.15) / 2), (0.22, 7.0, CEILZ - FLOORZ + 0.3), M['siding']),
            box('SideFoundR', (HX1 - 0.11, 3.5, (FLOORZ - 0.15) / 2), (0.22, 7.0, FLOORZ - 0.15), M['brick'])]
# floor slab between the levels: joists + boards, visible in section as a thick wooden band
box('FloorBoards', (0, 3.5, FLOORZ - 0.02), (9.0, 7.0, 0.04), M['floor_up'])
box('Subfloor', (0, 3.5, FLOORZ - 0.075), (9.0, 7.0, 0.03), M['joist'])
for k in range(14):
    y = 0.35 + k * 0.48
    box('Joist%d' % k, (0, y, FLOORZ - 0.09 - 0.03), (9.0, 0.05, 0.06 + 0.0), M['joist'])
box('AptCeiling', (0, 3.5, APT_CEIL + 0.005), (9.0, 7.0, 0.01), M['plaster_apt'])
# ceiling + roof
box('Ceiling', (0, 3.5, CEILZ + 0.03), (9.0, 7.0, 0.06), M['white'])
def roof():
    me = bpy.data.meshes.new('Roof'); z0 = CEILZ + 0.06; zt = z0 + 2.2; ov = 0.45
    vs = [(HX0 - 0.3, -ov, z0), (HX1 + 0.05, -ov, z0), (HX1 + 0.05, 3.5, zt), (HX0 - 0.3, 3.5, zt),
          (HX0 - 0.3, HY1 + ov, z0), (HX1 + 0.05, HY1 + ov, z0)]
    fs = [(0, 1, 2, 3), (3, 2, 5, 4)]
    me.from_pydata(vs, [], fs); me.update(); o = OB.new('Roof', me); C_S.objects.link(o); me.materials.append(M['roof'])
    s = o.modifiers.new('Sol', 'SOLIDIFY'); s.thickness = 0.12; s.offset = 1.0
    g = bpy.data.meshes.new('Gable'); g.from_pydata([(HX0 + 0.0, 0, z0), (HX0, HY1, z0), (HX0, 3.5, zt - 0.08)], [], [(0, 1, 2)])
    go = OB.new('GableL', g); C_S.objects.link(go); g.materials.append(M['siding'])
    # attic in section: a dark-warm triangle face so the cut roof reads solid
    g2 = bpy.data.meshes.new('GableR'); g2.from_pydata([(HX1 - 0.02, -0.0, z0), (HX1 - 0.02, HY1, z0), (HX1 - 0.02, 3.5, zt - 0.08)], [], [(0, 1, 2)])
    go2 = OB.new('GableR', g2); C_S.objects.link(go2); g2.materials.append(M['joist'])
roof()
# front details: door, windows, porch steps, trim, gutter line
box('FrontDoor', (-2.45, 0.02, FLOORZ + 1.05), (0.9, 0.06, 2.1), M['door_red'], bevel=0.01)
lathe('DoorKnob', [(0, 0), (0.025, 0), (0.03, 0.04), (0, 0.05)], mat_basic('Brass2', '#E0AE4A', 0.25, 1.0)).location = (-2.1, -0.04, FLOORZ + 1.0)
OB['DoorKnob'].rotation_euler = (math.radians(90), 0, 0)
for k in range(3):
    box('PorchStep%d' % k, (-2.45, -0.35 - 0.3 * k + 0.3 * 0, (FLOORZ - 0.32 * k) / 2 - 0.0), (1.5, 0.3 + 0.0, FLOORZ - 0.32 * k), M['concrete'])
box('Window1Glass', (1.5, 0.12, 2.425), (1.8, 0.03, 1.15), M['glass'])
for nm, c, s in (('W1T', (1.5, 0.0, 3.03), (1.95, 0.08, 0.08)), ('W1B', (1.5, 0.0, 1.82), (2.0, 0.12, 0.08)), ('W1L', (0.58, 0.0, 2.425), (0.08, 0.08, 1.25)),
                 ('W1R', (2.42, 0.0, 2.425), (0.08, 0.08, 1.25)), ('W1M', (1.5, 0.05, 2.425), (0.05, 0.05, 1.15))):
    box(nm, c, s, M['white'])
box('TrimBase', (0, -0.02, FLOORZ - 0.12), (9.1, 0.06, 0.08), M['white'])
for x in (-4.47, 4.47): box('CornerTrim%.0f' % x, (x, -0.02, (FLOORZ + CEILZ) / 2), (0.1, 0.06, CEILZ - FLOORZ + 0.3), M['white'])
box('Gutter', (0, -0.42, CEILZ + 0.02), (9.4, 0.12, 0.1), M['white'])
# path + picket fence + the neighbour's yard (x < -5.5): hedge line along x=-5.2
box('Path', (-2.45, -3.5, 0.01), (1.2, 5.0, 0.02), M['concrete'])
for k in range(26):
    x = -12.0 + k * 0.33
    if -5.9 < x < -4.6: continue
    box('Picket%d' % k, (x, -4.2, 0.45), (0.08, 0.03, 0.9), M['fence'], bevel=0.008)
box('FenceRail', (-7.8, -4.22, 0.6), (8.6, 0.03, 0.06), M['fence'])
SHR = [AS.ph('shrub_01', 1.4, 'z'), AS.ph('shrub_02', 1.3, 'z'), AS.ph('shrub_03', 1.5, 'z')]
PP = [AS.ph('potted_plant_01', 0.9, 'z'), AS.ph('potted_plant_02', 1.1, 'z')]
for k, (x, y) in enumerate([(-4.05, -0.45), (2.7, -0.45), (3.4, -0.45), (-6.4, -1.0), (-6.9, 1.4)]):
    place(PP[k % 2], 'YardPot%d' % k, (x, y, 0.3 if k >= 3 else 0.0), k * 47)
# neighbour's house (left, partial) so the hook frame is dense
M['siding2'] = pbr('Siding2', T('wooden_planks'), 1.2, tint='#A8EBDD', tint_fac=1.0, coord='Object', bright=2.4)
box('NbrHouse', (-10.5, 2.5, 1.9), (6.0, 7.0, 3.8), M['siding2'])
box('NbrRoofBand', (-10.5, 2.5, 3.85), (6.2, 7.2, 0.12), M['white'])
box('NbrWindow', (-7.49, 0.8, 2.0), (0.04, 1.4, 1.1), M['glass'])
box('NbrDeck', (-7.0, 0.2, 0.15), (1.8, 3.0, 0.3), M['deck'])
place(AS.ph('watering_can_metal_01', 0.35, 'max'), 'NbrCan', (-6.5, -1.9, 0.0), 120)
place(AS.ph('exterior_aircon_unit', 0.8, 'max'), 'AirCon', (-3.6, -0.25, 0.0), 0)
place(AS.ph('garden_hose_wall_mounted_01', 0.5, 'max'), 'Hose', (3.4, -0.02, 0.35), 180)
place(AS.ph('metal_trash_can', 0.95, 'z'), 'Bin', (3.9, -0.6, 0.0), 15)
# street trees backdrop (big shrubs scaled) + sky dome
for k, (x, y, s) in enumerate([(-14, 9, 3.0), (-2, 14, 3.4), (3, 13, 3.2), (-8, 14, 2.6), (-16, -2, 2.4)]):
    place(SHR[k % 3], 'Tree%d' % k, (x, y, 0), k * 70, s)
SKY_IMG = os.path.join(PH, 'hdri', 'kloofendal_48d_partly_cloudy_puresky_1k.hdr')

# ---------------- UPPER LEVEL: family living room + kitchen corner (y 0.3..6.8), visible in section from +X
UP = FLOORZ
sofa = AS.ph('sofa_02', 2.1, 'max'); place(sofa, 'Sofa', (-2.2, 4.6, UP), -90)
place(AS.ph('throw_pillows_01', 0.9, 'max'), 'Pillows', (-2.25, 4.6, UP + 0.45), -90)
place(AS.ph('CoffeeTable_01', 1.0, 'max'), 'CoffeeTbl', (-0.8, 4.6, UP), 90)
tv_lib = AS.ph('Television_01', 1.0, 'max')
place(AS.ph('modern_wooden_cabinet', 1.5, 'max'), 'TVCab', (1.0, 6.55, UP), 180)
place(AS.ph('potted_plant_02', 1.2, 'z'), 'UpPlant', (3.7, 6.3, UP), 0)
place(AS.ph('modern_ceiling_lamp_01', 0.6, 'max'), 'UpLamp', (-1.6, 2.2, CEILZ - 0.55), 0)
place(AS.ph('wall_clock', 0.4, 'max'), 'UpClock', (-1.5, HY1 - 0.26, 2.7), 0).rotation_euler = (math.radians(90), 0, 0)
place(AS.ph('rubber_duck_toy', 0.18, 'max'), 'Duck', (0.4, 2.2, UP), 40)
place(AS.ph('side_table_01', 0.6, 'z'), 'SideTbl', (3.6, 1.0, UP), 0)
place(AS.ph('hanging_picture_frame_01', 0.7, 'max'), 'UpFrame', (-4.25, 3.0, 2.3), 90).rotation_euler = (math.radians(90), 0, math.radians(90))
box('UpRug', (0.5, 3.4, UP + 0.006), (3.6, 2.6, 0.012), M['rug2'])
# kitchen run along the front wall (inside), right part of the section: counter y 0.25..0.85, x 2.6..4.4
box('KCab', (3.45, 0.62, UP + 0.43), (1.9, 0.7, 0.86), M['cab'], bevel=0.01)
box('KTop', (3.45, 0.62, UP + 0.885), (1.95, 0.74, 0.05), M['counter'], bevel=0.005)
place(AS.ph('vintage_electric_kettle', 0.25, 'z'), 'UpKettle', (4.0, 0.55, UP + 0.91), 200)
place(AS.ph('wooden_cutting_board', 0.4, 'max'), 'UpBoard', (2.95, 0.6, UP + 0.91), 0)
# wall socket upstairs on the left wall... the extension cable is plugged in a socket low on the BACK of the kitchen cabinet side
SOCKET_UP = V((2.45, 0.27, UP + 0.30))
box('SocketPlate', SOCKET_UP + V((0, -0.005, 0)), (0.09, 0.012, 0.12), M['white'])

# ---------------- LOWER LEVEL: the secret apartment (warm, bright), x -3.4..3.6, y 0.3..6.4, z APTZ..APT_CEIL
LO = APTZ
box('AptFloor', (0.55, 3.35, LO - 0.02), (7.9, 6.1, 0.04), M['floor_apt'])
box('AptWallBack', (0.55, 6.36, (LO + APT_CEIL) / 2), (7.9, 0.04, APT_CEIL - LO), M['plaster_apt'])
box('AptWallL', (-3.38, 3.35, (LO + APT_CEIL) / 2), (0.04, 6.1, APT_CEIL - LO), M['plaster_apt'])
wall_with_hole('AptWallFront', -3.4, 4.5, 0.32, LO, APT_CEIL, HATCH_X - HATCH_W / 2, HATCH_X + HATCH_W / 2, 0.02, 0.02 + HATCH_H, M['plaster_apt'], th=0.04)
box('AptRug', (0.4, 3.6, LO + 0.006), (2.6, 1.9, 0.012), M['rug'])
# TV wall on the back wall: 3 TVs on crates (screens are emissive cards, keyed in f_perf)
crate = AS.ph('wooden_crate_01', 0.55, 'z')
for k, x in enumerate((-0.6, 0.4, 1.4)):
    place(crate, 'TVCrate%d' % k, (x, 5.95, LO), 0)
tv2 = AS.ph('television_02', 0.75, 'max')
TVS = []
for k, (x, yaw, s) in enumerate(((-0.6, 180, 1.0), (0.4, 180, 1.15), (1.4, 180, 1.0))):
    t_ = place(tv_lib if k == 1 else tv2, 'AptTV%d' % k, (x, 5.95, LO + 0.55), yaw, s); TVS.append(t_)
console = AS.ph('gaming_console', 0.32, 'max'); pad = AS.ph('gamepad', 0.16, 'max')
CONSOLES = [place(console, 'Console0', (-0.15, 5.65, LO + 0.0), 180), place(console, 'Console1', (0.95, 5.65, LO + 0.0), 160)]
PADS = [place(pad, 'Pad0', (0.15, 4.75, LO + 0.02), 200), place(pad, 'Pad1', (0.7, 4.85, LO + 0.02), 150)]
# bed corner (left, x -3) + crates + the logo box
place(AS.ph('vintage_day_bed', 2.0, 'max'), 'AptBed', (-2.6, 4.2, LO), 90)
place(AS.ph('cardboard_box_01', 0.5, 'max'), 'AptBox', (-2.9, 1.5, LO), 10)
place(AS.ph('plastic_crate_01', 0.5, 'max'), 'AptCrate', (-2.85, 2.2, LO), -5)
# kitchen nook (right of the section frame): counter + stove + microwave + kettle + pot, x 2.4..3.5 along y 2.0..3.6
box('AptCounter', (3.3, 5.9, LO + 0.42), (1.8, 0.7, 0.84), M['cab'], bevel=0.01)
box('AptCounterTop', (3.3, 5.9, LO + 0.865), (1.84, 0.74, 0.05), M['counter'])
STOVE = place(AS.ph('electric_stove', 0.6, 'max'), 'AptStove', (2.75, 5.9, LO + 0.89), 180)
MICRO = place(AS.ph('vintage_microwave', 0.5, 'max'), 'AptMicro', (3.85, 5.95, LO + 0.89), 180)
KETTLE = place(AS.ph('vintage_electric_kettle', 0.24, 'z'), 'AptKettle', (3.3, 5.8, LO + 0.89), 200)
POT = place(AS.ph('pot_enamel_01', 0.26, 'max'), 'AptPot', (2.75, 5.85, LO + 0.89 + 0.06), 0)
KITCHEN = [STOVE, MICRO, KETTLE, POT]
place(AS.ph('steel_frame_shelves_01', 1.1, 'max'), 'AptShelf', (-3.0, 5.75, LO), 90)
# hanging bulbs (ceiling): cord + socket + bulb (emissive), swaying slightly
bulb_lib = AS.ph('lightbulb_01', 0.12, 'max')
BULBS = []
for k, (x, y) in enumerate([(-1.6, 2.4), (-0.2, 3.0), (1.2, 2.4), (2.3, 3.4), (-1.0, 4.6), (0.9, 4.4), (-2.4, 3.6)]):
    hb = bpy.data.objects.new('BulbHang%d' % k, None); C_P.objects.link(hb); hb.location = (x, y, APT_CEIL)
    ln = 0.32 + 0.12 * (k % 3)
    cord = box('BulbCord%d' % k, (0, 0, -ln / 2), (0.008, 0.008, ln), mat_basic('Cord', '#2A2A2A', 0.5), C_P); cord.parent = hb; cord.location = (0, 0, -ln / 2)
    sk = lathe('BulbSock%d' % k, [(0, 0), (0.022, 0), (0.022, 0.05), (0.0, 0.055)], mat_basic('SockBlack', '#1E1E1E', 0.4), C_P)
    sk.parent = hb; sk.location = (0, 0, -ln - 0.05)
    b_ = bulb_lib.copy(); C_P.objects.link(b_); b_.parent = hb; b_.location = (0, 0, -ln - 0.05); b_.rotation_euler = (math.radians(180), 0, 0)
    glow = lathe('BulbGlow%d' % k, [(0, 0), (0.028, 0.01), (0.032, 0.04), (0.02, 0.07), (0, 0.075)], emit_mat('BulbEm%d' % k, '#FFD48A', 14), C_P)
    glow.parent = hb; glow.location = (0, 0, -ln - 0.125)
    lt = point('BulbLight%d' % k, (0, 0, 0), 45, '#FFC97A', 0.04, C_P); lt.parent = hb; lt.location = (0, 0, -ln - 0.09)
    BULBS.append((hb, [cord, sk, b_, glow]))
# string of small fairy lights along the back-wall top
FAIRY = []
for k in range(22):
    x = -3.2 + k * 0.32; z = APT_CEIL - 0.12 - 0.06 * math.sin(k * 0.9) ** 2
    f_ = lathe('Fairy%d' % k, [(0, 0), (0.016, 0.006), (0.016, 0.02), (0, 0.028)], emit_mat('FairyEm%d' % (k % 4), ['#FF6FA8', '#FFD25A', '#5AD8FF', '#9BFF6A'][k % 4], 10), C_P)
    f_.location = (x, 6.3, z); FAIRY.append(f_)
# the stolen power: power strip on the floor, an orange extension cable up the front-right wall, through the floor to the socket upstairs
STRIP = box('PowerStrip', (2.0, 5.3, LO + 0.025), (0.42, 0.08, 0.05), M['white'], C_P, 0.008)
def cable_path():
    pts = [V((2.0, 5.3, LO + 0.03)), V((2.3, 5.0, LO + 0.015)), V((2.55, 3.9, LO + 0.015)), V((2.55, 1.2, LO + 0.015)),
           V((2.45, 0.42, LO + 0.02)), V((2.45, 0.40, LO + 0.4)), V((2.45, 0.38, APT_CEIL - 0.05)), V((2.45, 0.30, FLOORZ - 0.03)),
           V((2.45, 0.29, FLOORZ + 0.05)), SOCKET_UP + V((0, 0.02, -0.08)), SOCKET_UP + V((0, 0.0, 0))]
    cu = bpy.data.curves.new('Cable', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.011; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (p.x, p.y, p.z, 1)
    o = OB.new('Cable', cu); C_P.objects.link(o); cu.materials.append(M['cable'])
    o.data.use_fill_caps = True
    return o, pts
CABLE, CABLE_PTS = cable_path()
# tally marks wall (the "three months" device): white chalk marks on the apartment left wall area near the bed, keyed in f_perf
# warm practical fill for the apartment (keeps faces readable) and a cool daylight fill upstairs
area('AptFill', (1.0, 3.0, APT_CEIL - 0.08), (0.0, 3.2, LO), 650, 3.5, '#FFE2B8', C_S, 'RECTANGLE')
area('UpFill', (0.5, 3.2, CEILZ - 0.1), (0.0, 3.2, UP), 380, 3.5, '#FFF4E4', C_S, 'RECTANGLE')
area('UpWindowSun', (1.5, -3.0, 4.2), (0.5, 3.0, UP), 900, 2.0, '#FFF0D0', C_S)
area('FamilyKey', (4.2, 1.0, 3.2), (2.9, 3.5, 2.0), 170, 1.6, '#FFF3E2', C_S)   # v206: window-side key on the family's faces
area('FamilyFill', (5.8, 3.6, 2.3), (2.9, 3.5, 2.1), 55, 2.0, '#EAF4FF', C_S)
# den right wall (cut side): only while the camera is INSIDE the den looking toward +X (keyed in f_perf)
DENWALL = box('DenWallR', (4.47, 3.35, (LO + APT_CEIL) / 2), (0.04, 6.1, APT_CEIL - LO), M['plaster_apt'])
point('DenCornerLight', (-1.6, 2.0, 0.7), 140, '#FFD9A8', 0.3, C_S)
area('DenCutFill', (4.4, 2.2, 0.75), (3.4, 3.0, 0.4), 90, 1.0, '#FFE6C8', C_S)
print('SET_DONE')
