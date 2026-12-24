# exec'd from film.py. ONE set: a 4.4 x 3 m excavation trench (floor z=0, ground z=GZ) in Roman ruins, the dolium at the origin.
# World: jar at (0,0); camera side = -Y. Everything with y<0 that would block the cut-away section is split into *_F objects
# (collection FRONT) so the section beats (S10-S11) can hide it. Aqua world, no clouds.
import bmesh
C_SET = coll('SET'); C_FRONT = coll('FRONT'); C_JAR = coll('JAR'); C_EVID = coll('EVIDENCE')
GZ = 1.6                                  # modern ground level (trench depth)
TX0, TX1, TY0, TY1 = -2.6, 2.6, -3.2, 1.5  # trench footprint
JH = 1.40                                  # jar height (rim top)

# ------------------------------------------------------------------ materials
M_SOIL = pbr('Soil', os.path.join(PH, 'excavated_soil_wall'), scale=0.8, tint='#E0B080', tint_fac=0.25, bump=0.6, coord='Object', bright=1.25)
M_DIRT = pbr('Dirt', os.path.join(PH, 'brown_mud_dry'), scale=0.7, tint='#E8C49A', tint_fac=0.3, bump=0.4, coord='Object', bright=1.3)
M_GROUND = pbr('Ground', os.path.join(PH, 'dirt_floor'), scale=0.35, tint='#D9B98A', tint_fac=0.3, bump=0.4, coord='Object', bright=1.25)
M_MOSAIC = pbr('Mosaic', os.path.join(PH, 'old_mosaic_floor'), scale=0.6, bump=0.4, coord='Object', bright=1.25)
M_BRICK = pbr('Brick', os.path.join(PH, 'castle_brick_02_red'), scale=0.9, bump=0.6, coord='Object', bright=1.2)
M_STONE = pbr('Stone', os.path.join(PH, 'large_sandstone_blocks'), scale=0.6, tint='#F2DDB8', tint_fac=0.2, bump=0.6, coord='Object', bright=1.25)
M_PLASTER = pbr('Plaster', os.path.join(PH, 'red_plaster_weathered'), scale=0.7, bump=0.4, coord='Object', bright=1.15)
M_TILE = pbr('NewTile', os.path.join(PH, 'terracotta_floor_tiles'), scale=0.8, bump=0.4, coord='Object', bright=1.2)
M_BURN = pbr('Burnt', os.path.join(PH, 'burned_ground_01'), scale=0.8, bump=0.5, coord='Object', bright=1.0)
def soot_mat(base, name):
    """base material darkened by a noise-masked soot layer (the blackened walls)"""
    m = base.copy(); m.name = name; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    src = P.inputs['Base Color'].links[0].from_socket
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 8
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    gz = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], gz.inputs[0])
    mth = N.new('ShaderNodeMath'); mth.operation = 'ADD'; L.new(nz.outputs['Fac'], mth.inputs[0]); L.new(gz.outputs['Z'], mth.inputs[1])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.55; cr.color_ramp.elements[1].position = 0.95
    cr.color_ramp.elements[0].color = (0, 0, 0, 1); cr.color_ramp.elements[1].color = (1, 1, 1, 1); L.new(mth.outputs[0], cr.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'
    L.new(cr.outputs['Color'], mx.inputs['Factor']); mx.inputs[6].default_value = (*srgb('#1E1714'), 1); L.new(src, mx.inputs[7])
    L.new(mx.outputs[2], P.inputs['Base Color'])
    return m
M_BRICK_SOOT = soot_mat(M_BRICK, 'Brick_Soot'); M_STONE_SOOT = soot_mat(M_STONE, 'Stone_Soot')

def clay_mat(name, hexc, fac=0.75):
    m = pbr(name, os.path.join(PH, 'clay_plaster'), scale=1.2, tint=hexc, tint_fac=fac, bump=0.35, coord='Object', bright=1.25)
    N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']; P.inputs['Roughness'].default_value = 0.7
    src = P.inputs['Base Color'].links[0].from_socket
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sx.inputs[0])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 4.0; nz.inputs['Detail'].default_value = 10; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; L.new(nz.outputs['Fac'], ad.inputs[0]); ad.inputs[1].default_value = 0.6; L.new(sx.outputs['Z'], ad.inputs[2])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[1].position = 0.75
    cr.color_ramp.elements[0].color = (1, 1, 1, 1); cr.color_ramp.elements[1].color = (0, 0, 0, 1); L.new(ad.outputs[0], cr.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(cr.outputs['Color'], mx.inputs['Factor']); L.new(src, mx.inputs[6]); mx.inputs[7].default_value = (*srgb('#8A6A4A'), 1)
    n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 14.0; n2.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], n2.inputs['Vector'])
    c2 = N.new('ShaderNodeValToRGB'); c2.color_ramp.elements[0].position = 0.45; c2.color_ramp.elements[1].position = 0.7
    c2.color_ramp.elements[0].color = (0.72, 0.72, 0.72, 1); c2.color_ramp.elements[1].color = (1, 1, 1, 1); L.new(n2.outputs['Fac'], c2.inputs[0])
    mu = N.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs['Factor'].default_value = 1.0
    L.new(mx.outputs[2], mu.inputs[6]); L.new(c2.outputs['Color'], mu.inputs[7]); L.new(mu.outputs[2], P.inputs['Base Color'])
    nm = [n for n in N if n.type == 'NORMAL_MAP']
    if nm: nm[0].inputs['Strength'].default_value = 0.8
    return m
M_CLAY = clay_mat('Terracotta', '#D9824A', 0.6)
M_CLAY_IN = clay_mat('TerracottaIn', '#9A4A26', 0.85)
M_CLAY_CUT = clay_mat('TerracottaCut', '#E8955E', 0.7)
M_WOOD = mat_basic('CrateWood', '#B98552', rough=0.65)
M_BONE = mat_basic('Bone', '#EFE3C8', rough=0.55)
M_ASH = mat_basic('Ash', '#6E6A66', rough=0.95)

# ------------------------------------------------------------------ helpers
def box(name, x0, x1, y0, y1, z0, z1, mat, coll_=C_SET, bev=0.0):
    me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me); coll_.objects.link(o)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = V(((v.co.x + 0.5) * (x1 - x0) + x0, (v.co.y + 0.5) * (y1 - y0) + y0, (v.co.z + 0.5) * (z1 - z0) + z0))
    bm.to_mesh(me); bm.free(); me.materials.append(mat)
    if bev: bevel_all(o, bev, 2)
    return o
def box_split(name, x0, x1, y0, y1, z0, z1, mat, bev=0.0):
    """box split at y=0: the y<0 part goes to FRONT (hidden in the section beats)"""
    out = []
    if y0 < 0: out.append(box(name + '_F', x0, x1, y0, min(y1, 0), z0, z1, mat, C_FRONT, bev))
    if y1 > 0: out.append(box(name, x0, x1, max(y0, 0), y1, z0, z1, mat, C_SET, bev))
    return out
def rough_top(o, amp=0.12, seed=1):
    """break the top edge of a wall box (ruined masonry): subdivide + displace only the top vertices downward"""
    sd = o.modifiers.new('Sub', 'SUBSURF'); sd.subdivision_type = 'SIMPLE'; sd.levels = sd.render_levels = 4
    vg = o.vertex_groups.new(name='top'); zt = max(v.co.z for v in o.data.vertices)
    tx = bpy.data.textures.new(o.name + '_t', 'CLOUDS'); tx.noise_scale = 0.25; tx.noise_depth = 2
    d = o.modifiers.new('Top', 'DISPLACE'); d.texture = tx; d.direction = 'Z'; d.strength = -amp; d.mid_level = 0.0; d.texture_coords = 'GLOBAL'
    # mask: only geometry near the top moves (uses a vertex-weight proximity on z via a gradient texture)
    gt = bpy.data.textures.new(o.name + '_g', 'BLEND'); gt.progression = 'LINEAR'
    return o

def lathe(name, prof, a0, a1, segs, coll_, mats, cap=True):
    """closed (r,z) profile spun from angle a0 to a1 (radians). cap=True closes the two cut ends with the profile polygon
    (material index 2 = the cut face). mats = [outer/inner, cut]."""
    me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me); coll_.objects.link(o)
    bm = bmesh.new(); rings = []; full = abs(a1 - a0) >= 2 * math.pi - 1e-6
    n = segs if full else segs + 1
    for i in range(n):
        a = a0 + (a1 - a0) * i / segs
        rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in prof])
    P = len(prof)
    for i in range(segs):
        A = rings[i]; B = rings[(i + 1) % n] if full else rings[i + 1]
        for j in range(P):
            k = (j + 1) % P
            try:
                f = bm.faces.new((A[j], B[j], B[k], A[k])); f.smooth = True
            except ValueError: pass
    if cap and not full:
        for R, rev in ((rings[0], True), (rings[-1], False)):
            try:
                f = bm.faces.new(list(reversed(R)) if rev else R); f.material_index = 1; f.smooth = False
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.003)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    return o

# ------------------------------------------------------------------ ground block + trench
box('Ground_Under', -7, 7, 0, 7, -2.4, -0.03, M_SOIL)                        # under the trench floor (back) - its front face is the section base
box('Ground_Under_F', -7, 7, -7, 0, -2.4, -0.03, M_SOIL, C_FRONT)
for nm, a in (('Trench_L', (-7, TX0, -7, 7)), ('Trench_R', (TX1, 7, -7, 7)), ('Trench_B', (TX0, TX1, TY1, 7)), ('Trench_Fr', (TX0, TX1, -7, TY0))):
    box_split(nm, a[0], a[1], a[2], a[3], 0, GZ, M_SOIL)
# grass-less dry ground skin on top (so the top read is earth, not the soil-wall texture)
for nm, a in (('Top_L', (-7, TX0, -7, 7)), ('Top_R', (TX1, 7, -7, 7)), ('Top_B', (TX0, TX1, TY1, 7)), ('Top_Fr', (TX0, TX1, -7, TY0))):
    box_split(nm, a[0], a[1], a[2], a[3], GZ - 0.002, GZ + 0.01, M_GROUND)
# trench floor: dirt with a mosaic panel around the jar
FLOOR = box_split('Floor', TX0, TX1, TY0, TY1, -0.03, 0.0, M_DIRT)
MOS = box_split('Mosaic', -1.5, 1.1, -1.2, 1.0, 0.0, 0.012, M_MOSAIC)
for o in MOS:
    bv = o.modifiers.new('Bev', 'BEVEL'); bv.width = 0.006

# ------------------------------------------------------------------ Roman walls (stone with brick bands), ruin height, inside the trench
WALLS = []
def wall(name, x0, x1, y0, y1, h, soot=False, band=True):
    ms = M_STONE_SOOT if soot else M_STONE; mb = M_BRICK_SOOT if soot else M_BRICK
    parts = []
    z = 0.0; k = 0
    for hh, mm in ((0.35, ms), (0.12, mb), (0.30, ms), (0.12, mb), (0.5, ms)):
        if z >= h: break
        top = min(h, z + hh)
        parts += box_split(f'{name}_{k}', x0, x1, y0, y1, z, top, mm, 0.01); z = top; k += 1
    WALLS.extend(parts); return parts
WB = wall('WallBack', -2.15, 2.15, 1.22, 1.50, 1.05, soot=True)      # the blackened wall behind the jar
WL = wall('WallLeft', -2.20, -1.92, -1.55, 1.22, 0.80, soot=True)
WR = wall('WallRight', 1.92, 2.20, -0.9, 1.22, 1.0, soot=True)
# broken top courses: a few loose blocks on the wall tops
for i, (x, y, z, s) in enumerate([(-1.6, 1.36, 1.05, 0.22), (-0.9, 1.33, 1.05, 0.18), (1.3, 1.38, 1.05, 0.25), (-2.06, 0.5, 0.8, 0.2), (2.05, 0.6, 0.62, 0.2)]):
    b = box(f'Loose_{i}', x - s, x + s * 0.7, y - 0.12, y + 0.12, z, z + 0.14, M_STONE_SOOT if i < 4 else M_STONE, C_SET, 0.015)
    b.rotation_euler.z = math.radians(rnd.uniform(-8, 8))
# plaster remnant (red) on the back wall, a turret stump (round) at the back-left corner on the rim
pl = box('PlasterPatch', 0.55, 1.6, 1.215, 1.225, 0.15, 0.85, M_PLASTER)
tur = lathe('TurretStump', [(0.001, GZ), (0.85, GZ), (0.85, GZ + 1.1), (0.001, GZ + 1.1)], 0, 2 * math.pi, 40, C_SET, [M_STONE_SOOT], cap=False)
tur.location = (-3.3, 2.6, 0)
# broken columns on the rim (fluted, lathe + displacement)
def column(name, loc, h):
    c = lathe(name, [(0.001, 0), (0.30, 0), (0.30, 0.12), (0.22, 0.16), (0.21, h), (0.001, h)], 0, 2 * math.pi, 48, C_SET, [M_STONE], cap=False)
    c.location = loc; c.data.polygons.foreach_set('use_smooth', [True] * len(c.data.polygons)); return c
column('Column_1', (2.9, 2.2, GZ), 1.5); column('Column_2', (-1.2, 3.1, GZ), 2.2); column('Column_3', (3.6, -0.6, GZ), 0.9)
col_fallen = column('Column_Fallen', (0, 0, 0), 1.6); col_fallen.rotation_euler = (0, math.radians(90), math.radians(20)); col_fallen.location = (2.6, 3.6, GZ + 0.2)

# ------------------------------------------------------------------ the dolium (two halves: back always, front hidden in the section beats)
JP = [(0.001, 0.0), (0.30, 0.0), (0.46, 0.08), (0.58, 0.32), (0.63, 0.62), (0.60, 0.90), (0.52, 1.12), (0.42, 1.27), (0.38, 1.32),
      (0.41, 1.36), (0.44, 1.40), (0.37, 1.40), (0.335, 1.33), (0.38, 1.26), (0.475, 1.12), (0.555, 0.90), (0.585, 0.62), (0.535, 0.33),
      (0.42, 0.12), (0.26, 0.05), (0.001, 0.05)]
JAR_B = lathe('Jar_Back', JP, 0, math.pi, 48, C_JAR, [M_CLAY, M_CLAY_CUT])
JAR_F = lathe('Jar_Front', JP, math.pi, 2 * math.pi, 48, C_JAR, [M_CLAY, M_CLAY_CUT])
def inner_faces_mat(o):
    """faces whose centre is inside the wall's inner surface get the darker inner material (index 2)"""
    o.data.materials.append(M_CLAY_IN)
    for p in o.data.polygons:
        if p.material_index == 1: continue
        c = p.center; r = math.hypot(c.x, c.y)
        nr = V((p.normal.x, p.normal.y)); rr = V((c.x, c.y))
        if rr.length > 1e-4 and nr.dot(rr.normalized()) < -0.2: p.material_index = 2
        if c.z < 0.06 and p.normal.z > 0.5: p.material_index = 2
inner_faces_mat(JAR_B); inner_faces_mat(JAR_F)
# solid proxy for booleans (outer profile, full 360)
OUTER = [p for p in JP[:11]] + [(0.001, 1.40)]
JAR_SOLID = lathe('Jar_Solid', OUTER, 0, 2 * math.pi, 48, C_JAR, [M_CLAY], cap=False)
JAR_SOLID.hide_render = True; JAR_SOLID.hide_viewport = True; JAR_SOLID.display_type = 'WIRE'
# lid (operculum): disc with a knob
LID = lathe('Lid', [(0.001, 0), (0.46, 0), (0.465, 0.035), (0.42, 0.055), (0.08, 0.075), (0.07, 0.12), (0.001, 0.13)], 0, 2 * math.pi, 40, C_JAR, [M_CLAY], cap=False)
LID.location = (0, 0, JH)
# soil mound burying the jar in the hook (lowers f190-260)
mound = lathe('SoilMound', [(0.45, 0.0), (0.45, 0.80), (0.58, 0.79), (0.67, 0.60), (0.74, 0.30), (0.82, 0.0)], 0, 2 * math.pi, 64, C_SET, [M_DIRT], cap=False)
mound.modifiers.new('Sub', 'SUBSURF').levels = 1
tx = bpy.data.textures.new('mound_n', 'CLOUDS'); tx.noise_scale = 0.12
dm = mound.modifiers.new('Disp', 'DISPLACE'); dm.texture = tx; dm.strength = 0.05; dm.texture_coords = 'GLOBAL'
mound.data.polygons.foreach_set('use_smooth', [True] * len(mound.data.polygons))
# the jar breaks through the mound: boolean out the jar volume
mound.location.z = 0.0
for f, z in ((1, 0.0), (190, 0.0), (262, -0.80)):
    mound.location.z = z; mound.keyframe_insert('location', index=2, frame=f)

# ------------------------------------------------------------------ broken sister dolium (S3): back half only, stained bands inside
SIS = lathe('SisterJar', JP, 0, math.pi, 40, C_SET, [M_CLAY, M_CLAY_CUT])
def stain_mat():
    m = M_CLAY_IN.copy(); m.name = 'TerracottaStain'; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    src = P.inputs['Base Color'].links[0].from_socket
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sx.inputs[0])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; L.new(nz.outputs['Fac'], ad.inputs[0]); ad.inputs[1].default_value = 0.05
    L.new(sx.outputs['Z'], ad.inputs[2])
    cr = N.new('ShaderNodeValToRGB'); E = cr.color_ramp.elements; cr.color_ramp.interpolation = 'EASE'
    E[0].position = 0.0; E[0].color = (0, 0, 0, 0)
    E[1].position = 1.0; E[1].color = (0, 0, 0, 0)
    for pos, col in ((0.12, (0, 0, 0, 0)), (0.18, (*srgb('#3A1626'), 1)), (0.50, (*srgb('#4A1E2E'), 1)), (0.56, (0, 0, 0, 0)),
                     (0.62, (0, 0, 0, 0)), (0.66, (*srgb('#A87A2A'), 1)), (0.76, (*srgb('#9A6E22'), 1)), (0.80, (0, 0, 0, 0))):
        e = E.new(pos); e.color = col
    L.new(ad.outputs[0], cr.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(cr.outputs['Alpha'], mx.inputs['Factor']); L.new(src, mx.inputs[6]); L.new(cr.outputs['Color'], mx.inputs[7])
    L.new(mx.outputs[2], P.inputs['Base Color'])
    return m
SIS.data.materials.append(stain_mat()); link_to(SIS, C_FRONT)
for p in SIS.data.polygons:
    if p.material_index == 1: continue
    c = p.center; rr = V((c.x, c.y))
    if rr.length > 1e-4 and V((p.normal.x, p.normal.y)).dot(rr.normalized()) < -0.2: p.material_index = 2
SIS.scale = (0.60, 0.60, 0.60); SIS.location = (1.50, -0.95, 0); SIS.rotation_euler.z = math.radians(-10)   # open side faces -Y (camera)
# a broken-off shard leaning against it, olive pits on the shard
SHARD = lathe('Shard', JP[2:7] + [(p[0] - 0.045, p[1]) for p in reversed(JP[2:7])], math.radians(10), math.radians(70), 10, C_SET, [M_CLAY, M_CLAY_CUT])
link_to(SHARD, C_FRONT); SHARD.scale = (0.72, 0.72, 0.72); SHARD.location = (0.70, -1.45, -0.05); SHARD.rotation_euler = (math.radians(-60), 0, math.radians(200))
M_PIT = mat_basic('OlivePit', '#6B4A2A', rough=0.6)
for i in range(5):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.012, segments=12, ring_count=8, location=(0.95 + 0.03 * i, -1.42 + 0.02 * (i % 2), 0.02))
    pit = bpy.context.object; pit.name = f'OlivePit_{i}'; pit.scale = (1.0, 0.65, 0.6); link_to(pit, C_FRONT); pit.data.materials.append(M_PIT)

# ------------------------------------------------------------------ evidence: melted glass, burnt bones (near the left/back wall, at MAIN's feet in S5)
M_GLASS = bpy.data.materials.new('MeltedGlass'); M_GLASS.use_nodes = True; Pg = M_GLASS.node_tree.nodes['Principled BSDF']
Pg.inputs['Base Color'].default_value = (*srgb('#2F7A5A'), 1); Pg.inputs['Roughness'].default_value = 0.04
Pg.inputs['Transmission Weight'].default_value = 0.5; Pg.inputs['IOR'].default_value = 1.45; Pg.inputs['Coat Weight'].default_value = 0.6
Pg.inputs['Emission Color'].default_value = (*srgb('#3DDC9A'), 1); Pg.inputs['Emission Strength'].default_value = 0.12
GLASS_P = V((0.25, -1.05, 0.0))
GLASS = bpy.data.objects.new('MeltedGlass', bpy.data.meshes.new('MeltedGlass')); C_EVID.objects.link(GLASS); GLASS.location = GLASS_P
bm = bmesh.new()
for (x, y, z, r) in [(0, 0, 0.0, 0.15), (0.15, 0.05, 0.0, 0.10), (-0.12, 0.08, 0.0, 0.085), (0.25, -0.07, 0.0, 0.06), (0.03, -0.13, 0.0, 0.07), (-0.2, -0.05, 0.0, 0.05)]:
    g = bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=r)
    for v in g['verts']: v.co = V((v.co.x + x, v.co.y + y, max(0.0, v.co.z) * 0.35 + z))
bm.to_mesh(GLASS.data); bm.free(); GLASS.data.materials.append(M_GLASS)
rm = GLASS.modifiers.new('Remesh', 'REMESH'); rm.mode = 'SMOOTH'; rm.octree_depth = 6; rm.use_smooth_shade = True
GLASS.modifiers.new('Sub', 'SUBSURF').levels = 1; GLASS.scale = (0.55, 0.55, 0.45)
BONES_P = V((-1.35, 0.20, 0.0))
broot, bms = import_glb(os.path.join(SF, 'bones_ww.glb'), C_EVID, 'BurntBones', target_size=0.80)
broot.location += BONES_P; broot.rotation_euler.z = math.radians(30)
M_CHAR = mat_basic('CharredBone', '#3A2418', rough=0.6)
nzc = M_CHAR.node_tree.nodes; P_ = nzc['Principled BSDF']
tcn = nzc.new('ShaderNodeTexNoise'); tcn.inputs['Scale'].default_value = 25
crr = nzc.new('ShaderNodeValToRGB'); crr.color_ramp.elements[0].color = (*srgb('#2A1A10'), 1); crr.color_ramp.elements[1].color = (*srgb('#D2AE84'), 1)
M_CHAR.node_tree.links.new(tcn.outputs['Fac'], crr.inputs[0]); M_CHAR.node_tree.links.new(crr.outputs['Color'], P_.inputs['Base Color'])
for o in bms:
    o.data.materials.clear(); o.data.materials.append(M_CHAR)
# a charred jaw / long bone from the skull pack would be heavy; two extra procedural long bones
for i, (x, y, a) in enumerate([(-1.05, 0.55, 40), (-1.55, -0.15, -25)]):
    c = lathe(f'LongBone_{i}', [(0.001, -0.16), (0.03, -0.155), (0.022, -0.12), (0.015, 0), (0.022, 0.12), (0.032, 0.155), (0.001, 0.16)], 0, 2 * math.pi, 16, C_EVID, [M_CHAR], cap=False)
    c.rotation_euler = (math.radians(90), 0, math.radians(a)); c.location = (x, y, 0.03)
    c.data.polygons.foreach_set('use_smooth', [True] * len(c.data.polygons))
for o in C_EVID.all_objects:
    if o.type == 'MESH' and o.parent is None and o.name.startswith('LongBone'):
        pass

# ------------------------------------------------------------------ finds crate with the DA KRAS FILMS stencil (on the rim, upper right in S1/S2)
CRATE = box('FindsCrate', 0.55, 1.15, 1.60, 1.95, GZ, GZ + 0.34, M_WOOD, C_SET, 0.012)
logo_img = bpy.data.images.load(os.path.join(BRAND, 'DaKrasFilms_logo_dark.png'))
M_LOGO = bpy.data.materials.new('CrateLogo'); M_LOGO.use_nodes = True; Nl = M_LOGO.node_tree.nodes; Ll = M_LOGO.node_tree.links
tl = Nl.new('ShaderNodeTexImage'); tl.image = logo_img; Pl = Nl['Principled BSDF']; Pl.inputs['Roughness'].default_value = 0.6
mxl = Nl.new('ShaderNodeMix'); mxl.data_type = 'RGBA'; mxl.inputs[6].default_value = (*srgb('#B98552'), 1)
Ll.new(tl.outputs['Alpha'], mxl.inputs['Factor']); Ll.new(tl.outputs['Color'], mxl.inputs[7]); Ll.new(mxl.outputs[2], Pl.inputs['Base Color'])
asp = logo_img.size[0] / max(1, logo_img.size[1])
lw = 0.50; lh = lw / asp
bpy.ops.mesh.primitive_plane_add(size=1, location=(0.85, 1.5985, GZ + 0.17), rotation=(math.radians(90), 0, 0))
LOGO = bpy.context.object; LOGO.name = 'CrateLogo'; LOGO.scale = (lw, lh, 1); link_to(LOGO, C_SET); LOGO.data.materials.append(M_LOGO)
# tools on the rim (bucket, sieve) as scale cues: simple lathe bucket
BUCK = lathe('Bucket', [(0.001, 0), (0.13, 0), (0.16, 0.28), (0.15, 0.28), (0.12, 0.01), (0.001, 0.01)], 0, 2 * math.pi, 32, C_SET, [mat_basic('BucketBlack', '#2A2A2E', rough=0.5)], cap=False)
BUCK.location = (-2.6, -0.9, GZ)

for i, (x, y, r, h) in enumerate([(-3.6, -1.5, 1.1, 0.55), (3.9, -2.4, 1.3, 0.7), (4.2, 1.4, 0.9, 0.45), (-4.4, 1.8, 1.4, 0.8)]):
    sp = lathe(f'Spoil_{i}', [(0.001, 0), (r, 0), (r * 0.6, h * 0.6), (r * 0.25, h), (0.001, h * 1.02)], 0, 2 * math.pi, 32, C_SET, [M_DIRT], cap=False)
    sp.location = (x, y, GZ - 0.02); sp.modifiers.new('Sub', 'SUBSURF').levels = 2
    txs = bpy.data.textures.new(f'sp{i}', 'CLOUDS'); txs.noise_scale = 0.3
    ds = sp.modifiers.new('D', 'DISPLACE'); ds.texture = txs; ds.strength = 0.18; ds.texture_coords = 'GLOBAL'
    sp.data.polygons.foreach_set('use_smooth', [True] * len(sp.data.polygons))
    if y < 0: link_to(sp, C_FRONT)
for i, (x0, x1, y0, y1, h) in enumerate([(-6.5, -3.0, 3.2, 3.5, 0.9), (3.1, 6.0, 3.0, 3.3, 0.6), (3.0, 3.3, -1.0, 3.0, 0.5), (-5.5, -5.2, -4.0, 1.0, 0.7)]):
    for o in wall(f'RimWall{i}', x0, x1, y0, y1, h): o.location.z = GZ
# ------------------------------------------------------------------ light, world, colour (aqua world, no clouds)
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
Nw = w.node_tree.nodes; Lw = w.node_tree.links; bg = Nw['Background']
tcw = Nw.new('ShaderNodeTexCoord'); sxw = Nw.new('ShaderNodeSeparateXYZ'); Lw.new(tcw.outputs['Generated'], sxw.inputs[0])
crw = Nw.new('ShaderNodeValToRGB'); crw.color_ramp.elements[0].position = 0.0; crw.color_ramp.elements[0].color = (*srgb('#B8E4E8'), 1)
crw.color_ramp.elements[1].position = 0.55; crw.color_ramp.elements[1].color = (*srgb('#2CD3D9'), 1)
Lw.new(sxw.outputs['Z'], crw.inputs[0]); Lw.new(crw.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.0
def light(name, kind, loc, rot, energy, col, size=None, coll_=C_SET):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = srgb(col)
    if size and kind == 'AREA': l.shape = 'RECTANGLE'; l.size, l.size_y = size
    if size and kind == 'SUN': l.angle = math.radians(size)
    if size and kind in ('POINT', 'SPOT'): l.shadow_soft_size = size
    o = bpy.data.objects.new(name, l); coll_.objects.link(o); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]
    return o
SUN = light('Sun', 'SUN', (0, 0, 6), (38, 0, -35), 4.2, '#FFE6C2', size=1.5)
FILL = light('Fill_Sky', 'AREA', (0.4, -3.2, 3.2), (55, 0, 0), 420, '#BFF2F6', size=(4.0, 3.0))
light('Fill_Trench', 'AREA', (0.0, 0.2, 2.9), (0, 0, 0), 260, '#FFF2DE', size=(3.8, 2.6))
JARIN = light('Jar_Inner', 'POINT', (0.0, 0.0, 0.95), (0, 0, 0), 9.0, '#FFE8C8', size=0.15, coll_=C_JAR)   # lifts the bones inside the jar
vs = sc.view_settings; vs.view_transform = 'AgX'; vs.look = 'AgX - Punchy'; vs.exposure = 0.55
sc.cycles.samples = 64; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.04
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6
sc.cycles.transparent_max_bounces = 12; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.render.use_simplify = True; sc.cycles.texture_limit_render = '2048'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.use_persistent_data = True
ng_ = bpy.data.node_groups.new('Grade', 'CompositorNodeTree'); sc.compositing_node_group = ng_
ng_.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
rl_ = ng_.nodes.new('CompositorNodeRLayers'); go_ = ng_.nodes.new('NodeGroupOutput')
hs_ = ng_.nodes.new('CompositorNodeHueSat'); hs_.name = 'GRADE_SAT'; hs_.inputs['Saturation'].default_value = 1.12
bc_ = ng_.nodes.new('CompositorNodeBrightContrast'); bc_.name = 'GRADE_BC'; bc_.inputs['Brightness'].default_value = 3.0; bc_.inputs['Contrast'].default_value = 24.0
ng_.links.new(rl_.outputs['Image'], hs_.inputs['Image']); ng_.links.new(hs_.outputs[0], bc_.inputs['Image']); ng_.links.new(bc_.outputs[0], go_.inputs[0])
sc.render.use_compositing = True; sc.render.compositor_device = 'CPU'
print('SET_DONE')
