# exec'd after perf.py: number devices (geometry-node counters with keyed integers), the TALLY board, pins/flags,
# compositor highlight outlines by object index, and the grade.
vl.use_pass_object_index = True
LIME, CYAN, RED, YEL, GRN = '#B6FF3A', '#38E8F0', '#FF3A3A', '#FFD43A', '#3CFF7A'
M_LED = emit_mat('LED_Yellow', '#FFC93A', 9.0)
M_LED_G = emit_mat('LED_Green', '#3CFF7A', 9.0)
M_LED_R = emit_mat('LED_Red', '#FF4A3A', 9.0)
M_LCD_TXT = emit_mat('LCD_Txt', '#B6FF8A', 7.0)
M_INK = mat_basic('PaintWhite', '#F7F5EC', 0.6)

# ---------------------------------------------------------------- the counter node group: Prefix + N (grouped by thousands) + Suffix
def counter_group():
    ng = bpy.data.node_groups.new('CounterGN', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('N', in_out='INPUT', socket_type='NodeSocketInt')
    ng.interface.new_socket('Prefix', in_out='INPUT', socket_type='NodeSocketString')
    ng.interface.new_socket('Suffix', in_out='INPUT', socket_type='NodeSocketString')
    ng.interface.new_socket('Size', in_out='INPUT', socket_type='NodeSocketFloat')
    ng.interface.new_socket('Material', in_out='INPUT', socket_type='NodeSocketMaterial')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; L = ng.links; gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    def math(op, a, b=None, val=None):
        m = N.new('ShaderNodeMath'); m.operation = op
        L.new(a, m.inputs[0])
        if b is not None: L.new(b, m.inputs[1])
        elif val is not None: m.inputs[1].default_value = val
        return m.outputs[0]
    hi = math('FLOOR', math('DIVIDE', gi.outputs['N'], val=1000.0))
    lo = math('MODULO', gi.outputs['N'], val=1000.0)
    def v2s(x):
        n = N.new('FunctionNodeValueToString'); L.new(x, n.inputs['Value']); return n.outputs[0]
    s_lo = N.new('GeometryNodeStringJoin')
    lo_pad = N.new('FunctionNodeSliceString'); L.new(v2s(math('ADD', lo, val=1000.0)), lo_pad.inputs['String'])
    lo_pad.inputs['Position'].default_value = 1; lo_pad.inputs['Length'].default_value = 3
    comma = N.new('FunctionNodeInputString'); comma.string = ','
    big = N.new('GeometryNodeStringJoin')
    # multi-input order is reverse of link creation: link last piece first
    L.new(lo_pad.outputs[0], big.inputs['Strings']); L.new(comma.outputs[0], big.inputs['Strings']); L.new(v2s(hi), big.inputs['Strings'])
    ge = math('GREATER_THAN', gi.outputs['N'], val=999.5)
    sw = N.new('GeometryNodeSwitch'); sw.input_type = 'STRING'; L.new(ge, sw.inputs['Switch'])
    L.new(v2s(gi.outputs['N']), sw.inputs['False']); L.new(big.outputs[0], sw.inputs['True'])
    full = N.new('GeometryNodeStringJoin')
    L.new(gi.outputs['Suffix'], full.inputs['Strings']); L.new(sw.outputs[0], full.inputs['Strings']); L.new(gi.outputs['Prefix'], full.inputs['Strings'])
    s2c = N.new('GeometryNodeStringToCurves'); L.new(full.outputs[0], s2c.inputs['String'])
    s2c.inputs['Font'].default_value = FONT; L.new(gi.outputs['Size'], s2c.inputs['Size'])
    try:
        s2c.inputs['Align X'].default_value = 'Center'; s2c.inputs['Align Y'].default_value = 'Middle'
    except Exception:
        s2c.align_x = 'CENTER'; s2c.align_y = 'MIDDLE'
    rl = N.new('GeometryNodeRealizeInstances'); L.new(s2c.outputs['Curve Instances'], rl.inputs[0])
    fc = N.new('GeometryNodeFillCurve'); L.new(rl.outputs[0], fc.inputs[0])
    ex = N.new('GeometryNodeExtrudeMesh'); ex.mode = 'FACES'; L.new(fc.outputs[0], ex.inputs['Mesh']); ex.inputs['Offset Scale'].default_value = 0.004
    jn = N.new('GeometryNodeJoinGeometry'); L.new(ex.outputs['Mesh'], jn.inputs[0]); L.new(fc.outputs[0], jn.inputs[0])
    sm = N.new('GeometryNodeSetMaterial'); L.new(jn.outputs[0], sm.inputs['Geometry']); L.new(gi.outputs['Material'], sm.inputs['Material'])
    L.new(sm.outputs[0], go.inputs[0])
    return ng
CNT_NG = counter_group()
def counter(name, loc, normal, size, mat, prefix='', suffix='', keys=((1, 0),), coll_=None, ranges=None):
    o = OB.new(name, bpy.data.meshes.new(name)); (coll_ or C_SET).objects.link(o)
    md = o.modifiers.new('GN', 'NODES'); md.node_group = CNT_NG
    ids = {s.name: s.identifier for s in CNT_NG.interface.items_tree if getattr(s, 'in_out', '') == 'INPUT'}
    pin_ = md.properties.inputs
    getattr(pin_, ids['Prefix']).value = prefix; getattr(pin_, ids['Suffix']).value = suffix
    getattr(pin_, ids['Size']).value = size; getattr(pin_, ids['Material']).value = mat
    for f, v in keys:
        getattr(pin_, ids['N']).value = int(v); o.keyframe_insert(f'modifiers["GN"].properties.inputs.{ids["N"]}.value', frame=f)
    for fcu in iter_fcurves(o.animation_data.action):
        for k in fcu.keyframe_points: k.interpolation = 'CONSTANT'
    o.location = loc
    z = V(normal).normalized(); x = V((0, 0, 1)).cross(z)
    if x.length < 1e-4: x = V((1, 0, 0))
    x.normalize(); y = z.cross(x); o.rotation_euler = Matrix((x, y, z)).transposed().to_euler()
    o.visible_shadow = False
    if ranges: show_ranges(o, ranges)
    return o
def roll(f0, f1, v0, v1, step=2, curve=2.2):
    out = [(f0 - 1, v0)]
    for f in range(f0, f1 + 1, step):
        t = (f - f0) / max(1, f1 - f0); out.append((f, round(v0 + (v1 - v0) * (1 - (1 - t) ** curve))))
    out.append((f1 + 1, v1)); return out
def pop(o, f_in, dur=7, s1=1.0, over=1.2, f_out=None):
    key_hide(o, max(1, f_in - 1), True); key_hide(o, f_in, False)
    for f, s in ((max(1, f_in - 1), 0.001), (f_in, 0.001), (f_in + int(dur * 0.65), s1 * over), (f_in + dur, s1)):
        o.scale = (s, s, s); o.keyframe_insert('scale', frame=f)
    if f_out:
        o.scale = (s1,) * 3; o.keyframe_insert('scale', frame=f_out - 6); o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=f_out); key_hide(o, f_out + 1, True)

# ---------------------------------------------------------------- the TALLY board over the dock (faces -Y into the hall)
C_BRD = coll('BOARD')
BP = BOARD_P
box('TallyFrame', (9.4, 0.22, 2.9), BP + V((0, 0.02, 0)), M_YELLOW, coll_=C_BRD, bev=0.03)
box('TallyPanel', (9.0, 0.24, 2.5), BP, M_DARK, coll_=C_BRD, bev=0.02)
FRONT = BP.y - 0.125
for k in range(18):                       # LED pixel grid texture lines (subtle) so the board reads as hardware
    box(f'TallyRow{k}', (8.8, 0.004, 0.006), V((BP.x, FRONT - 0.001, BP.z - 1.15 + k * 0.135)), mat_basic('TallyGrid', '#29323A', 0.5), coll_=C_BRD)
counter('Tally392', V((BP.x, FRONT - 0.01, BP.z + 0.42)), (0, -1, 0), 0.95, M_LED, '', ',000,000,000', roll(612, 680, 0, 392), C_BRD, [(600, 3499)])
text_obj('TallySheets', 'SHEETS OF PAPER', 0.42, V((BP.x, FRONT - 0.01, BP.z - 0.55)), (math.pi / 2, 0, 0), M_LED, C_BRD)
show_ranges(OB['TallySheets'], [(600, 1940)])
counter('Tally9T', V((BP.x, FRONT - 0.01, BP.z + 0.42)), (0, -1, 0), 0.82, M_LED, '', ',000,000,000', roll(3505, 3590, 0, 9000), C_BRD, [(3500, FEND)])
text_obj('TallyNew', 'NEW EMAILS WAITING', 0.40, V((BP.x, FRONT - 0.01, BP.z - 0.55)), (math.pi / 2, 0, 0), M_LED, C_BRD)
show_ranges(OB['TallyNew'], [(3500, FEND)])
# split row (B12, 1950): DELIVERED + check (green) | READ + cross (red, blinking) ; READ check green at 3290
def check(name, c, s, mat, coll_):
    a = box(name + 'a', (0.03, 0.02, 0.22 * s), c + V((-0.10 * s, 0, -0.05 * s)), mat, coll_=coll_); a.rotation_euler = (0, math.radians(40), 0)
    b = box(name + 'b', (0.03, 0.02, 0.44 * s), c + V((0.06 * s, 0, 0.02 * s)), mat, coll_=coll_); b.rotation_euler = (0, math.radians(-35), 0)
    return [a, b]
def cross(name, c, s, mat, coll_):
    a = box(name + 'a', (0.03, 0.02, 0.42 * s), c, mat, coll_=coll_); a.rotation_euler = (0, math.radians(45), 0)
    b = box(name + 'b', (0.03, 0.02, 0.42 * s), c, mat, coll_=coll_); b.rotation_euler = (0, math.radians(-45), 0)
    return [a, b]
ROW = BP.z - 0.62
dl = text_obj('TallyDelivered', 'DELIVERED', 0.36, V((BP.x - 2.0, FRONT - 0.01, ROW)), (math.pi / 2, 0, 0), M_LED_G, C_BRD)
rd = text_obj('TallyRead', 'READ', 0.36, V((BP.x + 2.0, FRONT - 0.01, ROW)), (math.pi / 2, 0, 0), M_LED_R, C_BRD)
rdg = text_obj('TallyReadG', 'READ', 0.36, V((BP.x + 2.0, FRONT - 0.01, ROW)), (math.pi / 2, 0, 0), M_LED_G, C_BRD)
ck_d = check('TallyChkD', V((BP.x - 0.25, FRONT - 0.02, ROW)), 1.0, M_LED_G, C_BRD)
cr_r = cross('TallyXR', V((BP.x + 3.35, FRONT - 0.02, ROW)), 1.0, M_LED_R, C_BRD)
ck_r = check('TallyChkR', V((BP.x + 3.35, FRONT - 0.02, ROW)), 1.0, M_LED_G, C_BRD)
box('TallyDivider', (0.03, 0.01, 0.6), V((BP.x + 0.6, FRONT - 0.01, ROW)), mat_basic('Div', '#55606A', 0.5), coll_=C_BRD)
for o in [dl] + ck_d: show_ranges(o, [(1950, 3499)])
blink = [(1990 + 10 * k, 1995 + 10 * k) for k in range(5)]
for o in [rd] + cr_r: show_ranges(o, [(1950, 1989)] + blink + [(2040, 3289)])
for o in [rdg] + ck_r: show_ranges(o, [(3290, 3499)])
# ---------------------------------------------------------------- scale readout (B05) "2,000,000 t"
counter('ScaleCount', SC_LCD.location + V((-0.012, 0, 0)), (-1, 0, 0), 0.30, M_LCD_TXT, '', ',000 t', roll(738, 795, 0, 2000), C_SET, [(690, 846)])
# ---------------------------------------------------------------- yard paint "100,000 TRUCKS" (B07) on the asphalt
t100 = text_obj('Paint100k', '100,000', 6.0, V((DXC, Y1 + 25.0, 0.012)), (0, 0, 0), M_INK, C_YARD)
tlab = text_obj('PaintTrucks', 'TRUCKS', 2.4, V((DXC, Y1 + 18.5, 0.012)), (0, 0, 0), M_INK, C_YARD)
for o in (t100, tlab): show_ranges(o, [(990, 1320)])
for o in C_GRID.objects: show_ranges(o, [(840, 1320)])
# ---------------------------------------------------------------- the desk timer (B14) 0:05 -> 0:00, again for each sheet
tk = [(1, 5)]
for a in (2208, 2300, 2350):
    tk += [(a + i * 16, 5 - i) for i in range(6)]
counter('TimerCount', TIMER_LCD.location + V((0, 0.002, 0)), (0, 1, 0), 0.040, M_LCD_TXT, '0:0', '', tk, C_READ)
show_ranges(OB['TimerCount'], [(2041, 2690)])
# ---------------------------------------------------------------- year counter on the partition (B16) 0 -> 60,000 YEARS
YC_P = V((-18.95, -1.99, 1.95))
box('YearPanel', (1.9, 0.04, 0.55), YC_P + V((0, 0, 0)), M_DARK, coll_=C_SET, bev=0.01)
counter('YearCount', YC_P + V((0, 0.025, 0)), (0, 1, 0), 0.26, M_LED, '', ' YEARS', roll(2440, 2566, 0, 60000, 2, 1.6), C_SET, [(2436, 2700)])
# ---------------------------------------------------------------- field board on the back beam (faces -X): readers, then READ check
FBX = FB_P.x - 0.08
counter('FieldReaders', V((FBX, 0, FB_P.z + 0.18)), (-1, 0, 0), 0.62, M_LED, '', ',000', roll(2742, 2800, 0, 1000), C_FIELD, [(2700, 3289)])
text_obj('FieldReadersLab', 'READERS', 0.38, V((FBX, 0, FB_P.z - 0.48)), (math.pi / 2, 0, -math.pi / 2), M_LED, C_FIELD)
show_ranges(OB['FieldReadersLab'], [(2700, 3289)])
fr_ = text_obj('FieldReadOK', 'READ', 0.7, V((FBX, 0.6, FB_P.z)), (math.pi / 2, 0, -math.pi / 2), M_LED_G, C_FIELD)
FCK_P = OB.new('FieldChkPiv', None); C_FIELD.objects.link(FCK_P); FCK_P.location = V((FBX - 0.02, -1.6, FB_P.z)); FCK_P.rotation_euler = (0, 0, math.radians(-90))
fck = check('FieldChk', V((0, 0, 0)), 1.6, M_LED_G, C_FIELD)
for o in fck: o.parent = FCK_P
for o in [fr_] + fck: show_ranges(o, [(3290, FEND)])
# ---------------------------------------------------------------- calendar day number (B19) 1 -> 23, a page flips over it at each step
cday = [(1, 1)] + [(3020 + round(k * 130 / 23) + 4, k + 2) for k in range(22)]
counter('CalDay', CAL_P + V((0.05, 0, 3.05)), (1, 0, 0), 2.0, mat_basic('CalNum', '#1F2A30', 0.5), '', '', cday, C_CAL)
text_obj('CalDays', 'DAYS', 0.55, CAL_P + V((0.05, 0, 1.7)), (math.pi / 2, 0, math.pi / 2), mat_basic('CalNum2', '#D8332F', 0.5), C_CAL)
for k, pg in enumerate(CAL_PG): show_ranges(pg, [(FEND + 5, FEND + 6)])      # no page flaps (they swept the lens); the number pops each day
CD = OB['CalDay']
for f_, n_ in cday[1:]:
    for ff, s_ in ((f_ - 1, 1.0), (f_ + 1, 1.15), (f_ + 4, 1.0)):
        CD.scale = (s_,) * 3; CD.keyframe_insert('scale', frame=ff)
# ---------------------------------------------------------------- floor map pins + flags pop on their words
pop(PIN_DC, 1488, 8); pop(FLAG_DC, 1500, 9)
pop(PIN_MIA, 1784, 8); pop(FLAG_MIA, 1790, 9)
for o in (PIN_DC, FLAG_DC, PIN_MIA, FLAG_MIA):
    for c_ in o.children_recursive: show_ranges(c_, [(1480, 2060)])
# lime bracket over the gap ("almost")
p_end, d_end = path_at(S_END)
gl = (MIA_P - p_end).length
br = box('GapBracket', (0.03, gl, 0.025), (p_end + MIA_P) / 2 + V((0.22, 0, 0.03)), emit_mat('GapM', LIME, 6.0), coll_=C_MAP)
br.rotation_euler = (0, 0, math.atan2(-(MIA_P - p_end).x, (MIA_P - p_end).y))
for k, pp in enumerate((p_end, MIA_P)):
    t_ = box(f'GapTick{k}', (0.16, 0.03, 0.025), pp + V((0.14, 0, 0.03)), emit_mat('GapM', LIME, 6.0), coll_=C_MAP)
    pop(t_, 1792, 7, f_out=2040)
pop(br, 1792, 7, f_out=2040)

# ---------------------------------------------------------------- highlight outlines (compositor, by object index)
def idx(objs, i):
    for o in objs: o.pass_index = i
idx([OB['LaptopScreen']], 1)
idx([o for o in C_PROP.objects if o.name.startswith(('Box', 'BoxLogo'))], 2)
idx([TOWER], 3)
idx([OB['ScalePlate'], OB['ScaleLoad'], OB['ScaleLoad2']], 4)
idx([TDOOR], 5)
idx(list(C_GRID.objects), 6)
idx([c_ for o in (PIN_DC, PIN_MIA) for c_ in o.children_recursive], 7)
idx([o for o in C_RS.objects], 8)
idx([OB['YearPanel'], OB['YearCount']], 9)
idx([CAL_BOARD], 10)
idx(MTS[:3], 11)
idx([OB['ClockMin'], OB['ClockHour']], 12)
ng = bpy.data.node_groups.new('Comp', 'CompositorNodeTree'); sc.compositing_node_group = ng
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
N = ng.nodes; Lk = ng.links
rl_ = N.new('CompositorNodeRLayers'); rl_.scene = sc; rl_.layer = vl.name; out_ = N.new('NodeGroupOutput')
cur = rl_.outputs['Image']
DEV = []
def dev(name, i, col, ramp): DEV.append((name, i, col, ramp))
def on(f, hold=36, peak=1.0, r=8): return [(1, 0.0), (f, 0.0), (f + r, peak), (f + r + hold, peak * 0.85), (f + 2 * r + hold, 0.0)]
dev('wifi', 1, RED, on(42, 50))
dev('box', 2, LIME, on(458, 34))
dev('tower', 3, CYAN, on(548, 50))
dev('scale', 4, LIME, on(752, 50))
dev('door20t', 5, LIME, on(930, 52))
dev('grid', 6, LIME, on(1062, 70, 0.9))
dev('pins', 7, RED, on(1492, 60) + [])
dev('pins2', 7, RED, on(1788, 60))
dev('sheet', 8, CYAN, on(2100, 48))
dev('years', 9, LIME, on(2470, 110))
dev('clock', 12, CYAN, on(2368, 56))
dev('calendar', 10, LIME, on(3060, 90))
dev('reply', 1, LIME, on(3790, 70))
dev('mountain', 11, LIME, on(3610, 90, 0.9))
def comp_dev(name, i, col, ramp):
    global cur
    idm = N.new('CompositorNodeIDMask'); idm.name = 'IDM_' + name
    Lk.new(rl_.outputs['Object Index'] if 'Object Index' in rl_.outputs else rl_.outputs['IndexOB'], idm.inputs['ID value'])
    idm.inputs['Index'].default_value = i; idm.inputs['Anti-Alias'].default_value = True
    mb_ = N.new('CompositorNodeBlur'); mb_.name = 'MBL_' + name; Lk.new(idm.outputs['Alpha'], mb_.inputs['Image']); mb_.inputs['Size'].default_value = (4, 4)
    th = N.new('ShaderNodeMapRange'); th.clamp = True; th.inputs['From Min'].default_value = 0.3; th.inputs['From Max'].default_value = 0.65
    Lk.new(mb_.outputs['Image'], th.inputs['Value']); msk = th.outputs['Result']
    st = N.new('ShaderNodeValue'); st.name = 'STR_' + name
    for f, v in ramp:
        st.outputs[0].default_value = v; st.outputs[0].keyframe_insert('default_value', frame=f)
    dl_ = N.new('CompositorNodeDilateErode'); dl_.name = 'DIL_' + name; Lk.new(msk, dl_.inputs['Mask'])
    try: dl_.inputs['Type'].default_value = 'Distance'
    except Exception: pass
    dl_.inputs['Size'].default_value = 5
    sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.use_clamp = True; Lk.new(dl_.outputs['Mask'], sub.inputs[0]); Lk.new(msk, sub.inputs[1])
    bl = N.new('CompositorNodeBlur'); bl.name = 'BLR_' + name; Lk.new(sub.outputs[0], bl.inputs['Image']); bl.inputs['Size'].default_value = (3, 3)
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; Lk.new(bl.outputs['Image'], mul.inputs[0]); Lk.new(st.outputs[0], mul.inputs[1])
    mul2 = N.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; Lk.new(mul.outputs[0], mul2.inputs[0]); mul2.inputs[1].default_value = 1.6
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'ADD'; mx.clamp_factor = False
    Lk.new(mul2.outputs[0], mx.inputs['Factor']); Lk.new(cur, mx.inputs[6]); mx.inputs[7].default_value = (*srgb(col), 1)
    cur = mx.outputs[2]
# director rule (Dec 24): no glowing outlines on people/objects -> the compositor outline devices are OFF
OUTLINES = False
if OUTLINES:
    for d_ in DEV: comp_dev(*d_)
gl_ = N.new('CompositorNodeGlare'); gl_.name = 'Glare'; Lk.new(cur, gl_.inputs['Image'])
try:
    gl_.inputs['Type'].default_value = 'Fog Glow'; gl_.inputs['Threshold'].default_value = 1.0; gl_.inputs['Strength'].default_value = 0.5
except Exception as e: print('glare', e)
cur = gl_.outputs['Image']
cv = N.new('CompositorNodeCurveRGB'); cv.name = 'Grade'; Lk.new(cur, cv.inputs['Image'])
c = cv.mapping.curves[3]; c.points[0].location = (0.0, 0.0); c.points[1].location = (1.0, 1.0)
c.points.new(0.06, 0.045); c.points.new(0.25, 0.19); c.points.new(0.75, 0.83); cv.mapping.update()
hs_ = N.new('CompositorNodeHueSat'); hs_.name = 'Sat'; Lk.new(cv.outputs['Image'], hs_.inputs['Image']); hs_.inputs['Saturation'].default_value = 1.12
el = N.new('CompositorNodeEllipseMask'); el.inputs['Size'].default_value = (0.95, 0.85)
bl2 = N.new('CompositorNodeBlur'); Lk.new(el.outputs['Mask'], bl2.inputs['Image']); bl2.inputs['Size'].default_value = (220, 220)
vm = N.new('ShaderNodeMapRange'); Lk.new(bl2.outputs['Image'], vm.inputs['Value']); vm.inputs['To Min'].default_value = 0.85; vm.inputs['To Max'].default_value = 1.0
vx = N.new('ShaderNodeMix'); vx.data_type = 'RGBA'; vx.blend_type = 'MULTIPLY'; vx.inputs['Factor'].default_value = 1.0
Lk.new(hs_.outputs['Image'], vx.inputs[6]); Lk.new(vm.outputs['Result'], vx.inputs[7])
Lk.new(vx.outputs[2], out_.inputs[0])
sc.render.use_compositing = True; sc.render.compositor_device = 'CPU'
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
sc.view_settings.exposure = 0.55
# v203 director note: in the final desk shots (script f3773 on = VO f3191 on) the hair read grey/silver under the warehouse top
# lights -> from that cut only, the hair albedo is darkened + warmed and its sheen/specular lowered (every earlier frame unchanged)
HM = bpy.data.materials['Main_Hair']; HN = HM.node_tree.nodes; HL = HM.node_tree.links; HP = HN['Principled BSDF']
src_ = HP.inputs['Base Color'].links[0].from_socket
hd = HN.new('ShaderNodeMix'); hd.data_type = 'RGBA'; hd.blend_type = 'MULTIPLY'; hd.name = 'HairDesk'
HL.new(src_, hd.inputs[6]); hd.inputs[7].default_value = (*srgb('#7A5638'), 1); HL.new(hd.outputs[2], HP.inputs['Base Color'])
def hkey(sock, vals):
    for f_, v_ in vals:
        sock.default_value = v_; sock.keyframe_insert('default_value', frame=f_)
hkey(hd.inputs['Factor'], [(1, 0.0), (3772, 0.0), (3773, 1.0)])
hkey(HP.inputs['Sheen Weight'], [(1, HP.inputs['Sheen Weight'].default_value), (3772, HP.inputs['Sheen Weight'].default_value), (3773, 0.05)])
hkey(HP.inputs['Specular IOR Level'], [(1, HP.inputs['Specular IOR Level'].default_value), (3772, HP.inputs['Specular IOR Level'].default_value), (3773, 0.25)])
for fc in iter_fcurves(HM.node_tree.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
print('DEVICES_DONE', len(DEV))
