"""LoadedGloves v201 stage 1: sets.  blender -b --python set.py -- ASSETS_DIR OUT.blend
ARENA (ring centred at 0,0, canvas z = CZ), officials' table (SE ringside), the aqua "nowhere" stage (NW, at y=+60),
the jail cell (at y=-60). All models are free CC0/CC-BY (CREDITS.md); textures/HDRIs Poly Haven CC0."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from hlib import *
A = sys.argv[sys.argv.index('--') + 1:]
AS, OUT = os.path.abspath(A[0]), os.path.abspath(A[1])
GLB = os.path.join(AS, 'glb'); PH = os.path.join(AS, 'ph')
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
rnd = random.Random(33)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; OB = bpy.data.objects
C_SET = coll('SET'); C_RING = coll('RING'); C_CROWD = coll('CROWD'); C_NOW = coll('NOWHERE'); C_CELL = coll('CELL'); C_TAB = coll('TABLE')
CZ = 0.95                       # canvas height
sc['CZ'] = CZ
V = Vector

def wbox(name, dims, loc, mat, c=None, bev=0.0, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=dims, verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = OB.new(name, me); (c or C_SET).objects.link(o); o.location = loc; o.rotation_euler = rot
    if bev: bevel_all(o, bev, 3)
    for p in me.polygons: p.use_smooth = False
    return o

def place(root, loc, rot_z=0.0, scale=None):
    root.location = loc; root.rotation_euler = (0, 0, math.radians(rot_z))
    if scale: root.scale = (scale,) * 3
    bpy.context.view_layer.update(); return root

def restyle(ob, col, rough=0.4, metal=0.0, coat=0.0, keep_tex=0.0):
    """replace every material slot of ob by one styled material (optionally multiplied with the old base texture)"""
    m = mat_basic(ob.name + '_M', col, rough, metal, coat=coat)
    ob.data.materials.clear(); ob.data.materials.append(m)
    return m

# ================================================================== ARENA floor, walls, lights
floor = pbr('ArenaFloor', f'{PH}/concrete_floor_worn_001', scale=0.12, tint='#2E5E7A', tint_fac=0.55, coord='Object', bright=0.9)
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=30); me = bpy.data.meshes.new('Floor'); bm.to_mesh(me); bm.free()
me.materials.append(floor); fl = OB.new('Floor', me); C_SET.objects.link(fl)
# teal arena walls (painted plaster), a ring of 16 panels at r=17 m, 9 m tall
wall = pbr('ArenaWall', f'{PH}/painted_plaster_wall', scale=0.25, tint='#1FA6B8', tint_fac=0.85, coord='Object')
for k in range(16):
    a = 2 * math.pi * k / 16
    w_ = wbox('Wall%02d' % k, (6.8, 0.3, 9.0), (17 * math.cos(a), 17 * math.sin(a), 4.5), wall, rot=(0, 0, a + math.pi / 2))
# arena ceiling (navy) with a dark truss grid
wbox('Ceiling', (36, 36, 0.3), (0, 0, 11.0), mat_basic('Ceiling', '#3A6A9E', 0.7))
for k in range(-3, 4):
    wbox('CeilBeamX%d' % k, (36, 0.25, 0.4), (0, k * 4.5, 10.7), mat_basic('CeilBeam', '#121C2A', 0.5, metal=0.5))
    wbox('CeilBeamY%d' % k, (0.25, 36, 0.4), (k * 4.5, 0, 10.7), mat_basic('CeilBeam', '#121C2A', 0.5, metal=0.5))
# ring-side barrier (low padded wall, navy with a cyan stripe) at 5.4 m square
M_BAR = mat_basic('Barrier', '#1B3A6B', 0.45, coat=0.3)
M_STRIPE = emit_mat('BarrierStripe', '#38E8F0', 2.5)
for k, (x, y, rz, L) in enumerate(((0, 5.6, 0, 11.2), (0, -5.6, 0, 11.2), (5.6, 0, 90, 11.2), (-5.6, 0, 90, 11.2))):
    if y < -5:   # south side: a gap for the officials' table zone and MAIN's run
        for sx in (-3.9, 3.9):
            wbox('Barrier%d%s' % (k, 'ab'[sx > 0]), (3.4, 0.25, 0.95), (sx, y, 0.475), M_BAR, bev=0.04)
            wbox('Stripe%d%s' % (k, 'ab'[sx > 0]), (3.4, 0.26, 0.05), (sx, y, 0.8), M_STRIPE)
        continue
    wbox('Barrier%d' % k, (L, 0.25, 0.95), (x, y, 0.475), M_BAR, bev=0.04, rot=(0, 0, math.radians(rz)))
    wbox('Stripe%d' % k, (L, 0.26, 0.05), (x, y, 0.8), M_STRIPE, rot=(0, 0, math.radians(rz)))

# ================================================================== RING (Sketchfab "BOXING RING" by dilan, CC-BY), restyled
before = set(OB)
bpy.ops.import_scene.gltf(filepath=f'{GLB}/ring_b.glb')
rparts = [o for o in OB if o not in before]
RR = OB.new('RingRoot', None); C_RING.objects.link(RR)
for o in rparts:
    link_to(o, C_RING)
    if o.parent is None: o.parent = RR
S_R = 0.0092
RR.scale = (S_R,) * 3; RR.location = (0, 0, CZ - 7.8 * S_R)
bpy.context.view_layer.update()
M_CANVAS = pbr('Canvas', f'{PH}/denim_fabric', scale=0.6, tint='#2FB4D6', tint_fac=0.9, rough_mul=1.1, bump=0.4, coord='Object', bright=1.25)
M_APRON = mat_basic('ApronEdge', '#16306A', 0.35, coat=0.4)
M_SKIRT = mat_basic('Skirt', '#122858', 0.55)
M_POST = mat_basic('Post', '#C9D2DA', 0.18, metal=1.0)
M_PAD_R = mat_basic('PadRed', '#D3262E', 0.32, coat=0.6); M_PAD_B = mat_basic('PadBlue', '#1E5BD8', 0.32, coat=0.6)
M_PAD_W = mat_basic('PadWhite', '#EDEDE8', 0.35, coat=0.5)
M_ROPE = [mat_basic('RopeRed', '#E0303A', 0.3, coat=0.7), mat_basic('RopeWhite', '#F2F2EE', 0.3, coat=0.7),
          mat_basic('RopeBlue', '#2160E0', 0.3, coat=0.7), mat_basic('RopeWhite2', '#F2F2EE', 0.3, coat=0.7)]
M_BUCKLE = mat_basic('Buckle', '#9AA4AE', 0.25, metal=1.0)
for o in rparts:
    if o.type != 'MESH': continue
    n = o.name; mats = [m.name for m in o.data.materials if m]
    bb = [o.matrix_world @ V(c) for c in o.bound_box]; cx = sum(p.x for p in bb) / 8; cy = sum(p.y for p in bb) / 8; zt = max(p.z for p in bb)
    def setm(m): o.data.materials.clear(); o.data.materials.append(m)
    if 'aiStandardSurface6' in mats:            # 4 rope loops, ordered by height
        o['rope'] = 1
    elif n.startswith('pCube1_'):
        if 'lambert2' in mats or 'aiStandardSurface1' in mats: setm(M_CANVAS); o.name = 'Canvas'
        elif 'aiStandardSurface2' in mats: setm(M_APRON); o.name = 'ApronEdge'
        else: setm(M_SKIRT); o.name = 'Skirt'
    elif 'aiStandardSurface5' in mats: setm(M_POST); o.name = 'Post'
    elif 'lambert1' in mats:                    # corner pads: red NW... red at the SECOND corner (+x,+y), blue at YOUNG's (-x,-y)
        setm(M_PAD_R if (cx > 0 and cy > 0) else M_PAD_B if (cx < 0 and cy < 0) else M_PAD_W); o.name = 'CornerPad'
    else: setm(M_BUCKLE); o.name = 'Buckle'
ropes = sorted([o for o in rparts if o.get('rope')], key=lambda o: (o.matrix_world @ V(o.bound_box[0])).z)
for i, o in enumerate(ropes):
    o.data.materials.clear(); o.data.materials.append(M_ROPE[i]); o.name = 'Rope%d' % i
    for p in o.data.polygons: p.use_smooth = True
sc['rope_z'] = [max((o.matrix_world @ V(c)).z for c in o.bound_box) - 0.016 for o in ropes]
print('ROPES z', sc['rope_z'])
# skirt logo: DA KRAS FILMS (white logo) on the south + east skirt faces, plus a printed strip
logo_img = bpy.data.images.load(os.path.join(REPO, 'assets', 'brand', 'DaKrasFilms_logo_white.png'))
def logo_plane(name, loc, rz, w):
    ar = logo_img.size[1] / logo_img.size[0]
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    uv = me.uv_layers.new()
    for l in me.loops:
        co = me.vertices[l.vertex_index].co; uv.data[l.index].uv = (co.x + 0.5, co.y + 0.5)
    m = bpy.data.materials.new(name + '_M'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    P_ = N['Principled BSDF']; t = N.new('ShaderNodeTexImage'); t.image = logo_img
    L.new(t.outputs['Color'], P_.inputs['Base Color']); L.new(t.outputs['Alpha'], P_.inputs['Alpha'])
    P_.inputs['Emission Color'].default_value = (1, 1, 1, 1); L.new(t.outputs['Alpha'], P_.inputs['Emission Strength'])
    P_.inputs['Roughness'].default_value = 0.4
    me.materials.append(m)
    o = OB.new(name, me); C_RING.objects.link(o); o.scale = (w, w * ar, 1); o.location = loc
    o.rotation_euler = (math.radians(90), 0, math.radians(rz)); o.visible_shadow = False
    return o
SK = 3.30 * 1.0 + 0.012
for k, x in enumerate((-1.7, 1.7)):
    logo_plane('LogoS%d' % k, (x, -SK, 0.42), 0, 2.4)
logo_plane('LogoE', (SK, 0, 0.42), 90, 2.4)
logo_plane('LogoW', (-SK, 0, 0.42), -90, 2.4)
# steps at the blue corner (Sketchfab stool used as a step? no: a simple padded step unit with tread texture)
M_STEP = pbr('Steps', f'{PH}/metal_plate', scale=0.8, tint='#33414F', tint_fac=0.6, coord='Object')
for k in range(3):
    wbox('Step%d' % k, (0.9, 0.36, 0.3 * (k + 1)), (-3.0, -3.62 - 0.36 * (2 - k), 0.15 * (k + 1)), M_STEP, bev=0.02)
# overhead lighting truss with spot panels (Sketchfab "Spotlight" by Arcaino1013, CC-BY) + real lights
M_TRUSS = mat_basic('Truss', '#202A33', 0.4, metal=0.8)
for k, (x, y, rz) in enumerate(((0, 4.6, 0), (0, -4.6, 0), (4.6, 0, 90), (-4.6, 0, 90))):
    wbox('Truss%d' % k, (9.6, 0.3, 0.3), (x, y, 7.2), M_TRUSS, rot=(0, 0, math.radians(rz)))
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8; x, y = 4.6 * math.cos(a) / max(abs(math.cos(a)), abs(math.sin(a))), 4.6 * math.sin(a) / max(abs(math.cos(a)), abs(math.sin(a)))
    r_, ms_ = import_glb(f'{GLB}/spot.glb', C_SET, 'SpotPanel%d' % k, target_size=0.9)
    r_.location = (x, y, 6.6); bpy.context.view_layer.update()
    d = (V((0, 0, CZ + 1.0)) - V((x, y, 6.6))).normalized()
    r_.rotation_euler = d.to_track_quat('Y', 'Z').to_euler()
    for m_ in ms_:
        for s in m_.material_slots:
            if s.material and 'Glass' in s.material.name: s.material = emit_mat('SpotGlass%d' % k, '#FFF6E8', 25.0)
# ring key light (big soft area above the canvas) + 4 corner fills
kl = OB.new('RingKey', bpy.data.lights.new('RingKey', 'AREA')); C_SET.objects.link(kl); kl.data.shape = 'SQUARE'; kl.data.size = 5.5
kl.data.energy = 3000; kl.data.color = srgb('#FFF4E6'); kl.location = (0, 0, 6.9)
for k, (x, y) in enumerate(((5, 5), (-5, 5), (5, -5), (-5, -5))):
    l_ = OB.new('RingFill%d' % k, bpy.data.lights.new('RingFill%d' % k, 'AREA')); C_SET.objects.link(l_); l_.data.size = 2.5
    l_.data.energy = 420; l_.data.color = srgb('#DDEBFF' if k % 2 else '#FFE9D6'); l_.location = (x, y, 4.2)
    l_.rotation_euler = (V((0, 0, CZ + 1.2)) - V((x, y, 4.2))).to_track_quat('-Z', 'Y').to_euler()
# crowd light (cool, keeps the stands readable, not dark)
cl = OB.new('StandsLight', bpy.data.lights.new('StandsLight', 'AREA')); C_SET.objects.link(cl); cl.data.size = 20; cl.data.energy = 2600
cl.data.color = srgb('#BFE6FF'); cl.location = (0, 0, 9.0)

# ================================================================== STANDS: tribunes (Sketchfab "2rows Tribune" by iyaroslavm, CC-BY)
TRIB = []
r_, ms_ = import_glb(f'{GLB}/seats.glb', C_SET, 'TribuneSrc', target_size=2.5)
trib_src = bake_root(r_, C_SET, 'TribuneSrc'); trib_src.hide_render = True; trib_src.hide_viewport = True
tw = trib_src.dimensions.x; td = trib_src.dimensions.y; th = trib_src.dimensions.z
print('TRIB dims', tw, td, th)
for side, (ax, sgn) in enumerate((('y', 1), ('y', -1), ('x', 1), ('x', -1))):
    for row in range(3):
        d0 = 7.2 + row * (td + 0.15)
        for i in range(-4, 4):
            o = OB.new('Trib%d_%d_%d' % (side, row, i), trib_src.data); C_SET.objects.link(o)
            along = (i + 0.5) * (tw + 0.05)
            z = row * 0.9
            if ax == 'y': o.location = (along, sgn * d0, z + th / 2); o.rotation_euler = (0, 0, 0 if sgn < 0 else math.pi)
            else: o.location = (sgn * d0, along, z + th / 2); o.rotation_euler = (0, 0, -math.pi / 2 if sgn > 0 else math.pi / 2)
            TRIB.append(o)
        # riser under each row
        if row:
            L = 8 * (tw + 0.05)
            if ax == 'y': wbox('Riser%d_%d' % (side, row), (L, td + 0.15, z), (0, sgn * d0, z / 2), M_BAR)
            else: wbox('Riser%d_%d' % (side, row), (td + 0.15, L, z), (sgn * d0, 0, z / 2), M_BAR)
sc['trib'] = [tw, td, th]

# ================================================================== OFFICIALS' TABLE (SE ringside, outside the barrier gap)
TABLE_C = V((4.4, -4.6, 0.0))
r_, ms_ = import_glb(f'{GLB}/table.glb', C_TAB, 'TableRoot', target_size=1.8)
tab = bake_root(r_, C_TAB, 'OfficialsTable'); tab.location = (TABLE_C.x, TABLE_C.y, tab.dimensions.z / 2)
bpy.context.view_layer.update()
TT = max((tab.matrix_world @ V(c)).z for c in tab.bound_box); sc['TT'] = TT; sc['TABLE_C'] = list(TABLE_C)
# blue table cloth top (so the glove reads on a clean surface)
wbox('TableCloth', (tab.dimensions.x + 0.04, tab.dimensions.y + 0.04, 0.012), (TABLE_C.x, TABLE_C.y, TT + 0.006), mat_basic('Cloth', '#1E4E8C', 0.8), c=C_TAB)
TT += 0.012; sc['TT'] = TT
r_, ms_ = import_glb(f'{GLB}/desklamp.glb', C_TAB, 'DeskLamp', target_size=0.55)
place(r_, (TABLE_C.x + 0.62, TABLE_C.y + 0.18, TT), rot_z=200)
for m_ in ms_:
    for s in m_.material_slots:
        if s.material and s.material.name.startswith(('01_', '02_')): s.material = mat_basic('LampBody', '#D9A21E', 0.3, coat=0.6)
ll = OB.new('DeskLampLight', bpy.data.lights.new('DeskLampLight', 'SPOT')); C_TAB.objects.link(ll); ll.data.energy = 0.0
ll.data.spot_size = math.radians(70); ll.data.color = srgb('#FFE7C2'); ll.location = (TABLE_C.x + 0.32, TABLE_C.y + 0.10, TT + 0.48)
ll.rotation_euler = (V((TABLE_C.x - 0.05, TABLE_C.y, TT)) - ll.location).to_track_quat('-Z', 'Y').to_euler()
# magnifier on a small stand (Sketchfab "Magnifying glass" by Ted Mebratu, CC-BY): stand = post + arm, lens slides on the arm
r_, ms_ = import_glb(f'{GLB}/magnifier.glb', C_TAB, 'MagnifierSrc', target_size=0.30)
mag = bake_root(r_, C_TAB, 'Magnifier')
for s in mag.material_slots:
    pass
sc['mag_dims'] = list(mag.dimensions)
# evidence tag (non-mirrored text) "COMMISSION  EXHIBIT A"
cu = bpy.data.curves.new('TagText', 'FONT'); cu.body = 'COMMISSION\nEXHIBIT A'; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.size = 0.028
cu.font = bpy.data.fonts.load(os.path.join(REPO, 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')); cu.extrude = 0.0004
tag_t = OB.new('TagText', cu); C_TAB.objects.link(tag_t); cu.materials.append(mat_basic('TagInk', '#B01818', 0.5))
tag_card = wbox('TagCard', (0.17, 0.09, 0.002), (0, 0, 0), mat_basic('TagCard', '#F4E9C8', 0.6), c=C_TAB, bev=0.003)
tag_t.parent = tag_card; tag_t.location = (0, 0, 0.0015)
tag_card.location = (TABLE_C.x - 0.42, TABLE_C.y - 0.16, TT + 0.001); tag_card.rotation_euler = (0, 0, math.radians(12))

# ================================================================== NOWHERE stage (aqua radial glow #B8D8E0 -> #2CD3D9 in screen space)
NW = V((0.0, 60.0, 0.0)); sc['NW'] = list(NW)
m = bpy.data.materials.new('NowhereGlow'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
for n in list(N):
    if n.type == 'BSDF_PRINCIPLED': N.remove(n)
tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Window'], sep.inputs[0])
dx = N.new('ShaderNodeMath'); dx.operation = 'SUBTRACT'; L.new(sep.outputs['X'], dx.inputs[0]); dx.inputs[1].default_value = 0.5
dy = N.new('ShaderNodeMath'); dy.operation = 'SUBTRACT'; L.new(sep.outputs['Y'], dy.inputs[0]); dy.inputs[1].default_value = 0.58
dy2 = N.new('ShaderNodeMath'); dy2.operation = 'MULTIPLY'; L.new(dy.outputs[0], dy2.inputs[0]); dy2.inputs[1].default_value = 1.777
cx_ = N.new('ShaderNodeCombineXYZ'); L.new(dx.outputs[0], cx_.inputs['X']); L.new(dy2.outputs[0], cx_.inputs['Y'])
ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(cx_.outputs[0], ln.inputs[0])
mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; L.new(ln.outputs['Value'], mr.inputs['Value'])
mr.inputs['From Min'].default_value = 0.05; mr.inputs['From Max'].default_value = 0.95
mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(mr.outputs['Result'], mx.inputs['Factor'])
mx.inputs[6].default_value = (*srgb('#B8D8E0'), 1); mx.inputs[7].default_value = (*srgb('#2CD3D9'), 1)
em = N.new('ShaderNodeEmission'); L.new(mx.outputs[2], em.inputs['Color']); em.inputs['Strength'].default_value = 1.0
L.new(em.outputs[0], N['Material Output'].inputs['Surface'])
bpy.ops.mesh.primitive_uv_sphere_add(radius=9, segments=48, ring_count=24, location=NW + V((0, 0, 1.0)))
dome = bpy.context.active_object; dome.name = 'NowhereDome'; link_to(dome, C_NOW); dome.data.materials.append(m)
dome.visible_shadow = False; dome.visible_diffuse = False; dome.visible_glossy = True
for p in dome.data.polygons: p.use_smooth = True
# turntable pedestal (white glossy plinth + brushed disc)
bpy.ops.mesh.primitive_cylinder_add(radius=0.34, depth=0.9, vertices=64, location=NW + V((0, 0, 0.45)))
ped = bpy.context.active_object; ped.name = 'Pedestal'; link_to(ped, C_NOW); ped.data.materials.append(mat_basic('PedWhite', '#F3F6F7', 0.25, coat=0.6)); bevel_all(ped, 0.02, 3)
bpy.ops.mesh.primitive_cylinder_add(radius=0.30, depth=0.03, vertices=64, location=NW + V((0, 0, 0.915)))
disc = bpy.context.active_object; disc.name = 'Turntable'; link_to(disc, C_NOW); disc.data.materials.append(mat_basic('Disc', '#8A98A6', 0.38, metal=0.6)); bevel_all(disc, 0.006, 2)
sc['TURN_Z'] = 0.93
nk = OB.new('NowKey', bpy.data.lights.new('NowKey', 'AREA')); C_NOW.objects.link(nk); nk.data.size = 2.0; nk.data.energy = 260
nk.data.color = srgb('#FFF1E2'); nk.location = NW + V((1.6, -1.8, 2.6)); nk.rotation_euler = (NW + V((0, 0, 1.0)) - nk.location).to_track_quat('-Z', 'Y').to_euler()
nr = OB.new('NowRim', bpy.data.lights.new('NowRim', 'AREA')); C_NOW.objects.link(nr); nr.data.size = 1.5; nr.data.energy = 160
nr.data.color = srgb('#C8F4FF'); nr.location = NW + V((-1.6, 1.6, 2.2)); nr.rotation_euler = (NW + V((0, 0, 1.0)) - nr.location).to_track_quat('-Z', 'Y').to_euler()

# ================================================================== CELL (at y=-60): teal plaster walls, bars front (Sketchfab "Prison cell door" by Rivaldragon, CC-BY)
CL = V((0.0, -60.0, 0.0)); sc['CL'] = list(CL)
cwall = pbr('CellWall', f'{PH}/rough_plaster_brick_04', scale=0.6, tint='#3FB6C4', tint_fac=0.9, coord='Object', bright=1.15)
cfloor = pbr('CellFloor', f'{PH}/concrete_floor_worn_001', scale=0.5, tint='#7E8C96', tint_fac=0.4, coord='Object')
wbox('CellFloor', (8.0, 8.0, 0.1), CL + V((0, 1.5, -0.05)), cfloor, c=C_CELL)
wbox('CellBack', (4.0, 0.2, 3.2), CL + V((0, 3.6, 1.6)), cwall, c=C_CELL)
wbox('CellL', (0.2, 3.6, 3.2), CL + V((-2.0, 1.8, 1.6)), cwall, c=C_CELL)
wbox('CellR', (0.2, 3.6, 3.2), CL + V((2.0, 1.8, 1.6)), cwall, c=C_CELL)
wbox('CellCeil', (4.4, 4.0, 0.2), CL + V((0, 1.8, 3.3)), cwall, c=C_CELL)
# corridor wall opposite the bars (where the gloves hang on a hook)
wbox('CorridorWall', (8.0, 0.2, 3.2), CL + V((0, -2.2, 1.6)), cwall, c=C_CELL)
r_, ms_ = import_glb(f'{GLB}/celldoor.glb', C_CELL, 'CellBars', target_size=3.0, axis='z')
bars = bake_root(r_, C_CELL, 'CellBars'); bars.dimensions = (4.0, bars.dimensions.y, 3.1)
bars.location = CL + V((0, 0.0, 1.55)); bars.data.materials.clear(); bars.data.materials.append(mat_basic('Bars', '#3A4652', 0.3, metal=1.0))
r_, ms_ = import_glb(f'{GLB}/bed.glb', C_CELL, 'CotRoot', target_size=1.95)
cot = bake_root(r_, C_CELL, 'Cot')
if cot.dimensions.x < cot.dimensions.y: cot.rotation_euler = (0, 0, math.radians(90)); bpy.context.view_layer.update()
cot.location = CL + V((0, 3.0, cot.dimensions.z / 2)); bpy.context.view_layer.update()
cot.data.materials.clear(); cot.data.materials.append(mat_basic('CotMetal', '#2A3440', 0.35, metal=0.9))
bpy.context.view_layer.update(); _ct = max((cot.matrix_world @ V(c)).z for c in cot.bound_box); cot.scale.z *= (0.32 - CL.z) / max(0.05, _ct - CL.z); cot.location.z = CL.z + cot.dimensions.z / 2 * 0 + (cot.location.z - CL.z) * (0.32 - CL.z) / max(0.05, _ct - CL.z)
# mattress + blanket + pillow (beds read as beds)
COT_TOP = 0.32                    # bunk height fitted to the sitters' legs (feet on the floor, seat on the mattress)
mat_m = wbox('Mattress', (1.85, 0.78, 0.14), CL + V((0, 3.0, COT_TOP + 0.07)), pbr('Mattress', f'{PH}/denim_fabric', scale=1.2, tint='#E6E2D6', tint_fac=1.0, coord='Object', bright=1.6), c=C_CELL, bev=0.05)
wbox('Blanket', (0.34, 0.82, 0.09), CL + V((0.78, 3.0, COT_TOP + 0.185)), pbr('Blanket', f'{PH}/denim_fabric', scale=0.9, tint='#B84B2E', tint_fac=1.0, coord='Object', bright=1.3), c=C_CELL, bev=0.02)
wbox('Pillow', (0.36, 0.6, 0.12), CL + V((-0.7, 3.0, COT_TOP + 0.20)), mat_basic('Pillow', '#F2F0EA', 0.7), c=C_CELL, bev=0.05)
sc['COT_TOP'] = COT_TOP + 0.14
# hook on the corridor wall (the maroon gloves hang there in S12/S13)
bpy.ops.mesh.primitive_torus_add(major_radius=0.03, minor_radius=0.006, location=CL + V((0.9, -2.08, 2.05)), rotation=(math.radians(90), 0, 0))
hk = bpy.context.active_object; hk.name = 'Hook'; link_to(hk, C_CELL); hk.data.materials.append(M_BUCKLE)
sc['HOOK'] = list(CL + V((0.9, -2.05, 2.02)))
cel = OB.new('CellLamp', bpy.data.lights.new('CellLamp', 'AREA')); C_CELL.objects.link(cel); cel.data.size = 1.2; cel.data.energy = 520
cel.data.color = srgb('#FFF0DC'); cel.location = CL + V((0, 1.4, 3.15)); cel.rotation_euler = (0, 0, 0)
cf_ = OB.new('CellFill', bpy.data.lights.new('CellFill', 'AREA')); C_CELL.objects.link(cf_); cf_.data.size = 2.0; cf_.data.energy = 240
cf_.data.color = srgb('#CDEBFF'); cf_.location = CL + V((0.5, -1.9, 2.4)); cf_.rotation_euler = (V((0, 2.5, 1.0)) + CL - cf_.location).to_track_quat('-Z', 'Y').to_euler()

# ================================================================== world: studio HDRI, low, for reflections
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links
te = N.new('ShaderNodeTexEnvironment'); te.image = bpy.data.images.load(f'{PH}/hdri/studio_small_09_2k.hdr')
L.new(te.outputs[0], N['Background'].inputs['Color']); N['Background'].inputs['Strength'].default_value = 0.35
sc.render.engine = 'CYCLES'
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SET_SAVED', OUT)
