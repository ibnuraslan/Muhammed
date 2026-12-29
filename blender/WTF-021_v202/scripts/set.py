"""WTF-021 stage 1: the acoustics lab, the array, ball, laptop, ruler, rail + block, beam devices, MAIN.
blender -b --factory-startup --python set.py -- ASSETS_DIR(polyhaven) TEX_DIR RIG.blend OUT.blend"""
import bpy, bmesh, math, os, sys, glob
from mathutils import Vector, Matrix, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hlib import *
A = sys.argv[sys.argv.index('--') + 1:]
PH, TEX, RIGF, OUT = A
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
V = Vector
sc.render.engine = 'CYCLES'; sc.render.fps = 60
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.frame_start, sc.frame_end = 1, 2070
C_SET = coll('SET'); C_PROPS = coll('PROPS'); C_ARR = coll('ARRAY'); C_FX = coll('FX'); C_CHAR = coll('CHAR')

H = 0.90            # bench top height
AX, AY = 0.62, -0.05   # array centre
GRID_Z = H + 0.052     # top of the transducer cans
LAP = V((0.47, 0.36, H))

# ------------------------------------------------------------------ helpers
def box(name, size, loc, mat, c, bev=0.004, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(scale=True)
    if bev: bevel_all(o, bev, 3)
    o.data.materials.append(mat); link_to(o, c)
    bpy.ops.object.shade_smooth_by_angle() if hasattr(bpy.ops.object, 'shade_smooth_by_angle') else None
    return o
def cyl(name, r, h, loc, mat, c, verts=32, rot=(0, 0, 0), bev=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    if bev: bevel_all(o, bev, 2)
    o.data.materials.append(mat); link_to(o, c)
    bpy.ops.object.shade_smooth()
    return o
def img_mat(name, path, rough=0.4, emit=0.0, metal=0.0, alpha=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True); t.interpolation = 'Cubic'
    L.new(t.outputs['Color'], P.inputs['Base Color']); P.inputs['Roughness'].default_value = rough; P.inputs['Metallic'].default_value = metal
    if emit:
        L.new(t.outputs['Color'], P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value = emit
    if alpha: L.new(t.outputs['Alpha'], P.inputs['Alpha'])
    return m
def plane(name, w, h, loc, rot, mat, c):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    o.scale = (w, h, 1); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(mat); link_to(o, c); return o
def ph_model(asset, loc, yaw=0.0, c=None, scale=1.0, zscale=1.0):
    fs = glob.glob(os.path.join(PH, asset, '*.blend'))
    with bpy.data.libraries.load(fs[0], link=False) as (src, dst):
        dst.objects = list(src.objects)
    root = bpy.data.objects.new(asset + '_ROOT', None); (c or C_PROPS).objects.link(root)
    obs = [o for o in dst.objects if o is not None]
    for o in obs:
        (c or C_PROPS).objects.link(o)
        if o.parent is None: o.parent = root
    root.location = loc; root.rotation_euler = (0, 0, math.radians(yaw)); root.scale = (scale, scale, scale * zscale)
    bpy.context.view_layer.update()
    mn = V((1e9,) * 3); mx = V((-1e9,) * 3)
    for o in obs:
        if o.type != 'MESH': continue
        for co in o.bound_box:
            w = o.matrix_world @ V(co); mn = V([min(a, b) for a, b in zip(mn, w)]); mx = V([max(a, b) for a, b in zip(mx, w)])
    print('PH', asset, 'bbox', [round(v, 3) for v in mn], [round(v, 3) for v in mx])
    return root, obs, mn, mx

# ------------------------------------------------------------------ room (teal acoustics lab, no windows)
floor = pbr('Floor', os.path.join(PH, 'floor_tiles_06'), scale=1.0, tint='#D9E4E2', tint_fac=0.25, bright=1.1)
plane('Floor', 9, 9, (0.8, 0, 0), (0, 0, 0), floor, C_SET)
wall = pbr('WallTeal', os.path.join(PH, 'white_plaster_02'), scale=1.0, tint='#139BA6', tint_fac=1.0, bright=0.95)
ceil = mat_basic('Ceiling', '#E8F0EF', 0.8)
plane('Wall_back', 9, 3.2, (2.45, 0, 1.6), (math.radians(90), 0, math.radians(90)), wall, C_SET)
plane('Wall_front', 9, 3.2, (-2.2, 0, 1.6), (math.radians(90), 0, math.radians(90)), wall, C_SET)
plane('Wall_left', 9, 3.2, (0.8, 2.6, 1.6), (math.radians(90), 0, 0), wall, C_SET)
plane('Wall_right', 9, 3.2, (0.8, -2.6, 1.6), (math.radians(90), 0, 0), wall, C_SET)
plane('Ceiling', 9, 9, (0.8, 0, 3.2), (0, 0, 0), ceil, C_SET)
# acoustic foam panels (pale teal egg-crate) on the back and side walls
foam = bpy.data.materials.new('Foam'); foam.use_nodes = True
Nf = foam.node_tree.nodes; Lf = foam.node_tree.links; Pf = Nf['Principled BSDF']
Pf.inputs['Base Color'].default_value = (*srgb('#BFE6E2'), 1); Pf.inputs['Roughness'].default_value = 0.95
tcf = Nf.new('ShaderNodeTexCoord'); w1 = Nf.new('ShaderNodeTexWave'); w1.inputs['Scale'].default_value = 9; w1.bands_direction = 'X'
w2 = Nf.new('ShaderNodeTexWave'); w2.inputs['Scale'].default_value = 9; w2.bands_direction = 'Z'
Lf.new(tcf.outputs['Object'], w1.inputs['Vector']); Lf.new(tcf.outputs['Object'], w2.inputs['Vector'])
mm = Nf.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; Lf.new(w1.outputs['Fac'], mm.inputs[0]); Lf.new(w2.outputs['Fac'], mm.inputs[1])
bp = Nf.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.8; Lf.new(mm.outputs[0], bp.inputs['Height']); Lf.new(bp.outputs['Normal'], Pf.inputs['Normal'])
for i, (y, z) in enumerate([(-1.6, 1.9), (-0.55, 1.9), (0.5, 1.9), (1.55, 1.9), (-1.6, 2.75), (-0.55, 2.75), (0.5, 2.75), (1.55, 2.75)]):
    box(f'Foam_{i}', (0.06, 0.95, 0.78), (2.41, y, z), foam, C_SET, 0.01)
for i, x in enumerate([-1.6, -0.5, 0.6]):
    box(f'FoamL_{i}', (0.95, 0.06, 0.78), (x, 2.56, 1.95), foam, C_SET, 0.01)
    box(f'FoamR_{i}', (0.95, 0.06, 0.78), (x, -2.56, 1.95), foam, C_SET, 0.01)
# skirting / wainscot band in white
skirt = mat_basic('Skirt', '#F2F5F4', 0.4)
box('Wainscot_back', (0.03, 9, 0.12), (2.43, 0, 0.06), skirt, C_SET, 0.003)
box('Wainscot_front', (0.03, 9, 0.12), (-2.18, 0, 0.06), skirt, C_SET, 0.003)

# ------------------------------------------------------------------ bench (Poly Haven metal office desk, scaled to a 0.90 m lab bench)
r_, obs_, mn_, mx_ = ph_model('metal_office_desk', (0, 0, 0))
dz = mx_.z - mn_.z; dx = mx_.x - mn_.x; dy = mx_.y - mn_.y
# orient long side along Y
if dx > dy:
    r_.rotation_euler = (0, 0, math.radians(90)); bpy.context.view_layer.update()
    r_.location = (0, 0, 0); bpy.context.view_layer.update()
mn = V((1e9,) * 3); mx = V((-1e9,) * 3)
for o in obs_:
    if o.type == 'MESH':
        for co in o.bound_box:
            w = o.matrix_world @ V(co); mn = V([min(a, b) for a, b in zip(mn, w)]); mx = V([max(a, b) for a, b in zip(mx, w)])
sz = H / (mx.z - mn.z)
r_.scale = (1.15, 1.15, sz); bpy.context.view_layer.update()
mn = V((1e9,) * 3); mx = V((-1e9,) * 3)
for o in obs_:
    if o.type == 'MESH':
        for co in o.bound_box:
            w = o.matrix_world @ V(co); mn = V([min(a, b) for a, b in zip(mn, w)]); mx = V([max(a, b) for a, b in zip(mx, w)])
r_.location += V((0.33 - mn.x, 0.12 - (mn.y + mx.y) / 2, -mn.z)); bpy.context.view_layer.update()
BENCH_X0, BENCH_X1 = 0.33, 0.33 + (mx.x - mn.x); BENCH_Y0, BENCH_Y1 = 0.12 - (mx.y - mn.y) / 2, 0.12 + (mx.y - mn.y) / 2
print('BENCH', BENCH_X0, BENCH_X1, BENCH_Y0, BENCH_Y1)
# white lab worktop over the desk top (clean bright surface)
top = mat_basic('Worktop', '#DCE3E1', 0.4, coat=0.2)
box('Worktop', (BENCH_X1 - BENCH_X0 + 0.04, BENCH_Y1 - BENCH_Y0 + 0.04, 0.025), ((BENCH_X0 + BENCH_X1) / 2, (BENCH_Y0 + BENCH_Y1) / 2, H - 0.0125 + 0.001), top, C_SET, 0.006)

# ------------------------------------------------------------------ the phased array (16 x 16 = 256 transducers)
alu = mat_basic('AluWhite', '#E9ECEE', 0.3, 0.6)
pcb = mat_basic('PCB', '#0F3B3A', 0.45, 0.1, coat=0.4)
can = mat_basic('Can', '#C9CDD2', 0.22, 1.0)
# transducer face: black mesh with an emissive ripple driven by a keyed value 'RIPPLE_T' (no Scene Time)
mesh_m = bpy.data.materials.new('CanFace'); mesh_m.use_nodes = True
Nm = mesh_m.node_tree.nodes; Lm = mesh_m.node_tree.links; Pm = Nm['Principled BSDF']
Pm.inputs['Base Color'].default_value = (0.02, 0.022, 0.025, 1); Pm.inputs['Roughness'].default_value = 0.6
gtc = Nm.new('ShaderNodeTexCoord'); vor = Nm.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 900
Lm.new(gtc.outputs['Object'], vor.inputs['Vector'])
bpm = Nm.new('ShaderNodeBump'); bpm.inputs['Strength'].default_value = 0.6; Lm.new(vor.outputs['Distance'], bpm.inputs['Height']); Lm.new(bpm.outputs['Normal'], Pm.inputs['Normal'])
geo = Nm.new('ShaderNodeNewGeometry')
sub = Nm.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = (AX, AY, 0)
Lm.new(geo.outputs['Position'], sub.inputs[0])
sxy = Nm.new('ShaderNodeSeparateXYZ'); Lm.new(sub.outputs[0], sxy.inputs[0])
cxy = Nm.new('ShaderNodeCombineXYZ'); Lm.new(sxy.outputs['X'], cxy.inputs['X']); Lm.new(sxy.outputs['Y'], cxy.inputs['Y'])
ln = Nm.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; Lm.new(cxy.outputs[0], ln.inputs[0])
rt = Nm.new('ShaderNodeValue'); rt.name = 'RIPPLE_T'; rt.outputs[0].default_value = -1.0
dd = Nm.new('ShaderNodeMath'); dd.operation = 'SUBTRACT'; Lm.new(ln.outputs['Value'], dd.inputs[0]); Lm.new(rt.outputs[0], dd.inputs[1])
ab = Nm.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; Lm.new(dd.outputs[0], ab.inputs[0])
band = Nm.new('ShaderNodeMapRange'); band.interpolation_type = 'SMOOTHSTEP'; Lm.new(ab.outputs[0], band.inputs['Value'])
band.inputs['From Min'].default_value = 0.0; band.inputs['From Max'].default_value = 0.035; band.inputs['To Min'].default_value = 1.0; band.inputs['To Max'].default_value = 0.0
glow = Nm.new('ShaderNodeValue'); glow.name = 'FACE_GLOW'; glow.outputs[0].default_value = 0.0
add = Nm.new('ShaderNodeMath'); add.operation = 'ADD'; Lm.new(band.outputs['Result'], add.inputs[0]); Lm.new(glow.outputs[0], add.inputs[1])
es = Nm.new('ShaderNodeMath'); es.operation = 'MULTIPLY'; es.inputs[1].default_value = 6.0; Lm.new(add.outputs[0], es.inputs[0])
Pm.inputs['Emission Color'].default_value = (*srgb('#38E8F0'), 1); Lm.new(es.outputs[0], Pm.inputs['Emission Strength'])
ARR = bpy.data.objects.new('ARRAY_ROOT', None); C_ARR.objects.link(ARR); ARR.location = (AX, AY, H)
b = box('Array_Box', (0.31, 0.31, 0.040), (AX, AY, H + 0.020), alu, C_ARR, 0.006)
box('Array_PCB', (0.292, 0.292, 0.004), (AX, AY, H + 0.042), pcb, C_ARR, 0.001)
# one transducer, then instanced on the grid
bm_ = bpy.data.meshes.new('CanMesh'); bmm = bmesh.new()
bmesh.ops.create_cone(bmm, cap_ends=True, segments=24, radius1=0.0078, radius2=0.0078, depth=0.008)
for v in bmm.verts: v.co.z += 0.004
bmm.to_mesh(bm_); bmm.free()
tcan = bpy.data.objects.new('Can_proto', bm_); C_ARR.objects.link(tcan); tcan.data.materials.append(can)
for p in tcan.data.polygons: p.use_smooth = True
bf = bpy.data.meshes.new('FaceMesh'); bmm = bmesh.new()
bmesh.ops.create_circle(bmm, cap_ends=True, segments=24, radius=0.0066)
for v in bmm.verts: v.co.z += 0.0082
bmm.to_mesh(bf); bmm.free()
tface = bpy.data.objects.new('Face_proto', bf); C_ARR.objects.link(tface); tface.data.materials.append(mesh_m)
# grid points
gm = bpy.data.meshes.new('GridPts'); pts = []
for i in range(16):
    for j in range(16):
        pts.append((AX + (i - 7.5) * 0.0175, AY + (j - 7.5) * 0.0175, H + 0.044))
gm.from_pydata(pts, [], []); GP = bpy.data.objects.new('Array_Grid', gm); C_ARR.objects.link(GP)
def instance_on(points_obj, proto, name):
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    gi = ng.nodes.new('NodeGroupInput'); go = ng.nodes.new('NodeGroupOutput')
    ip = ng.nodes.new('GeometryNodeInstanceOnPoints'); oi = ng.nodes.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = proto
    rl = ng.nodes.new('GeometryNodeRealizeInstances')
    ng.links.new(gi.outputs[0], ip.inputs['Points']); ng.links.new(oi.outputs['Geometry'], ip.inputs['Instance'])
    ng.links.new(ip.outputs['Instances'], rl.inputs[0]); ng.links.new(rl.outputs[0], go.inputs[0])
    o = bpy.data.objects.new(name, points_obj.data.copy()); C_ARR.objects.link(o)
    md = o.modifiers.new(name, 'NODES'); md.node_group = ng
    o.data.materials.append(proto.data.materials[0])
    return o
instance_on(GP, tcan, 'Array_Cans'); instance_on(GP, tface, 'Array_Faces')
GP.hide_render = True; GP.hide_viewport = True
tcan.location.z = -50; tface.location.z = -50          # protos parked under the floor (object info uses original geometry)
tcan.hide_render = True; tface.hide_render = True
# front label with the logo (faces -X, toward MAIN and the front cameras)
lab = img_mat('ArrayLabel', os.path.join(TEX, 'array_label.png'), 0.35)
plane('Array_Label', 0.27, 0.045, (AX - 0.1556, AY, H + 0.020), (math.radians(90), 0, math.radians(-90)), lab, C_ARR)
# cable to the laptop
cab = mat_basic('Cable', '#1A1C20', 0.5)
cv = bpy.data.curves.new('CableC', 'CURVE'); cv.dimensions = '3D'; cv.bevel_depth = 0.003; sp = cv.splines.new('BEZIER'); sp.bezier_points.add(2)
for k, p in enumerate([(AX - 0.08, AY + 0.155, H + 0.01), (AX - 0.1, AY + 0.28, H + 0.002), (LAP.x + 0.12, LAP.y - 0.08, H + 0.004)]):
    bp_ = sp.bezier_points[k]; bp_.co = p; bp_.handle_left_type = bp_.handle_right_type = 'AUTO'
co_ = bpy.data.objects.new('Cable', cv); C_ARR.objects.link(co_); co_.data.materials.append(cab)

# ------------------------------------------------------------------ the ball (1.2 cm white EPS bead) on an Empty
ballm = mat_basic('EPS', '#FBFBF8', 0.55)
ballm.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = 0.35
ballm.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value = (0.004, 0.004, 0.004)
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.013); BALL = bpy.context.object; BALL.name = 'Ball'
bpy.ops.object.shade_smooth(); BALL.data.materials.append(ballm); link_to(BALL, C_PROPS)
BALL.location = (AX, AY, GRID_Z + 0.25)

# ------------------------------------------------------------------ laptop (modern, bevelled aluminium, screen faces MAIN)
lap_alu = mat_basic('LapAlu', '#B9BEC4', 0.28, 0.9)
kb = img_mat('Keyboard', os.path.join(TEX, 'keyboard.png'), 0.6)
scr = img_mat('Screen', os.path.join(TEX, 'screen.png'), 0.15, emit=2.2)
LROOT = bpy.data.objects.new('LAPTOP_ROOT', None); C_PROPS.objects.link(LROOT); LROOT.location = LAP; LROOT.rotation_euler = (0, 0, math.radians(180 - 8))
base = box('Lap_Base', (0.235, 0.33, 0.016), (0, 0, 0.008), lap_alu, C_PROPS, 0.004); base.parent = LROOT
k_ = plane('Lap_Keys', 0.30, 0.205, (0, 0, 0.0162), (0, 0, math.radians(90)), kb, C_PROPS); k_.parent = LROOT
# keyboard image: x along the laptop width (local Y). The user sits at local -X... laptop faces local +X? -> user at local +X after 180 yaw
k_.rotation_euler = (0, 0, math.radians(-90))
LID = bpy.data.objects.new('Lap_Hinge', None); C_PROPS.objects.link(LID); LID.parent = LROOT; LID.location = (-0.1175, 0, 0.016)
LID.rotation_euler = (0, math.radians(-105 + 90), 0)     # lid tilted back ~105 deg from the base
lid = box('Lap_Lid', (0.007, 0.33, 0.225), (0, 0, 0.1125), lap_alu, C_PROPS, 0.003); lid.parent = LID
s_ = plane('Lap_Screen', 0.30, 0.19, (0.0038, 0, 0.115), (math.radians(90), 0, math.radians(90)), scr, C_PROPS); s_.parent = LID
stk = img_mat('Sticker', os.path.join(TEX, 'sticker.png'), 0.45, alpha=True)
# (no logo sticker on the lid: client rule Dec 28)
# position dot on the screen (mirrors the ball)
dotm = emit_mat('ScreenDot', '#FFC43C', 8.0)
bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.004); DOT = bpy.context.object; DOT.name = 'Lap_Dot'
DOT.data.materials.append(dotm); link_to(DOT, C_PROPS); DOT.parent = LID; DOT.location = (0.0046, 0.0, 0.17)
DOT.scale = (0.25, 1, 1)

# ------------------------------------------------------------------ ruler (50 cm, upright, faces MAIN and the front cameras)
rul = img_mat('Ruler', os.path.join(TEX, 'ruler.png'), 0.4)
RUL = bpy.data.objects.new('RULER_ROOT', None); C_PROPS.objects.link(RUL); RUL.location = (AX + 0.20, AY + 0.18, H)          # v202: behind the array, out of the side two-shots
RUL.rotation_euler = (0, 0, math.radians(110))     # face toward the side (-Y) cameras
rb = box('Ruler_Base', (0.07, 0.10, 0.012), (0, 0, 0.006), mat_basic('RulerBase', '#2B2F36', 0.4), C_PROPS, 0.003); rb.parent = RUL
rbar = box('Ruler_Body', (0.006, 0.04, 0.52), (0, 0, (GRID_Z - H) + 0.25), mat_basic('RulerEdge', '#F6F4EC', 0.4), C_PROPS, 0.001); rbar.parent = RUL
rf = plane('Ruler_Face', 0.04, 0.52, (-0.0031, 0, (GRID_Z - H) + 0.25), (math.radians(90), 0, math.radians(-90)), rul, C_PROPS); rf.parent = RUL
# the face's 0 mark must sit at the grid height: ruler image has 0 at 100 px from the bottom (1 cm) of 52 cm
CUR = bpy.data.objects.new('Ruler_Cursor', None); C_PROPS.objects.link(CUR); CUR.parent = RUL
red = mat_basic('CursorRed', '#E8322E', 0.35, emit=1.5, emit_col='#FF3A30')
cc = box('Cursor_Clip', (0.016, 0.052, 0.012), (0, 0, 0), red, C_PROPS, 0.002); cc.parent = CUR
ptr = box('Cursor_Ptr', (0.004, 0.09, 0.0025), (-0.006, -0.04, 0), red, C_PROPS, 0.0008); ptr.parent = CUR
CUR.location = (-0.002, 0, (GRID_Z - H) + 0.0)

# ------------------------------------------------------------------ motor rail + obstacle block (block slides in from behind, no hand)
rail_m = mat_basic('RailAlu', '#AEB4BA', 0.3, 1.0); motor_m = mat_basic('Motor', '#22262C', 0.35, 0.4)
RAIL_Y = AY - 0.21; RAIL_Z = H + 0.10
for x in (AX - 0.30, AX + 0.18):
    box('Rail_Post', (0.03, 0.03, RAIL_Z - H), (x, RAIL_Y, H + (RAIL_Z - H) / 2), rail_m, C_PROPS, 0.002)
box('Rail_Bar', (0.52, 0.03, 0.03), (AX - 0.06, RAIL_Y, RAIL_Z + 0.015), rail_m, C_PROPS, 0.003)
mot = box('Rail_Motor', (0.055, 0.055, 0.055), (AX - 0.345, RAIL_Y, RAIL_Z + 0.015), motor_m, C_PROPS, 0.004)
cyl('Rail_MotorCap', 0.02, 0.02, (AX - 0.382, RAIL_Y, RAIL_Z + 0.015), rail_m, C_PROPS, rot=(0, math.radians(90), 0))
CAR = bpy.data.objects.new('CARRIAGE', None); C_PROPS.objects.link(CAR); CAR.location = (AX - 0.24, RAIL_Y, RAIL_Z + 0.015)
c1 = box('Carriage', (0.06, 0.045, 0.045), (0, 0, 0), motor_m, C_PROPS, 0.004); c1.parent = CAR
arm = box('Carriage_Arm', (0.02, 0.15, 0.012), (0, 0.085, -0.03), rail_m, C_PROPS, 0.002); arm.parent = CAR
blk_m = mat_basic('BlockTeal', '#1E7F8C', 0.32, 0.8, coat=0.5)
BLK = box('Obstacle_Block', (0.12, 0.12, 0.03), (0, 0.21, -0.055), blk_m, C_PROPS, 0.006); BLK.parent = CAR
# block centre ends at (AX, AY, RAIL_Z + 0.015 - 0.055) = H + 0.06 above the board; ball lives at GRID_Z + 0.30 by then

# ------------------------------------------------------------------ bench dressing (Poly Haven CC0)
ph_model('retro_multimeter', (BENCH_X0 + 0.22, BENCH_Y0 + 0.18, H), yaw=200)
ph_model('circuit_board', (BENCH_X0 + 0.45, -0.72, H + 0.002), yaw=20)
ph_model('stationery_supplies', (BENCH_X1 - 0.12, 0.38, H), yaw=170)
ph_model('industrial_microscope', (BENCH_X1 - 0.18, BENCH_Y0 + 0.12, H), yaw=160)
# back wall: steel shelves with the chemistry set, crate, plant; wall clock
ph_model('steel_frame_shelves_01', (2.15, -1.1, 0), yaw=90)
ph_model('steel_frame_shelves_01', (2.15, 1.25, 0), yaw=90)
ph_model('chemistry_set', (2.05, 1.25, 0.0), yaw=90)
ph_model('potted_plant_01', (1.9, 0.1, 0), yaw=0)
ph_model('plastic_crate_01', (1.95, -0.35, 0), yaw=10)
ph_model('wall_clock', (2.40, 0.1, 2.25), yaw=-90)
ph_model('mounted_fluorescent_lights', (0.6, 0.0, 3.18), yaw=90)
ph_model('mounted_fluorescent_lights', (-1.0, 0.0, 3.18), yaw=90)
ph_model('metal_stool_01', (-0.6, -0.85, 0), yaw=30)
ph_model('clipboard', (BENCH_X0 + 0.25, 0.80, H + 0.001), yaw=80)

# ------------------------------------------------------------------ beam devices (emission, no volumes)
def fx_mat(name, hexc, strength):
    """emission * object colour (alpha in the colour's A channel) mixed with transparency"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    oi = N.new('ShaderNodeObjectInfo'); e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*srgb(hexc), 1)
    e.inputs['Strength'].default_value = strength
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    L.new(oi.outputs['Alpha'], mx.inputs['Fac']); L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N['Material Output'].inputs[0])
    return m
ring_m = fx_mat('FX_Ring', '#19D8F0', 3.2)
disc_m = fx_mat('FX_Disc', '#22D0F2', 2.2)
pulse_m = fx_mat('FX_Pulse', '#FFFFFF', 9.0)
arrow_dn = fx_mat('FX_ArrowDown', '#FFC43C', 6.0)
arrow_up = fx_mat('FX_ArrowUp', '#4FF2FF', 6.0)
def nofx_vis(o):
    o.visible_shadow = False
    try: o.visible_diffuse = False; o.visible_glossy = True
    except Exception: pass
RINGS = []
for i in range(9):
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.011, major_segments=64, minor_segments=8, location=(AX, AY, GRID_Z))
    o = bpy.context.object; o.name = f'FX_Ring_{i}'; o.data.materials.append(ring_m); link_to(o, C_FX); o.color = (1, 1, 1, 0); nofx_vis(o)
    bpy.ops.object.shade_smooth(); RINGS.append(o)
DISCS = []
for i in range(10):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.0, depth=0.0006, location=(AX, AY, GRID_Z))
    o = bpy.context.object; o.name = f'FX_Disc_{i}'; o.data.materials.append(disc_m); link_to(o, C_FX); o.color = (1, 1, 1, 0); nofx_vis(o)
    o.scale = (0.022, 0.022, 1); DISCS.append(o)
PULSE = []
for i in range(2):
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.03, major_segments=48, minor_segments=8)
    o = bpy.context.object; o.name = f'FX_Pulse_{i}'; o.data.materials.append(pulse_m); link_to(o, C_FX); o.color = (1, 1, 1, 0); nofx_vis(o); PULSE.append(o)
def arrow(name, mat, down):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.0035, radius2=0.0035, depth=0.03)
    for v in bm.verts: v.co.z += 0.015
    r = bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.009, radius2=0.0, depth=0.016)
    for v in r['verts']: v.co.z += 0.038
    if down:
        for v in bm.verts: v.co.z = -v.co.z
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); C_FX.objects.link(o); o.data.materials.append(mat); o.color = (1, 1, 1, 0); nofx_vis(o); return o
ARROW_DN = arrow('FX_Gravity', arrow_dn, True)
ARROW_UP = [arrow(f'FX_Push_{k}', arrow_up, False) for k in range(2)]

# ------------------------------------------------------------------ MAIN (C27/C32 Grafter rig, hair fix already applied)
with bpy.data.libraries.load(RIGF, link=False) as (src, dst):
    dst.collections = [c for c in src.collections if c == 'Grafter']
gc = bpy.data.collections['Grafter']; C_CHAR.children.link(gc)
print('RIG OK', [o.name for o in gc.objects][:5])
# hair must read near-black (director audit v202): darken the albedo, calm the sheen/specular
hm = bpy.data.materials['Main_Hair']; Nh = hm.node_tree.nodes; Lh = hm.node_tree.links; Ph = Nh['Principled BSDF']
src = [l for l in Lh if l.to_node == Ph and l.to_socket.name == 'Base Color'][0].from_socket
hs = Nh.new('ShaderNodeHueSaturation'); hs.inputs['Value'].default_value = 0.22; hs.inputs['Saturation'].default_value = 0.85
Lh.new(src, hs.inputs['Color']); Lh.new(hs.outputs['Color'], Ph.inputs['Base Color'])
Ph.inputs['Sheen Weight'].default_value = 0.12; Ph.inputs['Specular IOR Level'].default_value = 0.32

# ------------------------------------------------------------------ lights + world
wd = bpy.data.worlds.new('World'); sc.world = wd; wd.use_nodes = True
Nw = wd.node_tree.nodes; Lw = wd.node_tree.links; bg = Nw['Background']
et = Nw.new('ShaderNodeTexEnvironment'); et.image = bpy.data.images.load(glob.glob(os.path.join(PH, 'hdri', '*.hdr'))[0])
Lw.new(et.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 0.6
def area(name, loc, rot, size, power, hexc, shape='RECTANGLE', sy=None):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power; ld.color = srgb(hexc); ld.shape = shape; ld.size = size
    if sy: ld.size_y = sy
    o = bpy.data.objects.new(name, ld); C_SET.objects.link(o); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]
    try: ld.use_soft_falloff = True
    except Exception: pass
    return o
area('Ceil_A', (0.6, 0.0, 3.05), (0, 0, 0), 1.2, 260, '#F4FBFF', sy=0.4)
area('Ceil_B', (-1.0, 0.0, 3.05), (0, 0, 0), 1.2, 200, '#F4FBFF', sy=0.4)
area('Key_Warm', (1.5, 1.3, 2.2), (55, 0, 135), 0.9, 140, '#FFD9A8')
area('Fill_Cool', (-1.2, -1.6, 1.8), (60, 0, -50), 1.4, 90, '#A8E6FF')
area('Rim_Ball', (1.2, -0.9, 1.6), (65, 0, -120), 0.4, 35, '#E8FBFF')
area('Front_Soft', (-1.6, 0.4, 1.6), (70, 0, -90), 1.2, 70, '#FFF1DE')

bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SET SAVED', OUT)
