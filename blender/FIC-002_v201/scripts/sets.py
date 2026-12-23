# exec'd from film.py: the four sets + story props.
#   R  restaurant (origin)          MAIN sits at (0,0) facing +Y at the chef's counter; WOMAN-A at (+0.80,0); chef behind at y~1.35
#   H  home party room (x=+40)      same seat layout relative to MAIN (so the orbit-wipe swap is invisible)
#   C  car at a junction (x=+80)    VAZ (teal) with MAIN driving; the red Volvo hits the driver side; later the wreck + police
import bpy, math, os, random
from mathutils import Vector, Matrix, Euler
from hlib import srgb, coll, link_to, mat_basic, emit_mat, pbr, import_glb, bake_root, key_hide, iter_fcurves
import assets as AS
V = Vector; OB = bpy.data.objects
PH = AS.PH; TEX = os.environ.get('FM_TEX', '/home/user/work/tex')
HX, CX = 40.0, 80.0
C_R = coll('SET_R'); C_H = coll('SET_H'); C_C = coll('SET_C'); C_P = coll('PROPS')
R_ = random.Random(11)

def box(name, c, size, mat, coll_, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat); link_to(o, coll_)
    if bevel:
        b = o.modifiers.new('Bv', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'ANGLE'
    return o

def plane(name, c, size, mat, coll_, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=c, rotation=[math.radians(a) for a in rot]); o = bpy.context.object
    o.name = name; o.scale = (size[0], size[1], 1); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat); link_to(o, coll_); return o

def img_mat(name, path, rough=0.5, emit=0.0, alpha=False, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True); t.name = 'IMG'
    L.new(t.outputs['Color'], P.inputs['Base Color']); P.inputs['Roughness'].default_value = rough; P.inputs['Metallic'].default_value = metal
    if alpha: L.new(t.outputs['Alpha'], P.inputs['Alpha'])
    if emit:
        L.new(t.outputs['Color'], P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value = emit
    return m

def lathe(name, prof, mat, coll_, seg=48):
    """revolve a (r, z) profile around Z"""
    me = bpy.data.meshes.new(name); vs = []; fs = []; n = len(prof)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for r, z in prof: vs.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(n - 1): fs.append((i * n + k, j * n + k, j * n + k + 1, i * n + k + 1))
    me.from_pydata(vs, [], fs); me.update()
    o = OB.new(name, me); coll_.objects.link(o); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    return o

def area(name, loc, target, energy, size, col='#FFFFFF', coll_=None, shape='DISK', cam=False):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = size; l.color = srgb(col); l.shape = shape
    o = OB.new(name, l); (coll_ or C_R).objects.link(o); o.location = loc
    o.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = cam
    return o

def point(name, loc, energy, col='#FFD9A0', r=0.05, coll_=None):
    l = bpy.data.lights.new(name, 'POINT'); l.energy = energy; l.color = srgb(col); l.shadow_soft_size = r
    o = OB.new(name, l); (coll_ or C_R).objects.link(o); o.location = loc; return o

def tint_mats(o, sat=1.2, rough_min=0.35):
    for s in o.material_slots:
        m = s.material
        if not m or not m.use_nodes or m.get('_tinted'): continue
        P = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not P: continue
        m['_tinted'] = 1
        if not P.inputs['Roughness'].is_linked: P.inputs['Roughness'].default_value = max(rough_min, P.inputs['Roughness'].default_value)

# ------------------------------------------------------------------ materials
M = {}
M['teal'] = pbr('Teal_Plaster', os.path.join(PH, 'painted_plaster_wall'), 1.2, tint='#1E9A9A', tint_fac=1.0, bump=0.3, coord='Object', bright=1.15)
M['parquet'] = pbr('Parquet', os.path.join(PH, 'herringbone_parquet'), 0.6, bump=0.3, coord='Object', bright=1.1)
M['marble'] = pbr('Marble', os.path.join(PH, 'marble_01'), 0.8, bump=0.2, coord='Object', bright=1.1)
M['woodfront'] = pbr('WoodFront', os.path.join(PH, 'wood_floor_deck'), 1.0, tint='#B86B3A', tint_fac=0.5, bump=0.3, coord='Object')
M['brass'] = mat_basic('Brass', '#D9A441', 0.28, 1.0)
M['silver'] = mat_basic('Silver', '#E8ECEF', 0.12, 1.0)
M['white'] = mat_basic('WhiteCeramic', '#F6F4F0', 0.2, 0.0, coat=0.6)
M['black'] = mat_basic('BlackMetal', '#1E1F22', 0.45, 0.6)
M['cream'] = mat_basic('Cream', '#F2E6CC', 0.6)
M['frost'] = emit_mat('FrostPanel', '#FFD9A6', 3.0)
M['pass_dark'] = mat_basic('PassInner', '#3A2A20', 0.7)
M['mustard'] = mat_basic('MustardVelvet', '#D59A1E', 0.75)
M['booth'] = mat_basic('BoothRed', '#B4283C', 0.6)
M['bulb'] = emit_mat('WarmBulb', '#FFC77A', 25.0)

# ================================================================== R: restaurant
plane('R_Floor', (0, 0, 0), (10, 9), M['parquet'], C_R)
for nm, c, sz in (('R_WallBack', (0, 2.6, 1.7), (10, 0.12, 3.4)), ('R_WallFront', (0, -3.6, 1.7), (10, 0.12, 3.4)),
                  ('R_WallL', (-4.4, -0.5, 1.7), (0.12, 7, 3.4)), ('R_WallR', (4.4, -0.5, 1.7), (0.12, 7, 3.4))):
    box(nm, c, sz, M['teal'], C_R)
box('R_Ceil', (0, -0.5, 3.4), (10, 7.5, 0.1), mat_basic('CeilWarm', '#F3E3C8', 0.8), C_R)
# wainscot + brass rail on every wall
for nm, c, sz in (('R_WainB', (0, 2.52, 0.5), (8.8, 0.05, 1.0)), ('R_WainF', (0, -3.52, 0.5), (8.8, 0.05, 1.0)),
                  ('R_WainL', (-4.32, -0.5, 0.5), (0.05, 6.9, 1.0)), ('R_WainR', (4.32, -0.5, 0.5), (0.05, 6.9, 1.0))):
    box(nm, c, sz, M['woodfront'], C_R)
    rc = V(c) + V((0, 0, 0.52)); box(nm + 'Rail', rc, (sz[0] + 0.01, sz[1] + 0.03, 0.04), M['brass'], C_R)
# chef's counter: marble top, wood front, brass foot rail. Top front edge y=0.30, top z=0.78
TOPZ = 0.78
box('R_CounterTop', (0, 0.61, TOPZ - 0.025), (4.2, 0.62, 0.05), M['marble'], C_R, 0.006)
box('R_CounterFront', (0, 0.72, 0.37), (4.1, 0.08, 0.74), M['woodfront'], C_R, 0.004)
box('R_CounterBack', (0, 0.88, 0.37), (4.1, 0.05, 0.74), M['woodfront'], C_R)
box('R_FootRail', (0, 0.62, 0.12), (4.0, 0.035, 0.035), M['brass'], C_R)
# kitchen pass on the back wall: warm frosted panel inside a brass frame, a shelf with bowls
box('R_PassInner', (0, 2.5, 1.55), (2.2, 0.05, 1.1), M['frost'], C_R)
for nm, c, sz in (('R_PassT', (0, 2.47, 2.12), (2.32, 0.08, 0.06)), ('R_PassB', (0, 2.47, 0.98), (2.32, 0.08, 0.06)),
                  ('R_PassL', (-1.13, 2.47, 1.55), (0.06, 0.08, 1.2)), ('R_PassR', (1.13, 2.47, 1.55), (0.06, 0.08, 1.2))):
    box(nm, c, sz, M['brass'], C_R)
box('R_PassShelf', (0, 2.32, 1.0), (2.3, 0.35, 0.04), M['marble'], C_R)
# back-wall shelves with wine either side of the pass
try:
    shelf = AS.ph('Shelf_01', 1.4); wine = AS.ph('wine_bottles_01', 0.32)
    for sx in (-2.4, 2.4):
        AS.place(shelf, C_R, (sx, 2.38, 1.0), (0, 0, 180))
        for k, z in enumerate((1.12, 1.52, 1.92)):
            AS.place(wine, C_R, (sx + 0.25 * (k - 1), 2.36, z), (0, 0, 30 * k))
except Exception as e: print('shelf', e)
# pendants over the counter (3) with warm bulbs + point lights
try:
    pend = AS.glb('pendant', 1.0, 'z')
    for k, px in enumerate((-1.3, 0.0, 1.3)):
        p = AS.place(pend, C_R, (px, 0.75, 3.4 - 1.0)); tint_mats(p)
except Exception as e: print('pendant', e)
for k, px in enumerate((-1.3, 0.0, 1.3)):
    b = lathe('R_Bulb%d' % k, [(0.0, 0.0), (0.035, 0.02), (0.045, 0.06), (0.03, 0.1), (0.0, 0.11)], M['bulb'], C_R)
    b.location = (px, 0.75, 2.28); b.visible_shadow = False
    point('R_PendL%d' % k, (px, 0.75, 2.22), 70, '#FFC98A', 0.06)
# room lights: big soft key from the camera side (behind the chef) + warm fill + cool rim from the dining room
area('R_Key', (0.6, 2.0, 2.6), (0, 0, 1.2), 260, 2.4, '#FFF1E0')
area('R_Fill', (-2.5, -1.6, 2.4), (0, 0.4, 1.0), 120, 3.0, '#FFE2C2')
area('R_Rim', (2.8, -2.2, 2.6), (0, 0.2, 1.3), 160, 2.0, '#BFE6FF')
area('R_Ceil1', (0, -1.8, 3.3), (0, -1.8, 0), 220, 4.0, '#FFE9CF')
# dining room behind the diners: round tables with chairs and candles, booths on the front wall, plants, frames, sconces
try:
    rt = AS.ph('round_wooden_table_01', 0.95, 'x'); ch2 = AS.ph('painted_wooden_chair_01', 0.95, 'z')
    cand = AS.glb('candle', 0.28, 'z'); wg = AS.glb('wineglass', 0.21, 'z')
    for (tx, ty) in ((-2.6, -1.4), (0.2, -2.2), (2.7, -1.3), (-1.2, -2.7), (1.6, -2.85)):
        AS.place(rt, C_R, (tx, ty, 0))
        for a in (0, 120, 240):
            ca = math.radians(a + 30); AS.place(ch2, C_R, (tx + 0.62 * math.cos(ca), ty + 0.62 * math.sin(ca), 0), (0, 0, a + 30 + 90))
        c_ = AS.place(cand, C_R, (tx, ty, 0.76)); tint_mats(c_)
        AS.place(wg, C_R, (tx + 0.2, ty + 0.1, 0.76))
        fl = lathe('R_Flame', [(0, 0), (0.008, 0.01), (0.006, 0.03), (0, 0.045)], emit_mat('Flame', '#FFB24A', 20), C_R)
        fl.location = (tx, ty, 0.76 + 0.28); fl.visible_shadow = False
except Exception as e: print('dining', e)
for k, (bx, by, rz) in enumerate(((-4.15, -1.0, 90), (4.15, -1.0, -90))):
    box('R_Booth%d' % k, (bx, by, 0.25), (0.5, 1.8, 0.5), M['booth'], C_R, 0.04)
    box('R_BoothB%d' % k, (bx + (-0.18 if bx < 0 else 0.18), by, 0.75), (0.16, 1.8, 0.9), M['booth'], C_R, 0.05)
try:
    for nm, loc, s in (('potted_plant_02', (-3.9, 2.1, 0), 1.6), ('potted_plant_02', (3.85, 2.05, 0), 1.75),
                       ('potted_plant_01', (-3.9, -3.1, 0), 1.3), ('potted_plant_04', (3.9, -3.1, 0), 1.1)):
        AS.place(AS.ph(nm, s, 'z'), C_R, loc, (0, 0, R_.uniform(0, 360)))
    fr = AS.ph('fancy_picture_frame_01', 0.9)
    for loc, rz in (((-4.33, 0.6, 1.9), 90), ((-4.33, -1.9, 1.9), 90), ((4.33, 0.6, 1.9), -90), ((4.33, -1.9, 1.9), -90)):
        AS.place(fr, C_R, loc, (90, 0, rz))
    sc_ = AS.ph('industrial_wall_sconce', 0.35)
    for loc, rz in (((-4.3, -0.65, 2.2), 90), ((4.3, -0.65, 2.2), -90), ((-1.5, -3.5, 2.2), 0), ((1.5, -3.5, 2.2), 0)):
        AS.place(sc_, C_R, loc, (0, 0, rz)); point('R_Sconce', V(loc) + V((0, 0, -0.05)), 25, '#FFC98A', 0.05)
except Exception as e: print('decor', e)
# diners' chairs (MAIN at x=0, WOMAN-A at x=+0.8, two empty further along) and place settings
try:
    dch = AS.ph('dining_chair_02', 0.95, 'z')
    for k, x in enumerate((-0.85, 0.0, 0.80, 1.65)):
        c_ = AS.place(dch, C_R, (x, -0.20, 0), (0, 0, 180), name='R_Chair%d' % k)   # the asset faces -Y?; corrected in test
    pls = AS.glb('placeset', 0.55, 'x')
    for x in (-0.85, 1.65): AS.place(pls, C_R, (x, 0.55, TOPZ))
except Exception as e: print('chairs', e)

# ================================================================== H: home party room (x = HX)
plane('H_Floor', (HX, 0, 0), (9, 8), pbr('HomeFloor', os.path.join(PH, 'wood_floor_deck'), 0.8, bump=0.3, coord='Object', bright=1.15), C_H)
M['hwall'] = pbr('Home_Wall', os.path.join(PH, 'painted_plaster_wall'), 1.2, tint='#2A7FB8', tint_fac=1.0, bump=0.3, coord='Object', bright=1.2)
for nm, c, sz in (('H_WallBack', (HX, 2.6, 1.5), (9, 0.12, 3.0)), ('H_WallFront', (HX, -3.4, 1.5), (9, 0.12, 3.0)),
                  ('H_WallL', (HX - 4.0, -0.4, 1.5), (0.12, 6.2, 3.0)), ('H_WallR', (HX + 4.0, -0.4, 1.5), (0.12, 6.2, 3.0))):
    box(nm, c, sz, M['hwall'], C_H)
box('H_Ceil', (HX, -0.4, 3.0), (9, 6.4, 0.1), mat_basic('HomeCeil', '#F4EEE4', 0.8), C_H)
# dining table: same top height + front edge as the counter
box('H_TableTop', (HX, 0.68, TOPZ - 0.025), (2.0, 0.9, 0.05), pbr('HomeTable', os.path.join(PH, 'wood_floor_deck'), 1.5, tint='#C98A4E', tint_fac=0.4, bump=0.2, coord='Object'), C_H, 0.01)
for lx in (-0.9, 0.9):
    for ly in (0.32, 1.04): box('H_TableLeg', (HX + lx, ly, 0.37), (0.06, 0.06, 0.74), M['black'], C_H)
box('H_Cloth', (HX, 0.68, TOPZ + 0.001), (2.04, 0.94, 0.004), mat_basic('Runner', '#C8323C', 0.8), C_H)
# window on the back-left (blue night outside, readable), door on the right, wall switch by the door
box('H_WinGlow', (HX - 2.2, 2.55, 1.6), (1.4, 0.04, 1.4), emit_mat('NightWin', '#3B6FD8', 2.2), C_H)
for nm, c, sz in (('H_WinT', (HX - 2.2, 2.5, 2.33), (1.52, 0.08, 0.07)), ('H_WinB', (HX - 2.2, 2.5, 0.87), (1.52, 0.12, 0.07)),
                  ('H_WinM', (HX - 2.2, 2.5, 1.6), (0.05, 0.08, 1.46)), ('H_WinL', (HX - 2.93, 2.5, 1.6), (0.07, 0.08, 1.46)),
                  ('H_WinR', (HX - 1.47, 2.5, 1.6), (0.07, 0.08, 1.46))):
    box(nm, c, sz, mat_basic('WinFrame', '#F4F1EA', 0.5), C_H)
box('H_Door', (HX + 2.6, 2.53, 1.05), (0.95, 0.06, 2.1), mat_basic('DoorWhite', '#EFE9DD', 0.45), C_H, 0.01)
box('H_DoorKnob', (HX + 2.25, 2.48, 1.0), (0.05, 0.05, 0.05), M['brass'], C_H)
box('H_SwitchPlate', (HX + 1.95, 2.535, 1.25), (0.09, 0.012, 0.13), mat_basic('SwitchPlate', '#FAFAFA', 0.4), C_H)
SW = box('H_Switch', (HX + 1.95, 2.528, 1.25), (0.025, 0.012, 0.045), mat_basic('Rocker', '#FFFFFF', 0.4), C_H)
# banner on the back wall
ban = plane('H_Banner', (HX + 0.0, 2.53, 2.35), (2.6, 0.455), img_mat('BannerM', os.path.join(TEX, 'banner.png'), 0.6, alpha=True), C_H, rot=(90, 0, 0))
ban.data.materials[0].blend_method = 'BLEND' if hasattr(ban.data.materials[0], 'blend_method') else None
# string lights along the ceiling edge (bulbs = emissive spheres; switch on at the party)
SL_BULBS = []
M['sl'] = emit_mat('StringBulb', '#FFD27A', 0.0)
for k in range(26):
    t = k / 25.0; x = HX - 3.6 + 7.2 * t; z = 2.75 - 0.18 * math.sin(math.pi * ((t * 3) % 1.0))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.025, location=(x, 2.45, z), segments=10, ring_count=6)
    b = bpy.context.object; b.name = 'H_SL'; b.data.materials.append(M['sl']); link_to(b, C_H); b.visible_shadow = False; SL_BULBS.append(b)
# sofa + side table + lamp + plants + frames + balloons + presents
try:
    AS.place(AS.ph('sofa_02', 2.1, 'x'), C_H, (HX - 2.4, -2.7, 0), (0, 0, 0))
    AS.place(AS.ph('modern_coffee_table_01', 1.0, 'x'), C_H, (HX - 2.4, -1.7, 0))
    AS.place(AS.ph('side_table_01', 0.6, 'z'), C_H, (HX + 3.4, 2.1, 0))
    AS.place(AS.ph('potted_plant_02', 1.5, 'z'), C_H, (HX - 3.6, 2.1, 0))
    AS.place(AS.ph('potted_plant_02', 1.5, 'z'), C_H, (HX + 3.5, -2.9, 0))
    AS.place(AS.ph('standing_picture_frame_01', 0.25, 'z'), C_H, (HX + 3.4, 2.1, 0.6), (0, 0, 200))
    hf = AS.ph('hanging_picture_frame_02', 0.7)
    for loc in ((HX - 3.93, 0.4, 1.7), (HX - 3.93, -1.2, 1.6)): AS.place(hf, C_H, loc, (90, 0, 90))
    AS.place(AS.ph('wall_clock', 0.4), C_H, (HX + 3.93, 0.2, 2.0), (90, 0, -90))
    bal = AS.glb('balloons', 1.3, 'z')
    for k, (bx, by) in enumerate(((HX + 3.1, 1.9), (HX - 1.4, 2.0))):
        b_ = AS.place(bal, C_H, (bx, by, 1.15), (0, 0, 70 * k), name='H_Balloons%d' % k); tint_mats(b_)
except Exception as e: print('home decor', e)
try:
    hch = AS.ph('dining_chair_02', 0.95, 'z')
    for k, x in enumerate((-0.8, 0.0, 0.8)):
        AS.place(hch, C_H, (HX + x, -0.20, 0), (0, 0, 180), name='H_Chair%d' % k)
    AS.place(hch, C_H, (HX - 0.4, 1.55, 0), (0, 0, 0), name='H_ChairFar')
except Exception as e: print('home chairs', e)
# lights: dusk (one warm lamp) before the switch, then the party key
H_LAMP = point('H_Lamp', (HX + 3.4, 2.1, 1.0), 120, '#FFB86B', 0.1, C_H)
H_KEY = area('H_Key', (HX + 0.4, 2.1, 2.7), (HX, 0, 1.2), 0.0, 2.6, '#FFF0DE', C_H)
H_FILL = area('H_Fill', (HX - 2.0, -2.0, 2.6), (HX, 0.4, 1.0), 0.0, 3.0, '#FFE4C8', C_H)
H_DUSK = area('H_Dusk', (HX - 2.2, 2.2, 1.8), (HX, -0.5, 1.2), 260, 1.6, '#6E9BFF', C_H)
H_CEIL = area('H_Ceil1', (HX, -0.6, 2.9), (HX, -0.6, 0), 0.0, 3.5, '#FFE9CF', C_H)

# ================================================================== C: car + junction (x = CX)
plane('C_Road', (CX, 0, 0), (60, 60), pbr('Asphalt', os.path.join(PH, 'asphalt_02'), 0.25, bump=0.3, coord='Object', bright=1.25), C_C)
# kerbs + pavements on the four corners, zebra + stop line markings
M['pave'] = pbr('Pavement', os.path.join(PH, 'concrete_floor_02'), 0.5, bump=0.3, coord='Object', bright=1.25)
M['paint'] = mat_basic('RoadPaint', '#F4F4F0', 0.5)
for sx in (-1, 1):
    for sy in (-1, 1):
        box('C_Pave', (CX + sx * 17, sy * 17, 0.07), (20, 20, 0.14), M['pave'], C_C)
for k in range(8): box('C_Zebra', (CX - 3.2 + k * 0.9, -6.0, 0.006), (0.45, 1.6, 0.01), M['paint'], C_C)
box('C_StopLine', (CX + 1.8, -7.35, 0.006), (3.4, 0.3, 0.01), M['paint'], C_C)
for k in range(8): box('C_Lane', (CX, -9 - k * 3.0, 0.006), (0.14, 1.5, 0.01), M['paint'], C_C)
for k in range(8): box('C_LaneX', (CX + 9 + k * 3.0, 0, 0.006), (1.5, 0.14, 0.01), M['paint'], C_C)
for k in range(8): box('C_LaneX', (CX - 9 - k * 3.0, 0, 0.006), (1.5, 0.14, 0.01), M['paint'], C_C)
CAR_DY = -10.5
# buildings: lit shopfront blocks around the junction (procedural facades with warm windows)
M['bld'] = [pbr('Brick', os.path.join(PH, 'red_brick_03'), 0.6, bump=0.3, coord='Object', bright=1.2),
            pbr('BldBeige', os.path.join(PH, 'beige_wall_001'), 0.5, bump=0.3, coord='Object', bright=1.2)]
M['win'] = emit_mat('ShopWin', '#FFC47A', 4.0); M['win2'] = emit_mat('ShopWin2', '#9FD8FF', 3.0)
for k, (bx, by, w, d, h) in enumerate(((-12, 14, 14, 8, 9), (12, 14, 14, 8, 12), (-12, -14, 14, 8, 10), (12, -14, 14, 8, 8),
                                       (-12, 30, 14, 8, 14), (12, 30, 14, 8, 10))):
    b = box('C_Bld%d' % k, (CX + bx, by, h / 2), (w, d, h), M['bld'][k % 2], C_C)
    fy = by - d / 2 - 0.02 if by > 0 else by + d / 2 + 0.02
    fx = bx + w / 2 + 0.02 if bx < 0 else bx - w / 2 - 0.02
    for row in range(int(h // 3)):
        for col_ in range(4):
            mw = M['win'] if (row + col_ + k) % 3 else M['win2']
            box('C_Win', (CX + fx, by - d / 2 + 1.2 + col_ * (d - 2.4) / 3, 1.6 + row * 3), (0.04, 1.1, 1.4), mw, C_C)
            box('C_WinF', (CX + bx - w / 2 + 1.5 + col_ * (w - 3) / 3, fy, 1.6 + row * 3), (1.3, 0.04, 1.4), mw, C_C)
# streetlights (warm) along both roads
for k, (lx, ly) in enumerate(((5.0, -8), (5.0, -20), (-5.0, 9), (5.0, 9), (-9, 5.2), (9, -5.2))):
    box('C_Pole', (CX + lx, ly, 3.0), (0.12, 0.12, 6.0), M['black'], C_C)
    hd = box('C_LampHead', (CX + lx - 0.5 * (1 if lx > 0 else -1), ly, 6.0), (1.0, 0.25, 0.12), M['black'], C_C)
    gl = box('C_LampGlow', (CX + lx - 0.5 * (1 if lx > 0 else -1), ly, 5.93), (0.7, 0.18, 0.02), emit_mat('StreetGlow', '#FFC47A', 30), C_C)
    gl.visible_shadow = False
    point('C_StreetL%d' % k, (CX + lx - 0.6 * (1 if lx > 0 else -1), ly, 5.7), 900, '#FFC47A', 0.3, C_C)
# traffic light on the far-right corner, facing the car (car drives +Y); red lamp emission keyed later
try:
    tl = AS.glb('tlight2', 3.6, 'z'); TL = AS.place(tl, C_C, (CX + 7.6, 7.6, 0.14), (0, 0, 180), name='C_TrafficLight'); tint_mats(TL)
    TL2 = AS.place(tl, C_C, (CX + 7.6, -7.6, 0.14), (0, 0, 180), name='C_TrafficLight2'); tint_mats(TL2)
except Exception as e: print('tlight', e); TL = None
TL_RED = lathe('C_RedLamp', [(0, 0), (0.11, 0.0), (0.11, 0.02), (0, 0.03)], emit_mat('RedLamp', '#FF2A1A', 30), C_C)
TL_RED.rotation_euler = (math.radians(90), 0, 0); TL_RED.location = (CX + 7.6, 7.45, 3.0); TL_RED.visible_shadow = False
point('C_RedGlow', (CX + 7.6, 7.25, 3.0), 60, '#FF3A2A', 0.1, C_C)
# MAIN's car: the teal VAZ, driving +Y, stopped behind the stop line. Driver = left side (-X)
CAR = None; CAR_MESHES = []
try:
    root, ms = import_glb('/home/user/work/assets/sfm/sedan2.glb', C_C, 'C_Car', target_size=4.5)
    root.location = (CX + root.location.x + 1.55, root.location.y + 0.6 + CAR_DY, root.location.z)
    CAR = root; CAR_MESHES = ms; AS.CREDITS.append(('sf', 'sedan2'))
    for o in ms: tint_mats(o)
except Exception as e: print('car', e)
# the red Volvo that comes from the left (-X) along the cross street, nose toward +X
VOLVO = None
try:
    vr, vms = import_glb('/home/user/work/assets/sfm/volvo.glb', C_C, 'C_Volvo', target_size=4.6)
    AS.CREDITS.append(('sf', 'volvo'))
    # the pack holds two cars side by side: keep the red one (x<0 half), hide the blue one
    bpy.context.view_layer.update()
    for o in vms:
        cx_ = sum((o.matrix_world @ V(c)).x for c in o.bound_box) / 8
        if cx_ > 0: o.hide_render = True; o.hide_viewport = True
    VOLVO = vr; VOLVO_MESHES = [o for o in vms if not o.hide_render]
except Exception as e: print('volvo', e)
# sky for the car set: blue dusk gradient dome (readable, never black)
skm = bpy.data.materials.new('DuskSky'); skm.use_nodes = True; N = skm.node_tree.nodes; L = skm.node_tree.links
for n in list(N):
    if n.type == 'BSDF_PRINCIPLED': N.remove(n)
gc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(gc.outputs['Object'], sep.inputs[0])
rp = N.new('ShaderNodeValToRGB'); L.new(sep.outputs['Z'], rp.inputs['Fac'])
rp.color_ramp.elements[0].color = (*srgb('#F2A65A'), 1); rp.color_ramp.elements[0].position = 0.0
rp.color_ramp.elements[1].color = (*srgb('#1E3FA0'), 1); rp.color_ramp.elements[1].position = 0.5
e_ = rp.color_ramp.elements.new(0.15); e_.color = (*srgb('#6C7FD8'), 1)
em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.6; L.new(rp.outputs['Color'], em.inputs['Color'])
L.new(em.outputs[0], N['Material Output'].inputs[0])
bpy.ops.mesh.primitive_uv_sphere_add(radius=90, location=(CX, 0, 0), segments=32, ring_count=16)
dome = bpy.context.object; dome.name = 'C_Sky'; dome.data.materials.append(skm); link_to(dome, C_C)
dome.scale = (1, 1, 1); dome.visible_shadow = False
for p in dome.data.polygons: p.use_smooth = True
# junction fill: cool moon fill + warm bounce so faces in the car read
area('C_Moon', (CX - 20, -10, 25), (CX, 0, 0), 2500, 10, '#9DB8FF', C_C)

for _a in (('soup2', 0.16, 'x'), ('cake2', 0.20, 'x'), ('partyhat', 0.15, 'z'), ('police', 4.8, 'x')):
    try: AS.glb(*_a)
    except Exception as e: print('preload', _a, e)
AS.hide_lib()
if VOLVO is not None:
    VOLVO.location = V((CX - 20.0, -4.5, 0)) + VOLVO.location
print('SETS_DONE')
