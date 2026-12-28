# exec'd from film.py. SET 1: the rubble pocket (3 x 2 x 1.4 m) with the overhead daylight gap and the floor crack.
# SET 2: the aqua explainer space on top (cyc floor at z=2.0 with a hole over the gap), bench, lab stand, controller, course.
# World axes: MAIN lies along X (head -X, feet +X), his right side is -Y. The crack is in the -Y wall.
C_SET = coll('SET'); C_LAB = coll('LAB')
GAP_X, GAP_Y = (-1.10, -0.44), (-0.30, 0.30)          # overhead daylight gap (x and y spans), ceiling underside z=1.36
CRACK = V((-0.05, -0.95, 0.0))
BENCH_Z = 2.0

# ------------------------------------------------------------------ materials
def concrete(name, tint='#3FB4CC', fac=0.85, folder='concrete_wall_006', scale=1.6, bright=1.7):
    m = pbr(name, os.path.join(PH, folder), scale=scale, tint=tint, tint_fac=fac, rough_mul=1.0, bump=0.25, coord='Object', bright=bright)
    m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.6
    return m
M_CON = concrete('Con_Slab')
M_CON2 = concrete('Con_Slab2', tint='#55BFD0', fac=0.75, folder='concrete_debris', scale=1.2)
M_REBAR_TEX = concrete('Con_Rebar', tint='#48B6CC', fac=0.8, folder='rebar_reinforced_concrete', scale=0.9)
M_FLOOR = pbr('Floor', os.path.join(PH, 'rubble'), scale=2.2, tint='#E8C9A6', tint_fac=0.45, bump=0.25, coord='UV', bright=1.35)
M_STEEL = mat_basic('Rebar', '#8A4E2C', rough=0.45, metal=0.75)
M_CYC = mat_basic('Cyc', '#62CFDD', rough=0.8, emit=0.45, emit_col='#7FD6E2')
M_WHITE = mat_basic('LabWhite', '#F2F6F7', rough=0.35, coat=0.3)
M_BENCH = mat_basic('BenchTop', '#F4F7F8', rough=0.4, coat=0.2)

# ------------------------------------------------------------------ helpers
def slab(name, size, loc, rot=(0, 0, 0), mat=None, disp=0.018, seed=0, coll_=C_SET):
    """Broken concrete slab: subdivided box, bevelled, noise-displaced edges (reads as fractured concrete, not a block)."""
    me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me); coll_.objects.link(o)
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = V((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bm.to_mesh(me); bm.free()
    o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]
    bv = o.modifiers.new('Bev', 'BEVEL'); bv.width = min(size) * 0.12; bv.segments = 2
    sd = o.modifiers.new('Sub', 'SUBSURF'); sd.levels = 3; sd.render_levels = 3; sd.subdivision_type = 'SIMPLE'
    tx = bpy.data.textures.new(name + '_n', 'CLOUDS'); tx.noise_scale = 0.09 + 0.03 * (seed % 3); tx.noise_depth = 3
    d = o.modifiers.new('Disp', 'DISPLACE'); d.texture = tx; d.strength = disp; d.mid_level = 0.5; d.texture_coords = 'GLOBAL'
    tx2 = bpy.data.textures.new(name + '_c', 'VORONOI'); tx2.noise_scale = 0.22
    d2 = o.modifiers.new('Chip', 'DISPLACE'); d2.texture = tx2; d2.strength = disp * 1.3; d2.mid_level = 0.6; d2.texture_coords = 'GLOBAL'
    o.data.materials.append(mat or M_CON)
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    return o

def rebar(name, pts, r=0.006, coll_=C_SET):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 2
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new(name, cu); coll_.objects.link(o); cu.materials.append(M_STEEL); return o

# ------------------------------------------------------------------ SET 1
fl = bpy.data.objects.new('Floor', bpy.data.meshes.new('Floor')); C_SET.objects.link(fl)
import bmesh
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=60, y_segments=40, size=1.0)
for v in bm.verts: v.co.x *= 1.7; v.co.y *= 1.2
bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(fl.data); bm.free()
fl.data.uv_layers.new(name='UVMap')
for poly in fl.data.polygons:
    for li in poly.loop_indices:
        co = fl.data.vertices[fl.data.loops[li].vertex_index].co; fl.data.uv_layers[0].data[li].uv = (co.x / 2 + 0.5, co.y / 2 + 0.5)
fl.data.materials.append(M_FLOOR)
tx = bpy.data.textures.new('floor_n', 'CLOUDS'); tx.noise_scale = 0.15
d = fl.modifiers.new('Disp', 'DISPLACE'); d.texture = tx; d.strength = 0.025; d.mid_level = 0.9

# walls: -Y wall with the 6 cm crack, +Y wall, head wall (-X), foot wall (+X)
slab('Wall_Ya', (1.55, 0.22, 1.5), (-0.855, -1.07, 0.70), (0, 0, 0), seed=1)
slab('Wall_Yb', (1.55, 0.22, 1.5), (0.755, -1.07, 0.70), (0, 0, 0), seed=2, mat=M_REBAR_TEX)
slab('Crack_back', (0.6, 0.25, 0.6), (-0.05, -1.40, 0.25), (0, 0, 0), seed=17, mat=M_CON2)
slab('Crack_lintel', (0.30, 0.20, 1.30), (-0.05, -1.03, 0.83), (0, 0, 0), seed=3, mat=M_CON2)   # top of the crack (crack is 6 cm wide, 0-0.17 m tall)
slab('Wall_Y2', (3.3, 0.25, 1.5), (0.0, 1.13, 0.70), (0, 0, 1), seed=4)
slab('Wall_Xh', (0.25, 2.4, 1.5), (-1.62, 0.0, 0.70), (0, 0, 3), seed=5, mat=M_CON2)
slab('Wall_Xf', (0.25, 2.4, 1.5), (1.62, 0.0, 0.70), (0, 0, -2), seed=6)
# ceiling: four slabs leave the daylight gap GAP_X x GAP_Y open (underside ~1.36)
slab('Ceil_N', (3.4, 0.95, 0.16), (0.0, 0.30 + 0.475, 1.44), (3, 0, 1), seed=7)
slab('Ceil_S', (3.4, 0.95, 0.16), (0.0, -0.30 - 0.475, 1.44), (-3, 0, -1), seed=8, mat=M_REBAR_TEX)
slab('Ceil_W', (0.60, 0.62, 0.16), (-1.10 - 0.30, 0.0, 1.43), (0, -4, 0), seed=9)
slab('Ceil_E', (2.1, 0.62, 0.16), (-0.44 + 1.05, 0.0, 1.45), (0, 3, 0), seed=10, mat=M_CON2)
# the leg slab over his shins (2 cm air gap above the shins), resting on two blocks
LEGSLAB = slab('LegSlab', (0.62, 0.95, 0.15), (0.66, 0.0, 0.40), (0, 2, 0), seed=11, disp=0.012)
slab('LegBlock_L', (0.55, 0.20, 0.34), (0.66, 0.50, 0.16), (0, 0, 4), seed=12, mat=M_CON2)
slab('LegBlock_R', (0.55, 0.20, 0.34), (0.66, -0.50, 0.16), (0, 0, -3), seed=13, mat=M_CON2)
# the chest slab he pushes in shot 1 (tilted, underside ~0.58 over his chest)
CHESTSLAB = slab('ChestSlab', (0.36, 0.80, 0.13), (-0.20, 0.22, 0.70), (10, -5, 2), seed=14, disp=0.010)
slab('ChestProp_L', (0.25, 0.25, 0.62), (-0.20, 0.72, 0.31), (0, 0, 10), seed=15, mat=M_CON2)
# rebar sticking out of the broken edges
rebar('Rb1', [(0.95, -0.42, 0.42), (1.05, -0.55, 0.45), (1.12, -0.62, 0.54)])
rebar('Rb2', [(0.95, 0.30, 0.43), (1.08, 0.36, 0.49), (1.15, 0.33, 0.61)])
rebar('Rb3', [(-0.44, 0.25, 1.36), (-0.50, 0.22, 1.24), (-0.48, 0.16, 1.15)])
rebar('Rb4', [(-1.10, -0.25, 1.37), (-1.03, -0.22, 1.25)])
rebar('Rb5', [(0.12, 0.62, 0.62), (0.22, 0.70, 0.66), (0.30, 0.72, 0.80)])
rebar('Rb6', [(-1.45, 0.62, 0.9), (-1.30, 0.55, 0.82), (-1.20, 0.58, 0.70)])
rebar('Rb7', [(1.45, -0.7, 0.75), (1.30, -0.64, 0.66)])
# forearm rest: a flat concrete chip under his right forearm (roach #2 climbs from it)
ARMREST = slab('ArmRest', (0.34, 0.20, 0.03), (-0.10, -0.36, -0.022), (0, 0, -8), seed=16, disp=0.004, mat=M_CON2)

# debris dressing: scanned chunks (Sketchfab CC-BY) scattered on the floor, away from MAIN and the roach path
rub_root, rub_ms = import_glb(os.path.join(SF, 'rubble4.glb'), C_SET, 'RubbleSrc', target_size=0.30)
RUB = bake_root(rub_root, C_SET, 'RubbleChunks')
deb_root, deb_ms = import_glb(os.path.join(SF, 'debris.glb'), C_SET, 'DebrisSrc', target_size=0.9)
DEB = bake_root(deb_root, C_SET, 'DebrisPile')
DEB.location = (1.15, 0.72, 0.0); DEB.rotation_euler = (0, 0, 0.6)
DEB2 = DEB.copy(); DEB2.data = DEB.data; C_SET.objects.link(DEB2); DEB2.location = (-1.25, -0.62, -0.02); DEB2.rotation_euler = (0, 0, 2.2); DEB2.scale = (0.8, 0.8, 0.7)
DEB3 = DEB.copy(); DEB3.data = DEB.data; C_SET.objects.link(DEB3); DEB3.location = (1.15, -0.65, -0.02); DEB3.rotation_euler = (0, 0, 4.0); DEB3.scale = (0.7, 0.7, 0.6)
CHUNKS = []
def keepout(x, y):
    if -1.0 < x < 1.0 and -0.34 < y < 0.34: return True          # MAIN
    if -0.30 < x < 0.30 and -1.0 < y < -0.30: return True        # roach path from the crack
    return False
k = 0
while len(CHUNKS) < 26 and k < 400:
    k += 1; x = rnd.uniform(-1.4, 1.4); y = rnd.uniform(-0.85, 0.95)
    if keepout(x, y): continue
    o = RUB.copy(); o.data = RUB.data; C_SET.objects.link(o); s = rnd.uniform(0.25, 0.8)
    o.location = (x, y, -0.01); o.rotation_euler = (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(0, 6.3)); o.scale = (s, s, s)
    CHUNKS.append(o)
RUB.location = (-1.3, 0.8, 0.0)
for o in (RUB, DEB, DEB2, DEB3) + tuple(CHUNKS):
    for m in o.data.materials:
        if m and m.use_nodes:
            p = m.node_tree.nodes.get('Principled BSDF')
            if p: p.inputs['Roughness'].default_value = 0.6

# falling pebbles in shot 1 (from the ceiling edge, gravity, small bounce)
PEB = []
for i, (f0, x, y) in enumerate([(14, -0.30, -0.22), (30, -0.95, 0.24), (48, 0.20, 0.36), (60, -0.40, 0.28), (96, 0.60, -0.38)]):
    o = RUB.copy(); o.data = RUB.data; C_SET.objects.link(o); s = 0.06 + 0.02 * (i % 2); o.scale = (s, s, s)
    z0 = 1.30; tf = math.sqrt(2 * z0 / 9.81)
    zfloor = 0.0 if not (-1.0 < x < 1.0 and abs(y) < 0.3) else 0.0
    n = int(tf * 60)
    for j in range(n + 1):
        t = j / 60; o.location = (x, y, max(zfloor, z0 - 4.905 * t * t)); o.rotation_euler = (j * 0.3, j * 0.2, 0)
        o.keyframe_insert('location', frame=f0 + j); o.keyframe_insert('rotation_euler', frame=f0 + j)
    for j, dz in ((3, 0.03), (6, 0.0)):
        o.location = (x + 0.01 * j, y, zfloor + dz); o.keyframe_insert('location', frame=f0 + n + j)
    o.location = (x, y, z0); o.keyframe_insert('location', frame=1) if f0 > 1 else None
    key_hide(o, 1, True); key_hide(o, f0, False)
    PEB.append(o)

# dust motes in the sun shaft: tiny emissive specks (instanced points), slow drift
M_DUST = emit_mat('Dust', '#FFF1D6', 1.2)
dme = bpy.data.meshes.new('DustPts'); pts = []
for i in range(70):
    pts.append((rnd.uniform(GAP_X[0] - 0.1, GAP_X[1] + 0.1), rnd.uniform(-0.28, 0.28), rnd.uniform(0.25, 1.30)))
dme.from_pydata(pts, [], []); DUST = bpy.data.objects.new('Dust', dme); C_SET.objects.link(DUST)
gn = DUST.modifiers.new('GN', 'NODES'); ng = bpy.data.node_groups.new('DustGN', 'GeometryNodeTree')
ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
N = ng.nodes; L = ng.links
gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
ico = N.new('GeometryNodeMeshIcoSphere'); ico.inputs['Radius'].default_value = 0.0011; ico.inputs['Subdivisions'].default_value = 1
iop = N.new('GeometryNodeInstanceOnPoints'); sm = N.new('GeometryNodeSetMaterial'); sm.inputs['Material'].default_value = M_DUST
rl = N.new('GeometryNodeRealizeInstances')
L.new(gi.outputs[0], iop.inputs['Points']); L.new(ico.outputs['Mesh'], iop.inputs['Instance'])
L.new(iop.outputs[0], rl.inputs[0]); L.new(rl.outputs[0], sm.inputs['Geometry']); L.new(sm.outputs[0], go.inputs[0])
gn.node_group = ng
DUST.location = (0, 0, 0); DUST.keyframe_insert('location', frame=1)
DUST.location = (0.06, 0.02, -0.10); DUST.keyframe_insert('location', frame=FEND)
DUST.rotation_euler = (0, 0, 0); DUST.keyframe_insert('rotation_euler', frame=1)
DUST.rotation_euler = (0, 0, 0.05); DUST.keyframe_insert('rotation_euler', frame=FEND)
set_interp(DUST, 'LINEAR')

# ------------------------------------------------------------------ SET 2 (aqua explainer space on top of the rubble)
cy = bpy.data.objects.new('CycFloor', bpy.data.meshes.new('CycFloor')); C_LAB.objects.link(cy)
bm = bmesh.new()
# a 9 x 9 m floor at z=2.0 with a rectangular hole over the daylight gap
xs = [-4.5, GAP_X[0], GAP_X[1], 4.5]; ys = [-4.5, GAP_Y[0], GAP_Y[1], 4.5]
vv = {(i, j): bm.verts.new((xs[i], ys[j], BENCH_Z)) for i in range(4) for j in range(4)}
for i in range(3):
    for j in range(3):
        bm.faces.new((vv[i, j], vv[i + 1, j], vv[i + 1, j + 1], vv[i, j + 1]))
bm.to_mesh(cy.data); bm.free(); cy.data.materials.append(M_CYC)
sl = cy.modifiers.new('Sol', 'SOLIDIFY'); sl.thickness = 0.1; sl.offset = -1.0
# rim of the hole: broken concrete edge pieces so the gap edge looks like rubble from above too
# ---- the top of the collapsed building (v205): a broken concrete roof over the pocket with the daylight gap, debris, leaning
# slabs and rebar. Rescuers stand here. The lab (Set 2) is a separate place, moved away in cast.py (LAB_ROOT).
ROOF_Z = 1.56
rf = bpy.data.objects.new('RoofTop', bpy.data.meshes.new('RoofTop')); C_SET.objects.link(rf)
bm = bmesh.new()
xs = [-2.3, GAP_X[0], GAP_X[1], 2.5]; ys = [-1.7, GAP_Y[0], GAP_Y[1], 1.7]
vv = {(i, j): bm.verts.new((xs[i], ys[j], ROOF_Z)) for i in range(4) for j in range(4)}
for i in range(3):
    for j in range(3):
        if i == 1 and j == 1: continue
        bm.faces.new((vv[i, j], vv[i + 1, j], vv[i + 1, j + 1], vv[i, j + 1]))
bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=6, use_grid_fill=True)
bm.to_mesh(rf.data); bm.free(); rf.data.materials.append(M_CON)
rs = rf.modifiers.new('Sol', 'SOLIDIFY'); rs.thickness = 0.07; rs.offset = -1.0
txr = bpy.data.textures.new('roof_n', 'CLOUDS'); txr.noise_scale = 0.25
dr_ = rf.modifiers.new('Disp', 'DISPLACE'); dr_.texture = txr; dr_.strength = 0.03; dr_.mid_level = 0.6; dr_.texture_coords = 'GLOBAL'
slab('HoleRim_N', (1.0, 0.18, 0.22), (-0.77, 0.40, ROOF_Z + 0.06), (0, 0, 2), seed=21, mat=M_CON2)
slab('HoleRim_S', (1.0, 0.18, 0.22), (-0.77, -0.40, ROOF_Z + 0.06), (0, 0, -2), seed=22)
slab('RoofLean1', (1.3, 0.22, 0.95), (0.85, -1.05, ROOF_Z + 0.32), (0, 28, 6), seed=23, mat=M_REBAR_TEX)
slab('RoofLean2', (1.1, 0.20, 0.80), (-1.55, 1.05, ROOF_Z + 0.28), (0, -24, -10), seed=24)
slab('RoofLean3', (0.9, 0.18, 0.60), (1.70, 0.55, ROOF_Z + 0.22), (18, 0, 70), seed=25, mat=M_CON2)
slab('RoofChunk1', (0.5, 0.4, 0.25), (0.2, 0.95, ROOF_Z + 0.10), (6, 4, 20), seed=26, mat=M_CON2)
slab('RoofChunk2', (0.45, 0.35, 0.22), (-1.6, -0.9, ROOF_Z + 0.09), (-5, 7, 50), seed=27)
rebar('RbR1', [(0.3, -1.0, ROOF_Z + 0.5), (0.45, -0.85, ROOF_Z + 0.75), (0.5, -0.7, ROOF_Z + 0.8)])
rebar('RbR2', [(-1.2, 0.9, ROOF_Z + 0.4), (-1.0, 0.8, ROOF_Z + 0.65)])
rebar('RbR3', [(-0.35, 0.35, ROOF_Z + 0.02), (-0.30, 0.30, ROOF_Z + 0.25), (-0.40, 0.22, ROOF_Z + 0.32)])
# curved backdrop wall (cyclorama) behind the bench (+Y) and to the sides
cw = bpy.data.objects.new('CycWall', bpy.data.meshes.new('CycWall')); C_LAB.objects.link(cw)
bm = bmesh.new(); R = 4.2; segs = 48; rows = []
for i in range(segs + 1):
    a = math.radians(-20 + 220 * i / segs); col = []
    for zz in (BENCH_Z - 0.01, BENCH_Z + 0.4, BENCH_Z + 1.2, BENCH_Z + 12.0):
        rr = R if zz > BENCH_Z + 0.5 else R - (0.6 if zz < BENCH_Z + 0.1 else 0.15)
        col.append(bm.verts.new((0.3 + rr * math.cos(a), 0.4 + rr * math.sin(a) * 0.9, zz)))
    rows.append(col)
for i in range(segs):
    for j in range(3): bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]))
bm.to_mesh(cw.data); bm.free()
M_CYCW = bpy.data.materials.new('CycWall'); M_CYCW.use_nodes = True; Nn = M_CYCW.node_tree.nodes; Ll = M_CYCW.node_tree.links
for n in list(Nn):
    if n.type == 'BSDF_PRINCIPLED': Nn.remove(n)
geo = Nn.new('ShaderNodeNewGeometry'); sep = Nn.new('ShaderNodeSeparateXYZ'); Ll.new(geo.outputs['Position'], sep.inputs[0])
mr = Nn.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = BENCH_Z + 0.3; mr.inputs['From Max'].default_value = BENCH_Z + 3.2
Ll.new(sep.outputs['Z'], mr.inputs['Value'])
cr = Nn.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*srgb('#8ED8E2'), 1); cr.color_ramp.elements[1].color = (*srgb('#2CD3D9'), 1)
Ll.new(mr.outputs['Result'], cr.inputs['Fac'])
em = Nn.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0; Ll.new(cr.outputs['Color'], em.inputs['Color'])
Ll.new(em.outputs[0], Nn['Material Output'].inputs[0])
cw.data.materials.append(M_CYCW)
for p in cw.data.polygons: p.use_smooth = True

# bench: Poly Haven Wooden Table 02 with a clean white top
def append_ph_model(aid):
    p = os.path.join(PH, aid, f'{aid}_1k.blend')
    with bpy.data.libraries.load(p, link=False) as (src, dst): dst.objects = list(src.objects)
    obs = [o for o in dst.objects if o is not None]
    root = bpy.data.objects.new(aid + '_ROOT', None); C_LAB.objects.link(root)
    for o in obs:
        C_LAB.objects.link(o)
        if o.parent is None: o.parent = root
    return root, obs
BENCH, bobs = append_ph_model('WoodenTable_02')
vl.update()
pts = [o.matrix_world @ V(c) for o in bobs if o.type == 'MESH' for c in o.bound_box]
bmn = V([min(p[i] for p in pts) for i in range(3)]); bmx = V([max(p[i] for p in pts) for i in range(3)])
bdim = bmx - bmn
BENCH.scale = (1.7 / bdim.x, 0.72 / bdim.y, 0.76 / bdim.z)
BENCH_C = V((0.40, 0.80, BENCH_Z))
vl.update()
pts = [o.matrix_world @ V(c) for o in bobs if o.type == 'MESH' for c in o.bound_box]
bmn = V([min(p[i] for p in pts) for i in range(3)]); bmx = V([max(p[i] for p in pts) for i in range(3)])
BENCH.location += V((BENCH_C.x - (bmn.x + bmx.x) / 2, BENCH_C.y - (bmn.y + bmx.y) / 2, BENCH_Z - bmn.z)); vl.update()
pts = [o.matrix_world @ V(c) for o in bobs if o.type == 'MESH' for c in o.bound_box]
bmn = V([min(p[i] for p in pts) for i in range(3)]); bmx = V([max(p[i] for p in pts) for i in range(3)])
TOP = bmx.z
for o in bobs:
    if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(mat_basic('BenchFrame', '#DCE4E8', rough=0.35, coat=0.2))
print('BENCH', tuple(round(v, 3) for v in bmn), tuple(round(v, 3) for v in bmx))
# white tabletop sheet on the wooden top (clean lab surface)
tt = slab('BenchSheet', (bmx.x - bmn.x - 0.02, bmx.y - bmn.y - 0.02, 0.012), ((bmn.x + bmx.x) / 2, (bmn.y + bmx.y) / 2, TOP + 0.006), seed=30, disp=0.0, mat=M_BENCH, coll_=C_LAB)
for mname in ('Sub', 'Disp', 'Chip'): tt.modifiers.remove(tt.modifiers[mname])
TOP += 0.012

# lab stand (white specimen base) for the electrode roach
def cyl(name, r, h, loc, mat, coll_=C_LAB, verts=40, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=verts, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; link_to(o, coll_); o.data.materials.append(mat)
    bv = o.modifiers.new('Bev', 'BEVEL'); bv.width = min(r, h) * 0.15; bv.segments = 3
    for p in o.data.polygons: p.use_smooth = True
    return o
STAND_P = V((-0.18, 0.72, TOP))
cyl('StandBase', 0.085, 0.03, STAND_P + V((0, 0, 0.015)), M_WHITE)
cyl('StandPost', 0.012, 0.10, STAND_P + V((0, 0, 0.08)), mat_basic('Chrome', '#DDE6EA', rough=0.15, metal=1.0))
cyl('StandDisc', 0.065, 0.012, STAND_P + V((0, 0, 0.136)), M_WHITE)
STAND_TOP = STAND_P.z + 0.142

# the controller (Sketchfab CC-BY RC transmitter) in a tilted stand, logo plate on the case face
ct_root, ct_ms = import_glb(os.path.join(SF, 'rcctl.glb'), C_LAB, 'Controller', target_size=0.24)
vl.update()
CTRL_P = V((0.38, 1.02, TOP + 0.085))
ct_root.location += CTRL_P - V((0, 0, 0)) ; vl.update()
pts = [o.matrix_world @ V(c) for o in ct_ms for c in o.bound_box]
cmn = V([min(p[i] for p in pts) for i in range(3)]); cmx = V([max(p[i] for p in pts) for i in range(3)])
print('CTRL bbox', tuple(round(v, 3) for v in cmn), tuple(round(v, 3) for v in cmx))
slab('CtrlStand', (0.16, 0.10, 0.07), (CTRL_P.x, CTRL_P.y + 0.01, TOP + 0.035), seed=31, disp=0.0, mat=mat_basic('StandGrey', '#3E4A52', rough=0.4), coll_=C_LAB)
for mname in ('Sub', 'Disp', 'Chip'): OB['CtrlStand'].modifiers.remove(OB['CtrlStand'].modifiers[mname])

def img_plane(name, path, w, loc, rot, coll_=C_LAB, emit=0.0, alpha=True):
    im = bpy.data.images.load(path, check_existing=True); ar = im.size[1] / im.size[0]
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.active_object; o.name = name
    o.scale = (w, w * ar, 1); link_to(o, coll_)
    m = bpy.data.materials.new(name + '_m'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    P = N['Principled BSDF']; t = N.new('ShaderNodeTexImage'); t.image = im; t.interpolation = 'Cubic'
    L.new(t.outputs['Color'], P.inputs['Base Color']); P.inputs['Roughness'].default_value = 0.4
    if alpha: L.new(t.outputs['Alpha'], P.inputs['Alpha'])
    if emit:
        L.new(t.outputs['Color'], P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value = emit
    o.data.materials.append(m); return o

# ------------------------------------------------------------------ light, world, colour (STYLE_BIBLE: aqua world, warm subjects)
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (*srgb('#2CD3D9'), 1); bg.inputs['Strength'].default_value = 1.0
def light(name, kind, loc, rot, energy, col, size=None, coll_=C_SET):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = srgb(col)
    if size and kind == 'AREA': l.shape = 'RECTANGLE'; l.size, l.size_y = size
    if size and kind == 'SUN': l.angle = math.radians(size)
    if size and kind in ('POINT', 'SPOT'): l.shadow_soft_size = size
    o = bpy.data.objects.new(name, l); coll_.objects.link(o); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]
    return o
SUN = light('Sun', 'SUN', (-0.77, 0, 3.5), (4, -6, 0), 9.0, '#FFE0B0', size=2.0)              # the shaft through the gap
light('Fill_Pocket', 'AREA', (0.1, 0.3, 1.30), (180, 0, 0), 200, '#8FE6F2', size=(2.6, 1.8))     # cool sky bounce under the ceiling
light('Fill_Low', 'AREA', (0.5, 0.95, 0.35), (100, 0, 180), 70, '#CFF6FA', size=(1.8, 0.4))
light('Fill_LowS', 'AREA', (-0.2, -0.80, 0.45), (-100, 0, 0), 45, '#D6F7FF', size=(1.8, 0.4))     # lifts the faces/forearm side
light('Crack_Glow', 'POINT', (-0.05, -1.18, 0.06), (0, 0, 0), 1.6, '#FFD9A0', size=0.02)        # keeps the inside of the crack lit
light('Rim_Floor', 'AREA', (0.2, -0.85, 0.25), (70, 0, 0), 10, '#FFE6C0', size=(0.8, 0.3))     # warm rim on the roaches' path
light('Lab_Key', 'AREA', (0.9, -0.9, 4.4), (35, 0, 25), 420, '#FFF4E6', size=(2.0, 2.0), coll_=C_LAB)
light('Lab_Fill', 'AREA', (-1.2, 0.2, 3.6), (40, -45, 0), 160, '#DDF8FF', size=(2.0, 1.5), coll_=C_LAB)
vs = sc.view_settings; vs.view_transform = 'AgX'; vs.look = 'AgX - Punchy'; vs.exposure = 0.35
vs.use_curve_mapping = True
cm = vs.curve_mapping; cv = cm.curves[3]
cv.points[0].location = (0.0, 0.0); cv.points[1].location = (1.0, 1.0)
cv.points.new(0.25, 0.20); cv.points.new(0.75, 0.82); cm.update()
sc.cycles.samples = 64; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.04
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6
sc.cycles.transparent_max_bounces = 12; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.render.use_simplify = True; sc.cycles.texture_limit_render = '2048'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.use_persistent_data = True
# compositor grade (style gate: saturation x1.2, contrast, slight lift), identical in preview and final renders
ng_ = bpy.data.node_groups.new('Grade', 'CompositorNodeTree'); sc.compositing_node_group = ng_
ng_.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
rl_ = ng_.nodes.new('CompositorNodeRLayers'); go_ = ng_.nodes.new('NodeGroupOutput')
hs_ = ng_.nodes.new('CompositorNodeHueSat'); hs_.name = 'GRADE_SAT'; hs_.inputs['Saturation'].default_value = 1.10
bc_ = ng_.nodes.new('CompositorNodeBrightContrast'); bc_.name = 'GRADE_BC'; bc_.inputs['Brightness'].default_value = 2.0; bc_.inputs['Contrast'].default_value = 10.0
ng_.links.new(rl_.outputs['Image'], hs_.inputs['Image']); ng_.links.new(hs_.outputs[0], bc_.inputs['Image']); ng_.links.new(bc_.outputs[0], go_.inputs[0])
sc.render.use_compositing = True; sc.render.compositor_device = 'CPU'
