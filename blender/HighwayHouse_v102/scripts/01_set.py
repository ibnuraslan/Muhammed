"""HighwayHouse v102 master set: ground, road network (GN, keyed build progress, cutaway), tunnel sections,
trench, sky world with day/night factor, sun.  blender -b --factory-startup --python 01_set.py -- OUT.blend"""
import bpy, bmesh, math, sys, os
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
OUT = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 60; sc.frame_start = 1; sc.frame_end = 2574
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.engine = 'CYCLES'
# Standard view transform: the client's exact sky hex values pass through 1:1 (AgX Punchy cannot reach #5CCFF5: measured #A9CEEF)
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
C_SET = coll('SET'); C_ROAD = coll('ROAD'); C_TUN = coll('TUNNEL')

# ---------------- materials
def mat_nodes(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes['Principled BSDF']
def noise_tint(name, c1, c2, scale, rough, coords='Object', bump=0.25):
    m, N, L, p = mat_nodes(name)
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale
    nz.inputs['Detail'].default_value = 6
    L.new(tc.outputs[coords], nz.inputs['Vector'])
    rp = N.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color = (*srgb(c1), 1); rp.color_ramp.elements[1].color = (*srgb(c2), 1)
    rp.color_ramp.elements[0].position = 0.35; rp.color_ramp.elements[1].position = 0.65
    L.new(nz.outputs['Fac'], rp.inputs[0]); L.new(rp.outputs[0], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough
    b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = 0.02
    L.new(nz.outputs['Fac'], b.inputs['Height']); L.new(b.outputs[0], p.inputs['Normal'])
    return m
M_GRASS = noise_tint('MAT_grass', '4FAE2E', '7FD14A', 0.35, 0.8)
M_SOIL = noise_tint('MAT_soil', 'B87A45', 'D69A5E', 0.6, 0.85)
M_CONC = noise_tint('MAT_concrete_v102', '5E676E', '7C858B', 1.2, 0.7, bump=0.15)
M_GRAVEL = noise_tint('MAT_gravel', '9C9389', 'BDB5AB', 6.0, 0.9)

# asphalt deck with lane paint from the GN attributes road_u (m along) and road_v (m across, -7..7)
m, N, L, p = mat_nodes('MAT_road_deck')
au = N.new('ShaderNodeAttribute'); au.attribute_name = 'road_u'
av = N.new('ShaderNodeAttribute'); av.attribute_name = 'road_v'
tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0
L.new(tc.outputs['Object'], nz.inputs['Vector'])
rp = N.new('ShaderNodeValToRGB'); e = rp.color_ramp.elements
e[0].color = (*srgb('3A3F47'), 1); e[1].color = (*srgb('555B64'), 1); L.new(nz.outputs['Fac'], rp.inputs[0])
def M(op, a, b=None):
    n = N.new('ShaderNodeMath'); n.operation = op
    for k, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[k].default_value = v
        else: L.new(v, n.inputs[k])
    return n.outputs[0]
v = av.outputs['Fac']; u = au.outputs['Fac']
alen = N.new('ShaderNodeAttribute'); alen.attribute_name = 'road_len'
mlo = N.new('ShaderNodeAttribute'); mlo.attribute_type = 'OBJECT'; mlo.attribute_name = 'mask_lo'
mhi = N.new('ShaderNodeAttribute'); mhi.attribute_type = 'OBJECT'; mhi.attribute_name = 'mask_hi'
def band(c, w): return M('LESS_THAN', M('ABSOLUTE', M('SUBTRACT', v, c)), w)
dash = M('LESS_THAN', M('FRACT', M('DIVIDE', u, 9.0)), 0.4)
white = M('MAXIMUM', band(-6.4, 0.08), band(6.4, 0.08))
white = M('MAXIMUM', white, M('MULTIPLY', dash, band(-3.2, 0.07)))
white = M('MAXIMUM', white, M('MULTIPLY', dash, band(3.2, 0.07)))
yellow = M('MAXIMUM', band(-0.18, 0.06), band(0.18, 0.06))
okm = M('MULTIPLY', M('GREATER_THAN', u, mlo.outputs['Fac']), M('LESS_THAN', u, M('SUBTRACT', alen.outputs['Fac'], mhi.outputs['Fac'])))
white = M('MULTIPLY', white, okm); yellow = M('MULTIPLY', yellow, okm)
mx1 = N.new('ShaderNodeMix'); mx1.data_type = 'RGBA'; L.new(white, mx1.inputs[0]); L.new(rp.outputs[0], mx1.inputs[6]); mx1.inputs[7].default_value = (0.92, 0.92, 0.92, 1)
mx2 = N.new('ShaderNodeMix'); mx2.data_type = 'RGBA'; L.new(yellow, mx2.inputs[0]); L.new(mx1.outputs[2], mx2.inputs[6]); mx2.inputs[7].default_value = (*srgb('F5C518'), 1)
L.new(mx2.outputs[2], p.inputs['Base Color']); p.inputs['Roughness'].default_value = 0.55
# edge faces of the deck / embankment cut faces read as soil (material index 1 set in GN by normal)
M_DECK = m
m, N, L, p = mat_nodes('MAT_embank')
tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.6; nz.inputs['Detail'].default_value = 6
L.new(tc.outputs['Object'], nz.inputs['Vector'])
r1 = N.new('ShaderNodeValToRGB'); r1.color_ramp.elements[0].color = (*srgb('B87A45'), 1); r1.color_ramp.elements[1].color = (*srgb('D69A5E'), 1)
r2 = N.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].color = (*srgb('4E7F38'), 1); r2.color_ramp.elements[1].color = (*srgb('6E9A4A'), 1)
L.new(nz.outputs['Fac'], r1.inputs[0]); L.new(nz.outputs['Fac'], r2.inputs[0])
gv = N.new('ShaderNodeValue'); gv.name = 'GRASS'; gv.outputs[0].default_value = 0.0
mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(gv.outputs[0], mx.inputs[0]); L.new(r1.outputs[0], mx.inputs[6]); L.new(r2.outputs[0], mx.inputs[7])
L.new(mx.outputs[2], p.inputs['Base Color']); p.inputs['Roughness'].default_value = 0.85
bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; L.new(nz.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], p.inputs['Normal'])
M_EMBANK = m

# ---------------- road profiles (closed polys in XY plane; Curve to Mesh uses profile X across, Y up)
def poly_profile(name, pts):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, (x, y) in enumerate(pts): sp.points[i].co = (x, -y, 0, 1)   # Curve to Mesh maps profile -Y to world up here
    sp.use_cyclic_u = True
    o = bpy.data.objects.new(name, cu); C_ROAD.objects.link(o); o.hide_render = True; o.hide_viewport = True
    return o
H = 2.9  # embankment height
P_EMB = poly_profile('PROF_embank', [(-12.4, 0.0), (12.4, 0.0), (8.0, H), (-8.0, H)])
P_DECK = poly_profile('PROF_deck', [(-7.0, H - 0.02), (7.0, H - 0.02), (7.0, H + 0.14), (-7.0, H + 0.14)])

# ---------------- GN group: trim by progress, sweep profile, store u/v, optional boolean cut
def build_gn():
    ng = bpy.data.node_groups.new('RoadBuilder', 'GeometryNodeTree')
    I = ng.interface
    I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    I.new_socket('Profile', in_out='INPUT', socket_type='NodeSocketObject')
    s_prog = I.new_socket('Progress', in_out='INPUT', socket_type='NodeSocketFloat'); s_prog.min_value = 0; s_prog.max_value = 1
    I.new_socket('Start', in_out='INPUT', socket_type='NodeSocketFloat')
    I.new_socket('Cutter', in_out='INPUT', socket_type='NodeSocketObject')
    I.new_socket('Cut', in_out='INPUT', socket_type='NodeSocketBool')
    I.new_socket('Material', in_out='INPUT', socket_type='NodeSocketMaterial')
    I.new_socket('Void', in_out='INPUT', socket_type='NodeSocketObject')
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, L = ng.nodes, ng.links
    gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    # u attribute = length along curve
    spar = N.new('GeometryNodeSplineParameter')
    st_u = N.new('GeometryNodeStoreNamedAttribute'); st_u.data_type = 'FLOAT'; st_u.domain = 'POINT'
    st_u.inputs['Name'].default_value = 'road_u'
    L.new(gi.outputs['Geometry'], st_u.inputs['Geometry']); L.new(spar.outputs['Length'], st_u.inputs['Value'])
    sl = N.new('GeometryNodeSplineLength')
    st_l = N.new('GeometryNodeStoreNamedAttribute'); st_l.data_type = 'FLOAT'; st_l.domain = 'POINT'
    st_l.inputs['Name'].default_value = 'road_len'
    L.new(st_u.outputs[0], st_l.inputs['Geometry']); L.new(sl.outputs['Length'], st_l.inputs['Value'])
    trim = N.new('GeometryNodeTrimCurve'); trim.mode = 'FACTOR'
    L.new(st_l.outputs[0], trim.inputs['Curve'])
    L.new(gi.outputs['Start'], trim.inputs[2]); L.new(gi.outputs['Progress'], trim.inputs[3])
    oi = N.new('GeometryNodeObjectInfo'); oi.transform_space = 'ORIGINAL'
    L.new(gi.outputs['Profile'], oi.inputs['Object'])
    pos = N.new('GeometryNodeInputPosition'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(pos.outputs[0], sep.inputs[0])
    st_v = N.new('GeometryNodeStoreNamedAttribute'); st_v.data_type = 'FLOAT'; st_v.domain = 'POINT'
    st_v.inputs['Name'].default_value = 'road_v'
    L.new(oi.outputs['Geometry'], st_v.inputs['Geometry']); L.new(sep.outputs['X'], st_v.inputs['Value'])
    c2m = N.new('GeometryNodeCurveToMesh'); c2m.inputs['Fill Caps'].default_value = True
    L.new(trim.outputs[0], c2m.inputs['Curve']); L.new(st_v.outputs[0], c2m.inputs['Profile Curve'])
    smat = N.new('GeometryNodeSetMaterial'); L.new(c2m.outputs[0], smat.inputs['Geometry']); L.new(gi.outputs['Material'], smat.inputs['Material'])
    # permanent tunnel void (so a cross-section shows the box interior, not solid fill)
    ov = N.new('GeometryNodeObjectInfo'); ov.transform_space = 'RELATIVE'; L.new(gi.outputs['Void'], ov.inputs['Object'])
    sm3 = N.new('GeometryNodeSetMaterial'); L.new(ov.outputs['Geometry'], sm3.inputs['Geometry']); sm3.inputs['Material'].default_value = M_SOIL
    bv = N.new('GeometryNodeMeshBoolean'); bv.operation = 'DIFFERENCE'
    L.new(smat.outputs[0], bv.inputs['Mesh 1']); L.new(sm3.outputs[0], bv.inputs['Mesh 2'])
    smat = bv   # downstream uses smat.outputs[0]
    # boolean cut
    oc = N.new('GeometryNodeObjectInfo'); oc.transform_space = 'RELATIVE'; L.new(gi.outputs['Cutter'], oc.inputs['Object'])
    sm2 = N.new('GeometryNodeSetMaterial'); L.new(oc.outputs['Geometry'], sm2.inputs['Geometry']); sm2.inputs['Material'].default_value = M_SOIL
    bo = N.new('GeometryNodeMeshBoolean'); bo.operation = 'DIFFERENCE'
    L.new(smat.outputs[0], bo.inputs['Mesh 1']); L.new(sm2.outputs[0], bo.inputs['Mesh 2'])
    sw = N.new('GeometryNodeSwitch'); sw.input_type = 'GEOMETRY'
    L.new(gi.outputs['Cut'], sw.inputs['Switch']); L.new(smat.outputs[0], sw.inputs['False']); L.new(bo.outputs['Mesh'], sw.inputs['True'])
    # empty output while (Progress - Start) is ~0 (no degenerate cap slivers)
    sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'
    L.new(gi.outputs['Progress'], sub.inputs[0]); L.new(gi.outputs['Start'], sub.inputs[1])
    gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.002
    L.new(sub.outputs[0], gt.inputs[0])
    sw2 = N.new('GeometryNodeSwitch'); sw2.input_type = 'GEOMETRY'
    L.new(gt.outputs[0], sw2.inputs['Switch']); L.new(sw.outputs[0], sw2.inputs['True'])
    L.new(sw2.outputs[0], go.inputs['Geometry'])
    return ng
GN = build_gn()

# ---------------- road centrelines (catmull-rom sampled to dense polylines)
def catmull(ctrl, step=1.0):
    pts = [Vector(c) for c in ctrl]; P = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        n = max(2, int((p2 - p1).length / step))
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(pts[-1]); return out
def poly_curve(name, pts, coll_=C_ROAD):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (p.x, p.y, p.z, 1)
    o = bpy.data.objects.new(name, cu); coll_.objects.link(o); return o
XB = 28.0
BR_ctrl = [(0, -74), (6, -62), (17, -46), (26, -24), (XB, -6), (XB, 6), (26, 24), (17, 46), (6, 62), (0, 74)]
BL_ctrl = [(-x, y) for x, y in BR_ctrl]
br = catmull(BR_ctrl, 0.5); bl = catmull(BL_ctrl, 0.5)
br1 = [p for p in br if p.y <= -5.0]; brg = [p for p in br if -5.6 <= p.y <= 5.6]; br2 = [p for p in br if p.y >= 5.0]
centre = {
    'TS': [Vector((0, -460)), Vector((0, -74))],
    'BL': bl, 'BR1': br1, 'BRG': brg, 'BR2': br2,
    'TN': [Vector((0, 74)), Vector((0, 460))],
}
# dense resample of straight trunks so trim is smooth
for k in ('TS', 'TN'):
    a_, b_ = centre[k]; n = int((b_ - a_).length / 2)
    centre[k] = [Vector((a_.x, a_.y, 0)).lerp(Vector((b_.x, b_.y, 0)), i / n) for i in range(n + 1)]
def hfac(x, y):
    d = math.hypot(x, y - 4.0); t = max(0.0, min(1.0, (72.0 - d) / 30.0)); return t * t * (3 - 2 * t)
for k in list(centre):
    centre[k] = [Vector((p.x, p.y, H * (hfac(p.x, p.y) - 1.0) + 0.03)) for p in centre[k]]
ROAD = {}
zoff = {'TS': 0.0, 'BL': 0.004, 'BR1': 0.008, 'BRG': 0.008, 'BR2': 0.008, 'TN': 0.0}
for k, pts in centre.items():
    cl = poly_curve('CL_' + k, pts); cl.hide_render = True
    for part, prof, mat in (('EMB', P_EMB, M_EMBANK), ('DECK', P_DECK, M_DECK)):
        o = poly_curve(f'RD_{k}_{part}', pts); o.location.z = zoff[k] + (0.0 if part == 'EMB' else 0.0)
        md = o.modifiers.new('GN', 'NODES'); md.node_group = GN
        gn_set(o, 'Profile', prof); gn_set(o, 'Progress', 1.0); gn_set(o, 'Start', 0.0)
        gn_set(o, 'Material', mat); gn_set(o, 'Cut', False)
        o['mask_lo'] = 26.0 if k in ('BL', 'BR1') else 0.0
        o['mask_hi'] = 26.0 if k in ('BL', 'BR2') else 0.0
        ROAD[(k, part)] = o
# embankment surface material: soil while building; keyed later to grass-green slopes is unnecessary (soil reads as "new road")

# ---------------- cutter for the tunnel cutaway (box x 8..48, y -70..CUT, z -3..12); animate its location.y
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); me = bpy.data.meshes.new('Cutter'); bm.to_mesh(me); bm.free()
cut = bpy.data.objects.new('Cutter', me); C_ROAD.objects.link(cut)
cut.scale = (40, 70, 15); cut.location = (28, -35 - 200, 4.5)   # parked far away (cuts nothing)
cut.hide_render = True; cut.display_type = 'WIRE'
for o in ROAD.values():
    gn_set(o, 'Cutter', cut)

# tunnel void box (outer volume of the culvert) subtracted from the BR road pieces
bm = bmesh.new(); vv = bmesh.ops.create_cube(bm, size=1.0)['verts']; bmesh.ops.scale(bm, vec=(26.0, 3.02, 3.0), verts=vv)
me = bpy.data.meshes.new('TunnelVoid'); bm.to_mesh(me); bm.free()
tv = bpy.data.objects.new('TunnelVoid', me); C_ROAD.objects.link(tv); tv.location = (27.8, 0.0, 1.1)
tv.hide_render = True; tv.display_type = 'WIRE'
for o in ROAD.values():
    if any(k in o.name for k in ('BR1', 'BRG', 'BR2')): gn_set(o, 'Void', tv)

# ---------------- ground
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=600)
me = bpy.data.meshes.new('Ground'); bm.to_mesh(me); bm.free()
g = bpy.data.objects.new('Ground', me); C_SET.objects.link(g); me.materials.append(M_GRASS)

# ---------------- tunnel: precast box sections along X at y=0 under BR (x 13..43), 4 m each
def box_section(name):
    bm = bmesh.new()
    W, Hh, T, Lg = 3.0, 2.6, 0.25, 4.18
    outer = bmesh.ops.create_cube(bm, size=1.0)['verts']
    bmesh.ops.scale(bm, vec=(Lg, W, Hh), verts=outer)
    inner = bmesh.ops.create_cube(bm, size=1.0)['verts']
    bmesh.ops.scale(bm, vec=(Lg + 0.4, W - 2 * T, Hh - 2 * T), verts=inner)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); C_TUN.objects.link(o)
    inn = bpy.data.objects.new(name + '_in', bpy.data.meshes.new(name + '_in'))
    # simple boolean to hollow (applied)
    bm2 = bmesh.new(); vv = bmesh.ops.create_cube(bm2, size=1.0)['verts']; bmesh.ops.scale(bm2, vec=(Lg + 0.4, W - 2 * T, Hh - 2 * T), verts=vv); bm2.to_mesh(inn.data); bm2.free()
    # rebuild outer only then subtract
    bm3 = bmesh.new(); vv = bmesh.ops.create_cube(bm3, size=1.0)['verts']; bmesh.ops.scale(bm3, vec=(Lg, W, Hh), verts=vv); bm3.to_mesh(o.data); bm3.free()
    C_TUN.objects.link(inn)
    md = o.modifiers.new('hollow', 'BOOLEAN'); md.object = inn; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.modifier_apply(modifier='hollow'); bpy.data.objects.remove(inn)
    bv = o.modifiers.new('bevel', 'BEVEL'); bv.width = 0.03; bv.segments = 2; bv.limit_method = 'ANGLE'
    o.data.materials.clear(); o.data.materials.append(M_CONC)
    for f in o.data.polygons: f.use_smooth = False; f.material_index = 0
    # lifting lug on top
    return o
TUN_X = [17.3 + 4.2 * i for i in range(6)]   # tunnel x 15.2..40.4 (embankment toe to toe)
for i, x in enumerate(TUN_X):
    o = box_section(f'TUN_{i}'); o.location = (x, 0.0, 1.3)   # bottom on z=0 (inner floor z=0.25)
    cm = o.modifiers.new('cut', 'BOOLEAN'); cm.object = cut; cm.operation = 'DIFFERENCE'; cm.solver = 'EXACT'
# tunnel floor fill to make the inner floor flush with the approach paths (z=0.25): small ramps at both mouths
for nm, x0, x1 in (('TUN_ramp_in', 12.2, 15.2), ('TUN_ramp_out', 40.4, 43.4)):
    bm = bmesh.new()
    lo_ = 0.0; hi_ = 0.25
    if nm.endswith('in'): pts = [(x0, lo_), (x1, hi_)]
    else: pts = [(x0, hi_), (x1, lo_)]
    vs = [bm.verts.new((pts[0][0], -1.25, 0.0)), bm.verts.new((pts[1][0], -1.25, 0.0)),
          bm.verts.new((pts[1][0], 1.25, 0.0)), bm.verts.new((pts[0][0], -1.25 + 2.5, 0.0))]
    top = [bm.verts.new((pts[0][0], -1.25, pts[0][1] + 0.002)), bm.verts.new((pts[1][0], -1.25, pts[1][1] + 0.002)),
           bm.verts.new((pts[1][0], 1.25, pts[1][1] + 0.002)), bm.verts.new((pts[0][0], 1.25, pts[0][1] + 0.002))]
    bm.faces.new(top)
    me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(nm, me); C_TUN.objects.link(o)
    me.materials.append(M_CONC)
def headwall(name, x, face):
    bm = bmesh.new()
    def box(cx, cy, cz, sx, sy, sz):
        vv = bmesh.ops.create_cube(bm, size=1.0)['verts']; bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=vv); bmesh.ops.translate(bm, vec=(cx, cy, cz), verts=vv)
    T = 0.35
    box(x, -2.55, 1.6, T, 2.1, 3.2); box(x, 2.55, 1.6, T, 2.1, 3.2)       # side piers
    box(x, 0.0, 2.95, T, 3.0, 0.7)                                         # lintel above the opening
    box(x + face * 0.05, 0.0, 3.36, T + 0.2, 7.4, 0.16)                    # coping
    for sgn in (-1, 1):                                                    # wing walls splayed outward
        vv = bmesh.ops.create_cube(bm, size=1.0)['verts']; bmesh.ops.scale(bm, vec=(2.6, 0.3, 2.2), verts=vv)
        bmesh.ops.rotate(bm, verts=vv, cent=(0, 0, 0), matrix=__import__('mathutils').Matrix.Rotation(sgn * face * math.radians(-30), 3, 'Z'))
        bmesh.ops.translate(bm, vec=(x + face * 1.1, sgn * 4.35, 1.1), verts=vv)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); C_TUN.objects.link(o); me.materials.append(M_CONC)
    bv = o.modifiers.new('bevel', 'BEVEL'); bv.width = 0.03; bv.segments = 2
    return o
HW_IN = headwall('TUN_head_in', 15.2 - 0.18, -1); HW_OUT = headwall('TUN_head_out', 40.4 + 0.18, 1)
for hw in (HW_IN, HW_OUT):
    cm = hw.modifiers.new('cut', 'BOOLEAN'); cm.object = cut; cm.operation = 'DIFFERENCE'; cm.solver = 'EXACT'
# tunnel lights (warm strips on the ceiling) so the walk inside reads
for i, x in enumerate(TUN_X):
    bpy.ops.object.light_add(type='AREA', location=(x, 0.0, 2.3)); l = bpy.context.object; l.name = f'TUN_light_{i}'
    l.data.size = 0.6; l.data.energy = 60; l.data.color = srgb('FFE7C4'); link(l, C_TUN)
    # visible warm strip lamp on the ceiling (emissive fitting)
    bm = bmesh.new(); vv = bmesh.ops.create_cube(bm, size=1.0)['verts']; bmesh.ops.scale(bm, vec=(1.6, 0.12, 0.05), verts=vv)
    me = bpy.data.meshes.new(f'TUN_lamp_{i}'); bm.to_mesh(me); bm.free(); lo = bpy.data.objects.new(f'TUN_lamp_{i}', me); C_TUN.objects.link(lo)
    lo.location = (x, 0.0, 2.32); me.materials.append(flat('MAT_tunnel_lamp', 'FFE2B0', 0.4, emit=6.0))
# trench (shallow pad of gravel under the sections, visible while the crane lowers them)
bm = bmesh.new(); vv = bmesh.ops.create_cube(bm, size=1.0)['verts']; bmesh.ops.scale(bm, vec=(27, 5.0, 0.3), verts=vv)
me = bpy.data.meshes.new('TRENCH_bed'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('TRENCH_bed', me); C_TUN.objects.link(o)
o.location = (27.8, 0, -0.13); me.materials.append(M_GRAVEL)

# ---------------- yard path from the tunnel mouth to the house (gravel)
bm = bmesh.new(); vv = bmesh.ops.create_cube(bm, size=1.0)['verts']; bmesh.ops.scale(bm, vec=(6.0, 1.4, 0.04), verts=vv)
me = bpy.data.meshes.new('YARD_path'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('YARD_path', me); C_SET.objects.link(o)
o.location = (9.2, 0, 0.0); me.materials.append(M_GRAVEL)

# ---------------- world: client gradient, day/night mix keyed by world["night"] via a Value node
w = bpy.data.worlds.new('Sky'); sc.world = w; w.use_nodes = True; nt = w.node_tree; Nw = nt.nodes; Lw = nt.links
bg = Nw['Background']
tcw = Nw.new('ShaderNodeTexCoord'); sepw = Nw.new('ShaderNodeSeparateXYZ'); Lw.new(tcw.outputs['Generated'], sepw.inputs[0])
# elevation gradient (HQ_V2_BRIEF, confirmed Dec 17): #5CCFF5 at the horizon -> #0E8FCF at ~37 deg up and above
mr = Nw.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.32
Lw.new(sepw.outputs['Z'], mr.inputs['Value'])
# camera rays: also ramp with the frame height (horizon-ish 0.5 -> top 1.0) so the top of every frame reaches #0E8FCF
sepwin = Nw.new('ShaderNodeSeparateXYZ'); Lw.new(tcw.outputs['Window'], sepwin.inputs[0])
mrw = Nw.new('ShaderNodeMapRange'); mrw.inputs['From Min'].default_value = 0.45; mrw.inputs['From Max'].default_value = 1.0
Lw.new(sepwin.outputs['Y'], mrw.inputs['Value'])
mxv = Nw.new('ShaderNodeMath'); mxv.operation = 'MAXIMUM'
Lw.new(mr.outputs[0], mxv.inputs[0]); Lw.new(mrw.outputs[0], mxv.inputs[1])
class _Out: pass
mr_out = mxv.outputs[0]
SKY_TOP, SKY_BOT = '0E8FCF', '5CCFF5'   # top (zenith side), bottom (horizon)
def ramp(top, bot):
    r = Nw.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].position = 0.0; e[0].color = (*srgb(bot), 1); e[1].position = 1.0; e[1].color = (*srgb(top), 1)
    Lw.new(mr_out, r.inputs[0]); return r
day = ramp(SKY_TOP, SKY_BOT)
night = ramp('0B4F86', '2E86BF')     # darker blue version of the same gradient
nv = Nw.new('ShaderNodeValue'); nv.name = 'NIGHT'; nv.outputs[0].default_value = 0.0
mxw = Nw.new('ShaderNodeMix'); mxw.data_type = 'RGBA'
Lw.new(nv.outputs[0], mxw.inputs[0]); Lw.new(day.outputs[0], mxw.inputs[6]); Lw.new(night.outputs[0], mxw.inputs[7])
Lw.new(mxw.outputs[2], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.0
# camera sees the gradient; lighting uses a soft constant blue-white fill (light path trick)
lp = Nw.new('ShaderNodeLightPath'); fill = Nw.new('ShaderNodeBackground'); fill.inputs['Color'].default_value = (*srgb('BFE6FF'), 1)
fill.inputs['Strength'].default_value = 0.65
mixsh = Nw.new('ShaderNodeMixShader'); Lw.new(lp.outputs['Is Camera Ray'], mixsh.inputs[0])
Lw.new(fill.outputs[0], mixsh.inputs[1]); Lw.new(bg.outputs[0], mixsh.inputs[2])
Lw.new(mixsh.outputs[0], Nw['World Output'].inputs['Surface'])
w['fill_node'] = fill.name

bpy.ops.object.light_add(type='SUN'); sun = bpy.context.object; sun.name = 'Sun'
sun.data.energy = 4.0; sun.data.color = srgb('FFF1DC'); sun.data.angle = math.radians(2.0)
sun.rotation_euler = (math.radians(40), 0, math.radians(-35)); link(sun, C_SET)

# render defaults (final package; preview script overrides)
cy = sc.cycles; cy.samples = 64; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.04
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.transparent_max_bounces = 12
cy.caustics_reflective = False; cy.caustics_refractive = False
sc.render.use_persistent_data = True; sc.render.use_stamp = False
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SET_OK', OUT)
