"""HighwayHouse v201 stage 1: the sets.  blender -b --factory-startup --python set.py -- ASSETS_DIR OUT.blend
EXT: the house on a lens-shaped island inside an elevated 6-lane highway (two 3-lane carriageways on embankments with
concrete retaining walls), the pipe tunnel under the south carriageway, a service lane outside, fields; construction
stage objects; traffic paths. INT: the kitchen (far away at x=+400, its window looks onto a road strip for the truck).
Everything textured (Poly Haven CC0) or Sketchfab CC-BY models."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hlib import *

A = sys.argv[sys.argv.index('--') + 1:]
AS, OUT = os.path.abspath(A[0]), os.path.abspath(A[1])
PH = os.path.join(AS, 'ph'); SF = os.path.join(AS, 'sf')
rnd = random.Random(32)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.frame_start = 1; sc.frame_end = 2543; sc.render.fps = 60
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
C_EXT = coll('EXT'); C_ROAD = coll('ROAD'); C_BUILD = coll('BUILD'); C_TRAF = coll('TRAFFIC'); C_INT = coll('INT'); C_LIB = coll('LIB')

# ------------------------------------------------------------------ materials
M_ASPH = pbr('Asphalt', f'{PH}/clean_asphalt', scale=0.25, coord='UV', bright=0.85)
M_ASPH2 = pbr('AsphaltWorn', f'{PH}/asphalt_02', scale=0.25)
M_CONC = pbr('ConcreteWall', f'{PH}/concrete_wall_008', scale=0.5, bright=0.9)
M_PIPE = pbr('PipeConcrete', f'{PH}/brushed_concrete', scale=0.6, bright=0.9)
M_DIRT = pbr('Dirt', f'{PH}/dirt', scale=0.25)
M_MUD = pbr('MudTracks', f'{PH}/muddy_tracks', scale=0.2)
M_GRASS = pbr('GrassGround', f'{PH}/grass_ground', scale=0.15, tint='#8FBF5A', tint_fac=0.55)
M_LINE = mat_basic('LaneLine', '#E8E4D8', 0.45)
M_LINEY = mat_basic('LaneLineYellow', '#E0B83A', 0.45)
M_RAIL = mat_basic('Guardrail', '#B9BEC2', 0.28, metal=0.9)
M_POST = mat_basic('RailPost', '#8E9398', 0.4, metal=0.8)

# ------------------------------------------------------------------ highway geometry (a lens of two carriageways)
DECK_Z = 6.0
def lens_curve(side, n=240, L=150.0):
    """centreline of a carriageway: x in [-L, L]; y bulges to +-17 around the plot, merges to +-7.2 far away"""
    pts = []
    for i in range(n + 1):
        x = -L + 2 * L * i / n
        b = math.exp(-(x / 48.0) ** 2)
        y = side * (7.2 + 10.3 * b)
        pts.append(Vector((x, y, 0)))
    return pts

def loft(name, pts, profile, mat_ids, mats, coll_, closed=False, uscale=1.0):
    """profile: list of (lateral, z) where lateral is measured to the LEFT of the travel direction (towards +normal)"""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap')
    rows = []; dist = 0.0
    for i, p in enumerate(pts):
        a = pts[max(0, i - 1)]; b = pts[min(len(pts) - 1, i + 1)]
        t = (b - a); t.z = 0; t.normalize(); nrm = Vector((-t.y, t.x, 0))
        if i: dist += (p - pts[i - 1]).length
        rows.append(([bm.verts.new(p + nrm * l + Vector((0, 0, z))) for (l, z) in profile], dist))
    vlen = [0.0]
    for k in range(1, len(profile)):
        vlen.append(vlen[-1] + math.hypot(profile[k][0] - profile[k - 1][0], profile[k][1] - profile[k - 1][1]))
    for i in range(len(rows) - 1):
        for k in range(len(profile) - 1):
            f = bm.faces.new((rows[i][0][k], rows[i + 1][0][k], rows[i + 1][0][k + 1], rows[i][0][k + 1]))
            f.material_index = mat_ids[k]; f.smooth = False
            for lp, (ii, kk) in zip(f.loops, ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1))):
                lp[uv].uv = (rows[ii][1] * uscale, vlen[kk])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(name, me); coll_.objects.link(o)
    return o

# carriageway cross-section, lateral measured to the left of travel. North carriageway runs east->west (left = south = island side)
# so it is driven on the right-hand side (China); its left edge faces the island. South carriageway runs west->east (left = north = island).
PROF = [(-14.0, 0.0), (-6.2, DECK_Z - 0.05), (-6.2, DECK_Z), (6.0, DECK_Z), (6.0, DECK_Z + 0.9), (6.35, DECK_Z + 0.9), (6.35, 0.0)]
# ids: 0 outer slope (grass), 1 kerb, 2 deck (asphalt), 3 parapet inner, 4 parapet top, 5 retaining wall (island face)
PMAT = [0, 1, 2, 3, 4, 5]
CW = {}
for side, nm in ((1, 'North'), (-1, 'South')):
    pts = lens_curve(side)
    if side == 1: pts = pts[::-1]          # north runs east -> west
    o = loft('Carriageway_' + nm, pts, PROF, PMAT, [M_GRASS, M_CONC, M_ASPH, M_CONC, M_CONC, M_CONC], C_ROAD, uscale=1.0)
    CW[nm] = (o, pts)

# lane markings + guardrails + lamps along each carriageway
def offset_pts(pts, lat, z):
    out = []
    for i, p in enumerate(pts):
        a = pts[max(0, i - 1)]; b = pts[min(len(pts) - 1, i + 1)]
        t = (b - a); t.z = 0; t.normalize(); out.append(p + Vector((-t.y, t.x, 0)) * lat + Vector((0, 0, z)))
    return out
def strip(name, pts, lat, w, z, mat, dash=None):
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap')
    L_ = offset_pts(pts, lat - w / 2, z); R_ = offset_pts(pts, lat + w / 2, z)
    acc = 0.0
    for i in range(len(pts) - 1):
        seg = (pts[i + 1] - pts[i]).length; acc += seg
        if dash and (acc % (dash[0] + dash[1])) > dash[0]: continue
        vs = [bm.verts.new(v) for v in (L_[i], L_[i + 1], R_[i + 1], R_[i])]
        bm.faces.new(vs)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); C_ROAD.objects.link(o); return o
def dense(pts, step=1.0):
    out = [pts[0]]
    for i in range(1, len(pts)):
        d = (pts[i] - pts[i - 1]).length; n = max(1, int(d / step))
        for k in range(1, n + 1): out.append(pts[i - 1].lerp(pts[i], k / n))
    return out
MARK = []
for nm, (o, pts) in CW.items():
    dp = dense(pts, 1.0)
    MARK.append(strip('EdgeL_' + nm, dp, 5.6, 0.15, DECK_Z + 0.012, M_LINEY))
    MARK.append(strip('EdgeR_' + nm, dp, -5.8, 0.15, DECK_Z + 0.012, M_LINE))
    MARK.append(strip('Lane1_' + nm, dp, 1.85, 0.14, DECK_Z + 0.012, M_LINE, dash=(4, 6)))
    MARK.append(strip('Lane2_' + nm, dp, -1.95, 0.14, DECK_Z + 0.012, M_LINE, dash=(4, 6)))

# guardrail on the outer edge (W-beam: a flattened tube) and posts
def rail(name, pts, lat):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('POLY'); rp = offset_pts(pts, lat, DECK_Z + 0.65); sp.points.add(len(rp) - 1)
    for i, p in enumerate(rp): sp.points[i].co = (*p, 1)
    cu.bevel_depth = 0.16; cu.bevel_resolution = 1; o = bpy.data.objects.new(name, cu); o.scale = (1, 1, 1)
    C_ROAD.objects.link(o); cu.materials.append(M_RAIL)
    # flatten the tube into a beam via a profile ratio
    cu.extrude = 0.0
    return o
RAILS = [rail('Rail_' + nm, pts, -5.95) for nm, (o, pts) in CW.items()]

# street lamps on the island parapet (sodium at night)
LAMP_LIGHTS = []
M_SODIUM = emit_mat('Sodium', '#FFB25A', 0.0)
def lamp_post(p, facing):
    stem = bpy.data.meshes.new('LampStem'); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.12, radius2=0.08, depth=9.0)
    bm.to_mesh(stem); bm.free()
    s = bpy.data.objects.new('LampStem', stem); C_ROAD.objects.link(s); s.location = p + Vector((0, 0, 4.5)); stem.materials.append(M_POST)
    arm = bpy.data.objects.new('LampHead', bpy.data.meshes.new('LampHead')); C_ROAD.objects.link(arm)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=(0.9, 0.35, 0.18), verts=bm.verts); bm.to_mesh(arm.data); bm.free()
    arm.location = p + facing * 0.8 + Vector((0, 0, 9.0)); arm.data.materials.append(M_POST); arm.data.materials.append(M_SODIUM)
    for poly in arm.data.polygons:
        if poly.normal.z < -0.9: poly.material_index = 1
    arm.rotation_euler = (0, 0, math.atan2(facing.y, facing.x))
    l = bpy.data.objects.new('LampLight', bpy.data.lights.new('LampLight', 'SPOT')); C_ROAD.objects.link(l)
    l.data.energy = 0.0; l.data.color = srgb('#FFB060'); l.data.spot_size = math.radians(110); l.data.shadow_soft_size = 0.4
    l.location = arm.location - Vector((0, 0, 0.2)); LAMP_LIGHTS.append(l)
for nm, (o, pts) in CW.items():
    for i in range(2, len(pts) - 2, 16):
        p = offset_pts(pts, -6.6 if True else 0, DECK_Z)[i]
        nrm = (offset_pts(pts, 1, 0)[i] - pts[i]); nrm.z = 0; nrm.normalize()
        lamp_post(p, nrm)

# ------------------------------------------------------------------ ground: island yard, fields outside, plot
gm = bpy.data.meshes.new('Ground'); bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=60, y_segments=60, size=200)
for v in bm.verts:
    v.co.z = -0.02 + 0.08 * math.sin(v.co.x * 0.07) * math.cos(v.co.y * 0.05) * (1 if abs(v.co.y) > 30 else 0)
uvl = bm.loops.layers.uv.new('UVMap')
for f in bm.faces:
    for lp in f.loops: lp[uvl].uv = (lp.vert.co.x / 4, lp.vert.co.y / 4)
bm.to_mesh(gm); bm.free()
G = bpy.data.objects.new('Ground', gm); C_EXT.objects.link(G); gm.materials.append(M_GRASS)
# island yard: dirt/gravel lens slightly above the ground
ym = bpy.data.meshes.new('Yard'); bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
N_ = 120
ring = []
for i in range(N_):
    x = -150 + 300 * i / (N_ - 1)
    b = math.exp(-(x / 48.0) ** 2); ring.append((x, 7.2 + 10.3 * b - 6.3))
vs_top = [bm.verts.new((x, y, 0.01)) for x, y in ring]
vs_bot = [bm.verts.new((x, -y, 0.01)) for x, y in ring]
for i in range(N_ - 1):
    if ring[i][1] < 0.3 and ring[i + 1][1] < 0.3: continue
    f = bm.faces.new((vs_bot[i], vs_bot[i + 1], vs_top[i + 1], vs_top[i]))
    for lp in f.loops: lp[uvl].uv = (lp.vert.co.x / 4, lp.vert.co.y / 4)
bm.to_mesh(ym); bm.free()
YARD = bpy.data.objects.new('Yard', ym); C_EXT.objects.link(YARD); ym.materials.append(M_DIRT)

# service lane outside the south carriageway
sl = strip('ServiceLane', dense([Vector((-150, -36.5, 0)), Vector((150, -36.5, 0))], 2.0), 0, 6.0, 0.03, M_ASPH2)
link_to(sl, C_EXT)

# ------------------------------------------------------------------ the pipe tunnel under the south carriageway at x = 0
PIPE_R = 0.8; PIPE_T = 0.12
pipe_len = 22.6      # from the island wall (y ~ -10.9) to beyond the outer slope toe (y ~ -31)
cy = -10.9 - pipe_len / 2
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=PIPE_R + PIPE_T, radius2=PIPE_R + PIPE_T, depth=pipe_len)
inner = bmesh.new()
pm = bpy.data.meshes.new('Pipe'); bm2 = bmesh.new()
# tube: outer + inner wall with uv along length
uvl = bm2.loops.layers.uv.new('UVMap')
seg = 48; nl = 21
for wall, rr, flip in ((0, PIPE_R + PIPE_T, False), (1, PIPE_R, True)):
    rows = []
    for j in range(nl + 1):
        yy = cy - pipe_len / 2 + pipe_len * j / nl
        rows.append([bm2.verts.new((rr * math.cos(2 * math.pi * k / seg), yy, PIPE_R + PIPE_T + rr * math.sin(2 * math.pi * k / seg))) for k in range(seg)])
    for j in range(nl):
        for k in range(seg):
            q = (rows[j][k], rows[j][(k + 1) % seg], rows[j + 1][(k + 1) % seg], rows[j + 1][k])
            f = bm2.faces.new(q[::-1] if flip else q); f.smooth = True
            for lp, (jj, kk) in zip(f.loops, ((j, k), (j, k + 1), (j + 1, k + 1), (j + 1, k)) if not flip else ((j + 1, k), (j + 1, k + 1), (j, k + 1), (j, k))):
                lp[uvl].uv = (kk / seg * 2 * math.pi * rr, jj * pipe_len / nl)
    if wall == 0: OUT_ROWS = rows
    else: IN_ROWS = rows
for j in (0, nl):   # end rings
    for k in range(seg):
        f = bm2.faces.new((OUT_ROWS[j][k], OUT_ROWS[j][(k + 1) % seg], IN_ROWS[j][(k + 1) % seg], IN_ROWS[j][k]) if j == 0 else
                          (IN_ROWS[j][k], IN_ROWS[j][(k + 1) % seg], OUT_ROWS[j][(k + 1) % seg], OUT_ROWS[j][k]))
bm2.to_mesh(pm); bm2.free(); bm.free(); inner.free()
PIPE = bpy.data.objects.new('Pipe', pm); C_EXT.objects.link(PIPE); pm.materials.append(M_PIPE)
bevel_all(PIPE, 0.015, 2)
# collars every 2.1 m (bevelled rings) give the segment joints
for j in range(1, 10):
    yy = cy - pipe_len / 2 + j * 2.1
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=PIPE_R + 0.005, radius2=PIPE_R + 0.005, depth=0.05)
    me = bpy.data.meshes.new('Joint'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    jo = bpy.data.objects.new('PipeJoint', me); C_EXT.objects.link(jo); jo.rotation_euler = (math.radians(90), 0, 0)
    jo.location = (0, yy, PIPE_R + PIPE_T); me.materials.append(mat_basic('JointMortar', '#6E6A62', 0.9))
    sol = jo.modifiers.new('Sol', 'SOLIDIFY'); sol.thickness = 0.03
# floor: concrete walkway strip inside the pipe
fl = strip('PipeFloor', [Vector((0, cy - pipe_len / 2, 0)), Vector((0, cy + pipe_len / 2, 0))], 0, 0.9, PIPE_T + 0.1, M_PIPE)
link_to(fl, C_EXT)
# strip lights inside (warm) every 4 m on the crown
M_STRIP = emit_mat('TunnelStrip', '#FFD9A0', 8.0)
for j in range(5):
    yy = cy - pipe_len / 2 + 2.2 + j * 4.2
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(0.12, 0.9, 0.04), verts=bm.verts)
    me = bpy.data.meshes.new('Strip'); bm.to_mesh(me); bm.free(); me.materials.append(M_STRIP)
    s = bpy.data.objects.new('TunnelStrip', me); C_EXT.objects.link(s); s.location = (0, yy, PIPE_T + 2 * PIPE_R - 0.03)
    l = bpy.data.objects.new('TunnelLight', bpy.data.lights.new('TunnelLight', 'POINT')); C_EXT.objects.link(l)
    l.data.energy = 40; l.data.color = srgb('#FFD9A0'); l.data.shadow_soft_size = 0.3; l.location = (0, yy, PIPE_T + 2 * PIPE_R - 0.25)
# cut the pipe hole through the south carriageway (boolean difference, applied)
cut = bpy.data.objects.new('PipeCut', bpy.data.meshes.new('PipeCut')); C_EXT.objects.link(cut)
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=PIPE_R + PIPE_T - 0.01, radius2=PIPE_R + PIPE_T - 0.01, depth=pipe_len + 4)
bm.to_mesh(cut.data); bm.free(); cut.rotation_euler = (math.radians(90), 0, 0); cut.location = (0, cy, PIPE_R + PIPE_T)
south = CW['South'][0]
bo = south.modifiers.new('PipeHole', 'BOOLEAN'); bo.object = cut; bo.operation = 'DIFFERENCE'; bo.solver = 'EXACT'
bpy.context.view_layer.objects.active = south; south.select_set(True)
bpy.ops.object.modifier_apply(modifier='PipeHole'); bpy.data.objects.remove(cut, do_unlink=True)
# concrete headwalls around both pipe mouths
for yy, nm in ((-10.9 + 0.01, 'HeadwallIn'), (cy - pipe_len / 2 + 0.3, 'HeadwallOut')):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(3.4, 0.35, 2.4), verts=bm.verts)
    me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free()
    hw = bpy.data.objects.new(nm, me); C_EXT.objects.link(hw); hw.location = (0, yy - 0.18 * (1 if nm == 'HeadwallIn' else -1), 1.2)
    me.materials.append(M_CONC); bevel_all(hw, 0.03, 2)
    c2 = bpy.data.objects.new('HWCut', bpy.data.meshes.new('HWCut')); C_EXT.objects.link(c2)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=PIPE_R + PIPE_T, radius2=PIPE_R + PIPE_T, depth=3)
    bm.to_mesh(c2.data); bm.free(); c2.rotation_euler = (math.radians(90), 0, 0); c2.location = (0, yy, PIPE_R + PIPE_T)
    bo = hw.modifiers.new('Hole', 'BOOLEAN'); bo.object = c2; bo.operation = 'DIFFERENCE'; bo.solver = 'EXACT'
    bpy.context.view_layer.objects.active = hw; bpy.ops.object.modifier_apply(modifier='Hole'); bpy.data.objects.remove(c2, do_unlink=True)

# ------------------------------------------------------------------ the house (Sketchfab CC-BY "House" by SpatialNeglect)
root, ms = import_glb(f'{SF}/house.glb', C_EXT, 'HouseImport')
# drop the model's own black ground plane
for o in ms:
    d = o.dimensions
    if max(d) > 0 and min(d) < 0.02 * max(d) and len(o.data.vertices) <= 16:
        bpy.data.objects.remove(o, do_unlink=True)
HOUSE = bake_root(root, C_EXT, 'House')
dims = HOUSE.dimensions; s = 12.5 / max(dims.x, dims.y); HOUSE.scale = (s, s, s)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bpy.context.view_layer.update()
mnz = min((HOUSE.matrix_world @ v.co).z for v in HOUSE.data.vertices)
HOUSE.location = (0, 0.5, HOUSE.location.z - mnz + 0.01)
print('HOUSE dims', HOUSE.dimensions)

# yard dressing: a low brick-and-fence boundary, a few real props
for nm, loc, rz, sz in (('wooden_crate_01', None, 0, 0),):
    pass
def append_ph(asset, coll_, loc, rz=0.0, scale=1.0, res='1k'):
    p = os.path.join(PH, asset, f'{asset}_{res}.blend')
    with bpy.data.libraries.load(p, link=False) as (src, dst):
        dst.objects = list(src.objects)
    out = []
    for o in dst.objects:
        if o is None: continue
        if o.name.startswith('wdg') or o.type not in ('MESH', 'EMPTY') or o.hide_render or 'stash' in o.name or o.name.endswith('old') or o.name.startswith('06_old'):
            bpy.data.objects.remove(o); continue
        coll_.objects.link(o); out.append(o)
    piv = bpy.data.objects.new(asset + '_PIV', None); coll_.objects.link(piv)
    for o in out:
        if o.parent is None: o.parent = piv
    piv.location = Vector(loc); piv.rotation_euler = (0, 0, rz); piv.scale = (scale, scale, scale)
    return piv
# concrete barriers + cement bags by the house (construction leftovers), utility poles
append_ph('concrete_road_barrier', C_EXT, (-8.0, -6.5, 0.01), math.radians(12))
append_ph('concrete_road_barrier', C_EXT, (-5.6, -7.2, 0.01), math.radians(-4))
append_ph('cement_bag', C_EXT, (7.5, -4.8, 0.01), 0.4)
append_ph('cement_bag', C_EXT, (7.9, -5.2, 0.01), 1.3)
append_ph('metal_jerrycan', C_EXT, (6.8, -5.6, 0.01), 0.7)
append_ph('wicker_basket_01', C_EXT, (-2.6, -5.3, 0.01), 0.5)
append_ph('potted_plant_02', C_EXT, (-1.7, -5.25, 0.01), 0.0)
append_ph('modular_electricity_poles', C_EXT, (-14.0, 4.0, 0.0), 0.3)

# ------------------------------------------------------------------ construction machines (Sketchfab CC-BY)
def machine(file, name, size, loc, rz, coll_=C_BUILD):
    r, m = import_glb(f'{SF}/{file}', coll_, name + 'Import', target_size=size)
    o = bake_root(r, coll_, name)
    bpy.context.view_layer.update()
    mnz = min((o.matrix_world @ v.co).z for v in o.data.vertices)
    o.location = (loc[0], loc[1], o.location.z - mnz + loc[2]); o.rotation_euler = (0, 0, rz)
    return o
LOADER = machine('loader.glb', 'Loader', 8.0, (-14.0, -7.0, 0.0), math.radians(-90))
EXCAV = machine('excav.glb', 'Excavator', 10.0, (16.0, 9.0, 0.0), math.radians(200))
ROLLER = machine('roller.glb', 'Roller', 5.5, (-30.0, -17.0, DECK_Z), 0.0)
# the excavator's model has a wooden display plinth: remove faces below 0.35 m that extend past the tracks is risky; keep, hidden by dirt
print('MACHINES', LOADER.dimensions, EXCAV.dimensions, ROLLER.dimensions)

# ------------------------------------------------------------------ traffic: car models (joined) kept in LIB, instanced by film.py
LIBCARS = {}
for file, nm, size in (('bmw.glb', 'CarBMW', 4.3), ('vaz.glb', 'CarVAZ', 4.2), ('volvo.glb', 'CarVolvoPair', 9.5), ('wagon.glb', 'CarWagon', 4.8),
                        ('lorry.glb', 'Lorry', 7.0), ('carpack.glb', 'CarPack', 19.0)):
    r, m = import_glb(f'{SF}/{file}', C_LIB, nm + 'Import', target_size=size)
    LIBCARS[nm] = (r, m)
    print('CAR', nm, len(m))


# brick foundation plinth under the house (the model stands on short posts)
M_BRICK = pbr('RedBrick', f'{PH}/red_brick_03', scale=1.0, coord='Object')
bb = [HOUSE.matrix_world @ Vector(c) for c in HOUSE.bound_box]
mnx, mxx = min(p.x for p in bb), max(p.x for p in bb); mny, mxy = min(p.y for p in bb), max(p.y for p in bb)
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
me = bpy.data.meshes.new('Plinth'); bm.to_mesh(me); bm.free()
PL = bpy.data.objects.new('Plinth', me); C_EXT.objects.link(PL); me.materials.append(M_BRICK)
PL.scale = ((mxx - mnx) * 0.97, (mxy - mny) * 0.93, 1.0); PL.location = ((mnx + mxx) / 2, (mny + mxy) / 2, 0.0)
bevel_all(PL, 0.02, 2)

# ------------------------------------------------------------------ INT: the kitchen at x = +400
K = Vector((400, 0, 0))
M_WALL = pbr('KitchenWall', f'{PH}/plastered_wall_02', scale=0.6, tint='#5FA8B0', tint_fac=1.0, bright=1.0)
M_FLOOR = pbr('KitchenFloor', f'{PH}/wood_floor_worn', scale=0.5)
M_CEIL = pbr('KitchenCeil', f'{PH}/plastered_wall_02', scale=0.6, bright=1.1)
def box(name, size, loc, mat, coll_=C_INT, bev=0.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    uvl = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        n = f.normal
        for lp in f.loops:
            co = lp.vert.co + Vector(loc)
            lp[uvl].uv = (co.y, co.z) if abs(n.x) > 0.5 else ((co.x, co.z) if abs(n.y) > 0.5 else (co.x, co.y))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); coll_.objects.link(o); o.location = loc
    if bev: bevel_all(o, bev, 2)
    return o
RW, RD, RH = 5.0, 4.4, 2.8
box('KFloor', (RW, RD, 0.1), K + Vector((0, 0, -0.05)), M_FLOOR)
box('KCeil', (RW, RD, 0.1), K + Vector((0, 0, RH + 0.05)), M_CEIL)
box('KWallW', (0.15, RD, RH), K + Vector((-RW / 2, 0, RH / 2)), M_WALL)
box('KWallE', (0.15, RD, RH), K + Vector((RW / 2, 0, RH / 2)), M_WALL)
box('KWallS', (RW, 0.15, RH), K + Vector((0, -RD / 2, RH / 2)), M_WALL)
# north wall with a window opening x in [-0.75, 0.75], z in [0.95, 2.15]
WX0, WX1, WZ0, WZ1 = -0.75, 0.75, 0.95, 2.15
box('KWallN_a', ((RW / 2 + WX0), 0.15, RH), K + Vector(((-RW / 2 + WX0) / 2, RD / 2, RH / 2)), M_WALL)
box('KWallN_b', ((RW / 2 - WX1), 0.15, RH), K + Vector(((RW / 2 + WX1) / 2, RD / 2, RH / 2)), M_WALL)
box('KWallN_c', (WX1 - WX0, 0.15, WZ0), K + Vector((0, RD / 2, WZ0 / 2)), M_WALL)
box('KWallN_d', (WX1 - WX0, 0.15, RH - WZ1), K + Vector((0, RD / 2, (RH + WZ1) / 2)), M_WALL)
M_WOODFRAME = mat_basic('WindowFrame', '#E9E2D2', 0.45)
for nm, sz, lc in (('WinL', (0.07, 0.2, WZ1 - WZ0), (WX0 + 0.035, RD / 2, (WZ0 + WZ1) / 2)), ('WinR', (0.07, 0.2, WZ1 - WZ0), (WX1 - 0.035, RD / 2, (WZ0 + WZ1) / 2)),
                   ('WinT', (WX1 - WX0, 0.2, 0.07), (0, RD / 2, WZ1 - 0.035)), ('WinB', (WX1 - WX0 + 0.1, 0.3, 0.06), (0, RD / 2 - 0.03, WZ0)),
                   ('WinMid', (0.045, 0.16, WZ1 - WZ0), (0, RD / 2, (WZ0 + WZ1) / 2))):
    box(nm, sz, K + Vector(lc), M_WOODFRAME, bev=0.006)
# skirting
M_SKIRT = mat_basic('Skirting', '#3E5E63', 0.5)
box('SkirtS', (RW, 0.03, 0.1), K + Vector((0, -RD / 2 + 0.09, 0.05)), M_SKIRT)
# outside the window: a road strip, retaining wall behind (the truck passes here)
box('KOutRoad', (60, 6, 0.1), K + Vector((0, RD / 2 + 4.2, -0.4)), M_ASPH)
box('KOutVerge', (60, 1.5, 0.1), K + Vector((0, RD / 2 + 0.9, -0.35)), M_DIRT)
box('KOutWall', (60, 0.4, 9), K + Vector((0, RD / 2 + 8.0, 4.0)), M_CONC)
# props (Poly Haven CC0), real scale
def ph(asset, loc, rz=0.0, scale=1.0):
    return append_ph(asset, C_INT, K + Vector(loc), rz, scale)
TABLE = ph('painted_wooden_table', (0.0, 0.15, 0.0), 0.0, 0.8)
TABLE_TOP = 0.96 * 0.8
ph('painted_wooden_chair_02', (0.0, 0.95, 0.0), 0.0)
ph('painted_wooden_chair_02', (-0.75, -0.6, 0.0), math.radians(180) + 0.2)
ph('painted_wooden_stool', (1.3, -1.4, 0.0), 0.5)
ph('painted_wooden_cabinet', (2.2, 0.3, 0.0), math.radians(-90))
ph('painted_wooden_shelves', (-2.25, -0.6, 0.0), math.radians(90))
ph('Shelf_01', (-1.2, 2.12, 0.0), math.radians(180), 0.9)
ph('vintage_electric_kettle', (2.2, -0.15, 1.18), 0.3)
ph('wall_clock', (-1.4, -RD / 2 + 0.1, 2.05), 0.0)
ph('potted_plant_02', (-2.05, 1.65, 0.0), 0.0)
ph('wooden_cutting_board', (2.25, 0.75, 1.18), 0.4)
ph('brass_pot_01', (-2.2, -0.9, 1.12), 0.0)
ph('metal_jug', (-2.2, -0.35, 1.12), 0.0)
ph('mantel_clock_01', (-2.2, -0.6, 0.55), 0.0)
ph('wooden_crate_01', (1.8, 1.75, 0.0), 0.2)
ph('ceramic_vase_03', (-1.4, 2.0, 1.18), 0.0)
ph('book_encyclopedia_set_01', (-1.5, 2.05, 0.78), math.radians(180), 0.9)
ph('vintage_radio_transceiver', (-1.0, 2.0, 1.18), math.radians(180), 0.8)
ph('tea_set_01', (0.35, -0.05, TABLE_TOP), 0.0, 0.8)
ph('wooden_bowl_01', (-0.45, 0.2, TABLE_TOP), 0.0)
ph('food_apple_01', (-0.47, 0.18, TABLE_TOP + 0.03), 0.0)
ph('food_apple_01', (-0.40, 0.24, TABLE_TOP + 0.03), 1.0)
ph('bananas', (-0.5, 0.25, TABLE_TOP + 0.05), 0.6, 0.9)
ph('jug_01', (0.75, 0.35, TABLE_TOP), 2.0)
ph('binder_notebook', (-0.1, 0.45, TABLE_TOP), 0.3)
ph('plastic_thermos', (2.0, 0.05, 1.18), 0.0)
ph('wicker_basket_01', (-2.0, 1.0, 0.0), 0.0)
ph('cardboard_box_01', (1.4, 1.75, 0.0), 0.3)
PHOTO = ph('hanging_picture_frame_02', (1.35, RD / 2 - 0.08, 1.7), 0.0, 0.55)
# dish rack with 6 plates on the counter (procedural ceramic + wood)
M_PLATE = mat_basic('Plate', '#F1EEE6', 0.15, coat=0.6)
M_RACKW = pbr('RackWood', f'{PH}/wood_floor_worn', scale=2.0)
RACK = bpy.data.objects.new('DishRack', None); C_INT.objects.link(RACK); RACK.location = K + Vector((2.15, 0.35, 1.18))
for i, (dx, sz) in enumerate(((-0.16, 0.012), (0.16, 0.012))):
    b = box('RackSide%d' % i, (0.015, 0.25, 0.09), Vector((dx, 0, 0.045)), M_RACKW, bev=0.003); b.parent = RACK
for j in range(7):
    b = box('RackBar%d' % j, (0.33, 0.008, 0.008), Vector((0, -0.11 + j * 0.037, 0.07)), M_RACKW); b.parent = RACK
PLATES = []
for j in range(6):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=0.12, radius2=0.09, depth=0.014)
    me = bpy.data.meshes.new('Plate'); bm.to_mesh(me); bm.free(); me.materials.append(M_PLATE)
    for pp in me.polygons: pp.use_smooth = True
    pl = bpy.data.objects.new('Plate%d' % j, me); C_INT.objects.link(pl); pl.parent = RACK
    pl.location = (0, -0.092 + j * 0.037, 0.125); pl.rotation_euler = (math.radians(90 - 8), 0, 0)
    bevel_all(pl, 0.003, 2); PLATES.append(pl)
# pendant bulb + its light
bulb = ph('lightbulb_01', (0, 0.15, 2.05), 0.0, 1.4)
cord = box('BulbCord', (0.008, 0.008, 0.7), K + Vector((0, 0.15, 2.45)), mat_basic('Cord', '#1a1a1a', 0.6))
sc['K'] = list(K)

sc['HOUSE'] = HOUSE.name
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SET_SAVED', OUT)
