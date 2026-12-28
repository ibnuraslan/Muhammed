# exec'd from film.py: highlight devices, the counter pill, panels, pools, seals, the wall rise, rims (compositor), grade.
# Every device is keyed in the .blend (no scripts at render time).
vl.use_pass_object_index = True

def emat(name, hexc, strength=4.0):
    return emit_mat(name, hexc, strength)
def pop(o, f_in, dur=8, f_out=None, s1=1.0, over=1.15):
    key_hide(o, max(1, f_in - 1), True); key_hide(o, f_in, False)
    for f, s in ((max(1, f_in - 1), 0.001), (f_in, 0.001), (f_in + int(dur * 0.65), s1 * over), (f_in + dur, s1)):
        o.scale = (s, s, s); o.keyframe_insert('scale', frame=f)
    if f_out:
        o.scale = (s1, s1, s1); o.keyframe_insert('scale', frame=f_out - 7); o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=f_out)
        key_hide(o, f_out + 1, True)
def no_shadow(o):
    o.visible_shadow = False
    try:
        o.visible_diffuse = False; o.visible_glossy = False; o.visible_transmission = False; o.visible_volume_scatter = False
    except Exception: pass
def ring(name, loc, radius, col, f_in, f_out, minor=0.02, strength=8.0, normal=(0, 0, 1), parent=None):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = minor; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(63); sp.use_cyclic_u = True
    for i in range(64):
        a = 2 * math.pi * i / 64; sp.points[i].co = (radius * math.cos(a), radius * math.sin(a), 0, 1)
    o = OB.new(name, cu); C_DEV.objects.link(o); cu.materials.append(emat(name + '_M', col, strength))
    o.location = loc; o.rotation_euler = V(normal).to_track_quat('Z', 'Y').to_euler(); no_shadow(o)
    if parent: o.parent = parent
    pop(o, f_in, 8, f_out=f_out, over=1.25)
    return o
def plane_img(name, path, width, loc, rot, c=C_DEV, emit=1.0, one_sided=False):
    img = bpy.data.images.load(path, check_existing=True)
    m = bpy.data.materials.new(name + '_M'); m.use_nodes = True; N_ = m.node_tree.nodes; L_ = m.node_tree.links
    for n in list(N_):
        if n.type == 'BSDF_PRINCIPLED': N_.remove(n)
    ti = N_.new('ShaderNodeTexImage'); ti.image = img; ti.extension = 'CLIP'
    em = N_.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = emit; L_.new(ti.outputs['Color'], em.inputs['Color'])
    tr = N_.new('ShaderNodeBsdfTransparent'); mx = N_.new('ShaderNodeMixShader')
    alpha = ti.outputs['Alpha']
    if one_sided:      # the back face is fully transparent (never shows mirrored text)
        geo = N_.new('ShaderNodeNewGeometry'); inv = N_.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
        L_.new(geo.outputs['Backfacing'], inv.inputs[1]); mul = N_.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
        L_.new(ti.outputs['Alpha'], mul.inputs[0]); L_.new(inv.outputs[0], mul.inputs[1]); alpha = mul.outputs[0]
    L_.new(alpha, mx.inputs['Fac']); L_.new(tr.outputs[0], mx.inputs[1]); L_.new(em.outputs[0], mx.inputs[2])
    L_.new(mx.outputs[0], N_['Material Output'].inputs['Surface'])
    asp = img.size[1] / max(1, img.size[0])
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    uv = bm.loops.layers.uv.new()
    for f_ in bm.faces:
        for lp in f_.loops: lp[uv].uv = (lp.vert.co.x + 0.5, lp.vert.co.y + 0.5)
    bmesh.ops.scale(bm, vec=(width, width * asp, 1), verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = OB.new(name, me); c.objects.link(o); o.location = loc; o.rotation_euler = rot; no_shadow(o)
    return o, width * asp

# ---------------- GN text helper: parts = literal strings | ('num', key, decimals, padding) | ('sw', key, [strings])
def gn_text(name, parts, size, mat, align='CENTER'):
    o = OB.new(name, bpy.data.meshes.new(name)); C_DEV.objects.link(o)
    md = o.modifiers.new('GN', 'NODES'); ng = bpy.data.node_groups.new(name + 'GN', 'GeometryNodeTree'); md.node_group = ng
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    keys = []
    for p in parts:
        if isinstance(p, tuple) and p[1] not in keys:
            keys.append(p[1]); ng.interface.new_socket(p[1], in_out='INPUT', socket_type='NodeSocketFloat' if p[0] == 'num' else 'NodeSocketInt')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N_ = ng.nodes; L_ = ng.links; gi = N_.new('NodeGroupInput'); go = N_.new('NodeGroupOutput')
    js = N_.new('GeometryNodeStringJoin')
    outs = []
    for p in parts:
        if isinstance(p, str):
            s_ = N_.new('FunctionNodeInputString'); s_.string = p; outs.append(s_.outputs[0])
        elif p[0] == 'num':
            vs = N_.new('FunctionNodeValueToString')
            if len(p) > 3:
                vs.data_type = 'INT'; L_.new(gi.outputs[p[1]], vs.inputs['Value']); vs.inputs['Padding'].default_value = p[3]
            else:
                L_.new(gi.outputs[p[1]], vs.inputs['Value']); vs.inputs['Decimals'].default_value = p[2]
            outs.append(vs.outputs[0])
        elif p[0] == 'sw':
            sw = N_.new('GeometryNodeIndexSwitch'); sw.data_type = 'STRING'
            while len([i for i in sw.inputs if i.name.isdigit()]) < len(p[2]): sw.index_switch_items.new()
            L_.new(gi.outputs[p[1]], sw.inputs['Index'])
            for k, st in enumerate(p[2]): sw.inputs[str(k)].default_value = st
            outs.append(sw.outputs[0])
    for so in reversed(outs): L_.new(so, js.inputs['Strings'])
    s2c = N_.new('GeometryNodeStringToCurves'); L_.new(js.outputs[0], s2c.inputs['String'])
    s2c.inputs['Font'].default_value = logo_font; s2c.inputs['Size'].default_value = size
    s2c.inputs['Align X'].default_value = {'CENTER': 'Center', 'LEFT': 'Left', 'RIGHT': 'Right'}[align]; s2c.inputs['Align Y'].default_value = 'Middle'
    rl = N_.new('GeometryNodeRealizeInstances'); L_.new(s2c.outputs['Curve Instances'], rl.inputs[0])
    fc_ = N_.new('GeometryNodeFillCurve'); L_.new(rl.outputs[0], fc_.inputs[0])
    smt = N_.new('GeometryNodeSetMaterial'); L_.new(fc_.outputs[0], smt.inputs['Geometry']); smt.inputs['Material'].default_value = mat
    L_.new(smt.outputs[0], go.inputs[0])
    ids = {s.name: s.identifier for s in ng.interface.items_tree if getattr(s, 'in_out', '') == 'INPUT' and s.name != 'Geometry'}
    def key(f, **vals):
        for k, v in vals.items():
            getattr(md.properties.inputs, ids[k]).value = v; o.keyframe_insert(f'modifiers["GN"].properties.inputs.{ids[k]}.value', frame=f)
    no_shadow(o)
    return o, key
def const_interp(o):
    for fc in iter_fcurves(o.animation_data.action):
        if 'modifiers' in fc.data_path:
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

# ================================================================== the camera object (keys in film_camera.py)
camd = bpy.data.cameras.new('FilmCam'); cam = OB.new('FilmCam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36; camd.clip_start = 0.05; camd.clip_end = 30000; camd.dof.use_dof = False
cam.rotation_mode = 'QUATERNION'

# ================================================================== the counter pill (camera-parented, top third, constant size)
M_PILLTXT = emat('PillText', '#FFFFFF', 3.2); M_PILLNUM = emat('PillNum', '#FFD54A', 3.6)
PILL = OB.new('Pill', None); C_DEV.objects.link(PILL); PILL.parent = cam
pill_bg, pill_h = plane_img('PillBack', os.path.join(TEX, 'pill.png'), 1.0, (0, 0, 0), (0, 0, 0), emit=1.0)
pill_bg.parent = PILL; pill_bg.location = (0, 0, -0.002)
pill_t, pill_key = gn_text('PillText', [('sw', 'mode', ['DAY ', 'YEAR ']), ('num', 'count', 0), '  ·  ', ('num', 'lev', 0), ('sw', 'unit', [' cm', ' m'])], 0.17, M_PILLNUM)
pill_t.parent = PILL; pill_t.location = (0, -0.01, 0.0)
# keep the pill at a fixed share of the frame: distance = 0.0085 * lens; framed at 0.36 H above centre
def pill_place(f, lens):
    d = 0.0085 * lens; fh = 36.0 * d / lens          # frame height at distance d (vertical sensor fit)
    PILL.location = (0, fh * 0.355, -d); s = fh * 0.30 / 1.0 * 0.62; PILL.scale = (s, s, s)
    PILL.keyframe_insert('location', frame=f); PILL.keyframe_insert('scale', frame=f)
def disp_level(l):
    l = max(0.0, l)
    return l if l <= 75 else 75 + (l - 75) * (381.0 - 75) / (SEA_DECK - 75)
DAY_K = [(1760, 0), (2040, 1), (2110, 1), (2400, 7), (2560, 7), (2900, 30), (2995, 30), (3400, 365), (5018, 365), (5480, 1826)]
def days_at(f):
    if f < 1760: return 0
    return piece(DAY_K, f, ease=False)
for f in range(1, FEND + 1, 2):
    if f <= 330:
        l = level(f); yrs = 5.0 * max(0.0, (l + 0.6) / (SEA_DECK + 0.6))
        dl = disp_level(l)
        mode, cnt = (1, max(0, round(yrs))) if yrs >= 0.5 else (0, 0)
    else:
        l = level(f); d_ = days_at(f); dl = disp_level(l)
        if d_ >= 365: mode, cnt = 1, (max(1, int(d_ // 365.25)) if d_ < 1826 else 5)     # whole years, never 'YEAR 0'
        else: mode, cnt = 0, int(round(d_))
    if dl < 1.0: unit, val = 0, round(max(0.0, dl) * 100)
    else: unit, val = 1, (round(dl, 1) if dl < 10 else round(dl))
    pill_key(f, mode=mode, count=float(cnt), lev=float(val), unit=unit)
# the decimals: 1 under 10 m -> a second text variant is simpler: switch Decimals via two objects
const_interp(pill_t)
ng_p = pill_t.modifiers['GN'].node_group
vs_lev = [n for n in ng_p.nodes if n.bl_idname == 'FunctionNodeValueToString'][1]
# decimals driven by the value: 1 decimal when 1 <= lev < 10 m (a math node chain: (lev<10)*(unit==1))
lt = ng_p.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 10.0
gi_p = [n for n in ng_p.nodes if n.bl_idname == 'NodeGroupInput'][0]
ng_p.links.new(gi_p.outputs['lev'], lt.inputs[0])
mu = ng_p.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; ng_p.links.new(lt.outputs[0], mu.inputs[0]); ng_p.links.new(gi_p.outputs['unit'], mu.inputs[1])
f2i = ng_p.nodes.new('FunctionNodeFloatToInt'); ng_p.links.new(mu.outputs[0], f2i.inputs[0]); ng_p.links.new(f2i.outputs[0], vs_lev.inputs['Decimals'])
PILL_ON = [(1, 330), (1668, FEND)]
show_ranges(PILL, PILL_ON); show_ranges(pill_bg, PILL_ON); show_ranges(pill_t, PILL_ON)

# ================================================================== S2: the trickle into the drain + cyan dotted escape lines to the Hudson
M_TRICKLE = bpy.data.materials.new('Trickle'); M_TRICKLE.use_nodes = True
pt_ = M_TRICKLE.node_tree.nodes['Principled BSDF']; pt_.inputs['Base Color'].default_value = (*srgb('#F6C94E'), 1)
pt_.inputs['Roughness'].default_value = 0.05; pt_.inputs['Coat Weight'].default_value = 0.5
TR0 = V((-14.0, -6.78, 0.026))
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.translate(bm, vec=(0.5, 0, 0), verts=bm.verts)
bmesh.ops.scale(bm, vec=(1.0, 0.42, 0.02), verts=bm.verts)
me = bpy.data.meshes.new('Trickle'); bm.to_mesh(me); bm.free(); me.materials.append(M_TRICKLE)
TRK = OB.new('Trickle', me); C_FX.objects.link(TRK); TRK.location = TR0
for f, sx in ((420, 0.01), (443, 0.5), (520, DRAIN.x - TR0.x + 0.3), (880, DRAIN.x - TR0.x + 0.3)):
    TRK.scale = (sx, 1, 1); TRK.keyframe_insert('scale', frame=f)
show_ranges(TRK, [(420, 1000)])
M_DASH = emat('EscapeDash', CYAN, 6.0)
def dash_line(name, p0, p1, f0, spacing=4.0, f_out=860, width=0.32):
    d = (p1 - p0); n = int(d.length / spacing); u = d.normalized(); yaw = math.atan2(u.y, u.x)
    for k in range(n):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(spacing * 0.5, width, 0.03), verts=bm.verts)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(M_DASH)
        o = OB.new(f'{name}{k:03d}', me); C_DEV.objects.link(o); o.location = p0 + u * (k * spacing); o.rotation_euler = (0, 0, yaw); no_shadow(o)
        pop(o, f0 + int(k * 0.35), 5, f_out=f_out + int(k * 0.1), over=1.3)
HUD_X = E.x - 1700 - 40
dash_line('DashDrain', V((DRAIN.x - 7.0, -6.6, 0.05)), V((HUD_X, -6.6, 0.05)), 525)
dash_line('DashSewer', V((2.0, -2.0, 0.05)), V((HUD_X, -2.0, 0.05)), 580)
dash_line('DashSubway', V((SUB.x - 7.0, 7.5, 0.05)), V((HUD_X, 7.5, 0.05)), 645)
# glowing outfall at the Hudson end (a cyan ring on the river edge)
ring('OutfallRing', V((HUD_X, 0, 0.3)), 14.0, CYAN, 770, 860, 0.8, 8.0)

# ================================================================== S3: the seal mat (orange rubber) slapped on the grate, city-wide seals, the subway hatch
M_SEAL = mat_basic('SealOrange', '#FF7A1A', 0.45)
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(1.15, 0.8, 0.018), verts=bm.verts)
me = bpy.data.meshes.new('SealMat'); bm.to_mesh(me); bm.free(); me.materials.append(M_SEAL)
SEAL = OB.new('SealMat', me); C_FX.objects.link(SEAL); SEAL.location = DRAIN + V((0, 0, 0.022))
bevel_all(SEAL, 0.008, 2)
show_ranges(SEAL, [(878, 1760)])           # appears under his palms at the slap (it is in his hands' shadow, flat on the grate)
for f, s in ((878, 0.7), (880, 1.08), (884, 1.0)):
    SEAL.scale = (s, s, 1); SEAL.keyframe_insert('scale', frame=f)
ring('SealRing', DRAIN + V((0, 0, 0.05)), 0.9, LIME, 882, 930, 0.025, 10.0)
# manhole gets a seal disc too
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=0.56, radius2=0.56, depth=0.02)
me = bpy.data.meshes.new('ManholeSeal'); bm.to_mesh(me); bm.free(); me.materials.append(M_SEAL)
MS = OB.new('ManholeSeal', me); C_FX.objects.link(MS); MS.location = (9.0, -2.0, 0.05); pop(MS, 905, 6)
# city-wide: orange glowing seal discs pop in a ripple outward from his drain (exaggerated 9 m icons at intersections)
M_SEALG = emat('SealGlow', '#FF8A2A', 5.0)
base = bpy.data.meshes.new('SealDisc'); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=9.0, radius2=9.0, depth=0.3)
bm.to_mesh(base); bm.free(); base.materials.append(M_SEALG)
k = 0
for ix in range(-8, 9):
    for iy in range(-14, 15):
        x = 3.5 + ix * 280.0 - 140; y = iy * 80.0 - 40
        d = math.hypot(x - 3.5, y)
        if d > 2600: continue
        o = OB.new(f'SealDisc{k:03d}', base); C_FX.objects.link(o); o.location = (x, y, 0.2); no_shadow(o)
        pop(o, 1010 + int(d / 2600 * 130), 6, f_out=1330, over=1.4); k += 1      # v204: still glowing in the aerial
# subway hatch: a steel plate slides over the entrance at "tunnel" (958-968)
HATCH = wbox_ = None
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(2.2, 4.4, 0.08), verts=bm.verts)
me = bpy.data.meshes.new('SubwayHatch'); bm.to_mesh(me); bm.free(); me.materials.append(mat_basic('HatchSteel', '#8E99A3', 0.35, 0.8))
HATCH = OB.new('SubwayHatch', me); C_FX.objects.link(HATCH)
for f, x in ((1, SUB.x + 2.6), (956, SUB.x + 2.6), (968, SUB.x)):
    HATCH.location = (x, SUB.y, SUB.z + 1.12); HATCH.keyframe_insert('location', frame=f)
show_ranges(HATCH, [(950, FEND)])

# ================================================================== S4: the wall rises (1240-1420), the 500 m and 443 m dimension lines
WALL = OB['Wall']
for f, s in ((1, 0.001), (1200, 0.001), (1320, 1.0)):     # v205: faster (the aerial is 1.5 s)
    WALL.scale = (1, 1, s); WALL.keyframe_insert('scale', frame=f)
for fc in iter_fcurves(WALL.animation_data.action):
    for kp in fc.keyframe_points: kp.easing = 'EASE_IN_OUT'
wall_extras = [o for o in bpy.data.collections['WALL'].objects if o != WALL]
for o in wall_extras: show_ranges(o, [(1318, FEND)])
show_ranges(WALL, [(1198, FEND)])
# dimension line "500 m" (vertical cyan bar with end ticks + label) on the west wall near the camera's view, pops at f1390
M_DIM = emat('DimCyan', CYAN, 6.0); M_DIMW = emat('DimWhite', '#FFFFFF', 4.0)
def dim_line(name, base_p, h, label, f_in, f_out, width=6.0, face_yaw=0.0, txt_size=40.0):
    root_ = OB.new(name, None); C_DEV.objects.link(root_); root_.location = base_p
    bar = OB.new(name + 'Bar', bpy.data.meshes.new(name + 'Bar')); C_DEV.objects.link(bar)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(width, width, h), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, h / 2), verts=bm.verts); bm.to_mesh(bar.data); bm.free(); bar.data.materials.append(M_DIM); bar.parent = root_
    for zz in (0, h):
        t_ = OB.new(name + f'Tick{zz}', bpy.data.meshes.new(name + 'Tick')); C_DEV.objects.link(t_)
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(width * 8, width * 2, width), verts=bm.verts)
        bm.to_mesh(t_.data); bm.free(); t_.data.materials.append(M_DIM); t_.parent = root_; t_.location = (0, 0, zz); no_shadow(t_)
    cu = bpy.data.curves.new(name + 'Txt', 'FONT'); cu.body = label; cu.font = logo_font; cu.size = txt_size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    tx = OB.new(name + 'Txt', cu); C_DEV.objects.link(tx); cu.materials.append(M_DIMW); tx.parent = root_
    tx.location = (0, 0, h + txt_size * 0.9); tx.rotation_euler = (math.radians(90), 0, face_yaw + math.radians(90)); no_shadow(bar); no_shadow(tx)
    for o in (root_, bar, tx) + tuple(c for c in root_.children):
        show_ranges(o, [(f_in, f_out)])
    for f, s in ((f_in, 0.001), (f_in + 18, 1.0)):
        root_.scale = (1, 1, s); root_.keyframe_insert('scale', frame=f)
    return root_
D500 = dim_line('Dim500', V((WIN_X - 40.0, E.y + 420.0, 0)), 500.0, '500 m', 1380, 1520, 7.0, math.radians(-155), 70.0)
D443 = dim_line('Dim443', V((E.x - 90.0, E.y - 40.0, 0)), 443.0, '443 m', 1530, 1640, 3.0, math.radians(-127), 18.0)
# START button glows green at the slap, pill resets
BTN_O = OB['StartButton']; pb_ = BTN_O.data.materials[0].node_tree.nodes['Principled BSDF']
pb_.inputs['Emission Color'].default_value = (*srgb('#3CFF7A'), 1)
for f, v in ((1, 0.0), (1667, 0.0), (1670, 12.0), (1700, 6.0), (1760, 0.0)):
    pb_.inputs['Emission Strength'].default_value = v; pb_.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
for f, z in ((1667, 0.0), (1669, -0.025), (1676, 0.0)):
    BTN_O.location.z = SB.z + 0.99 + z; BTN_O.keyframe_insert('location', index=2, frame=f)

bpy.data.objects.remove(OB['ESB_Deck'], do_unlink=True) if 'ESB_Deck' in OB else None     # v205: no flat deck plate on the real crown
# ================================================================== waterline rings on the gauges (track the level)
def level_ring(name, centre_xy, radius, f_in, f_out, col=CYAN, minor=0.015):
    o = ring(name, V((centre_xy[0], centre_xy[1], 0)), radius, col, f_in, f_out, minor, 9.0)
    for f in range(f_in - 1, f_out + 2, 2):
        o.location.z = level(f) + 0.004; o.keyframe_insert('location', index=2, frame=f)
    return o
level_ring('PoleRing', (POLE.x, POLE.y), 0.09, 1990, 2080)
level_ring('GaugeRing', (GAUGE.x, GAUGE.y + 0.1), 0.45, 2380, 2500, minor=0.02)
# tower gauge on the AnnexN corner (white strip 0-80 m with labels every 10 m) for the year beat
TG = V((12.4, 12.25, 0))
M_TG = mat_basic('TowerGaugeW', '#F4F2EC', 0.5); M_TGR = mat_basic('TowerGaugeR', '#D0201C', 0.45)
tg = OB.new('TowerGauge', bpy.data.meshes.new('TowerGauge')); C_DEV.objects.link(tg)
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(1.4, 0.12, 82), verts=bm.verts); bmesh.ops.translate(bm, vec=(0, 0, 41), verts=bm.verts)
bm.to_mesh(tg.data); bm.free(); tg.data.materials.append(M_TG); tg.location = TG
for hgt in range(10, 81, 10):
    t_ = OB.new(f'TGTick{hgt}', bpy.data.meshes.new('TGT')); C_DEV.objects.link(t_)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(1.0, 0.06, 0.25), verts=bm.verts); bm.to_mesh(t_.data); bm.free()
    t_.data.materials.append(M_TGR); t_.location = TG + V((-0.2, -0.08, hgt))
    cu = bpy.data.curves.new(f'TGNum{hgt}', 'FONT'); cu.body = f'{hgt} m'; cu.font = logo_font; cu.size = 0.75; cu.align_x = 'LEFT'; cu.align_y = 'CENTER'
    tx = OB.new(f'TGNum{hgt}', cu); C_DEV.objects.link(tx); cu.materials.append(mat_basic('TGNumM', '#1A1A1A', 0.5))
    tx.location = TG + V((0.75, -0.08, hgt)); tx.rotation_euler = (math.radians(90), 0, math.radians(180))
level_ring('TowerRing', (TG.x, TG.y - 0.3), 1.2, 3330, 3440, minor=0.06)
ring('DeckRing', V((E.x, E.y, DECK + 0.02)), 7.4, CYAN, 5600, 5700, 0.06, 9.0)

# ================================================================== S8: lime fill on the lower-floor windows (south facades) at "lower floors"
M_LIMEF = emat('LimeFill', LIME, 2.2)
for k, (x0_, x1_) in enumerate(((-15, 15), (15.2, 29.5), (-29.5, -15.2))):
    o = OB.new(f'LowerFloors{k}', bpy.data.meshes.new('LF')); C_DEV.objects.link(o)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(x1_ - x0_, 0.04, 6.0), verts=bm.verts)
    bm.to_mesh(o.data); bm.free(); o.data.materials.append(M_LIMEF); o.location = ((x0_ + x1_) / 2, -11.9, 3.0); no_shadow(o)
    show_ranges(o, [(2915 + k * 4, 2985)])

# ================================================================== S10/S11 panels, S12 pools
def boat_at(f): return boat_xy(f) + V((0, 0, level(f)))
B75 = V((BOAT_HOME.x, BOAT_HOME.y, 75.0))
PP, pp_h = plane_img('PhonePanel', os.path.join(TEX, 'phone_panel.png'), 1.5, V((0.2, -5.75, 75.0 + 2.5)), (math.radians(90), 0, math.radians(180)))
pop(PP, 3560, 9, f_out=3745)
DP, dp_h = plane_img('DivePanel', os.path.join(TEX, 'dive_panel.png'), 1.75, V((-1.85, -5.45, 75.25)), (math.radians(90), 0, math.radians(180)))
DP.location.z = 75.0 + 0.25 + dp_h / 2
pop(DP, 3752, 10, f_out=4500)
# panel-space -> world (the panel faces +Y; its +u axis is world -X)
def panel_pt(u, v, off=0.012):
    return V((DP.location.x + (0.5 - u) * 1.75, DP.location.y + off, DP.location.z + (v - 0.5) * dp_h))
U_LINE = 472 / 752.0; V_TOP = 1 - 196 / 1552.0; V_BOT = 1 - 1406 / 1552.0
SW_D, _ = plane_img('SwimmerDown', os.path.join(TEX, 'swimmer.png'), 0.22, panel_pt(U_LINE, V_TOP), (math.radians(90), 0, math.radians(180)))
SW_U, _ = plane_img('SwimmerUp', os.path.join(TEX, 'swimmer_up.png'), 0.22, panel_pt(U_LINE, V_BOT), (math.radians(90), 0, math.radians(180)))
PH_I, _ = plane_img('PhoneIcon', os.path.join(TEX, 'phone_icon.png'), 0.12, panel_pt(0.387, 0.113, 0.02), (math.radians(90), 0, math.radians(180)))
show_ranges(SW_D, [(3800, 4128)]); show_ranges(SW_U, [(4130, 4440)]); show_ranges(PH_I, [(3756, 4128)])
for f, v in ((3800, V_TOP - 0.03), (4120, V_BOT + 0.06)):
    SW_D.location = panel_pt(U_LINE, v, 0.016); SW_D.keyframe_insert('location', frame=f)
for f, v in ((4130, V_BOT + 0.06), (4420, V_TOP - 0.03)):
    SW_U.location = panel_pt(U_LINE, v, 0.016); SW_U.keyframe_insert('location', frame=f)
set_interp(SW_D, 'LINEAR'); set_interp(SW_U, 'LINEAR')
PH_C = OB.new('PhoneCarried', PH_I.data); C_DEV.objects.link(PH_C); PH_C.parent = SW_U; PH_C.location = (0.07, 0.0, 0.11) if False else (0.0, 0.005, -0.12)
PH_C.scale = (0.7, 0.7, 0.7); no_shadow(PH_C); show_ranges(PH_C, [(4130, 4440)])
ring('GrabRing', panel_pt(0.387, 0.113, 0.03), 0.1, LIME, 4124, 4160, 0.008, 10.0, normal=(0, 1, 0))
# timer 0:00 -> 2:30 (dive time at 1 m/s, 75 m down + 75 m up) on a dark pill at the panel top
M_TIMER = emat('TimerText', '#FFFFFF', 3.5)
tmr, tmr_key = gn_text('Timer', [('num', 'mm', 0), ':', ('num', 'ss', 0, 2)], 0.16, M_TIMER)
tmr.location = panel_pt(0.30, 0.80, 0.02); tmr.rotation_euler = (math.radians(90), 0, math.radians(180))
tb, _ = plane_img('TimerBack', os.path.join(TEX, 'pill.png'), 0.5, panel_pt(0.30, 0.80, 0.015), (math.radians(90), 0, math.radians(180)))
for f in range(3796, 4490, 2):
    secs = int(max(0, min(150, (f - 3800) / (4440 - 3800) * 150)))
    tmr_key(f, mm=float(secs // 60), ss=float(secs % 60))
const_interp(tmr)
for o in (tmr, tb): show_ranges(o, [(3790, 4500)])
ring('TimerRing', panel_pt(0.30, 0.80, 0.03), 0.3, LIME, 4440, 4500, 0.01, 10.0, normal=(0, 1, 0))
# S12: 8 stylised Olympic pools pop on the sea east of the boat (2 rows x 4), then fill amber with a lime stagger
M_TILE = bpy.data.materials.new('PoolTile'); M_TILE.use_nodes = True
Nt = M_TILE.node_tree.nodes; Lt = M_TILE.node_tree.links; Pt = Nt['Principled BSDF']
br_ = Nt.new('ShaderNodeTexBrick'); br_.inputs['Scale'].default_value = 6.0; br_.inputs['Color1'].default_value = (*srgb('#3EC6F0'), 1)
br_.inputs['Color2'].default_value = (*srgb('#5AD4F6'), 1); br_.inputs['Mortar'].default_value = (*srgb('#E8F8FF'), 1); br_.inputs['Mortar Size'].default_value = 0.03
Lt.new(br_.outputs['Color'], Pt.inputs['Base Color']); Pt.inputs['Roughness'].default_value = 0.2
M_RIM = mat_basic('PoolRim', '#F6F6F2', 0.35)
M_LANE = [mat_basic('LaneRed', '#E8322C', 0.4), mat_basic('LaneWhite', '#F4F4F4', 0.4)]
M_FILL = bpy.data.materials.new('PoolFill'); M_FILL.use_nodes = True
pf_ = M_FILL.node_tree.nodes['Principled BSDF']; pf_.inputs['Base Color'].default_value = (*srgb('#F8D55A'), 1); pf_.inputs['Roughness'].default_value = 0.05
pf_.inputs['Coat Weight'].default_value = 0.5
POOLS = []
for i in range(8):
    col_, row_ = i % 2, i // 2      # v204: an avenue of pools (2 x 4) south of the boat, behind MAIN as seen from the camera
    c_ = V((-3.3 + col_ * 6.6, -15.0 - row_ * 11.5, 75.0))
    root_ = OB.new(f'Pool{i}', None); C_DEV.objects.link(root_); root_.location = c_ + V((0, 0, 0.5)); root_.rotation_euler = (0, 0, math.radians(90))
    def pbox(nm, size, loc, mat):
        o = OB.new(nm, bpy.data.meshes.new(nm)); C_DEV.objects.link(o)
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts); bm.to_mesh(o.data); bm.free()
        o.data.materials.append(mat); o.parent = root_; o.location = loc; return o
    parts = [pbox(f'PoolFloor{i}', (10.0, 5.0, 0.12), (0, 0, -0.9), M_TILE)]
    for sx, sy, lx, ly in ((10.6, 0.3, 0, 2.65), (10.6, 0.3, 0, -2.65), (0.3, 5.6, 5.15, 0), (0.3, 5.6, -5.15, 0)):
        parts.append(pbox(f'PoolRim{i}_{lx}_{ly}', (sx, sy, 1.1), (lx, ly, -0.4), M_RIM))
    for j in range(1, 5):
        parts.append(pbox(f'PoolLane{i}_{j}', (10.0, 0.05, 0.05), (0, -2.5 + j * 1.0, 0.0), M_LANE[j % 2]))
    fill = pbox(f'PoolFill{i}', (10.0, 5.0, 0.04), (0, 0, -0.85), M_FILL)
    for f, z in ((4852 + i * 5, -0.85), (4880 + i * 5, 0.02)):
        fill.location.z = z; fill.keyframe_insert('location', index=2, frame=f)
    pop(root_, 4600 + i * 4, 8, f_out=5000, over=1.2)
    for o in parts + [fill]: show_ranges(o, [(4600 + i * 4, 5000)])
    pass   # v205: no 8 simultaneous lime rings (checklist: a single deliberate ring only)
    POOLS.append(root_)
# +20,000,000 L counter over the pools, and the honest note
M_CNT = mat_basic('CountInk', '#14263A', 0.5)     # dark ink: reads on the pale sea
cnt, cnt_key = gn_text('LitresCounter', ['+', ('num', 'mil', 0), ',000,000 L'], 2.6, M_CNT)
cnt.location = (0.0, -38.0, 75.0 + 9.0); cnt.rotation_euler = (math.radians(84), 0, math.radians(176))
for f in range(4690, 4760, 2):
    cnt_key(f, mil=float(max(1, min(20, round((f - 4692) / 60 * 20)))))
const_interp(cnt); show_ranges(cnt, [(4690, 5000)])
note = OB.new('NoteMM', bpy.data.curves.new('NoteMM', 'FONT')); C_DEV.objects.link(note)
note.data.body = 'level +0.3 mm'; note.data.font = logo_font; note.data.size = 1.0; note.data.align_x = 'CENTER'
note.data.materials.append(mat_basic('NoteInk', '#14263A', 0.5)); note.location = (0.0, -38.0, 75.0 + 7.0); note.rotation_euler = (math.radians(84), 0, math.radians(176))
no_shadow(note); show_ranges(note, [(4760, 5000)])

# ================================================================== the boat's logo decal (hull side, faces the camera side +Y)
BL, bl_h = plane_img('BoatLogo', os.path.join(HERE, '..', '..', 'assets', 'brand', 'DaKrasFilms_logo_dark.png'), 0.8, (0, 0, 0), (0, 0, 0), emit=0.9, one_sided=True)
# on the north tube's outer face (boat local +X, the side the S10-S11 camera sees), centred on the tube's widest line
BL.parent = BOAT; BL.matrix_parent_inverse = Matrix.Identity(4)
BL.location = (V((0.805, -0.35, 0.45)) - B_OFF) / B_SCALE.x; BL.rotation_euler = (math.radians(90), 0, math.radians(90))
BL.scale = (1 / B_SCALE.x,) * 3
show_ranges(BL, [(2150, FEND)])
# ================================================================== compositor rims (outline by object index) + grade
IDX = {}
def set_index(names, idx):
    for nm in names:
        o = OB.get(nm)
        if not o: continue
        for x in [o] + list(o.children_recursive):
            if x.type in ('MESH', 'CURVE', 'FONT'): x.pass_index = idx
set_index(['ESB'], 1); set_index(['Manhole'], 3); set_index(['SubPost-1', 'SubPost1', 'SubRail-1', 'SubRail1', 'SubBackWall', 'SubGlobe-1', 'SubGlobe1'], 4)
set_index(sc['CARS'], 5); set_index(['Bus'], 6); set_index(['TrafficLight0', 'TrafficLight1'], 7)
for nm in ('DrainFrame', 'DrainCurbMouth') + tuple(f'DrainBar{i}' for i in range(9)): set_index([nm], 2)
set_index(['Wall'], 8); set_index(['SurveyPole'], 9); set_index(['GaugeBoard'], 10); set_index(['PhoneIcon'], 11)
set_index(['ESB_Deck'], 12)
ng = bpy.data.node_groups.new('Comp', 'CompositorNodeTree'); sc.compositing_node_group = ng
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
N = ng.nodes; Lk = ng.links
rl_ = N.new('CompositorNodeRLayers'); out_ = N.new('NodeGroupOutput')
cur = rl_.outputs['Image']
def on(f, hold=36, peak=1.0, r=8): return [(1, 0.0), (f, 0.0), (f + r, peak), (f + r + hold, peak * 0.85), (f + 2 * r + hold, 0.0)]
# v205 HIGHLIGHT STYLE (client Dec 28): the subject's OWN outline glows neon only while the VO names it, ~0.3 s fades. No rings.
def on(f, hold=36, peak=1.0, r=18): return [(1, 0.0), (f, 0.0), (f + r, peak), (f + r + hold, peak * 0.9), (f + 2 * r + hold, 0.0)]
DEVS = [('drain', 2, LIME, on(528, 40)), ('manhole', 3, LIME, on(578, 36)), ('subway', 4, LIME, on(628, 46)),
        ('wall', 8, CYAN, on(1298, 36, 0.8)), ('esb_443', 1, CYAN, on(1542, 64)),
        ('bus', 6, LIME, on(2750, 36)), ('tlight', 7, LIME, on(2796, 50)), ('esb_s13', 1, CYAN, on(5460, 92))]
for name, idx, col, ramp in DEVS:
    idm = N.new('CompositorNodeIDMask'); idm.name = 'IDM_' + name
    Lk.new(rl_.outputs['Object Index'] if 'Object Index' in rl_.outputs else rl_.outputs['IndexOB'], idm.inputs['ID value'])
    idm.inputs['Index'].default_value = idx; idm.inputs['Anti-Alias'].default_value = True
    mb_ = N.new('CompositorNodeBlur'); mb_.name = 'MBL_' + name; Lk.new(idm.outputs['Alpha'], mb_.inputs['Image']); mb_.inputs['Size'].default_value = (3, 3)
    th = N.new('ShaderNodeMapRange'); th.clamp = True; th.inputs['From Min'].default_value = 0.3; th.inputs['From Max'].default_value = 0.65
    Lk.new(mb_.outputs['Image'], th.inputs['Value']); msk = th.outputs['Result']
    st = N.new('ShaderNodeValue'); st.name = 'STR_' + name
    for f, v in ramp:
        st.outputs[0].default_value = v; st.outputs[0].keyframe_insert('default_value', frame=f)
    dl = N.new('CompositorNodeDilateErode'); dl.name = 'DIL_' + name; Lk.new(msk, dl.inputs['Mask'])
    try: dl.inputs['Type'].default_value = 'Distance'
    except Exception: pass
    dl.inputs['Size'].default_value = 5
    sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.use_clamp = True; Lk.new(dl.outputs['Mask'], sub.inputs[0]); Lk.new(msk, sub.inputs[1])
    gl = N.new('CompositorNodeBlur'); gl.name = 'BLR_' + name; Lk.new(sub.outputs[0], gl.inputs['Image']); gl.inputs['Size'].default_value = (2, 2)
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.use_clamp = True; Lk.new(gl.outputs['Image'], mul.inputs[0]); Lk.new(st.outputs[0], mul.inputs[1])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'; mx.clamp_result = True
    Lk.new(mul.outputs[0], mx.inputs['Factor']); Lk.new(cur, mx.inputs[6]); mx.inputs[7].default_value = (*srgb(col), 1)
    cur = mx.outputs[2]
Lk.new(cur, out_.inputs[0])
# grade: AgX Punchy, lifted exposure (NL-K targets checked with grade_metrics.py)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.35
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.35
sc.render.compositor_device = 'CPU'
# soft frontal fill that travels with the camera (no shadows): keeps faces and shaded street fronts readable
fill = OB.new('CamFill', bpy.data.lights.new('CamFill', 'SUN')); C_DEV.objects.link(fill); fill.parent = cam
fill.data.energy = 0.8; fill.data.use_shadow = False; fill.data.color = srgb('#FFF4E8'); fill.rotation_euler = (math.radians(-12), math.radians(8), 0)

# ================================================================== v205 cleanup (client rework Dec 28 + MASTER_CHECKLIST)
# no HUD pills / panels / phone graphics, no rings or circles, no diagram dashes or glowing seal discs, no logos in the scene
KILL = ('Pill', 'PillBack', 'PillText', 'DashDrain', 'DashSewer', 'DashSubway', 'OutfallRing', 'SealRing', 'SealDisc', 'PoleRing',
        'GaugeRing', 'TowerRing', 'DeckRing', 'LowerFloors', 'PhonePanel', 'DivePanel', 'SwimmerDown', 'SwimmerUp', 'PhoneIcon',
        'PhoneCarried', 'GrabRing', 'TimerRing', 'Timer', 'TimerBack', 'Pool', 'LitresCounter', 'NoteMM', 'BoatLogo',
        'LogoPlate', 'LogoBacker', 'LogoLeg')
nk = 0
for o in list(bpy.data.objects):
    if o.name.startswith(KILL) and o.name != 'PoolsOut':
        bpy.data.objects.remove(o, do_unlink=True); nk += 1
print('V205_REMOVED', nk)
PILL = OB.new('PillDummy', None)          # film_camera.py still keys pill_place(); the dummy carries those keys, nothing renders
pill_bg = pill_t = PILL
def pill_place(f, lens): pass
# a plain grey boat (no print): every light hull/tube material goes mid-grey
for o in [BOAT] + list(BOAT.children_recursive):
    for sl in getattr(o, 'material_slots', []):
        m = sl.material
        if m and m.use_nodes and 'Principled BSDF' in m.node_tree.nodes:
            p = m.node_tree.nodes['Principled BSDF']; c = p.inputs['Base Color'].default_value
            if not p.inputs['Base Color'].links and (c[0] + c[1] + c[2]) / 3 > 0.35: p.inputs['Base Color'].default_value = (*srgb('#8D9399'), 1)
            elif p.inputs['Base Color'].links:
                mx_ = m.node_tree.nodes.new('ShaderNodeHueSaturation'); mx_.inputs['Saturation'].default_value = 0.0; mx_.inputs['Value'].default_value = 0.62
                src_ = p.inputs['Base Color'].links[0].from_socket; m.node_tree.links.new(src_, mx_.inputs['Color']); m.node_tree.links.new(mx_.outputs[0], p.inputs['Base Color'])
