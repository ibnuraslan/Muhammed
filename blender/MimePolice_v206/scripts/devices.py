# exec'd from shots.py: highlight devices (compositor outlines/fills by object index, 3D rings/pins/X/path/counter/chart
# graphics), the NL-K grade, then camera.py.
vl.use_pass_object_index = True
LIME, PINK, CYAN, RED = '#B6FF3A', '#FF5FB0', '#38E8F0', '#FF3A3A'
def set_index(objs, idx):
    for o in objs: o.pass_index = idx
set_index(MAIN.meshes + [BERET], 1); set_index([NOTE], 3); set_index([cap_hero], 4); set_index([PAD_BELT], 5)
set_index(OLDER.meshes, 6); set_index([PAD_BONNET], 7); set_index(CAPS, 8); set_index([OB['TrafficLight']], 9)
set_index(WOMAN.meshes, 11); set_index(CARDS, 12); set_index([TAXI] + list(TAXI.children), 13); set_index(ZEBRA, 20); set_index([ZEBRA[0]], 21)
set_index(SECOND.meshes, 17); set_index(YOUNG.meshes, 14); set_index([PAD_PILE], 15); set_index(NOTE2, 16)

def pop(o, f_in, dur=7, f_out=None, s1=1.0, over=1.18):
    key_hide(o, max(1, f_in - 1), True); key_hide(o, f_in, False)
    for f, s in ((max(1, f_in - 1), 0.001), (f_in, 0.001), (f_in + int(dur * 0.65), s1 * over), (f_in + dur, s1)):
        o.scale = (s, s, s); o.keyframe_insert('scale', frame=f)
    if f_out:
        o.scale = (s1, s1, s1); o.keyframe_insert('scale', frame=f_out - 6); o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=f_out)
        key_hide(o, f_out + 1, True)

def ring(name, loc, normal, radius, col, f_in, f_out, minor=0.004, strength=10.0, parent=None):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = minor; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(63); sp.use_cyclic_u = True
    for i in range(64):
        a = 2 * math.pi * i / 64; sp.points[i].co = (radius * math.cos(a), radius * math.sin(a), 0, 1)
    o = OB.new(name, cu); C_DEV.objects.link(o); cu.materials.append(emit_mat(name + '_M', col, strength))
    if parent: o.parent = parent
    o.location = loc; o.rotation_euler = V(normal).to_track_quat('Z', 'Y').to_euler()
    o.visible_shadow = False
    pop(o, f_in, 7, f_out=f_out, over=1.2)
    return o

# ---------------- D7 red pins over the city's intersections (S4b, "widespread" f440-500) + pulse rings
M_PIN = emit_mat('PinRed', '#FF2E2E', 7.0)
pins = [(-26, 0), (14, 0), (40, 0), (-50, 0), (14, 24), (14, -24), (-26, 30), (40, 32), (-50, -30), (40, -28), (-10, 50), (28, 50), (-26, -46), (14, 62)]
for k, (x, y) in enumerate(pins):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.0, radius2=0.9, depth=2.2, matrix=Matrix.Translation((0, 0, 1.1)))
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1.05, matrix=Matrix.Translation((0, 0, 2.6)))
    me = bpy.data.meshes.new('Pin'); bm.to_mesh(me); bm.free(); me.materials.append(M_PIN)
    for p in me.polygons: p.use_smooth = True
    o = OB.new(f'Pin{k:02d}', me); C_DEV.objects.link(o); o.location = (x, y, 12.0 if abs(y) > 10 else 8.0); o.visible_shadow = False
    key_hide(o, 1, True)   # v205: no pins over the aerial
    pop(o, 445 + k * 4, 7, f_out=506, s1=3.2, over=1.3)
    pass  # v205: no rings (client rule) -- ring(f'PinRing{k:02d}', (x, y, (12.0 if abs(y) > 10 else 8.0) + 0.05), (0, 0, 1), 4.5, RED, 449 + k * 4, 506, minor=0.2, strength=6.0)
# ---------------- D8 lime ring snaps round MAIN on the corner (S6c, "different" f1021)
pass  # v205: no rings (client rule) -- ring('MainRing', V((MC[0] - 0.2, MC[1] - 0.2, 0.16)), (0, 0, 1), 0.62, LIME, 1021, 1046, minor=0.018, strength=8.0)
# ---------------- D7 red X over the ticket pad in the caps (S8a, "tickets" f1225)
M_X = emit_mat('RedX', '#E81E1E', 3.5)
for k, a in enumerate((45, -45)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(0.30, 0.035, 0.008), verts=bm.verts)
    me = bpy.data.meshes.new('XBar'); bm.to_mesh(me); bm.free(); me.materials.append(M_X)
    o = OB.new(f'RedX{k}', me); C_DEV.objects.link(o); o.location = PAD_PILE.location + V((0, 0, 0.06 + 0.002 * k)); o.rotation_euler = (0, 0, math.radians(a + 25))
    o.visible_shadow = False
    # "draw" the stroke: scale x 0 -> 1 over 8 frames, second stroke after the first
    key_hide(o, 1, True)   # v205: no red X / ticket pad insert
    for f, sx in ((1225 + k * 9, 0.02), (1233 + k * 9, 1.0)):
        o.scale = (sx, 1, 1); o.keyframe_insert('scale', frame=f)
# ---------------- D8 lime ring on the taxi's steering wheel (S9a "imitate" f1406)
pass  # v205: no rings (client rule) -- ring('HornRing', WHEEL_C + V((0.01, 0, 0.02)), (-0.35, 0, 1), 0.2, LIME, 1406, 1432, minor=0.008, strength=8.0, parent=TAXI)
# ---------------- D7 red dotted path of her line outside the zebra (S9c "jaywalkers" f1520)
M_DASH = emit_mat('PathDash', '#FF3A2A', 6.0)
p0, p1 = V((-8.6, -4.5, 0.02)), V((-7.8, 4.7, 0.02))
for k in range(16):
    t = k / 15.0; p = p0.lerp(p1, t); p.z = 0.17 if abs(p.y) > 4.11 else 0.02
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(0.10, 0.26, 0.01), verts=bm.verts)
    me = bpy.data.meshes.new('Dash'); bm.to_mesh(me); bm.free(); me.materials.append(M_DASH)
    o = OB.new(f'PathDash{k:02d}', me); C_DEV.objects.link(o); o.location = p; o.visible_shadow = False
    o.rotation_euler = (0, 0, math.atan2(p1.y - p0.y, p1.x - p0.x) - math.pi / 2)
    key_hide(o, 1, True)   # v206: no glowing strips on the crosswalk

# ---------------- D6 counter "≈2,000" (S5c f768-830, held to f870)
logo_font = bpy.data.fonts.load(os.path.abspath(os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')), check_existing=True)
def gn_counter(name, prefix, suffix, col, size):
    o = OB.new(name, bpy.data.meshes.new(name)); C_DEV.objects.link(o)
    md = o.modifiers.new('GN', 'NODES'); ng = bpy.data.node_groups.new(name + 'GN', 'GeometryNodeTree'); md.node_group = ng
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Count', in_out='INPUT', socket_type='NodeSocketInt')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    Nn = ng.nodes; Ln = ng.links; gi = Nn.new('NodeGroupInput'); go = Nn.new('NodeGroupOutput')
    vs = Nn.new('FunctionNodeValueToString'); Ln.new(gi.outputs['Count'], vs.inputs[0])
    js = Nn.new('GeometryNodeStringJoin')
    s_a = Nn.new('FunctionNodeInputString'); s_a.string = prefix
    s_b = Nn.new('FunctionNodeInputString'); s_b.string = suffix
    Ln.new(s_b.outputs[0], js.inputs['Strings']); Ln.new(vs.outputs[0], js.inputs['Strings']); Ln.new(s_a.outputs[0], js.inputs['Strings'])
    s2c = Nn.new('GeometryNodeStringToCurves'); Ln.new(js.outputs[0], s2c.inputs['String'])
    s2c.inputs['Font'].default_value = logo_font; s2c.inputs['Size'].default_value = size
    try:
        s2c.inputs['Align X'].default_value = 'Center'; s2c.inputs['Align Y'].default_value = 'Middle'
    except Exception:
        s2c.align_x = 'CENTER'; s2c.align_y = 'MIDDLE'
    rl = Nn.new('GeometryNodeRealizeInstances'); Ln.new(s2c.outputs['Curve Instances'], rl.inputs[0])
    fcn = Nn.new('GeometryNodeFillCurve'); Ln.new(rl.outputs[0], fcn.inputs[0])
    ex = Nn.new('GeometryNodeExtrudeMesh'); ex.mode = 'FACES'; Ln.new(fcn.outputs[0], ex.inputs['Mesh']); ex.inputs['Offset Scale'].default_value = size * 0.08
    jn = Nn.new('GeometryNodeJoinGeometry'); Ln.new(ex.outputs['Mesh'], jn.inputs[0]); Ln.new(fcn.outputs[0], jn.inputs[0])
    smt = Nn.new('GeometryNodeSetMaterial'); Ln.new(jn.outputs[0], smt.inputs['Geometry']); smt.inputs['Material'].default_value = emit_mat(name + 'M', col, 6.0)
    Ln.new(smt.outputs[0], go.inputs[0])
    ids_ = {s.name: s.identifier for s in ng.interface.items_tree if getattr(s, 'in_out', '') == 'INPUT'}
    o.visible_shadow = False
    return o, md, ids_
cnt, cmd, cids = gn_counter('CapCounter', '\u2248', '', LIME, 0.9)
# the comma: render the number with a thousands separator by splitting (≈1,234): use two counters? keep it simple: count by 1 to 2000 with the separator in the suffix logic
for f in range(760, 871):
    v = 0 if f < 768 else min(2000, int(round(2000 * ((f - 768) / 62.0) ** 0.8)))
    getattr(cmd.properties.inputs, cids['Count']).value = v
    cnt.keyframe_insert(f'modifiers["GN"].properties.inputs.{cids["Count"]}.value', frame=f)
for fcu in iter_fcurves(cnt.animation_data.action):
    for k in fcu.keyframe_points: k.interpolation = 'CONSTANT'
show_ranges(cnt, [(FEND + 5, FEND + 6)])   # v205: no floating HUD counter (director audit)

# ---------------- chart graphics (S13): emissive frame behind the bars, title, "reportedly", the -50% readout
M_FRAME = emit_mat('ChartFrame', CYAN, 5.0)
cu = bpy.data.curves.new('ChartFrame', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.025
sp = cu.splines.new('POLY'); sp.points.add(3); sp.use_cyclic_u = True
for i, (y, z) in enumerate(((-3.7, 0.02), (3.7, 0.02), (3.7, 2.25), (-3.7, 2.25))): sp.points[i].co = (-0.45, y, z, 1)
fr = OB.new('ChartFrame', cu); C_DEV.objects.link(fr); cu.materials.append(M_FRAME); fr.visible_shadow = False
key_hide(fr, 1, True)   # v205: no glowing frame around the chart
M_TITLE = img_mat('ChartTitle', os.path.join(TEX, 'chart_title.png'), alpha=True, emit=3.0)
ti = plane('ChartTitle', 4.6, 0.75, M_TITLE, c=C_DEV); ti.location = (-0.42, 0.0, 1.95); ti.rotation_euler = (math.radians(90), 0, math.radians(90)); ti.visible_shadow = False
pop(ti, 2484, 8)
M_REP = img_mat('ChartRep', os.path.join(TEX, 'chart_reportedly.png'), alpha=True, emit=2.0)
rp = plane('ChartReportedly', 1.2, 0.21, M_REP, c=C_DEV); rp.location = (-0.42, 2.7, 1.68); rp.rotation_euler = (math.radians(90), 0, math.radians(90)); rp.visible_shadow = False
pop(rp, 2517, 8)
cnt2, cmd2, cids2 = gn_counter('HalfReadout', '-', '%+', LIME, 0.5)
for f in range(2590, FEND + 1, 2):
    v = min(50, int(round(50 * min(1.0, (f - 2598) / 20.0)))) if f >= 2598 else 0
    getattr(cmd2.properties.inputs, cids2['Count']).value = v
    cnt2.keyframe_insert(f'modifiers["GN"].properties.inputs.{cids2["Count"]}.value', frame=f)
for fcu in iter_fcurves(cnt2.animation_data.action):
    for k in fcu.keyframe_points: k.interpolation = 'CONSTANT'
cnt2.location = (0.30, -4.0, 1.3); cnt2.rotation_euler = (math.radians(90), 0, math.radians(90))
show_ranges(cnt2, [(FEND + 5, FEND + 6)])   # v205: no floating readout number (director: no HUD numbers)
# the last bar glows lime once it is under half (f2600+): its own material with keyed emission
M_BAR = mat_basic('BarLime', '#F4F4EE', 0.45)
pb_ = M_BAR.node_tree.nodes['Principled BSDF']; pb_.inputs['Emission Color'].default_value = (*srgb(LIME), 1)
for f, v in ((1, 0.0), (FEND, 0.0)):   # v205: no colour change, the bar keeps its colour (outline instead)
    pb_.inputs['Emission Strength'].default_value = v; pb_.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
ZEBRA[0].data.materials[0] = M_BAR

# ---------------- compositor: outlines / fills by object index, then the grade
ng = bpy.data.node_groups.new('Comp', 'CompositorNodeTree'); sc.compositing_node_group = ng
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
N = ng.nodes; Lk = ng.links
rl_ = N.new('CompositorNodeRLayers'); out_ = N.new('NodeGroupOutput')
cur = rl_.outputs['Image']
DEV = []
def dev(name, idx, col, kind, ramp): DEV.append((name, idx, col, kind, ramp))
def on(f, hold=36, peak=1.0, r=8): return [(1, 0.0), (f, 0.0), (f + r, peak), (f + r + hold, peak * 0.85), (f + 2 * r + hold, 0.0)]
# v205: dev('note_rim', 3, LIME, 'outline', on(1, 30, r=4))   # removed: highlights only while the VO names the subject
# v202: dev('cap_rim', 4, CYAN, 'outline', on(158, 10))   # removed (director: stray outline)
# v205: dev('note_glow', 3, LIME, 'fill', on(205, 22))   # removed: highlights only while the VO names the subject
# v202: dev('notes_rim', 16, LIME, 'outline', on(384, 34))   # removed (director: stray outline)
# v202: dev('mayor_rim', 6, LIME, 'outline', on(506, 12))   # removed (director: stray outline)
# v205: dev('bonnetpad_rim', 7, RED, 'outline', on(560, 28))   # removed: highlights only while the VO names the subject
# v205: dev('caps_glow', 8, LIME, 'fill', on(843, 18, 0.7))   # removed: highlights only while the VO names the subject
# v202: dev('main_rim', 1, LIME, 'outline', on(1116, 26))   # removed (director: stray outline)
# v205: dev('tl_rim', 9, CYAN, 'outline', on(1340, 22))   # removed: highlights only while the VO names the subject
# v202: dev('woman_rim', 11, RED, 'outline', on(1597, 20))   # removed (director: stray outline)
# v202: dev('main_exact', 1, CYAN, 'outline', on(1759, 24))   # removed (director: stray outline)
# v205: dev('zebra_rim', 20, LIME, 'outline', on(1990, 14))   # removed: highlights only while the VO names the subject
# v205: dev('cards_glow', 12, LIME, 'fill', on(2085, 30))   # removed: highlights only while the VO names the subject
# v203: dev('taxi_rim', 13, RED, 'outline', on(2258, 22))   # removed (director: red outline on the foreground taxi)
# v205 HIGHLIGHT RULE: the subject's own silhouette glows neon only while the VO names it, 0.3 s (18 f) fades
dev('money_hl', 3, LIME, 'outline', on(189, 22, r=18))        # "some money" 3.14-4.10 s
dev('officer_hl', 17, LIME, 'outline', on(827, 43, r=18))     # "traffic officers": ONE subject, the cop walking off
dev('woman_hl', 11, LIME, 'outline', on(1501, 25, r=18))      # "and jaywalkers" 25.0-26.0 s: the jaywalker herself
dev('cards_hl', 12, LIME, 'outline', on(2085, 51, r=18))      # "thumbs down signs" 34.74-36.18 s
dev('bar_hl', 21, LIME, 'outline', on(2576, 64, r=18))        # "by more than half" 42.92-44.58 s (the last bar)
def comp_dev(name, idx, col, kind, ramp):
    global cur
    idm = N.new('CompositorNodeIDMask'); idm.name = 'IDM_' + name
    Lk.new(rl_.outputs['Object Index'] if 'Object Index' in rl_.outputs else rl_.outputs['IndexOB'], idm.inputs['ID value'])
    idm.inputs['Index'].default_value = idx; idm.inputs['Anti-Alias'].default_value = True
    mb_ = N.new('CompositorNodeBlur'); mb_.name = 'MBL_' + name; Lk.new(idm.outputs['Alpha'], mb_.inputs['Image']); mb_.inputs['Size'].default_value = (4, 4)
    th = N.new('ShaderNodeMapRange'); th.clamp = True; th.inputs['From Min'].default_value = 0.3; th.inputs['From Max'].default_value = 0.65
    Lk.new(mb_.outputs['Image'], th.inputs['Value']); msk = th.outputs['Result']
    st = N.new('ShaderNodeValue'); st.name = 'STR_' + name
    for f, v in ramp:
        st.outputs[0].default_value = v; st.outputs[0].keyframe_insert('default_value', frame=f)
    if kind == 'outline':
        dl = N.new('CompositorNodeDilateErode'); dl.name = 'DIL_' + name; Lk.new(msk, dl.inputs['Mask'])
        try: dl.inputs['Type'].default_value = 'Distance'
        except Exception: pass
        dl.inputs['Size'].default_value = 5
        sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.use_clamp = True; Lk.new(dl.outputs['Mask'], sub.inputs[0]); Lk.new(msk, sub.inputs[1])
        bl = N.new('CompositorNodeBlur'); bl.name = 'BLR_' + name; Lk.new(sub.outputs[0], bl.inputs['Image']); bl.inputs['Size'].default_value = (3, 3)
        edge = bl.outputs['Image']; gain = 1.6; blend = 'ADD'
    else:
        edge = msk; gain = 0.55; blend = 'SCREEN'
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; Lk.new(edge, mul.inputs[0]); Lk.new(st.outputs[0], mul.inputs[1])
    mul2 = N.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; Lk.new(mul.outputs[0], mul2.inputs[0]); mul2.inputs[1].default_value = gain
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = blend; mx.clamp_factor = False
    Lk.new(mul2.outputs[0], mx.inputs['Factor']); Lk.new(cur, mx.inputs[6]); mx.inputs[7].default_value = (*srgb(col), 1)
    cur = mx.outputs[2]
for d_ in DEV: comp_dev(*d_)
gl = N.new('CompositorNodeGlare'); gl.name = 'Glare'; Lk.new(cur, gl.inputs['Image'])
try:
    gl.inputs['Type'].default_value = 'Fog Glow'; gl.inputs['Threshold'].default_value = 1.0; gl.inputs['Strength'].default_value = 0.5
except Exception as e: print('glare', e)
cur = gl.outputs['Image']
cv = N.new('CompositorNodeCurveRGB'); cv.name = 'Grade'; Lk.new(cur, cv.inputs['Image'])
c = cv.mapping.curves[3]; c.points[0].location = (0.0, 0.022); c.points[1].location = (1.0, 1.0)
c.points.new(0.06, 0.045); c.points.new(0.25, 0.20); c.points.new(0.75, 0.82); cv.mapping.update()
hs = N.new('CompositorNodeHueSat'); hs.name = 'Sat'; Lk.new(cv.outputs['Image'], hs.inputs['Image']); hs.inputs['Saturation'].default_value = 1.06
el = N.new('CompositorNodeEllipseMask'); el.inputs['Size'].default_value = (0.95, 0.85)
bl = N.new('CompositorNodeBlur'); Lk.new(el.outputs['Mask'], bl.inputs['Image']); bl.inputs['Size'].default_value = (220, 220)
vm = N.new('ShaderNodeMapRange'); Lk.new(bl.outputs['Image'], vm.inputs['Value']); vm.inputs['To Min'].default_value = 0.85; vm.inputs['To Max'].default_value = 1.0
vx = N.new('ShaderNodeMix'); vx.data_type = 'RGBA'; vx.blend_type = 'MULTIPLY'; vx.inputs['Factor'].default_value = 1.0
Lk.new(hs.outputs['Image'], vx.inputs[6]); Lk.new(vm.outputs['Result'], vx.inputs[7])
Lk.new(vx.outputs[2], out_.inputs[0])
sc.render.use_compositing = True; sc.render.compositor_device = 'CPU'
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
sc.view_settings.exposure = 0.0
print('DEVICES_DONE', len(DEV))
exec(open(os.path.join(HERE, 'camera.py')).read())
