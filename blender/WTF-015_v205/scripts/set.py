"""WTF-015 v201 stage 1: six sets side by side (X offsets), props, devices. Built to the client VO from the start.
blender -b --factory-startup --python set.py -- ASSETS_DIR WTF012_BLEND OUT.blend
Sets (X origin): S1 HOME 0 | S2 OFFICE 40 | S3 BALCONY 80 | S4 HOSPITAL 140 | S5 MRI 200 | S6 RECOVERY 240"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slib import *
from mathutils import Vector, Euler
AS, W12, OUT = sys.argv[sys.argv.index('--') + 1:][:3]
SF = os.path.join(AS, 'sf')
HERE = os.path.dirname(os.path.abspath(__file__))
LOGO_DARK = os.path.join(HERE, '..', '..', 'assets', 'brand', 'DaKrasFilms_logo_dark.png')
LOGO_WHITE = os.path.join(HERE, '..', '..', 'assets', 'brand', 'DaKrasFilms_logo_white.png')
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene
C_SET = coll('SET'); C_PR = coll('PROPS'); C_DEV = coll('DEVICES')
R = math.radians

# ---------- world: camera sees a clean aqua gradient (no clouds); everything else gets soft sky light
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links
tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.1; mr.inputs['From Max'].default_value = 0.6
L.new(sep.outputs['Z'], mr.inputs['Value'])
ramp = N.new('ShaderNodeValToRGB'); L.new(mr.outputs['Result'], ramp.inputs[0])
ramp.color_ramp.elements[0].color = (*srgb('#d9f4ff'), 1); ramp.color_ramp.elements[1].color = (*srgb('#1fb8e8'), 1)
bg_cam = N.new('ShaderNodeBackground'); L.new(ramp.outputs[0], bg_cam.inputs[0]); bg_cam.inputs[1].default_value = 1.0
bg_lit = N.new('ShaderNodeBackground'); bg_lit.inputs[0].default_value = (*srgb('#cfeeff'), 1); bg_lit.inputs[1].default_value = 0.9
lp = N.new('ShaderNodeLightPath'); mx = N.new('ShaderNodeMixShader')
L.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); L.new(bg_lit.outputs[0], mx.inputs[1]); L.new(bg_cam.outputs[0], mx.inputs[2])
L.new(mx.outputs[0], N['World Output'].inputs[0])
for n in list(N):
    if n.name == 'Background': N.remove(n)
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.2; sun.data.angle = R(3)
sun.data.color = srgb('#fff2dc'); sun.rotation_euler = (R(48), R(8), R(-35)); C_SET.objects.link(sun)
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass

# ---------- helpers
def box(name, size, loc, mat, c=C_SET, rot=(0, 0, 0), bev=0.01):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = size; link_to(o, c); o.data.materials.append(mat)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bev: bevel_all(o, bev, 2)
    return o
def cyl(name, r, h, loc, mat, c=C_SET, rot=(0, 0, 0), v=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=v)
    o = bpy.context.object; o.name = name; link_to(o, c); o.data.materials.append(mat); bpy.ops.object.shade_smooth(); return o
def area(name, loc, rot, energy, size, col, c=C_SET):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = srgb(col)
    o = bpy.data.objects.new(name, ld); o.location = loc; o.rotation_euler = rot; c.objects.link(o); return o
def place(fn, name, size, axis, loc, rotz=0.0, c=C_PR):
    r, ms = import_glb(os.path.join(SF, fn), c, name, size, axis)
    r.rotation_euler = (0, 0, R(rotz)); bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(cc) for o in ms for cc in o.bound_box]
    cx = (min(p.x for p in pts) + max(p.x for p in pts)) / 2; cy = (min(p.y for p in pts) + max(p.y for p in pts)) / 2
    zmin = min(p.z for p in pts)
    r.location = (r.location.x + loc[0] - cx, r.location.y + loc[1] - cy, r.location.z + loc[2] - zmin)
    bpy.context.view_layer.update(); return r, ms
def top_z(x, y, z0=4.0):
    dg = bpy.context.evaluated_depsgraph_get()
    hit, loc, *_ = sc.ray_cast(dg, Vector((x, y, z0)), Vector((0, 0, -1)))
    return loc.z if hit else None
def img_mat(name, path, rough=0.4, emit=0.0, alpha=True):
    m = bpy.data.materials.new(name); m.use_nodes = True; Nn = m.node_tree.nodes; Ll = m.node_tree.links; P = Nn['Principled BSDF']
    t = Nn.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True)
    Ll.new(t.outputs['Color'], P.inputs['Base Color']); P.inputs['Roughness'].default_value = rough
    if alpha: Ll.new(t.outputs['Alpha'], P.inputs['Alpha'])
    if emit: Ll.new(t.outputs['Color'], P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value = emit
    return m
def decal(name, path, loc, size, rot, c=C_PR, rough=0.4, emit=0.0):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = (size[0], size[1], 1); link_to(o, c); o.data.materials.append(img_mat(name + 'Mat', path, rough, emit)); return o
def room(X, name, wall_hex, floor_hex, depth=4.0, width=7.0, back_y=2.0, h=3.0, window=None, accent=None, lawn_z=-0.3):
    """floor + back wall (+ optional window opening x0..x1, z0..z1) + side walls. Camera side (-Y) open."""
    fm = mat_basic(name + 'Floor', floor_hex, rough=0.35); wm = mat_basic(name + 'Wall', wall_hex, rough=0.75)
    box(name + '_Floor', (width, depth + 3, 0.1), (X, back_y - (depth + 3) / 2, -0.05), fm, bev=0)
    if window:
        x0, x1, z0, z1 = window; x0 += X; x1 += X
        segs = [((X - width / 2, x0), (0, h)), ((x1, X + width / 2), (0, h)), ((x0, x1), (0, z0)), ((x0, x1), (z1, h))]
        for k, ((a, b), (c0, c1)) in enumerate(segs):
            box(f'{name}_Back{k}', (b - a, 0.15, c1 - c0), ((a + b) / 2, back_y + 0.075, (c0 + c1) / 2), wm, bev=0)
        fr = mat_basic(name + 'Frame', '#f7f7f2', 0.35)
        for k, (sz, lc) in enumerate([((x1 - x0 + 0.1, 0.2, 0.06), ((x0 + x1) / 2, back_y + 0.02, z0)),
                                      ((x1 - x0 + 0.1, 0.2, 0.06), ((x0 + x1) / 2, back_y + 0.02, z1)),
                                      ((0.06, 0.2, z1 - z0), (x0, back_y + 0.02, (z0 + z1) / 2)),
                                      ((0.06, 0.2, z1 - z0), (x1, back_y + 0.02, (z0 + z1) / 2)),
                                      ((0.05, 0.12, z1 - z0), ((x0 + x1) / 2, back_y + 0.05, (z0 + z1) / 2))]):
            box(f'{name}_WinFrame{k}', sz, lc, fr, bev=0.005)
        box(name + '_Sill', (x1 - x0 + 0.3, 0.3, 0.05), ((x0 + x1) / 2, back_y - 0.08, z0 - 0.02), fr, bev=0.005)
        # outside: a sunlit lawn so the window never shows a void
        box(name + '_Lawn', (60, 40, 0.1), (X, back_y + 21, lawn_z), mat_basic(name + 'Grass', '#4fb84a', 0.8), bev=0)
    else:
        box(name + '_Back', (width, 0.15, h), (X, back_y + 0.075, h / 2), wm, bev=0)
    for s in (-1, 1):
        box(f'{name}_Side{s}', (0.15, depth + 3, h), (X + s * width / 2, back_y - (depth + 3) / 2, h / 2), wm, bev=0)
    if accent:
        box(name + '_Band', (width, 0.03, 0.18), (X, back_y - 0.01, 1.05), mat_basic(name + 'Band', accent, 0.5), bev=0)
    box(name + '_Skirt', (width, 0.04, 0.1), (X, back_y - 0.02, 0.05), mat_basic(name + 'Skirt', '#ffffff', 0.4), bev=0)

# ======================= S1 HOME (X=0): reading corner, window behind her
X = 0.0
room(X, 'Home', '#2bb3a6', '#c98d55', window=(-1.9, 0.0, 0.85, 2.45), accent=None)
place('bookshelf.glb', 'Bookshelf', 2.0, 'z', (X + 1.25, 1.83, 0), rotz=90)
place('lamp.glb', 'Lamp', 1.75, 'z', (X + 2.4, 1.45, 0), rotz=200)
place('plant.glb', 'Plant', 1.35, 'z', (X - 2.6, 1.35, 0))
place('plant2.glb', 'Plant2', 0.7, 'z', (X - 0.95, 1.86, 0.85))            # on the window sill
place('table.glb', 'ReadTable', 1.45, 'x', (X + 0.0, 0.05, 0), rotz=180)
TOP1 = top_z(X + 0.0, 0.05) or 0.76
print('TABLE_TOP', TOP1)
bk, _ = place('book.glb', 'Book', 0.38, 'x', (X - 0.05, 0.1, TOP1), rotz=0)
# closed book stack with the DA KRAS FILMS cover (logo read #1, 0-2.2 s)
cov = mat_basic('BookCover', '#f4efe3', 0.45)
for k, (hx, z) in enumerate([('#c0392b', 0.0), ('#1f5fa8', 0.045), ('#f4efe3', 0.09)]):
    box(f'BookStack{k}', (0.30, 0.22, 0.042), (X + 0.48, 0.02, TOP1 + 0.021 + z), mat_basic(f'BookC{k}', hx, 0.45), c=C_PR, rot=(0, 0, R(8 - k * 6)), bev=0.006)
decal('LogoBook', LOGO_DARK, (X + 0.48, 0.02, TOP1 + 0.134), (0.24, 0.07), (0, 0, R(-4)))
area('HomeKey', (X - 1.5, -2.6, 2.6), (R(62), 0, R(-28)), 380, 2.5, '#fff1e0')
area('HomeFill', (X + 2.2, -2.4, 2.0), (R(65), 0, R(35)), 180, 3.0, '#e6f4ff')
area('HomeWin', (X - 0.95, 1.6, 1.7), (R(-90), 0, 0), 120, 1.6, '#eaf8ff')

# ======================= S2 OFFICE (X=40): psychiatrist
X = 40.0
room(X, 'Office', '#3a7ec8', '#d8c3a0', accent='#f2c14e', back_y=2.2)
place('bookshelf.glb', 'Bookshelf2', 2.0, 'z', (X + 2.2, 2.03, 0), rotz=90)
place('plant.glb', 'PlantO', 1.4, 'z', (X - 2.7, 1.6, 0))
place('desk.glb', 'Desk', 1.5, 'x', (X + 0.35, 0.95, 0), rotz=180)
TOP2 = top_z(X + 0.35, 0.95) or 0.8
print('DESK_TOP', TOP2)
for k, x in enumerate((-1.3, -0.4)):                                      # blank framed diplomas (no text)
    box(f'Diploma{k}', (0.5, 0.03, 0.38), (X + x, 2.17, 1.75), mat_basic('DipFrame', '#3a2a1c', 0.4), c=C_PR, bev=0.004)
    box(f'DiplomaP{k}', (0.42, 0.01, 0.30), (X + x, 2.15, 1.75), mat_basic('DipPaper', '#fbf6e9', 0.6), c=C_PR, bev=0)
pr, pms = place('pills.glb', 'PillBottle', 0.13, 'z', (X - 0.05, 0.78, TOP2))
for o in pms:                                                              # plain white bottle, green cap, no label text
    nm = o.name.lower()
    o.data.materials.clear()
    o.data.materials.append(mat_basic('PillCap', '#2fa35a', 0.35) if 'cap' in nm else mat_basic('PillWhite', '#f3f3ee', 0.3) if ('bottle' in nm or 'label' in nm) else mat_basic('Pill', '#f7f2e8', 0.4))
area('OffKey', (X - 1.8, -2.4, 2.6), (R(62), 0, R(-30)), 420, 2.5, '#fff1e0')
area('OffFill', (X + 2.4, -2.2, 2.0), (R(65), 0, R(35)), 200, 3.0, '#e6f4ff')

# ======================= S3 BALCONY (X=80): seaside holiday
X = 80.0
white = mat_basic('Stucco', '#fbf8f1', 0.7); tile = mat_basic('Tile', '#e8a477', 0.4)
box('Balc_Floor', (7, 4.2, 0.2), (X, -0.95, -0.1), tile, bev=0)
for s in (-1, 1):
    box(f'Balc_Side{s}', (0.25, 4.2, 3.0), (X + s * 3.4, -0.95, 1.5), white, bev=0.01)
rail = mat_basic('Rail', '#ffffff', 0.25)
box('Balc_RailTop', (6.6, 0.08, 0.06), (X, 1.0, 1.05), rail, bev=0.01)
box('Balc_RailMid', (6.6, 0.04, 0.04), (X, 1.0, 0.55), rail, bev=0.005)
for k in range(23):
    cyl(f'Balc_Post{k}', 0.018, 1.04, (X - 3.25 + k * 0.295, 1.0, 0.52), rail, v=10)
box('Balc_Wall', (7, 0.2, 3.0), (X, -3.0, 1.5), white, bev=0)
box('Sand', (200, 30, 0.2), (X, 16, -9.1), mat_basic('SandM', '#f3d9a0', 0.8), bev=0)
sea = mat_basic('Sea', '#0f8fc4', 0.08); sea.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.2
box('Sea', (600, 600, 0.2), (X, 331, -9.3), sea, bev=0)
box('Hotel_L', (6, 8, 16), (X - 9.5, 0, -1), mat_basic('HotelL', '#f6e7cf', 0.7), bev=0)
box('Hotel_R', (6, 8, 16), (X + 9.5, 0, -1), mat_basic('HotelR', '#f6e7cf', 0.7), bev=0)
for k, (x, y, s) in enumerate([(-4.5, 6, 11.5), (4.8, 8.5, 12.5), (1.2, 13, 10.5), (-9, 12, 12)]):
    place('palm.glb' if k % 2 == 0 else 'palm2.glb', f'Palm{k}', s, 'z', (X + x, y, -9.0), rotz=k * 70)
for k, (x, y) in enumerate([(-2.0, 9.0), (2.6, 10.5)]):
    place('umbrella.glb', f'Umbrella{k}', 2.4, 'z', (X + x, y, -9.0), rotz=k * 40)
    place('lounger.glb', f'Lounger{k}', 1.9, 'y', (X + x + 0.7, y - 0.4, -9.0), rotz=10)
place('plant2.glb', 'BalcPot0', 0.75, 'z', (X - 2.9, 0.6, 0))
place('plant2.glb', 'BalcPot1', 0.75, 'z', (X + 2.9, 0.6, 0))
area('BalcFill', (X, -2.6, 2.4), (R(70), 0, 0), 250, 4.0, '#fff6ea')

# ======================= S4 HOSPITAL (X=140): lane, car, entrance with brain-icon sign
X = 140.0
box('Grass4', (100, 120, 0.1), (X, 30, -0.06), mat_basic('Grass4M', '#58b947', 0.85), bev=0)
box('Road4', (100, 6.5, 0.04), (X, -3.2, -0.01), mat_basic('Asphalt', '#4a5058', 0.6), bev=0)
for k in range(13):
    box(f'Dash{k}', (1.4, 0.12, 0.01), (X - 45 + k * 7.5, -3.2, 0.02), mat_basic('Dash', '#fdfdf5', 0.5), bev=0)
box('Path4', (3.0, 18, 0.04), (X, 9.2, 0.0), mat_basic('Paving', '#d9d2c3', 0.6), bev=0)
box('Plaza4', (14, 5, 0.05), (X, 1.6, 0.0), mat_basic('Paving2', '#e6dfd0', 0.6), bev=0)
hp, _ = place('hospital.glb', 'Hospital', 26.0, 'z', (X + 0.0, 24.0, 0), rotz=0)
for k, (x, y) in enumerate([(-6.0, 4.6), (6.5, 4.4), (-9.0, 9.0), (9.5, 10.0)]):
    place('plant.glb', f'Shrub{k}', 1.8, 'z', (X + x, y, 0), rotz=k * 50)
for k, x in enumerate((-22, -14, 15, 24)):
    place('palm2.glb', f'Tree4_{k}', 9.0, 'z', (X + x, 12 + (k % 2) * 4, 0), rotz=k * 33)
car, cms = import_glb(os.path.join(SF, 'car.glb'), C_PR, 'Car', 9.6, 'x')
bpy.context.view_layer.update()
for o in cms:                                   # the file holds two cars: keep the red one (x < centre), drop the other
    c = sum((o.matrix_world @ Vector(v) for v in o.bound_box), Vector()) / 8
    if c.x > car.location.x - 0.0 + 0.0 and c.x > 0.0 and c.x > (car.location.x): o.hide_render = True; o.hide_viewport = True
keep = [o for o in cms if not o.hide_render]
for o in cms:
    if o.hide_render: bpy.data.objects.remove(o)
for o in keep:
    if any(k in o.name.lower() for k in ('plate', 'number', 'licen')): o.hide_render = True; o.hide_viewport = True
bpy.context.view_layer.update()
pts = [o.matrix_world @ Vector(v) for o in keep if not o.hide_render for v in o.bound_box]
cx = (min(p.x for p in pts) + max(p.x for p in pts)) / 2; cy = (min(p.y for p in pts) + max(p.y for p in pts)) / 2
pivot = bpy.data.objects.new('CarRig', None); C_PR.objects.link(pivot)
pivot.location = (cx, cy, min(p.z for p in pts)); bpy.context.view_layer.update()
car.parent = pivot; car.matrix_parent_inverse = pivot.matrix_world.inverted()
pivot.location = (X - 3.0, -3.2, 0.0); pivot.rotation_euler = (0, 0, R(90))
print('CAR', len(keep), [o.name for o in keep][:40])
area('HospFill', (X, -6, 4), (R(60), 0, 0), 900, 8.0, '#fff6ea')

# ======================= S5 MRI (X=200)
X = 200.0
room(X, 'MRI', '#eaf6f8', '#dfe7ea', accent='#22b5c9', width=8.0, back_y=2.4, h=3.2)
mri, mms = place('mri.glb', 'MRI', 4.0, 'x', (X - 0.3, 1.0, 0), rotz=0)
mw_ = mat_basic('MRIWhite', '#f7fafc', 0.25, coat=0.3); mt_ = mat_basic('MRITeal', '#1fb3c8', 0.35); mg_ = mat_basic('MRIGrey', '#c9d3d9', 0.35)
for o in mms:
    nm = (o.data.materials[0].name if o.data.materials else '').lower()
    if any(k in nm for k in ('monitor', 'glass', 'alarm', 'green', 'cyan', 'slateblue')): continue
    o.data.materials.clear()
    o.data.materials.append(mt_ if ('pink' in nm or 'linen' in nm) else mg_ if ('charcoal' in nm or 'metallic' in nm or 'edge_color0' in nm) else mw_)
for k, x in enumerate((-2.0, 0.0, 2.0)):
    box(f'MRICeil{k}', (1.2, 0.6, 0.02), (X + x, 0.6, 3.15), emit_mat('MRIPanel', '#ffffff', 5.0), bev=0)
area('MRIKey', (X - 1.5, -2.5, 2.6), (R(62), 0, R(-25)), 400, 3.0, '#ffffff')
area('MRIFill', (X + 2.5, -2.2, 2.2), (R(65), 0, R(35)), 220, 3.0, '#e0f4ff')

# ======================= S6 RECOVERY (X=240)
X = 240.0
room(X, 'Rec', '#8fd6cf', '#d9c6a6', window=(-1.6, 1.0, 0.9, 2.5), back_y=2.4, width=7.0, accent='#f6f1e4', lawn_z=-9.0)
bed, bms = place('bed.glb', 'Bed', 2.15, 'y', (X - 0.2, 0.9, 0), rotz=90)
place('plant.glb', 'PlantR', 1.3, 'z', (X + 2.5, 1.7, 0))
area('RecKey', (X - 1.6, -2.5, 2.7), (R(60), 0, R(-25)), 380, 2.5, '#fff1e0')
area('RecFill', (X + 2.4, -2.0, 2.2), (R(65), 0, R(35)), 200, 3.0, '#e6f4ff')
area('RecWin', (X - 0.3, 2.0, 1.7), (R(-90), 0, 0), 120, 1.8, '#eaf8ff')

# ---------- brain model from the WTF-012 set (CC-BY "Human Brain" by AH): sign + hologram + scan graphic source
BRN = ['BRAIN_LOW_BRAIN_LOW_0', 'BRAIN_STEM_BRAIN_STEM_0', 'cerebellum_cerebellum_0']
with bpy.data.libraries.load(W12, link=False) as (src, dst):
    dst.objects = [n for n in src.objects if n in BRN]
bpy.context.view_layer.update()
parts = []
for n in BRN:
    o = bpy.data.objects[n]
    me = o.data.copy(); me.transform(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world if False else o.matrix_world)
    nob = bpy.data.objects.new('BrainPart_' + n[:6], me); C_PR.objects.link(nob); parts.append(nob)
for o in list(bpy.data.objects):
    if o.name in BRN or (o.type == 'EMPTY' and o.users_collection == ()) : pass
bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join()
brain = bpy.context.view_layer.objects.active; brain.name = 'BrainSrc'
bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
d = max(brain.dimensions); brain.scale = (1 / d,) * 3; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
dm = brain.modifiers.new('Dec', 'DECIMATE'); dm.ratio = 0.3; bpy.ops.object.modifier_apply(modifier='Dec')
brain.location = (0, 0, -20)
print('BRAIN dims', brain.dimensions[:])
for o in list(bpy.data.objects):
    if o.name in BRN or (o.parent is None and o.type == 'EMPTY' and not o.users_collection): bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SET_SAVED', OUT)
