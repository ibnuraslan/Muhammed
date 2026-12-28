# exec'd from film.py: world, the print hall (5 zones), the yard, the floor map, the field. Static set only.
C_SET = coll('SET'); C_LIB = coll('LIB'); C_YARD = coll('YARD'); C_FIELD = coll('FIELD'); C_MAP = coll('MAP'); C_PROP = coll('PROPS')
# ---------------------------------------------------------------- layout constants (metres)
X0, X1, Y0, Y1, HH = -20.0, 20.0, -14.0, 14.0, 8.0
DX0, DX1, DH = -11.0, -6.0, 4.6               # dock door in the north wall
DXC = (DX0 + DX1) / 2
BW0, BW1, BWH = -7.0, 7.0, 6.0                # back roll-up section of the west wall (y range, height)
DESK = V((-18.6, 0.0, 0.0)); DESK_TOP = 0.76
SEAT = V((-17.72, 0.0, 0.0))                  # MAIN's chair (he faces -X at the desk)
PRINTER_P = V((-18.55, 1.30, 0.0))
TOWER_P = V((-17.95, 1.30, 0.0))
SCALE_P = V((-12.0, -1.0, 0.0)); SCALE_TOP = 0.14
BOARD_P = V((DXC, Y1 - 0.18, 6.35))
MAP_X0, MAP_X1, MAP_Y0, MAP_Y1 = 1.0, 17.0, -10.0, 10.0
FIELD_X = X0 - 0.5

def mesh_obj(name, bm, mat, coll_, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if mat: me.materials.append(mat)
    o = OB.new(name, me); coll_.objects.link(o); o.location = loc; return o

def box(name, size, loc, mat, coll_=None, bev=0.0, uvs=1.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    uvl = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        n = f.normal
        for lp in f.loops:
            co = lp.vert.co + V(loc)
            uv = (co.y, co.z) if abs(n.x) > 0.5 else ((co.x, co.z) if abs(n.y) > 0.5 else (co.x, co.y))
            lp[uvl].uv = (uv[0] * uvs, uv[1] * uvs)
    o = mesh_obj(name, bm, mat, coll_ or C_SET, loc)
    if bev: bevel_all(o, bev, 2)
    return o

def cyl(name, r, h, loc, mat, coll_=None, seg=24, axis='Z', bev=0.0):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h)
    if axis == 'X': bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(math.pi / 2, 3, 'Y'))
    if axis == 'Y': bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(math.pi / 2, 3, 'X'))
    o = mesh_obj(name, bm, mat, coll_ or C_SET, loc)
    for p in o.data.polygons: p.use_smooth = True
    if bev: bevel_all(o, bev, 2)
    return o

def plane(name, w, h, loc, mat, coll_=None, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bmesh.ops.scale(bm, vec=(w, h, 1), verts=bm.verts)
    uvl = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        for lp in f.loops: lp[uvl].uv = (lp.vert.co.x / w + 0.5, lp.vert.co.y / h + 0.5)
    o = mesh_obj(name, bm, mat, coll_ or C_SET, loc); o.rotation_euler = rot; return o

def img_mat(name, path, rough=0.5, emit=0.0, alpha=False, interp='Linear'):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True); t.interpolation = interp; t.name = 'IMG'
    L.new(t.outputs['Color'], P.inputs['Base Color']); P.inputs['Roughness'].default_value = rough
    if emit:
        L.new(t.outputs['Color'], P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value = emit
    if alpha: L.new(t.outputs['Alpha'], P.inputs['Alpha'])
    return m

def append_ph(asset, coll_, loc, rz=0.0, scale=1.0, res='1k'):
    p = os.path.join(PH, asset, f'{asset}_{res}.blend')
    with bpy.data.libraries.load(p, link=False) as (src, dst):
        dst.objects = list(src.objects)
    out = []
    for o in dst.objects:
        if o is None: continue
        if o.type not in ('MESH', 'EMPTY') or o.hide_render:
            bpy.data.objects.remove(o); continue
        coll_.objects.link(o); out.append(o)
    piv = OB.new(asset + '_PIV', None); coll_.objects.link(piv)
    for o in out:
        if o.parent is None: o.parent = piv
    piv.location = V(loc); piv.rotation_euler = (0, 0, rz); piv.scale = (scale, scale, scale)
    return piv

def glb_mesh(file, name, size, coll_, axis='max'):
    r, m = import_glb(f'{SF}/{file}', coll_, name + 'Import', target_size=size, axis=axis)
    o = bake_root(r, coll_, name)
    vl.update()
    mnz = min((o.matrix_world @ v.co).z for v in o.data.vertices)
    o.location.z -= mnz
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); vl.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.location = (0, 0, 0)
    return o

def text_obj(name, body, size, loc, rot, mat, coll_=None, align='CENTER', extrude=0.0):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'
    cu.font = FONT; cu.extrude = extrude
    o = OB.new(name, cu); (coll_ or C_SET).objects.link(o); o.location = loc; o.rotation_euler = rot
    cu.materials.append(mat); return o

FONT = bpy.data.fonts.load(FONT_P)

def gn_instancer(name, pts, source, coll_, collection=False):
    """ONE object that instances `source` (an object, or a collection whose children are picked by 'var') on points
    [(x, y, z, rot_z, var), ...]: thousands of instances, one object to sync (render speed)."""
    me = bpy.data.meshes.new(name); me.from_pydata([p[:3] for p in pts], [], [])
    a_r = me.attributes.new('rotz', 'FLOAT', 'POINT'); a_v = me.attributes.new('var', 'INT', 'POINT')
    for i, p in enumerate(pts): a_r.data[i].value = p[3]; a_v.data[i].value = p[4]
    o = OB.new(name, me); coll_.objects.link(o)
    ng = bpy.data.node_groups.new(name + 'GN', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; L = ng.links; gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    m2p = N.new('GeometryNodeMeshToPoints'); L.new(gi.outputs[0], m2p.inputs['Mesh'])
    iop = N.new('GeometryNodeInstanceOnPoints'); L.new(m2p.outputs[0], iop.inputs['Points'])
    if collection:
        ci = N.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = source
        ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = False
        L.new(ci.outputs[0], iop.inputs['Instance']); iop.inputs['Pick Instance'].default_value = True
        nv = N.new('GeometryNodeInputNamedAttribute'); nv.data_type = 'INT'; nv.inputs['Name'].default_value = 'var'
        L.new(nv.outputs['Attribute'], iop.inputs['Instance Index'])
    else:
        oi = N.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = source; oi.transform_space = 'ORIGINAL'
        L.new(oi.outputs['Geometry'], iop.inputs['Instance'])
    nr = N.new('GeometryNodeInputNamedAttribute'); nr.data_type = 'FLOAT'; nr.inputs['Name'].default_value = 'rotz'
    cx = N.new('ShaderNodeCombineXYZ'); L.new(nr.outputs['Attribute'], cx.inputs['Z'])
    e2r = N.new('FunctionNodeEulerToRotation'); L.new(cx.outputs[0], e2r.inputs[0]); L.new(e2r.outputs[0], iop.inputs['Rotation'])
    L.new(iop.outputs[0], go.inputs[0])
    md = o.modifiers.new('GN', 'NODES'); md.node_group = ng
    return o

# ---------------------------------------------------------------- world: bright partly-cloudy sky + sun
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links; bg = N['Background']
tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); L.new(tc.outputs['Generated'], mp.inputs['Vector'])
mp.inputs['Rotation'].default_value = (0, 0, math.radians(140)); mp.name = 'SkyRot'
te = N.new('ShaderNodeTexEnvironment'); te.image = bpy.data.images.load(f'{PH}/hdri/kloofendal_48d_partly_cloudy_puresky_2k.hdr'); L.new(mp.outputs[0], te.inputs[0])
hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 1.35; L.new(te.outputs[0], hs.inputs['Color'])
# director rule (Dec 24): aqua, cloudless sky as SEEN by the camera; the HDRI still lights the scene (and reflections)
sep_ = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep_.inputs[0])
grd = N.new('ShaderNodeMapRange'); L.new(sep_.outputs['Z'], grd.inputs['Value']); grd.inputs['From Min'].default_value = 0.0; grd.inputs['From Max'].default_value = 0.6
skc = N.new('ShaderNodeMix'); skc.data_type = 'RGBA'; L.new(grd.outputs['Result'], skc.inputs['Factor'])
skc.inputs[6].default_value = (*srgb('#BFF1F4'), 1); skc.inputs[7].default_value = (*srgb('#3FC6D9'), 1)
lp = N.new('ShaderNodeLightPath')
skym = N.new('ShaderNodeMix'); skym.data_type = 'RGBA'; skym.name = 'CameraSky'; L.new(lp.outputs['Is Camera Ray'], skym.inputs['Factor'])
L.new(hs.outputs[0], skym.inputs[6]); L.new(skc.outputs[2], skym.inputs[7])
L.new(skym.outputs[2], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.0
sun = OB.new('Sun', bpy.data.lights.new('Sun', 'SUN')); C_SET.objects.link(sun)
sun.data.energy = 4.2; sun.data.angle = math.radians(2.0); sun.data.color = srgb('#FFF1DC')
sun.rotation_euler = (math.radians(42), 0, math.radians(-150))      # from the south-west, high

# ---------------------------------------------------------------- materials
M_FLOOR = pbr('HallFloor', f'{PH}/concrete_floor_02', scale=0.25, coord='UV', tint='#D8D4CC', tint_fac=0.5, rough_mul=0.75, bright=1.15)
M_WALL = pbr('HallWall', f'{PH}/painted_plaster_wall', scale=0.35, tint='#4FA9B5', tint_fac=1.0, bright=0.95)
M_WALL_OUT = pbr('HallWallOut', f'{PH}/painted_plaster_wall', scale=0.35, tint='#E9E3D6', tint_fac=1.0)
M_CEIL = mat_basic('Ceiling', '#E7EEF0', 0.8)
M_STEEL = mat_basic('Steel', '#8A9399', 0.35, 0.8)
M_YELLOW = mat_basic('SafetyYellow', '#F2C230', 0.45)
M_DARK = mat_basic('DarkPanel', '#1C2328', 0.4)
M_WHITE = mat_basic('WhitePlastic', '#F1F2EE', 0.35)
M_RED = mat_basic('Red', '#D8332F', 0.4)
M_GREENB = mat_basic('GreenBtn', '#2BB673', 0.3, emit=0.6)
M_ASPH = pbr('Asphalt', f'{PH}/asphalt_02', scale=0.12, coord='UV', bright=1.05)
M_GRASS = pbr('Grass', f'{PH}/grass_path_2', scale=0.15, coord='UV', tint='#7FC24A', tint_fac=0.35, bright=1.1)
M_WOOD = pbr('Laminate', f'{PH}/laminate_floor_02', scale=0.5, coord='UV')
M_LEDPANEL = emit_mat('CeilPanel', '#FFFFFF', 4.0)

# ---------------------------------------------------------------- the hall shell
box('Floor', (X1 - X0, Y1 - Y0, 0.2), (0, 0, -0.1), M_FLOOR)
box('Ceiling', (X1 - X0 + 0.6, Y1 - Y0 + 0.6, 0.3), (0, 0, HH + 0.15), M_CEIL)
T = 0.3
box('WallS', (X1 - X0, T, HH), (0, Y0 - T / 2, HH / 2), M_WALL)
box('WallE', (T, Y1 - Y0, HH), (X1 + T / 2, 0, HH / 2), M_WALL)
# north wall with the dock opening
box('WallN_a', (DX0 - X0, T, HH), ((X0 + DX0) / 2, Y1 + T / 2, HH / 2), M_WALL)
box('WallN_b', (X1 - DX1, T, HH), ((DX1 + X1) / 2, Y1 + T / 2, HH / 2), M_WALL)
box('WallN_top', (DX1 - DX0, T, HH - DH), (DXC, Y1 + T / 2, DH + (HH - DH) / 2), M_WALL)
box('WallN_outskin', (X1 - X0 + 0.6, 0.02, HH), (0, Y1 + T + 0.011, HH / 2), M_WALL_OUT).hide_render = True
# west wall with the back roll-up opening
box('WallW_a', (T, BW0 - Y0, HH), (X0 - T / 2, (Y0 + BW0) / 2, HH / 2), M_WALL)
box('WallW_b', (T, Y1 - BW1, HH), (X0 - T / 2, (BW1 + Y1) / 2, HH / 2), M_WALL)
box('WallW_top', (T, BW1 - BW0, HH - BWH), (X0 - T / 2, 0, BWH + (HH - BWH) / 2), M_WALL)
# outside skin of the west wall (seen from the field) + north wall (seen from the yard)
box('WestSkin_a', (0.04, BW0 - Y0 + 6, HH), (X0 - T - 0.02, (Y0 + BW0) / 2 - 3, HH / 2), M_WALL_OUT)
box('WestSkin_b', (0.04, Y1 - BW1 + 6, HH), (X0 - T - 0.02, (BW1 + Y1) / 2 + 3, HH / 2), M_WALL_OUT)
box('WestSkin_top', (0.04, BW1 - BW0, HH - BWH), (X0 - T - 0.02, 0, BWH + (HH - BWH) / 2), M_WALL_OUT)
box('NorthSkin_a', (DX0 - X0 + 6, 0.04, HH), ((X0 + DX0) / 2 - 3, Y1 + T + 0.02, HH / 2), M_WALL_OUT)
box('NorthSkin_b', (X1 - DX1 + 6, 0.04, HH), ((DX1 + X1) / 2 + 3, Y1 + T + 0.02, HH / 2), M_WALL_OUT)
box('NorthSkin_top', (DX1 - DX0, 0.04, HH - DH), (DXC, Y1 + T + 0.02, DH + (HH - DH) / 2), M_WALL_OUT)
box('RoofOut', (X1 - X0 + 12, Y1 - Y0 + 12, 0.3), (0, 0, HH + 0.45), M_WALL_OUT)
# skirting stripe, steel columns, ceiling light panels
for nm, sz, lc in (('StripeS', (X1 - X0, 0.02, 0.35), (0, Y0 + 0.01, 0.6)), ('StripeE', (0.02, Y1 - Y0, 0.35), (X1 - 0.01, 0, 0.6))):
    box(nm, sz, lc, M_YELLOW)
for x in (-2.5, 6.0, 18.0):
    for y in (-13.6, 13.6):
        box(f'Col_{x}_{y}', (0.35, 0.35, HH), (x, y, HH / 2), M_STEEL, bev=0.02)
for i, x in enumerate(range(-16, 20, 6)):
    for j, y in enumerate((-8, 0, 8)):
        p_ = plane(f'CeilPanel_{i}_{j}', 3.2, 1.2, (x, y, HH - 0.02), M_LEDPANEL, rot=(math.pi, 0, 0))
        p_.visible_shadow = False
# big soft area lights under the ceiling (keeps the hall bright, never dark)
for i, (x, y, e) in enumerate(((-15, 0, 900), (-9, -7, 900), (-9, 7, 900), (0, 0, 900), (9, -6, 900), (9, 6, 900), (16, 0, 700))):
    l_ = OB.new(f'HallLight{i}', bpy.data.lights.new(f'HallLight{i}', 'AREA')); C_SET.objects.link(l_)
    l_.data.shape = 'RECTANGLE'; l_.data.size = 6.0; l_.data.size_y = 5.0; l_.data.energy = e; l_.data.color = srgb('#FFF6EA')
    l_.location = (x, y, HH - 0.3)
# safety floor lines (aisles) and zone markings
M_LINE = mat_basic('FloorLine', '#F2C230', 0.5)
for nm, sz, lc in (('Aisle1', (30, 0.10, 0.004), (-5, -2.8, 0.002)), ('Aisle2', (30, 0.10, 0.004), (-5, 2.8, 0.002)),
                   ('Aisle3', (0.10, 12, 0.004), (-2.0, 8.0, 0.002))):
    box(nm, sz, lc, M_LINE)

# ---------------------------------------------------------------- roll-up doors (slatted, keyed open by props.py)
def rollup(name, width, height, axis):
    """slat door whose origin is the TOP (lintel); scale Z = how much is down (1 closed, 0.02 open)."""
    m = bpy.data.materials.new(name + 'M'); m.use_nodes = True; Nn = m.node_tree.nodes; Ln = m.node_tree.links; Pp = Nn['Principled BSDF']
    tcn = Nn.new('ShaderNodeTexCoord'); wv = Nn.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'
    wv.inputs['Scale'].default_value = 3.2; Ln.new(tcn.outputs['Object'], wv.inputs['Vector'])
    cr = Nn.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*srgb('#9AA4AA'), 1); cr.color_ramp.elements[1].color = (*srgb('#D7DDE0'), 1)
    Ln.new(wv.outputs['Fac'], cr.inputs['Fac']); Ln.new(cr.outputs['Color'], Pp.inputs['Base Color']); Pp.inputs['Metallic'].default_value = 0.6
    Pp.inputs['Roughness'].default_value = 0.35
    bp = Nn.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.4; Ln.new(wv.outputs['Fac'], bp.inputs['Height']); Ln.new(bp.outputs['Normal'], Pp.inputs['Normal'])
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=(width, 0.06, height) if axis == 'Y' else (0.06, width, height), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, -height / 2), verts=bm.verts)
    return mesh_obj(name, bm, m, C_SET)
DOCK_DOOR = rollup('DockDoor', DX1 - DX0, DH, 'Y'); DOCK_DOOR.location = (DXC, Y1 + 0.05, DH)
BACK_DOOR = rollup('BackDoor', BW1 - BW0, BWH, 'X'); BACK_DOOR.location = (X0 - 0.05, 0, BWH)
# door frames
for nm, sz, lc in (('DockFrameL', (0.25, 0.4, DH), (DX0 - 0.12, Y1, DH / 2)), ('DockFrameR', (0.25, 0.4, DH), (DX1 + 0.12, Y1, DH / 2)),
                   ('DockFrameT', (DX1 - DX0 + 0.5, 0.4, 0.3), (DXC, Y1, DH + 0.15)),
                   ('BackFrameL', (0.4, 0.25, BWH), (X0, BW0 - 0.12, BWH / 2)), ('BackFrameR', (0.4, 0.25, BWH), (X0, BW1 + 0.12, BWH / 2))):
    box(nm, sz, lc, M_YELLOW, bev=0.02)
BACK_BEAM = box('BackFrameT', (0.5, BW1 - BW0 + 0.5, 0.5), (X0, 0, BWH + 0.25), M_YELLOW, bev=0.02)
# dock bumpers + a raised dock lip outside
for x in (DX0 + 0.5, DX1 - 0.5):
    box(f'Bumper_{x}', (0.4, 0.15, 0.5), (x, Y1 + 0.38, 1.0), M_DARK, bev=0.03)
box('DockApron', (DX1 - DX0 + 2, 1.2, 0.04), (DXC, Y1 + 0.85, 0.02), mat_basic('Apron', '#B9B4AA', 0.6))

# ---------------------------------------------------------------- the world map on the back door (it rolls up with it)
M_WMAP = img_mat('WorldMap', f'{TX}/world_map.png', 0.55)
WMAP = plane('WorldMapPanel', 4.4, 2.2, (X0 + 0.0, 0, 2.55), M_WMAP, rot=(math.pi / 2, 0, math.pi / 2))
WMAP.location.x = X0 + 0.012
WMAP_FR = box('WorldMapFrame', (0.03, 4.6, 2.4), (X0 - 0.005, 0, 2.55), mat_basic('MapFrame', '#2B3A40', 0.4))

# ---------------------------------------------------------------- desk zone A
DESKO = glb_mesh('desk.glb', 'Desk', 0.76, C_SET, axis='z')
DESKO.rotation_euler = (0, 0, math.radians(90)); DESKO.location = DESK
CHAIR = glb_mesh('chair.glb', 'Chair', 1.02, C_SET, axis='z')
CHAIR.location = SEAT + V((0.06, 0, 0)); CHAIR.rotation_euler = (0, 0, math.radians(90))
CAB = append_ph('drawer_cabinet', C_SET, (-16.35, 0.55, 0.0), math.radians(90), 1.0)
cab_top = 0.0
vl.update()
for o in CAB.children_recursive:
    if o.type == 'MESH': cab_top = max(cab_top, max((o.matrix_world @ V(c)).z for c in o.bound_box))
ROUTER_Z = cab_top
append_ph('potted_plant_02', C_SET, (-16.3, -0.45, cab_top), 0.6, 0.9)
append_ph('potted_plant_04', C_SET, (-19.55, 3.2, 0.0), 1.2, 1.3)
append_ph('potted_plant_04', C_SET, (-19.5, -6.4, 0.0), 0.3, 1.2)
append_ph('binder_notebook', C_SET, (-18.85, 0.82, DESK_TOP), math.radians(-12), 1.0)
append_ph('decorative_book_set_01', C_SET, (-16.35, 0.95, cab_top), math.radians(90), 0.9)
append_ph('plastic_crate_01', C_SET, (-19.45, 1.95, 0.0), 0.2, 1.0)
append_ph('cardboard_box_01', C_SET, (-19.4, -1.55, 0.0), 0.5, 1.2)
append_ph('cardboard_box_01', C_SET, (-19.45, -1.3, 0.42), 0.9, 1.0)
append_ph('metal_toolbox', C_SET, (-15.2, -1.4, 0.0), 0.8, 1.0)
# partition (clock + year counter hang on it, faces +Y), rug under the desk
PART = box('Partition', (4.6, 0.12, 2.8), (-17.7, -2.05, 1.4), M_WALL, bev=0.01)
box('PartitionCap', (4.7, 0.16, 0.06), (-17.7, -2.05, 2.83), M_YELLOW)
box('Rug', (2.6, 2.4, 0.012), (-18.0, 0.1, 0.006), mat_basic('Rug', '#2E6F7A', 0.9))
CLOCK = append_ph('wall_clock', C_SET, (-17.25, -1.97, 2.25), 0.0, 1.6)
CLOCK.rotation_euler = (math.radians(90), 0, 0)
# printer (Sketchfab CC-BY), faces +X into the hall
PRN = glb_mesh('printer.glb', 'Printer', 1.30, C_SET, axis='z')
PRN.location = PRINTER_P; PRN.rotation_euler = (0, 0, math.radians(-90))
# ceiling lamps over the desk (hanging industrial lamp, CC0)
desk_l = OB.new('DeskLight', bpy.data.lights.new('DeskLight', 'AREA')); C_SET.objects.link(desk_l)
desk_l.data.size = 2.2; desk_l.data.energy = 260; desk_l.data.color = srgb('#FFEBD2'); desk_l.location = (-17.6, 0.3, 3.0)

# ---------------------------------------------------------------- reams + pallets (library meshes, instanced)
M_REAM = bpy.data.materials.new('Ream'); M_REAM.use_nodes = True
Nr = M_REAM.node_tree.nodes; Lr = M_REAM.node_tree.links; Pr = Nr['Principled BSDF']
tr = Nr.new('ShaderNodeTexImage'); tr.image = bpy.data.images.load(f'{TX}/ream_wrap.png'); tr.projection = 'BOX'; tr.projection_blend = 0.1
tcr = Nr.new('ShaderNodeTexCoord'); mpr = Nr.new('ShaderNodeMapping'); mpr.inputs['Scale'].default_value = (1 / 0.30, 1 / 0.21, 1 / 0.05)
mpr.inputs['Location'].default_value = (0.5, 0.5, 0.5); Lr.new(tcr.outputs['Generated'], mpr.inputs['Vector'])
mpr.inputs['Scale'].default_value = (1, 1, 1); mpr.inputs['Location'].default_value = (0, 0, 0)
Lr.new(mpr.outputs[0], tr.inputs['Vector']); Lr.new(tr.outputs['Color'], Pr.inputs['Base Color']); Pr.inputs['Roughness'].default_value = 0.55
def ream_mesh(name):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(0.30, 0.21, 0.052), verts=bm.verts)
    o = mesh_obj(name, bm, M_REAM, C_LIB); bevel_all(o, 0.004, 2); return o
REAM = ream_mesh('Ream')
PALLET = glb_mesh('pallet.glb', 'Pallet', 1.2, C_LIB)
pd = PALLET.dimensions; PALLET_H = pd.z
# a pallet loaded with reams (one joined mesh): 4 x 5 reams per layer
def loaded_pallet(name, layers):
    parts = []
    p = PALLET.copy(); p.data = PALLET.data.copy(); C_LIB.objects.link(p); parts.append(p)
    for lz in range(layers):
        for ix in range(4):
            for iy in range(5):
                r = REAM.copy(); r.data = REAM.data; C_LIB.objects.link(r)
                r.location = (-0.45 + ix * 0.30, -0.42 + iy * 0.21, PALLET_H + 0.026 + lz * 0.052)
                parts.append(r)
    for o in parts[1:]:
        o.data = o.data.copy()
        for m_ in o.modifiers: pass
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        o.select_set(True)
        vl.objects.active = o
        bpy.ops.object.modifier_apply(modifier='Bevel') if o.modifiers.get('Bevel') else None
    vl.objects.active = parts[0]
    bpy.ops.object.join()
    o = vl.objects.active; o.name = name; return o
PAL_FULL = loaded_pallet('PalletFull', 24)          # ~1.4 m tall
PAL_HALF = loaded_pallet('PalletHalf', 12)
def inst(src, loc, rz=0.0, coll_=None, s=1.0, name=None):
    o = OB.new(name or (src.name + '_i'), src.data); (coll_ or C_SET).objects.link(o)
    o.location = loc; o.rotation_euler = (0, 0, rz); o.scale = (s, s, s); return o
# the pallet bay: south of the partition, to the far wall; stacked two high in the back rows
C_BAY = coll('BAY')
for ix, x in enumerate([x_ * 1.45 - 19.2 for x_ in range(17)]):
    for iy, y in enumerate([-13.1 + k * 1.6 for k in range(6)]):
        if (ix in (5, 11)) or (iy == 5 and x > -15.2 and x < -13.0): continue     # aisles
        if y > -4.5 and x > -16.0 and x < -9.0: continue          # keep the scale area clear
        src = PAL_FULL if rnd.random() < 0.75 else PAL_HALF
        inst(src, (x, y, 0), rnd.choice((0, math.pi)) + rnd.uniform(-0.03, 0.03), C_BAY)
        if iy < 3: inst(PAL_FULL, (x, y, PAL_FULL.dimensions.z + 0.01), rnd.uniform(-0.03, 0.03), C_BAY)
# racking uprights between the bay rows (steel, orange beams)
M_RACK = mat_basic('RackOrange', '#E2782F', 0.45)
for x in (-11.95, -3.25):
    for y in (-12.0, -8.8, -5.6):
        box(f'Rack_{x}_{y}', (0.10, 0.10, 3.2), (x, y, 1.6), M_RACK)

# ---------------------------------------------------------------- the floor scale (zone B)
M_SCALE = mat_basic('ScalePlate', '#6E777C', 0.45, 0.7)
SCALE_PLATE = box('ScalePlate', (3.0, 3.0, SCALE_TOP), SCALE_P + V((0, 0, SCALE_TOP / 2)), M_SCALE, bev=0.02)
box('ScaleRim', (3.2, 3.2, 0.06), SCALE_P + V((0, 0, 0.03)), M_YELLOW, bev=0.01)
SCALE_LOAD = inst(PAL_FULL, SCALE_P + V((-0.55, -0.75, SCALE_TOP)), 0.0, C_SET, name='ScaleLoad')
inst(PAL_FULL, SCALE_P + V((-0.55, -0.75, SCALE_TOP + PAL_FULL.dimensions.z + 0.01)), 0.0, C_SET, name='ScaleLoad2')
# display post + LCD (readout added in devices.py)
SC_POST = box('ScalePost', (0.14, 0.14, 2.4), SCALE_P + V((-1.85, 1.2, 1.2)), M_STEEL)
SC_HEAD = box('ScaleHead', (0.22, 1.7, 0.8), SCALE_P + V((-1.85, 1.2, 2.55)), M_DARK, bev=0.03)
SC_LCD = plane('ScaleLCD', 1.5, 0.6, SCALE_P + V((-1.97, 1.2, 2.55)), emit_mat('LCDGlow', '#20352B', 0.6), rot=(math.pi / 2, 0, -math.pi / 2))
# dial with needle (needle keyed in props.py)
DIAL = cyl('ScaleDial', 0.42, 0.06, SCALE_P + V((-1.85, 0.35, 1.35)), mat_basic('DialFace', '#F4F2EA', 0.4), axis='X')
DIAL.rotation_euler = (0, 0, 0)
NEEDLE_P = OB.new('NeedlePivot', None); C_SET.objects.link(NEEDLE_P); NEEDLE_P.location = SCALE_P + V((-1.92, 0.35, 1.35))
NEEDLE = box('Needle', (0.012, 0.03, 0.36), (0, 0, 0.15), M_RED); NEEDLE.parent = NEEDLE_P
box('ScaleDialPost', (0.08, 0.08, 1.3), SCALE_P + V((-1.85, 0.35, 0.65)), M_STEEL)

# ---------------------------------------------------------------- dock C: conveyor, button pedestal, the hero truck outside
M_ROLL = mat_basic('Roller', '#B9C1C5', 0.25, 0.9)
CONV0, CONV1 = V((DXC, 7.0, 0.0)), V((DXC, Y1 + 0.4, 0.0))
for side in (-0.62, 0.62):
    box(f'ConvRail{side}', (0.06, CONV1.y - CONV0.y, 0.14), (DXC + side, (CONV0.y + CONV1.y) / 2, 0.78), M_YELLOW)
for k in range(int((CONV1.y - CONV0.y) / 0.25)):
    cyl(f'ConvRoller{k}', 0.04, 1.2, (DXC, CONV0.y + 0.12 + k * 0.25, 0.76), M_ROLL, seg=12, axis='X')
for y in (CONV0.y + 0.4, (CONV0.y + CONV1.y) / 2, CONV1.y - 0.6):
    for side in (-0.55, 0.55):
        box(f'ConvLeg{y}{side}', (0.06, 0.06, 0.74), (DXC + side, y, 0.37), M_STEEL)
CONV_Z = 0.80
PED_P = V((DX1 + 0.9, Y1 - 1.0, 0.0))
box('Pedestal', (0.35, 0.35, 1.15), PED_P + V((0, 0, 0.575)), M_YELLOW, bev=0.02)
box('PedestalTop', (0.42, 0.42, 0.08), PED_P + V((0, 0, 1.19)), M_DARK, bev=0.01)
BTN_DOCK = cyl('ButtonDock', 0.07, 0.06, PED_P + V((0, 0, 1.25)), M_GREENB)
# the hero truck (Sketchfab CC-BY semi): reversed to the dock, front faces +Y; its rear roll door gets our livery
SEMI = glb_mesh('semi_neo.glb', 'SemiLib', 12.4, C_LIB)
sd = [SEMI.matrix_world @ V(c) for c in SEMI.bound_box]
SEMI_L = max(p.y for p in sd) - min(p.y for p in sd); SEMI_W = max(p.x for p in sd) - min(p.x for p in sd)
SEMI_REAR_Y = max(p.y for p in sd)          # model front faces -Y, so its rear is +Y
TRUCK = OB.new('HeroTruck', SEMI.data); C_YARD.objects.link(TRUCK)
TRUCK.rotation_euler = (0, 0, math.pi)       # rear now faces -Y (toward the dock)
TRUCK.location = (DXC, Y1 + 0.55 + SEMI_REAR_Y, 0.0)
# trailer rear: livery door (logo upper half + MAX 20 t), keyed up/down by props.py
M_TDOOR = img_mat('TrailerDoor', f'{TX}/trailer_door.png', 0.4)
TD_W, TD_H, TD_Z = SEMI_W * 0.93, 2.62, 1.28
TDOOR = plane('TrailerDoor', TD_W, TD_H, (0, 0, 0), M_TDOOR, coll_=C_YARD, rot=(math.pi / 2, 0, 0))
TDOOR_PIV = OB.new('TrailerDoorPivot', None); C_YARD.objects.link(TDOOR_PIV)
TDOOR_PIV.location = (DXC, Y1 + 0.52, TD_Z + TD_H); TDOOR.parent = TDOOR_PIV; TDOOR.location = (0, 0, -TD_H / 2)
# dark interior behind the door so the open trailer reads as a box (warm-lit inside)
box('TrailerInside', (TD_W, 0.05, TD_H), (DXC, Y1 + 3.5, TD_Z + TD_H / 2), mat_basic('TrailerIn', '#8E7A62', 0.8), coll_=C_YARD)
tl = OB.new('TrailerLight', bpy.data.lights.new('TrailerLight', 'POINT')); C_YARD.objects.link(tl); tl.data.energy = 60; tl.location = (DXC, Y1 + 2.0, 3.2)
# flip clock "1 DAY" by the dock (callback to the desk clock)
# ---------------------------------------------------------------- yard: asphalt to the horizon + the 100,000 trucks grid
box('YardAsphalt', (900, 700, 0.1), (DXC, Y1 + 350.6, -0.05), M_ASPH, coll_=C_YARD)
C_GRID = coll('TRUCKGRID')
_gp = [(DXC + ix * 4.6, Y1 + 34 + iy * 15.5, 0.0, math.pi, 0) for iy in range(26) for ix in range(-40, 41) if not (abs(ix) < 2 and iy == 0)]
GRID_GN = gn_instancer('TruckGridGN', _gp, SEMI, C_GRID)
# lane paint between the grid rows
M_PAINT = mat_basic('YardPaint', '#F4F1E6', 0.6)
for iy in range(26):
    box(f'YardLane{iy}', (380, 0.18, 0.01), (DXC, Y1 + 34 - 7.75 + iy * 15.5, 0.006), M_PAINT, coll_=C_YARD)
# distant tree line + low warehouses so the horizon is never empty
for k in range(30):
    x = DXC + (k - 15) * 28 + rnd.uniform(-6, 6)
    box(f'FarShed{k}', (rnd.uniform(14, 24), 16, rnd.uniform(6, 11)), (x, Y1 + 470 + rnd.uniform(-10, 10), 4), M_WALL_OUT, coll_=C_YARD)

# ---------------------------------------------------------------- floor map D (painted East Coast)
import json as _json
MJ = _json.load(open(f'{TX}/eastcoast_map.json'))
def MAPXY(lon, lat):
    (l0, l1), (a0, a1) = MJ['lon'], MJ['lat']
    return V((MAP_X0 + (lon - l0) / (l1 - l0) * (MAP_X1 - MAP_X0), MAP_Y1 - (a1 - lat) / (a1 - a0) * (MAP_Y1 - MAP_Y0), 0.0))
M_FMAP = img_mat('FloorMap', f'{TX}/eastcoast_map.png', 0.35)
FMAP = plane('FloorMap', MAP_X1 - MAP_X0, MAP_Y1 - MAP_Y0, ((MAP_X0 + MAP_X1) / 2, (MAP_Y0 + MAP_Y1) / 2, 0.004), M_FMAP, coll_=C_MAP)
box('FloorMapBorder', (MAP_X1 - MAP_X0 + 0.3, MAP_Y1 - MAP_Y0 + 0.3, 0.003), ((MAP_X0 + MAP_X1) / 2, (MAP_Y0 + MAP_Y1) / 2, 0.0015),   # v205: top 3 mm < map 4 mm (it covered the map)
    mat_basic('MapBorder', '#2B3A40', 0.5), coll_=C_MAP)
I95_W = [MAPXY(*p) for p in MJ['i95']]
DC_P, MIA_P = I95_W[0], I95_W[-1]
# miniature Capitol dome at DC (procedural: drum + dome + lantern), white
M_MARBLE = mat_basic('Marble', '#F4F1EA', 0.35)
cap = cyl('CapitolDrum', 0.09, 0.08, DC_P + V((-0.28, 0.12, 0.04)), M_MARBLE, coll_=C_MAP)
box('CapitolBase', (0.42, 0.16, 0.06), DC_P + V((-0.28, 0.12, 0.03)), M_MARBLE, coll_=C_MAP)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=0.085)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.001], context='VERTS')
dome = mesh_obj('CapitolDome', bm, M_MARBLE, C_MAP, DC_P + V((-0.28, 0.12, 0.08)))
for p in dome.data.polygons: p.use_smooth = True
cyl('CapitolLantern', 0.018, 0.05, DC_P + V((-0.28, 0.12, 0.19)), M_MARBLE, coll_=C_MAP)
# floor grid lines every metre on the map (scale cue for the reveal)
M_GRIDL = mat_basic('MapGrid', '#FFFFFF', 0.5); M_GRIDL.diffuse_color = (1, 1, 1, 0.3)
for k in range(int(MAP_X1 - MAP_X0) + 1):
    box(f'MapGX{k}', (0.008, MAP_Y1 - MAP_Y0, 0.002), (MAP_X0 + k, 0, 0.0055), M_GRIDL, coll_=C_MAP)
for k in range(int(MAP_Y1 - MAP_Y0) + 1):
    box(f'MapGY{k}', (MAP_X1 - MAP_X0, 0.008, 0.002), ((MAP_X0 + MAP_X1) / 2, MAP_Y0 + k, 0.0055), M_GRIDL, coll_=C_MAP)

# ---------------------------------------------------------------- field E (outside the back wall): grass to the horizon
box('FieldGrass', (700, 700, 0.1), (FIELD_X - 350, 0, -0.05), M_GRASS, coll_=C_FIELD)
box('FieldPath', (6, 700, 0.02), (FIELD_X - 3, 0, 0.005), mat_basic('Path', '#CFC6B4', 0.8), coll_=C_FIELD).hide_render = True
for k in range(24):
    y = (k - 12) * 30 + rnd.uniform(-8, 8)
    box(f'FieldTrees{k}', (12, 22, rnd.uniform(9, 14)), (FIELD_X - 330 + rnd.uniform(-10, 10), y, 5), mat_basic('TreeLine', '#3E8A3A', 0.9), coll_=C_FIELD)
print('SET_DONE', len(OB))
