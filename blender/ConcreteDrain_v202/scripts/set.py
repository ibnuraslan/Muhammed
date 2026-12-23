"""ConcreteDrain v201 stage 1: the sets.  blender -b --factory-startup --python set.py -- ASSETS_DIR OUT.blend
STREET: a Florida suburban street (asphalt, gutter pan, curb with an open curb-inlet drain, grass strip, sidewalk, lawns,
ranch houses, palms, shrubs), the hero yard with the cement bags and tools, the inlet box + the pipe behind the throat.
SECTION (x = +300): a clean soil cross-section of the neighbourhood drainage (4 houses on top, inlets, risers, trunk pipe,
outfall headwall, retention pond with reeds).  Everything textured (Poly Haven CC0) or Sketchfab CC-BY models."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clib import *

A = sys.argv[sys.argv.index('--') + 1:]
AS, OUT = os.path.abspath(A[0]), os.path.abspath(A[1])
PH = os.path.join(AS, 'ph'); GLB = os.path.join(AS, 'glb')
rnd = random.Random(22)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
FEND = 2455
sc.render.engine = 'CYCLES'; sc.frame_start = 1; sc.frame_end = FEND; sc.render.fps = 60
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass
C_ST = coll('STREET'); C_YARD = coll('YARD'); C_PIPE = coll('PIPE'); C_SEC = coll('SECTION'); C_LIB = coll('LIB')
V = Vector

# ------------------------------------------------------------------ materials
M_ASPH = pbr('Asphalt', f'{PH}/asphalt_02', scale=0.22, coord='Object', bright=0.95)
M_CURB = pbr('CurbConcrete', f'{PH}/brushed_concrete', scale=1.2, coord='Object', bright=1.05)
M_WALK = pbr('Sidewalk', f'{PH}/concrete_pavement', scale=0.6, coord='Object', bright=1.0)
M_DRIVE = pbr('Driveway', f'{PH}/grooved_concrete_driveway', scale=0.4, coord='Object')
M_GRASS = pbr('LawnGround', f'{PH}/leafy_grass', scale=0.5, coord='Object', tint='#6FC23E', tint_fac=1.0, bright=1.35)
M_INBOX = pbr('InletConcrete', f'{PH}/concrete_wall_008', scale=1.0, coord='Object', bright=0.9)
M_SOIL = pbr('Soil', f'{PH}/brown_mud', scale=0.35, coord='Object', bright=1.9, tint='#C98A55', tint_fac=0.35)
M_BRICK = pbr('Brick', f'{PH}/red_brick_03', scale=0.8, coord='Object')

# ------------------------------------------------------------------ mesh helpers
def box(name, mn, mx, mat, coll_, bev=0.01):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = V([mn[i] + (v.co[i] + 0.5) * (mx[i] - mn[i]) for i in range(3)])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); coll_.objects.link(o)
    if bev: bevel_all(o, bev, 2)
    return o

def grid(name, x0, x1, y0, y1, nx, ny, zf, mat, coll_):
    bm = bmesh.new(); vs = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx; y = y0 + (y1 - y0) * j / ny
            row.append(bm.verts.new((x, y, zf(x, y))))
        vs.append(row)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); coll_.objects.link(o); return o

def glb_obj(name, path, coll_, size=None, axis='max', loc=(0, 0, 0), rz=0.0, keep=None, drop=None):
    root, ms = import_glb(path, coll_, name, size, axis)
    for o in ms:
        if (keep and not any(k in o.name for k in keep)) or (drop and any(k in o.name for k in drop)):
            bpy.data.objects.remove(o, do_unlink=True)
    root.location = V(root.location) + V(loc); root.rotation_euler = (0, 0, rz)
    return root

def lib_objs(blend):
    with bpy.data.libraries.load(blend, link=False) as (df, dt):
        dt.objects = list(df.objects)
    out = [o for o in dt.objects if o]
    for o in out: C_LIB.objects.link(o)
    return out

def mk_coll(name, objs):
    import re
    c = bpy.data.collections.new(name); C_LIB.children.link(c)
    def bad(o): return ('geometry_nodes' in o.name or 'geonodes' in o.name or o.name.endswith('_geo')
                        or (re.search(r'LOD[1-9]', o.name) is not None) or o.type != 'MESH')
    for o in objs:
        if bad(o): continue
        if o.parent is not None and o.parent.type == 'MESH': continue
        for u in list(o.users_collection): u.objects.unlink(o)
        c.objects.link(o); o.location = (0, 0, 0)
    for o in objs:
        if o.type == 'MESH' and o.parent is not None and o.parent.type == 'MESH':
            for u in list(o.users_collection): u.objects.unlink(o)
            c.objects.link(o)
    return c

def place_blend(blend, loc, rz, s=1.0, name=None, coll_=None):
    objs = lib_objs(blend)
    root = bpy.data.objects.new(name or os.path.basename(blend)[:-9], None); (coll_ or C_YARD).objects.link(root)
    for o in objs:
        for u in list(o.users_collection): u.objects.unlink(o)
        (coll_ or C_YARD).objects.link(o)
        if o.parent is None: o.parent = root
    root.location = loc; root.rotation_euler = (0, 0, rz); root.scale = (s, s, s)
    return root

def inst(c, name, loc, rz=0.0, s=1.0, coll_=None):
    e = bpy.data.objects.new(name, None); e.instance_type = 'COLLECTION'; e.instance_collection = c
    e.location = loc; e.rotation_euler = (0, 0, rz); e.scale = (s, s, s); (coll_ or C_ST).objects.link(e); return e

def rset(node, name, val):
    for sk in node.inputs:
        if sk.name == name:
            try: sk.default_value = val; return
            except Exception: continue
    raise KeyError(name)
def rout(node, dtype):
    for sk in node.outputs:
        if sk.name == 'Value' and sk.type == dtype: return sk
    raise KeyError(dtype)

def scatter(name, obj_src, colls_w, density, seed, scale=(0.8, 1.3), coll_=None, dist_min=0.04, hole=None):
    """GN scatter on a copy of obj_src's surface (upward faces only)."""
    me = obj_src.data.copy(); p = bpy.data.objects.new(name, me); (coll_ or C_ST).objects.link(p)
    p.matrix_world = obj_src.matrix_world.copy(); p.data.materials.clear(); p.data.materials.append(M_GRASS)
    md = p.modifiers.new('GN', 'NODES'); ng = bpy.data.node_groups.new(name + '_GN', 'GeometryNodeTree'); md.node_group = ng
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; L = ng.links; gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    joins = N.new('GeometryNodeJoinGeometry')
    for k, (cc, dens) in enumerate(colls_w):
        dp = N.new('GeometryNodeDistributePointsOnFaces'); dp.distribute_method = 'POISSON'
        dp.inputs['Distance Min'].default_value = dist_min; dp.inputs['Density Max'].default_value = density * dens
        dp.inputs['Seed'].default_value = seed + k
        L.new(gi.outputs[0], dp.inputs['Mesh'])
        pts_out = dp.outputs['Points']
        if hole:
            ps = N.new('GeometryNodeInputPosition'); dv = N.new('ShaderNodeVectorMath'); dv.operation = 'DISTANCE'
            L.new(ps.outputs[0], dv.inputs[0]); dv.inputs[1].default_value = (hole[0], hole[1], ZL)
            cm = N.new('FunctionNodeCompare'); cm.data_type = 'FLOAT'; cm.operation = 'LESS_THAN'
            L.new(dv.outputs['Value'], cm.inputs[0]); cm.inputs[1].default_value = hole[2]
            dg = N.new('GeometryNodeDeleteGeometry'); dg.domain = 'POINT'; L.new(dp.outputs['Points'], dg.inputs['Geometry']); L.new(cm.outputs[0], dg.inputs['Selection'])
            pts_out = dg.outputs[0]
        ci = N.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = cc
        ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
        io = N.new('GeometryNodeInstanceOnPoints'); io.inputs['Pick Instance'].default_value = True
        L.new(pts_out, io.inputs['Points']); L.new(ci.outputs[0], io.inputs['Instance'])
        rv = N.new('FunctionNodeRandomValue'); rv.data_type = 'FLOAT_VECTOR'
        rset(rv, 'Min', (0, 0, 0)); rset(rv, 'Max', (0, 0, 6.283)); rv.inputs['Seed'].default_value = seed + 10 + k
        L.new(rout(rv, 'VECTOR'), io.inputs['Rotation'])
        rs = N.new('FunctionNodeRandomValue'); rs.data_type = 'FLOAT'; rset(rs, 'Min', scale[0]); rset(rs, 'Max', scale[1])
        rs.inputs['Seed'].default_value = seed + 20 + k
        L.new(rout(rs, 'VALUE'), io.inputs['Scale'])
        ri = N.new('FunctionNodeRandomValue'); ri.data_type = 'INT'; rset(ri, 'Min', 0); rset(ri, 'Max', 200)
        ri.inputs['Seed'].default_value = seed + 30 + k
        L.new(rout(ri, 'INT'), io.inputs['Instance Index'])
        L.new(io.outputs[0], joins.inputs[0])
    L.new(joins.outputs[0], go.inputs[0])
    return p

# ------------------------------------------------------------------ STREET levels (z): asphalt 0, curb top 0.15, lawn 0.17
# street along X; curb face at y = 0 (street side y < 0); far curb at y = -9.4 (mirror)
ZC, ZL = 0.15, 0.17
INX0, INX1 = -0.65, 0.65          # curb-inlet throat (x)
def gutter_z(x, y):
    """gutter pan y in [-0.5, 0]: falls 2 cm toward the curb; dished 6 cm in front of the inlet"""
    z = -0.02 * (1 + y / 0.5)
    d = max(0.0, 1.0 - max(0.0, abs(x) - 0.55) / 0.9) * max(0.0, 1.0 + y / 0.7)
    return z - 0.06 * d * d
for side in (1, -1):
    yo = 0.0 if side == 1 else -9.4
    sg = side
    # asphalt (crowned 6 cm)
    if side == 1:
        grid('Asphalt', -70, 70, -8.9, -0.5, 70, 8, lambda x, y: 0.06 * math.cos((y + 4.7) / 4.2 * math.pi / 2) ** 2 - 0.0, M_ASPH, C_ST)
    # gutter pan
    if side == 1:
        grid('GutterN', -70, 70, -0.5, 0.0, 280, 6, gutter_z, M_CURB, C_ST)
    else:
        grid('GutterS', -70, 70, -9.4, -8.9, 140, 2, lambda x, y: -0.02 * (1 - (y + 8.9) / 0.5) * 0 - 0.02 * ((-8.9 - y) / 0.5), M_CURB, C_ST)
# curbs (north side has the inlet gap), bevelled boxes
box('CurbN_W', (-70, 0.0, -0.05), (INX0, 0.16, ZC), M_CURB, C_ST, 0.02)
box('CurbN_E', (INX1, 0.0, -0.05), (70, 0.16, ZC), M_CURB, C_ST, 0.02)
box('CurbS', (-70, -9.56, -0.05), (70, -9.4, ZC), M_CURB, C_ST, 0.02)
# the inlet: lid slab over the throat + box walls behind it (interior x [-0.65,0.65], y [0.06,1.0], z [-1.35, 0.08])
# open-top inlet box behind the curb (its grate is lifted off in the film): a beam over the throat + a rim frame
box('ThroatBeam', (INX0 - 0.12, -0.01, 0.10), (INX1 + 0.12, 0.16, ZC + 0.005), M_CURB, C_ST, 0.012)
box('RimBack', (INX0 - 0.12, 1.0, 0.05), (INX1 + 0.12, 1.12, ZL + 0.01), M_CURB, C_ST, 0.012)
box('RimW', (INX0 - 0.12, 0.16, 0.05), (INX0, 1.0, ZL + 0.01), M_CURB, C_ST, 0.012)
box('RimE', (INX1, 0.16, 0.05), (INX1 + 0.12, 1.0, ZL + 0.01), M_CURB, C_ST, 0.012)
box('InletWallW', (INX0 - 0.12, 0.0, -1.45), (INX0, 1.08, 0.085), M_INBOX, C_PIPE, 0.0)
box('InletWallE', (INX1, 0.0, -1.45), (INX1 + 0.12, 1.08, 0.085), M_INBOX, C_PIPE, 0.0)
box('InletFloor', (INX0 - 0.12, 0.0, -1.55), (INX1 + 0.12, 1.08, -1.35), M_INBOX, C_PIPE, 0.0)
box('InletFront', (INX0, 0.0, -1.45), (INX1, 0.12, -0.05), M_INBOX, C_PIPE, 0.0)     # below the throat lip
# back wall with the pipe mouth (pipe r 0.30 at z -1.0 going +Y)
PIPE_R, PIPE_Z = 0.30, -1.0
bw = box('InletBack', (INX0, 1.0, -1.45), (INX1, 1.12, 0.085), M_INBOX, C_PIPE, 0.0)
cyl = bpy.data.meshes.new('cut'); bmc = bmesh.new()
bmesh.ops.create_cone(bmc, cap_ends=True, segments=32, radius1=PIPE_R, radius2=PIPE_R, depth=0.5)
bmc.to_mesh(cyl); bmc.free(); cut = bpy.data.objects.new('PipeCutter', cyl); C_LIB.objects.link(cut)
cut.location = (0, 1.06, PIPE_Z); cut.rotation_euler = (math.radians(90), 0, 0)
bo = bw.modifiers.new('Hole', 'BOOLEAN'); bo.object = cut; bo.operation = 'DIFFERENCE'; bo.solver = 'EXACT'
# the pipe: an inside-facing tube, 9 m along +Y
def tube(name, r, length, mat, coll_, segs=40, rings=36, inward=True):
    bm = bmesh.new(); rows = []
    for j in range(rings + 1):
        y = length * j / rings
        rows.append([bm.verts.new((r * math.cos(2 * math.pi * i / segs), y, r * math.sin(2 * math.pi * i / segs))) for i in range(segs)])
    for j in range(rings):
        for i in range(segs):
            a, b = rows[j][i], rows[j][(i + 1) % segs]; c, d = rows[j + 1][(i + 1) % segs], rows[j + 1][i]
            bm.faces.new((a, d, c, b) if inward else (a, b, c, d))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); coll_.objects.link(o); return o
M_PIPEIN = pbr('PipeInside', f'{PH}/brushed_concrete', scale=1.5, coord='Object', bright=1.25, tint='#C8CDD0', tint_fac=0.5)
PIPE = tube('Pipe', PIPE_R, 9.0, M_PIPEIN, C_PIPE); PIPE.location = (0, 1.08, PIPE_Z)
# light inside: a daylight shaft through the throat (area light just inside, aimed down/back) + warm bulbs along the pipe
shaft = bpy.data.objects.new('InletShaft', bpy.data.lights.new('InletShaft', 'AREA')); C_PIPE.objects.link(shaft)
shaft.data.shape = 'RECTANGLE'; shaft.data.size = 1.1; shaft.data.size_y = 0.1; shaft.data.energy = 2.5; shaft.data.color = srgb('#E8F6FF')
shaft.visible_camera = False; shaft.visible_glossy = False; shaft.location = (0, 0.1, 0.02); shaft.rotation_euler = (V((0, 0.9, -1.2)) - V((0, 0.1, 0.02))).to_track_quat('-Z', 'Y').to_euler()
for k in range(4):
    pl = bpy.data.objects.new('PipeLamp_%d' % k, bpy.data.lights.new('PipeLamp_%d' % k, 'POINT')); C_PIPE.objects.link(pl)
    pl.visible_camera = False; pl.data.energy = 12.0; pl.data.color = srgb('#FFE8CC'); pl.data.shadow_soft_size = 0.05
    pl.location = (0, 5.7 + k * 1.1, PIPE_Z + 0.15)
# grass strip + sidewalk + lawns (north side)
grid('GrassStripNW', -70, INX0 - 0.12, 0.16, 1.25, 140, 3, lambda x, y: ZL - 0.01, M_GRASS, C_ST)
grid('GrassStripNE1', INX1 + 0.12, 1.05, 0.16, 1.25, 2, 3, lambda x, y: ZL - 0.01, M_GRASS, C_ST)
grid('GrassStripNE2', 2.25, 70, 0.16, 1.25, 136, 3, lambda x, y: ZL - 0.01, M_GRASS, C_ST)
# sinkhole patch (x 1.05..2.25): a displaced funnel, soil inside r < 0.30, grass outside (blend by object radius)
SINKC = V((1.65, 0.70))
def sink_z(x, y):
    r = math.hypot(x - SINKC.x, y - SINKC.y)
    t = max(0.0, min(1.0, (0.36 - r) / 0.24))
    return ZL - 0.01 - 0.42 * (t * t * (3 - 2 * t)) - 0.02 * max(0.0, min(1.0, (0.45 - r) / 0.09))
M_SINK = bpy.data.materials.new('SinkBlend'); M_SINK.use_nodes = True
_N = M_SINK.node_tree.nodes; _L = M_SINK.node_tree.links
_ms = _N.new('ShaderNodeMixShader'); _out = _N['Material Output']
_g = _N.new('ShaderNodeGroup') if False else None
_tc = _N.new('ShaderNodeTexCoord'); _sep = _N.new('ShaderNodeSeparateXYZ'); _L.new(_tc.outputs['Object'], _sep.inputs[0])
_v = _N.new('ShaderNodeCombineXYZ'); _L.new(_sep.outputs['X'], _v.inputs['X']); _L.new(_sep.outputs['Y'], _v.inputs['Y'])
_ln = _N.new('ShaderNodeVectorMath'); _ln.operation = 'LENGTH'; _L.new(_v.outputs[0], _ln.inputs[0])
_nz = _N.new('ShaderNodeTexNoise'); _nz.inputs['Scale'].default_value = 18.0; _L.new(_tc.outputs['Object'], _nz.inputs['Vector'])
_ad = _N.new('ShaderNodeMath'); _ad.operation = 'MULTIPLY_ADD'; _L.new(_nz.outputs['Fac'], _ad.inputs[0]); _ad.inputs[1].default_value = 0.08; _L.new(_ln.outputs['Value'], _ad.inputs[2])
_mr = _N.new('ShaderNodeMapRange'); _L.new(_ad.outputs[0], _mr.inputs['Value']); _mr.inputs['From Min'].default_value = 0.30; _mr.inputs['From Max'].default_value = 0.37
_sh_g = _N.new('ShaderNodeBsdfPrincipled'); _sh_s = _N.new('ShaderNodeBsdfPrincipled')
_sh_s.inputs['Base Color'].default_value = (*srgb('#6B4A30'), 1); _sh_s.inputs['Roughness'].default_value = 0.85
_sh_g.inputs['Roughness'].default_value = 0.8
_gi = _N.new('ShaderNodeTexImage'); _gi.image = bpy.data.images[os.path.basename(M_GRASS.node_tree.nodes[M_GRASS['diff_node']].image.filepath)] if False else M_GRASS.node_tree.nodes[M_GRASS['diff_node']].image
_gm = _N.new('ShaderNodeMapping'); _gm.inputs['Scale'].default_value = (0.5, 0.5, 0.5); _L.new(_tc.outputs['Object'], _gm.inputs['Vector']); _L.new(_gm.outputs[0], _gi.inputs['Vector'])
_gt = _N.new('ShaderNodeMix'); _gt.data_type = 'RGBA'; _gt.blend_type = 'MULTIPLY'; _gt.inputs['Factor'].default_value = 1.0
_L.new(_gi.outputs['Color'], _gt.inputs[6]); _gt.inputs[7].default_value = (*srgb('#6FC23E'), 1)
_gh = _N.new('ShaderNodeHueSaturation'); _gh.inputs['Value'].default_value = 1.35; _L.new(_gt.outputs[2], _gh.inputs['Color']); _L.new(_gh.outputs[0], _sh_g.inputs['Base Color'])
_sb = _N.new('ShaderNodeBump'); _sb.inputs['Strength'].default_value = 0.6; _L.new(_nz.outputs['Fac'], _sb.inputs['Height']); _L.new(_sb.outputs[0], _sh_s.inputs['Normal'])
_L.new(_mr.outputs['Result'], _ms.inputs['Fac']); _L.new(_sh_s.outputs[0], _ms.inputs[1]); _L.new(_sh_g.outputs[0], _ms.inputs[2])
for _n in list(_N):
    if _n.type == 'BSDF_PRINCIPLED' and _n not in (_sh_g, _sh_s): _N.remove(_n)
_L.new(_ms.outputs[0], _out.inputs['Surface'])
SINKP = grid('SinkPatch', 1.05, 2.25, 0.16, 1.25, 48, 44, sink_z, M_SINK, C_YARD)
SINKP.location = (0, 0, 0)
# object coords of the patch must be centred on the hole: shift mesh so origin = hole centre
for v_ in SINKP.data.vertices: v_.co.x -= SINKC.x; v_.co.y -= SINKC.y
SINKP.location = (SINKC.x, SINKC.y, 0)
grid('GrassStripNB', INX0 - 0.12, INX1 + 0.12, 1.12, 1.25, 4, 1, lambda x, y: ZL - 0.01, M_GRASS, C_ST)
for i in range(-46, 47):
    x0 = i * 1.5
    box('Walk_%03d' % (i + 46), (x0 + 0.006, 1.25, 0.05), (x0 + 1.494, 2.65, ZL + 0.012), M_WALK, C_ST, 0.008)
LAWN = grid('LawnN', -70, 70, 2.65, 30, 70, 14, lambda x, y: ZL - 0.005, M_GRASS, C_ST)
# south side (across the street)
grid('GrassStripS', -70, 70, -10.6, -9.56, 140, 2, lambda x, y: ZL - 0.01, M_GRASS, C_ST)
for i in range(-46, 47):
    x0 = i * 1.5
    box('WalkS_%03d' % (i + 46), (x0 + 0.006, -12.0, 0.05), (x0 + 1.494, -10.6, ZL + 0.012), M_WALK, C_ST, 0.008)
grid('LawnS', -70, 70, -35, -12.0, 70, 10, lambda x, y: ZL - 0.005, M_GRASS, C_ST)
# hero driveway (x 5.5..9.0) from the curb to the garage
box('DrivewayN', (5.4, 0.16, 0.05), (9.2, 6.6, ZL + 0.015), M_DRIVE, C_ST, 0.01)
# erosion scar + sinkhole near the inlet on the grass strip (sinkhole at x 1.6, y 0.72)
SINK = V((1.65, 0.72, ZL))

# ------------------------------------------------------------------ houses (Sketchfab CC-BY)
def house(name, path, loc, rz, size=None, keep_big=True):
    r = glb_obj(name, os.path.join(GLB, path), C_ST, size, 'max', loc=loc, rz=rz)
    return r
# hero ranch house: keep only the building mesh (drop its own lawn tiles), front to -Y
H1 = glb_obj('HeroHouse', os.path.join(GLB, 'house1.glb'), C_ST, None, drop=['Object_6', 'Object_7'])
H1.location = (0.8, 11.8, ZL - 0.02); H1.rotation_euler = (0, 0, math.pi)
for k, (p, x, y, rz) in enumerate((('house4.glb', -19.0, 13.5, math.pi), ('house4.glb', 20.5, 13.5, math.pi), ('house4.glb', -38.0, 13.5, math.pi),
                                   ('house4.glb', 39.0, 13.5, math.pi), ('house1.glb', -12.0, -24.0, 0.0), ('house4.glb', 8.0, -23.5, 0.0),
                                   ('house1.glb', 28.0, -24.0, 0.0), ('house4.glb', -30.0, -23.5, 0.0))):
    if p == 'house1.glb':
        r = glb_obj('House_%d' % k, os.path.join(GLB, p), C_ST, None, drop=['Object_6', 'Object_7'])
    else:
        r = glb_obj('House_%d' % k, os.path.join(GLB, p), C_ST, 11.0, 'max')
    if k == 1:   # MAIN's house next door: rotate about its own centre (a pivot), so it really stands at (x, y) facing the street
        pv = bpy.data.objects.new('House_1_Pivot', None); C_ST.objects.link(pv); pv.location = (x, y, ZL - 0.02); pv.rotation_euler = (0, 0, rz)
        r.parent = pv
    else:
        r.location = V(r.location) + V((x, y, ZL - 0.02)); r.rotation_euler = (0, 0, rz)

# ------------------------------------------------------------------ vegetation (Poly Haven CC0 + Sketchfab palms)
grass_objs = lib_objs(f'{PH}/grass_medium_01/grass_medium_01_1k.blend') + lib_objs(f'{PH}/grass_bermuda_01/grass_bermuda_01_1k.blend')
flower_objs = lib_objs(f'{PH}/dandelion_01/dandelion_01_1k.blend') + lib_objs(f'{PH}/weed_plant_02/weed_plant_02_1k.blend')
cg = mk_coll('GrassLib', grass_objs); cf = mk_coll('FlowerLib', flower_objs)
for c_ in (cg, cf):
    for o in c_.objects: o.hide_render = False
# dense real grass on the hero grass strip + the hero lawn front; lighter elsewhere
hero_strip = grid('HeroStripScatterSrc', 2.25, 9.0, 0.17, 1.24, 28, 4, lambda x, y: ZL - 0.01, M_GRASS, C_LIB)
hero_lawn = grid('HeroLawnScatterSrc', -8.0, 12.0, 2.66, 8.5, 40, 12, lambda x, y: ZL - 0.005, M_GRASS, C_LIB)
hero_strip2 = grid('HeroStripScatterSrc2', -6.0, -0.8, 0.17, 1.24, 22, 4, lambda x, y: ZL - 0.01, M_GRASS, C_LIB)
scatter('GrassHeroStrip2', hero_strip2, [(cg, 1.0), (cf, 0.03)], 900.0, 4, (0.3, 0.5), dist_min=0.018)
scatter('GrassSink', SINKP, [(cg, 1.0)], 900.0, 31, (0.3, 0.5), C_YARD, 0.018, hole=(0.0, 0.0, 0.40))
bpy.data.objects['GrassSink'].matrix_world = SINKP.matrix_world.copy()
scatter('GrassHeroStrip', hero_strip, [(cg, 1.0), (cf, 0.03)], 900.0, 3, (0.3, 0.5), dist_min=0.018, hole=(1.65, 0.70, 0.42))
scatter('GrassHeroLawn', hero_lawn, [(cg, 1.0), (cf, 0.03)], 380.0, 5, (0.35, 0.6), dist_min=0.025)
mid_src = grid('MidLawnScatterSrc', -30, 30, 2.66, 12.0, 30, 6, lambda x, y: ZL - 0.004, M_GRASS, C_LIB)
scatter('GrassMid', mid_src, [(cg, 1.0)], 60.0, 9, (0.45, 0.75), dist_min=0.05)
# shrubs along house fronts, palms on lawns
shrubs = [mk_coll('Shrub%d' % i, lib_objs(f'{PH}/shrub_0{i}/shrub_0{i}_1k.blend')) for i in (1, 2, 3, 4)]
for c_ in shrubs:
    for o in c_.objects: o.hide_render = False
for hx, hy in ((0.8, 7.2), (-19.0, 8.0), (20.5, 8.0), (-38, 8.0), (39, 8.0)):
    for k in range(7):
        inst(shrubs[k % 4], 'Shrub_%d_%d' % (int(hx), k), (hx - 6.0 + k * 1.6 + rnd.uniform(-0.3, 0.3), hy + rnd.uniform(-0.3, 0.3), ZL), rnd.uniform(0, 6.28), rnd.uniform(0.8, 1.2))
for hx, hy in ((-12.0, -18.0), (8.0, -18.0), (28.0, -18.0), (-30, -18)):
    for k in range(6):
        inst(shrubs[(k + 1) % 4], 'ShrubS_%d_%d' % (int(hx), k), (hx - 5.0 + k * 1.7, hy, ZL), rnd.uniform(0, 6.28), rnd.uniform(0.8, 1.2))
palm1 = glb_obj('PalmA', os.path.join(GLB, 'palm.glb'), C_LIB, 7.5, 'z')
palm2 = glb_obj('PalmB', os.path.join(GLB, 'palm2.glb'), C_LIB, 9.0, 'z')
cp1 = bpy.data.collections.new('PalmALib'); C_LIB.children.link(cp1)
cp2 = bpy.data.collections.new('PalmBLib'); C_LIB.children.link(cp2)
for root, c_ in ((palm1, cp1), (palm2, cp2)):
    for o in [root] + list(root.children_recursive):
        for u in list(o.users_collection): u.objects.unlink(o)
        c_.objects.link(o)
    root.location = (0, 0, 0)
for k, (x, y, which) in enumerate(((-4.6, 5.0, 1), (11.5, 4.0, 2), (-10.5, 3.6, 2), (16.0, 6.0, 1), (-27.0, 4.5, 1), (30.0, 4.0, 2),
                                   (-46, 5, 2), (47, 5, 1), (-3.0, -14.5, 2), (17.0, -14.0, 1), (-21.0, -14.5, 1), (36, -14.5, 2), (-40, -14, 1))):
    inst(cp1 if which == 1 else cp2, 'Palm_%02d' % k, (x, y, ZL), rnd.uniform(0, 6.28), rnd.uniform(0.9, 1.15))
trees = mk_coll('TreeLib', lib_objs(f'{PH}/island_tree_01/island_tree_01_1k.blend'))
for o in trees.objects: o.hide_render = False
for k, (x, y) in enumerate(((-24.0, 20.0), (26.0, 21.0), (6.0, 24.0), (-8.0, 25.0), (-50, 18), (52, 19), (0.0, -30.0), (-20, -31), (22, -31))):
    inst(trees, 'Tree_%d' % k, (x, y, ZL), rnd.uniform(0, 6.28), rnd.uniform(0.8, 1.05))

# ------------------------------------------------------------------ street furniture + hero yard props
place_blend(f'{PH}/street_lamp_01/street_lamp_01_1k.blend', (-14.0, 0.7, ZL), math.radians(-90), 1.0, 'LampA', C_ST)
place_blend(f'{PH}/street_lamp_01/street_lamp_01_1k.blend', (26.0, 0.7, ZL), math.radians(-90), 1.0, 'LampB', C_ST)
place_blend(f'{PH}/street_lamp_01/street_lamp_01_1k.blend', (6.0, -10.1, ZL), math.radians(90), 1.0, 'LampC', C_ST)
# cement bags stacked on the grass strip (story props), spade, gloves, bucket, trowel near the inlet
for k, (x, y, z, rz) in enumerate(((2.9, 0.55, ZL, 10), (3.55, 0.6, ZL, -8), (3.2, 0.58, ZL + 0.13, 4), (4.2, 0.62, ZL, 25))):
    place_blend(f'{PH}/cement_bag/cement_bag_1k.blend', (x, y, z), math.radians(rz), 1.0, 'CementBag_%d' % k)
place_blend(f'{PH}/rusted_spade_01/rusted_spade_01_1k.blend', (2.55, 1.0, ZL + 0.02), math.radians(70), 1.0, 'Spade')
place_blend(f'{PH}/wooden_bucket_01/wooden_bucket_01_1k.blend', (4.9, 0.75, ZL), 0.4, 1.0, 'Bucket')
place_blend(f'{PH}/garden_gloves_01/garden_gloves_01_1k.blend', (3.25, 0.62, ZL + 0.26), 0.8, 1.0, 'Gloves')
place_blend(f'{PH}/planter_box_01/planter_box_01_1k.blend', (3.8, 7.0, ZL), math.pi, 1.0, 'Planter')
place_blend(f'{PH}/metal_trash_can/metal_trash_can_1k.blend', (9.8, 5.5, ZL), 0.3, 1.0, 'TrashCan', C_ST)
# parked cars across the street (CC-BY Volvo) + the county pickup (hidden until B16, film.py moves it)
car = glb_obj('ParkedCar', os.path.join(GLB, 'sedan.glb'), C_ST, 9.6, 'max')
car.location = V(car.location) + V((-9.0, -7.6, 0.0)); car.rotation_euler = (0, 0, math.radians(0))
truck = glb_obj('CountyTruck', os.path.join(GLB, 'pickup.glb'), C_ST, 5.2, 'max')
truck.location = V(truck.location) + V((-6.5, -1.6, 0.0)); truck.rotation_euler = (0, 0, math.radians(-90))
# wheelbarrow (CC-BY) and the mosquito (CC-BY, decimated) live in LIB; film.py places them
wb = glb_obj('Wheelbarrow', os.path.join(GLB, 'wheelbarrow.glb'), C_LIB, 1.42, 'y')
mq = glb_obj('MosquitoSrc', os.path.join(GLB, 'mosquito.glb'), C_LIB, 0.012, 'max')
for o in mq.children_recursive:
    if o.type == 'MESH':
        d = o.modifiers.new('Dec', 'DECIMATE'); d.ratio = 0.006
mb = glb_obj('Mailbox', os.path.join(GLB, 'mailbox.glb'), C_ST, 1.25, 'z')
mb.location = V(mb.location) + V((-3.4, 2.95, ZL))

# ------------------------------------------------------------------ SECTION diorama at x = +300 (clean soil cut face at y = 0)
SX = 300.0
SEC_TOP = 0.0
def sec(x): return V((SX + x, 0, 0))
# soil block: front cut face at y = 0 (camera looks +Y), top at z 0, 4.5 m deep, x -32..36 (pond x 36..50 dug in)
blk = box('SoilBlock', (SX - 34, 0.0, -9.5), (SX + 60, 14.0, SEC_TOP), M_SOIL, C_SEC, 0.03)
# topsoil band + grass skin + a sidewalk strip and curb line on top
box('TopsoilBand', (SX - 34, -0.002, -0.35), (SX + 60, 14.0, -0.02), pbr('Topsoil', f'{PH}/brown_mud', scale=0.5, coord='Object', bright=0.7), C_SEC, 0.01)
SEC_GRASS = grid('SecGrass', SX - 34, SX + 38.5, 0.0, 14.0, 72, 14, lambda x, y: 0.005, M_GRASS, C_SEC)
box('SecCurb', (SX - 34, 0.6, 0.0), (SX + 36, 0.75, 0.14), M_CURB, C_SEC, 0.015)
for i in range(46):
    x0 = SX - 34 + i * 1.5
    box('SecWalk_%02d' % i, (x0 + 0.006, 3.0, 0.0), (x0 + 1.494, 4.3, 0.03), M_WALK, C_SEC, 0.008)
# pipes in the cut face (half tubes, open toward the camera): 4 risers at house inlets, trunk at z -2.6 to the outfall
M_HALF = pbr('HalfPipe', f'{PH}/brushed_concrete', scale=1.0, coord='Object', bright=1.0)
def half_tube_x(name, x0, x1, z, r, coll_=C_SEC, segs=20, rings=60):
    """open half tube along X, open side at y < 0 (toward the camera), centred on y = 0.002"""
    bm = bmesh.new(); rows = []
    for j in range(rings + 1):
        x = x0 + (x1 - x0) * j / rings
        rows.append([bm.verts.new((x, r * math.sin(math.pi * i / segs) + 0.002, z + r * math.cos(math.pi * i / segs))) for i in range(segs + 1)])
    for j in range(rings):
        for i in range(segs):
            bm.faces.new((rows[j][i], rows[j + 1][i], rows[j + 1][i + 1], rows[j][i + 1]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(M_HALF)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); coll_.objects.link(o); return o
def half_tube_z(name, x, z0, z1, r, coll_=C_SEC, segs=20, rings=12):
    bm = bmesh.new(); rows = []
    for j in range(rings + 1):
        z = z0 + (z1 - z0) * j / rings
        rows.append([bm.verts.new((x + r * math.cos(math.pi * i / segs), r * math.sin(math.pi * i / segs) + 0.002, z)) for i in range(segs + 1)])
    for j in range(rings):
        for i in range(segs):
            bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(M_HALF)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); coll_.objects.link(o); return o
TRUNK_Z = -1.9
M_CAV = mat_basic('PipeCavity', '#6F6A63', 0.85)
INLETS = [-24.0, -12.0, 0.0, 12.0]       # local x; the hero inlet is x = 0
half_tube_x('TrunkPipe', SX - 30, SX + 40.6, TRUNK_Z, 0.42)
for k, ix in enumerate(INLETS):
    half_tube_z('Riser_%d' % k, SX + ix, TRUNK_Z + 0.2, -0.05, 0.28)
    # inlet throat box on top, cut in half
    box('SecInlet_%d' % k, (SX + ix - 0.55, 0.0, -0.05), (SX + ix + 0.55, 0.75, 0.15), M_CURB, C_SEC, 0.012)
    box('RiserBack_%d' % k, (SX + ix - 0.30, 0.27, TRUNK_Z), (SX + ix + 0.30, 0.31, 0.0), M_CAV, C_SEC, 0.0)   # lines the cut so no black void shows
# pipe-shaped cavity: dark backing behind each half tube so the cut face reads as solid soil around a pipe
M_CAV = mat_basic('PipeCavity', '#6F6A63', 0.85)
box('TrunkBack', (SX - 30, 0.42, TRUNK_Z - 0.42), (SX + 40.6, 0.46, TRUNK_Z + 0.42), M_CAV, C_SEC, 0.0)
def cutter_x(name, x0, x1, z, r):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=r, radius2=r, depth=x1 - x0); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); C_LIB.objects.link(o); o.location = ((x0 + x1) / 2, 0, z); o.rotation_euler = (0, math.radians(90), 0); return o
def cutter_z(name, x, z0, z1, r):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=r, radius2=r, depth=z1 - z0); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); C_LIB.objects.link(o); o.location = (x, 0, (z0 + z1) / 2); return o
cuts = [cutter_x('CutTrunk', SX - 30, SX + 40.6, TRUNK_Z, 0.43)] + [cutter_z('CutRiser_%d' % k, SX + ix, TRUNK_Z, 0.3, 0.29) for k, ix in enumerate(INLETS)]
for blk_ in (blk, bpy.data.objects['TopsoilBand']):
    for k, cu in enumerate(cuts):
        bo_ = blk_.modifiers.new('Cut%d' % k, 'BOOLEAN'); bo_.object = cu; bo_.operation = 'DIFFERENCE'; bo_.solver = 'EXACT'
for k, ix in enumerate(INLETS):
    for bo_cu in cuts[1 + k:2 + k]:
        si = bpy.data.objects['SecInlet_%d' % k]; bo_ = si.modifiers.new('Cut', 'BOOLEAN'); bo_.object = bo_cu; bo_.operation = 'DIFFERENCE'; bo_.solver = 'EXACT'
# clay and sand bands in the cut face (thin facing panels just in front of the soil, with the pipe holes cut too)
for nm_, z0_, z1_, col_ in (('ClayBand', -1.25, -0.8, '#B5733F'), ('SandBand', -3.9, -3.35, '#D2B27A'), ('ClayBand2', -6.2, -5.3, '#9C6A45'), ('RockBand', -8.4, -7.7, '#8A8278')):
    bd = box(nm_, (SX - 34, -0.004, z0_), (SX + 60, 0.02, z1_), pbr(nm_ + 'M', f'{PH}/brown_mud', scale=0.5, coord='Object', bright=2.2, tint=col_, tint_fac=0.7), C_SEC, 0.0)
    for k, cu in enumerate(cuts):
        bo_ = bd.modifiers.new('Cut%d' % k, 'BOOLEAN'); bo_.object = cu; bo_.operation = 'DIFFERENCE'; bo_.solver = 'EXACT'
# ground in front of and below the block (so no frame ever shows sky under the section)
# roots and stones in the cut face (CC0 rocks)
rocks = mk_coll('RockLib', lib_objs(f'{PH}/rock_moss_set_01/rock_moss_set_01_1k.blend') if os.path.exists(f'{PH}/rock_moss_set_01') else [])
# houses on the section top (instances of the street houses' meshes: re-import small copies)
for k, ix in enumerate(INLETS):
    p = 'house1.glb' if k % 2 == 0 else 'house4.glb'
    if p == 'house1.glb':
        r = glb_obj('SecHouse_%d' % k, os.path.join(GLB, p), C_SEC, None, drop=['Object_6', 'Object_7'])
    else:
        r = glb_obj('SecHouse_%d' % k, os.path.join(GLB, p), C_SEC, 11.0, 'max')
    r.location = V(r.location) + V((SX + ix, 10.5, 0.0)); r.rotation_euler = (0, 0, math.pi)
for k in range(10):
    inst(cp1 if k % 2 else cp2, 'SecPalm_%d' % k, (SX - 30 + k * 6.6 + rnd.uniform(-1, 1), 5.5 + rnd.uniform(-0.5, 1.0), 0.0), rnd.uniform(0, 6.28), rnd.uniform(0.85, 1.1), C_SEC)
for k in range(24):
    inst(shrubs[k % 4], 'SecShrub_%d' % k, (SX - 32 + k * 2.8, 6.8 + rnd.uniform(-0.3, 0.3), 0.0), rnd.uniform(0, 6.28), 0.9, C_SEC)
sec_src = grid('SecScatterSrc', SX - 34, SX + 36, 0.02, 2.9, 70, 3, lambda x, y: 0.005, M_GRASS, C_LIB)
scatter('SecGrassScatter', sec_src, [(cg, 1.0)], 60.0, 13, (0.4, 0.7), C_SEC, 0.05)
# retention pond: an ellipsoid bowl cut into the block top (its profile shows in the cut face), water at z -2.25
PC = V((SX + 49.0, 2.2, 0.6)); PR = V((8.5, 6.2, 3.6))
def ellipsoid(name, c, r, coll_):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=1.0)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); coll_.objects.link(o); o.location = c; o.scale = r
    for p in me.polygons: p.use_smooth = True
    return o
bowl_cut = ellipsoid('PondCut', PC, PR, C_LIB)
for blk_ in (blk, bpy.data.objects['TopsoilBand'], bpy.data.objects['ClayBand'], bpy.data.objects['SandBand'], SEC_GRASS):
    bo_ = blk_.modifiers.new('Pond', 'BOOLEAN'); bo_.object = bowl_cut; bo_.operation = 'DIFFERENCE'; bo_.solver = 'EXACT'
POND_Z = -1.75
M_WATER = bpy.data.materials.new('PondWater'); M_WATER.use_nodes = True
Pw = M_WATER.node_tree.nodes['Principled BSDF']; Pw.inputs['Base Color'].default_value = (*srgb('#2A8C9A'), 1)
Pw.inputs['Roughness'].default_value = 0.05; Pw.inputs['Specular IOR Level'].default_value = 0.6; Pw.inputs['Coat Weight'].default_value = 0.3
POND = ellipsoid('PondWater', PC, PR * 0.995, C_SEC); POND.data.materials.append(M_WATER)
clip = box('PondClip', (SX + 30, 0.003, -6.0), (SX + 70, 20.0, POND_Z), M_WATER, C_LIB, 0.0)
bo_ = POND.modifiers.new('Clip', 'BOOLEAN'); bo_.object = clip; bo_.operation = 'INTERSECT'; bo_.solver = 'EXACT'
# outfall headwall at the bowl's west bank where the trunk ends (x ~ 40.6)
box('Headwall', (SX + 40.2, 0.0, TRUNK_Z - 0.6), (SX + 40.7, 1.6, TRUNK_Z + 0.62), M_INBOX, C_SEC, 0.02)
reeds = mk_coll('ReedLib', lib_objs(f'{PH}/grass_medium_01/grass_medium_01_1k.blend'))
for o in reeds.objects: o.hide_render = False
for k in range(90):
    a = rnd.uniform(0.15, math.pi * 2 - 0.15) if False else rnd.uniform(0, 6.28)
    x = PC.x + (PR.x + rnd.uniform(-0.2, 0.9)) * math.cos(a); y = PC.y + (PR.y + rnd.uniform(-0.2, 0.9)) * math.sin(a)
    if y < 0.3: continue
    inst(reeds, 'Reed_%d' % k, (x, y, 0.0), rnd.uniform(0, 6.28), rnd.uniform(2.4, 3.4), C_SEC)
# key light on the cut face (large soft area light in front)
fk = bpy.data.objects.new('SectionKey', bpy.data.lights.new('SectionKey', 'AREA')); C_SEC.objects.link(fk)
fk.data.shape = 'RECTANGLE'; fk.data.size = 60; fk.data.size_y = 8; fk.data.energy = 9000; fk.data.color = srgb('#FFF4E6')
fk.visible_camera = False; fk.visible_glossy = False; fk.location = (SX + 12, -16, 2.0); fk.rotation_euler = (math.radians(90 - 8), 0, 0)
# ------------------------------------------------------------------ world (pure-sky HDRI light, brief sky colours for camera rays)
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; Lk = w.node_tree.links
for n in list(N):
    if n.type != 'OUTPUT_WORLD': N.remove(n)
out_w = [n for n in N if n.type == 'OUTPUT_WORLD'][0]
env = N.new('ShaderNodeTexEnvironment'); env.name = 'HDRI_SUN'
env.image = bpy.data.images.load(f'{PH}/hdri/kloofendal_48d_partly_cloudy_puresky_2k.hdr')
env2 = N.new('ShaderNodeTexEnvironment'); env2.name = 'HDRI_OVC'
env2.image = bpy.data.images.load(f'{PH}/hdri/kloofendal_overcast_puresky_2k.hdr')
mixh = N.new('ShaderNodeMixRGB'); mixh.name = 'RainMix'; mixh.inputs['Fac'].default_value = 0.0
Lk.new(env.outputs['Color'], mixh.inputs[1]); Lk.new(env2.outputs['Color'], mixh.inputs[2])
bg = N.new('ShaderNodeBackground'); bg.name = 'BG_LIGHT'; bg.inputs['Strength'].default_value = 0.55; Lk.new(mixh.outputs[0], bg.inputs['Color'])
# camera-ray sky: #2CD3D9 high -> #B8D8E0 at the horizon (rain: greyer cool blue)
tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); Lk.new(tc.outputs['Generated'], sep.inputs[0])
ramp = N.new('ShaderNodeValToRGB'); Lk.new(sep.outputs['Z'], ramp.inputs['Fac'])
ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (*srgb('#B8D8E0'), 1)
ramp.color_ramp.elements[1].position = 0.45; ramp.color_ramp.elements[1].color = (*srgb('#2CD3D9'), 1)
rainsky = N.new('ShaderNodeMixRGB'); rainsky.name = 'RainSky'; rainsky.inputs['Fac'].default_value = 0.0
Lk.new(ramp.outputs['Color'], rainsky.inputs[1]); rainsky.inputs[2].default_value = (*srgb('#8FB4C4'), 1)
bgs = N.new('ShaderNodeBackground'); bgs.name = 'BG_SKY'; bgs.inputs['Strength'].default_value = 1.0; Lk.new(rainsky.outputs[0], bgs.inputs['Color'])
lp = N.new('ShaderNodeLightPath'); mx = N.new('ShaderNodeMixShader')
Lk.new(lp.outputs['Is Camera Ray'], mx.inputs['Fac']); Lk.new(bg.outputs[0], mx.inputs[1]); Lk.new(bgs.outputs[0], mx.inputs[2])
Lk.new(mx.outputs[0], out_w.inputs['Surface'])
# sun (key) from the front-left of the street so faces toward the street are lit
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 3.6; sun.data.angle = math.radians(2.5); sun.data.color = srgb('#FFF1DE')
sun.rotation_euler = Euler((math.radians(44), 0, math.radians(18)), 'XYZ')

vl = bpy.context.view_layer
vl.layer_collection.children['LIB'].exclude = True
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SET_SAVED', OUT)
