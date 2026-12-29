"""WTF-014 v201 stage 1: hospital scan room + story props + the boy.
blender -b --factory-startup --python set.py -- SCREENS_DIR OUT.blend
Layout (metres): back wall y=1.55 (teal panels), camera works from y<0.
 A) CT gantry centred G=(-1.9, 0.7, 1.0), ring axis X; couch along X at y=0.7, top z=0.80, slides -X into the ring.
 B) monitor wall centred (1.6, 1.53, 1.72) above a bench (x 0.95-2.25, y 1.0-1.5, top z=0.92); tray, ruler, mass halves, console."""
import bpy, bmesh, math, os, sys
from mathutils import Vector as V, Matrix, Euler
from mathutils.bvhtree import BVHTree
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from lib import *
A = sys.argv[sys.argv.index('--') + 1:]
SCR, OUT = os.path.abspath(A[0]), A[1]
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
BRAND = os.path.join(REPO, 'blender', 'assets', 'brand')
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene
C_SET = coll('SET'); C_PROP = coll('PROPS'); C_STORY = coll('STORY'); C_BOY = coll('BOY')

def obj_from_bm(name, bm, mat=None, c=C_PROP, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); c.objects.link(o)
    if mat: me.materials.append(mat)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return o

def box(name, size, loc, mat, c=C_PROP, bev=0.01, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = V((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    o = obj_from_bm(name, bm, mat, c, smooth=False); o.location = loc; o.rotation_euler = rot
    if bev: bevel_all(o, bev, 3)
    return o

def cyl(name, r, depth, loc, mat, c=C_PROP, rot=(0, 0, 0), seg=48, bev=0.004):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=depth)
    o = obj_from_bm(name, bm, mat, c, smooth=True); o.location = loc; o.rotation_euler = rot
    if bev: bevel_all(o, bev, 2)
    return o

def plane(name, size, loc, rot, mat, c=C_SET):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5, calc_uvs=True)
    o = obj_from_bm(name, bm, mat, c, smooth=False); o.scale = (size[0], size[1], 1); o.location = loc; o.rotation_euler = rot; return o

def img_mat(name, path, emit=0.0, alpha=True, rough=0.4):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True); t.extension = 'CLIP'
    L.new(t.outputs['Color'], P.inputs['Base Color']); P.inputs['Roughness'].default_value = rough
    if alpha: L.new(t.outputs['Alpha'], P.inputs['Alpha'])
    if emit:
        L.new(t.outputs['Color'], P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value = emit
    return m

# ---------------------------------------------------------------- room (bright teal, high key)
def panel_mat(name, base, line, scale):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); br = N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = scale
    br.inputs['Mortar Size'].default_value = 0.006; br.inputs['Color1'].default_value = (*srgb(base), 1)
    br.inputs['Color2'].default_value = (*[c * 0.95 for c in srgb(base)], 1); br.inputs['Mortar'].default_value = (*srgb(line), 1)
    br.offset = 0.0; br.inputs['Brick Width'].default_value = 1.2; br.inputs['Row Height'].default_value = 0.6
    L.new(tc.outputs['Object'], br.inputs['Vector']); L.new(br.outputs['Color'], P.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.2; bp.invert = True
    L.new(br.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], P.inputs['Normal'])
    P.inputs['Roughness'].default_value = 0.35; P.inputs['Coat Weight'].default_value = 0.15
    return m
M_WALL = panel_mat('WallPanel', '#0FA3B3', '#DDF3F5', 1.6)
M_WALL2 = panel_mat('WallPanel2', '#21B4C0', '#E2F5F6', 1.6)
M_FLOOR = panel_mat('FloorVinyl', '#CFE3E6', '#B7CED2', 1.0)
M_CEIL = mat_basic('Ceiling', '#F4F8F9', rough=0.8)
plane('Floor', (24, 10), (2.8, 0, 0), (0, 0, 0), M_FLOOR)
plane('BackWall', (24, 4), (2.8, 1.55, 2.0), (math.radians(90), 0, 0), M_WALL)
plane('SideWallL', (10, 4), (-3.4, 0, 2.0), (math.radians(90), 0, math.radians(90)), M_WALL2)
plane('SideWallR', (10, 4), (3.4, 0, 2.0), (math.radians(90), 0, math.radians(-90)), M_WALL2)
plane('Ceiling', (24, 10), (2.8, 0, 3.0), (math.radians(180), 0, 0), M_CEIL)
plane('ORWallR', (10, 4), (9.8, 0, 2.0), (math.radians(90), 0, math.radians(-90)), M_WALL2)
M_SKIRT = mat_basic('Skirting', '#F2F7F8', rough=0.4)
box('Skirting', (14, 0.03, 0.12), (0, 1.535, 0.06), M_SKIRT, C_SET, 0.004)
M_RAIL = mat_basic('WallRail', '#F7FAFA', rough=0.3, coat=0.3)
box('WallRail', (14, 0.05, 0.08), (0, 1.52, 1.02), M_RAIL, C_SET, 0.01)
M_LIGHTP = emit_mat('CeilPanelGlow', '#FFFFFF', 4.0)
for x in (-2.0, 0.0, 2.0):
    for y in (-0.6, 0.9): box(f'CeilPanel_{x}_{y}', (1.1, 0.55, 0.03), (x, y, 2.985), M_LIGHTP, C_SET, 0.0)

# ---------------------------------------------------------------- A) CT gantry + couch
M_WHITE = mat_basic('CTWhite', '#F5F7F8', rough=0.25, coat=0.5)
M_TEALP = mat_basic('CTTeal', '#0E8F9C', rough=0.3, coat=0.4)
M_GREY = mat_basic('CTGrey', '#9AA7AD', rough=0.4, metal=0.3)
M_DARK = mat_basic('CTDark', '#2A3439', rough=0.45)
G = V((-1.9, 0.7, 1.0))
# housing: a thick bevelled ring (torus, flattened along X) + a rounded base
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=96, radius1=0.95, radius2=0.95, depth=0.62)
o_out = obj_from_bm('Gantry', bm, M_WHITE, C_SET)
sol = o_out.modifiers.new('Sol', 'SOLIDIFY'); sol.thickness = 0.36; sol.offset = 1.0; sol.use_rim = True
bevel_all(o_out, 0.05, 4); o_out.location = G; o_out.rotation_euler = (0, math.radians(90), 0)
# note: radius 0.95 shell, solidified inward 0.36 -> bore radius 0.59 (inner wall), outer 0.95
cyl('GantryBore', 0.595, 0.6, G, M_WHITE, C_SET, (0, math.radians(90), 0), 96, 0)
bpy.data.objects['GantryBore'].modifiers.new('Flip', 'SOLIDIFY').thickness = 0.01
for sx in (-1, 1):   # teal trim rings on both faces
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=False, segments=96, radius=0.77)
    t = obj_from_bm(f'GantryTrim{sx}', bm, M_TEALP, C_SET); t.location = G + V((sx * 0.315, 0, 0)); t.rotation_euler = (0, math.radians(90), 0)
    sk = t.modifiers.new('Skin', 'SCREW'); bpy.data.objects.remove(t)
M_RINGGLOW = emit_mat('RingGlow', '#5FF3FF', 0.0)
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=96, radius1=0.60, radius2=0.60, depth=0.05)
rg = obj_from_bm('RingLight', bm, M_RINGGLOW, C_SET); rg.location = G + V((-0.33, 0, 0)); rg.rotation_euler = (0, math.radians(90), 0)
rg.modifiers.new('S', 'SOLIDIFY').thickness = 0.02
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=96, radius1=0.60, radius2=0.60, depth=0.05)
rg2 = obj_from_bm('RingLight2', bm, M_RINGGLOW, C_SET); rg2.location = G + V((0.33, 0, 0)); rg2.rotation_euler = (0, math.radians(90), 0)
rg2.modifiers.new('S', 'SOLIDIFY').thickness = 0.02
for sx in (-1, 1):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=96, radius1=0.80, radius2=0.80, depth=0.03)
    t = obj_from_bm(f'GantryTrim{sx}', bm, M_TEALP, C_SET); t.location = G + V((sx * 0.322, 0, 0)); t.rotation_euler = (0, math.radians(90), 0)
    t.modifiers.new('S', 'SOLIDIFY').thickness = 0.05
box('GantryBase', (0.70, 1.30, 0.30), (G.x, G.y, 0.15), M_WHITE, C_SET, 0.06)
box('GantryFoot', (0.80, 1.45, 0.05), (G.x, G.y, 0.025), M_TEALP, C_SET, 0.015)
# logo label on the gantry front face (+X face, camera side is -Y... the label faces +X and a bit -Y: we put it on the front lower face)
M_LOGO_D = img_mat('LogoDark', os.path.join(BRAND, 'DaKrasFilms_logo_dark.png'), 0.0, True, 0.35)
M_LOGO_W = img_mat('LogoWhite', os.path.join(BRAND, 'DaKrasFilms_logo_white.png'), 0.6, True, 0.35)
# v204: logo removed (client rule Dec 28)
if False: lg = plane('GantryLogo', (0.46, 0.46 * 0.3), (G.x + 0.352, G.y, G.z + 0.77), (math.radians(90), 0, math.radians(90)), M_LOGO_D, C_STORY)
# couch: pedestal + sliding top (COUCH root, keyed in film.py), mattress, pillow
box('CouchPedestal', (1.1, 0.42, 0.62), (-0.6, 0.7, 0.31), M_WHITE, C_SET, 0.05)
box('CouchPedestalTrim', (1.12, 0.44, 0.04), (-0.6, 0.7, 0.60), M_TEALP, C_SET, 0.01)
box('CouchRail', (2.3, 0.10, 0.06), (-1.15, 0.7, 0.66), M_GREY, C_SET, 0.01)
COUCH = bpy.data.objects.new('COUCH', None); C_SET.objects.link(COUCH); COUCH.location = (0, 0, 0)
ct = box('CouchTop', (2.05, 0.56, 0.08), (-0.55, 0.7, 0.73), M_WHITE, C_SET, 0.03); ct.parent = COUCH
M_MATT = mat_basic('Mattress', '#DDEFF2', rough=0.6)
mt = box('Mattress', (1.95, 0.52, 0.07), (-0.55, 0.7, 0.805), M_MATT, C_SET, 0.03); mt.parent = COUCH
MAT_TOP = 0.84
M_PILLOW = mat_basic('Pillow', '#FFFFFF', rough=0.7)
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
for v in bm.verts: v.co = V((v.co.x * 0.30, v.co.y * 0.46, v.co.z * 0.10))
pl = obj_from_bm('Pillow', bm, M_PILLOW, C_SET); sd = pl.modifiers.new('Sub', 'SUBSURF'); sd.levels = 3; sd.render_levels = 3
pl.location = (-1.30, 0.7, MAT_TOP + 0.045); pl.parent = COUCH

# ---------------------------------------------------------------- the boy (child_tee, decimated, lying on the couch, head on the pillow)
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(REPO, 'blender', 'characters', 'kids_nl', 'child_tee.glb'))
new = [o for o in bpy.data.objects if o not in before]
boy = [o for o in new if o.type == 'MESH'][0]
for o in new:
    if o != boy: bpy.data.objects.remove(o)
link_to(boy, C_BOY); boy.name = 'Boy'
boy.parent = None; bpy.context.view_layer.update()
mw = boy.matrix_world.copy(); boy.matrix_world = Matrix.Identity(4); boy.data.transform(mw)
dm = boy.modifiers.new('Dec', 'DECIMATE'); dm.ratio = 0.035
bpy.context.view_layer.objects.active = boy; bpy.ops.object.modifier_apply(modifier='Dec')
for p in boy.data.polygons: p.use_smooth = True
# rest: standing, faces +X, feet at z~0, height ~0.98. Scale to a ten-year-old (1.38 m).
S = 1.40
zs = [v.co.z for v in boy.data.vertices]; z0 = min(zs); zt = max(zs)
for v in boy.data.vertices: v.co = (v.co - V((0, 0, z0))) * S
H = (zt - z0) * S
# head armature: one Body bone + Neck + Head; weights by height (smooth band at the neck), arms stay rigid
NECK_Z = 0.795 * H; HEAD_Z = 0.85 * H
arm = bpy.data.armatures.new('BoyArm'); rigb = bpy.data.objects.new('Boy_Rig', arm); C_BOY.objects.link(rigb)
bpy.context.view_layer.objects.active = rigb; bpy.ops.object.mode_set(mode='EDIT')
eb = arm.edit_bones.new('Body'); eb.head = (0, 0, 0.5 * H); eb.tail = (0, 0, NECK_Z)
en = arm.edit_bones.new('Neck'); en.head = (0, 0, NECK_Z); en.tail = (0, 0, HEAD_Z); en.parent = eb
eh = arm.edit_bones.new('Head'); eh.head = (0, 0, HEAD_Z); eh.tail = (0, 0, H); eh.parent = en
for sd, sy in (('L', 1), ('R', -1)):   # v205: simple arm chain for the clutch and the rest pose (arms hang at the sides)
    ua = arm.edit_bones.new('UpperArm.' + sd); ua.head = (-0.01, sy * 0.165, 1.02); ua.tail = (-0.01, sy * 0.175, 0.80); ua.parent = eb
    fa = arm.edit_bones.new('ForeArm.' + sd); fa.head = ua.tail; fa.tail = (0.0, sy * 0.172, 0.615); fa.parent = ua; fa.use_connect = True
    hb_ = arm.edit_bones.new('Hand.' + sd); hb_.head = fa.tail; hb_.tail = (0.005, sy * 0.170, 0.50); hb_.parent = fa; hb_.use_connect = True
bpy.ops.object.mode_set(mode='OBJECT')
def ss(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
vb = boy.vertex_groups.new(name='Body'); vn = boy.vertex_groups.new(name='Neck'); vh = boy.vertex_groups.new(name='Head')
for v in boy.data.vertices:
    z = v.co.z
    wn = ss(NECK_Z - 0.06, NECK_Z + 0.01, z); wh = ss(HEAD_Z - 0.02, HEAD_Z + 0.05, z)
    wb = 1 - wn; wn2 = wn - wh
    if abs(v.co.y) > 0.13 * S / 1.4 * 1.0 and z < NECK_Z: wb, wn2, wh = 1, 0, 0   # shoulders/arms never follow the head
    vb.add([v.index], wb, 'REPLACE'); vn.add([v.index], max(0, wn2), 'REPLACE'); vh.add([v.index], wh, 'REPLACE')
AG = {}
for sd in ('L', 'R'):
    for bn in ('UpperArm', 'ForeArm', 'Hand'): AG[bn + '.' + sd] = boy.vertex_groups.new(name=bn + '.' + sd)
ARML = {sd: [V((-0.01, sy * 0.165, 1.02)), V((-0.01, sy * 0.175, 0.80)), V((0.0, sy * 0.172, 0.615)), V((0.005, sy * 0.170, 0.47))] for sd, sy in (('L', 1), ('R', -1))}
def seg_dist(p, a, b):
    ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared)); return (p - (a + ab * t)).length
for v in boy.data.vertices:
    x, y, z = v.co; sd = 'L' if y > 0 else 'R'
    if abs(y) < 0.135 or z > 1.06: continue
    pl = ARML[sd]; dd = min(seg_dist(v.co, pl[i], pl[i + 1]) for i in range(3))
    if dd > (0.024 if z < 0.70 else 0.040) or abs(y) < 0.148: continue      # arm only: the shirt sides and hem stay with the body      # only the arm itself (the wide trousers stay with the body)
    wa = 1.0 - ss(0.97, 1.06, z)
    if wa <= 0: continue
    wu = ss(0.77, 0.83, z); wh_ = 1.0 - ss(0.59, 0.64, z); wf = max(0.0, 1.0 - wu - wh_)
    for bn, w in (('UpperArm', wu), ('ForeArm', wf), ('Hand', wh_)):
        if w > 0: AG[bn + '.' + sd].add([v.index], w * wa, 'REPLACE')
    vb.add([v.index], 1.0 - wa, 'REPLACE')
# v205 face shape keys from measured landmarks (rest pose, m): eyes y +-0.029 z 1.230, brows z 1.248, mouth z 1.176 corners y +-0.018
boy.shape_key_add(name='Basis')
def face_key(name, fn):
    k = boy.shape_key_add(name=name)
    for v in boy.data.vertices:
        if v.co.x < 0.025 or v.co.z < 1.14 or v.co.z > 1.28: continue
        k.data[v.index].co = fn(v.co.copy())
def squeeze(c, amount):
    for ey in (0.029, -0.029):
        dy = abs(c.y - ey) / 0.017; dz = abs(c.z - 1.230) / 0.013
        r = max(dy, dz)
        if r < 1.0:
            f = (1 - r) ** 0.7; c.z = 1.230 + (c.z - 1.230) * (1 - amount * f)
    return c
def brows(c, dzv):
    for by in (0.031, -0.031):
        dy = abs(c.y - by) / 0.026; dz = abs(c.z - 1.249) / 0.010
        r = max(dy, dz)
        if r < 1.0:
            f = 1 - r; c.z += dzv * f; c.y -= (0.0025 if by > 0 else -0.0025) * f
    return c
def mouth(c, dzv, widen=0.0):
    if abs(c.z - 1.176) < 0.010 and 0.006 < abs(c.y) < 0.028:
        f = min(1.0, (abs(c.y) - 0.006) / 0.014) * (1 - abs(c.z - 1.176) / 0.010)
        c.z += dzv * f; c.y += (widen if c.y > 0 else -widen) * f
    return c
face_key('Wince', lambda c: mouth(brows(squeeze(c, 0.80), -0.0065), -0.0050))
face_key('EyesClosed', lambda c: squeeze(c, 0.92))
face_key('Smile', lambda c: mouth(squeeze(c, 0.22), 0.0042, 0.0015))
boy.parent = rigb; am = boy.modifiers.new('Arm', 'ARMATURE'); am.object = rigb
# lay him down: body up (+Z) -> -X (head toward the gantry), body front (+X) -> +Z (face up)
rigb.rotation_euler = (0, math.radians(-90), 0)
bpy.context.view_layer.update()
# back of the body: min local x  ->  z = MAT_TOP ; head (local z=H) at x = -1.43
xs = [v.co.x for v in boy.data.vertices]; back = min(xs)
rigb.location = (-1.43 + H, 0.7, MAT_TOP - back + 0.004)
rigb.parent = COUCH
bpy.context.view_layer.update()
# head rests on the pillow: tilt the Head/Neck forward so the back of the head touches the pillow top (pillow top = MAT_TOP + 0.095)
rigb['H'] = H
# eye catchlight / black-eye guard: nothing to fix (baked texture eyes); checked in the stills
# blanket: grid draped over the body (raycast onto the boy from above), from the chest (x=head+0.40 m) to past the feet, 1.2 cm offset
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
bev = boy.evaluated_get(dg); me_e = bev.to_mesh()
bm = bmesh.new(); bm.from_mesh(me_e); bm.transform(boy.matrix_world); bev.to_mesh_clear()
bvh = BVHTree.FromBMesh(bm)
x0 = -1.43 + 0.40; x1 = -1.43 + H + 0.06; y0 = 0.7 - 0.30; y1 = 0.7 + 0.30   # blanket from the chest (the bent decimated arm tore; simplify rule)
NX, NY = 70, 34
bmb = bmesh.new(); vv = []
for i in range(NX + 1):
    row = []
    for j in range(NY + 1):
        x = x0 + (x1 - x0) * i / NX; y = y0 + (y1 - y0) * j / NY
        hit = bvh.ray_cast(V((x, y, 2.0)), V((0, 0, -1)))
        z = MAT_TOP + 0.01
        if hit[0] is not None: z = max(z, hit[0].z + 0.018)
        row.append(V((x, y, z)))
    vv.append(row)
# smooth the heights (relaxed fabric spanning the hollows), then droop the side edges down over the mattress
import copy
for it in range(10):
    nv = copy.deepcopy(vv)
    for i in range(1, NX):
        for j in range(1, NY):
            avg = (vv[i - 1][j].z + vv[i + 1][j].z + vv[i][j - 1].z + vv[i][j + 1].z) / 4
            nv[i][j].z = max(vv[i][j].z, avg * 0.6 + vv[i][j].z * 0.4)
    vv = nv
BV = [[bmb.verts.new(p) for p in row] for row in vv]
for i in range(NX):
    for j in range(NY): bmb.faces.new((BV[i][j], BV[i + 1][j], BV[i + 1][j + 1], BV[i][j + 1]))
bm.free()
# side drapes: extrude the long edges down to below the mattress top
for j in (0, NY):
    for i in range(NX + 1):
        BV[i][j].co.y += (-0.04 if j == 0 else 0.04); BV[i][j].co.z = MAT_TOP - 0.05
for i in (NX,):
    for j in range(NY + 1): BV[i][j].co.z = min(BV[i][j].co.z, MAT_TOP - 0.03); BV[i][j].co.x += 0.03
M_BLANKET = mat_basic('Blanket', '#FF8A2A', rough=0.85)
nt = M_BLANKET.node_tree; Pn = nt.nodes['Principled BSDF']; Pn.inputs['Sheen Weight'].default_value = 0.6
wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 40; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.15
nt.links.new(wv.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], Pn.inputs['Normal'])
bl = obj_from_bm('Blanket', bmb, M_BLANKET, C_BOY)
so = bl.modifiers.new('Sol', 'SOLIDIFY'); so.thickness = 0.012; so.offset = 1.0
sbs = bl.modifiers.new('Sub', 'SUBSURF'); sbs.levels = 1; sbs.render_levels = 1
bl.parent = COUCH
# breathing shape key: chest area (first ~35% of the length) rises 7 mm
bl.shape_key_add(name='Basis'); kb = bl.shape_key_add(name='Breath')
for v in bl.data.vertices:
    t = (v.co.x - x0) / (x1 - x0); w = max(0, 1 - t / 0.38) * max(0, 1 - abs(v.co.y - 0.7) / 0.22)
    kb.data[v.index].co = v.co + V((0, 0, 0.007 * w))
kn = bl.shape_key_add(name='KneesUp'); kc = bl.shape_key_add(name='Clutch')
for v in bl.data.vertices:
    t = (v.co.x - x0) / (x1 - x0); yy = max(0, 1 - abs(v.co.y - 0.7) / 0.26)
    knee = math.exp(-((t - 0.64) / 0.13) ** 2) * yy; kn.data[v.index].co = v.co + V((-0.03 * knee, 0, 0.13 * knee))
    cl = math.exp(-((t - 0.25) / 0.09) ** 2) * max(0, 1 - abs(v.co.y - 0.7) / 0.16); kc.data[v.index].co = v.co + V((0, 0, 0.05 * cl))

# ---------------------------------------------------------------- B) monitor wall + bench + tray + mass + console
M_BEZEL = mat_basic('Bezel', '#20292E', rough=0.35, coat=0.6)
M_STEEL = mat_basic('Steel', '#C9D3D8', rough=0.25, metal=0.85)
M_BENCH = mat_basic('BenchTop', '#F3F6F7', rough=0.3, coat=0.4)
M_CAB = mat_basic('BenchCab', '#0F8E9B', rough=0.35, coat=0.3)
SC = V((1.6, 1.53, 1.70)); SW, SH = 0.78, 1.04
box('MonitorBezel', (SW + 0.10, 0.06, SH + 0.10), (SC.x, SC.y - 0.01, SC.z), M_BEZEL, C_SET, 0.015)
box('MonitorArm', (0.30, 0.03, 0.20), (SC.x, SC.y + 0.005, SC.z), M_STEEL, C_SET, 0.01)
if False: lg2 = plane('BezelLogo', (0.30, 0.09), (SC.x, SC.y - 0.0415, SC.z - SH / 2 - 0.028), (math.radians(90), 0, 0), M_LOGO_W, C_STORY)
# screen layers (each its own material with a Fade value keyed in film.py). Planes face -Y; layer k sits k*1.2 mm in front.
def screen_layer(name, k, emit=1.7, size=(SW, SH)):
    m = bpy.data.materials.new('Scr_' + name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(SCR, name + '.png'), check_existing=True); t.extension = 'CLIP'
    e = N.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = emit; L.new(t.outputs['Color'], e.inputs['Color'])
    tr = N.new('ShaderNodeBsdfTransparent')
    fd = N.new('ShaderNodeValue'); fd.name = 'Fade'; fd.outputs[0].default_value = 1.0 if name == 'g_bg' else 0.0
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(t.outputs['Alpha'], mu.inputs[0]); L.new(fd.outputs[0], mu.inputs[1])
    mx = N.new('ShaderNodeMixShader'); L.new(mu.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N['Material Output'].inputs[0])
    o = plane('S_' + name, size, (SC.x, SC.y - 0.042 - k * 0.0012, SC.z), (math.radians(90), 0, 0), m, C_STORY)
    o.visible_shadow = False
    return o
for k, n in enumerate(['g_bg', 'g1_body', 'g1_skel', 'g2_gut', 'g2_mass', 'g2_bar', 'g3_womb', 'g3_beanA', 'g3_beanB',
                       'g4_dna', 'g4_tumor', 'g5_tooth', 'g5_hair', 'g5_limb', 'g5_skel']):
    screen_layer(n, k, 1.6 if n == 'g_bg' else 1.8)
# v204 highlight style: the subject's OWN outline glows (no rings). Each _hl layer is parented to its base layer.
for n in ('g1_skel', 'g3_womb', 'g3_beanA', 'g3_beanB', 'g4_tumor', 'g5_tooth', 'g5_hair', 'g5_limb', 'g5_skel'):
    h = screen_layer(n + '_hl', 20, 3.0); base = bpy.data.objects['S_' + n]
    h.parent = base; h.matrix_parent_inverse = Matrix.Identity(4); h.location = (0, 0, 0.0006); h.rotation_euler = (0, 0, 0); h.scale = (1, 1, 1)
# small side monitors (life signs: abstract wave lines, no text) to fill the wall
for sx in (-1, 1):
    box(f'SideMon{sx}', (0.42, 0.05, 0.32), (SC.x + sx * 0.72, SC.y - 0.01, SC.z + 0.25), M_BEZEL, C_SET, 0.01)
    plane(f'SideMonScr{sx}', (0.38, 0.28), (SC.x + sx * 0.72, SC.y - 0.037, SC.z + 0.25), (math.radians(90), 0, 0),
          img_mat(f'SideScr{sx}', os.path.join(SCR, 'g_bg.png'), 1.2, False), C_SET)
# bench
TOPZ = 0.92
box('BenchTopSlab', (1.36, 0.56, 0.04), (1.60, 1.25, TOPZ - 0.02), M_BENCH, C_SET, 0.01)
box('BenchCabinet', (1.30, 0.50, TOPZ - 0.06), (1.60, 1.27, (TOPZ - 0.04) / 2), M_CAB, C_SET, 0.02)
for i in range(3): box(f'Drawer{i}', (0.40, 0.01, 0.16), (1.17 + i * 0.43, 1.015, 0.70), M_BENCH, C_SET, 0.005)
for i in range(3): box(f'Handle{i}', (0.14, 0.015, 0.015), (1.17 + i * 0.43, 1.006, 0.75), M_STEEL, C_SET, 0.004)
# tray (shallow steel tray with rim) and the ruler
TR = V((1.45, 1.20, TOPZ))
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
for v in bm.verts: v.co = V((v.co.x * 0.42, v.co.y * 0.30, v.co.z * 0.025))
tray = obj_from_bm('Tray', bm, mat_basic('TraySteel', '#B9D6DA', rough=0.22, metal=0.8), C_PROP, smooth=False)
tray.location = TR + V((0, 0, 0.0125)); bevel_all(tray, 0.008, 3)
in_ = tray.modifiers.new('Hollow', 'SOLIDIFY'); in_.thickness = 0.004
box('TrayLiner', (0.39, 0.27, 0.003), TR + V((0, 0, 0.004)), mat_basic('Liner', '#2E9FAE', rough=0.5), C_PROP, 0.0)
# ruler: steel strip with cm ticks (procedural), 14 cm mark lime
def ruler_mat():
    m = bpy.data.materials.new('Ruler'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    P.inputs['Metallic'].default_value = 0.7; P.inputs['Roughness'].default_value = 0.3
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sp.inputs[0])
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 100.0; L.new(sp.outputs[0], mu.inputs[0])
    fr = N.new('ShaderNodeMath'); fr.operation = 'FRACT'; L.new(mu.outputs[0], fr.inputs[0])
    lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.12; L.new(fr.outputs[0], lt.inputs[0])
    yt = N.new('ShaderNodeMath'); yt.operation = 'GREATER_THAN'; yt.inputs[1].default_value = 0.003; L.new(sp.outputs[1], yt.inputs[0])
    an = N.new('ShaderNodeMath'); an.operation = 'MULTIPLY'; L.new(lt.outputs[0], an.inputs[0]); L.new(yt.outputs[0], an.inputs[1])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(an.outputs[0], mx.inputs['Factor'])
    mx.inputs[6].default_value = (*srgb('#E9EEF0'), 1); mx.inputs[7].default_value = (*srgb('#1B2428'), 1)
    L.new(mx.outputs[2], P.inputs['Base Color']); return m
ru = box('Ruler', (0.16, 0.022, 0.002), TR + V((-0.01, -0.105, 0.0065)), ruler_mat(), C_PROP, 0.0)
ru.data.transform(Matrix.Translation(V((0.08, 0.011, 0))))   # object origin at the 0 mark, near edge
ru.location = TR + V((-0.09, -0.116, 0.0065))
box('Mark14', (0.0015, 0.024, 0.0025), TR + V((-0.09 + 0.14, -0.105, 0.0068)), mat_basic('MarkDark', '#1B2428'), C_STORY, 0.0)

# the mass: an ellipsoid 14 x 9 x 7.5 cm, cut in half. Half A: dome up (closed). Half B: cut face up with the parts inside.
M_MASS = mat_basic('MassPeach', '#F09A6E', rough=0.38, coat=0.5)
M_MASS.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = 0.15
M_CUT = mat_basic('MassCut', '#E8866A', rough=0.5, coat=0.2)   # v204: deeper so the parts read
def half(name):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=1.0)
    for v in bm.verts:
        n = math.sin(v.co.x * 5.1) * 0.03 + math.cos(v.co.y * 4.3 + v.co.z * 3) * 0.03
        v.co = V((v.co.x * 0.07, v.co.y * 0.045, v.co.z * 0.0375)) * (1 + n)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    r = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_outer=True)
    edges = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
    f = bmesh.ops.edgeloop_fill(bm, edges=edges)
    o = obj_from_bm(name, bm, None, C_STORY)
    o.data.materials.append(M_MASS); o.data.materials.append(M_CUT)
    for p in o.data.polygons:
        if abs(p.normal.z) > 0.99 and p.center.z > -0.001: p.material_index = 1; p.use_smooth = False
    return o
hA = half('MassHalfA'); hA.rotation_euler = (math.radians(180), 0, math.radians(8)); hA.location = TR + V((-0.075, 0.035, 0.006 + 0.0375))
hB = half('MassHalfB'); hB.rotation_euler = (0, 0, math.radians(-6)); hB.location = TR + V((0.095, 0.03, 0.006 + 0.0375))
# parts on the cut face of half B (local coords on the face z=0; parented so they follow)
M_IVORY = mat_basic('Ivory', '#FFFBF2', rough=0.3, coat=0.5)
M_NAIL = mat_basic('NailPink', '#FF9DB8', rough=0.12, coat=1.0)
M_HAIR = mat_basic('HairTuft', '#22160F', rough=0.4)
M_LIMB = mat_basic('LimbBud', '#FFD2BC', rough=0.3, coat=0.6)
def child(o, parent):
    o.parent = parent; o.matrix_parent_inverse = Matrix.Identity(4); return o
def hl_mat(name):
    """neon OUTLINE (inverted hull): only the hull's back faces show, as neon emission x Fade (keyed in film.py)."""
    m = bpy.data.materials.new('HL_' + name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    g = N.new('ShaderNodeNewGeometry'); fd = N.new('ShaderNodeValue'); fd.name = 'Fade'; fd.outputs[0].default_value = 0.0
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; L.new(g.outputs['Backfacing'], inv.inputs[1])
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(inv.outputs[0], mu.inputs[0]); L.new(fd.outputs[0], mu.inputs[1])   # only the hull's far side = the rim
    e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*srgb('#C8FF78'), 1); e.inputs['Strength'].default_value = 7.0
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    L.new(mu.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N['Material Output'].inputs[0])
    return m
def hull(o, m, th):
    o.data.materials.append(m); idx = len(o.data.materials) - 1
    so = o.modifiers.new('Outline', 'SOLIDIFY'); so.thickness = th; so.offset = 1.0; so.use_flip_normals = True; so.material_offset = idx; so.use_rim = False
    o.visible_shadow = True
HL = {k: hl_mat(k) for k in ('limb', 'hair', 'nails', 'spine', 'dish', 'ruler')}
def ell_obj(name, mat, sc_, loc, rz=0.0, ry=0.0, hlk=None, th=0.0003, segs=(18, 9)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=segs[0], v_segments=segs[1], radius=1.0)
    for v in bm.verts: v.co = V((v.co.x * sc_[0], v.co.y * sc_[1], v.co.z * sc_[2]))
    o = obj_from_bm(name, bm, mat, C_STORY); child(o, hB); o.location = loc; o.rotation_euler = (0, ry, rz)
    if hlk: hull(o, HL[hlk], th)
    return o
# v205 curled spine: 15 vertebrae on a C-curl, each a body + a small spinous process pointing outward, tapering to the tail
SPC = V((-0.010, -0.010)); R_ = 0.021
for i in range(15):
    t = i / 14; ang = math.radians(215 - 250 * t); k = 1.0 - 0.45 * t
    p = SPC + V((math.cos(ang), math.sin(ang))) * R_ * (1 - 0.25 * t)
    ell_obj(f'Vert{i}', M_IVORY, (0.0026 * k, 0.0036 * k, 0.0026 * k), (p.x, p.y, 0.0022), ang - math.pi / 2 + math.pi / 2, 0, 'spine')
    q = p + V((math.cos(ang), math.sin(ang))) * 0.0042 * k
    ell_obj(f'VertP{i}', M_IVORY, (0.0019 * k, 0.0010 * k, 0.0011 * k), (q.x, q.y, 0.0024), ang, 0, 'spine')
# tiny hand ("partially formed limb"): a short forearm, a palm, four fingers and a thumb, a pink nail on each fingertip
HB = V((0.030, 0.019)); dirh = math.radians(-8)
ell_obj('LimbArm', M_LIMB, (0.0095, 0.0034, 0.0028), (HB.x - 0.011, HB.y + 0.001, 0.0028), dirh, 0, 'limb')
ell_obj('LimbPalm', M_LIMB, (0.0058, 0.0050, 0.0022), (HB.x, HB.y, 0.0030), dirh, 0, 'limb')
for j, fa_ in enumerate((-27, -9, 9, 27)):
    a_ = dirh + math.radians(fa_); L_ = 0.0060 if j in (1, 2) else 0.0052
    c0 = V((HB.x, HB.y)) + V((math.cos(a_), math.sin(a_))) * (0.0050 + L_ / 2)
    ell_obj(f'LimbFinger{j}', M_LIMB, (L_ / 2, 0.0012, 0.0011), (c0.x, c0.y, 0.0032), a_, 0, 'limb')
    tip = V((HB.x, HB.y)) + V((math.cos(a_), math.sin(a_))) * (0.0050 + L_ * 0.86)
    ell_obj(f'NailF{j}', M_NAIL, (0.0011, 0.0009, 0.0004), (tip.x, tip.y, 0.0043), a_, 0, 'nails', 0.00022)
a_ = dirh + math.radians(70); c0 = V((HB.x, HB.y)) + V((math.cos(a_), math.sin(a_))) * 0.0068
ell_obj('LimbThumb', M_LIMB, (0.0026, 0.0012, 0.0011), (c0.x, c0.y, 0.0031), a_ - math.radians(35), 0, 'limb')
for k_, (x, y) in enumerate(((0.050, -0.010), (0.056, -0.004), (0.054, -0.017))):     # three loose tiny nails
    ell_obj(f'Nail{k_}', M_NAIL, (0.0030, 0.0023, 0.0009), (x, y, 0.0011), 0.3 * k_, 0, 'nails', 0.0003)
# a real tuft of hair: 70 fine wavy strands rooted in one spot, lying across the cut face
cu = bpy.data.curves.new('HairTuft', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.00028; cu.bevel_resolution = 1
import random; random.seed(14)
for s_ in range(70):
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(5)
    r0 = random.uniform(0, 0.0035); a0 = random.uniform(0, 6.28)
    bx, by = -0.047 + r0 * math.cos(a0), 0.020 + r0 * math.sin(a0)
    flow = math.radians(150 + random.uniform(-35, 35)); Ls = random.uniform(0.020, 0.032); wv = random.uniform(0.0008, 0.0016)
    for j, bp in enumerate(sp.bezier_points):
        t = j / 5
        bp.co = (bx + math.cos(flow) * Ls * t - math.sin(flow) * wv * math.sin(t * 9 + s_),
                 by + math.sin(flow) * Ls * t + math.cos(flow) * wv * math.sin(t * 9 + s_), 0.0010 + 0.0045 * math.sin(min(1, t * 2.2) * math.pi / 2) * (1 - 0.6 * t))
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
ht = bpy.data.objects.new('HairTuft', cu); C_STORY.objects.link(ht); cu.materials.append(M_HAIR)
bpy.context.view_layer.objects.active = ht; bpy.ops.object.select_all(action='DESELECT'); ht.select_set(True); bpy.ops.object.convert(target='MESH')
ht = bpy.context.view_layer.objects.active; ht.name = 'HairTuft'; child(ht, hB); hull(ht, HL['hair'], 0.00025)
# highlight pulse rings (lime) for the parts and the mass: scaled/keyed in film.py
M_RING = emit_mat('PulseLime', '#B6FF3B', 4.0)
def ring(name, r, loc, parent=None):
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=False, segments=64, radius=r)
    o = obj_from_bm(name, bm, M_RING, C_STORY, smooth=False)
    sk = o.modifiers.new('Sk', 'SOLIDIFY')
    o.data  # keep
    if parent: child(o, parent)
    o.location = loc
    return o
def torus_ring(name, R, r, loc, parent=None):
    bm = bmesh.new()
    segs, rs = 64, 8
    vs = []
    for i in range(segs):
        a = 2 * math.pi * i / segs; row = []
        for j in range(rs):
            b = 2 * math.pi * j / rs
            row.append(bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))))
        vs.append(row)
    for i in range(segs):
        for j in range(rs): bm.faces.new((vs[i][j], vs[(i + 1) % segs][j], vs[(i + 1) % segs][(j + 1) % rs], vs[i][(j + 1) % rs]))
    o = obj_from_bm(name, bm, M_RING, C_STORY)
    if parent: child(o, parent)
    o.location = loc; o.visible_shadow = False
    return o
# console (tilted touch panel on the bench front-right) with a glowing pad
cons = box('Console', (0.20, 0.14, 0.03), (2.10, 1.12, TOPZ + 0.035), M_BEZEL, C_PROP, 0.01, (math.radians(-18), 0, 0))
M_PAD = emit_mat('ConsolePad', '#5FF3FF', 1.5)
pad = box('ConsolePad', (0.15, 0.09, 0.002), (2.10, 1.115, TOPZ + 0.052), M_PAD, C_STORY, 0.0, (math.radians(-18), 0, 0))
# set dressing (simple, clean, readable): a steel trolley next to the couch, a teal cabinet by the bench, a plant-free wall rail clock-free
box('Trolley', (0.45, 0.35, 0.02), (0.35, 1.25, 0.85), M_STEEL, C_SET, 0.01)
for dx in (-0.2, 0.2):
    for dy in (-0.15, 0.15): cyl(f'TrolleyLeg{dx}{dy}', 0.012, 0.85, (0.35 + dx, 1.25 + dy, 0.425), M_STEEL, C_SET)
box('TrolleyShelf', (0.45, 0.35, 0.02), (0.35, 1.25, 0.30), M_STEEL, C_SET, 0.01)
box('Cabinet', (0.50, 0.42, 1.80), (3.13, 1.31, 0.90), M_CAB, C_SET, 0.03)   # v202: clear of MAIN's legs (was x 2.85: legs through it)
box('CabinetDoor', (0.23, 0.01, 1.6), (3.01, 1.095, 0.92), M_BENCH, C_SET, 0.01)
box('CabinetDoor2', (0.23, 0.01, 1.6), (3.25, 1.095, 0.92), M_BENCH, C_SET, 0.01)
box('WallCab', (1.1, 0.35, 0.5), (-0.4, 1.37, 2.15), M_WHITE, C_SET, 0.03)
C_OR = coll('OR')
ORX, ORY, ORTOP = 6.55, 0.60, 0.97
box('ORTableBase', (0.40, 0.35, 0.70), (ORX, ORY, 0.35), M_GREY, C_OR, 0.04)
box('ORTableTop', (1.95, 0.60, 0.08), (ORX, ORY, 0.88), M_STEEL, C_OR, 0.02)
box('ORPad', (1.90, 0.56, 0.05), (ORX, ORY, 0.945), mat_basic('ORPad', '#25304A', rough=0.6), C_OR, 0.02)
orb = bpy.data.objects.new('BoyOR', boy.data); C_OR.objects.link(orb)
orb.rotation_euler = (0, math.radians(-90), 0); orb.location = (5.62 + H, ORY, ORTOP - back + 0.004)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); bm.from_mesh(orb.data); bm.transform(orb.matrix_world); bvh2 = BVHTree.FromBMesh(bm)
dx0 = 5.62 + 0.22; dx1 = 5.62 + H + 0.10; NX2, NY2 = 70, 34; vv = []
for i in range(NX2 + 1):
    row = []
    for j in range(NY2 + 1):
        x = dx0 + (dx1 - dx0) * i / NX2; y = ORY - 0.40 + 0.80 * j / NY2
        hit = bvh2.ray_cast(V((x, y, 2.0)), V((0, 0, -1))); z = ORTOP + 0.012
        if hit[0] is not None: z = max(z, hit[0].z + 0.040)
        if abs(y - ORY) > 0.29: z = ORTOP - 0.18 * min(1, (abs(y - ORY) - 0.29) / 0.11)   # hangs over the table sides
        row.append(V((x, y, z)))
    vv.append(row)
# v204: dilate (local max over 4 cells) then blur, so the feet and toes make one soft mound under the drape (no spikes, no poke-through)
dil = copy.deepcopy(vv)
for i in range(NX2 + 1):
    for j in range(NY2 + 1):
        if abs(vv[i][j].y - ORY) <= 0.29:
            dil[i][j].z = max(vv[ii][jj].z for ii in range(max(0, i - 2), min(NX2, i + 2) + 1) for jj in range(max(0, j - 2), min(NY2, j + 2) + 1) if abs(vv[ii][jj].y - ORY) <= 0.29)
vv = dil
for it in range(12):
    nv = copy.deepcopy(vv)
    for i in range(1, NX2):
        for j in range(1, NY2):
            avg = (vv[i - 1][j].z + vv[i + 1][j].z + vv[i][j - 1].z + vv[i][j + 1].z) / 4
            nv[i][j].z = max(vv[i][j].z, avg * 0.6 + vv[i][j].z * 0.4) if abs(vv[i][j].y - ORY) <= 0.29 else avg * 0.5 + vv[i][j].z * 0.5
    vv = nv
bm.free(); bmd = bmesh.new(); BV = [[bmd.verts.new(p) for p in row] for row in vv]
for i in range(NX2):
    for j in range(NY2): bmd.faces.new((BV[i][j], BV[i + 1][j], BV[i + 1][j + 1], BV[i][j + 1]))
M_DRAPE = mat_basic('Drape', '#2F72C2', rough=0.85); M_DRAPE.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = 0.4
dr = obj_from_bm('Drape', bmd, M_DRAPE, C_OR); so = dr.modifiers.new('Sol', 'SOLIDIFY'); so.thickness = 0.01; so.offset = 1.0
dr.modifiers.new('Sub', 'SUBSURF').levels = 1
# anaesthesia screen at the neck: a drape hung over a bar (hides the head from the working side)
for sy in (-1, 1): cyl(f'ScreenPole{sy}', 0.012, 0.62, (5.93, ORY + sy * 0.33, ORTOP + 0.31), M_STEEL, C_OR)
cyl('ScreenBar', 0.012, 0.70, (5.93, ORY, ORTOP + 0.60), M_STEEL, C_OR, (math.radians(90), 0, 0))
plane('ScreenSheet', (0.68, 0.58), (5.935, ORY, ORTOP + 0.31), (math.radians(90), 0, math.radians(90)), M_DRAPE, C_OR)
# surgical lamp (two heads on an arm) + its light
M_LAMPF = emit_mat('LampFace', '#FFFFFF', 2.5)
for k, (lx, ly) in enumerate(((6.35, 0.55), (6.85, 0.75))):
    cyl(f'LampHead{k}', 0.26, 0.10, (lx, ly, 2.08), M_WHITE, C_OR, (0, 0, 0), 48, 0.01)
    cyl(f'LampFace{k}', 0.20, 0.005, (lx, ly, 2.027), M_LAMPF, C_OR, (0, 0, 0), 48, 0)
    cyl(f'LampArm{k}', 0.025, 0.95, (lx, ly, 2.55), M_GREY, C_OR)
# Mayo stand (on MAIN's side, to his left) with a steel ruler
MY = V((6.82, 1.00, 1.08))
box('MayoTray', (0.44, 0.30, 0.02), MY - V((0, 0, 0.01)), M_STEEL, C_OR, 0.008)
cyl('MayoPost', 0.018, 1.07, (MY.x + 0.15, MY.y + 0.10, 0.535), M_STEEL, C_OR)
box('MayoFoot', (0.40, 0.30, 0.03), (MY.x + 0.15, MY.y + 0.10, 0.015), M_GREY, C_OR, 0.01)
r2 = box('ORRuler', (0.20, 0.022, 0.002), MY + V((0.0, -0.105, 0.0012)), ruler_mat(), C_OR, 0.0)
r2.data.transform(Matrix.Translation(V((0.10, 0.0, 0)))); r2.location = MY + V((-0.16, -0.105, 0.0012)); hull(r2, HL['ruler'], 0.0015)
# kidney dish with the covered mass (a green surgical towel over it); DISH root keyed in film.py
DISH = bpy.data.objects.new('DISH', None); C_OR.objects.link(DISH); DISH.location = (6.30, ORY + 0.02, 1.075)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=1.0)
for v in bm.verts: v.co = V((v.co.x * 0.13, v.co.y * 0.075, v.co.z * 0.035))
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_outer=True)
for v in bm.verts: v.co.z += 0.035
dsh = obj_from_bm('Dish', bm, mat_basic('DishSteel', '#C9D6DB', rough=0.2, metal=0.9), C_OR); dsh.modifiers.new('S', 'SOLIDIFY').thickness = 0.003
child(dsh, DISH)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=1.0)
for v in bm.verts:
    v.co = V((v.co.x * 0.118, v.co.y * 0.068, max(v.co.z, -0.2) * 0.045 + 0.004 * math.sin(v.co.x * 40) * math.cos(v.co.y * 30)))
tw = obj_from_bm('Towel', bm, mat_basic('Towel', '#4E8F7C', rough=0.9), C_OR); tw.modifiers.new('Sub', 'SUBSURF').levels = 1
child(tw, DISH); tw.location = (0, 0, 0.036)
bm2 = bmesh.new(); bm2.from_mesh(tw.data); bmesh.ops.recalc_face_normals(bm2, faces=bm2.faces); bm2.to_mesh(tw.data); bm2.free()
# (no hull on the dish/towel: on these shapes the inverted hull read as a fill, not an outline)
# IV pole + small vitals monitor (abstract waves, no text) for a full OR
cyl('IVPole', 0.012, 1.9, (5.55, 1.20, 0.95), M_STEEL, C_OR); box('IVBag', (0.10, 0.03, 0.16), (5.55, 1.20, 1.78), mat_basic('IVBag', '#E6F4F7', rough=0.2), C_OR, 0.01)
box('VitalsMon', (0.36, 0.06, 0.28), (7.75, 1.35, 1.55), M_BEZEL, C_OR, 0.01)
plane('VitalsScr', (0.32, 0.24), (7.75, 1.318, 1.55), (math.radians(90), 0, 0), img_mat('VitalsScrM', os.path.join(SCR, 'g_bg.png'), 1.2, False), C_OR)
cyl('VitalsPost', 0.02, 1.4, (7.75, 1.40, 0.70), M_GREY, C_OR)
for x in (6.0, 7.6):
    box(f'ORCeilPanel{x}', (1.1, 0.55, 0.03), (x, 0.3, 2.985), M_LIGHTP, C_OR, 0.0)
print('SET_DONE boy H', round(H, 3))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
